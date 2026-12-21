"""Applica data/correzioni.json: campi da sostituire per DOI (errori delle banche dati)."""
import json
import pathlib

FILE = pathlib.Path(__file__).resolve().parent.parent / "data" / "correzioni.json"


def applica(pubblicazioni):
    try:
        corr = {k.lower(): v for k, v in json.loads(FILE.read_text(encoding="utf-8")).items()
                if not k.startswith("_")}
    except (OSError, ValueError):
        return 0
    n = 0
    for p in pubblicazioni:
        c = corr.get((p.get("doi") or "").lower())
        if c:
            p.update({k: v for k, v in c.items() if not k.startswith("_")})
            n += 1
    return n
