# src/github_summarizer/llm_client.py
"""
LLM client — uses LangChainProvider (factory pattern) instead of the raw
OpenAI SDK directly. Provider and model are read from config so they can
be changed via environment variables without touching code.
"""

from __future__ import annotations

import json
import re

from github_summarizer.config import settings
from github_summarizer.llm.llm_factory import LangChainProvider

def _extract_json(text: str) -> dict:
    """
    Extract a JSON object from the model response.
    Handles cases where the model wraps output in markdown fences despite instructions.
    """
    # Strip markdown fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`").strip()

    # Try direct parse first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try to find the first { ... } block
    m = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if m:
        try:
            return json.loads(m.group())
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse JSON from model response:\n{text[:500]}")


def call_llm(prompt: str) -> dict:
    """
    Send prompt via the LangChain factory, return parsed dict with keys:
    summary, technologies, structure.

    Provider and model default to settings.llm_provider / settings.llm_model
    (i.e. nebius + moonshotai/Kimi-K2.5) but can be overridden per-request
    by the caller passing a different LangChainProvider.
    """
    system_instruction = (
        "You are a precise technical analyst. "
        "Always respond with valid JSON only — no markdown, no explanation."
    )

    # Prepend the system instruction into the user prompt since LangChain's
    # with_config doesn't carry a system message — we inject it at the top.
    full_prompt = f"{system_instruction}\n\n{prompt}"

    provider = LangChainProvider(
        provider=settings.llm_provider,
        model=settings.llm_model,
    )

    raw = provider.complete(full_prompt, max_tokens=1024)
    result = _extract_json(raw)

    # Normalise: ensure all expected keys exist with correct types
    return {
        "summary": str(result.get("summary", "")).strip(),
        "technologies": list(result.get("technologies", [])),
        "structure": str(result.get("structure", "")).strip(),
    }