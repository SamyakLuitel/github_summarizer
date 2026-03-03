from __future__ import annotations
from github_summarizer.githubUtils import RepoContext

def build_prompt(ctx: RepoContext) -> str:
    # --- Directory tree (capped at 200 entries to avoid bloat) ---
    tree_lines = ctx.tree[:200]
    if len(ctx.tree) > 200:
        tree_lines.append(f"... and {len(ctx.tree) - 200} more files")
    tree_block = "\n".join(tree_lines)

    # --- File contents ---
    files_block = ""
    for f in ctx.files:
        files_block += f"\n\n### {f.path}\n```\n{f.content}\n```"

    if not files_block:
        files_block = "(no file contents available)"

    return f"""You are a senior software engineer analysing a GitHub repository.
Your job is to produce a structured JSON summary of the project.

## Repository metadata
- Name: {ctx.name}
- Description: {ctx.description or "(none provided)"}
- Primary language: {ctx.primary_language or "unknown"}
- Topics/tags: {", ".join(ctx.topics) if ctx.topics else "none"}
- Stars: {ctx.stars:,}  |  Forks: {ctx.forks:,}
- License: {ctx.license or "not specified"}

## Directory tree (filtered — binaries, lock files, and vendor dirs excluded)
```
{tree_block}
```

## Key file contents
{files_block}

---

Based on the above, respond with ONLY a valid JSON object — no markdown fences, no commentary, no extra text — in exactly this format:

{{
  "summary": "A clear 2-4 sentence description of what this project does and what problem it solves. Write for a technical audience. Be specific about the project's purpose, not generic.",
  "technologies": ["list", "of", "main", "languages", "frameworks", "and", "tools"],
  "structure": "1-3 sentences describing the project layout: where the main source code lives, how tests are organised, any notable architectural patterns visible from the file tree."
}}

Rules:
- summary: factual, specific, no filler words like "robust" or "powerful"
- technologies: include languages, major frameworks/libraries, and key tooling — 3 to 10 items
- structure: describe the actual directory layout you can see, not generic advice
"""
