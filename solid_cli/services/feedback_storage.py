"""Feedback storage — persists Gemini review artifacts in an organised tree.

Directory layout::

    feedback/
        index.json                          ← catalogue
        2026-02-06/
            images/
                my_photo_review.md
            video/
                demo_clip_review.md
            audio/
                podcast_intro_review.md
            text/
                readme_review.md
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .review_service import ReviewResult


def _slugify(text: str, max_len: int = 60) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:max_len].strip("_")


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# Map media_type strings to subdirectory names
_MEDIA_DIRS = {
    "image": "images",
    "video": "video",
    "audio": "audio",
    "text": "text",
    "document": "documents",
    "unknown": "other",
}


class FeedbackStorage:
    """Persist Gemini review feedback under ``feedback/``."""

    def __init__(self, base_dir: Optional[str | Path] = None):
        self.base = Path(base_dir or os.getenv("FEEDBACK_DIR", "feedback"))

    # ------------------------------------------------------------------ #
    def save(self, result: ReviewResult, *, tag: str = "") -> Path:
        sub = _MEDIA_DIRS.get(result.media_type, "other")
        day_dir = self.base / _today() / sub
        day_dir.mkdir(parents=True, exist_ok=True)

        slug = tag or _slugify(Path(result.filepath).stem + "_review")
        filepath = day_dir / f"{slug}.md"

        src_name = Path(result.filepath).name if result.filepath != "<inline-text>" else "inline text"

        lines = [
            f"# Review: {src_name}",
            "",
            f"> Generated {datetime.now(timezone.utc).isoformat()}  ",
            f"> Model: `{result.model}`  ",
            f"> Media type: **{result.media_type}**  ",
            f"> Tokens used: {result.tokens_used}",
            "",
            f"**Prompt:** {result.prompt}",
            "",
            f"**Source file:** `{result.filepath}`",
            "",
            "---",
            "",
            result.feedback,
            "",
        ]

        filepath.write_text("\n".join(lines), encoding="utf-8")
        self._update_index(result, filepath)
        return filepath

    # ------------------------------------------------------------------ #
    def _update_index(self, result: ReviewResult, filepath: Path) -> None:
        index_path = self.base / "index.json"
        entries: list = []
        if index_path.exists():
            try:
                entries = json.loads(index_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, ValueError):
                entries = []

        entries.append({
            "source_file": result.filepath,
            "media_type": result.media_type,
            "prompt": result.prompt,
            "model": result.model,
            "tokens": result.tokens_used,
            "feedback_file": str(filepath.relative_to(self.base)),
            "saved_utc": datetime.now(timezone.utc).isoformat(),
        })
        index_path.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # ------------------------------------------------------------------ #
    def list_feedback(self) -> list[dict]:
        index_path = self.base / "index.json"
        if not index_path.exists():
            return []
        try:
            return json.loads(index_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError):
            return []
