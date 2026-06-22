# RepoChat — Chat with Any GitHub Repository

**Date:** 2026-06-22
**Status:** Approved

## Overview

RepoChat lets any developer paste a GitHub repo URL and have a natural language conversation about the codebase. It clones the repo, indexes it with AST-aware chunking and embeddings, then answers questions using RAG with multi-provider LLM fallback.

## Architecture

```
Streamlit UI  →  FastAPI Backend  →  ChromaDB (vectors)
                                   PostgreSQL (sessions)
                                   Multi-provider LLM
                                   Git (clone)
```

## Components

### 1. Repo Indexer (`repo_chat/indexer.py`)
- `git clone --depth 1` for fast shallow clone
- Walk files, skip `.git`, `node_modules`, `__pycache__`, binaries
- AST-based chunking per language (Python AST, fallback to line-based)
- Embed with sentence-transformers (local) or OpenAI embeddings
- Store in ChromaDB with metadata: file_path, function_name, lines, language

### 2. Chat Engine (`repo_chat/chat.py`)
- Retrieve top-K relevant chunks via ChromaDB similarity search
- Construct prompt: system + code context + user question
- Stream response via multi-provider LLM fallback
- Store Q&A in PostgreSQL

### 3. FastAPI Backend (`repo_chat/api.py`)
- `POST /repos` — clone + index
- `GET /repos` — list repos
- `DELETE /repos/{id}` — delete repo
- `POST /repos/{id}/chat` — ask question
- `GET /repos/{id}/files` — list indexed functions

### 4. Streamlit UI (`repo_chat/ui.py`)
- Sidebar: repo input + repo list
- Main: chat with code rendering
- Sources: show retrieved files

### 5. Database (`repo_chat/db.py`)
- Repo: url, name, status, created_at
- Session: repo_id, created_at
- Message: session_id, role, content, sources (JSON)

## Reused from swarm/
- `llms/multi_provider.py` → `repo_chat/llm/provider.py`
- `config.py` → adapted to `repo_chat/config.py`

## Deleted
- All swarm agents, tools, orchestrator, RAG, evals, guardrails, observability
- All legacy entry points (app.py, streamlit_app.py, cli_main.py, main.py, ask.py, index.py, parse.py)
- setup.py, rules.yaml, external_repo/, lib/, .benchmarks/
- All old test files
