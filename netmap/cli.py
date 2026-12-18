"""Milestone 6: command-line interface that ties everything together."""

from __future__ import annotations

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="netmap",
        description="Map your home network and explain how it works.",
    )
    parser.add_argument("--out", help="write a Markdown report to this file")
    parser.add_argument("--json", help="write raw scan data as JSON to this file")
    parser.add_argument("--no-trace", action="store_true", help="skip the traceroute")
    parser.add_argument("--timeout", type=int, default=500, help="ping timeout in ms (default 500)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    # TODO: the pipeline. Roughly:
    #   1. info = localinfo.get_network_info(); print the subnet you're scanning
    #   2. devices = discovery.discover_devices(info, args.timeout)
    #   3. devices = enrich.enrich(devices)
    #   4. hops = [] if args.no_trace else path.traceroute()
    #   5. print a short summary table to the console
    #   6. if args.out:  write report.to_markdown(...)
    #      if args.json: write report.to_json(...)
    #
    # Wrap it in try/except KeyboardInterrupt so Ctrl+C exits cleanly.
    print("NetMap is not implemented yet. Start with docs/MILESTONES.md!")
    return 1


if __name__ == "__main__":
    sys.exit(main())
