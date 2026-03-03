from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = "nebius"
    # Default to Nebius + MoonshotAI model so requests can omit provider/model
    llm_model: Optional[str] = "moonshotai/Kimi-K2.5"
    # Default temperature for LLM responses (0.0 = deterministic)
    default_temperature: float = 0.0

    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    nebius_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

     # GitHub (optional token raises rate limit from 60 → 5000 req/h)
    github_token: Optional[str] = None

    max_context_chars: int = 80_000


settings = Settings()