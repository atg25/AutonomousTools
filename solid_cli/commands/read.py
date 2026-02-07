"""read command — display a saved research document from the knowledge base.

Usage examples
--------------
  solid-cli read 1           # read document #1 from the index
  solid-cli read --file 2026-02-06/openai_web_search_api.md
  solid-cli read --search apple   # find & read first match
"""
from __future__ import annotations

import sys
from argparse import ArgumentParser
from pathlib import Path

from ..command import Command


class ReadCommand(Command):
    @property
    def name(self) -> str:
        return "read"

    @property
    def help(self) -> str:
        return "Display a saved research document from the knowledge base."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "number",
            nargs="?",
            type=int,
            default=None,
            help="Document number from 'research --list'.",
        )
        parser.add_argument(
            "--file", "-f",
            default=None,
            help="Relative path inside the knowledge base (from --list output).",
        )
        parser.add_argument(
            "--search", "-s",
            default=None,
            dest="search_term",
            help="Find and read the first document matching this keyword.",
        )
        parser.add_argument(
            "--kb-dir",
            default=None,
            help="Knowledge-base directory (default: ./knowledge_base).",
        )

    def run(self, args) -> int:
        from ..services.storage_service import KnowledgeBaseStorage

        storage = KnowledgeBaseStorage(base_dir=args.kb_dir)
        docs = storage.list_documents()

        if not docs:
            print("Knowledge base is empty.", file=sys.stderr)
            return 1

        # Resolve which file to read
        rel_path: str | None = None

        if args.search_term:
            term = args.search_term.lower()
            for d in docs:
                if (term in d.get("query", "").lower()
                        or term in d.get("file", "").lower()
                        or term in d.get("tag", "").lower()):
                    rel_path = d["file"]
                    print(f"📄  Matched: {d['query'][:70]}", file=sys.stderr)
                    break
            if not rel_path:
                print(f"No document matching '{args.search_term}'.", file=sys.stderr)
                return 1
        elif args.file:
            rel_path = args.file
        elif args.number is not None:
            idx = args.number - 1
            if idx < 0 or idx >= len(docs):
                print(f"Invalid document number. Range: 1-{len(docs)}.", file=sys.stderr)
                return 1
            rel_path = docs[idx]["file"]
        else:
            print("Provide a document number, --file path, or --search keyword.",
                  file=sys.stderr)
            return 1

        full_path = storage.base / rel_path
        if not full_path.exists():
            print(f"File not found: {full_path}", file=sys.stderr)
            return 1

        print(full_path.read_text(encoding="utf-8"))
        return 0
