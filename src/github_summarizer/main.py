from fastapi import FastAPI, HTTPException
import httpx
import base64
import logging
from github_summarizer.model import SummarizeRequest, RepoSummary
from github_summarizer.llm.llm_factory import LLMFactory, LangChainProvider
from github_summarizer.prompts import build_prompt
from github_summarizer.github import gather_repo_context
from github_summarizer.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="GitHub Repo Summarizer", version="2.0.0")

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 GitHub Repo Summarizer API starting up (v2.0.0)")
    logger.info(f"Available providers: {LLMFactory.available_providers()}")

@app.get("/health")
async def health():
    logger.info("✓ Health check called")
    return {"status": "ok"}


@app.get("/providers")
async def list_providers():
    logger.info("📋 Providers list requested")
    providers = [
        {"provider": p, "default_model": LLMFactory.default_model(p)}
        for p in LLMFactory.available_providers()
    ]
    logger.info(f"✓ Returning {len(providers)} providers")
    return {"providers": providers}


@app.post("/summarize", response_model=RepoSummary)
async def summarize(req: SummarizeRequest):
    logger.info(f"📝 Summarize request: repo={req.url}, provider={req.provider}, model={req.model}")
    
    try:
        logger.info(f"🔧 Initializing LLM provider: {req.provider}")
        llm = LangChainProvider(req.provider, model=req.model)
        logger.info(f"✓ LLM initialized: {req.provider} with model {req.model}")
    except (ValueError, RuntimeError) as exc:
        logger.error(f"❌ Failed to initialize LLM: {exc}")
        raise HTTPException(400, str(exc))

    try:
        logger.info(f"🔍 Gathering repository context from: {req.url}")
        ctx = await gather_repo_context(req.url, req.include_languages, req.include_recent_commits)
        logger.info(f"✓ Context gathered for repo: {ctx.get('name')}")
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        logger.error(f"❌ GitHub API error (status {status}): {exc}")
        if status == 404:
            raise HTTPException(404, "Repository not found or private.")
        if status == 403:
            raise HTTPException(429, "GitHub rate limit reached.")
        raise HTTPException(502, f"GitHub API error: {status}")
    except httpx.RequestError as exc:
        logger.error(f"❌ Network error while fetching repo: {exc}")
        raise HTTPException(502, f"Network error: {exc}")

    try:
        logger.info(f"💬 Calling LLM to generate summary...")
        summary_text = llm.complete(build_prompt(ctx))
        logger.info(f"✓ Summary generated successfully ({len(summary_text)} chars)")
    except Exception as exc:
        logger.error(f"❌ LLM API error: {exc}")
        raise HTTPException(502, f"{req.provider} API error: {exc}")

    logger.info(f"✅ Successfully summarized {ctx.get('name')} using {req.provider}")
    return RepoSummary(
        repo=ctx["name"], summary=summary_text,
        provider_used=llm.provider_name, model_used=llm.model,
        stars=ctx["stars"], forks=ctx["forks"], open_issues=ctx["open_issues"],
        primary_language=ctx["primary_language"], topics=ctx["topics"], license=ctx["license"],
    )


@app.get("/")
async def root():
    logger.info("📍 Root endpoint accessed")
    return {"service": "GitHub Repo Summarizer", "version": "2.0.0",
            "docs": "/docs", "supported_providers": LLMFactory.available_providers()}