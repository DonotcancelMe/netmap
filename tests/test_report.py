import json

import pytest

from netmap.models import Device, Hop, NetworkInfo
from netmap.report import node_id, to_json, to_markdown, to_mermaid


@pytest.fixture
def info():
    return NetworkInfo(local_ip="192.168.1.23", netmask="255.255.255.0",
                       subnet="192.168.1.0/24", gateway="192.168.1.1",
                       dns_servers=["192.168.1.1"])


@pytest.fixture
def devices():
    return [
        Device(ip="192.168.1.1", vendor="TP-Link", device_type="router", is_gateway=True),
        Device(ip="192.168.1.23", vendor="Lenovo", device_type="computer", is_self=True),
        Device(ip="192.168.1.40", device_type="phone", randomized_mac=True),
    ]


@pytest.fixture
def hops():
    return [Hop(1, "192.168.1.1", 1.0), Hop(2, "10.20.0.1", 11.0),
            Hop(3, None), Hop(4, "1.1.1.1", 14.0)]


def test_node_id():
    assert node_id("192.168.1.5") == "n192_168_1_5"


def test_mermaid_basics(info, devices, hops):
    m = to_mermaid(info, devices, hops)
    assert m.splitlines()[0].strip() == "graph TD"
    assert "internet" in m.lower()
    for d in devices:
        assert node_id(d.ip) in m
    assert "This computer" in m


def test_gateway_connects_to_devices(info, devices, hops):
    m = to_mermaid(info, devices, hops)
    gw = node_id("192.168.1.1")
    for other in ("192.168.1.23", "192.168.1.40"):
        assert f"{gw} --- {node_id(other)}" in m


def test_public_hops_only(info, devices, hops):
    m = to_mermaid(info, devices, hops)
    assert node_id("1.1.1.1") in m          # public hop shown
    assert node_id("10.20.0.1") not in m    # private ISP hop hidden


def test_no_hops_router_links_internet(info, devices):
    m = to_mermaid(info, devices, [])
    assert node_id("192.168.1.1") in m and "internet" in m.lower()


def test_markdown_contains_diagram_and_table(info, devices, hops):
    md = to_markdown(info, devices, hops)
    assert "```mermaid" in md
    assert "192.168.1.40" in md
    assert "|" in md  # a table


def test_json_roundtrip(info, devices, hops):
    data = json.loads(to_json(info, devices, hops))
    assert len(data["devices"]) == 3
    assert data["network"]["gateway"] == "192.168.1.1"


def test_html_contains_diagram(info, devices, hops):
    from netmap.report import to_html
    page = to_html(info, devices, hops)
    assert page.startswith("<!DOCTYPE html>")
    assert 'class="mermaid"' in page and "192.168.1.40" in page
