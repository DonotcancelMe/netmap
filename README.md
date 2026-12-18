# NetMap

**See how your home network actually works.**

NetMap scans the network you're connected to, finds every device on it, works out what each one probably is, traces the path out to the internet, and generates:

- a **network diagram** (Mermaid, renders straight on GitHub)
- a **plain-English report** explaining your network to non-technical people

> ⚠️ **Only scan networks you own or have permission to scan. Use at your own risk. See [Disclaimer](#disclaimer).**

---

## Example output

<!-- TODO: replace with a screenshot of your own (anonymised) diagram once it works -->

```mermaid
graph TD
    Internet((Internet)) --- ISP[ISP 81.2.69.1]
    ISP --- Router[Router 192.168.1.1<br/>TP-Link]
    Router --- D1[Laptop 192.168.1.23<br/>Lenovo]
    Router --- D2[Phone 192.168.1.40<br/>Apple]
    Router --- D3[Smart TV 192.168.1.55<br/>Samsung]
```

## Features

- [ ] Detects your IP, subnet, gateway (router) and DNS servers
- [ ] Discovers live devices (ping sweep + ARP table)
- [ ] Looks up device manufacturer from the MAC address
- [ ] Reverse-DNS hostnames
- [ ] Guesses device type (router, phone, PC, TV, printer...)
- [ ] Traceroute to show the path from your router to the internet
- [ ] Generates a Mermaid diagram + Markdown report
- [ ] JSON export
- [ ] *Stretch:* port scan of common services, change detection between scans, HTML report

## Installation

```bash
git clone https://github.com/DonotcancelMe/netmap.git
cd netmap
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python -m netmap                    # scan and print a summary
python -m netmap --out report.md    # write the full Markdown report + diagram
python -m netmap --json scan.json   # raw data export
```

## How it works

1. **Local info**: reads your interface's IP address and netmask to work out the subnet (e.g. `192.168.1.0/24`), then finds the default gateway.
2. **Discovery**: pings every address in the subnet in parallel; anything that replies, or appears in the OS ARP table, is a live device.
3. **Enrichment**: the first half of a MAC address (the OUI) identifies the manufacturer; reverse DNS gives hostnames.
4. **Path**: a traceroute to `1.1.1.1` shows the hops between your router and the internet.
5. **Report**: everything is turned into a Mermaid graph and a written explanation.

## What I learned

<!-- TODO: fill this in as you go. Interviewers read this section. Examples:
- How subnets and CIDR notation work
- Why ARP only works inside the local network
- What a MAC OUI is
- How traceroute uses TTL
-->

## Project structure

```
netmap/
├── netmap/
│   ├── __main__.py    # entry point: python -m netmap
│   ├── cli.py         # argument parsing, ties everything together
│   ├── models.py      # Device / NetworkInfo / Hop data classes
│   ├── localinfo.py   # your IP, subnet, gateway, DNS
│   ├── discovery.py   # ping sweep + ARP table parsing
│   ├── enrich.py      # vendor lookup, hostnames, device-type guess
│   ├── path.py        # traceroute
│   └── report.py      # Mermaid diagram + Markdown report
├── tests/             # pytest tests: make them pass!
├── docs/MILESTONES.md # build plan
└── examples/          # sample output
```

## Disclaimer

This project is provided for **educational purposes only** and is used **entirely at your own risk**.

- Only run NetMap on networks you own or have explicit permission to scan. Unauthorised network scanning may be illegal where you live.
- The software is provided "as is", without warranty of any kind. The author is **not responsible** for any damage, data loss, network disruption, legal consequences or other issues resulting from its use or misuse.
- Scan results (device types, vendors, hostnames) are best guesses and may be inaccurate.
- Scan output can contain private information about your network. Review and anonymise it before sharing.

By using this software you accept full responsibility for how you use it.

## License

MIT, see [LICENSE](LICENSE). The license also states that the software comes with no warranty and that the author is not liable for its use.
