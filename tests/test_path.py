from netmap.path import parse_traceroute

WINDOWS = """
Tracing route to 1.1.1.1 over a maximum of 15 hops

  1    <1 ms     1 ms     1 ms  192.168.1.1
  2    12 ms    11 ms    13 ms  10.20.0.1
  3     *        *        *     Request timed out.
  4    15 ms    14 ms    14 ms  1.1.1.1

Trace complete.
"""

LINUX = """traceroute to 1.1.1.1 (1.1.1.1), 15 hops max, 60 byte packets
 1  192.168.1.1  1.123 ms  0.998 ms  1.050 ms
 2  10.20.0.1  11.5 ms  12.0 ms  11.8 ms
 3  * * *
 4  1.1.1.1  14.2 ms  14.0 ms  14.1 ms
"""


def test_windows():
    hops = parse_traceroute(WINDOWS)
    assert [h.number for h in hops] == [1, 2, 3, 4]
    assert [h.ip for h in hops] == ["192.168.1.1", "10.20.0.1", None, "1.1.1.1"]
    assert hops[0].rtt_ms == 1.0
    assert hops[1].rtt_ms == 12.0
    assert hops[2].rtt_ms is None


def test_linux():
    hops = parse_traceroute(LINUX)
    assert [h.ip for h in hops] == ["192.168.1.1", "10.20.0.1", None, "1.1.1.1"]
    assert hops[0].rtt_ms == 1.123
    assert hops[3].rtt_ms == 14.2
