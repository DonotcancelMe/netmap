import pytest

from netmap.i18n import MESSAGES, PLURAL_RULES, resolve_lang, t, type_name
from netmap.models import Device, Hop, NetworkInfo
from netmap.report import explain, to_html, to_markdown, to_mermaid

LANGS = ["en", "es", "de", "uk"]


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_has_every_key(lang):
    missing = set(MESSAGES["en"]) - set(MESSAGES[lang])
    assert not missing, f"{lang} is missing: {sorted(missing)}"


@pytest.mark.parametrize("lang", LANGS)
def test_plural_forms_match_rule(lang):
    sizes = {len(v) for v in MESSAGES[lang].values() if isinstance(v, tuple)}
    expected = 3 if lang == "uk" else 2
    assert sizes == {expected}
    assert lang in PLURAL_RULES


@pytest.mark.parametrize("n, expected", [
    (1, "телефон"), (2, "телефони"), (4, "телефони"), (5, "телефонів"),
    (11, "телефонів"), (12, "телефонів"), (21, "телефон"), (22, "телефони"), (25, "телефонів"),
])
def test_ukrainian_plurals(n, expected):
    assert type_name("phone", "uk", n) == expected


def test_english_plurals():
    assert t("explain_online", "en", n=1) == "1 device is currently online."
    assert t("explain_online", "en", n=3) == "3 devices are currently online."


def test_resolve_lang(monkeypatch):
    monkeypatch.delenv("NETMAP_LANG", raising=False)
    assert resolve_lang(None) == "en"
    assert resolve_lang("uk") == "uk"
    assert resolve_lang("xx") == "en"
    monkeypatch.setenv("NETMAP_LANG", "de_DE")
    assert resolve_lang(None) == "de"


@pytest.fixture
def scan():
    info = NetworkInfo(local_ip="192.168.1.23", netmask="255.255.255.0",
                       subnet="192.168.1.0/24", gateway="192.168.1.1",
                       dns_servers=["192.168.1.1"])
    devices = [
        Device(ip="192.168.1.1", vendor="TP-Link", device_type="router", is_gateway=True),
        Device(ip="192.168.1.23", vendor="Lenovo", device_type="computer", is_self=True),
        Device(ip="192.168.1.40", device_type="phone", randomized_mac=True),
    ]
    hops = [Hop(1, "192.168.1.1", 1.0), Hop(2, "1.1.1.1", 14.0)]
    return info, devices, hops


@pytest.mark.parametrize("lang, heading, this_pc", [
    ("en", "## Summary", "This computer"),
    ("es", "## Resumen", "Este ordenador"),
    ("de", "## Zusammenfassung", "Dieser Computer"),
    ("uk", "## Підсумок", "Цей комп'ютер"),
])
def test_reports_are_translated(scan, lang, heading, this_pc):
    info, devices, hops = scan
    md = to_markdown(info, devices, hops, lang)
    assert heading in md and "```mermaid" in md
    assert this_pc in to_mermaid(info, devices, hops, lang)
    assert f'<html lang="{lang}">' in to_html(info, devices, hops, lang)


def test_ukrainian_explain_uses_correct_plurals(scan):
    info, devices, _ = scan
    text = explain(info, devices, "uk")
    assert "Зараз у мережі 3 пристрої." in text
    assert "1 роутер" in text and "1 телефон" in text
