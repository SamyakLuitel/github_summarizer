from typing import Optional
import re
from pydantic import BaseModel, field_validator

from github_summarizer.config import settings
from github_summarizer.llm.llm_factory import LLMFactory

class SummarizeRequest(BaseModel):
    url: str
    provider: str = settings.llm_provider
    model: Optional[str] = settings.llm_model
    include_languages: bool = True
    include_recent_commits: bool = True

    @field_validator("url")
    @classmethod
    def validate_github_url(cls, v: str) -> str:
        if not re.match(r"^https?://github\.com/[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+/?$", v.strip()):
            raise ValueError("Must be a valid GitHub repository URL.")
        return v.strip()

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, v: str) -> str:
        supported = LLMFactory.available_providers()
        if v.lower() not in supported:
            raise ValueError(f"Unknown provider {v!r}. Supported: {', '.join(supported)}")
        return v.lower()


class RepoSummary(BaseModel):
    repo: str
    summary: str
    provider_used: str
    model_used: str
    stars: int
    forks: int
    open_issues: int
    primary_language: Optional[str]
    topics: list[str]
    license: Optional[str]