"""Pydantic schemas and data validation models for AgriAssist backend endpoints.

Covers speech recognition (ASR), text preprocessing, natural language understanding (NLU),
Gemini agricultural advisory, and full pipeline input/output structures.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Speech Recognition (ASR) Schemas
# ---------------------------------------------------------------------------

class TranscribeResponse(BaseModel):
    """Response schema for speech-to-text transcription."""

    text: str = Field(..., description="Recognized text transcribed from audio")
    language: str = Field(..., description="Language code requested/detected ('hi' or 'kn')")
    model_used: str = Field(..., description="Hugging Face model identifier used for inference")
    duration_seconds: Optional[float] = Field(
        default=None, description="Audio duration in seconds if measured"
    )


# ---------------------------------------------------------------------------
# Preprocessing Schemas
# ---------------------------------------------------------------------------

class PreprocessRequest(BaseModel):
    """Request payload for text normalization and preprocessing."""

    text: str = Field(..., min_length=1, description="Raw input text in Hindi or Kannada")
    language: str = Field(
        default="hi",
        pattern="^(hi|kn)$",
        description="Language code: 'hi' for Hindi, 'kn' for Kannada",
    )


class PreprocessResponse(BaseModel):
    """Response payload containing original and cleaned text."""

    original: str = Field(..., description="Raw user input text prior to cleaning")
    preprocessed: str = Field(..., description="Normalized and cleaned text")
    language: str = Field(..., description="Language code processed")


# ---------------------------------------------------------------------------
# Natural Language Understanding (NLU) Schemas
# ---------------------------------------------------------------------------

class IntentResult(BaseModel):
    """Detected user intent."""

    label: str = Field(
        ...,
        description="Intent class label (e.g., disease_identification, pesticide_recommendation)",
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence score for the predicted intent",
    )
    method: str = Field(
        default="rule-based",
        description="Method used for classification (rule-based baseline)",
    )


class EntityResult(BaseModel):
    """Extracted agricultural entity."""

    entity: str = Field(
        ...,
        description="Entity type label (e.g., crop_name, disease_name, symptom, pesticide)",
    )
    value: str = Field(..., description="Extracted entity text span")
    start: Optional[int] = Field(
        default=None, description="Start character offset in normalized text"
    )
    end: Optional[int] = Field(
        default=None, description="End character offset in normalized text"
    )
    confidence: Optional[float] = Field(
        default=1.0, ge=0.0, le=1.0, description="Extraction confidence score"
    )


class IndicBERTStatus(BaseModel):
    """Status and metadata regarding IndicBERT embedding representation."""

    model_loaded: bool = Field(..., description="Whether IndicBERT is loaded in memory")
    model_name: str = Field(..., description="Model identifier from Hugging Face Hub")
    device: str = Field(..., description="Compute device hosting the model ('cuda' or 'cpu')")
    embedding_dim: Optional[int] = Field(
        default=None, description="Dimension of output embeddings (768 for IndicBERT)"
    )
    error: Optional[str] = Field(
        default=None, description="Error details if model initialization failed"
    )


class NLUResult(BaseModel):
    """Combined NLU output containing intent, entities, and model notes."""

    intent: IntentResult = Field(..., description="Predicted query intent")
    entities: List[EntityResult] = Field(
        default_factory=list, description="List of recognized agricultural entities"
    )
    method_note: str = Field(
        default="Preliminary baseline - not fine-tuned IndicBERT",
        description="Explanatory note on NLU methodology",
    )
    indicbert_status: IndicBERTStatus = Field(
        ..., description="Current operational status of IndicBERT model"
    )


class AnalyzeRequest(BaseModel):
    """Request payload for text preprocessing and NLU analysis."""

    text: str = Field(..., min_length=1, description="Raw query text from farmer")
    language: str = Field(
        default="hi",
        pattern="^(hi|kn)$",
        description="Language code: 'hi' for Hindi, 'kn' for Kannada",
    )


class AnalyzeResponse(BaseModel):
    """Response payload for text preprocessing and NLU analysis."""

    original: str = Field(..., description="Original input text")
    preprocessed: str = Field(..., description="Normalized text used for NLU")
    language: str = Field(..., description="Language code")
    nlu: NLUResult = Field(..., description="Intent and entity extraction results")


# ---------------------------------------------------------------------------
# Agricultural Advisory Schemas
# ---------------------------------------------------------------------------

class AdvisoryResponse(BaseModel):
    """Structured agricultural advisory sections."""

    assessment: Optional[str] = Field(
        default=None, description="Evaluation of the farmer's query and crop symptoms"
    )
    recommendations: List[str] = Field(
        default_factory=list,
        description="Concrete, farmer-friendly actionable recommendations",
    )
    next_steps: List[str] = Field(
        default_factory=list,
        description="Suggested immediate monitoring, care, or follow-up actions",
    )
    safety_note: Optional[str] = Field(
        default=None,
        description="Cautionary guidance regarding chemicals, dosage, and local KVK consult",
    )
    raw_text: str = Field(
        ..., description="Complete raw advisory response generated by Gemini"
    )


# ---------------------------------------------------------------------------
# End-to-End Advisory Query Schemas
# ---------------------------------------------------------------------------

class QueryRequest(BaseModel):
    """Request payload for full end-to-end pipeline."""

    text: str = Field(..., min_length=1, description="User query in Hindi or Kannada")
    language: str = Field(
        default="hi",
        pattern="^(hi|kn)$",
        description="Language code ('hi' or 'kn')",
    )


class QueryResponse(BaseModel):
    """End-to-end response combining preprocessing, NLU analysis, and Gemini advisory."""

    original: str = Field(..., description="Original raw query")
    preprocessed: str = Field(..., description="Preprocessed query text")
    language: str = Field(..., description="Language code")
    intent: IntentResult = Field(..., description="Classified intent")
    entities: List[EntityResult] = Field(
        default_factory=list, description="Extracted agricultural entities"
    )
    indicbert_status: IndicBERTStatus = Field(
        ..., description="IndicBERT status and availability"
    )
    advisory: AdvisoryResponse = Field(
        ..., description="Structured agricultural advisory"
    )
    raw_advisory: str = Field(
        ..., description="Raw text response from the advisory model"
    )


# ---------------------------------------------------------------------------
# Health and Diagnostics Schemas
# ---------------------------------------------------------------------------

class HealthResponse(BaseModel):
    """System health check and diagnostic status."""

    status: str = Field(default="ok", description="Overall backend health state")
    version: str = Field(..., description="Application version")
    environment: str = Field(..., description="Execution environment")
    device: str = Field(..., description="Detected hardware compute device")
    supported_languages: List[str] = Field(
        default_factory=lambda: ["hi", "kn"],
        description="Supported Indian languages",
    )
    models: dict = Field(
        default_factory=dict, description="Configuration map of ML models"
    )
