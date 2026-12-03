"""Text preprocessing pipeline for Indian agricultural queries (Hindi and Kannada).

Provides unicode normalization, whitespace collapsing, punctuation cleanup,
repetition reduction preserving Indic orthography, and an extensible noise
augmentation scaffold for ASR/OCR robustness experiments.
"""

import re
import unicodedata
from typing import Any, Dict, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class NoiseAugmentor:
    """Noise augmentation generator for testing robustness against noisy ASR and user typos.

    Placeholder architecture ready for synthetic noise injection during training
    or stress-testing of downstream NLU models.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        """Initialize the noise augmentor with an optional random seed."""
        self.seed = seed

    def insert_char(self, text: str, rate: float = 0.05) -> str:
        """Randomly insert characters simulating keyboard slip or phonetic insertion."""
        pass

    def delete_char(self, text: str, rate: float = 0.05) -> str:
        """Randomly delete characters simulating dropped phonemes or omitted matras."""
        pass

    def substitute_char(self, text: str, rate: float = 0.05) -> str:
        """Substitute characters based on phonetic or visual similarity tables."""
        pass

    def delete_word(self, text: str, rate: float = 0.05) -> str:
        """Randomly drop whole words simulating acoustic dropouts."""
        pass

    def substitute_word(self, text: str, rate: float = 0.05) -> str:
        """Substitute words with colloquial synonyms or phonetic equivalents."""
        pass

    def code_mix(self, text: str, rate: float = 0.1) -> str:
        """Simulate code-mixing between Hindi/Kannada and Hinglish/Kanglish."""
        pass


class TextPreprocessor:
    """Lightweight deterministic text normalization pipeline for agricultural text."""

    def __init__(self) -> None:
        """Initialize preprocessor patterns and normalization rules."""
        # Pattern to collapse 3+ repeated identical characters down to 2
        # (Preserves legitimate gemination in Indic orthography while trimming emphatic elongation)
        self._repeat_pattern = re.compile(r"(.)\1{2,}")

        # Regex to strip unwanted symbols while retaining Devanagari, Kannada, alphanumerics,
        # standard punctuation, and the Hindi danda (।) / double danda (॥)
        # Devanagari range: \u0900-\u097F
        # Kannada range: \u0C80-\u0CFF
        # Latin range: a-zA-Z0-9
        self._allowed_chars_pattern = re.compile(
            r"[^\w\s\u0900-\u097F\u0C80-\u0CFF.,?!।॥\-\/]",
            re.UNICODE,
        )

        # Collapse duplicate punctuation (e.g., ??? -> ?, .... -> .)
        self._punct_repeat_pattern = re.compile(r"([?.!,।॥])\1+")

        # Whitespace collapsing pattern
        self._whitespace_pattern = re.compile(r"\s+")

    def normalize_unicode(self, text: str) -> str:
        """Perform standard Unicode NFC normalization.

        Composes combining characters and matras into canonical composite forms.

        Args:
            text: Raw input string.

        Returns:
            str: NFC normalized string.
        """
        if not text:
            return ""
        return unicodedata.normalize("NFC", text)

    def normalize_whitespace(self, text: str) -> str:
        """Collapse multiple spaces, tabs, and newlines into a single space and trim.

        Args:
            text: Input string.

        Returns:
            str: String with cleaned single-spaced whitespace.
        """
        if not text:
            return ""
        return self._whitespace_pattern.sub(" ", text).strip()

    def clean_punctuation(self, text: str) -> str:
        """Clean excessive punctuation while preserving Indic danda and essential delimiters.

        Args:
            text: Input string.

        Returns:
            str: Cleaned punctuation string.
        """
        if not text:
            return ""
        # Remove unsupported symbols, control characters, or erratic emojis
        cleaned = self._allowed_chars_pattern.sub(" ", text)
        # Collapse multiple punctuation (e.g. "???" -> "?", "।।।" -> "।")
        cleaned = self._punct_repeat_pattern.sub(r"\1", cleaned)
        return cleaned

    def remove_repeated_chars(self, text: str) -> str:
        """Collapse repeated characters down to a maximum of 2.

        Useful for handling elongated expressive writing (e.g., 'गेहूूंंंंं' -> 'गेहूंं')
        while respecting genuine doubled consonants in Devanagari and Kannada.

        Args:
            text: Input string.

        Returns:
            str: String with repeats reduced to max 2.
        """
        if not text:
            return ""
        return self._repeat_pattern.sub(r"\1\1", text)

    def normalize_text(self, text: str) -> str:
        """Execute the full normalization pipeline in deterministic sequence.

        1. Unicode normalization (NFC)
        2. Repeated character reduction (max 2)
        3. Punctuation cleanup
        4. Whitespace collapsing and trimming

        Args:
            text: Input string.

        Returns:
            str: Fully normalized string.
        """
        if not text:
            return ""

        step1 = self.normalize_unicode(text)
        step2 = self.remove_repeated_chars(step1)
        step3 = self.clean_punctuation(step2)
        step4 = self.normalize_whitespace(step3)
        return step4

    def preprocess(self, text: str, language: str = "hi") -> Dict[str, Any]:
        """Preprocess agricultural query text and return input/output representation.

        Args:
            text: Raw query text.
            language: Language code ('hi' or 'kn').

        Returns:
            Dict[str, Any]: Dict with 'original', 'preprocessed', and 'language'.
        """
        raw_text = text if text is not None else ""
        normalized = self.normalize_text(raw_text)
        logger.debug(
            "Preprocessed text for lang=%s: '%s' -> '%s'",
            language,
            raw_text[:50],
            normalized[:50],
        )
        return {
            "original": raw_text,
            "preprocessed": normalized,
            "language": language,
        }


# Singleton preprocessor instance
preprocessor = TextPreprocessor()
