"""Milestone 4: trace the route from your network to the internet."""

from __future__ import annotations

import platform
import subprocess

from .models import Hop


def parse_traceroute(text: str) -> list[Hop]:
    """Parse traceroute output into a list of Hops.

    Windows (`tracert -d -h 15 1.1.1.1`):
          1     2 ms     1 ms     1 ms  192.168.1.1
          2    12 ms    11 ms    13 ms  10.20.0.1
          3     *        *        *     Request timed out.
          4    15 ms    14 ms    14 ms  1.1.1.1

    Linux (`traceroute -n -m 15 1.1.1.1`):
        traceroute to 1.1.1.1 (1.1.1.1), 15 hops max, 60 byte packets
         1  192.168.1.1  1.123 ms  0.998 ms  1.050 ms
         2  10.20.0.1  11.5 ms  12.0 ms  11.8 ms
         3  * * *
         4  1.1.1.1  14.2 ms  14.0 ms  14.1 ms

    Rules:
      - only lines that START (after whitespace) with a hop number count
      - timed-out hops -> Hop(number, ip=None, rtt_ms=None)
      - rtt_ms = the FIRST time on the line (Windows "<1 ms" -> 1.0)

    HINT: strip the line, check line.split()[0].isdigit(), then find the IP with
    a regex like r"\b(\d{1,3}(?:\.\d{1,3}){3})\b" and the first number before "ms".
    Careful: on Linux the IP comes BEFORE the times, on Windows AFTER.
    """
    # TODO
    raise NotImplementedError


def traceroute(target: str = "1.1.1.1", max_hops: int = 15) -> list[Hop]:
    """Run the OS traceroute command and parse it.

    Windows: ["tracert", "-d", "-h", str(max_hops), target]
    Linux:   ["traceroute", "-n", "-m", str(max_hops), target]
    (`-d` / `-n` skip DNS lookups, which makes it MUCH faster.)
    Return [] if the command isn't installed (FileNotFoundError).
    """
    # TODO
    raise NotImplementedError
