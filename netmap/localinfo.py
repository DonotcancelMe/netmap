"""Milestone 1: figure out which network we're on."""

from __future__ import annotations

import ipaddress
import platform
import socket
import subprocess

import psutil

from .models import NetworkInfo

IS_WINDOWS = platform.system() == "Windows"


def _run(cmd: list[str]) -> str:
    """Run a command and return its output ("" if it fails or isn't installed)."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def get_local_ip() -> str:
    """Return this machine's LAN IP address.

    Trick: "connecting" a UDP socket sends no packets, but makes the OS choose
    which network interface it would use to reach the internet. getsockname()
    then tells us that interface's IP address.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"  # no network connection
    finally:
        sock.close()


def calculate_subnet(ip: str, netmask: str) -> str:
    """Return the CIDR subnet for an IP + netmask.

    calculate_subnet("192.168.1.23", "255.255.255.0") -> "192.168.1.0/24"

    strict=False lets us pass a host address (.23); ipaddress zeroes the host
    bits for us to get the network address (.0).
    """
    return str(ipaddress.ip_network(f"{ip}/{netmask}", strict=False))


def get_interface(ip: str) -> tuple[str | None, str | None]:
    """Return (interface name, netmask) for the interface that owns `ip`."""
    for name, addresses in psutil.net_if_addrs().items():
        for addr in addresses:
            if addr.family == socket.AF_INET and addr.address == ip:
                return name, addr.netmask
    return None, None


def get_netmask(ip: str) -> str:
    """Return the netmask of the interface that owns `ip` (defaults to /24)."""
    _, netmask = get_interface(ip)
    return netmask or "255.255.255.0"


def parse_route_print(text: str, local_ip: str | None = None) -> str | None:
    """Find the default gateway in Windows `route print -4` output.

    The default route is the row whose destination AND netmask are 0.0.0.0:
        Network Destination  Netmask   Gateway       Interface     Metric
                  0.0.0.0    0.0.0.0   192.168.1.1   192.168.1.23  25
    If there are several (e.g. Wi-Fi + VPN), prefer the one on our interface.
    This works whatever language Windows is set to, unlike parsing ipconfig.
    """
    candidates = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] == "0.0.0.0" and parts[1] == "0.0.0.0":
            candidates.append((parts[2], parts[3]))
    for gateway, interface in candidates:
        if interface == local_ip:
            return gateway
    return candidates[0][0] if candidates else None


def parse_ip_route(text: str) -> str | None:
    """Find the default gateway in Linux `ip route` output.

        default via 192.168.1.1 dev wlan0 proto dhcp metric 600
    """
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] == "default" and parts[1] == "via":
            return parts[2]
    return None


def get_gateway(local_ip: str | None = None) -> str | None:
    """Return the default gateway (router) IP, or None if not found."""
    if IS_WINDOWS:
        return parse_route_print(_run(["route", "print", "-4"]), local_ip)
    return parse_ip_route(_run(["ip", "route"]))


def parse_resolv_conf(text: str) -> list[str]:
    """Extract DNS servers from /etc/resolv.conf content."""
    servers = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] == "nameserver":
            servers.append(parts[1])
    return servers


def get_dns_servers(interface: str | None = None) -> list[str]:
    """Return the IPv4 DNS servers this machine uses (empty list if unknown)."""
    if IS_WINDOWS:
        cmd = "Get-DnsClientServerAddress -AddressFamily IPv4"
        if interface:
            cmd += f" -InterfaceAlias '{interface}'"
        cmd += " | Select-Object -ExpandProperty ServerAddresses"
        output = _run(["powershell", "-NoProfile", "-Command", cmd])
        servers = [line.strip() for line in output.splitlines() if line.strip()]
    else:
        try:
            with open("/etc/resolv.conf", encoding="utf-8") as f:
                servers = parse_resolv_conf(f.read())
        except OSError:
            servers = []
    # remove duplicates but keep order
    return list(dict.fromkeys(servers))


def get_network_info() -> NetworkInfo:
    """Put it all together."""
    local_ip = get_local_ip()
    interface, netmask = get_interface(local_ip)
    netmask = netmask or "255.255.255.0"
    return NetworkInfo(
        local_ip=local_ip,
        netmask=netmask,
        subnet=calculate_subnet(local_ip, netmask),
        gateway=get_gateway(local_ip),
        dns_servers=get_dns_servers(interface),
        interface=interface,
    )


if __name__ == "__main__":
    info = get_network_info()
    print(f"Interface : {info.interface}")
    print(f"Your IP   : {info.local_ip}")
    print(f"Netmask   : {info.netmask}")
    print(f"Subnet    : {info.subnet}")
    print(f"Router    : {info.gateway}")
    print(f"DNS       : {', '.join(info.dns_servers) or 'unknown'}")
