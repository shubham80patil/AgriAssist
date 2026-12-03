"""Advisory router – full end-to-end pipeline: preprocess → NLU → Gemini."""

from fastapi import APIRouter, HTTPException
from models.schemas import QueryRequest, QueryResponse
from services.pipeline import pipeline_service
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def get_advisory(request: QueryRequest):
    """Run the complete AgriAssist pipeline and return agricultural advice.

    Steps:
      1. Preprocess the farmer's query.
      2. Generate IndicBERT embeddings (contextual representation).
      3. Classify intent and extract entities (rule-based baseline).
      4. Generate Gemini advisory response.

    Args:
        request: QueryRequest with text and language.

    Returns:
        QueryResponse with all intermediate and final results.
    """
    try:
        result = await pipeline_service.process_query(
            text=request.text,
            language=request.language,
        )
        return QueryResponse(**result)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Advisory pipeline error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline processing failed: {str(exc)}",
        ) from exc

