"""Gemini multimodal review service — upload files to Gemini for analysis.

Follows Dependency-Inversion: callers depend on the ReviewService ABC.
Supports image, video, audio, and text files.
"""
from __future__ import annotations

import logging
import mimetypes
import os
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Optional

from dotenv import load_dotenv

load_dotenv()

log = logging.getLogger(__name__)


# ── Value objects ────────────────────────────────────────────────
class MediaType(Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"
    DOCUMENT = "document"
    UNKNOWN = "unknown"


def detect_media_type(filepath: str | Path) -> MediaType:
    """Classify a file into a broad media category."""
    mime, _ = mimetypes.guess_type(str(filepath))
    if mime is None:
        ext = Path(filepath).suffix.lower()
        _text_exts = {".txt", ".md", ".py", ".js", ".ts", ".json", ".csv",
                      ".html", ".css", ".xml", ".yaml", ".yml", ".toml", ".rs",
                      ".go", ".java", ".c", ".cpp", ".h", ".rb", ".sh"}
        if ext in _text_exts:
            return MediaType.TEXT
        if ext == ".pdf":
            return MediaType.DOCUMENT
        return MediaType.UNKNOWN
    if mime.startswith("image"):
        return MediaType.IMAGE
    if mime.startswith("video"):
        return MediaType.VIDEO
    if mime.startswith("audio"):
        return MediaType.AUDIO
    if mime.startswith("text") or mime in ("application/json", "application/xml",
                                           "application/javascript"):
        return MediaType.TEXT
    if mime == "application/pdf":
        return MediaType.DOCUMENT
    return MediaType.UNKNOWN


@dataclass
class ReviewResult:
    """Structured feedback from Gemini for a single file."""
    filepath: str
    media_type: str
    prompt: str
    feedback: str
    model: str = ""
    tokens_used: int = 0


# ── Abstract service ─────────────────────────────────────────────
class ReviewService(ABC):
    """Abstract interface for multimodal review."""

    @abstractmethod
    def review_file(self, filepath: str | Path, prompt: str) -> ReviewResult:
        """Upload a file and return structured feedback."""

    @abstractmethod
    def review_text(self, text: str, prompt: str) -> ReviewResult:
        """Review raw text (no file upload needed)."""


# ── Concrete: Google Gemini via google-genai SDK ─────────────────
class GeminiReviewService(ReviewService):
    """Uses the ``google-genai`` SDK to upload media and generate reviews."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "gemini-2.5-flash",
    ):
        resolved_key = api_key or os.getenv("GEMINI_API_KEY")
        if not resolved_key:
            raise EnvironmentError(
                "GEMINI_API_KEY is not set. Add it to your .env file or "
                "pass api_key= to GeminiReviewService()."
            )
        try:
            from google import genai
            self._client = genai.Client(api_key=resolved_key)
        except ImportError:
            raise ImportError(
                "google-genai is not installed. Run: pip install google-genai"
            )
        except Exception as exc:
            raise RuntimeError(f"Failed to initialise Gemini client: {exc}") from exc
        self._model = model

    # ------------------------------------------------------------------ #
    def review_file(self, filepath: str | Path, prompt: str) -> ReviewResult:
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        media = detect_media_type(filepath)
        log.info("Uploading %s (%s)", filepath.name, media.value)
        print(f"   📤 Uploading {filepath.name} ({media.value}) …")

        try:
            uploaded = self._client.files.upload(file=str(filepath))
        except Exception as exc:
            raise RuntimeError(
                f"Gemini file upload failed for {filepath.name}: {exc}"
            ) from exc

        # For video/audio Gemini needs processing time
        if media in (MediaType.VIDEO, MediaType.AUDIO):
            self._wait_for_processing(uploaded)

        system_prompt = self._system_prompt(media)
        full_prompt = f"{system_prompt}\n\nUser request: {prompt}"

        log.info("Requesting review from %s", self._model)
        print(f"   🤖 Asking {self._model} for review …")

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=[uploaded, full_prompt],
            )
        except Exception as exc:
            raise RuntimeError(
                f"Gemini generate_content failed: {exc}"
            ) from exc

        feedback_text = response.text or ""
        tokens = self._extract_tokens(response)

        return ReviewResult(
            filepath=str(filepath),
            media_type=media.value,
            prompt=prompt,
            feedback=feedback_text,
            model=self._model,
            tokens_used=tokens,
        )

    # ------------------------------------------------------------------ #
    def review_text(self, text: str, prompt: str) -> ReviewResult:
        system_prompt = self._system_prompt(MediaType.TEXT)
        full_prompt = (
            f"{system_prompt}\n\nUser request: {prompt}\n\n"
            f"--- BEGIN TEXT ---\n{text}\n--- END TEXT ---"
        )

        log.info("Requesting text review from %s", self._model)
        print(f"   🤖 Asking {self._model} for text review …")

        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=full_prompt,
            )
        except Exception as exc:
            raise RuntimeError(
                f"Gemini generate_content failed: {exc}"
            ) from exc

        feedback_text = response.text or ""
        tokens = self._extract_tokens(response)

        return ReviewResult(
            filepath="<inline-text>",
            media_type="text",
            prompt=prompt,
            feedback=feedback_text,
            model=self._model,
            tokens_used=tokens,
        )

    # ------------------------------------------------------------------ #
    @staticmethod
    def _extract_tokens(response) -> int:
        """Safely pull total_token_count from a Gemini response."""
        if hasattr(response, "usage_metadata"):
            return getattr(response.usage_metadata, "total_token_count", 0)
        return 0

    # ------------------------------------------------------------------ #
    def _wait_for_processing(self, uploaded_file, timeout: int = 120) -> None:
        """Poll until Gemini finishes processing a video/audio upload."""
        import time as _time

        deadline = _time.time() + timeout
        while _time.time() < deadline:
            status = self._client.files.get(name=uploaded_file.name)
            state_str = str(getattr(status, "state", "ACTIVE"))
            # ACTIVE means the file is ready to use
            if "ACTIVE" in state_str:
                return
            if "FAILED" in state_str:
                raise RuntimeError("Gemini file processing failed.")
            print(f"   ⏳ Processing ({state_str}) …")
            _time.sleep(5)
        raise TimeoutError("Gemini file processing timed out.")

    # ------------------------------------------------------------------ #
    @staticmethod
    def _system_prompt(media: MediaType) -> str:
        base = (
            "You are a meticulous quality-review assistant. "
            "Produce a detailed, well-structured Markdown report with sections, "
            "bullet points, and actionable feedback."
        )
        specifics = {
            MediaType.IMAGE: (
                " Analyse this image thoroughly: describe the content, assess "
                "visual quality, composition, colour, and any text visible. "
                "Point out issues and suggest improvements."
            ),
            MediaType.VIDEO: (
                " Analyse this video thoroughly: summarise the content, assess "
                "visual and audio quality, pacing, and narrative. "
                "Point out issues and suggest improvements."
            ),
            MediaType.AUDIO: (
                " Analyse this audio thoroughly: transcribe key segments, assess "
                "audio quality, clarity, and content. "
                "Point out issues and suggest improvements."
            ),
            MediaType.TEXT: (
                " Review this text thoroughly: assess clarity, grammar, structure, "
                "accuracy, and completeness. "
                "Point out issues and suggest improvements."
            ),
            MediaType.DOCUMENT: (
                " Review this document thoroughly: assess layout, content quality, "
                "accuracy, completeness, and readability. "
                "Point out issues and suggest improvements."
            ),
        }
        return base + specifics.get(media, "")
