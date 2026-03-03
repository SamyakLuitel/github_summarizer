# src/github_summarizer/llm/factory.py
from __future__ import annotations

import importlib
from typing import Optional

from langchain_core.messages import HumanMessage
from langchain_core.language_models.chat_models import BaseChatModel

from github_summarizer.llm.providers import _PROVIDERS


class LLMFactory:
    @staticmethod
    def create(provider: str, model: Optional[str] = None) -> BaseChatModel:
        key = provider.lower().strip()
        spec = _PROVIDERS.get(key)
        if spec is None:
            raise ValueError(f"Unknown provider {provider!r}. Supported: {', '.join(sorted(_PROVIDERS))}")

        resolved_model = model or spec["default_model"]
        try:
            module = importlib.import_module(spec["package"])
            cls = getattr(module, spec["class"])
        except ImportError:
            raise RuntimeError(f"Run: uv add {spec['package']}")

        return cls(**spec["kwargs"](resolved_model))

    @staticmethod
    def available_providers() -> list[str]:
        return sorted(_PROVIDERS)

    @staticmethod
    def default_model(provider: str) -> str:
        spec = _PROVIDERS.get(provider.lower())
        if spec is None:
            raise ValueError(f"Unknown provider {provider!r}")
        return spec["default_model"]


class LangChainProvider:
    def __init__(self, provider: str, model: Optional[str] = None):
        self._llm: BaseChatModel = LLMFactory.create(provider, model)
        self.provider_name = provider.lower()
        self.model = model or _PROVIDERS[self.provider_name]["default_model"]

    def complete(self, prompt: str, max_tokens: int = 1024) -> str:
        from github_summarizer.config import settings

        cfg = {"max_tokens": max_tokens, "temperature": float(settings.default_temperature)}
        response = (
            self._llm
            .with_config(cfg)
            .invoke([HumanMessage(content=prompt)])
        )
        return response.content.strip() 