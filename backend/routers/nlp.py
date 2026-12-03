"""NLP router for text preprocessing and NLU analysis."""

from fastapi import APIRouter, HTTPException
from models.schemas import (
    PreprocessRequest,
    PreprocessResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    NLUResult,
)
from services.preprocessing import preprocessor
from services.nlu_service import indicbert_service, rule_based_nlu
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/preprocess", response_model=PreprocessResponse)
async def preprocess_text(request: PreprocessRequest):
    """Preprocess input text: normalize unicode, whitespace, punctuation.

    Args:
        request: PreprocessRequest with text and language.

    Returns:
        PreprocessResponse with original and preprocessed text.
    """
    try:
        result = preprocessor.preprocess(request.text, request.language)
        return PreprocessResponse(**result)
    except Exception as exc:
        logger.error("Preprocessing error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_text(request: AnalyzeRequest):
    """Full NLP analysis: preprocessing + IndicBERT embeddings + rule-based NLU.

    Args:
        request: AnalyzeRequest with text and language.

    Returns:
        AnalyzeResponse with preprocessing results and NLU analysis.
    """
    try:
        # Step 1: Preprocess
        prep_result = preprocessor.preprocess(request.text, request.language)

        # Step 2: IndicBERT embeddings (best effort)
        indicbert_status = indicbert_service.get_status()
        try:
            indicbert_service.get_embeddings(prep_result["preprocessed"])
        except Exception as emb_err:
            logger.warning("IndicBERT embedding generation failed: %s", emb_err)

        # Step 3: Rule-based NLU
        nlu_result = rule_based_nlu.analyze(
            prep_result["preprocessed"], request.language
        )

        return AnalyzeResponse(
            original=prep_result["original"],
            preprocessed=prep_result["preprocessed"],
            language=request.language,
            nlu=NLUResult(
                intent=nlu_result["intent"],
                entities=nlu_result["entities"],
                method_note="Preliminary baseline – not fine-tuned IndicBERT",
                indicbert_status=indicbert_status,
            ),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Analysis pipeline error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc)) from exc

