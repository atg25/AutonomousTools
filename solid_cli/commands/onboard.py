"""onboard command — comprehensive help system for AI agents and humans.

Prints a structured guide that tells any agent exactly how to use every
command in this CLI, including examples and the directory conventions.

Usage
-----
  solid-cli onboard           # full guide
  solid-cli onboard --json    # machine-readable version for agents
  solid-cli onboard research  # help for just one command
"""
from __future__ import annotations

import json
import sys
from argparse import ArgumentParser

from ..command import Command
from ..registry import discover_commands

_GUIDE = r"""
╔══════════════════════════════════════════════════════════════════╗
║                solid-cli v1.1  —  Agent Onboarding              ║
╚══════════════════════════════════════════════════════════════════╝

Welcome! This CLI is a SOLID-architected toolbox for autonomous
research, multimodal quality review, and knowledge management.

────────────────────────────────────────────────────────────────────
 ENVIRONMENT SETUP
────────────────────────────────────────────────────────────────────
  Required env vars (set in .env or shell):
    OPENAI_API_KEY   — for the  research  command (web search)
    GEMINI_API_KEY   — for the  review    command (multimodal AI)

  Install (editable):
    python -m pip install -e .

  Run:
    python -m solid_cli <command> [args]
    # or, if console-script is installed:
    solid-cli <command> [args]
    solid-cli --version            # show version

────────────────────────────────────────────────────────────────────
 COMMANDS
────────────────────────────────────────────────────────────────────

▸ research  — Web search via OpenAI, saves Markdown reports
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli research "topic"           # search & save        │
  │ solid-cli research "topic" --tag foo # custom filename      │
  │ solid-cli research --list            # catalogue             │
  │ solid-cli research --search apple    # filter by keyword    │
  │ solid-cli research --batch file.txt  # bulk queries         │
  │ solid-cli research --stats           # aggregate stats      │
  │ solid-cli research --delete 3        # remove doc #3        │
  │ solid-cli research "topic" --force   # save even w/ 0 srcs  │
  └─────────────────────────────────────────────────────────────┘
  Output: knowledge_base/<date>/<slug>.md  +  knowledge_base/index.json
  Batch file format: one query per line, or  tag | query  per line.
  Queries returning 0 sources are skipped by default (use --force).

▸ review  — Upload image/video/audio/text to Gemini for feedback
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli review photo.png "Check composition"             │
  │ solid-cli review clip.mp4  "Summarise and review quality"  │
  │ solid-cli review song.wav  "Transcribe and assess quality" │
  │ solid-cli review code.py   "Code review for best practices"│
  │ solid-cli review --text "some text" "Check grammar"        │
  │ solid-cli review --list              # catalogue            │
  │ solid-cli review --read 1            # display feedback #1  │
  └─────────────────────────────────────────────────────────────┘
  Output: feedback/<date>/<media_type>/<slug>.md  +  feedback/index.json

▸ download — Fetch sample files for testing
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli download image             # sample PNG           │
  │ solid-cli download video             # sample MP4           │
  │ solid-cli download audio             # sample WAV           │
  │ solid-cli download all               # one of each          │
  │ solid-cli download --url URL --name f.png  # custom URL     │
  │ solid-cli download --list            # show downloads       │
  └─────────────────────────────────────────────────────────────┘
  Output: samples/<filename>

▸ read — Display a saved knowledge-base document
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli read 1                     # by index number      │
  │ solid-cli read --file 2026-02-06/foo.md  # by relative path │
  │ solid-cli read --search apple        # find first match     │
  └─────────────────────────────────────────────────────────────┘

▸ hello — Greeting (example command)
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli hello --name Alice                                │
  └─────────────────────────────────────────────────────────────┘

▸ sum — Sum integers (example command)
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli sum 1 2 3 4                                       │
  └─────────────────────────────────────────────────────────────┘

▸ onboard — This help system
  ┌─────────────────────────────────────────────────────────────┐
  │ solid-cli onboard                    # full guide           │
  │ solid-cli onboard --json             # machine-readable     │
  │ solid-cli onboard review             # help for one command │
  └─────────────────────────────────────────────────────────────┘

────────────────────────────────────────────────────────────────────
 DIRECTORY STRUCTURE
────────────────────────────────────────────────────────────────────

  knowledge_base/              ← research output
      index.json               ← searchable catalogue
      <date>/
          <topic>.md

  feedback/                    ← Gemini review output
      index.json               ← searchable catalogue
      <date>/
          images/  video/  audio/  text/  documents/
              <review>.md

  samples/                     ← downloaded test assets
      sample_image.png
      sample_video.mp4
      sample_audio.wav

────────────────────────────────────────────────────────────────────
 WORKFLOW FOR AUTONOMOUS AGENTS
────────────────────────────────────────────────────────────────────

  1. Run  solid-cli onboard --json  to get machine-parseable help.
  2. Use  solid-cli research "query"  to gather web knowledge.
     ─ Use  --batch file.txt  for many queries at once.
     ─ Use  --stats  to review library size and health.
     ─ Use  --delete N  to prune low-quality entries.
  3. Use  solid-cli download all      to get test media.
  4. Use  solid-cli review <file> "prompt"  to get Gemini feedback.
  5. Use  solid-cli research --list  and  solid-cli review --list
     to see what artefacts exist.
  6. Use  solid-cli read N  or  solid-cli review --read N
     to read any artefact.
  7. Use  solid-cli research --search "keyword"  to find docs.

  All outputs are Markdown files with structured metadata.
  All catalogues are JSON arrays in index.json files.
  Queries with 0 sources are skipped (saves agent time).
  New commands can be added by dropping a Python module in
  solid_cli/commands/ — zero framework changes needed.

────────────────────────────────────────────────────────────────────
"""


class OnboardCommand(Command):
    @property
    def name(self) -> str:
        return "onboard"

    @property
    def help(self) -> str:
        return "Comprehensive help & onboarding guide for agents and humans."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "command_name",
            nargs="?",
            default=None,
            help="Show help for a specific command.",
        )
        parser.add_argument(
            "--json", "-j",
            action="store_true",
            dest="as_json",
            help="Output machine-readable JSON for AI agents.",
        )

    def run(self, args) -> int:
        if args.as_json:
            return self._json_guide()

        if args.command_name:
            return self._command_help(args.command_name)

        print(_GUIDE)
        return 0

    # ------------------------------------------------------------------ #
    @staticmethod
    def _json_guide() -> int:
        cmds = discover_commands()
        guide = {
            "cli": "solid-cli",
            "run_prefix": "python -m solid_cli",
            "env_vars": {
                "OPENAI_API_KEY": "Required for 'research' command",
                "GEMINI_API_KEY": "Required for 'review' command",
            },
            "directories": {
                "knowledge_base": "Research output (Markdown + index.json)",
                "feedback": "Gemini review output (Markdown + index.json)",
                "samples": "Downloaded test media files",
            },
            "commands": {},
            "agent_workflow": [
                "solid-cli onboard --json",
                "solid-cli research \"<topic>\"",
                "solid-cli download all",
                "solid-cli review <file> \"<prompt>\"",
                "solid-cli review --list",
                "solid-cli research --list",
                "solid-cli read <N>",
                "solid-cli review --read <N>",
            ],
        }
        for name, cmd in sorted(cmds.items()):
            import argparse
            p = argparse.ArgumentParser(prog=f"solid-cli {name}", add_help=False)
            cmd.add_arguments(p)
            actions = []
            for a in p._actions:
                actions.append({
                    "flags": a.option_strings or [a.dest],
                    "help": a.help or "",
                    "required": a.required if hasattr(a, 'required') else False,
                })
            guide["commands"][name] = {
                "help": cmd.help,
                "arguments": actions,
            }

        print(json.dumps(guide, indent=2))
        return 0

    @staticmethod
    def _command_help(name: str) -> int:
        cmds = discover_commands()
        if name not in cmds:
            print(f"Unknown command: {name}", file=sys.stderr)
            print(f"Available: {', '.join(sorted(cmds.keys()))}", file=sys.stderr)
            return 1
        cmd = cmds[name]
        import argparse
        p = argparse.ArgumentParser(
            prog=f"solid-cli {name}",
            description=cmd.help,
        )
        cmd.add_arguments(p)
        p.print_help()
        return 0
