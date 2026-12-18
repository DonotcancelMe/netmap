"""Milestone 3: work out what each device is."""

from __future__ import annotations

import socket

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


def normalize_mac(mac: str | None) -> str | None:
    """Normalise a MAC to upper-case colon form.

    "a0-b1-c2-d3-e4-f5" -> "A0:B1:C2:D3:E4:F5"
    "a0:b1:c2:d3:e4:f5" -> "A0:B1:C2:D3:E4:F5"
    "a0b1.c2d3.e4f5"    -> "A0:B1:C2:D3:E4:F5"   (Cisco style, bonus)
    None / invalid      -> None
    """
    # TODO
    raise NotImplementedError


def is_randomized_mac(mac: str | None) -> bool:
    """Return True if the MAC is "locally administered" (usually randomised).

    Modern phones and laptops use a random MAC per Wi-Fi network for privacy,
    so a vendor lookup won't work for them. This explains "unknown" devices
    in your report.

    HINT: take the first byte (first two hex chars) as an int.
    If bit 1 (value 0x02) is set, it's locally administered.
    In practice: second hex character is 2, 6, A or E.
    """
    # TODO
    raise NotImplementedError


def lookup_vendor(mac: str | None) -> str | None:
    """Return the manufacturer for a MAC, or None.

    HINT: `pip install mac-vendor-lookup`
        from mac_vendor_lookup import MacLookup
        MacLookup().lookup(mac)    # raises KeyError if unknown
    Call MacLookup().update_vendors() once to download the latest list.
    Skip the lookup for randomised MACs.
    """
    # TODO
    raise NotImplementedError


def reverse_dns(ip: str) -> str | None:
    """Return the hostname for `ip`, or None.

    HINT: socket.gethostbyaddr(ip)[0], catching socket.herror / socket.gaierror.
    It can be slow, so consider socket.setdefaulttimeout() or run it in a thread pool.
    """
    # TODO
    raise NotImplementedError


def guess_device_type(device: Device) -> str:
    """Guess what kind of device this is.

    Priority:
      1. device.is_gateway  -> "router"
      2. hostname matches HOSTNAME_HINTS -> that type
      3. vendor matches VENDOR_HINTS     -> that type
      4. otherwise "unknown"
    Matching should be case-insensitive substring matching.

    Why hostname before vendor? "Samsung" could be a phone OR a TV, but a
    hostname like "Galaxy-S24" is more specific.
    """
    # TODO
    raise NotImplementedError


def enrich(devices: list[Device]) -> list[Device]:
    """Fill in mac (normalised), randomized_mac, vendor, hostname, device_type."""
    # TODO
    raise NotImplementedError
