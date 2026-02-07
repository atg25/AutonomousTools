import sys
from typing import Optional


def main(argv: Optional[list] = None) -> int:
    import argparse
    from . import __version__
    from .registry import discover_commands

    cmds = discover_commands()

    parser = argparse.ArgumentParser(prog="solid-cli")
    parser.add_argument(
        "--version", "-V",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    subparsers = parser.add_subparsers(dest="command")

    for name, cmd in sorted(cmds.items()):
        sp = subparsers.add_parser(name, help=cmd.help)
        cmd.add_arguments(sp)
        sp.set_defaults(_command=name)

    args = parser.parse_args(argv)

    if not getattr(args, "command", None):
        parser.print_help()
        return 0

    cmd = cmds[args._command]
    try:
        rc = cmd.run(args)
        return rc if isinstance(rc, int) else 0
    except Exception as e:
        print(f"Error running command {args._command}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
