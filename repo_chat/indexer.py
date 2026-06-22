"""Repository indexer — clone, parse, embed, store.

Clones a GitHub repo, chunks the code with AST-aware parsing,
generates embeddings, and stores them in ChromaDB.
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from repo_chat.config import settings
from repo_chat.parsers import chunk_file, should_skip_dir, should_skip_file, CodeChunk

logger = logging.getLogger(__name__)


def get_chroma_client() -> chromadb.ClientAPI:
    return chromadb.PersistentClient(
        path=settings.chroma_path,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def get_embedding_function():
    """Get embedding function — OpenAI or local sentence-transformers."""
    if settings.use_openai_embeddings and settings.openai_api_key:
        return chromadb.utils.embedding_functions.OpenAIEmbeddingFunction(
            api_key=settings.openai_api_key,
            model_name="text-embedding-3-small",
        )
    return chromadb.utils.embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=settings.embedding_model,
    )


def clone_repo(url: str, dest: str) -> str:
    """Shallow clone a GitHub repo. Returns the repo directory path."""
    import subprocess

    # Extract repo name from URL
    name = url.rstrip("/").split("/")[-1].replace(".git", "")
    repo_dir = os.path.join(dest, name)

    logger.info(f"Cloning {url} -> {repo_dir}")
    result = subprocess.run(
        ["git", "clone", "--depth", "1", url, repo_dir],
        capture_output=True, text=True, timeout=120,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git clone failed: {result.stderr}")

    return repo_dir


def walk_files(repo_dir: str) -> list[str]:
    """Walk repo directory and return all source files."""
    files = []
    for root, dirs, filenames in os.walk(repo_dir):
        # Skip non-source directories
        dirs[:] = [d for d in dirs if not should_skip_dir(d)]

        for fname in filenames:
            if should_skip_file(fname):
                continue
            fpath = os.path.join(root, fname)
            # Skip large files
            try:
                if os.path.getsize(fpath) > settings.max_file_size_kb * 1024:
                    continue
            except OSError:
                continue
            files.append(fpath)
    return files


def index_repo(repo_url: str, repo_id: int) -> dict:
    """Clone, parse, embed, and index a repository.

    Returns: {file_count, chunk_count, repo_dir}
    """
    tmp_dir = tempfile.mkdtemp(prefix="repochat_")
    chroma = get_chroma_client()
    embed_fn = get_embedding_function()

    try:
        # Clone
        repo_dir = clone_repo(repo_url, tmp_dir)
        repo_name = os.path.basename(repo_dir)

        # Create ChromaDB collection for this repo
        collection_name = f"repo_{repo_id}"
        # Delete existing collection if re-indexing
        try:
            chroma.delete_collection(collection_name)
        except Exception:
            pass

        collection = chroma.create_collection(
            name=collection_name,
            embedding_function=embed_fn,
            metadata={"repo_url": repo_url, "repo_name": repo_name},
        )

        # Walk and chunk
        files = walk_files(repo_dir)
        logger.info(f"Found {len(files)} files in {repo_name}")

        all_chunks: list[CodeChunk] = []
        for fpath in files:
            chunks = chunk_file(fpath)
            all_chunks.extend(chunks)

        # Batch insert into ChromaDB
        batch_size = 100
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i + batch_size]
            ids = [f"{repo_id}_{i + j}" for j in range(len(batch))]
            documents = [c.content for c in batch]
            metadatas = [
                {
                    "file_path": c.file_path.replace(repo_dir, "").lstrip(os.sep).replace("\\", "/"),
                    "function_name": c.name or "",
                    "start_line": c.start_line,
                    "end_line": c.end_line,
                    "chunk_type": c.chunk_type,
                    "language": c.language,
                    "docstring": c.docstring or "",
                }
                for c in batch
            ]
            collection.add(ids=ids, documents=documents, metadatas=metadatas)

        logger.info(f"Indexed {len(all_chunks)} chunks from {len(files)} files")

        return {
            "file_count": len(files),
            "chunk_count": len(all_chunks),
            "repo_dir": repo_dir,
            "repo_name": repo_name,
        }

    except Exception:
        # Cleanup on failure
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise


def search_repo(repo_id: int, query: str, n_results: int = 5) -> list[dict]:
    """Search a repo's index for relevant code chunks."""
    chroma = get_chroma_client()
    embed_fn = get_embedding_function()

    collection_name = f"repo_{repo_id}"
    collection = chroma.get_collection(
        name=collection_name,
        embedding_function=embed_fn,
    )

    results = collection.query(query_texts=[query], n_results=n_results)

    chunks = []
    for i in range(len(results["ids"][0])):
        chunks.append({
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "score": 1 - (results["distances"][0][i] if results["distances"] else 0),
            "metadata": results["metadatas"][0][i],
        })

    return chunks


def delete_repo_index(repo_id: int):
    """Delete a repo's ChromaDB collection."""
    chroma = get_chroma_client()
    try:
        chroma.delete_collection(f"repo_{repo_id}")
    except Exception:
        pass
