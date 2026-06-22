"""FastAPI backend for RepoChat."""

from __future__ import annotations

import json
import logging
import threading
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from repo_chat.config import settings
from repo_chat.db import ChatSession, Message, Repo, engine, get_session, init_db
from repo_chat.indexer import delete_repo_index, index_repo
from repo_chat.models import (
    ChatRequest, ChatResponse, RepoCreate, RepoResponse, RepoStatus, SourceChunk,
)
from repo_chat.chat import ask_question

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="RepoChat", version="1.0.0", description="Chat with any GitHub repo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


# ─── Repos ─────────────────────────────────────────────────────────────────────


@app.post("/repos", response_model=RepoResponse)
def create_repo(req: RepoCreate):
    """Clone and index a GitHub repository."""
    with get_session() as session:
        repo = Repo(url=req.url, name=req.url.rstrip("/").split("/")[-1].replace(".git", ""), status="cloning")
        session.add(repo)
        session.commit()
        session.refresh(repo)
        repo_id = repo.id

    def _index():
        with get_session() as session:
            repo = session.get(Repo, repo_id)
            try:
                repo.status = "indexing"
                session.commit()

                result = index_repo(req.url, repo_id)

                repo.status = "indexed"
                repo.file_count = result["file_count"]
                repo.chunk_count = result["chunk_count"]
                repo.name = result["repo_name"]
                session.commit()
            except Exception as e:
                repo.status = "error"
                repo.error = str(e)[:1000]
                session.commit()
                logger.error(f"Indexing failed: {e}")

    thread = threading.Thread(target=_index, daemon=True)
    thread.start()

    with get_session() as session:
        repo = session.get(Repo, repo_id)

    return RepoResponse(
        id=repo.id, url=repo.url, name=repo.name,
        status=RepoStatus(repo.status), error=repo.error,
        file_count=repo.file_count, chunk_count=repo.chunk_count,
        created_at=repo.created_at,
    )


@app.get("/repos", response_model=list[RepoResponse])
def list_repos():
    """List all indexed repositories."""
    with get_session() as session:
        repos = session.execute(select(Repo).order_by(Repo.created_at.desc())).scalars().all()
        return [
            RepoResponse(
                id=r.id, url=r.url, name=r.name,
                status=RepoStatus(r.status), error=r.error,
                file_count=r.file_count, chunk_count=r.chunk_count,
                created_at=r.created_at,
            )
            for r in repos
        ]


@app.get("/repos/{repo_id}", response_model=RepoResponse)
def get_repo(repo_id: int):
    """Get repo details."""
    with get_session() as session:
        repo = session.get(Repo, repo_id)
        if not repo:
            raise HTTPException(status_code=404, detail="Repo not found")
        return RepoResponse(
            id=repo.id, url=repo.url, name=repo.name,
            status=RepoStatus(repo.status), error=repo.error,
            file_count=repo.file_count, chunk_count=repo.chunk_count,
            created_at=repo.created_at,
        )


@app.delete("/repos/{repo_id}")
def delete_repo(repo_id: int):
    """Delete a repo and its index."""
    with get_session() as session:
        repo = session.get(Repo, repo_id)
        if not repo:
            raise HTTPException(status_code=404, detail="Repo not found")
        delete_repo_index(repo_id)
        session.delete(repo)
        session.commit()
    return {"deleted": repo_id}


# ─── Chat ──────────────────────────────────────────────────────────────────────


@app.post("/repos/{repo_id}/chat", response_model=ChatResponse)
def chat_with_repo(repo_id: int, req: ChatRequest):
    """Ask a question about a repository."""
    with get_session() as session:
        repo = session.get(Repo, repo_id)
        if not repo:
            raise HTTPException(status_code=404, detail="Repo not found")
        if repo.status != "indexed":
            raise HTTPException(status_code=400, detail=f"Repo is {repo.status}, not indexed yet")

        # Create or get session
        if req.session_id:
            chat_session = session.get(ChatSession, req.session_id)
            if not chat_session or chat_session.repo_id != repo_id:
                raise HTTPException(status_code=400, detail="Invalid session_id")
        else:
            chat_session = ChatSession(repo_id=repo_id)
            session.add(chat_session)
            session.commit()
            session.refresh(chat_session)

        # Save user message
        user_msg = Message(session_id=chat_session.id, role="user", content=req.message)
        session.add(user_msg)
        session.commit()

        # Get answer
        result = ask_question(repo_id, req.message, session_id=chat_session.id)

        # Save assistant message
        sources_json = json.dumps([s.model_dump() for s in result["sources"]])
        assistant_msg = Message(
            session_id=chat_session.id, role="assistant",
            content=result["answer"], sources_json=sources_json,
            model=result.get("model", ""), provider=result.get("provider", ""),
        )
        session.add(assistant_msg)
        session.commit()

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            session_id=chat_session.id,
            model=result.get("model", ""),
            provider=result.get("provider", ""),
        )


@app.get("/repos/{repo_id}/history")
def get_history(repo_id: int, session_id: int):
    """Get chat history for a session."""
    with get_session() as session:
        chat_session = session.get(ChatSession, session_id)
        if not chat_session or chat_session.repo_id != repo_id:
            raise HTTPException(status_code=404, detail="Session not found")

        messages = session.execute(
            select(Message).where(Message.session_id == session_id).order_by(Message.created_at)
        ).scalars().all()

        return [
            {
                "role": m.role,
                "content": m.content,
                "sources": m.sources,
                "model": m.model,
                "provider": m.provider,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ]


# ─── Health ────────────────────────────────────────────────────────────────────


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/providers")
def providers():
    """Get LLM provider status."""
    from repo_chat.llm.provider import get_llm
    return {
        "providers": get_llm().status(),
        "fallback_order": settings.get_fallback_order(),
    }


def run_server():
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port, log_level="info")


if __name__ == "__main__":
    run_server()
