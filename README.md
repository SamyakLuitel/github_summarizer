# GitHub Repo Summarizer

A FastAPI-based service that automatically generates intelligent summaries of GitHub repositories using LLMs (Large Language Models).

## Features

✨ **Key Capabilities:**
- Summarize GitHub repositories with a single API call
- Support for multiple LLM providers (Claude, OpenAI, Google Gemini, Nebius, Ollama)
- Extracts repository metadata (stars, forks, primary language, topics, license)
- Supports multiple programming languages
- Includes recent commit history analysis
- Comprehensive error handling and logging
- Built-in API documentation with Swagger UI

## Requirements

- Python 3.13+
- FastAPI
- LangChain
- HTTPx

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd github_summarizer
```

### 2. Install dependencies

Using `uv` (recommended):

```bash
uv sync
```

Or using `pip`:

```bash
pip install -e .
```

### 3. Set up environment variables

Create a `.env` file in the root directory:

```env
# LLM Provider configuration
LLM_PROVIDER=claude  # Options: claude, openai, gemini, nebius, ollama
LLM_MODEL=claude-opus-4-5

# API Keys (choose based on your provider)
ANTHROPIC_API_KEY=your_anthropic_api_key
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
NEBIUS_API_KEY=your_nebius_api_key

# For Ollama (local)
OLLAMA_BASE_URL=http://localhost:11434
```

## Usage

### Running the Server

Start the FastAPI development server:

```bash
fastapi dev src/github_summarizer/main.py
```

The server will be available at `http://localhost:8000`

#### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

Returns server status.

**Response:**
```json
{
  "status": "ok"
}
```

#### 2. List Available Providers

```bash
GET /providers
```

Get all available LLM providers and their default models.

**Response:**
```json
{
  "providers": [
    {
      "provider": "claude",
      "default_model": "claude-opus-4-5"
    },
    {
      "provider": "openai",
      "default_model": "gpt-4o"
    }
  ]
}
```

#### 3. Summarize Repository

```bash
POST /summarize
```

Summarize a GitHub repository.

**Request Body:**
```json
{
  "url": "https://github.com/user/repo",
  "provider": "claude",
  "model": "claude-opus-4-5",
  "include_languages": true,
  "include_recent_commits": true
}
```

**Parameters:**
- `url` (required): GitHub repository URL
- `provider` (optional): LLM provider (default from env)
- `model` (optional): Specific model to use (default from env)
- `include_languages`: Include programming languages analysis
- `include_recent_commits`: Include recent commit history

**Response:**
```json
{
  "repo": "user/repo",
  "summary": "This is an amazing project...",
  "provider_used": "claude",
  "model_used": "claude-opus-4-5",
  "stars": 1250,
  "forks": 320,
  "open_issues": 45,
  "primary_language": "Python",
  "topics": ["python", "api", "fastapi"],
  "license": "MIT"
}
```

**Error Responses:**
- `404`: Repository not found or private
- `429`: GitHub API rate limit reached
- `502`: API error or network issue

### Example Usage with cURL

```bash
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://github.com/fastapi/fastapi",
    "provider": "claude"
  }'
```

### Example Usage with Python

```python
import httpx
import asyncio

async def summarize_repo():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/summarize",
            json={
                "url": "https://github.com/fastapi/fastapi",
                "provider": "claude"
            }
        )
        return response.json()

# Run
result = asyncio.run(summarize_repo())
print(result['summary'])
```

## Testing

### Install test dependencies

```bash
uv pip install pytest pytest-asyncio pytest-cov pytest-mock
```

### Run all tests

```bash
uv run pytest test/ -v
```

### Run with coverage report

```bash
uv run pytest test/ --cov=src/github_summarizer --cov-report=html
```

### Run specific test

```bash
uv run pytest test/test_models.py::TestSummarizeRequest::test_valid_request -v
```

### Test Coverage

The project includes 22 comprehensive tests:
- **11 Model Tests**: Validation of request/response schemas
- **11 API Tests**: Endpoint functionality and error handling

## Project Structure

```
github_summarizer/
├── src/github_summarizer/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── model.py             # Pydantic models for request/response
│   ├── config.py            # Configuration and settings
│   ├── github.py            # GitHub API interaction
│   ├── prompts.py           # LLM prompt templates
│   └── llm/
│       ├── __init__.py
│       ├── llm_factory.py   # LLM factory pattern
│       └── provider.py      # Provider configurations
├── test/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── test_models.py       # Model validation tests
│   └── test_api.py          # API endpoint tests
├── pyproject.toml           # Project dependencies
├── pytest.ini               # Pytest configuration
├── README.md                # This file
└── .gitignore               # Git ignore rules
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | Default LLM provider | `claude` |
| `LLM_MODEL` | Default model for provider | `None` |
| `ANTHROPIC_API_KEY` | Anthropic API key | `None` |
| `OPENAI_API_KEY` | OpenAI API key | `None` |
| `GOOGLE_API_KEY` | Google Gemini API key | `None` |
| `NEBIUS_API_KEY` | Nebius API key | `None` |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |

## Supported LLM Providers

| Provider | Default Model | Requires API Key |
|----------|--------------|-----------------|
| Claude (Anthropic) | claude-opus-4-5 | Yes |
| OpenAI | gpt-4o | Yes |
| Google Gemini | gemini-1.5-flash | Yes |
| Nebius | meta-llama/Meta-Llama-3.1-70B-Instruct | Yes |
| Ollama | Depends on local setup | No |

## Logging

The application includes comprehensive logging for debugging and monitoring:

- 🚀 Server startup events
- 📝 Request details
- 🔧 LLM initialization
- 🔍 Repository data gathering
- 💬 LLM API calls
- ❌ Error tracking

Logs are displayed in the console with timestamps and severity levels.

## Development

### Running in Development Mode

```bash
fastapi dev src/github_summarizer/main.py
```

This enables:
- Hot reload on file changes
- Automatic documentation refresh
- Debug mode

### Code Style

The project follows PEP 8 guidelines. Format code with:

```bash
uv pip install black
black src/github_summarizer/
```

### Linting

Check code quality with:

```bash
uv pip install ruff
ruff check src/github_summarizer/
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
echo $ANTHROPIC_API_KEY  # or appropriate key variable
```

### `404 Repository not found`

Ensure:
- The repository URL is correct
- The repository is public
- GitHub is accessible

### Rate Limiting (429 Error)

GitHub and LLM providers have rate limits. Wait before retrying or use authenticated requests.

## Performance Considerations

- Repository data fetching: ~1-3 seconds
- LLM summarization: ~2-10 seconds (depending on model)
- Total request time: ~3-13 seconds

## License

MIT

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues, questions, or suggestions, please open an issue on the repository.
