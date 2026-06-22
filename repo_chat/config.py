"""Configuration for RepoChat."""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings

from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    model_config = {"env_prefix": "REPOCHAT_", "env_file": ".env", "extra": "ignore"}

    # LLM — OpenAI
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o", alias="OPENAI_MODEL")

    # LLM — Anthropic
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-sonnet-4-20250514", alias="ANTHROPIC_MODEL")

    # LLM — Gemini
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")

    # LLM — Groq
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", alias="GROQ_MODEL")

    # LLM — Together
    together_api_key: str = Field(default="", alias="TOGETHER_API_KEY")
    together_model: str = Field(default="meta-llama/Llama-3-70b-chat-hf", alias="TOGETHER_MODEL")

    # LLM — Mistral
    mistral_api_key: str = Field(default="", alias="MISTRAL_API_KEY")
    mistral_model: str = Field(default="mistral-large-latest", alias="MISTRAL_MODEL")

    # LLM — DeepSeek
    deepseek_api_key: str = Field(default="", alias="DEEPSEEK_API_KEY")
    deepseek_model: str = Field(default="deepseek-chat", alias="DEEPSEEK_MODEL")

    # LLM — Ollama (local)
    ollama_host: str = Field(default="http://127.0.0.1:11434", alias="OLLAMA_HOST")
    ollama_model: str = Field(default="qwen3:30b", alias="OLLAMA_MODEL")

    # LLM — Azure OpenAI
    azure_openai_api_key: str = Field(default="", alias="AZURE_OPENAI_API_KEY")
    azure_openai_endpoint: str = Field(default="", alias="AZURE_OPENAI_ENDPOINT")
    azure_openai_deployment: str = Field(default="gpt-4o", alias="AZURE_OPENAI_DEPLOYMENT")

    # LLM — OpenRouter
    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(default="anthropic/claude-3.5-sonnet", alias="OPENROUTER_MODEL")

    # LLM Fallback order
    llm_fallback_order: str = Field(
        default="ollama,openai,anthropic,gemini,groq,together,deepseek,mistral",
        alias="LLM_FALLBACK_ORDER",
    )

    # LLM generation params
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1, le=128000)

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./repochat.db",
        alias="DATABASE_URL",
    )

    # ChromaDB
    chroma_path: str = Field(default="./chroma_db", alias="CHROMA_PATH")

    # Embeddings
    embedding_model: str = Field(
        default="all-MiniLM-L6-v2",
        alias="EMBEDDING_MODEL",
    )
    use_openai_embeddings: bool = Field(default=False, alias="USE_OPENAI_EMBEDDINGS")

    # Indexing
    max_file_size_kb: int = Field(default=500, description="Skip files larger than this")
    chunk_size: int = Field(default=50, description="Lines per chunk for fallback chunking")
    chunk_overlap: int = Field(default=5, description="Overlap between chunks")

    # API
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)

    def has_any_llm(self) -> bool:
        return bool(
            self.openai_api_key or self.anthropic_api_key or self.gemini_api_key
            or self.groq_api_key or self.together_api_key or self.mistral_api_key
            or self.deepseek_api_key or self.azure_openai_api_key
            or self.openrouter_api_key or self.ollama_host
        )

    def get_fallback_order(self) -> list[str]:
        return [p.strip() for p in self.llm_fallback_order.split(",") if p.strip()]


settings = Settings()
