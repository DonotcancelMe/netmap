"""Milestone 3: work out what each device is."""

from __future__ import annotations

import re
import socket
from concurrent.futures import ThreadPoolExecutor

from .models import Device

# Keyword rules for guessing device type. Extend these as you meet real devices!
VENDOR_HINTS = {
    "router": ["tp-link", "netgear", "asus", "ubiquiti", "mikrotik", "linksys",
               "huawei", "zyxel", "sagemcom", "technicolor", "arris"],
    "phone": ["apple", "samsung", "xiaomi", "oneplus", "google", "oppo"],
    "computer": ["lenovo", "dell", "hewlett", "hp inc", "intel", "microsoft",
                 "acer", "asustek", "micro-star", "gigabyte"],
    "tv": ["lg electronics", "sony", "roku", "tcl", "hisense", "vizio"],
    "printer": ["brother", "canon", "epson", "lexmark", "kyocera"],
    "iot": ["espressif", "tuya", "amazon", "sonos", "philips", "nest", "ring"],
}

HOSTNAME_HINTS = {
    "phone": ["iphone", "android", "galaxy", "pixel"],
    "computer": ["desktop", "laptop", "-pc", "macbook", "thinkpad"],
    "tv": ["tv", "chromecast", "firetv", "roku"],
    "printer": ["printer", "print", "epson", "hp-"],
    "iot": ["esp", "echo", "alexa", "nest", "plug", "bulb", "cam"],
}

_lookup = None  # MacLookup instance, created on first use


def normalize_mac(mac: str | None) -> str | None:
    """Normalise a MAC to upper-case colon form, or None if it isn't a MAC.

    Accepts aa-bb-cc-dd-ee-ff, aa:bb:cc:dd:ee:ff and aabb.ccdd.eeff (Cisco).
    """
    if not mac:
        return None
    if re.search(r"[^0-9a-fA-F:.\-]", mac.strip()):
        return None
    hex_digits = re.sub(r"[^0-9a-fA-F]", "", mac)
    if len(hex_digits) != 12:
        return None
    return ":".join(hex_digits[i:i + 2] for i in range(0, 12, 2)).upper()


def is_randomized_mac(mac: str | None) -> bool:
    """True if the MAC is "locally administered" (usually a random privacy MAC).

    Bit 0x02 of the first byte marks a locally administered address, so the
    second hex digit is 2, 6, A or E. Phones use these per Wi-Fi network, which
    is why their manufacturer can't be looked up.
    """
    normalized = normalize_mac(mac)
    if not normalized:
        return False
    return bool(int(normalized[:2], 16) & 0x02)


def lookup_vendor(mac: str | None) -> str | None:
    """Return the manufacturer for a MAC, or None.

    Uses the IEEE OUI list via mac-vendor-lookup (downloaded once, then cached).
    """
    global _lookup
    normalized = normalize_mac(mac)
    if not normalized or is_randomized_mac(normalized):
        return None
    try:
        if _lookup is None:
            from mac_vendor_lookup import MacLookup
            _lookup = MacLookup()
        return _lookup.lookup(normalized)
    except Exception:  # unknown OUI, no internet for the first download, etc.
        return None


def reverse_dns(ip: str) -> str | None:
    """Return the hostname for `ip` (DNS PTR record), or None."""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror, OSError):
        return None
    return None if hostname == ip else hostname


def _match(text: str | None, hints: dict[str, list[str]]) -> str | None:
    if not text:
        return None
    low = text.lower()
    for device_type, keywords in hints.items():
        if any(k in low for k in keywords):
            return device_type
    return None


def guess_device_type(device: Device) -> str:
    """Guess what kind of device this is.

    Order: gateway -> hostname -> vendor. Hostname wins over vendor because
    "Samsung" could be a phone or a TV, but "Galaxy-S24" can only be a phone.
    """
    if device.is_gateway:
        return "router"
    return (_match(device.hostname, HOSTNAME_HINTS)
            or _match(device.vendor, VENDOR_HINTS)
            or ("computer" if device.is_self else "unknown"))


def enrich(devices: list[Device], resolve_names: bool = True) -> list[Device]:
    """Fill in mac (normalised), randomized_mac, vendor, hostname, device_type."""
    socket.setdefaulttimeout(2)
    if resolve_names:
        with ThreadPoolExecutor(max_workers=32) as pool:
            hostnames = list(pool.map(reverse_dns, [d.ip for d in devices]))
    else:
        hostnames = [None] * len(devices)

    for device, hostname in zip(devices, hostnames):
        device.mac = normalize_mac(device.mac)
        device.randomized_mac = is_randomized_mac(device.mac)
        device.vendor = lookup_vendor(device.mac)
        device.hostname = hostname
        device.device_type = guess_device_type(device)
    return devices
