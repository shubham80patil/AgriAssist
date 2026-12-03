"""Natural Language Understanding (NLU) service for agricultural queries.

Components:
  - IndicBERTService: Lazy-loads IndicBERT for contextual embeddings (no fine-tuning).
  - RuleBasedNLU: Keyword-based intent classification and entity extraction
    using comprehensive Hindi and Kannada agricultural vocabulary.
"""

from typing import Any, Dict, List, Optional
import numpy as np

from config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


# ============================================================================
# IndicBERT Service – Contextual Embeddings Only
# ============================================================================

class IndicBERTService:
    """Loads the pretrained IndicBERT model for generating text embeddings.

    This is NOT a fine-tuned classifier. It provides contextual representations
    that can later be used as input to downstream classification heads.
    """

    _instance: Optional["IndicBERTService"] = None

    def __new__(cls) -> "IndicBERTService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self.settings = get_settings()
        self._model = None
        self._tokenizer = None
        self._model_loaded = False
        self._error: Optional[str] = None
        self._embedding_dim: Optional[int] = None
        self._initialized = True

    def _load_model(self) -> None:
        """Lazy-load IndicBERT model and tokenizer from Hugging Face."""
        if self._model_loaded or self._error:
            return

        model_id = self.settings.INDICBERT_MODEL_ID
        logger.info("Loading IndicBERT model: %s ...", model_id)

        try:
            from transformers import AutoModel, AutoTokenizer
            import torch  # noqa: F401

            self._tokenizer = AutoTokenizer.from_pretrained(
                model_id,
                cache_dir=str(self.settings.MODEL_CACHE_DIR),
            )
            self._model = AutoModel.from_pretrained(
                model_id,
                cache_dir=str(self.settings.MODEL_CACHE_DIR),
            )

            device = self.settings.MODEL_DEVICE
            if device == "cuda":
                import torch as _torch
                if _torch.cuda.is_available():
                    self._model = self._model.to(device)

            self._model.eval()
            self._embedding_dim = self._model.config.hidden_size
            self._model_loaded = True
            logger.info(
                "IndicBERT loaded successfully. Embedding dim: %d, Device: %s",
                self._embedding_dim,
                device,
            )
        except Exception as exc:
            self._error = str(exc)
            logger.error("Failed to load IndicBERT: %s", exc, exc_info=True)

    def get_embeddings(self, text: str) -> Optional[List[float]]:
        """Generate CLS-token embeddings for the input text.

        Args:
            text: Input text in Hindi or Kannada.

        Returns:
            List of floats representing the CLS embedding, or None on failure.
        """
        self._load_model()

        if not self._model_loaded:
            logger.warning("IndicBERT not loaded – cannot generate embeddings.")
            return None

        try:
            import torch

            inputs = self._tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            )
            device = next(self._model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = self._model(**inputs)

            # CLS token embedding (first token of last hidden state)
            cls_embedding = outputs.last_hidden_state[:, 0, :].squeeze().cpu().numpy()
            return cls_embedding.tolist()
        except Exception as exc:
            logger.error("Embedding generation failed: %s", exc)
            return None

    def get_status(self) -> Dict[str, Any]:
        """Return the current operational status of IndicBERT.

        Returns:
            Dictionary with model_loaded, model_name, device, embedding_dim, error.
        """
        self._load_model()
        return {
            "model_loaded": self._model_loaded,
            "model_name": self.settings.INDICBERT_MODEL_ID,
            "device": self.settings.MODEL_DEVICE,
            "embedding_dim": self._embedding_dim,
            "error": self._error,
        }


# ============================================================================
# Rule-Based NLU – Keyword Intent Classification + Entity Extraction
# ============================================================================

class RuleBasedNLU:
    """Keyword-based agricultural NLU for Hindi and Kannada.

    Provides baseline intent classification and entity extraction
    using comprehensive dictionaries. Will be replaced by fine-tuned
    IndicBERT in future versions.
    """

    def __init__(self) -> None:
        """Initialize keyword dictionaries for intents and entities."""

        # --- Intent Keywords ---
        self.intent_keywords: Dict[str, Dict[str, List[str]]] = {
            "disease_identification": {
                "hi": [
                    "रोग", "बीमारी", "संक्रमण", "पीलापन", "सूखना", "सड़न", "गलन",
                    "कालापन", "धब्बा", "झुलसा", "फफूंद", "फफोले", "मुरझाना",
                    "पत्ते पीले", "पत्ते सूख", "पत्तों पर धब्बे", "फसल खराब",
                    "कवक", "विषाणु", "जीवाणु", "ब्लाइट", "विल्ट",
                ],
                "kn": [
                    "ರೋಗ", "ಕಾಯಿಲೆ", "ಸೋಂಕು", "ಹಳದಿ", "ಒಣಗು", "ಕೊಳೆ",
                    "ಕಪ್ಪು", "ಚುಕ್ಕೆ", "ಸುಟ್ಟ", "ಬೂಸ್ಟ್", "ಬಾಡು",
                    "ಎಲೆ ಹಳದಿ", "ಎಲೆ ಒಣಗು", "ಬೆಳೆ ಹಾಳು",
                ],
            },
            "pesticide_recommendation": {
                "hi": [
                    "कीट", "कीटनाशक", "कीड़ा", "कीड़े", "इल्ली", "मक्खी", "सफेद मक्खी",
                    "तना छेदक", "दीमक", "माहू", "एफिड", "थ्रिप्स", "लार्वा",
                    "स्प्रे", "छिड़काव", "दवा", "दवाई", "कीटनाशी",
                    "बोरर", "सुंडी", "टिड्डी", "भृंग",
                ],
                "kn": [
                    "ಕೀಟ", "ಕೀಟನಾಶಕ", "ಹುಳ", "ಹುಳು", "ಕೊರೆ", "ನೊಣ",
                    "ಬಿಳಿ ನೊಣ", "ಕಾಂಡ ಕೊರೆ", "ಗೆದ್ದಲು", "ಹೇನು", "ಸ್ಪ್ರೇ",
                    "ಔಷಧ", "ಕೀಟಬಾಧೆ",
                ],
            },
            "fertilizer_recommendation": {
                "hi": [
                    "खाद", "उर्वरक", "यूरिया", "डीएपी", "पोटाश", "नाइट्रोजन",
                    "फॉस्फोरस", "जैविक खाद", "गोबर", "कम्पोस्ट", "वर्मीकम्पोस्ट",
                    "एनपीके", "सुपरफॉस्फेट", "जिंक", "बोरोन", "सूक्ष्म पोषक",
                    "खाद कब", "खाद कितनी", "खाद डालना",
                ],
                "kn": [
                    "ಗೊಬ್ಬರ", "ರಸಗೊಬ್ಬರ", "ಯೂರಿಯಾ", "ಡಿಎಪಿ", "ಪೊಟ್ಯಾಷ್",
                    "ಸಾವಯವ ಗೊಬ್ಬರ", "ಕಾಂಪೋಸ್ಟ್", "ಎನ್‌ಪಿಕೆ", "ಜಿಂಕ್",
                    "ಗೊಬ್ಬರ ಯಾವಾಗ", "ಗೊಬ್ಬರ ಎಷ್ಟು",
                ],
            },
            "irrigation_advice": {
                "hi": [
                    "सिंचाई", "पानी", "नमी", "बारिश", "ड्रिप", "स्प्रिंकलर",
                    "जल प्रबंधन", "पानी कब", "पानी कितना", "जल निकासी",
                    "बाढ़", "सूखा", "जलभराव",
                ],
                "kn": [
                    "ನೀರಾವರಿ", "ನೀರು", "ತೇವ", "ಮಳೆ", "ಡ್ರಿಪ್", "ಸ್ಪ್ರಿಂಕ್ಲರ್",
                    "ನೀರು ಯಾವಾಗ", "ನೀರು ಎಷ್ಟು", "ಪ್ರವಾಹ", "ಬರ",
                ],
            },
            "crop_management": {
                "hi": [
                    "बुवाई", "रोपाई", "कटाई", "उपज", "पैदावार", "बीज",
                    "किस्म", "अंतर", "खेती", "जुताई", "निराई", "गुड़ाई",
                    "छंटाई", "बीज दर", "बीज उपचार", "फसल चक्र",
                ],
                "kn": [
                    "ಬಿತ್ತನೆ", "ನಾಟಿ", "ಕೊಯ್ಲು", "ಇಳುವರಿ", "ಬೀಜ", "ತಳಿ",
                    "ಕೃಷಿ", "ಉಳುಮೆ", "ಕಳೆ", "ಬೀಜೋಪಚಾರ", "ಬೆಳೆ ಸರದಿ",
                ],
            },
            "weather_query": {
                "hi": [
                    "मौसम", "तापमान", "बारिश", "वर्षा", "ठंड", "गर्मी",
                    "आंधी", "ओला", "पाला", "लू", "बादल", "हवा",
                ],
                "kn": [
                    "ಹವಾಮಾನ", "ತಾಪಮಾನ", "ಮಳೆ", "ಚಳಿ", "ಬಿಸಿ",
                    "ಆಲಿಕಲ್ಲು", "ಗಾಳಿ", "ಮೋಡ",
                ],
            },
            "government_scheme": {
                "hi": [
                    "योजना", "सरकारी", "सब्सिडी", "अनुदान", "बीमा",
                    "पीएम किसान", "फसल बीमा", "ऋण", "लोन", "केवीके",
                    "कृषि विभाग", "मंडी",
                ],
                "kn": [
                    "ಯೋಜನೆ", "ಸರ್ಕಾರಿ", "ಸಬ್ಸಿಡಿ", "ಅನುದಾನ", "ವಿಮೆ",
                    "ಬೆಳೆ ವಿಮೆ", "ಸಾಲ", "ಕೆವಿಕೆ",
                ],
            },
        }

        # --- Entity Keywords ---
        self.crop_keywords: Dict[str, List[str]] = {
            "hi": [
                "गेहूं", "चावल", "धान", "मक्का", "बाजरा", "ज्वार", "रागी",
                "टमाटर", "आलू", "प्याज", "बैंगन", "मिर्च", "भिंडी", "गोभी",
                "फूलगोभी", "पत्तागोभी", "मूली", "गाजर", "पालक", "मटर",
                "सोयाबीन", "मूंगफली", "सरसों", "अरहर", "चना", "मूंग",
                "उड़द", "मसूर", "कपास", "गन्ना", "केला", "आम",
                "अंगूर", "पपीता", "अनार", "संतरा", "नींबू",
                "हल्दी", "अदरक", "लहसुन", "जीरा", "धनिया",
            ],
            "kn": [
                "ಗೋಧಿ", "ಅಕ್ಕಿ", "ಭತ್ತ", "ಮೆಕ್ಕೆಜೋಳ", "ಸಜ್ಜೆ", "ಜೋಳ", "ರಾಗಿ",
                "ಟೊಮೇಟೊ", "ಆಲೂಗಡ್ಡೆ", "ಈರುಳ್ಳಿ", "ಬದನೆ", "ಮೆಣಸಿನ", "ಬೆಂಡೆ",
                "ಹೂಕೋಸು", "ಎಲೆಕೋಸು", "ಮೂಲಂಗಿ", "ಕ್ಯಾರೆಟ್", "ಪಾಲಕ್", "ಬಟಾಣಿ",
                "ಸೋಯಾಬೀನ್", "ಕಡಲೆ", "ಸಾಸಿವೆ", "ತೊಗರಿ", "ಕಡಲೆ", "ಹೆಸರು",
                "ಉದ್ದು", "ಹತ್ತಿ", "ಕಬ್ಬು", "ಬಾಳೆ", "ಮಾವು",
                "ದ್ರಾಕ್ಷಿ", "ಪಪ್ಪಾಯ", "ದಾಳಿಂಬೆ", "ಕಿತ್ತಳೆ", "ನಿಂಬೆ",
                "ಅರಿಶಿನ", "ಶುಂಠಿ", "ಬೆಳ್ಳುಳ್ಳಿ", "ಜೀರಿಗೆ", "ಕೊತ್ತಂಬರಿ",
            ],
        }

        self.disease_keywords: Dict[str, List[str]] = {
            "hi": [
                "पीलापन", "सड़न", "गलन", "झुलसा", "फफूंद", "मुरझाना",
                "धब्बा", "कालापन", "विल्ट", "ब्लाइट", "रस्ट",
                "चूर्णी फफूंद", "पाउडरी मिल्ड्यू", "डाउनी मिल्ड्यू",
                "जड़ गलन", "तना गलन", "फल सड़न",
            ],
            "kn": [
                "ಹಳದಿ ರೋಗ", "ಕೊಳೆ", "ಸುಟ್ಟ ರೋಗ", "ಬೂಸ್ಟ್", "ಬಾಡು",
                "ಚುಕ್ಕೆ ರೋಗ", "ಕಪ್ಪು ರೋಗ", "ತುಕ್ಕು",
                "ಬೇರು ಕೊಳೆ", "ಕಾಂಡ ಕೊಳೆ", "ಹಣ್ಣು ಕೊಳೆ",
            ],
        }

        self.symptom_keywords: Dict[str, List[str]] = {
            "hi": [
                "पीला", "सूखा", "मुरझाया", "काला", "भूरा", "सफेद",
                "धब्बे", "छेद", "कमजोर", "छोटा", "टेढ़ा", "गिरना",
                "पत्ते गिर", "फूल गिर", "फल गिर", "पत्ते मुड़",
            ],
            "kn": [
                "ಹಳದಿ", "ಒಣ", "ಬಾಡಿದ", "ಕಪ್ಪು", "ಕಂದು", "ಬಿಳಿ",
                "ಚುಕ್ಕೆ", "ರಂಧ್ರ", "ದುರ್ಬಲ", "ಸಣ್ಣ", "ಬಾಗಿದ",
                "ಎಲೆ ಉದುರು", "ಹೂ ಉದುರು", "ಕಾಯಿ ಉದುರು",
            ],
        }

        self.fertilizer_keywords: Dict[str, List[str]] = {
            "hi": [
                "यूरिया", "डीएपी", "पोटाश", "एनपीके", "जैविक खाद",
                "गोबर की खाद", "कम्पोस्ट", "वर्मीकम्पोस्ट", "सुपरफॉस्फेट",
                "जिंक सल्फेट", "बोरेक्स", "नीम खली",
            ],
            "kn": [
                "ಯೂರಿಯಾ", "ಡಿಎಪಿ", "ಪೊಟ್ಯಾಷ್", "ಎನ್‌ಪಿಕೆ", "ಸಾವಯವ ಗೊಬ್ಬರ",
                "ಕೊಟ್ಟಿಗೆ ಗೊಬ್ಬರ", "ಕಾಂಪೋಸ್ಟ್", "ಎರೆಹುಳು ಗೊಬ್ಬರ",
                "ಸೂಪರ್ ಫಾಸ್ಫೇಟ್", "ಜಿಂಕ್ ಸಲ್ಫೇಟ್",
            ],
        }

        self.pesticide_keywords: Dict[str, List[str]] = {
            "hi": [
                "कीटनाशक", "फफूंदनाशक", "शाकनाशी", "इमिडाक्लोप्रिड",
                "क्लोरपायरीफॉस", "मैंकोज़ेब", "कार्बेंडाजिम",
                "ट्राइकोडर्मा", "नीम तेल", "बायो पेस्टिसाइड",
            ],
            "kn": [
                "ಕೀಟನಾಶಕ", "ಶಿಲೀಂಧ್ರನಾಶಕ", "ಕಳೆನಾಶಕ",
                "ಟ್ರೈಕೋಡರ್ಮ", "ಬೇವಿನ ಎಣ್ಣೆ", "ಜೈವಿಕ ಕೀಟನಾಶಕ",
            ],
        }

        self.region_keywords: Dict[str, List[str]] = {
            "hi": [
                "पंजाब", "हरियाणा", "उत्तर प्रदेश", "मध्य प्रदेश",
                "राजस्थान", "बिहार", "महाराष्ट्र", "गुजरात",
                "तमिलनाडु", "कर्नाटक", "आंध्र प्रदेश", "तेलंगाना",
            ],
            "kn": [
                "ಕರ್ನಾಟಕ", "ಮೈಸೂರು", "ಬೆಂಗಳೂರು", "ಬೆಳಗಾವಿ",
                "ಹುಬ್ಬಳ್ಳಿ", "ದಾವಣಗೆರೆ", "ಮಂಡ್ಯ", "ಹಾಸನ",
                "ಚಾಮರಾಜನಗರ", "ರಾಯಚೂರು", "ಕೊಪ್ಪಳ",
            ],
        }

        self.growth_stage_keywords: Dict[str, List[str]] = {
            "hi": [
                "अंकुरण", "बुवाई", "रोपाई", "वानस्पतिक", "फूल",
                "फलन", "पकना", "कटाई", "बढ़वार", "पौधा",
            ],
            "kn": [
                "ಮೊಳಕೆ", "ಬಿತ್ತನೆ", "ನಾಟಿ", "ಹೂ ಬಿಡು", "ಕಾಯಿ",
                "ಹಣ್ಣು", "ಕೊಯ್ಲು", "ಬೆಳವಣಿಗೆ", "ಗಿಡ", "ಸಸಿ",
            ],
        }

    def _classify_intent(self, text: str, language: str) -> Dict[str, Any]:
        """Classify the agricultural intent using keyword matching.

        Args:
            text: Preprocessed query text.
            language: Language code.

        Returns:
            Dict with label, confidence, and method.
        """
        text_lower = text.lower()
        scores: Dict[str, int] = {}

        for intent, lang_keywords in self.intent_keywords.items():
            keywords = lang_keywords.get(language, []) + lang_keywords.get("hi", [])
            count = sum(1 for kw in keywords if kw in text_lower)
            if count > 0:
                scores[intent] = count

        if not scores:
            return {
                "label": "general_query",
                "confidence": 0.3,
                "method": "rule-based",
            }

        best_intent = max(scores, key=scores.get)
        max_score = scores[best_intent]
        confidence = min(0.4 + (max_score * 0.15), 0.90)

        return {
            "label": best_intent,
            "confidence": round(confidence, 2),
            "method": "rule-based",
        }

    def _extract_entities(self, text: str, language: str) -> List[Dict[str, Any]]:
        """Extract agricultural entities using keyword matching.

        Args:
            text: Preprocessed query text.
            language: Language code.

        Returns:
            List of entity dicts with entity, value, confidence.
        """
        entities: List[Dict[str, Any]] = []
        text_lower = text.lower()

        entity_sources = [
            ("crop_name", self.crop_keywords),
            ("disease_name", self.disease_keywords),
            ("disease_symptoms", self.symptom_keywords),
            ("fertilizer", self.fertilizer_keywords),
            ("pesticide", self.pesticide_keywords),
            ("region", self.region_keywords),
            ("growth_stage", self.growth_stage_keywords),
        ]

        for entity_type, keyword_dict in entity_sources:
            keywords = keyword_dict.get(language, []) + keyword_dict.get("hi", [])
            for kw in keywords:
                if kw.lower() in text_lower:
                    # Avoid duplicates
                    if not any(
                        e["entity"] == entity_type and e["value"].lower() == kw.lower()
                        for e in entities
                    ):
                        idx = text_lower.find(kw.lower())
                        entities.append({
                            "entity": entity_type,
                            "value": kw,
                            "start": idx,
                            "end": idx + len(kw) if idx >= 0 else None,
                            "confidence": 0.85,
                        })

        return entities

    def analyze(self, text: str, language: str = "hi") -> Dict[str, Any]:
        """Run complete NLU analysis: intent + entity extraction.

        Args:
            text: Preprocessed query text.
            language: Language code.

        Returns:
            Dict with intent and entities results.
        """
        intent = self._classify_intent(text, language)
        entities = self._extract_entities(text, language)

        logger.info(
            "Rule-based NLU: intent=%s (%.2f), entities=%d found",
            intent["label"],
            intent["confidence"],
            len(entities),
        )

        return {
            "intent": intent,
            "entities": entities,
        }


# Singleton instances
indicbert_service = IndicBERTService()
rule_based_nlu = RuleBasedNLU()

