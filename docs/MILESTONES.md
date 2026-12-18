# NetMap build plan

Work through these in order. Commit after each milestone (small commits look great on GitHub).
Run tests with `pytest` — each milestone has tests that go green when you're done.

---

## Milestone 0: Setup (15 min)
- [ ] Create the GitHub repo, push this skeleton
- [ ] Create a venv, `pip install -r requirements.txt`
- [ ] Run `pytest`: everything fails or is skipped. That's expected.
- [ ] Put your name in `LICENSE`

**Commit:** `Initial project skeleton`

## Milestone 1: Know where you are (`localinfo.py`)
- [ ] `get_network_info()` returns your IP, netmask, subnet (CIDR), gateway, DNS servers
- [ ] Try it: `python -c "from netmap.localinfo import get_network_info; print(get_network_info())"`

**Learn:** CIDR, netmasks, what a default gateway is.
**Tests:** `tests/test_localinfo.py`
**Commit:** `Detect local network info`

## Milestone 2: Find devices (`discovery.py`)
- [ ] `parse_arp_table(text)`: parse output of `arp -a` (Windows and Linux formats)
- [ ] `ping(ip)`: one ping, return True/False
- [ ] `ping_sweep(subnet)`: ping all hosts in parallel (ThreadPoolExecutor)
- [ ] `discover_devices(info)`: sweep, then read the ARP table, merge into `Device` objects

**Learn:** ICMP, ARP, why you need to ping first (to fill the ARP cache), threading.
**Tests:** `tests/test_discovery.py`
**Commit:** `Ping sweep and ARP discovery`

## Milestone 3: Identify devices (`enrich.py`)
- [ ] `normalize_mac()`: `AA-BB-CC-...` / `aa:bb:cc:...` → `AA:BB:CC:DD:EE:FF`
- [ ] `lookup_vendor(mac)`: use the `mac-vendor-lookup` package
- [ ] `reverse_dns(ip)`
- [ ] `guess_device_type(device, gateway_ip)`: rules based on vendor/hostname
- [ ] `is_randomized_mac(mac)`: phones randomise MACs! (hint: the "locally administered" bit)

**Learn:** OUIs, locally-administered MACs, DNS PTR records.
**Tests:** `tests/test_enrich.py`
**Commit:** `Vendor lookup and device type guessing`

## Milestone 4: Path to the internet (`path.py`)
- [ ] `traceroute(target)`: run `tracert -d` (Windows) or `traceroute -n` (Linux), parse hops
- [ ] `parse_traceroute(text)`: pure parsing function (testable without a network!)

**Learn:** TTL, why some hops show `*`, private vs public IPs.
**Tests:** `tests/test_path.py`
**Commit:** `Traceroute support`

## Milestone 5: The diagram + report (`report.py`): the impressive bit
- [ ] `to_mermaid(info, devices, hops)`: build the graph text
- [ ] `to_markdown(...)`: full report: summary, diagram, device table, plain-English explanation
- [ ] `to_json(...)`

**Learn:** Mermaid syntax, writing for non-technical readers.
**Tests:** `tests/test_report.py`
**Commit:** `Mermaid diagram and Markdown report`

## Milestone 6: Wire it up (`cli.py`)
- [ ] `--out`, `--json`, `--no-trace`, `--timeout` flags
- [ ] Nice console output (optional: the `rich` library for tables and a progress bar)
- [ ] Run it on your own network, **anonymise** the output (change the last octets, remove hostnames), save it to `examples/`
- [ ] Screenshot of the rendered diagram in the README

**Commit:** `CLI and example output`

## Milestone 7: Polish for recruiters
- [ ] Fill in "What I learned" in the README
- [ ] Tick off the feature checklist
- [ ] Add a GitHub Actions workflow that runs `pytest` on every push (green badge!)
- [ ] Pin the repo on your profile

## Stretch goals (pick one or two)
- [ ] Scan common ports (22, 80, 443, 445, 3389, 8080) per device, flag risky open ones
- [ ] `--diff old.json`: show new or missing devices since last scan ("a new device joined your Wi-Fi")
- [ ] HTML report with the diagram rendered
- [ ] Use Scapy for a real ARP scan (finds devices that block ping; needs admin + Npcap on Windows)
