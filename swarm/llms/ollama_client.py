import requests
from typing import Optional, Dict, Any
from ..config import config

class OllamaClient:
    """Minimal Ollama HTTP client wrapper.

    This wrapper sends requests to an Ollama server using the /v1/chat/completions
    style endpoint if available. It falls back gracefully if the server is unreachable.
    """

    def __init__(self, host: Optional[str] = None, model: Optional[str] = None):
        self.host = host or config.ollama_host
        self.model = model or config.ollama_model
        self.base = self.host.rstrip('/')

    def is_available(self) -> bool:
        try:
            r = requests.get(f"{self.base}/v1/models")
            return r.status_code == 200
        except Exception:
            return False

    def chat(self, messages: list, temperature: float = 0.7, max_tokens: int = 2000) -> Dict[str, Any]:
        """Send a chat-style request to Ollama and return a simplified response dict.

        messages: list of dicts like {"role": "system|user|assistant", "content": "..."}
        """
        url = f"{self.base}/v1/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        try:
            r = requests.post(url, json=payload, timeout=30)
            r.raise_for_status()
            data = r.json()
            # Normalize response: Ollama may return different shapes; adapt common fields
            if isinstance(data, dict):
                # Try to extract assistant text
                try:
                    choices = data.get('choices') or []
                    if choices and isinstance(choices, list):
                        text = choices[0].get('message', {}).get('content') if isinstance(choices[0].get('message'), dict) else choices[0].get('text')
                        return {"text": text, "raw": data}
                except Exception:
                    pass
            return {"text": None, "raw": data}
        except Exception as e:
            return {"error": str(e)}
