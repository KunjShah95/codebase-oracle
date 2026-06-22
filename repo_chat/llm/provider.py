"""Multi-provider LLM with automatic fallback for RepoChat.

Supports: OpenAI, Anthropic, Gemini, Ollama, Groq, Together, Mistral, DeepSeek, Azure, OpenRouter.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ProviderHealth:
    def __init__(self):
        self.consecutive_failures = 0
        self.total_requests = 0
        self.total_failures = 0
        self.avg_latency_ms = 0.0
        self._latencies: list[float] = []
        self.last_failure_time = 0.0
        self.status = "unknown"  # healthy, degraded, unhealthy, unknown

    def record_success(self, latency_ms: float):
        self.consecutive_failures = 0
        self.status = "healthy"
        self.total_requests += 1
        self._latencies.append(latency_ms)
        if len(self._latencies) > 50:
            self._latencies = self._latencies[-50:]
        self.avg_latency_ms = sum(self._latencies) / len(self._latencies)

    def record_failure(self):
        self.consecutive_failures += 1
        self.total_failures += 1
        self.last_failure_time = time.time()
        self.total_requests += 1
        self.status = "unhealthy" if self.consecutive_failures >= 3 else "degraded"

    def is_usable(self) -> bool:
        if self.status == "unhealthy":
            cooldown = min(300, 30 * (2 ** min(self.consecutive_failures - 3, 5)))
            if time.time() - self.last_failure_time < cooldown:
                return False
        return True


class LLMBackend:
    name = "base"
    priority = 100

    def __init__(self):
        self.health = ProviderHealth()

    def is_available(self) -> bool:
        raise NotImplementedError

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7,
             max_tokens: int = 4096) -> Dict[str, Any]:
        raise NotImplementedError


class OpenAIBackend(LLMBackend):
    name = "openai"
    priority = 10

    def __init__(self, api_key: str = "", model: str = "gpt-4o"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            logger.warning(f"OpenAI failed: {e}")
            return {"error": str(e), "provider": self.name}


class AnthropicBackend(LLMBackend):
    name = "anthropic"
    priority = 15

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            system_msg = ""
            conv = []
            for m in messages:
                if m["role"] == "system":
                    system_msg = m["content"]
                else:
                    conv.append(m)
            kwargs = {"model": self.model, "messages": conv, "max_tokens": max_tokens, "temperature": temperature}
            if system_msg:
                kwargs["system"] = system_msg
            resp = self._client.messages.create(**kwargs)
            text = resp.content[0].text
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            logger.warning(f"Anthropic failed: {e}")
            return {"error": str(e), "provider": self.name}


class GeminiBackend(LLMBackend):
    name = "gemini"
    priority = 20

    def __init__(self, api_key: str = "", model: str = "gemini-2.5-flash"):
        super().__init__()
        self.api_key = api_key
        self.model = model

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            import google.generativeai
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            history = []
            for m in messages:
                role = "user" if m["role"] in ("user", "system") else "model"
                history.append({"role": role, "parts": [m["content"]]})
            chat_session = model.start_chat(history=history[:-1] if history else [])
            resp = chat_session.send_message(
                history[-1]["parts"][0] if history else "",
                generation_config=genai.types.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens),
            )
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": resp.text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            logger.warning(f"Gemini failed: {e}")
            return {"error": str(e), "provider": self.name}


class GroqBackend(LLMBackend):
    name = "groq"
    priority = 25

    def __init__(self, api_key: str = "", model: str = "llama-3.3-70b-versatile"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from groq import Groq
            self._client = Groq(api_key=self.api_key)
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            logger.warning(f"Groq failed: {e}")
            return {"error": str(e), "provider": self.name}


class OllamaBackend(LLMBackend):
    name = "ollama"
    priority = 5

    def __init__(self, host: str = "http://127.0.0.1:11434", model: str = "qwen3:30b"):
        super().__init__()
        self.host = host.rstrip("/")
        self.model = model

    def is_available(self) -> bool:
        import requests
        try:
            r = requests.get(f"{self.host}/v1/models", timeout=3)
            return r.status_code == 200
        except Exception:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        import requests
        start = time.time()
        try:
            resp = requests.post(
                f"{self.host}/v1/chat/completions",
                json={"model": self.model, "messages": messages,
                       "temperature": temperature, "max_tokens": max_tokens},
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            logger.warning(f"Ollama failed: {e}")
            return {"error": str(e), "provider": self.name}


class TogetherBackend(LLMBackend):
    name = "together"
    priority = 30

    def __init__(self, api_key: str = "", model: str = "meta-llama/Llama-3-70b-chat-hf"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from together import Together
            self._client = Together(api_key=self.api_key)
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            return {"error": str(e), "provider": self.name}


class DeepSeekBackend(LLMBackend):
    name = "deepseek"
    priority = 35

    def __init__(self, api_key: str = "", model: str = "deepseek-chat"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url="https://api.deepseek.com/v1")
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            return {"error": str(e), "provider": self.name}


class MistralBackend(LLMBackend):
    name = "mistral"
    priority = 40

    def __init__(self, api_key: str = "", model: str = "mistral-large-latest"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from mistralai import Mistral
            self._client = Mistral(api_key=self.api_key)
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.complete(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            return {"error": str(e), "provider": self.name}


class AzureOpenAIBackend(LLMBackend):
    name = "azure_openai"
    priority = 12

    def __init__(self, api_key: str = "", endpoint: str = "", deployment: str = "gpt-4o"):
        super().__init__()
        self.api_key = api_key
        self.endpoint = endpoint
        self.deployment = deployment
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key or not self.endpoint:
            return False
        try:
            from openai import AzureOpenAI
            self._client = AzureOpenAI(api_key=self.api_key, azure_endpoint=self.endpoint, api_version="2024-02-01")
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.deployment, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.deployment, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            return {"error": str(e), "provider": self.name}


class OpenRouterBackend(LLMBackend):
    name = "openrouter"
    priority = 45

    def __init__(self, api_key: str = "", model: str = "anthropic/claude-3.5-sonnet"):
        super().__init__()
        self.api_key = api_key
        self.model = model
        self._client = None

    def is_available(self) -> bool:
        if not self.api_key:
            return False
        try:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url="https://openrouter.ai/api/v1")
            return True
        except ImportError:
            return False

    def chat(self, messages, temperature=0.7, max_tokens=4096):
        start = time.time()
        try:
            if not self._client:
                self.is_available()
            resp = self._client.chat.completions.create(
                model=self.model, messages=messages,
                temperature=temperature, max_tokens=max_tokens,
            )
            text = resp.choices[0].message.content
            latency = (time.time() - start) * 1000
            self.health.record_success(latency)
            return {"text": text, "provider": self.name, "model": self.model, "latency_ms": latency}
        except Exception as e:
            self.health.record_failure()
            return {"error": str(e), "provider": self.name}


# ─── Registry ──────────────────────────────────────────────────────────────────

ALL_BACKENDS = {
    "ollama": OllamaBackend, "openai": OpenAIBackend, "azure_openai": AzureOpenAIBackend,
    "anthropic": AnthropicBackend, "gemini": GeminiBackend, "groq": GroqBackend,
    "together": TogetherBackend, "deepseek": DeepSeekBackend, "mistral": MistralBackend,
    "openrouter": OpenRouterBackend,
}

DEFAULT_ORDER = ["ollama", "openai", "azure_openai", "anthropic", "gemini", "groq", "together", "deepseek", "mistral", "openrouter"]


class MultiProviderLLM:
    def __init__(self, provider_order: Optional[List[str]] = None):
        self.backends: Dict[str, LLMBackend] = {}
        self._order = provider_order or DEFAULT_ORDER
        self._init_backends()

    def _init_backends(self):
        from repo_chat.config import settings as cfg

        init_map = {
            "ollama": lambda: OllamaBackend(host=cfg.ollama_host, model=cfg.ollama_model),
            "openai": lambda: OpenAIBackend(api_key=cfg.openai_api_key, model=cfg.openai_model),
            "azure_openai": lambda: AzureOpenAIBackend(api_key=cfg.azure_openai_api_key, endpoint=cfg.azure_openai_endpoint, deployment=cfg.azure_openai_deployment),
            "anthropic": lambda: AnthropicBackend(api_key=cfg.anthropic_api_key, model=cfg.anthropic_model),
            "gemini": lambda: GeminiBackend(api_key=cfg.gemini_api_key, model=cfg.gemini_model),
            "groq": lambda: GroqBackend(api_key=cfg.groq_api_key, model=cfg.groq_model),
            "together": lambda: TogetherBackend(api_key=cfg.together_api_key, model=cfg.together_model),
            "deepseek": lambda: DeepSeekBackend(api_key=cfg.deepseek_api_key, model=cfg.deepseek_model),
            "mistral": lambda: MistralBackend(api_key=cfg.mistral_api_key, model=cfg.mistral_model),
            "openrouter": lambda: OpenRouterBackend(api_key=cfg.openrouter_api_key, model=cfg.openrouter_model),
        }

        for name in self._order:
            if name in init_map:
                try:
                    self.backends[name] = init_map[name]()
                except Exception as e:
                    logger.warning(f"Failed to init {name}: {e}")

    def _available(self) -> List[LLMBackend]:
        available = []
        for name in self._order:
            if name in self.backends:
                b = self.backends[name]
                if b.health.is_usable() and b.is_available():
                    available.append(b)
        health_order = {"healthy": 0, "degraded": 1, "unknown": 2, "unhealthy": 3}
        available.sort(key=lambda b: (b.priority, health_order.get(b.health.status, 2), b.health.avg_latency_ms))
        return available

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7,
             max_tokens: int = 4096) -> Dict[str, Any]:
        available = self._available()
        if not available:
            return {"error": "No LLM providers available. Set at least one API key in .env"}
        errors = []
        for backend in available:
            result = backend.chat(messages, temperature=temperature, max_tokens=max_tokens)
            if "text" in result and result["text"]:
                return result
            errors.append(f"{backend.name}: {result.get('error', 'unknown')}")
        return {"error": "All providers failed", "provider_errors": errors}

    def status(self) -> Dict[str, Any]:
        return {
            name: {
                "available": b.is_available(),
                "priority": b.priority,
                "health": b.health.status,
                "failures": b.health.consecutive_failures,
                "avg_latency_ms": round(b.health.avg_latency_ms, 1),
            }
            for name, b in self.backends.items()
        }


_llm: Optional[MultiProviderLLM] = None


def get_llm(provider: Optional[str] = None) -> MultiProviderLLM:
    global _llm
    if _llm is None:
        from repo_chat.config import settings as cfg
        _llm = MultiProviderLLM(provider_order=cfg.get_fallback_order())
    if provider and provider in _llm.backends:
        _llm._order = [provider] + [n for n in _llm._order if n != provider]
    return _llm


def chat(messages: List[Dict[str, str]], temperature: float = 0.7,
         max_tokens: int = 4096, provider: Optional[str] = None) -> Dict[str, Any]:
    return get_llm(provider).chat(messages, temperature=temperature, max_tokens=max_tokens)
