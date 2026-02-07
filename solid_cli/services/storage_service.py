"""Storage service — saves research results to a well-organised knowledge base.

Follows Single-Responsibility: this module only cares about *persisting*
documents and maintaining the index.
"""
from __future__ import annotations

import json
import os
import re
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .search_service import SearchResponse


def _slugify(text: str, max_len: int = 60) -> str:
    """Turn arbitrary text into a filesystem-safe slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:max_len].strip("_")


def _today_folder() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


class KnowledgeBaseStorage:
    """Persist research documents under ``knowledge_base/``."""

    def __init__(self, base_dir: Optional[str | Path] = None):
        self.base = Path(base_dir or os.getenv("KB_DIR", "knowledge_base"))

    # ------------------------------------------------------------------ #
    def save(
        self,
        response: SearchResponse,
        *,
        topic_tag: str = "",
        force: bool = False,
    ) -> Path | None:
        """Save a SearchResponse as a Markdown file + update the index.

        Returns the file path on success, or ``None`` when there are no
        sources and *force* is ``False`` (the default).

        Directory layout::

            knowledge_base/
                index.json          ← catalogue of every saved document
                2026-02-06/
                    openai_web_search_api.md
                    quantum_computing_basics.md
        """
        tag = topic_tag or _slugify(response.query)

        # ── Deduplicate sources by URL ────────────────────────────────
        seen_urls: set[str] = set()
        unique_sources = []
        for s in response.sources:
            if s.url not in seen_urls:
                seen_urls.add(s.url)
                unique_sources.append(s)

        # Skip saving empty results unless forced
        if not unique_sources and not force:
            return None

        day_dir = self.base / _today_folder()
        day_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{tag}.md"
        filepath = day_dir / filename

        # ── Render Markdown ──────────────────────────────────────────
        lines = [
            f"# {response.query}",
            "",
            f"> Generated {datetime.now(timezone.utc).isoformat()}",
            "",
            response.summary,
            "",
        ]

        if unique_sources:
            lines.append("---")
            lines.append("")
            lines.append("## Sources")
            lines.append("")
            for i, s in enumerate(unique_sources, 1):
                lines.append(f"{i}. [{s.title}]({s.url})")
                if s.snippet:
                    lines.append(f"   > {s.snippet}")
            lines.append("")

        filepath.write_text("\n".join(lines), encoding="utf-8")

        # ── Update catalogue ─────────────────────────────────────────
        self._update_index(response, filepath)
        return filepath

    # ------------------------------------------------------------------ #
    def _update_index(self, response: SearchResponse, filepath: Path) -> None:
        index_path = self.base / "index.json"
        entries: list = []
        if index_path.exists():
            try:
                entries = json.loads(index_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, ValueError):
                entries = []

        # Dedup count for index
        unique_count = len({s.url for s in response.sources})
        entries.append(
            {
                "query": response.query,
                "file": str(filepath.relative_to(self.base)),
                "tag": Path(filepath).stem,
                "sources": unique_count,
                "saved_utc": datetime.now(timezone.utc).isoformat(),
            }
        )
        index_path.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # ------------------------------------------------------------------ #
    def delete_document(self, index_number: int) -> str | None:
        """Delete document *index_number* (1-based) from the index and disk.

        Returns the relative file path that was removed, or ``None`` on error.
        """
        entries = self.list_documents()
        idx = index_number - 1
        if idx < 0 or idx >= len(entries):
            return None
        entry = entries.pop(idx)
        rel_path = entry["file"]

        # Remove the Markdown file if it exists
        full_path = self.base / rel_path
        if full_path.exists():
            full_path.unlink()

        # Rewrite the index
        index_path = self.base / "index.json"
        index_path.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return rel_path

    # ------------------------------------------------------------------ #
    def stats(self) -> dict:
        """Return aggregate stats about the knowledge base."""
        entries = self.list_documents()
        total_sources = sum(e.get("sources", 0) for e in entries)
        tags = {}
        for e in entries:
            t = e.get("tag", "untagged")
            tags[t] = tags.get(t, 0) + 1
        dates = {}
        for e in entries:
            day = e.get("saved_utc", "")[:10]
            dates[day] = dates.get(day, 0) + 1
        return {
            "documents": len(entries),
            "total_sources": total_sources,
            "by_tag": tags,
            "by_date": dates,
        }

    # ------------------------------------------------------------------ #
    def list_documents(self) -> list[dict]:
        index_path = self.base / "index.json"
        if not index_path.exists():
            return []
        try:
            return json.loads(index_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError):
            return []
