"""Gera as mudanças para a planilha de acompanhamento a partir de data/listings.json.

Uso:
  python -m inipo.sheet_rows ids.txt > changes.json

`ids.txt` contém os IDs da coluna A da aba "Imóveis" a partir da linha 2 (um por
linha, na mesma ordem; linhas vazias permitidas). A saída diz:
  - append: linhas novas (A:Y) para imóveis dentro dos critérios que ainda não estão na planilha
  - set_inactive / set_active: números de linha cuja coluna V ("Ainda anunciado") deve mudar
"""
from __future__ import annotations

import hashlib
import json
import sys

from .run import DATA, _dedup

SHEET_ID = "1zscM4iaUmf8oN0a_QjYkl5TELJBu1LjlQThAqJt9ro4"
PRIORIDADE = {3: "1 Sonho", 2: "2 Boa", 1: "3 Ok"}


def short_id(url: str) -> str:
    return "C-" + hashlib.sha1(url.encode()).hexdigest()[:7]


def row(e: dict) -> list:
    return [
        short_id(e.get("url") or e["id"]),
        "Novo",
        PRIORIDADE.get(e.get("zona_tier"), ""),
        e.get("zona") or "",
        e.get("address") or "",
        e.get("price") if e.get("price") else "",
        e.get("spese") if e.get("spese") is not None else "",   # G condomínio
        "",                                                       # H aquecimento
        e.get("garagem") or "n/d",                                # I garagem
        e.get("garagem_preco") if e.get("garagem_preco") else "", # J garagem (€)
        None,  # K é fórmula (ARRAYFORMULA no cabeçalho)
        e.get("mq") or "",
        e.get("camere") if e.get("camere") is not None else "",
        e.get("bagni") if e.get("bagni") is not None else "",
        e.get("arredato") or "",
        e.get("piano") or "",
        e.get("agency") or "",
        ("'" + e["agency_phone"]) if e.get("agency_phone") else "",
        e.get("url") or "",
        "; ".join(e.get("verificar", []) + ([f"também em {u}" for u in e.get("dup_urls", []) if u])),
        e.get("first_seen") or "",
        "Sim",
        "",
        "",
        "",
    ]


def main(ids_path: str) -> None:
    existing = [l.strip() for l in open(ids_path)] if ids_path != "-" else []
    db = json.load(open(DATA))
    by_sid = {short_id(e.get("url") or e["id"]): e for e in db.values()}
    dentro = _dedup(sorted([e for e in db.values() if e.get("active") and e.get("dentro")],
                           key=lambda e: -e["score"]))
    known = set(existing)
    for e in dentro:  # duplicados também contam como já conhecidos
        for u in filter(None, e.get("dup_urls", [])):
            if short_id(u) in known:
                known.add(short_id(e.get("url") or e["id"]))
    append = [row(e) for e in dentro if short_id(e.get("url") or e["id"]) not in known]
    set_inactive, set_active = [], []
    for i, sid in enumerate(existing, start=2):
        e = by_sid.get(sid)
        if not e:
            continue
        (set_active if e.get("active") else set_inactive).append(i)
    json.dump({"append": append, "set_inactive": set_inactive, "set_active": set_active},
              sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "-")
