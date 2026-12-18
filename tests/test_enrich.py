import pytest

from netmap.enrich import guess_device_type, is_randomized_mac, normalize_mac
from netmap.models import Device


@pytest.mark.parametrize("raw, expected", [
    ("a0-b1-c2-d3-e4-f5", "A0:B1:C2:D3:E4:F5"),
    ("a0:b1:c2:d3:e4:f5", "A0:B1:C2:D3:E4:F5"),
    ("A0B1.C2D3.E4F5", "A0:B1:C2:D3:E4:F5"),
    ("not a mac", None),
    (None, None),
])
def test_normalize_mac(raw, expected):
    assert normalize_mac(raw) == expected


@pytest.mark.parametrize("mac, expected", [
    ("3A:11:22:33:44:55", True),   # 0x3A has the 0x02 bit set
    ("F6:00:00:00:00:01", True),
    ("A0:B1:C2:D3:E4:F5", False),
    ("00:11:22:33:44:55", False),
])
def test_is_randomized_mac(mac, expected):
    assert is_randomized_mac(mac) is expected


def test_gateway_is_router():
    d = Device(ip="192.168.1.1", vendor="Samsung", is_gateway=True)
    assert guess_device_type(d) == "router"


def test_hostname_beats_vendor():
    d = Device(ip="192.168.1.50", vendor="Samsung Electronics", hostname="Galaxy-S24")
    assert guess_device_type(d) == "phone"


def test_vendor_match_case_insensitive():
    d = Device(ip="192.168.1.60", vendor="BROTHER INDUSTRIES, LTD.")
    assert guess_device_type(d) == "printer"


def test_unknown():
    assert guess_device_type(Device(ip="192.168.1.99")) == "unknown"
