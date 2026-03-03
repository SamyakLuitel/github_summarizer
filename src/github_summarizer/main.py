from fastapi import FastAPI, HTTPException
import httpx
import base64
import logging
from github_summarizer.model import SummarizeRequest, SummarizeResponse, ErrorResponse
from github_summarizer.llm.llm_factory import LLMFactory, LangChainProvider
from github_summarizer.prompts import build_prompt
from github_summarizer.config import settings
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from github_summarizer.llm.llm_client import call_llm
from github_summarizer.githubUtils import fetch_repo_context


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




@app.post(
    "/summarize",
    response_model=SummarizeResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def summarize(req: SummarizeRequest):
    # 1. Fetch repository content from GitHub
    try:
        ctx = await fetch_repo_context(
            req.github_url,
            max_context_chars=settings.max_context_chars,
            github_token=settings.github_token,
        )
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"status": "error", "message": str(exc)})
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 404:
            return JSONResponse(
                status_code=404,
                content={"status": "error", "message": "Repository not found. Check the URL or ensure it is public."},
            )
        if status == 403:
            return JSONResponse(
                status_code=429,
                content={"status": "error", "message": "GitHub rate limit reached. Try again in a moment."},
            )
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": f"GitHub API error (HTTP {status})."},
        )
    except httpx.RequestError as exc:
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": f"Network error contacting GitHub: {exc}"},
        )

    # Guard: empty repository
    if not ctx.tree and not ctx.files:
        return JSONResponse(
            status_code=422,
            content={"status": "error", "message": "Repository appears to be empty."},
        )

    # 2. Build prompt and call LLM
    try:
        prompt = build_prompt(ctx)
        result = call_llm(prompt)
    except RuntimeError as exc:
        # Missing API key or similar config error
        return JSONResponse(status_code=500, content={"status": "error", "message": str(exc)})
    except Exception as exc:
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": f"LLM API error: {exc}"},
        )

    return SummarizeResponse(**result)



@app.get("/")
async def root():
    logger.info("📍 Root endpoint accessed")
    return {"service": "GitHub Repo Summarizer", "version": "2.0.0",
            "docs": "/docs", "supported_providers": LLMFactory.available_providers()}



@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    messages = [str(e["msg"]) for e in exc.errors()]
    return JSONResponse(
        status_code=400,
        content={"status": "error", "message": "; ".join(messages)},
    )