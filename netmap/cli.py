"""Milestone 6: command-line interface that ties everything together."""

from __future__ import annotations

import argparse
import sys
import time

from . import discovery, enrich, localinfo, path, report
from .i18n import LANGUAGE_NAMES, SUPPORTED, resolve_lang, t, type_name


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="netmap",
        description="Map your home network and explain how it works. "
                    "Only scan networks you own or have permission to scan.",
    )
    parser.add_argument("--out", help="write a Markdown report (with diagram) to this file")
    parser.add_argument("--json", help="write raw scan data as JSON to this file")
    parser.add_argument("--html", help="write an HTML report you can open in a browser")
    parser.add_argument("--subnet", help="range to scan, e.g. 10.5.0.0/24 (default: your network, "
                                         "or the /24 around you if it's very large)")
    parser.add_argument("--lang", choices=SUPPORTED, default=None,
                        help="output language: " + ", ".join(f"{k} ({v})" for k, v in LANGUAGE_NAMES.items())
                             + ". Default: the NETMAP_LANG environment variable, or English")
    parser.add_argument("--no-trace", action="store_true", help="skip the traceroute")
    parser.add_argument("--no-dns", action="store_true", help="skip hostname lookups")
    parser.add_argument("--timeout", type=int, default=500, help="ping timeout in ms (default 500)")
    return parser


def print_table(devices, lang: str) -> None:
    header = (f"{t('cli_col_ip', lang):<16} {t('cli_col_type', lang):<22} "
              f"{t('cli_col_vendor', lang):<28} {t('cli_col_hostname', lang)}")
    print(header)
    print("-" * len(header))
    for d in devices:
        tag = (f" {t('cli_tag_you', lang)}" if d.is_self
               else f" {t('cli_tag_router', lang)}" if d.is_gateway else "")
        vendor = d.vendor or (t("private_mac", lang) if d.randomized_mac else "")
        print(f"{d.ip:<16} {type_name(d.device_type, lang)[:22]:<22} {vendor[:27]:<28} "
              f"{(d.hostname or '')}{tag}")


def write_file(filename: str, content: str, lang: str) -> None:
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print(t("cli_saved", lang, filename=filename))


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    lang = resolve_lang(args.lang)
    # Make sure the Windows console can print Ukrainian, German and Spanish characters
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    start = time.time()
    try:
        info = localinfo.get_network_info()
        print(t("cli_header", lang, ip=info.local_ip, subnet=info.subnet, router=info.gateway or "?"))

        scan_range = discovery.choose_scan_range(info, args.subnet)
        if scan_range != info.subnet and not args.subnet:
            print(t("cli_large_network", lang, subnet=info.subnet, scan_range=scan_range))
        print(t("cli_scanning", lang, scan_range=scan_range))
        devices = discovery.discover_devices(info, timeout_ms=args.timeout, scan_range=scan_range)

        print(t("cli_identifying", lang))
        devices = enrich.enrich(devices, resolve_names=not args.no_dns)

        hops = []
        if not args.no_trace:
            print(t("cli_tracing", lang))
            hops = path.traceroute()

        print()
        print_table(devices, lang)
        print()
        print(report.explain(info, devices, lang))
        print()

        if args.out:
            write_file(args.out, report.to_markdown(info, devices, hops, lang), lang)
        if args.json:
            write_file(args.json, report.to_json(info, devices, hops, lang), lang)
        if args.html:
            write_file(args.html, report.to_html(info, devices, hops, lang), lang)
        if not (args.out or args.json or args.html):
            print(t("cli_tip", lang))

        print(t("cli_done", lang, seconds=f"{time.time() - start:.1f}"))
        return 0
    except KeyboardInterrupt:
        print("\n" + t("cli_cancelled", lang))
        return 130
    except ValueError as e:
        print(t("cli_error", lang, message=e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
