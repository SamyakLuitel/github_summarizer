def build_prompt(ctx: dict) -> str:
    commits_block = ""
    if ctx.get("recent_commits"):
        lines = "\n".join(
            f"  - [{c['date'][:10]}] {c['author']}: {c['message']}"
            for c in ctx["recent_commits"]
        )
        commits_block = f"\nRecent commits:\n{lines}"

    langs_block = ""
    if ctx.get("languages"):
        total = sum(ctx["languages"].values()) or 1
        top = sorted(ctx["languages"].items(), key=lambda x: -x[1])[:6]
        langs_block = "\nLanguage breakdown: " + ", ".join(
            f"{lang} ({b:_d} bytes / {b / total:.0%})" for lang, b in top
        )

    return f"""You are a senior software engineer writing a concise summary of a GitHub repo.

Repository: {ctx['name']}
Description: {ctx['description']}
Stars: {ctx['stars']:,}  |  Forks: {ctx['forks']:,}  |  Open issues: {ctx['open_issues']:,}
Primary language: {ctx['primary_language'] or 'unknown'}
Topics: {', '.join(ctx['topics']) or 'none'}
License: {ctx['license'] or 'not specified'}
Created: {ctx.get('created_at','')[:10]}  |  Last updated: {ctx.get('updated_at','')[:10]}
Root files: {', '.join(ctx['root_files'][:20])}{langs_block}{commits_block}

README:
---
{ctx.get('readme', '(no README found)')}
---

Write a plain prose summary (no bullet points) covering:
1. What it is and what problem it solves (1-2 sentences)
2. Who it's for (1 sentence)
3. How it works - key technical approach and architecture (2-4 sentences)
4. Project health - activity and maintenance signals (1-2 sentences)
5. Where to start - first steps for a new user or contributor (1-2 sentences)

Under 250 words. No filler words like "robust" or "powerful".
"""