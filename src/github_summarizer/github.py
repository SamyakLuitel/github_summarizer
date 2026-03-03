from __future__ import annotations
import base64
import re
import httpx

GITHUB_API = "https://api.github.com"
_HEADERS = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}


def parse_owner_repo(url: str) -> tuple[str, str]:
    m = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if not m:
        raise ValueError(f"Cannot parse owner/repo from: {url}")
    return m.group(1), m.group(2)


async def _fetch(client: httpx.AsyncClient, url: str) -> dict:
    r = await client.get(url)
    r.raise_for_status()
    return r.json()


async def gather_repo_context(url: str, include_languages: bool = True, include_commits: bool = True) -> dict:
    owner, repo = parse_owner_repo(url)

    async with httpx.AsyncClient(headers=_HEADERS, timeout=15) as client:
        meta = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}")

        ctx: dict = {
            "name": meta.get("full_name"),
            "description": meta.get("description") or "",
            "stars": meta.get("stargazers_count", 0),
            "forks": meta.get("forks_count", 0),
            "open_issues": meta.get("open_issues_count", 0),
            "primary_language": meta.get("language"),
            "topics": meta.get("topics", []),
            "license": (meta.get("license") or {}).get("spdx_id"),
            "default_branch": meta.get("default_branch", "main"),
            "created_at": meta.get("created_at", ""),
            "updated_at": meta.get("updated_at", ""),
        }

        try:
            readme_data = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}/readme")
            ctx["readme"] = base64.b64decode(readme_data["content"]).decode("utf-8", errors="replace")[:4000]
        except httpx.HTTPStatusError:
            ctx["readme"] = ""

        if include_languages:
            try:
                ctx["languages"] = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}/languages")
            except httpx.HTTPStatusError:
                ctx["languages"] = {}

        if include_commits:
            try:
                commits = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}/commits?per_page=10")
                ctx["recent_commits"] = [
                    {"message": c["commit"]["message"].splitlines()[0],
                     "date": c["commit"]["author"]["date"],
                     "author": c["commit"]["author"]["name"]}
                    for c in commits
                ]
            except httpx.HTTPStatusError:
                ctx["recent_commits"] = []

        try:
            tree = await _fetch(client, f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{ctx['default_branch']}?recursive=0")
            ctx["root_files"] = [item["path"] for item in tree.get("tree", [])[:40]]
        except httpx.HTTPStatusError:
            ctx["root_files"] = []

    return ctx