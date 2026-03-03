from __future__ import annotations


def _require(value: str | None, name: str) -> str:
    if not value:
        raise RuntimeError(f"{name} environment variable is not set.")
    return value


def _settings():
    from github_summarizer.config import settings
    return settings


_PROVIDERS: dict[str, dict] = {
    "claude": {
        "default_model": "claude-opus-4-5",
        "package": "langchain_anthropic",
        "class": "ChatAnthropic",
        "kwargs": lambda model: {
            "model": model,
            "api_key": _require(_settings().anthropic_api_key, "ANTHROPIC_API_KEY"),
        },
    },
    "openai": {
        "default_model": "gpt-4o",
        "package": "langchain_openai",
        "class": "ChatOpenAI",
        "kwargs": lambda model: {
            "model": model,
            "api_key": _require(_settings().openai_api_key, "OPENAI_API_KEY"),
        },
    },
    "gemini": {
        "default_model": "gemini-1.5-flash",
        "package": "langchain_google_genai",
        "class": "ChatGoogleGenerativeAI",
        "kwargs": lambda model: {
            "model": model,
            "google_api_key": _require(_settings().google_api_key, "GOOGLE_API_KEY"),
        },
    },
    "nebius": {
        "default_model": "meta-llama/Meta-Llama-3.1-70B-Instruct",
        "package": "langchain_openai",
        "class": "ChatOpenAI",
        "kwargs": lambda model: {
            "model": model,
            "api_key": _require(_settings().nebius_api_key, "NEBIUS_API_KEY"),
            "base_url": "https://api.studio.nebius.ai/v1/",
        },
    },
    "ollama": {
        "default_model": "llama3",
        "package": "langchain_ollama",
        "class": "ChatOllama",
        "kwargs": lambda model: {
            "model": model,
            "base_url": _settings().ollama_base_url,
        },
    },
}