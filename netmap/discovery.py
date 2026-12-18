"""Milestone 2: find the devices on the network."""

from __future__ import annotations

import ipaddress
import platform
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

from .models import Device, NetworkInfo

MAX_HOSTS = 1024  # refuse to sweep huge networks (e.g. a /16) by accident
IS_WINDOWS = platform.system() == "Windows"

IP_RE = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
MAC_RE = re.compile(r"(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}")


def ping(ip: str, timeout_ms: int = 500) -> bool:
    """Ping `ip` once. Return True if it replied.

    On Windows, "Destination host unreachable" can still return exit code 0,
    so we look for "TTL=" in the output, which only appears in a real reply.
    """
    if IS_WINDOWS:
        cmd = ["ping", "-n", "1", "-w", str(timeout_ms), ip]
    else:
        cmd = ["ping", "-c", "1", "-W", str(max(1, round(timeout_ms / 1000))), ip]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True,
                                timeout=timeout_ms / 1000 + 2)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and "ttl=" in result.stdout.lower()


def sort_ips(ips) -> list[str]:
    """Sort IPs numerically (so .9 comes before .10)."""
    return sorted(set(ips), key=ipaddress.ip_address)


def ping_sweep(subnet: str, workers: int = 100, timeout_ms: int = 500) -> list[str]:
    """Ping every host in `subnet` in parallel; return IPs that replied, sorted."""
    network = ipaddress.ip_network(subnet, strict=False)
    hosts = [str(h) for h in network.hosts()]
    if len(hosts) > MAX_HOSTS:
        raise ValueError(f"{subnet} has {len(hosts)} addresses; refusing to scan more than {MAX_HOSTS}")

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = pool.map(lambda ip: (ip, ping(ip, timeout_ms)), hosts)
        alive = [ip for ip, ok in results if ok]
    return sort_ips(alive)


def parse_arp_table(text: str) -> dict[str, str]:
    """Parse the output of `arp -a` (Windows or Linux/macOS format) into {ip: mac}.

    Skips broadcast, multicast and <incomplete> entries. MACs are returned as
    found; normalising them is enrich.py's job.
    """
    table: dict[str, str] = {}
    for line in text.splitlines():
        if "Interface:" in line:          # Windows section header
            continue
        ip_match = IP_RE.search(line)
        mac_match = MAC_RE.search(line)
        if not ip_match or not mac_match:  # also skips <incomplete>
            continue
        ip, mac = ip_match.group(1), mac_match.group(0)
        if mac.lower().replace("-", ":") == "ff:ff:ff:ff:ff:ff":
            continue
        try:
            if ipaddress.ip_address(ip).is_multicast:
                continue
        except ValueError:
            continue
        table[ip] = mac
    return table


def read_arp_table() -> dict[str, str]:
    """Run `arp -a` and parse it."""
    try:
        result = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return {}
    return parse_arp_table(result.stdout)


def merge_devices(info: NetworkInfo, alive: list[str], arp: dict[str, str]) -> list[Device]:
    """Combine ping replies and ARP entries into Device objects.

    Kept separate from discover_devices() so it can be tested without a network.
    """
    network = ipaddress.ip_network(info.subnet, strict=False)
    ips = {ip for ip in list(alive) + list(arp) if ipaddress.ip_address(ip) in network}
    ips.discard(str(network.network_address))
    ips.discard(str(network.broadcast_address))
    ips.add(info.local_ip)                 # we're always on our own network
    if info.gateway and ipaddress.ip_address(info.gateway) in network:
        ips.add(info.gateway)

    return [
        Device(
            ip=ip,
            mac=arp.get(ip),
            is_gateway=(ip == info.gateway),
            is_self=(ip == info.local_ip),
        )
        for ip in sort_ips(ips)
    ]


def choose_scan_range(info: NetworkInfo, override: str | None = None) -> str:
    """Pick which addresses to scan.

    Big networks (e.g. a /16 with 65,534 addresses) would take far too long,
    so we fall back to the /24 (254 addresses) around our own IP, which is
    where home devices almost always are. `override` lets the user choose.
    """
    if override:
        return str(ipaddress.ip_network(override, strict=False))
    network = ipaddress.ip_network(info.subnet, strict=False)
    if network.num_addresses - 2 <= MAX_HOSTS:
        return str(network)
    return str(ipaddress.ip_network(f"{info.local_ip}/24", strict=False))


def discover_devices(info: NetworkInfo, timeout_ms: int = 500,
                     scan_range: str | None = None) -> list[Device]:
    """Find all devices on the local subnet.

    1. Ping sweep: finds devices that answer ping, and fills the OS ARP cache.
    2. Read the ARP table: catches devices that block ping but still had to
       answer ARP (every device must, to receive any traffic on a LAN).
    """
    alive = ping_sweep(scan_range or choose_scan_range(info), timeout_ms=timeout_ms)
    arp = read_arp_table()
    return merge_devices(info, alive, arp)
