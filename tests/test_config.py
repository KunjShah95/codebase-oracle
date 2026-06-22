"""Tests for RepoChat config."""

from repo_chat.config import Settings


class TestSettings:
    def test_defaults(self):
        s = Settings()
        assert s.openai_model == "gpt-4o"
        assert s.temperature == 0.3
        assert s.max_tokens == 4096

    def test_fallback_order(self):
        s = Settings()
        order = s.get_fallback_order()
        assert isinstance(order, list)
        assert len(order) > 0
        assert "openai" in order
