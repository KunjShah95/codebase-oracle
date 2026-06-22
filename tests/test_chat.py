"""Tests for RepoChat chat engine."""

from unittest.mock import patch, MagicMock

from repo_chat.chat import build_context, ask_question


class TestBuildContext:
    def test_empty_chunks(self):
        result = build_context([])
        assert "No relevant code found" in result

    def test_single_chunk(self):
        chunks = [{
            "content": "def foo(): pass",
            "metadata": {"file_path": "src/main.py", "function_name": "foo", "start_line": 1, "end_line": 3},
            "score": 0.9,
        }]
        result = build_context(chunks)
        assert "src/main.py" in result
        assert "foo" in result
        assert "def foo(): pass" in result

    def test_multiple_chunks(self):
        chunks = [
            {"content": "def a(): pass", "metadata": {"file_path": "a.py", "function_name": "a", "start_line": 1, "end_line": 2}, "score": 0.9},
            {"content": "def b(): pass", "metadata": {"file_path": "b.py", "function_name": "b", "start_line": 1, "end_line": 2}, "score": 0.8},
        ]
        result = build_context(chunks)
        assert "[Source 1:" in result
        assert "[Source 2:" in result


class TestAskQuestion:
    @patch("repo_chat.chat.search_repo")
    @patch("repo_chat.chat.llm_chat")
    def test_ask_returns_answer(self, mock_chat, mock_search):
        mock_search.return_value = [{
            "content": "def main(): pass",
            "metadata": {"file_path": "main.py", "function_name": "main", "start_line": 1, "end_line": 2},
            "score": 0.9,
        }]
        mock_chat.return_value = {"text": "The main function does nothing.", "provider": "test", "model": "test-model"}

        result = ask_question(1, "What does main do?")
        assert result["answer"] == "The main function does nothing."
        assert len(result["sources"]) == 1
        assert result["provider"] == "test"

    @patch("repo_chat.chat.search_repo")
    @patch("repo_chat.chat.llm_chat")
    def test_ask_error(self, mock_chat, mock_search):
        mock_search.return_value = []
        mock_chat.return_value = {"error": "No providers"}

        result = ask_question(1, "hello")
        assert "Error" in result["answer"]
