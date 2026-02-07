"""Search service abstraction + OpenAI Responses-API web-search implementation.

Follows Dependency-Inversion: callers depend on the SearchService ABC, not
a concrete API client.
"""
from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv

load_dotenv()


# ── Value objects ────────────────────────────────────────────────
@dataclass
class SearchResult:
    """One citation / source returned by the search."""
    title: str
    url: str
    snippet: str = ""


@dataclass
class SearchResponse:
    """Complete response for a single query."""
    query: str
    summary: str
    sources: List[SearchResult] = field(default_factory=list)


# ── Abstract service ─────────────────────────────────────────────
class SearchService(ABC):
    @abstractmethod
    def search(self, query: str) -> SearchResponse:
        """Run a web search and return a structured response."""


# ── Concrete: OpenAI Responses API with web_search tool ──────────
class OpenAISearchService(SearchService):
    """Uses the OpenAI *Responses* API with the built-in ``web_search``
    tool so the model can pull live web results before answering."""

    def __init__(self, api_key: str | None = None, model: str = "gpt-4.1"):
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self._model = model

    # ------------------------------------------------------------------ #
    def search(self, query: str) -> SearchResponse:
        response = self._client.responses.create(
            model=self._model,
            tools=[{"type": "web_search_preview"}],
            input=self._build_prompt(query),
        )

        summary_text = ""
        sources: list[SearchResult] = []

        # Walk the output items the API returns
        for item in response.output:
            # The model's final text block
            if getattr(item, "type", None) == "message":
                for block in item.content:
                    if getattr(block, "type", None) == "output_text":
                        summary_text = block.text
                        # Extract inline annotations (citations)
                        for ann in getattr(block, "annotations", []):
                            if getattr(ann, "type", None) == "url_citation":
                                sources.append(
                                    SearchResult(
                                        title=getattr(ann, "title", ann.url),
                                        url=ann.url,
                                        snippet="",
                                    )
                                )

        return SearchResponse(query=query, summary=summary_text, sources=sources)

    # ------------------------------------------------------------------ #
    @staticmethod
    def _build_prompt(query: str) -> str:
        return (
            f"You are a meticulous research assistant. "
            f"Search the web for the following topic and produce a detailed, "
            f"well-structured Markdown report with sections, bullet points, "
            f"and inline citations. Be thorough.\n\n"
            f"TOPIC: {query}"
        )
