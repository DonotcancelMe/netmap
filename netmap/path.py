"""Milestone 4: trace the route from your network to the internet."""

from __future__ import annotations

import platform
import re
import subprocess

from .models import Hop

IP_RE = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
RTT_RE = re.compile(r"<?(\d+(?:\.\d+)?)\s*ms")


def parse_traceroute(text: str) -> list[Hop]:
    """Parse Windows `tracert` or Linux `traceroute` output into Hops.

    Only lines starting with a hop number count. Timed-out hops (* * *) get
    ip=None. rtt_ms is the first time on the line (Windows "<1 ms" -> 1.0).
    """
    hops: list[Hop] = []
    for line in text.splitlines():
        parts = line.split()
        if not parts or not parts[0].isdigit():
            continue
        rest = line.strip()[len(parts[0]):]
        ip_match = IP_RE.search(rest)
        if not ip_match:
            hops.append(Hop(int(parts[0]), None, None))
            continue
        rtt_match = RTT_RE.search(rest)
        hops.append(Hop(int(parts[0]), ip_match.group(1),
                        float(rtt_match.group(1)) if rtt_match else None))
    return hops


def traceroute(target: str = "1.1.1.1", max_hops: int = 15) -> list[Hop]:
    """Run the OS traceroute command and parse it ([] if unavailable).

    -d / -n skip DNS lookups, which makes it much faster.
    """
    if platform.system() == "Windows":
        cmd = ["tracert", "-d", "-h", str(max_hops), "-w", "1000", target]
    else:
        cmd = ["traceroute", "-n", "-m", str(max_hops), "-w", "1", target]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return []
    return parse_traceroute(result.stdout)
