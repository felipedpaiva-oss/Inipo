"""Execução diária: coleta, avalia, marca novidades e gera relatório.

Uso: python -m inipo.run   (gera data/listings.json e reports/AAAA-MM-DD.md)
"""
from __future__ import annotations

import datetime as dt
import json
import os

from . import criteria, geo
from .sources import caasa

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "data", "listings.json")
REPORTS = os.path.join(ROOT, "reports")
COMUNI = ["lipomo", "como", "brunate", "blevio"]


def _load_db() -> dict:
    try:
        return json.load(open(DATA))
    except (OSError, ValueError):
        return {}


def collect() -> list[dict]:
    raw, seen = [], set()
    for c in COMUNI:
        for x in caasa.search(c):
            key = x.get("url") or x["id"]
            if key in seen:
                continue
            seen.add(key)
            if c == "como" and x.get("lat"):
                a = geo.reverse(x["lat"], x["lon"])
                x["geo_suburb"] = " ".join(filter(None, [a.get("quarter"), a.get("suburb")]))
            raw.append(x)
    return raw


def main() -> None:
    today = dt.date.today().isoformat()
    db = _load_db()
    evaluated = [criteria.avaliar(x) for x in collect()]
    # O Caasa às vezes deixa de expor o link original: reaproveita a chave/link já
    # conhecidos pelo ID estável do Caasa, para não "trocar" o anúncio de identidade.
    by_caasa_id = {e.get("id"): k for k, e in db.items() if e.get("id")}
    current = set()
    for e in evaluated:
        old_key = by_caasa_id.get(e["id"])
        if old_key and (not e.get("url") or "caasa.it" in (e.get("url") or "")):
            e["url"] = db[old_key].get("url") or e.get("url")
        key = old_key if old_key and e.get("url") == db[old_key].get("url") else (e.get("url") or e["id"])
        current.add(key)
        prev = db.get(key)
        e.pop("removed_on", None)
        e["first_seen"] = prev["first_seen"] if prev else today
        e["last_seen"] = today
        e["novo"] = prev is None
        e["active"] = True
        db[key] = e
    # Proteção: se uma fonte inteira (domínio do link) quase sumiu de um dia para o
    # outro, é o agregador que deixou de trazê-la (ex.: Idealista em 11/12/2026),
    # não os anúncios que saíram do ar. Nesse caso não marca como removidos.
    import re as _re
    dom = lambda u: _re.sub(r"https?://(www\.)?", "", u or "").split("/")[0]
    before, after = {}, {}
    for key, e in db.items():
        if e.get("active"):
            before[dom(e.get("url"))] = before.get(dom(e.get("url")), 0) + 1
            if key in current:
                after[dom(e.get("url"))] = after.get(dom(e.get("url")), 0) + 1
    fonte_sumiu = {d for d, n in before.items() if n >= 20 and after.get(d, 0) < 0.3 * n}
    for key, e in db.items():
        if key not in current and e.get("active"):
            if dom(e.get("url")) in fonte_sumiu:
                e["fonte_ausente_desde"] = e.get("fonte_ausente_desde") or today
                continue
            e["active"] = False
            e["removed_on"] = today
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    json.dump(db, open(DATA, "w"), ensure_ascii=False, indent=1)
    write_report(today, db)


def _fmt(e: dict) -> str:
    camere = e.get("camere")
    parts = [
        f"**{e['zona']}**",
        f"€{e['price']:.0f}" if e.get("price") else "preço n/d",
        f"{e['mq']:.0f} m²" if e.get("mq") else None,
        f"{camere} quartos" if camere else None,
        f"{e['bagni']} banh." if e.get("bagni") else None,
        f"mobiliado: {e['arredato']}",
        f"andar {e['piano']}" if e.get("piano") else None,
        e.get("agency") or None,
    ]
    line = " · ".join(p for p in parts if p)
    dups = "".join(f"\n  - também em: {u}" for u in e.get("dup_urls", []))
    ver = dups + (f"\n  - verificar: {', '.join(e['verificar'])}" if e.get("verificar") else "")
    return f"- {line}\n  - {e.get('url')}{ver}"


def _dedup(items: list[dict]) -> list[dict]:
    """Junta o mesmo imóvel publicado em vários portais (mesmo preço, m² e zona)."""
    out, idx = [], {}
    for e in items:
        k = (e.get("price"), round(e.get("mq") or 0), e.get("zona"))
        if e.get("price") and e.get("mq") and k in idx:
            idx[k].setdefault("dup_urls", []).append(e.get("url"))
            continue
        idx[k] = e
        out.append(e)
    return out


def write_report(today: str, db: dict) -> str:
    active = [e for e in db.values() if e.get("active")]
    dentro = _dedup(sorted([e for e in active if e["dentro"]], key=lambda e: -e["score"]))
    novos = [e for e in dentro if e.get("novo")]
    acima = sorted([e for e in active if not e["dentro"] and e["zona_tier"] > 0 and len(e["motivos"]) == 1
                    and "sem despesas" in e["motivos"][0] and (e.get("price") or 0) <= criteria.TETO_TOTAL],
                   key=lambda e: e["price"])
    lines = [f"# Busca de imóveis — {today}", "",
             f"Anúncios ativos lidos: {len(active)} · dentro dos critérios: {len(dentro)} · novos hoje: {len(novos)}", "",
             "## Dentro dos critérios (melhor primeiro)", ""]
    lines += [_fmt(e) for e in dentro] or ["- nenhum"]
    lines += ["", f"## Só informação: aluguel entre €{criteria.TETO_ALUGUEL_SEM_DESPESAS} e €{criteria.TETO_TOTAL} sem despesas informadas", ""]
    lines += [_fmt(e) for e in acima] or ["- nenhum"]
    os.makedirs(REPORTS, exist_ok=True)
    path = os.path.join(REPORTS, f"{today}.md")
    open(path, "w").write("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    main()
