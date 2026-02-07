"""download command — fetch sample files from the web for testing.

Usage examples
--------------
  solid-cli download image        # download a sample image
  solid-cli download video        # download a sample video
  solid-cli download audio        # download a sample audio file
  solid-cli download all          # download one of each
  solid-cli download --list       # show what's been downloaded
  solid-cli download --url "https://example.com/file.png" --name my_file.png
"""
from __future__ import annotations

import sys
import urllib.request
from argparse import ArgumentParser
from pathlib import Path

from ..command import Command

# ── Built-in sample URLs (public-domain / CC0) ──────────────────
_SAMPLES = {
    "image": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png",
        "filename": "sample_image.png",
        "desc": "PNG transparency demo from Wikimedia Commons",
    },
    "video": {
        "url": "https://www.w3schools.com/html/mov_bbb.mp4",
        "filename": "sample_video.mp4",
        "desc": "Big Buck Bunny clip (~800 KB, w3schools mirror)",
    },
    "audio": {
        "url": "https://www.w3schools.com/html/horse.ogg",
        "filename": "sample_audio.ogg",
        "desc": "Short OGG audio clip (~17 KB, w3schools)",
    },
}


class DownloadCommand(Command):
    @property
    def name(self) -> str:
        return "download"

    @property
    def help(self) -> str:
        return "Download sample image/video/audio files for testing."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "kind",
            nargs="?",
            default=None,
            choices=["image", "video", "audio", "all"],
            help="Type of sample to download, or 'all'.",
        )
        parser.add_argument(
            "--url",
            default=None,
            help="Custom URL to download.",
        )
        parser.add_argument(
            "--name",
            default=None,
            help="Filename to save as (used with --url).",
        )
        parser.add_argument(
            "--dir", "-d",
            default="samples",
            dest="out_dir",
            help="Output directory (default: ./samples).",
        )
        parser.add_argument(
            "--list", "-l",
            action="store_true",
            dest="list_files",
            help="List downloaded sample files.",
        )

    def run(self, args) -> int:
        out = Path(args.out_dir)

        if args.list_files:
            return self._list(out)

        if args.url:
            name = args.name or args.url.rsplit("/", 1)[-1] or "download"
            return self._fetch(args.url, out / name)

        if not args.kind:
            print("Error: specify a kind (image/video/audio/all), --url, or --list.",
                  file=sys.stderr)
            return 1

        kinds = list(_SAMPLES.keys()) if args.kind == "all" else [args.kind]
        for k in kinds:
            info = _SAMPLES[k]
            dest = out / info["filename"]
            rc = self._fetch(info["url"], dest, desc=info["desc"])
            if rc != 0:
                return rc
        return 0

    # ------------------------------------------------------------------ #
    @staticmethod
    def _fetch(url: str, dest: Path, desc: str = "") -> int:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            print(f"   ⏭️  Already exists: {dest}")
            return 0
        label = desc or url
        print(f"   ⬇️  Downloading: {label}")
        print(f"       → {dest}")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "solid-cli/0.1"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                dest.write_bytes(resp.read())
            size_kb = dest.stat().st_size / 1024
            print(f"   ✅  Saved ({size_kb:.0f} KB)")
            return 0
        except Exception as e:
            print(f"   ❌  Failed: {e}", file=sys.stderr)
            return 2

    @staticmethod
    def _list(out: Path) -> int:
        if not out.exists():
            print("No samples downloaded yet.")
            return 0
        files = sorted(out.rglob("*"))
        files = [f for f in files if f.is_file()]
        if not files:
            print("No samples downloaded yet.")
            return 0
        print(f"{'#':<4} {'Size':<12} File")
        print("-" * 50)
        for i, f in enumerate(files, 1):
            size = f.stat().st_size
            if size >= 1024 * 1024:
                sz = f"{size / (1024*1024):.1f} MB"
            else:
                sz = f"{size / 1024:.0f} KB"
            print(f"{i:<4} {sz:<12} {f.relative_to(out.parent)}")
        return 0
