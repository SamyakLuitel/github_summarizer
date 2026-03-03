import pytest
from unittest.mock import patch, AsyncMock, Mock
import httpx


class TestHealthEndpoint:
    """Test health check endpoint"""

    def test_health_check(self, client):
        """Test /health endpoint returns ok"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestRootEndpoint:
    """Test root endpoint"""

    def test_root_endpoint(self, client):
        """Test / endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert data["service"] == "GitHub Repo Summarizer"
        assert "version" in data
        assert "docs" in data
        assert "supported_providers" in data


class TestProvidersEndpoint:
    """Test providers list endpoint"""

    def test_list_providers(self, client):
        """Test /providers endpoint returns available providers"""
        response = client.get("/providers")
        assert response.status_code == 200
        data = response.json()
        assert "providers" in data
        assert isinstance(data["providers"], list)
        assert len(data["providers"]) > 0


class TestSummarizeEndpoint:
    """Test summarize endpoint"""

    @patch("github_summarizer.main.LangChainProvider")
    @patch("github_summarizer.main.fetch_repo_context", new_callable=AsyncMock)
    async def test_successful_summarize(
        self,
        mock_gather,
        mock_llm_class,
        client,
        mock_llm_provider,
        mock_repo_context,
        sample_summarize_request
    ):
        """Test successful repository summarization"""
        # Setup mocks
        mock_llm_class.return_value = mock_llm_provider
        mock_gather.return_value = mock_repo_context

        response = client.post("/summarize", json=sample_summarize_request)

        assert response.status_code == 200
        data = response.json()
        assert data["repo"] == "user/repo"
        assert data["summary"] == "This is a test summary."
        assert data["provider_used"] == "claude"
        assert data["model_used"] == "claude-opus-4-5"
        assert data["stars"] == 100

    @patch("github_summarizer.main.LangChainProvider")
    def test_invalid_provider(self, mock_llm_class, client):
        """Test request with invalid provider"""
        response = client.post(
            "/summarize",
            json={
                "url": "https://github.com/user/repo",
                "provider": "invalid_llm"
            }
        )
        assert response.status_code == 422  # Validation error

    @patch("github_summarizer.main.LangChainProvider")
    def test_invalid_repo_url(self, mock_llm_class, client):
        """Test request with invalid repository URL"""
        response = client.post(
            "/summarize",
            json={
                "url": "not-a-valid-url",
                "provider": "claude"
            }
        )
        assert response.status_code == 422  # Validation error

    @patch("github_summarizer.main.LangChainProvider")
    def test_llm_initialization_error(self, mock_llm_class, client, sample_summarize_request):
        """Test error handling for LLM initialization failure"""
        mock_llm_class.side_effect = ValueError("Invalid API key")

        response = client.post("/summarize", json=sample_summarize_request)

        assert response.status_code == 400
        assert "Invalid API key" in response.json()["detail"]

    @patch("github_summarizer.main.fetch_repo_context", new_callable=AsyncMock)
    @patch("github_summarizer.main.LangChainProvider")
    def test_github_not_found_error(
        self,
        mock_llm_class,
        mock_gather,
        client,
        mock_llm_provider,
        sample_summarize_request
    ):
        """Test error when GitHub repository not found"""
        mock_llm_class.return_value = mock_llm_provider

        # Create a mock response with 404 status
        response = Mock()
        response.status_code = 404
        mock_gather.side_effect = httpx.HTTPStatusError(
            "Not found",
            request=Mock(),
            response=response
        )

        resp = client.post("/summarize", json=sample_summarize_request)
        assert resp.status_code == 404
        assert "not found or private" in resp.json()["detail"].lower()

    @patch("github_summarizer.main.fetch_repo_context", new_callable=AsyncMock)
    @patch("github_summarizer.main.LangChainProvider")
    def test_github_rate_limit_error(
        self,
        mock_llm_class,
        mock_gather,
        client,
        mock_llm_provider,
        sample_summarize_request
    ):
        """Test error when GitHub rate limit is reached"""
        mock_llm_class.return_value = mock_llm_provider

        # Create a mock response with 403 status
        response = Mock()
        response.status_code = 403
        mock_gather.side_effect = httpx.HTTPStatusError(
            "Rate limited",
            request=Mock(),
            response=response
        )

        resp = client.post("/summarize", json=sample_summarize_request)
        assert resp.status_code == 429

    @patch("github_summarizer.main.fetch_repo_context", new_callable=AsyncMock)
    @patch("github_summarizer.main.LangChainProvider")
    def test_network_error(
        self,
        mock_llm_class,
        mock_gather,
        client,
        mock_llm_provider,
        sample_summarize_request
    ):
        """Test error handling for network failures"""
        mock_llm_class.return_value = mock_llm_provider
        mock_gather.side_effect = httpx.RequestError("Connection failed")

        resp = client.post("/summarize", json=sample_summarize_request)
        assert resp.status_code == 502
        assert "Network error" in resp.json()["detail"]

    @patch("github_summarizer.main.build_prompt")
    @patch("github_summarizer.main.fetch_repo_context", new_callable=AsyncMock)
    @patch("github_summarizer.main.LangChainProvider")
    def test_llm_api_error(
        self,
        mock_llm_class,
        mock_gather,
        mock_prompt,
        client,
        mock_llm_provider,
        mock_repo_context,
        sample_summarize_request
    ):
        """Test error handling for LLM API failures"""
        mock_llm_class.return_value = mock_llm_provider
        mock_gather.return_value = mock_repo_context
        mock_llm_provider.complete.side_effect = Exception("API rate limit exceeded")

        resp = client.post("/summarize", json=sample_summarize_request)
        assert resp.status_code == 502
        assert "API error" in resp.json()["detail"]
