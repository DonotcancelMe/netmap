"""Data classes shared by every module. These are done for you."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class NetworkInfo:
    """Information about the network this machine is connected to."""

    local_ip: str            # e.g. "192.168.1.23"
    netmask: str             # e.g. "255.255.255.0"
    subnet: str              # CIDR, e.g. "192.168.1.0/24"
    gateway: str | None      # router IP, e.g. "192.168.1.1"
    dns_servers: list[str] = field(default_factory=list)
    interface: str | None = None


@dataclass
class Device:
    """A device found on the local network."""

    ip: str
    mac: str | None = None
    hostname: str | None = None
    vendor: str | None = None
    device_type: str = "unknown"   # router, computer, phone, tv, printer, iot, unknown
    is_gateway: bool = False
    is_self: bool = False
    randomized_mac: bool = False
    open_ports: list[int] = field(default_factory=list)  # stretch goal

    def label(self) -> str:
        """Short human-friendly name for diagrams."""
        name = self.hostname or self.vendor or self.device_type.title()
        return f"{name} ({self.ip})"


@dataclass
class Hop:
    """One hop in a traceroute."""

    number: int
    ip: str | None          # None when the hop timed out (* * *)
    rtt_ms: float | None = None


def to_dict(obj) -> dict:
    """Convert any of the dataclasses above to a plain dict (for JSON)."""
    return asdict(obj)
