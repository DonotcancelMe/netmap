"""Milestone 6: command-line interface that ties everything together."""

from __future__ import annotations

import argparse
import sys
import time

from . import discovery, enrich, localinfo, path, report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="netmap",
        description="Map your home network and explain how it works. "
                    "Only scan networks you own or have permission to scan.",
    )
    parser.add_argument("--out", help="write a Markdown report (with diagram) to this file")
    parser.add_argument("--json", help="write raw scan data as JSON to this file")
    parser.add_argument("--html", help="write an HTML report you can open in a browser")
    parser.add_argument("--no-trace", action="store_true", help="skip the traceroute")
    parser.add_argument("--no-dns", action="store_true", help="skip hostname lookups")
    parser.add_argument("--subnet", help="range to scan, e.g. 10.5.0.0/24 (default: your network, "
                                         "or the /24 around you if it's very large)")
    parser.add_argument("--timeout", type=int, default=500, help="ping timeout in ms (default 500)")
    return parser


def print_table(devices) -> None:
    header = f"{'IP':<16} {'TYPE':<9} {'VENDOR':<28} HOSTNAME"
    print(header)
    print("-" * len(header))
    for d in devices:
        tag = " (you)" if d.is_self else " (router)" if d.is_gateway else ""
        vendor = d.vendor or ("private MAC" if d.randomized_mac else "")
        print(f"{d.ip:<16} {d.device_type:<9} {vendor[:27]:<28} {(d.hostname or '')}{tag}")


def write_file(filename: str, content: str) -> None:
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Saved {filename}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    start = time.time()
    try:
        info = localinfo.get_network_info()
        print(f"Your IP {info.local_ip} | network {info.subnet} | router {info.gateway or '?'}")

        scan_range = discovery.choose_scan_range(info, args.subnet)
        if scan_range != info.subnet and not args.subnet:
            print(f"Your network {info.subnet} is very large, so scanning the "
                  f"254 addresses around you ({scan_range}). Use --subnet to change this.")
        print(f"Scanning {scan_range} for devices (this takes a few seconds)...")
        devices = discovery.discover_devices(info, timeout_ms=args.timeout, scan_range=scan_range)

        print("Identifying devices...")
        devices = enrich.enrich(devices, resolve_names=not args.no_dns)

        hops = []
        if not args.no_trace:
            print("Tracing the path to the internet (up to ~30 seconds)...")
            hops = path.traceroute()

        print()
        print_table(devices)
        print()
        print(report.explain(info, devices))
        print()

        if args.out:
            write_file(args.out, report.to_markdown(info, devices, hops))
        if args.json:
            write_file(args.json, report.to_json(info, devices, hops))
        if args.html:
            write_file(args.html, report.to_html(info, devices, hops))
        if not (args.out or args.json or args.html):
            print("Tip: add  --html report.html  to save a report with a network diagram.")

        print(f"Done in {time.time() - start:.1f}s.")
        return 0
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130
    except ValueError as e:
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
