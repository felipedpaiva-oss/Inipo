"""Critérios de busca e avaliação dos anúncios."""
from __future__ import annotations

import re
import unicodedata

TETO_TOTAL = 1400        # aluguel + condomínio + aquecimento
TETO_ALUGUEL_SEM_DESPESAS = 1100  # quando despesas não são informadas
TETO_COM_GARAGEM = 1600  # aluguel + condomínio + aquecimento + garagem (definido em 01/12)
MAX_PIANO_SEM_ELEVADOR = 2

# Zonas: tier 3 = sonho, 2 = boa opção, 1 = aceitável, 0 = fora
ZONAS_COMUNE = {"lipomo": 3, "brunate": 1, "blevio": 1}
QUARTIERI_COMO_OK = {
    "lora": 2,
    "como centro": 1, "centro": 1, "citta murata": 1, "piazza duomo": 1, "piazza volta": 1,
    "piazza roma": 1, "piazza san fedele": 1, "piazza cavour": 1, "duomo": 1,
    "borghi": 1, "valduce": 1, "borgo vico": 1, "villa olmo": 1, "san rocco": 1, "san giorgio": 1,
    "sant'agostino": 1, "sant agostino": 1, "san bartolomeo": 1,
    "sagnino": 1, "civiglio": 1, "camnago volta": 1, "camnago": 1,
    # subdivisões do OpenStreetMap dentro de Centro/Borghi
    "vico": 1, "san giuliano": 1, "caserme": 1, "san martino": 1,
}
INCERTOS = {"villa olmo", "borgo vico", "vico", "san martino", "san giuliano"}  # Caserme confirmada pelo usuário em 30/11
QUARTIERI_COMO_FORA = {
    "monte olimpino", "camerlata", "ponte chiasso", "rebbio", "albate", "breccia",
    "prestino", "garzola", "muggio", "tavernola", "trecallo", "lazzago", "muggiò",
    "cernobbio", "acquanera",
}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def zona(listing: dict) -> tuple[str, int, bool]:
    """Retorna (nome_da_zona, tier, precisa_verificar)."""
    comune = listing.get("comune_query", "")
    if comune in ZONAS_COMUNE:
        return comune.capitalize(), ZONAS_COMUNE[comune], False
    candidates = [listing.get("geo_suburb") or "", listing.get("address", "")]
    for cand in candidates:
        hay = _norm(cand)
        if not hay:
            continue
        for q in QUARTIERI_COMO_FORA:
            if re.search(r"\b" + re.escape(_norm(q)) + r"\b", hay):
                return q.title(), 0, False
        for q, t in sorted(QUARTIERI_COMO_OK.items(), key=lambda kv: -len(kv[0])):
            if re.search(r"\b" + re.escape(_norm(q)) + r"\b", hay):
                return q.title(), t, q in INCERTOS
    return "Como (zona não identificada)", 1, True


def locali_e_camere(listing: dict) -> tuple[int | None, int | None]:
    t = _norm(listing.get("text", "") + " " + listing.get("title", "") + " " + (listing.get("url") or "").replace("-", " "))
    locali = listing.get("locali_tipologia")
    if locali is None:
        for pat, n in [(r"monovano", 1), (r"\bbivano", 2), (r"\btrivano", 3), (r"quadrivano", 4), (r"monolocal", 1), (r"bilocal", 2), (r"trilocal", 3), (r"quadrilocal", 4),
                       (r"pentalocal|cinque locali|5 locali", 5), (r"\b4 locali|quattro locali", 4),
                       (r"\b3 locali|tre locali", 3), (r"\b2 locali|due locali", 2)]:
            if re.search(pat, t):
                locali = n
                break
    camere = None
    m = re.search(r"\b(\d|due|tre|quattro|una)\s+(?:ampie\s+|grandi\s+)?(?:camer[ae]|bedrooms?)", t)
    if m:
        camere = {"una": 1, "due": 2, "tre": 3, "quattro": 4}.get(m.group(1)) or int(m.group(1))
    if camere is None and locali:
        camere = max(locali - 1, 0)
    return locali, camere


def arredato(listing: dict) -> str:
    d = _norm(listing.get("details", "") + " " + listing.get("text", ""))
    if "non arredato" in d or "vuoto" in d:
        return "não"
    if "parzialmente arredato" in d or "semi arredato" in d or "semiarredato" in d:
        return "parcial"
    if "arredato" in d:
        return "sim"
    return "n/d"


def despesas(listing: dict) -> float | None:
    t = _norm(listing.get("text", ""))
    m = re.search(r"spese(?: condominiali)?[^0-9]{0,25}(\d{2,4})", t)
    return float(m.group(1)) if m else None


def piano_ok(listing: dict) -> tuple[bool | None, str]:
    p = _norm(listing.get("piano") or "")
    if not p:
        return None, "andar n/d"
    has_lift = "con ascensore" in p
    no_lift = "senza ascensore" in p
    m = re.search(r"(-?\d+)", p)
    floor = int(m.group(1)) if m else (0 if re.search(r"terra|rialzato", p) else None)
    if has_lift:
        return True, p
    if floor is None:
        return None, p
    if floor <= MAX_PIANO_SEM_ELEVADOR:
        return True, p
    return (False if no_lift else None), p


def avaliar(listing: dict) -> dict:
    z, tier, z_unc = zona(listing)
    locali, camere = locali_e_camere(listing)
    arr = arredato(listing)
    sp = despesas(listing)
    price = listing.get("price")
    pok, ptxt = piano_ok(listing)
    motivos, verificar = [], []

    t_all = _norm(listing.get("text", "") + " " + listing.get("title", "") + " " + (listing.get("url") or ""))
    if tier == 0:
        motivos.append(f"zona fora ({z})")
    # Só no título/endereço/URL: o texto de Sagnino costuma citar "vicinanze della Svizzera".
    t_loc = _norm(listing.get("title", "") + " " + listing.get("address", "") + " " + (listing.get("url") or ""))
    if re.search(r"svizzera|balerna|(?<!ponte )chiasso|mendrisio|lugano|ticino", t_loc):
        motivos.append("fora da Itália/zona (Suíça)")
    if re.search(r"posto letto|stanza in affitto|stanza matrimoniale|stanza singola|camera singola|camera doppia|uso foresteria|solo studenti|per studenti", t_all):
        motivos.append("quarto/posto letto ou restrito")
    if re.search(r"box / garage|box auto|posto auto in affitto|aree edificabili|terreno|ufficio|negozio|locale commerciale", _norm(listing.get("title", "") + " " + listing.get("tipologia", ""))) or "aree edificabili" in t_all:
        motivos.append("não residencial")
    if re.search(r"casa vacanz|affitti? brev|per vacanza|uso turistic|locazione turistic|affitto turistic|short.?term|holiday|settimanal|\bcin\b|\bcir\b|airbnb|soggiorni|-bull-", t_all):
        motivos.append("aluguel turístico/curto (sem residência)")
    if re.search(r"(?:max|massimo|massima durata|non oltre|fino a)\s*(?:di\s*)?(?:1|2|3|4|5|6|un|due|tre|quattro|cinque|sei)\s*mes[ei]", t_all):
        motivos.append("contrato curto (até 6 meses): não permite residência")
    if "prezzo riservato" in t_all:
        motivos.append("preço sob consulta (prezzo riservato)")
    if re.search(r"proponiamo in vendita|in vendita appartamento|vendesi", t_all):
        motivos.append("anúncio de venda")
    if re.search(r"\bun ufficio\b|uso ufficio|ad uso ufficio|cielo.terra", t_all):
        motivos.append("não residencial / propriedade inteira")
    if re.search(r"spacest|book now|min\. stay|minimum stay|executive living|ioaffitto\.it", t_all):
        motivos.append("plataforma de curta temporada")
    outros = r"\b(?:a|di|in) (nesso|cernobbio|maslianico|tavernerio|montorfano|capiago|senna comasco|torno|san fermo|villa guardia|grandate|casnate|lurate|cavallasca)\b"
    mo = re.search(outros, t_all)
    if mo and listing.get("comune_query") == "como":
        motivos.append(f"texto cita outro comune ({mo.group(1)})")
    addr = _norm(listing.get("address", "") + " " + listing.get("title", ""))
    desc_fora = [q for q in QUARTIERI_COMO_FORA if re.search(r"\b" + re.escape(_norm(q)) + r"\b", addr + " " + t_all[:1500])]
    if desc_fora and tier > 0 and listing.get("comune_query") == "como":
        # Endereço do anúncio diz zona excluída: exclui. Só o texto diz (e o mapa discorda): verificar.
        if any(re.search(r"\b" + re.escape(_norm(q)) + r"\b", addr) for q in desc_fora):
            motivos.append(f"endereço cita zona excluída ({desc_fora[0]})")
        else:
            verificar.append(f"texto cita {desc_fora[0]}, mapa indica {z}: confirmar zona")
    if re.search(r"fino al \d\d/\d\d/20(1\d|2[0-5])|\b2025\b", _norm(listing.get("date", ""))) or re.search(r"fino al \d\d/\d\d/20(1\d|2[0-5])", t_all):
        motivos.append("anúncio antigo/desatualizado")
    if re.search(r"rent to buy|affitto con riscatto", t_all):
        motivos.append("rent to buy")
    if price is not None and price < 450:
        motivos.append(f"preço €{price:.0f} suspeito (quarto/box?)")
    mq = listing.get("mq")
    if mq and mq < 55:
        motivos.append(f"{mq:.0f} m² (pequeno demais p/ 2 quartos)")
    if z_unc:
        verificar.append("confirmar quartiere")
    if price is None:
        verificar.append("preço n/d")
    else:
        if sp is not None:
            total = price + sp
            if total > TETO_TOTAL:
                motivos.append(f"total €{total:.0f} > €{TETO_TOTAL}")
            verificar.append("confirmar se aquecimento está incluído")
        else:
            total = None
            if price > TETO_ALUGUEL_SEM_DESPESAS:
                motivos.append(f"aluguel €{price:.0f} > €{TETO_ALUGUEL_SEM_DESPESAS} sem despesas informadas")
            else:
                verificar.append("despesas não informadas")
        g_sit, g_preco = garagem(listing)
        if g_preco:
            base = price + (sp if sp is not None else 0)
            if base + g_preco > TETO_COM_GARAGEM:
                motivos.append(f"total com garagem €{base + g_preco:.0f} > €{TETO_COM_GARAGEM}")
        elif g_sit == "à parte":
            verificar.append("preço da garagem (à parte)")
    if locali is not None and locali < 3:
        motivos.append(f"{locali} locali")
    if camere is not None and camere < 2:
        motivos.append(f"{camere} quarto")
    if locali is None and camere is None:
        if mq and mq < 70:
            motivos.append(f"quartos n/d e só {mq:.0f} m² (provável bilocale)")
        else:
            verificar.append("nº de quartos n/d")
    if pok is False:
        motivos.append(f"andar sem elevador ({ptxt})")
    elif pok is None:
        verificar.append(f"andar/elevador ({ptxt})")

    score = tier * 100 + {"sim": 30, "parcial": 15, "n/d": 10, "não": 0}[arr]
    if price:
        score += max(0, (TETO_TOTAL - (price + (sp or 150))) / 20)
    score += (camere or 2) * 5 + (listing.get("bagni") or 1) * 3

    return {
        **listing,
        "zona": z, "zona_tier": tier, "locali": locali, "camere": camere,
        "arredato": arr, "spese": sp,
        "garagem": garagem(listing)[0], "garagem_preco": garagem(listing)[1],
        "total_estimado": (price + sp) if (price and sp is not None) else None,
        "dentro": not motivos, "motivos": motivos, "verificar": verificar,
        "score": round(score, 1),
    }


def garagem(listing: dict) -> tuple[str, float | None]:
    """Retorna (situação, preço mensal à parte).

    situação: "incluída", "à parte", "tem (confirmar)" ou "n/d".
    """
    t = _norm(listing.get("text", "") + " " + listing.get("details", ""))
    m = re.search(r"(box|garage|autorimessa|posto auto)", t)
    if not m:
        return "n/d", None
    win = t[max(0, m.start() - 80): m.end() + 120]
    pm = re.search(r"(?:box|garage|autorimessa|posto auto)[^.€\d]{0,60}(?:€|euro)\s*(\d{2,3})\b|(\d{2,3})\s*(?:€|euro)[^.]{0,30}(?:box|garage|posto auto)", win)
    if pm or re.search(r"a parte|separat|facoltativ|opzional|in aggiunta|extra", win):
        price = float(pm.group(1) or pm.group(2)) if pm else None
        return "à parte", price
    if re.search(r"compres|inclus|completa la proposta|dotato di|con box|e box|box singolo|box doppio", win):
        return "incluída", None
    return "tem (confirmar)", None
