"""Milestone 1: figure out which network we're on."""

from __future__ import annotations

import ipaddress
import socket

from .models import NetworkInfo


def get_local_ip() -> str:
    """Return this machine's LAN IP address.

    HINT: a neat trick is to create a UDP socket and "connect" it to a public
    IP (e.g. 8.8.8.8, port 80). No packets are actually sent for UDP connect,
    but the OS picks the outgoing interface, and `sock.getsockname()[0]` tells
    you which local IP it chose.
    """
    # TODO
    raise NotImplementedError


def calculate_subnet(ip: str, netmask: str) -> str:
    """Return the CIDR subnet for an IP + netmask.

    calculate_subnet("192.168.1.23", "255.255.255.0") -> "192.168.1.0/24"

    HINT: look at ipaddress.ip_interface() or ipaddress.ip_network(..., strict=False)
    """
    # TODO
    raise NotImplementedError


def get_netmask(ip: str) -> str:
    """Return the netmask of the interface that owns `ip`.

    HINT: the `psutil` package has psutil.net_if_addrs(). Loop over the
    interfaces, find the address that matches `ip` (family socket.AF_INET),
    and read `.netmask`. Also return/remember the interface name if you like.
    """
    # TODO
    raise NotImplementedError


def get_gateway() -> str | None:
    """Return the default gateway (router) IP, or None if not found.

    HINT (no extra packages):
      - Windows: run `ipconfig` with subprocess and find "Default Gateway"
      - Linux:   run `ip route` and parse the line starting with "default via"
    Use platform.system() to choose. Put the PARSING in a separate function
    (e.g. parse_ip_route(text)) so you can unit-test it without a network.
    """
    # TODO
    raise NotImplementedError


def get_dns_servers() -> list[str]:
    """Return the DNS servers the machine uses.

    HINT:
      - Linux: read /etc/resolv.conf, lines starting with "nameserver"
      - Windows: `ipconfig /all` → "DNS Servers" (following indented lines too)
    Return an empty list rather than crashing if you can't find them.
    """
    # TODO
    raise NotImplementedError


def get_network_info() -> NetworkInfo:
    """Put it all together."""
    # TODO: call the functions above and return a NetworkInfo
    raise NotImplementedError


if __name__ == "__main__":
    print(get_network_info())
