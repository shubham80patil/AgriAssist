"""AgriAssist – AI-Powered Agricultural Advisory System.

FastAPI application entry point with CORS, routers, health check,
and startup initialization.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-Powered Agricultural Advisory System for Indian Farmers",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
from routers import asr, nlp, advisory  # noqa: E402

app.include_router(asr.router, prefix="/api/asr", tags=["ASR"])
app.include_router(nlp.router, prefix="/api/nlp", tags=["NLP"])
app.include_router(advisory.router, prefix="/api/advisory", tags=["Advisory"])


@app.get("/api/health", tags=["Health"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "ok",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "device": settings.MODEL_DEVICE,
        "supported_languages": settings.SUPPORTED_LANGUAGES,
        "models": {
            "asr_hindi": settings.ASR_MODEL_HI,
            "asr_kannada": settings.ASR_MODEL_KN,
            "indicbert": settings.INDICBERT_MODEL_ID,
            "gemini": settings.GEMINI_MODEL,
        },
    }


@app.on_event("startup")
async def startup_event():
    """Log configuration on startup."""
    logger.info("=" * 60)
    logger.info("  AgriAssist Backend Starting")
    logger.info("  Version: %s | Environment: %s", settings.VERSION, settings.ENVIRONMENT)
    logger.info("  Device: %s", settings.MODEL_DEVICE)
    logger.info("  ASR Hindi: %s", settings.ASR_MODEL_HI)
    logger.info("  ASR Kannada: %s", settings.ASR_MODEL_KN)
    logger.info("  IndicBERT: %s", settings.INDICBERT_MODEL_ID)
    logger.info("  Gemini Model: %s", settings.GEMINI_MODEL)
    logger.info("  Gemini API Key: %s", "configured" if settings.GEMINI_API_KEY else "NOT SET")
    logger.info("=" * 60)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )

