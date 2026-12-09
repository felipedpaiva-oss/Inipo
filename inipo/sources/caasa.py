"""Coletor do Caasa.it (agregador que reúne anúncios de Immobiliare, Idealista,
Casa.it, sites de agências etc.).

O robots.txt do Caasa permite acesso a robôs (inclusive os da Anthropic) com
Crawl-delay de 2s e proíbe /ClickTag*, /report*, /profile*. Este coletor só lê
páginas de busca públicas, respeita o intervalo e NÃO visita /ClickTag: o link
original do anúncio é apenas decodificado do parâmetro `url` do href.
"""
from __future__ import annotations

import json
import re
import time
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup

BASE = "https://www.caasa.it"
UA = "Mozilla/5.0 (compatible; InipoHomeSearch/1.0; uso pessoal)"
CRAWL_DELAY = 2.5

TIPOLOGIE = {
    # tipologia caasa -> número de locali (None = desconhecido)
    "appartamento": None,
    "trivano": 3,
    "quadrivano": 4,
    "pentavano": 5,
    "esavano": 6,
    "multivano": None,
    "attico": None,
    "mansarda": None,
    "casa-semindipendente": None,
    "casa-indipendente": None,
    "villetta-a-schiera": None,
    "bifamiliare": None,
}

_session = requests.Session()
_session.headers.update({"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
_last = 0.0


def _get(url: str) -> str | None:
    global _last
    wait = CRAWL_DELAY - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    for attempt in range(3):
        try:
            r = _session.get(url, timeout=30)
            _last = time.time()
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                return r.text
        except requests.RequestException:
            pass
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"falha ao ler {url}")


def _num(txt: str | None) -> float | None:
    if not txt:
        return None
    m = re.search(r"(\d[\d.]*)(?:,(\d+))?", txt)
    if not m:
        return None
    return float(m.group(1).replace(".", "") + ("." + m.group(2) if m.group(2) else ""))


def _float(v) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _original_url(href: str | None) -> str | None:
    """Link original do anúncio, decodificado do parâmetro `url` do ClickTag (sem visitá-lo).
    Desde 09/12/2026 o Caasa nem sempre inclui esse parâmetro: aí retorna None."""
    if not href:
        return None
    if "ClickTag" not in href:
        return href if href.startswith("http") else None
    q = parse_qs(urlparse(href).query)
    return q.get("url", [None])[0]


def _canonical(it) -> str | None:
    fav = it.select_one("[data-canonical]")
    return (BASE + fav["data-canonical"]) if fav and fav.get("data-canonical", "").startswith("/") else None


def parse_cards(html: str, comune: str, tipologia: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for it in soup.select("div.result-item[data-id]"):
        lid = it["data-id"]
        ld = {}
        sc = it.find("script", type="application/ld+json")
        if sc and sc.string:
            try:
                ld = json.loads(sc.string)
            except json.JSONDecodeError:
                ld = {}
        about = ld.get("about", {}) if isinstance(ld, dict) else {}
        offer = ld.get("offers", {}) if isinstance(ld, dict) else {}
        seller = offer.get("seller", {}) if isinstance(offer, dict) else {}

        def txt(sel):
            el = it.select_one(sel)
            return el.get_text(" | ", strip=True) if el else ""

        title_a = it.select_one(".result-item__title a")
        sources = [_original_url(a.get("href")) for a in it.select(".result-item__agency-logos a")]
        details = txt(".result-item__details")
        full = it.get_text(" ", strip=True)
        piano_m = re.search(r"piano:\s*([^|]+)", details)
        bagni_m = re.search(r"bagni:\s*(\d+)", details)
        ptxt = txt(".result-item__price")
        price = offer.get("price") or (_num(ptxt.split("€")[0]) if "€" in ptxt and "riservato" not in ptxt.lower() else None)
        out.append({
            "id": f"caasa:{lid}",
            "source": "caasa",
            "comune_query": comune,
            "tipologia": tipologia,
            "locali_tipologia": TIPOLOGIE.get(tipologia),
            "title": title_a.get_text(strip=True) if title_a else "",
            "url": (_original_url(title_a.get("href")) if title_a else None) or _canonical(it),
            "other_urls": [u for u in sources if u],
            "date": txt(".result-item__date"),
            "price": float(price) if price else None,
            "mq": _num((about.get("floorSize") or {}).get("value")) or _num(re.search(r"m²\s*([\d.,]+)", full).group(1) if re.search(r"m²\s*([\d.,]+)", full) else None),
            "address": txt(".result-item__address"),
            "lat": _float((about.get("geo") or {}).get("latitude")),
            "lon": _float((about.get("geo") or {}).get("longitude")),
            "agency": seller.get("name") or txt(".result-item__agency-info").replace("Proposto da: |", "").strip(),
            "agency_phone": seller.get("telephone"),
            "agency_address": " ".join(filter(None, [(seller.get("address") or {}).get("streetAddress"), (seller.get("address") or {}).get("addressLocality")])),
            "piano": piano_m.group(1).strip() if piano_m else None,
            "bagni": int(bagni_m.group(1)) if bagni_m else None,
            "details": details,
            "text": full,
            "photo": ((about.get("photo") or {}).get("url")),
        })
    return out


def search(comune: str, max_pages: int = 80) -> list[dict]:
    """Todas as tipologias residenciais em affitto num comune."""
    results: dict[str, dict] = {}
    for tip in TIPOLOGIE:
        for page in range(1, max_pages + 1):
            url = f"{BASE}/como/{comune}/{tip}/in-affitto.html" + (f"?page={page}" if page > 1 else "")
            html = _get(url)
            if not html:
                break
            cards = parse_cards(html, comune, tip)
            for c in cards:
                results.setdefault(c["id"], c)
            m = re.search(r"PG\.\s*(\d+)\s*DI\s*(\d+)", html)
            if not m or int(m.group(1)) >= int(m.group(2)) or not cards:
                break
    return list(results.values())
