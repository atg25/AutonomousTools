"""review command — upload files to Gemini for multimodal quality review.

Usage examples
--------------
  solid-cli review image.png "Assess quality and suggest improvements"
  solid-cli review video.mp4 "Summarise content and check audio quality"
  solid-cli review README.md "Review for clarity and completeness"
  solid-cli review --text "Some inline text" "Check grammar"
  solid-cli review --list
  solid-cli review --read 1
"""
from __future__ import annotations

import sys
from argparse import ArgumentParser
from pathlib import Path

from ..command import Command


class ReviewCommand(Command):
    @property
    def name(self) -> str:
        return "review"

    @property
    def help(self) -> str:
        return "Upload text/image/video/audio to Gemini for quality review."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "file",
            nargs="?",
            default=None,
            help="Path to the file to review (image, video, audio, text, PDF).",
        )
        parser.add_argument(
            "prompt",
            nargs="?",
            default="Provide a thorough quality review.",
            help="Instruction / question for Gemini about the file.",
        )
        parser.add_argument(
            "--text",
            default=None,
            help="Inline text to review instead of a file.",
        )
        parser.add_argument(
            "--tag", "-t",
            default="",
            help="Short tag for the feedback filename.",
        )
        parser.add_argument(
            "--list", "-l",
            action="store_true",
            dest="list_feedback",
            help="List all saved feedback documents.",
        )
        parser.add_argument(
            "--read", "-r",
            type=int,
            default=None,
            dest="read_num",
            help="Read feedback document by number.",
        )
        parser.add_argument(
            "--feedback-dir",
            default=None,
            help="Feedback directory (default: ./feedback).",
        )

    def run(self, args) -> int:
        from ..services.feedback_storage import FeedbackStorage

        storage = FeedbackStorage(base_dir=args.feedback_dir)

        if args.list_feedback:
            return self._list(storage)

        if args.read_num is not None:
            return self._read(storage, args.read_num)

        if args.text:
            return self._review_text(args.text, args.prompt, args.tag, storage)

        if not args.file:
            print("Error: provide a file path, --text, --list, or --read N.",
                  file=sys.stderr)
            return 1

        return self._review_file(args.file, args.prompt, args.tag, storage)

    # ------------------------------------------------------------------ #
    @staticmethod
    def _list(storage) -> int:
        docs = storage.list_feedback()
        if not docs:
            print("No feedback yet.")
            return 0
        print(f"{'#':<4} {'Date':<22} {'Type':<10} {'Source':<35} {'Tokens':<8} File")
        print("-" * 115)
        for i, d in enumerate(docs, 1):
            src = Path(d.get("source_file", "")).name or "inline"
            print(
                f"{i:<4} {d['saved_utc'][:19]:<22} "
                f"{d['media_type']:<10} {src[:33]:<35} "
                f"{d.get('tokens', 0):<8} {d['feedback_file']}"
            )
        return 0

    @staticmethod
    def _read(storage, num: int) -> int:
        docs = storage.list_feedback()
        idx = num - 1
        if idx < 0 or idx >= len(docs):
            print(f"Invalid number. Range: 1-{len(docs)}.", file=sys.stderr)
            return 1
        fp = storage.base / docs[idx]["feedback_file"]
        if not fp.exists():
            print(f"File not found: {fp}", file=sys.stderr)
            return 1
        print(fp.read_text(encoding="utf-8"))
        return 0

    @staticmethod
    def _review_file(filepath: str, prompt: str, tag: str, storage) -> int:
        from ..services.review_service import GeminiReviewService

        fp = Path(filepath)
        if not fp.exists():
            print(f"Error: file not found: {fp}", file=sys.stderr)
            return 1

        print(f"🔬  Reviewing: {fp}")
        svc = GeminiReviewService()
        result = svc.review_file(fp, prompt)

        saved = storage.save(result, tag=tag)
        print(f"✅  Feedback saved ({result.tokens_used} tokens) → {saved}")
        return 0

    @staticmethod
    def _review_text(text: str, prompt: str, tag: str, storage) -> int:
        from ..services.review_service import GeminiReviewService

        print(f"🔬  Reviewing inline text ({len(text)} chars) …")
        svc = GeminiReviewService()
        result = svc.review_text(text, prompt)

        saved = storage.save(result, tag=tag)
        print(f"✅  Feedback saved ({result.tokens_used} tokens) → {saved}")
        return 0
