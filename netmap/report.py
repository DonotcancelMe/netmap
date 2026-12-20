"""Milestone 5: turn scan results into a diagram and a readable report.

Every function takes lang= ("en", "es", "de", "uk"); text comes from i18n.py.
"""

from __future__ import annotations

import html as html_lib
import ipaddress
import json
import re
from collections import Counter
from datetime import datetime

from .i18n import DEFAULT_LANG, t, type_name, type_title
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


def _device_label(device: Device, lang: str) -> str:
    icon = TYPE_ICONS.get(device.device_type, "❓")
    if device.is_self:
        title = t("diagram_this_computer", lang)
    elif device.is_gateway:
        title = t("diagram_router", lang)
    else:
        title = _clean(device.hostname) or type_title(device.device_type, lang)
    parts = [f"{icon} {title}", device.ip]
    if device.vendor:
        parts.append(_clean(device.vendor)[:30])
    elif device.randomized_mac:
        parts.append(t("private_mac", lang))
    return "<br/>".join(parts)


def to_mermaid(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None,
               lang: str = DEFAULT_LANG) -> str:
    """Build a Mermaid `graph TD` diagram: internet -> public hops -> router -> devices."""
    lines = ["graph TD", f"    internet((🌐 {t('diagram_internet', lang)}))"]

    gateway = info.gateway
    hub = node_id(gateway) if gateway else "lan"
    if not gateway:
        lines.append(f"    lan[🔀 {t('diagram_lan', lang)}]")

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
        lines.append(f'    {node_id(device.ip)}["{_device_label(device, lang)}"]')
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


def explain(info: NetworkInfo, devices: list[Device], lang: str = DEFAULT_LANG) -> str:
    """Write a short plain-language explanation for non-technical readers."""
    capacity = max(ipaddress.ip_network(info.subnet, strict=False).num_addresses - 2, 1)
    sentences = [
        t("explain_network", lang, ip=info.local_ip, subnet=info.subnet, capacity=capacity),
        t("explain_online", lang, n=len(devices)),
    ]
    if info.gateway:
        sentences.append(t("explain_router", lang, gateway=info.gateway))

    counts = Counter(d.device_type for d in devices)
    found = [f"{n} {type_name(device_type, lang, n)}" for device_type, n in counts.most_common()]
    if found:
        sentences.append(t("explain_found", lang, items=", ".join(found)))

    private = sum(d.randomized_mac for d in devices)
    if private:
        sentences.append(t("explain_private", lang, n=private))
    if info.dns_servers:
        sentences.append(t("explain_dns", lang, servers=", ".join(info.dns_servers)))
    return " ".join(sentences)


def _hop_where(hop: Hop, lang: str) -> str:
    if not hop.ip:
        return t("hop_timed_out", lang)
    return t("hop_internet", lang) if _is_public(hop.ip) else t("hop_private", lang)


def to_markdown(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None,
                lang: str = DEFAULT_LANG) -> str:
    """Full Markdown report: summary, diagram, device table, path, details."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    out = [
        f"# {t('report_title', lang)}: {now}",
        "",
        f"## {t('report_summary', lang)}",
        "",
        explain(info, devices, lang),
        "",
        f"## {t('report_diagram', lang)}",
        "",
        "```mermaid",
        to_mermaid(info, devices, hops, lang),
        "```",
        "",
        f"## {t('report_devices', lang)}",
        "",
        f"| {t('col_ip', lang)} | {t('col_type', lang)} | {t('col_hostname', lang)} "
        f"| {t('col_vendor', lang)} | {t('col_mac', lang)} |",
        "|---|---|---|---|---|",
    ]
    for d in devices:
        tag = (f" {t('tag_this_computer', lang)}" if d.is_self
               else f" {t('tag_router', lang)}" if d.is_gateway else "")
        mac = (d.mac or "") + (f" *{t('tag_random', lang)}*" if d.randomized_mac else "")
        out.append(f"| {d.ip}{tag} | {TYPE_ICONS.get(d.device_type, '')} "
                   f"{type_name(d.device_type, lang)} | {d.hostname or ''} | {d.vendor or ''} | {mac} |")

    if hops:
        out += ["", f"## {t('report_path', lang)}", "",
                f"| {t('col_hop', lang)} | {t('col_ip', lang)} | {t('col_time', lang)} "
                f"| {t('col_where', lang)} |",
                "|---|---|---|---|"]
        for h in hops:
            rtt = f"{h.rtt_ms:g} ms" if h.rtt_ms is not None else "*"
            out.append(f"| {h.number} | {h.ip or '*'} | {rtt} | {_hop_where(h, lang)} |")

    unknown = t("unknown", lang)
    out += ["", f"## {t('report_details', lang)}", "",
            f"- **{t('detail_interface', lang)}:** {info.interface or unknown}",
            f"- **{t('detail_ip', lang)}:** {info.local_ip}",
            f"- **{t('detail_subnet', lang)}:** {info.subnet} ({t('detail_netmask', lang)} {info.netmask})",
            f"- **{t('detail_gateway', lang)}:** {info.gateway or t('not_found', lang)}",
            f"- **{t('detail_dns', lang)}:** {', '.join(info.dns_servers) or unknown}",
            "", f"*{t('generated_by', lang)} [NetMap](https://github.com/DonotcancelMe/netmap).*", ""]
    return "\n".join(out)


def to_json(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None,
            lang: str = DEFAULT_LANG) -> str:
    """Export everything as pretty JSON (field names stay in English for tools)."""
    return json.dumps({
        "scanned_at": datetime.now().isoformat(timespec="seconds"),
        "language": lang,
        "network": to_dict(info),
        "devices": [to_dict(d) for d in devices],
        "hops": [to_dict(h) for h in (hops or [])],
    }, indent=2, ensure_ascii=False)


def to_html(info: NetworkInfo, devices: list[Device], hops: list[Hop] | None = None,
            lang: str = DEFAULT_LANG) -> str:
    """A standalone HTML page that renders the diagram in any browser."""
    esc = html_lib.escape
    rows = "\n".join(
        f"<tr><td>{d.ip}"
        f"{' ' + esc(t('tag_this_computer', lang)) if d.is_self else ' ' + esc(t('tag_router', lang)) if d.is_gateway else ''}</td>"
        f"<td>{TYPE_ICONS.get(d.device_type, '')} {esc(type_name(d.device_type, lang))}</td>"
        f"<td>{esc(d.hostname or '')}</td><td>{esc(d.vendor or '')}</td>"
        f"<td>{d.mac or ''}{' ' + esc(t('tag_random', lang)) if d.randomized_mac else ''}</td></tr>"
        for d in devices
    )
    headers = "".join(f"<th>{esc(t(k, lang))}</th>"
                      for k in ("col_ip", "col_type", "col_hostname", "col_vendor", "col_mac"))
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><title>NetMap: {esc(t('report_title', lang))}</title>
<style>
 body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#222}}
 table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ddd;padding:6px 8px;text-align:left}}
 th{{background:#f4f4f4}} .diagram{{border:1px solid #ddd;border-radius:8px;padding:1rem;margin:1rem 0}}
</style></head><body>
<h1>{esc(t('report_title', lang))}</h1>
<p>{esc(explain(info, devices, lang))}</p>
<div class="diagram"><pre class="mermaid">
{to_mermaid(info, devices, hops, lang)}
</pre></div>
<h2>{esc(t('report_devices', lang))}</h2>
<table><tr>{headers}</tr>
{rows}
</table>
<p><small>{esc(t('generated_on', lang, date=datetime.now().strftime('%Y-%m-%d %H:%M')))}</small></p>
<script type="module">
 import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
 mermaid.initialize({{ startOnLoad: true }});
</script>
</body></html>
"""
