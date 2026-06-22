"""Tests for RepoChat FastAPI endpoints."""

from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient

from repo_chat.api import app
from repo_chat.db import init_db, engine, Base

# Create tables before any tests run
Base.metadata.create_all(engine)

client = TestClient(app)


class TestHealth:
    def test_health(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestRepos:
    @patch("repo_chat.api.index_repo")
    def test_create_repo(self, mock_index):
        mock_index.return_value = {"file_count": 5, "chunk_count": 20, "repo_name": "test-repo"}
        resp = client.post("/repos", json={"url": "https://github.com/user/repo"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "test-repo"  # from mock return value

    def test_list_repos(self):
        resp = client.get("/repos")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_repo_not_found(self):
        resp = client.get("/repos/9999")
        assert resp.status_code == 404

    def test_delete_repo_not_found(self):
        resp = client.delete("/repos/9999")
        assert resp.status_code == 404


class TestChat:
    def test_chat_repo_not_found(self):
        resp = client.post("/repos/9999/chat", json={"message": "hello"})
        assert resp.status_code == 404
