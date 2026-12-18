import ipaddress

import pytest

from netmap.localinfo import calculate_subnet, get_local_ip


@pytest.mark.parametrize("ip, mask, expected", [
    ("192.168.1.23", "255.255.255.0", "192.168.1.0/24"),
    ("10.0.5.77", "255.255.0.0", "10.0.0.0/16"),
    ("172.16.4.130", "255.255.255.128", "172.16.4.128/25"),
])
def test_calculate_subnet(ip, mask, expected):
    assert calculate_subnet(ip, mask) == expected


def test_get_local_ip_is_valid_ipv4():
    ip = get_local_ip()
    assert isinstance(ipaddress.ip_address(ip), ipaddress.IPv4Address)


ROUTE_PRINT = """
IPv4 Route Table
===========================================================================
Active Routes:
Network Destination        Netmask          Gateway       Interface  Metric
          0.0.0.0          0.0.0.0       10.8.0.1        10.8.0.5     50
          0.0.0.0          0.0.0.0      192.168.1.1    192.168.1.23     25
        127.0.0.0        255.0.0.0         On-link         127.0.0.1    331
"""


def test_parse_route_print_prefers_our_interface():
    from netmap.localinfo import parse_route_print
    assert parse_route_print(ROUTE_PRINT, "192.168.1.23") == "192.168.1.1"
    assert parse_route_print(ROUTE_PRINT) == "10.8.0.1"
    assert parse_route_print("") is None


def test_parse_ip_route():
    from netmap.localinfo import parse_ip_route
    text = ("default via 192.168.1.1 dev wlan0 proto dhcp metric 600\n"
            "192.168.1.0/24 dev wlan0 proto kernel scope link src 192.168.1.23\n")
    assert parse_ip_route(text) == "192.168.1.1"
    assert parse_ip_route("") is None


def test_parse_resolv_conf():
    from netmap.localinfo import parse_resolv_conf
    text = "# comment\nnameserver 1.1.1.1\nnameserver 8.8.8.8\nsearch lan\n"
    assert parse_resolv_conf(text) == ["1.1.1.1", "8.8.8.8"]
