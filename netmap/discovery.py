"""Milestone 2: find the devices on the network."""

from __future__ import annotations

import ipaddress
import platform
import subprocess
from concurrent.futures import ThreadPoolExecutor

from .models import Device, NetworkInfo

MAX_HOSTS = 1024  # refuse to sweep huge networks (e.g. a /16) by accident


def ping(ip: str, timeout_ms: int = 500) -> bool:
    """Ping `ip` once. Return True if it replied.

    HINT: the flags differ by OS:
      - Windows: ping -n 1 -w <timeout_ms> <ip>
      - Linux:   ping -c 1 -W <timeout_seconds> <ip>
    Use subprocess.run(..., stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    and check returncode == 0.
    GOTCHA: on Windows, "Destination host unreachable" can still return 0.
    Consider capturing stdout and checking for "TTL=" instead.
    """
    # TODO
    raise NotImplementedError


def ping_sweep(subnet: str, workers: int = 100, timeout_ms: int = 500) -> list[str]:
    """Ping every host in `subnet` in parallel; return IPs that replied, sorted.

    HINT:
      - ipaddress.ip_network(subnet).hosts() gives every usable address
      - raise ValueError if there are more than MAX_HOSTS
      - ThreadPoolExecutor(max_workers=workers).map(...)
      - sort IPs numerically, not as strings! ("192.168.1.10" < "192.168.1.9"
        as strings). key=ipaddress.ip_address helps.
    """
    # TODO
    raise NotImplementedError


def parse_arp_table(text: str) -> dict[str, str]:
    """Parse the output of `arp -a` into {ip: mac}.

    Must handle BOTH formats:

    Windows:
        Interface: 192.168.1.23 --- 0x5
          Internet Address      Physical Address      Type
          192.168.1.1           a0-b1-c2-d3-e4-f5     dynamic
          192.168.1.255         ff-ff-ff-ff-ff-ff     static

    Linux / macOS:
        router.lan (192.168.1.1) at a0:b1:c2:d3:e4:f5 [ether] on wlan0
        ? (192.168.1.40) at <incomplete> on wlan0

    Rules:
      - skip broadcast (ff:ff:ff:ff:ff:ff) and multicast (IPs 224.0.0.0-239.255.255.255)
      - skip "<incomplete>" entries
      - return MACs exactly as found (normalising is enrich.py's job)

    HINT: one regex for IPs and one for MACs per line is enough.
    MAC regex idea: r"([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}"
    """
    # TODO
    raise NotImplementedError


def read_arp_table() -> dict[str, str]:
    """Run `arp -a` and parse it."""
    # TODO: subprocess.run(["arp", "-a"], capture_output=True, text=True)
    raise NotImplementedError


def discover_devices(info: NetworkInfo, timeout_ms: int = 500) -> list[Device]:
    """Find all devices on the local subnet.

    Steps:
      1. ping_sweep(info.subnet): this also fills the OS ARP cache
      2. read_arp_table(): devices that ignore ping often still show up here!
      3. merge: every IP that replied OR is in the ARP table (and is inside
         info.subnet) becomes a Device
      4. mark is_gateway (ip == info.gateway) and is_self (ip == info.local_ip)
    """
    # TODO
    raise NotImplementedError
