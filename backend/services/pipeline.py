"""End-to-end pipeline orchestrator for AgriAssist.

Coordinates: Text Preprocessing → IndicBERT Embeddings → Rule-based NLU → Gemini Advisory.
"""

from typing import Any, Dict
from services.preprocessing import preprocessor
from services.nlu_service import indicbert_service, rule_based_nlu
from services.gemini_service import gemini_service
from utils.logger import get_logger

logger = get_logger(__name__)


class PipelineService:
    """Orchestrates the complete AgriAssist processing pipeline."""

    async def process_query(self, text: str, language: str = "hi") -> Dict[str, Any]:
        """Run the full pipeline: preprocess → NLU → Gemini.

        Args:
            text: Raw farmer query text.
            language: Language code ('hi' or 'kn').

        Returns:
            Dict with all intermediate and final results.
        """
        logger.info("Pipeline started for lang=%s, text='%s...'", language, text[:50])

        # Step 1: Preprocess
        prep_result = preprocessor.preprocess(text, language)
        logger.info("Step 1/4: Preprocessing complete.")

        # Step 2: IndicBERT embeddings (best-effort, non-blocking)
        indicbert_status = indicbert_service.get_status()
        try:
            indicbert_service.get_embeddings(prep_result["preprocessed"])
            logger.info("Step 2/4: IndicBERT embeddings generated.")
        except Exception as exc:
            logger.warning("Step 2/4: IndicBERT embedding failed (non-critical): %s", exc)

        # Step 3: Rule-based NLU
        nlu_result = rule_based_nlu.analyze(prep_result["preprocessed"], language)
        logger.info("Step 3/4: Rule-based NLU complete.")

        # Step 4: Gemini advisory
        try:
            advisory_text = await gemini_service.generate_response(
                query=prep_result["original"],
                language=language,
                intent=nlu_result["intent"],
                entities=nlu_result["entities"],
            )
            logger.info("Step 4/4: Gemini advisory generated.")
        except Exception as exc:
            logger.error("Step 4/4: Gemini advisory failed: %s", exc)
            if language == "hi":
                advisory_text = (
                    f"सलाह उत्पन्न करने में त्रुटि: {str(exc)}\n\n"
                    "कृपया अपने स्थानीय कृषि विशेषज्ञ या कृषि विज्ञान केंद्र (KVK) से संपर्क करें।"
                )
            else:
                advisory_text = (
                    f"ಸಲಹೆ ನೀಡಲು ದೋಷ: {str(exc)}\n\n"
                    "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರು ಅಥವಾ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರ (KVK) ಅನ್ನು ಸಂಪರ್ಕಿಸಿ."
                )

        # Build advisory response structure
        advisory_response = {
            "raw_text": advisory_text,
            "assessment": None,
            "recommendations": [],
            "next_steps": [],
            "safety_note": None,
        }

        return {
            "original": prep_result["original"],
            "preprocessed": prep_result["preprocessed"],
            "language": language,
            "intent": nlu_result["intent"],
            "entities": nlu_result["entities"],
            "indicbert_status": indicbert_status,
            "advisory": advisory_response,
            "raw_advisory": advisory_text,
        }


# Singleton
pipeline_service = PipelineService()

