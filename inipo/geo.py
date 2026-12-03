"""Geocodificação reversa (OpenStreetMap/Nominatim, máx. 1 req/s) com cache."""
from __future__ import annotations

import json
import os
import time

import requests

CACHE = os.path.join(os.path.dirname(__file__), "..", "data", "geocache.json")
UA = "InipoHomeSearch/1.0 (personal use)"
_last = 0.0


def _load():
    try:
        return json.load(open(CACHE))
    except (OSError, ValueError):
        return {}


def reverse(lat: float, lon: float) -> dict:
    global _last
    key = f"{lat:.5f},{lon:.5f}"
    cache = _load()
    if key in cache:
        return cache[key]
    wait = 1.2 - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    try:
        r = requests.get("https://nominatim.openstreetmap.org/reverse",
                         params={"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 17, "addressdetails": 1},
                         headers={"User-Agent": UA}, timeout=30)
        _last = time.time()
        a = r.json().get("address", {}) if r.ok else None
    except (requests.RequestException, ValueError):
        _last = time.time()
        a = None
    if a is None:  # falha temporária: não grava no cache, zona fica "a confirmar"
        return {}
    cache[key] = a
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE, "w"), ensure_ascii=False, indent=0)
    return a


def zone_label(a: dict) -> str:
    return " ".join(filter(None, [a.get("road"), a.get("neighbourhood"), a.get("quarter"),
                                  a.get("suburb"), a.get("city_district"), a.get("village"),
                                  a.get("town"), a.get("city")]))
