import pytest
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient
from github_summarizer.main import app


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def mock_llm_provider():
    """Mock LLM provider"""
    mock = Mock()
    mock.provider_name = "claude"
    mock.model = "claude-opus-4-5"
    mock.complete = Mock(return_value="This is a test summary.")
    return mock


@pytest.fixture
def mock_repo_context():
    """Mock GitHub repo context"""
    return {
        "name": "user/repo",
        "stars": 100,
        "forks": 25,
        "open_issues": 5,
        "primary_language": "Python",
        "topics": ["python", "api"],
        "license": "MIT",
        "description": "Test repo description",
        "url": "https://github.com/user/repo",
        "root_files": ["README.md", "setup.py"],
    }


@pytest.fixture
def sample_summarize_request():
    """Sample summarize request"""
    return {
        "url": "https://github.com/user/repo",
        "provider": "claude",
        "model": "claude-opus-4-5",
        "include_languages": True,
        "include_recent_commits": True,
    }
