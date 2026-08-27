"""Optional CLI. The console is the product; this prints the same engine report."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="liftline", description="Liftline marketing OS")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("report", help="Render the analyst brief for the demo workspace")
    sub.add_parser("version", help="Print engine version")
    args = parser.parse_args(argv)

    if args.cmd == "version" or args.cmd is None:
        from liftline import __version__

        sys.stdout.write(f"liftline {__version__}\n")
        return 0

    if args.cmd == "report":
        from liftline.demo import seed_harbor, workspace_view

        ws = seed_harbor()
        ws.settle()
        brief = workspace_view(ws)["brief"]
        sys.stdout.write(brief["markdown"])
        if not str(brief["markdown"]).endswith("\n"):
            sys.stdout.write("\n")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
