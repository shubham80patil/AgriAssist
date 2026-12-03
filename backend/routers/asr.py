"""ASR (Automatic Speech Recognition) router for voice transcription."""

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from models.schemas import TranscribeResponse
from services.asr_service import asr_service
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(
    file: UploadFile = File(..., description="Audio file (WAV, WEBM, OGG, MP3)"),
    language: str = Form(default="hi", description="Language code: 'hi' or 'kn'"),
):
    """Transcribe speech audio to text using Whisper Small Vaani models.

    Args:
        file: Uploaded audio file.
        language: Target language code ('hi' for Hindi, 'kn' for Kannada).

    Returns:
        TranscribeResponse with transcribed text and metadata.
    """
    lang = language.lower().strip()
    if lang not in ("hi", "kn"):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language '{language}'. Use 'hi' (Hindi) or 'kn' (Kannada).",
        )

    # Read audio bytes
    try:
        audio_bytes = await file.read()
    except Exception as exc:
        logger.error("Failed to read uploaded audio file: %s", exc)
        raise HTTPException(status_code=400, detail="Failed to read audio file.") from exc

    if not audio_bytes or len(audio_bytes) < 100:
        raise HTTPException(status_code=400, detail="Audio file is empty or too small.")

    # Run transcription
    try:
        result = asr_service.transcribe(audio_bytes, language=lang)
        return TranscribeResponse(**result)
    except ValueError as exc:
        logger.warning("ASR input error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.error("ASR runtime error: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Unexpected ASR error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500, detail="An unexpected error occurred during transcription."
        ) from exc

