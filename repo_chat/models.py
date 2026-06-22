"""Pydantic schemas for RepoChat API."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class RepoStatus(str, Enum):
    CLONING = "cloning"
    INDEXING = "indexing"
    INDEXED = "indexed"
    ERROR = "error"


class RepoCreate(BaseModel):
    url: str = Field(..., description="GitHub repo URL", examples=["https://github.com/user/repo"])


class RepoResponse(BaseModel):
    id: int
    url: str
    name: str
    status: RepoStatus
    error: Optional[str] = None
    file_count: int = 0
    chunk_count: int = 0
    created_at: datetime


class ChatRequest(BaseModel):
    message: str = Field(..., description="User question about the codebase")
    session_id: Optional[int] = None


class SourceChunk(BaseModel):
    file_path: str
    function_name: Optional[str] = None
    start_line: int
    end_line: int
    content: str
    score: float = 0.0


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk] = []
    session_id: int
    model: str = ""
    provider: str = ""


class FileNode(BaseModel):
    path: str
    name: str
    is_dir: bool
    children: list[FileNode] = []


class FunctionInfo(BaseModel):
    name: str
    file_path: str
    start_line: int
    end_line: int
    docstring: Optional[str] = None
