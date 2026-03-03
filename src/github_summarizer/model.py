from typing import Optional
import re
from github_summarizer.githubUtils import parse_owner_repo
from pydantic import BaseModel, field_validator

from github_summarizer.config import settings
from github_summarizer.llm.llm_factory import LLMFactory


class SummarizeRequest(BaseModel):
    github_url: str

    @field_validator("github_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        try:
            parse_owner_repo(v)
        except ValueError:
            raise ValueError(
                "Must be a valid public GitHub repository URL, "
                "e.g. https://github.com/owner/repo"
            )
        return v.strip()



class ErrorResponse(BaseModel):
    status: str = "error"
    message: str


class SummarizeResponse(BaseModel):
    summary: str
    technologies: list[str]
    structure: str
