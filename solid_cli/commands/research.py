"""research command — web-search and auto-organise results into a knowledge base.

Usage examples
--------------
  solid-cli research "OpenAI web search API usage 2025"
  solid-cli research "Python packaging best practices" --tag packaging
  solid-cli research --list
  solid-cli research --search apple
  solid-cli research --batch queries.txt
  solid-cli research --stats
  solid-cli research --delete 24
"""
from __future__ import annotations

import sys
from argparse import ArgumentParser
from pathlib import Path

from ..command import Command


class ResearchCommand(Command):
    @property
    def name(self) -> str:
        return "research"

    @property
    def help(self) -> str:
        return "Search the web via OpenAI and save organised research docs."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "query",
            nargs="?",
            default=None,
            help="Topic or question to research.",
        )
        parser.add_argument(
            "--tag", "-t",
            default="",
            help="Short tag for the filename (auto-generated from query if omitted).",
        )
        parser.add_argument(
            "--list", "-l",
            action="store_true",
            dest="list_docs",
            help="List all saved research documents.",
        )
        parser.add_argument(
            "--search", "-s",
            default=None,
            dest="search_term",
            help="Filter the list by keyword (searches query + file + tag).",
        )
        parser.add_argument(
            "--batch", "-b",
            default=None,
            dest="batch_file",
            help="Path to a text file with one query per line (tag|query format supported).",
        )
        parser.add_argument(
            "--stats",
            action="store_true",
            help="Show aggregate stats about the knowledge base.",
        )
        parser.add_argument(
            "--delete", "-d",
            type=int,
            default=None,
            dest="delete_num",
            help="Delete document # (from --list) from the index and disk.",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Force save even when no sources are found.",
        )
        parser.add_argument(
            "--kb-dir",
            default=None,
            help="Knowledge-base directory (default: ./knowledge_base).",
        )

    def run(self, args) -> int:
        from ..services.storage_service import KnowledgeBaseStorage

        storage = KnowledgeBaseStorage(base_dir=args.kb_dir)

        if args.stats:
            return self._stats(storage)

        if args.delete_num is not None:
            return self._delete(storage, args.delete_num)

        if args.list_docs or args.search_term:
            return self._list(storage, search=args.search_term)

        if args.batch_file:
            return self._batch(args.batch_file, storage, force=args.force)

        if not args.query:
            print("Error: provide a search query, --list, --search, --stats, --batch, or --delete.",
                  file=sys.stderr)
            return 1

        return self._search_and_save(args.query, args.tag, storage, force=args.force)

    # ------------------------------------------------------------------ #
    @staticmethod
    def _list(storage, *, search: str | None = None) -> int:
        docs = storage.list_documents()
        if search:
            term = search.lower()
            docs = [d for d in docs if (
                term in d.get("query", "").lower()
                or term in d.get("file", "").lower()
                or term in d.get("tag", "").lower()
            )]
        if not docs:
            print("No matching documents." if search else "Knowledge base is empty.")
            return 0
        print(f"{'#':<4} {'Date':<22} {'Query':<50} {'Src':<5} File")
        print("-" * 110)
        for i, d in enumerate(docs, 1):
            print(
                f"{i:<4} {d['saved_utc'][:19]:<22} "
                f"{d['query'][:48]:<50} {d['sources']:<5} {d['file']}"
            )
        return 0

    @staticmethod
    def _search_and_save(query: str, tag: str, storage, *, force: bool = False) -> int:
        from ..services.search_service import OpenAISearchService

        print(f"🔍  Searching: {query}")
        svc = OpenAISearchService()
        result = svc.search(query)

        n = len({s.url for s in result.sources})
        filepath = storage.save(result, topic_tag=tag, force=force)

        if filepath is None:
            print(f"⚠️   Skipped (0 sources found). Use --force to save anyway.")
            return 1

        print(f"✅  Saved ({n} unique sources) → {filepath}")
        return 0

    @classmethod
    def _batch(cls, batch_file: str, storage, *, force: bool = False) -> int:
        """Run multiple queries from a text file.

        File format — one query per line. Optional ``tag|query`` format::

            apple_overview | Apple Intelligence LLM overview 2025
            Apple MLX framework for local inference
        """
        path = Path(batch_file)
        if not path.exists():
            print(f"Error: batch file not found: {path}", file=sys.stderr)
            return 1

        lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]

        total = len(lines)
        print(f"📋  Batch: {total} queries from {path}")
        failed = 0
        skipped = 0
        saved: list[str] = []
        for idx, line in enumerate(lines, 1):
            # Support tag|query or just query
            if "|" in line:
                tag, query = line.split("|", 1)
                tag, query = tag.strip(), query.strip()
            else:
                tag, query = "", line

            print(f"\n[{idx}/{total}] ", end="")
            try:
                rc = cls._search_and_save(query, tag, storage, force=force)
                if rc != 0:
                    skipped += 1
                else:
                    saved.append(tag or query[:40])
            except Exception as e:
                print(f"❌  Failed: {e}", file=sys.stderr)
                failed += 1

        print(f"\n{'─' * 60}")
        ok = total - failed - skipped
        print(f"📋  Batch complete: {ok} saved, {skipped} skipped (0 sources), {failed} failed out of {total}.")
        if saved:
            for s in saved:
                print(f"    ✅ {s}")
        return 0 if failed == 0 else 1

    # ------------------------------------------------------------------ #
    @staticmethod
    def _delete(storage, num: int) -> int:
        rel = storage.delete_document(num)
        if rel is None:
            docs = storage.list_documents()
            print(f"Invalid document number. Range: 1-{len(docs)}.", file=sys.stderr)
            return 1
        print(f"🗑️   Deleted #{num}: {rel}")
        return 0

    @staticmethod
    def _stats(storage) -> int:
        s = storage.stats()
        if s["documents"] == 0:
            print("Knowledge base is empty.")
            return 0
        print(f"📊  Knowledge Base Stats")
        print(f"{'─' * 40}")
        print(f"  Documents : {s['documents']}")
        print(f"  Sources   : {s['total_sources']}")
        print(f"  Avg/doc   : {s['total_sources'] / s['documents']:.1f}")
        print()
        print(f"  By date:")
        for dt, cnt in sorted(s["by_date"].items()):
            print(f"    {dt}  {cnt} docs")
        return 0
