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
