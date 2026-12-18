from netmap.discovery import parse_arp_table

WINDOWS_ARP = """
Interface: 192.168.1.23 --- 0x5
  Internet Address      Physical Address      Type
  192.168.1.1           a0-b1-c2-d3-e4-f5     dynamic
  192.168.1.40          3a-11-22-33-44-55     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
  224.0.0.22            01-00-5e-00-00-16     static
  239.255.255.250       01-00-5e-7f-ff-fa     static
"""

LINUX_ARP = """router.lan (192.168.1.1) at a0:b1:c2:d3:e4:f5 [ether] on wlan0
? (192.168.1.55) at 00:11:22:33:44:55 [ether] on wlan0
? (192.168.1.60) at <incomplete> on wlan0
"""


def test_parse_windows_arp():
    table = parse_arp_table(WINDOWS_ARP)
    assert table == {
        "192.168.1.1": "a0-b1-c2-d3-e4-f5",
        "192.168.1.40": "3a-11-22-33-44-55",
    }


def test_parse_linux_arp():
    table = parse_arp_table(LINUX_ARP)
    assert table == {
        "192.168.1.1": "a0:b1:c2:d3:e4:f5",
        "192.168.1.55": "00:11:22:33:44:55",
    }


def test_parse_empty():
    assert parse_arp_table("") == {}


def test_merge_devices_filters_and_marks():
    from netmap.discovery import merge_devices
    from netmap.models import NetworkInfo
    info = NetworkInfo(local_ip="192.168.1.23", netmask="255.255.255.0",
                       subnet="192.168.1.0/24", gateway="192.168.1.1")
    alive = ["192.168.1.10", "192.168.1.23"]
    arp = {"192.168.1.1": "aa-bb-cc-dd-ee-ff", "192.168.1.9": "00-11-22-33-44-55",
           "10.0.0.5": "00-11-22-33-44-66"}  # outside our subnet: ignored
    devices = merge_devices(info, alive, arp)
    assert [d.ip for d in devices] == ["192.168.1.1", "192.168.1.9", "192.168.1.10", "192.168.1.23"]
    assert devices[0].is_gateway and devices[0].mac == "aa-bb-cc-dd-ee-ff"
    assert devices[-1].is_self


def test_choose_scan_range():
    from netmap.discovery import choose_scan_range
    from netmap.models import NetworkInfo
    big = NetworkInfo(local_ip="10.5.0.2", netmask="255.255.0.0",
                      subnet="10.5.0.0/16", gateway="10.5.0.1")
    small = NetworkInfo(local_ip="192.168.1.23", netmask="255.255.255.0",
                        subnet="192.168.1.0/24", gateway="192.168.1.1")
    assert choose_scan_range(big) == "10.5.0.0/24"
    assert choose_scan_range(small) == "192.168.1.0/24"
    assert choose_scan_range(big, "10.5.1.0/24") == "10.5.1.0/24"
