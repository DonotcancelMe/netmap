"""Milestone 5: turn scan results into a diagram and a readable report."""

from __future__ import annotations

import ipaddress
import json
from datetime import datetime

from .models import Device, Hop, NetworkInfo, to_dict

# Emoji make the diagram readable at a glance (Mermaid on GitHub supports them)
TYPE_ICONS = {
    "router": "📡",
    "computer": "💻",
    "phone": "📱",
    "tv": "📺",
    "printer": "🖨️",
    "iot": "💡",
    "unknown": "❓",
}


def node_id(ip: str) -> str:
    """Mermaid node IDs can't contain dots. "192.168.1.5" -> "n192_168_1_5"."""
    return "n" + ip.replace(".", "_")


def to_mermaid(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Build a Mermaid `graph TD` diagram.

    Target shape:

        graph TD
            internet((🌐 Internet))
            n1_1_1_1[🌍 1.1.1.1]
            internet --- n1_1_1_1
            n1_1_1_1 --- n192_168_1_1
            n192_168_1_1[📡 Router<br/>192.168.1.1<br/>TP-Link]
            n192_168_1_1 --- n192_168_1_23
            n192_168_1_23[💻 This computer<br/>192.168.1.23<br/>Lenovo]
            ...

    Requirements (the tests check these):
      - first line is "graph TD"
      - contains an internet node
      - every device appears, using node_id(device.ip)
      - the gateway connects to every other device
      - public hops from traceroute (not private, not None) sit between the
        router and the internet; if there are none, connect router -> internet
      - the device with is_self=True is labelled "This computer"

    HINTS:
      - build a list of lines, then "\n".join(lines)
      - ipaddress.ip_address(ip).is_private tells you if a hop is inside a LAN
      - escape or remove characters Mermaid dislikes in labels: quotes, [ ] ( )
      - if there's no gateway, connect devices straight to a "LAN" node instead
    """
    # TODO
    raise NotImplementedError


def explain(info: NetworkInfo, devices: list[Device]) -> str:
    """Write a short plain-English explanation for non-technical readers.

    Example:
        Your computer (192.168.1.23) is on the network 192.168.1.0/24, which
        has room for 254 devices. 7 devices are currently online. All traffic
        to the internet goes through your router at 192.168.1.1.
        Found: 2 computers, 3 phones, 1 TV, 1 unknown device.
        2 devices use randomised MAC addresses (a privacy feature on modern
        phones), so their manufacturer can't be identified.

    HINT: collections.Counter(d.device_type for d in devices)
    and ipaddress.ip_network(info.subnet).num_addresses - 2.
    """
    # TODO
    raise NotImplementedError


def to_markdown(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Full report. Suggested sections:

        # Network report: <date>
        ## Summary          <- explain()
        ## Diagram          <- ```mermaid ... ```
        ## Devices          <- table: IP | Type | Hostname | Vendor | MAC
        ## Path to internet <- table of hops
        ## Network details  <- subnet, gateway, DNS
    """
    # TODO
    raise NotImplementedError


def to_json(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Export everything as pretty JSON (use models.to_dict).

    Shape (the tests check the top-level keys):
        {"scanned_at": "...", "network": {...}, "devices": [...], "hops": [...]}
    """
    # TODO
    raise NotImplementedError
