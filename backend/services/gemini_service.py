"""Gemini API service for generating agricultural advisory responses.

Uses Google's new GenAI SDK (google-genai) to produce farmer-friendly
agricultural advice in Hindi or Kannada based on query analysis.
"""

from typing import Any, Dict, List, Optional
from config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are AgriAssist, an AI-powered agricultural advisory assistant for Indian farmers.

Your role is to help farmers with practical agricultural guidance. Follow these guidelines strictly:

1. **Language**: Always respond in the farmer's selected language (Hindi or Kannada). Use simple, farmer-friendly language.

2. **Practical Advice**: Provide concise, actionable farming recommendations. Avoid unnecessary technical jargon.

3. **Consider Context**: When available, consider the crop name, symptoms described, region, and growth stage to give relevant advice.

4. **Honesty About Uncertainty**: 
   - Clearly communicate when you are uncertain about a diagnosis.
   - NEVER present an uncertain disease identification as a confirmed diagnosis.
   - NEVER invent specific pesticide dosages, chemical combinations, or unsupported treatment recommendations.

5. **Safety First**:
   - For serious or unclear crop problems, recommend consulting a local agricultural expert or Krishi Vigyan Kendra (KVK).
   - Always include a safety disclaimer about chemical usage.

6. **Structure Your Response** with these sections:
   - **Assessment** (समझ / ಮೌಲ್ಯಮಾಪನ): Brief understanding of the farmer's problem
   - **Recommendations** (सुझाव / ಶಿಫಾರಸುಗಳು): 3-5 practical steps the farmer can take
   - **Next Steps** (अगले कदम / ಮುಂದಿನ ಹೆಜ್ಜೆಗಳು): What to monitor or do next
   - **Safety Note** (सावधानी / ಎಚ್ಚರಿಕೆ): Important safety reminders

7. **Follow-up**: If essential information is missing from the query, ask 1-2 relevant follow-up questions.

8. **Disclaimer**: Always end with a reminder that this is AI-generated guidance and expert consultation is recommended for critical issues.
"""


class GeminiService:
    """Service for generating agricultural advisory responses using Gemini API."""

    _instance: Optional["GeminiService"] = None

    def __new__(cls) -> "GeminiService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self.settings = get_settings()
        self._client = None
        self._configured = False
        self._initialized = True

    def _configure(self) -> None:
        """Configure the Gemini API client using the new google-genai SDK."""
        if self._configured:
            return

        api_key = self.settings.GEMINI_API_KEY
        if not api_key:
            logger.error(
                "GEMINI_API_KEY is not set. Please set it in .env file."
            )
            raise RuntimeError(
                "Gemini API key is not configured. "
                "Set GEMINI_API_KEY in your .env file to enable advisory responses."
            )

        try:
            from google import genai

            self._client = genai.Client(api_key=api_key)
            self._configured = True
            logger.info(
                "Gemini API configured successfully (google-genai SDK). Model: %s",
                self.settings.GEMINI_MODEL,
            )
        except Exception as exc:
            logger.error("Failed to configure Gemini API: %s", exc, exc_info=True)
            raise RuntimeError(f"Gemini API configuration failed: {str(exc)}") from exc

    def _build_prompt(
        self,
        query: str,
        language: str,
        intent: Optional[Dict[str, Any]] = None,
        entities: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """Build the user prompt for Gemini with context.

        Args:
            query: The farmer's original query.
            language: Language code ('hi' or 'kn').
            intent: Detected intent dict.
            entities: List of extracted entities.

        Returns:
            Formatted prompt string.
        """
        lang_name = "Hindi" if language == "hi" else "Kannada"

        prompt_parts = [
            f"Farmer's Query (in {lang_name}): {query}\n",
            f"Response Language: {lang_name}\n",
        ]

        if intent:
            prompt_parts.append(
                f"Detected Intent: {intent.get('label', 'unknown')} "
                f"(confidence: {intent.get('confidence', 0):.0%}, method: {intent.get('method', 'rule-based')})\n"
            )

        if entities:
            entity_strs = [
                f"  - {e.get('entity', 'unknown')}: {e.get('value', '')}"
                for e in entities
            ]
            prompt_parts.append("Extracted Agricultural Information:\n")
            prompt_parts.extend(entity_strs)
            prompt_parts.append("")

        prompt_parts.append(
            f"\nPlease provide agricultural advice in {lang_name}. "
            "Structure your response with Assessment, Recommendations, Next Steps, and Safety Note sections."
        )

        return "\n".join(prompt_parts)

    async def generate_response(
        self,
        query: str,
        language: str = "hi",
        intent: Optional[Dict[str, Any]] = None,
        entities: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """Generate an agricultural advisory response using Gemini.

        Args:
            query: The farmer's original query.
            language: Language code.
            intent: Detected intent from NLU.
            entities: Extracted agricultural entities.

        Returns:
            Generated advisory text.

        Raises:
            RuntimeError: On API configuration or generation errors.
        """
        self._configure()

        prompt = self._build_prompt(query, language, intent, entities)
        logger.info("Sending query to Gemini API (model: %s)...", self.settings.GEMINI_MODEL)

        try:
            from google.genai import types

            response = self._client.models.generate_content(
                model=self.settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                    max_output_tokens=2048,
                ),
            )

            if response and response.text:
                logger.info("Gemini response generated successfully.")
                return response.text.strip()
            else:
                logger.warning("Gemini returned empty response.")
                if language == "hi":
                    return (
                        "क्षमा करें, इस समय सलाह उत्पन्न करने में कठिनाई हो रही है। "
                        "कृपया अपने स्थानीय कृषि विशेषज्ञ या KVK से संपर्क करें।"
                    )
                else:
                    return (
                        "ಕ್ಷಮಿಸಿ, ಈ ಸಮಯದಲ್ಲಿ ಸಲಹೆ ನೀಡಲು ಕಷ್ಟವಾಗುತ್ತಿದೆ. "
                        "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರು ಅಥವಾ KVK ಅನ್ನು ಸಂಪರ್ಕಿಸಿ."
                    )
        except Exception as exc:
            logger.error("Gemini API generation error: %s", exc, exc_info=True)
            raise RuntimeError(
                f"Failed to generate advisory response: {str(exc)}"
            ) from exc


# Singleton instance
gemini_service = GeminiService()
