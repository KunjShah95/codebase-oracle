"""Tests for RepoChat models."""

from repo_chat.models import (
    RepoCreate, RepoResponse, ChatRequest, ChatResponse,
    SourceChunk, RepoStatus, FileNode, FunctionInfo,
)


class TestModels:
    def test_repo_create(self):
        r = RepoCreate(url="https://github.com/user/repo")
        assert r.url == "https://github.com/user/repo"

    def test_repo_response(self):
        r = RepoResponse(
            id=1, url="https://github.com/user/repo", name="repo",
            status=RepoStatus.INDEXED, file_count=10, chunk_count=50,
            created_at="2026-01-01T00:00:00",
        )
        assert r.status == RepoStatus.INDEXED

    def test_chat_request(self):
        c = ChatRequest(message="What does this code do?")
        assert c.session_id is None

    def test_source_chunk(self):
        s = SourceChunk(
            file_path="src/main.py", start_line=1, end_line=10,
            content="def foo(): pass", score=0.95,
        )
        assert s.score == 0.95

    def test_repo_status_values(self):
        assert RepoStatus.CLONING == "cloning"
        assert RepoStatus.INDEXING == "indexing"
        assert RepoStatus.INDEXED == "indexed"
        assert RepoStatus.ERROR == "error"
