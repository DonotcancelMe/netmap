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
