"""Configuration management for Codebase Swarm."""

import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class SwarmConfig:
    """Swarm configuration from environment variables."""
    
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.github_token = os.getenv("GITHUB_TOKEN", "")
        self.github_username = os.getenv("GITHUB_USERNAME", "")
        # Ollama config: host (e.g. http://127.0.0.1:11434) and model name
        self.ollama_enabled = os.getenv("OLLAMA_ENABLED", "false").lower() in ("1", "true", "yes")
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "gpt-4o-mini")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4-turbo")
        self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("OPENAI_MAX_TOKENS", "2000"))
        self.timeout = int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    def validate(self) -> tuple[bool, list[str]]:
        """Validate configuration and return (is_valid, errors)."""
        errors = []
        
        if not self.openai_api_key:
            errors.append("OPENAI_API_KEY not set. Set it via environment or .env file")
        
        if self.model not in ["gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"]:
            errors.append(f"Invalid model: {self.model}")
        
        if not (0 <= self.temperature <= 2):
            errors.append(f"Temperature must be between 0 and 2, got {self.temperature}")
        
        if self.max_tokens < 1 or self.max_tokens > 4096:
            errors.append(f"Max tokens must be between 1 and 4096, got {self.max_tokens}")
        
        return len(errors) == 0, errors
    
    def has_github_config(self) -> bool:
        """Check if GitHub configuration is available."""
        return bool(self.github_token and self.github_username)

# Global config instance
config = SwarmConfig()
