"""Chat engine — retrieval-augmented Q&A over indexed repos."""

from __future__ import annotations

import json
import logging
from typing import Optional

from repo_chat.indexer import search_repo
from repo_chat.llm.provider import chat as llm_chat
from repo_chat.models import SourceChunk

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert code assistant. You help developers understand codebases by answering questions about the code.

When answering:
- Reference specific files, functions, and line numbers from the provided context
- Explain code clearly and concisely
- If the context doesn't contain enough information, say so
- Use code blocks when showing code examples
- Be precise about which file/function you're referring to"""


def build_context(chunks: list[dict]) -> str:
    """Build context string from retrieved chunks."""
    if not chunks:
        return "No relevant code found in the repository."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        meta = chunk["metadata"]
        file_path = meta.get("file_path", "unknown")
        func_name = meta.get("function_name", "")
        start = meta.get("start_line", "?")
        end = meta.get("end_line", "?")

        header = f"[Source {i}: {file_path}"
        if func_name:
            header += f" > {func_name}"
        header += f" (lines {start}-{end})]"

        parts.append(f"{header}\n```\n{chunk['content']}\n```")

    return "\n\n".join(parts)


def ask_question(repo_id: int, question: str, session_id: Optional[int] = None) -> dict:
    """Ask a question about an indexed repo.

    Returns: {answer, sources, session_id, model, provider}
    """
    # Retrieve relevant chunks
    chunks = search_repo(repo_id, question, n_results=5)

    # Build context
    context = build_context(chunks)

    # Construct messages
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Codebase context:\n\n{context}\n\n---\n\nQuestion: {question}"},
    ]

    # Call LLM
    result = llm_chat(messages)

    if "error" in result:
        return {
            "answer": f"Error: {result['error']}",
            "sources": [],
            "session_id": session_id or 0,
            "model": "",
            "provider": "",
        }

    # Build source chunks
    sources = []
    for chunk in chunks:
        meta = chunk["metadata"]
        sources.append(SourceChunk(
            file_path=meta.get("file_path", ""),
            function_name=meta.get("function_name") or None,
            start_line=meta.get("start_line", 0),
            end_line=meta.get("end_line", 0),
            content=chunk["content"][:500],  # Truncate for response
            score=chunk.get("score", 0),
        ))

    return {
        "answer": result.get("text", ""),
        "sources": sources,
        "session_id": session_id or 0,
        "model": result.get("model", ""),
        "provider": result.get("provider", ""),
    }
