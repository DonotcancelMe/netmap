"""Milestone 5: turn scan results into a diagram and a readable report."""

from __future__ import annotations

import ipaddress
import json
import re
from collections import Counter
from datetime import datetime

from .models import Device, Hop, NetworkInfo, to_dict

# Emoji make the diagram readable at a glance (Mermaid on GitHub supports them)
TYPE_ICONS = {
    "router": "📡",
    "computer": "💻",
    "phone": "📱",
    "tv": "📺",
    "printer": "🖨️",
    "iot": "💡",
    "unknown": "❓",
}

TYPE_NAMES = {
    "router": ("router", "routers"),
    "computer": ("computer", "computers"),
    "phone": ("phone", "phones"),
    "tv": ("TV", "TVs"),
    "printer": ("printer", "printers"),
    "iot": ("smart-home device", "smart-home devices"),
    "unknown": ("unknown device", "unknown devices"),
}


def node_id(ip: str) -> str:
    """Mermaid node IDs can't contain dots. "192.168.1.5" -> "n192_168_1_5"."""
    return "n" + ip.replace(".", "_")


def _clean(text: str | None) -> str:
    """Remove characters that break Mermaid labels."""
    return re.sub(r'["\[\]\(\)\{\}<>|#;]', "", text or "").strip()


def _is_public(ip: str | None) -> bool:
    if not ip:
        return False
    addr = ipaddress.ip_address(ip)
    return not (addr.is_private or addr.is_loopback or addr.is_link_local
                or addr in ipaddress.ip_network("100.64.0.0/10"))  # ISP CGNAT range


def _device_label(device: Device) -> str:
    icon = TYPE_ICONS.get(device.device_type, "❓")
    if device.is_self:
        title = "This computer"
    elif device.is_gateway:
        title = "Router"
    else:
        title = _clean(device.hostname) or device.device_type.title()
    parts = [f"{icon} {title}", device.ip]
    if device.vendor:
        parts.append(_clean(device.vendor)[:30])
    elif device.randomized_mac:
        parts.append("private MAC")
    return "<br/>".join(parts)


def to_mermaid(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Build a Mermaid `graph TD` diagram: internet -> public hops -> router -> devices."""
    lines = ["graph TD", "    internet((🌐 Internet))"]

    gateway = info.gateway
    hub = node_id(gateway) if gateway else "lan"
    if not gateway:
        lines.append("    lan[🔀 Local network]")

    # Public hops, listed from the internet side down towards the router
    public = [h.ip for h in (hops or []) if _is_public(h.ip)]
    seen = set()
    public = [ip for ip in public if not (ip in seen or seen.add(ip))]
    previous = "internet"
    for ip in reversed(public):
        lines.append(f"    {node_id(ip)}[🌍 {ip}]")
        lines.append(f"    {previous} --- {node_id(ip)}")
        previous = node_id(ip)
    lines.append(f"    {previous} --- {hub}")

    for device in devices:
        lines.append(f'    {node_id(device.ip)}["{_device_label(device)}"]')
    for device in devices:
        if device.ip != gateway:
            lines.append(f"    {hub} --- {node_id(device.ip)}")

    # Highlight the router and this computer
    if gateway:
        lines.append(f"    style {node_id(gateway)} stroke-width:3px")
    for device in devices:
        if device.is_self:
            lines.append(f"    style {node_id(device.ip)} stroke-dasharray: 5 5")
    return "\n".join(lines)


def explain(info: NetworkInfo, devices: list[Device]) -> str:
    """Write a short plain-English explanation for non-technical readers."""
    capacity = max(ipaddress.ip_network(info.subnet, strict=False).num_addresses - 2, 1)
    sentences = [
        f"Your computer ({info.local_ip}) is on the network {info.subnet}, "
        f"which has room for {capacity} devices. "
        f"{len(devices)} device{'s are' if len(devices) != 1 else ' is'} currently online."
    ]
    if info.gateway:
        sentences.append(f"All traffic to the internet goes through your router at {info.gateway}.")

    counts = Counter(d.device_type for d in devices)
    found = [f"{n} {TYPE_NAMES[t][0] if n == 1 else TYPE_NAMES[t][1]}"
             for t, n in counts.most_common() if t in TYPE_NAMES]
    if found:
        sentences.append("Found: " + ", ".join(found) + ".")

    private = sum(d.randomized_mac for d in devices)
    if private:
        sentences.append(
            f"{private} device{'s use' if private != 1 else ' uses'} a randomised MAC address "
            "(a privacy feature on modern phones and laptops), so the manufacturer "
            "can't be identified."
        )
    if info.dns_servers:
        sentences.append(
            "Website names are translated into addresses by the DNS server(s) "
            f"{', '.join(info.dns_servers)}."
        )
    return " ".join(sentences)


def to_markdown(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Full Markdown report: summary, diagram, device table, path, details."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    out = [
        f"# Network report: {now}",
        "",
        "## Summary",
        "",
        explain(info, devices),
        "",
        "## Diagram",
        "",
        "```mermaid",
        to_mermaid(info, devices, hops),
        "```",
        "",
        "## Devices",
        "",
        "| IP | Type | Hostname | Vendor | MAC |",
        "|---|---|---|---|---|",
    ]
    for d in devices:
        tags = " (this computer)" if d.is_self else " (router)" if d.is_gateway else ""
        mac = (d.mac or "") + (" *(random)*" if d.randomized_mac else "")
        out.append(f"| {d.ip}{tags} | {TYPE_ICONS.get(d.device_type, '')} {d.device_type} "
                   f"| {d.hostname or ''} | {d.vendor or ''} | {mac} |")

    if hops:
        out += ["", "## Path to the internet", "",
                "| Hop | IP | Time | Where |", "|---|---|---|---|"]
        for h in hops:
            where = "timed out" if not h.ip else "internet" if _is_public(h.ip) else "private / ISP"
            rtt = f"{h.rtt_ms:g} ms" if h.rtt_ms is not None else "*"
            out.append(f"| {h.number} | {h.ip or '*'} | {rtt} | {where} |")

    out += ["", "## Network details", "",
            f"- **Interface:** {info.interface or 'unknown'}",
            f"- **Your IP:** {info.local_ip}",
            f"- **Subnet:** {info.subnet} (netmask {info.netmask})",
            f"- **Router / gateway:** {info.gateway or 'not found'}",
            f"- **DNS servers:** {', '.join(info.dns_servers) or 'unknown'}",
            "", "*Generated by [NetMap](https://github.com/DonotcancelMe/netmap).*", ""]
    return "\n".join(out)


def to_json(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """Export everything as pretty JSON."""
    return json.dumps({
        "scanned_at": datetime.now().isoformat(timespec="seconds"),
        "network": to_dict(info),
        "devices": [to_dict(d) for d in devices],
        "hops": [to_dict(h) for h in (hops or [])],
    }, indent=2)


def to_html(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None) -> str:
    """A standalone HTML page that renders the diagram in any browser."""
    import html as html_lib

    rows = "\n".join(
        f"<tr><td>{d.ip}{' (you)' if d.is_self else ' (router)' if d.is_gateway else ''}</td>"
        f"<td>{TYPE_ICONS.get(d.device_type, '')} {d.device_type}</td>"
        f"<td>{html_lib.escape(d.hostname or '')}</td><td>{html_lib.escape(d.vendor or '')}</td>"
        f"<td>{d.mac or ''}{' (random)' if d.randomized_mac else ''}</td></tr>"
        for d in devices
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>NetMap report</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#222}}
 table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ddd;padding:6px 8px;text-align:left}}
 th{{background:#f4f4f4}} .diagram{{border:1px solid #ddd;border-radius:8px;padding:1rem;margin:1rem 0}}
</style></head><body>
<h1>Network report</h1>
<p>{html_lib.escape(explain(info, devices))}</p>
<div class="diagram"><pre class="mermaid">
{to_mermaid(info, devices, hops)}
</pre></div>
<h2>Devices</h2>
<table><tr><th>IP</th><th>Type</th><th>Hostname</th><th>Vendor</th><th>MAC</th></tr>
{rows}
</table>
<p><small>Generated by NetMap on {datetime.now():%Y-%m-%d %H:%M}.</small></p>
<script type="module">
 import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
 mermaid.initialize({{ startOnLoad: true }});
</script>
</body></html>
"""
