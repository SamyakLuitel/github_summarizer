# GitHub Summarizer

## Overview
A Python project for summarizing GitHub repositories.

## Installation

### Clone the repository:
```bash
git clone <repository-url>
cd github_summarizer
```

## Configuration

Set up your GitHub token in a `.env` file:
```
GITHUB_TOKEN=your_token_here
```

## Requirements
- Python 3.8+


## Development

### Running in Development Mode

```bash
fastapi dev src/github_summarizer/main.py
```

This enables:
- Hot reload on file changes
- Automatic documentation refresh
- Debug mode

## Example Usage with cURL

```bash
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/fastapi/fastapi"
  }'
```

## Troubleshooting

### `ModuleNotFoundError: No module named 'fastapi'`

Make sure to install dependencies:
```bash
uv sync
```

### `401 Unauthorized` from LLM API

Check that your API key is correctly set in `.env`:
```bash
echo $NEBIUS_API_KEY  # or appropriate key variable
```

### `404 Repository not found`

Ensure:
- The repository URL is correct
- The repository is public
- GitHub is accessible

### Rate Limiting (429 Error)

GitHub and LLM providers have rate limits. Wait before retrying or use authenticated requests.


## Provider abstraction — LangChain factory
The LLM call goes through a LangChainProvider factory rather than being hardcoded to one SDK. Adding a new provider (or switching from Nebius to OpenAI for testing) is a one-line change in .env

## Repository content strategy
The core challenge is that repositories can be arbitrarily large but LLMs have a fixed context window. The approach here has four steps:
1. Filter aggressively before fetching anything.
Binary files, lock files, generated directories (node_modules/, __pycache__/, dist/), and large data files are excluded entirely. These add size but zero signal about what a project does.
2. Always include the full directory tree.
Even for files whose contents we don't fetch, the LLM sees every filtered path. The shape of the tree — where source lives, how tests are organised, what config files exist — tells the model a lot about architecture without costing much context budget.
3. Prioritise files by tier before fetching.
Files are ranked: README and package manifests (pyproject.toml, package.json) first, then entry points (main.py, __init__.py), then other source files. The most informative files are fetched first, so if we hit the budget limit we've already captured the most useful content.
4. Enforce a character budget.
Total context is capped at 80,000 characters and individual files are truncated at 8,000 characters. This keeps the prompt well within the model's context window while spreading the budget across many files rather than blowing it all on one large file.


## License
MIT



