import pytest
from pydantic import ValidationError
from github_summarizer.model import SummarizeRequest, RepoSummary


class TestSummarizeRequest:
    """Test cases for SummarizeRequest model"""

    def test_valid_request(self):
        """Test creating a valid SummarizeRequest"""
        req = SummarizeRequest(url="https://github.com/user/repo")
        assert req.url == "https://github.com/user/repo"
        assert req.provider == "claude"  # default
        assert req.include_languages is True
        assert req.include_recent_commits is True

    def test_url_with_trailing_slash(self):
        """Test URL normalization with trailing slash"""
        req = SummarizeRequest(url="https://github.com/user/repo/")
        assert req.url == "https://github.com/user/repo/"

    def test_invalid_url_missing_repo(self):
        """Test validation fails for incomplete GitHub URL"""
        with pytest.raises(ValidationError) as exc_info:
            SummarizeRequest(url="https://github.com/user")
        assert "Must be a valid GitHub repository URL" in str(exc_info.value)

    def test_invalid_url_not_github(self):
        """Test validation fails for non-GitHub URL"""
        with pytest.raises(ValidationError) as exc_info:
            SummarizeRequest(url="https://gitlab.com/user/repo")
        assert "Must be a valid GitHub repository URL" in str(exc_info.value)

    def test_invalid_url_no_protocol(self):
        """Test validation fails for URL without protocol"""
        with pytest.raises(ValidationError) as exc_info:
            SummarizeRequest(url="github.com/user/repo")
        assert "Must be a valid GitHub repository URL" in str(exc_info.value)

    def test_custom_provider_and_model(self):
        """Test with custom provider and model"""
        req = SummarizeRequest(
            url="https://github.com/user/repo",
            provider="openai",
            model="gpt-4o"
        )
        assert req.provider == "openai"
        assert req.model == "gpt-4o"

    def test_provider_case_insensitive(self):
        """Test provider is normalized to lowercase"""
        req = SummarizeRequest(
            url="https://github.com/user/repo",
            provider="CLAUDE"
        )
        assert req.provider == "claude"

    def test_invalid_provider(self):
        """Test validation fails for unsupported provider"""
        with pytest.raises(ValidationError) as exc_info:
            SummarizeRequest(
                url="https://github.com/user/repo",
                provider="invalid_provider"
            )
        assert "Unknown provider" in str(exc_info.value)


class TestRepoSummary:
    """Test cases for RepoSummary model"""

    def test_valid_summary(self):
        """Test creating a valid RepoSummary"""
        summary = RepoSummary(
            repo="user/repo",
            summary="This is a great project",
            provider_used="claude",
            model_used="claude-opus-4-5",
            stars=100,
            forks=25,
            open_issues=5,
            primary_language="Python",
            topics=["python", "api"],
            license="MIT"
        )
        assert summary.repo == "user/repo"
        assert summary.summary == "This is a great project"
        assert summary.provider_used == "claude"

    def test_optional_fields(self):
        """Test optional fields can be None"""
        summary = RepoSummary(
            repo="user/repo",
            summary="Summary",
            provider_used="claude",
            model_used="claude-opus-4-5",
            stars=0,
            forks=0,
            open_issues=0,
            primary_language=None,
            topics=[],
            license=None
        )
        assert summary.primary_language is None
        assert summary.license is None
        assert summary.topics == []

    def test_missing_required_fields(self):
        """Test validation fails when required fields are missing"""
        with pytest.raises(ValidationError):
            RepoSummary(repo="user/repo", summary="Summary")
