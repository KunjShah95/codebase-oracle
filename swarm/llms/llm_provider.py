from typing import List, Dict, Any
from ..config import config

try:
    from .ollama_client import OllamaClient
except Exception:
    OllamaClient = None

try:
    from langchain.chat_models import ChatOpenAI
    from langchain.schema import BaseMessage
except Exception:
    ChatOpenAI = None


class LLMProvider:
    def __init__(self):
        self._ollama = None
        self._openai = None
        if config.ollama_enabled and OllamaClient is not None:
            self._ollama = OllamaClient(config.ollama_host, config.ollama_model)

        if ChatOpenAI is not None and config.openai_api_key:
            self._openai = ChatOpenAI(api_key=config.openai_api_key, model=config.model)

    def available_backends(self) -> Dict[str, bool]:
        return {
            'ollama': bool(self._ollama and self._ollama.is_available()),
            'openai': bool(self._openai)
        }

    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7, max_tokens: int = 2000) -> Dict[str, Any]:
        """Send chat messages and return a standardized dict with 'text' key.

        messages: list of dicts with keys 'role' and 'content'
        """
        # Prefer Ollama if enabled and available
        if self._ollama and self._ollama.is_available():
            return self._ollama.chat(messages, temperature=temperature, max_tokens=max_tokens)

        # Fallback to OpenAI via langchain ChatOpenAI
        if self._openai is not None:
            # Convert messages to langchain types if necessary
            try:
                # ChatOpenAI expects list of message objects (SystemMessage, HumanMessage)
                resp = self._openai(messages)
                # langchain LLMResult-like object; try to extract text
                text = None
                if hasattr(resp, 'content'):
                    text = resp.content
                elif hasattr(resp, 'generations'):
                    gens = resp.generations
                    if gens and gens[0] and gens[0][0]:
                        text = gens[0][0].text
                return {'text': text, 'raw': resp}
            except Exception as e:
                return {'error': str(e)}

        return {'error': 'No LLM backend available'}


def get_provider() -> LLMProvider:
    return LLMProvider()
