"""Automatic Speech Recognition (ASR) service for Indian agricultural voice queries.

Utilizes fine-tuned Whisper Small Vaani models for Hindi and Kannada:
- Hindi: vasista22/whisper-hindi-small
- Kannada: vasista22/whisper-kannada-small

Features lazy loading with in-memory model caching, multi-format audio decoding
via SoundFile and Librosa, and 16 kHz mono resampling.
"""

import io
from typing import Any, Dict, Optional
import numpy as np
from config import get_settings
from utils.logger import get_logger

logger = get_logger(__name__)


class ASRService:
    """ASR inference service with lazy model loading and audio stream decoding."""

    _instance: Optional["ASRService"] = None

    def __new__(cls) -> "ASRService":
        """Singleton pattern implementation."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        """Initialize pipeline cache and configuration."""
        if getattr(self, "_initialized", False):
            return
        self.settings = get_settings()
        self._models: Dict[str, Any] = {}
        self._model_configs: Dict[str, str] = {
            "hi": self.settings.ASR_MODEL_HI,
            "kn": self.settings.ASR_MODEL_KN,
        }
        self._initialized = True
        logger.info(
            "ASRService initialized. Target device: %s, Cache dir: %s",
            self.settings.MODEL_DEVICE,
            self.settings.MODEL_CACHE_DIR,
        )

    def _get_pipeline(self, language: str):
        """Lazy-load and return the Hugging Face ASR pipeline for the requested language.

        Args:
            language: Language code ('hi' or 'kn').

        Returns:
            transformers.Pipeline: Loaded ASR pipeline.

        Raises:
            ValueError: If unsupported language is provided.
            RuntimeError: If model loading or pipeline initialization fails.
        """
        lang = language.lower().strip()
        if lang not in self._model_configs:
            raise ValueError(
                f"Unsupported language code '{language}'. Supported languages: {list(self._model_configs.keys())}"
            )

        if lang in self._models:
            return self._models[lang]

        model_id = self._model_configs[lang]
        logger.info(
            "Lazy-loading ASR pipeline for language '%s' (Model: %s)...",
            lang,
            model_id,
        )

        try:
            from transformers import pipeline

            # Map device configuration
            device_target = 0 if self.settings.MODEL_DEVICE == "cuda" else -1

            asr_pipe = pipeline(
                task="automatic-speech-recognition",
                model=model_id,
                device=device_target,
                model_kwargs={"cache_dir": str(self.settings.MODEL_CACHE_DIR)},
            )
            self._models[lang] = asr_pipe
            logger.info("Successfully loaded ASR model for '%s'", lang)
            return asr_pipe
        except Exception as exc:
            err_msg = (
                f"Failed to load ASR model '{model_id}' for language '{lang}': {str(exc)}. "
                "Ensure network connectivity for first-time download or valid model weights in cache."
            )
            logger.error(err_msg, exc_info=True)
            raise RuntimeError(err_msg) from exc

    def _decode_audio_pyav(self, audio_bytes: bytes, target_sr: int = 16000) -> np.ndarray:
        """Decode audio bytes using PyAV (FFmpeg). Handles WebM, OGG, MP4 and all FFmpeg formats.

        Args:
            audio_bytes: Raw audio byte content.
            target_sr: Target sampling rate.

        Returns:
            np.ndarray: 1D float32 numpy array normalized to [-1.0, 1.0].
        """
        import av

        container = av.open(io.BytesIO(audio_bytes))
        audio_stream = next(
            (s for s in container.streams if s.type == "audio"), None
        )
        if audio_stream is None:
            raise ValueError("No audio stream found in the uploaded file.")

        resampler = av.audio.resampler.AudioResampler(
            format="s16", layout="mono", rate=target_sr
        )

        frames = []
        for frame in container.decode(audio_stream):
            resampled = resampler.resample(frame)
            for r in resampled:
                arr = r.to_ndarray()
                frames.append(arr)

        container.close()

        if not frames:
            raise ValueError("No audio frames could be decoded from the file.")

        audio = np.concatenate(frames, axis=1).flatten().astype(np.float32) / 32768.0
        return audio

    def _decode_audio(self, audio_bytes: bytes, target_sr: int = 16000) -> np.ndarray:
        """Decode raw audio bytes into a 16 kHz mono float32 array.

        Tries PyAV first (handles WebM/Opus from browser recordings),
        then falls back to soundfile, then librosa.

        Args:
            audio_bytes: Raw audio byte content.
            target_sr: Target sampling rate required by Whisper (default: 16000 Hz).

        Returns:
            np.ndarray: 1D float32 numpy array of audio samples normalized to [-1.0, 1.0].

        Raises:
            ValueError: If audio bytes are empty or unreadable.
        """
        if not audio_bytes:
            raise ValueError("Audio byte payload is empty.")

        # Strategy 1: PyAV (handles WebM/Opus, MP4, OGG, and all FFmpeg formats)
        try:
            data = self._decode_audio_pyav(audio_bytes, target_sr)
            logger.debug("Audio decoded successfully via PyAV.")
            return data
        except Exception as pyav_error:
            logger.warning("PyAV decoding failed (%s); trying soundfile...", pyav_error)

        # Strategy 2: soundfile (handles WAV, FLAC, OGG Vorbis)
        try:
            import soundfile as sf

            byte_io = io.BytesIO(audio_bytes)
            data, sample_rate = sf.read(byte_io)
            if data.ndim > 1:
                data = np.mean(data, axis=1)

            if sample_rate != target_sr:
                import librosa

                data = librosa.resample(
                    y=data.astype(np.float32),
                    orig_sr=sample_rate,
                    target_sr=target_sr,
                )
            logger.debug("Audio decoded successfully via soundfile.")
            return data.astype(np.float32)

        except Exception as sf_error:
            logger.warning("Soundfile decoding failed (%s); trying librosa...", sf_error)

        # Strategy 3: librosa (last resort)
        try:
            import librosa

            byte_io = io.BytesIO(audio_bytes)
            data, _ = librosa.load(byte_io, sr=target_sr, mono=True)
            logger.debug("Audio decoded successfully via librosa.")
            return data.astype(np.float32)
        except Exception as librosa_error:
            err_msg = (
                "Unable to decode the audio file. Please try recording again or "
                "upload a WAV/MP3 file instead."
            )
            logger.error(err_msg)
            raise ValueError(err_msg) from librosa_error

    def transcribe(self, audio_bytes: bytes, language: str = "hi") -> Dict[str, Any]:
        """Transcribe speech audio into text for the given language.

        Args:
            audio_bytes: Raw audio stream bytes.
            language: Target language code ('hi' or 'kn').

        Returns:
            Dict[str, Any]: Transcription result dictionary containing:
                - text: Transcribed sentence/words
                - language: Language code
                - model_used: Hugging Face model identifier
                - duration_seconds: Audio length in seconds

        Raises:
            ValueError: On invalid audio or unsupported language.
            RuntimeError: On ASR inference failures.
        """
        lang = language.lower().strip()
        model_id = self._model_configs.get(lang, self.settings.ASR_MODEL_HI)

        # 1. Decode and resample audio
        audio_array = self._decode_audio(audio_bytes, target_sr=16000)
        duration_seconds = round(len(audio_array) / 16000.0, 2)

        # 2. Retrieve cached pipeline
        pipe = self._get_pipeline(lang)

        # 3. Perform inference
        try:
            logger.debug(
                "Executing speech transcription on %d samples (%.2fs) using %s",
                len(audio_array),
                duration_seconds,
                model_id,
            )
            result = pipe(
                {"raw": audio_array, "sampling_rate": 16000},
            )
            transcribed_text = result.get("text", "").strip()

            return {
                "text": transcribed_text,
                "language": lang,
                "model_used": model_id,
                "duration_seconds": duration_seconds,
            }
        except Exception as exc:
            err_msg = f"Inference error during speech transcription: {str(exc)}"
            logger.error(err_msg, exc_info=True)
            raise RuntimeError(err_msg) from exc


# Singleton instance
asr_service = ASRService()
