"""Tests for RepoChat multi-provider LLM."""

import time
from unittest.mock import MagicMock

from repo_chat.llm.provider import (
    MultiProviderLLM, LLMBackend, ProviderHealth,
    OpenAIBackend, AnthropicBackend, OllamaBackend,
)


class TestProviderHealth:
    def test_initial_state(self):
        h = ProviderHealth()
        assert h.status == "unknown"
        assert h.consecutive_failures == 0
        assert h.is_usable()

    def test_record_success(self):
        h = ProviderHealth()
        h.record_failure()
        h.record_failure()
        assert h.status == "degraded"
        h.record_success(150.0)
        assert h.consecutive_failures == 0
        assert h.status == "healthy"

    def test_record_failure(self):
        h = ProviderHealth()
        h.record_failure()
        assert h.consecutive_failures == 1
        h.record_failure()
        h.record_failure()
        assert h.status == "unhealthy"

    def test_unhealthy_cooldown(self):
        h = ProviderHealth()
        h.consecutive_failures = 4
        h.status = "unhealthy"
        h.last_failure_time = time.time() - 5
        assert not h.is_usable()

    def test_unhealthy_after_cooldown(self):
        h = ProviderHealth()
        h.consecutive_failures = 4
        h.status = "unhealthy"
        h.last_failure_time = time.time() - 600
        assert h.is_usable()


class MockBackend(LLMBackend):
    name = "mock"
    priority = 50

    def __init__(self, available=True, response=None, fail=False):
        super().__init__()
        self._available = available
        self._response = response or {"text": "ok", "provider": "mock"}
        self._fail = fail
        self.call_count = 0

    def is_available(self):
        return self._available

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        self.call_count += 1
        if self._fail:
            self.health.record_failure()
            return {"error": "mock fail", "provider": self.name}
        self.health.record_success(50.0)
        return {**self._response, "latency_ms": 50.0}


class TestMultiProviderLLM:
    def test_single_provider(self):
        m = MockBackend(response={"text": "hello", "provider": "mock"})
        llm = MultiProviderLLM.__new__(MultiProviderLLM)
        llm.backends = {"mock": m}
        llm._order = ["mock"]
        result = llm.chat([{"role": "user", "content": "hi"}])
        assert result["text"] == "hello"

    def test_fallback(self):
        fail = MockBackend(fail=True)
        fail.name = "f1"
        ok = MockBackend(response={"text": "ok", "provider": "ok1"})
        ok.name = "ok1"

        llm = MultiProviderLLM.__new__(MultiProviderLLM)
        llm.backends = {"f1": fail, "ok1": ok}
        llm._order = ["f1", "ok1"]

        result = llm.chat([{"role": "user", "content": "hi"}])
        assert result["text"] == "ok"
        assert fail.call_count == 1
        assert ok.call_count == 1

    def test_all_fail(self):
        f1 = MockBackend(fail=True)
        f1.name = "f1"
        f2 = MockBackend(fail=True)
        f2.name = "f2"

        llm = MultiProviderLLM.__new__(MultiProviderLLM)
        llm.backends = {"f1": f1, "f2": f2}
        llm._order = ["f1", "f2"]

        result = llm.chat([{"role": "user", "content": "hi"}])
        assert "error" in result

    def test_skip_unhealthy(self):
        healthy = MockBackend(response={"text": "ok", "provider": "ok"})
        healthy.name = "ok"
        unhealthy = MockBackend(fail=True)
        unhealthy.name = "bad"
        unhealthy.health.consecutive_failures = 5
        unhealthy.health.status = "unhealthy"
        unhealthy.health.last_failure_time = time.time()

        llm = MultiProviderLLM.__new__(MultiProviderLLM)
        llm.backends = {"bad": unhealthy, "ok": healthy}
        llm._order = ["bad", "ok"]

        result = llm.chat([{"role": "user", "content": "hi"}])
        assert result["text"] == "ok"
        assert unhealthy.call_count == 0

    def test_status(self):
        m = MockBackend()
        llm = MultiProviderLLM.__new__(MultiProviderLLM)
        llm.backends = {"mock": m}
        llm._order = ["mock"]
        status = llm.status()
        assert "mock" in status
        assert "available" in status["mock"]

    def test_base_not_implemented(self):
        b = LLMBackend()
        try:
            b.is_available()
            assert False
        except NotImplementedError:
            pass
