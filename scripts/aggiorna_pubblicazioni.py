#!/usr/bin/env python3
"""Aggiorna data/pubblicazioni.json con pubblicazioni, DOI, citazioni e h-index.

Ordine delle fonti:
  1. Scopus, se c'e' la variabile SCOPUS_API_KEY (e, fuori dalla rete
     dell'universita', SCOPUS_INSTTOKEN);
  2. OpenAlex, se Scopus non e' configurato o non risponde
     (chiave facoltativa ma consigliata: OPENALEX_API_KEY).

Se nessuna fonte risponde, o se il risultato sembra incompleto,
il file esistente NON viene toccato e lo script esce con errore.

Usa solo la libreria standard di Python 3.9+.
"""
import datetime
import json
import os
import re
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

RADICE = pathlib.Path(__file__).resolve().parent.parent
FILE_DATI = RADICE / "data" / "pubblicazioni.json"

SCOPUS_AUTHOR_ID = os.environ.get("SCOPUS_AUTHOR_ID", "54975058100")
ORCID = os.environ.get("ORCID", "0000-0002-7469-7408")
# Facoltativo: un indirizzo di contatto per OpenAlex, impostato come variabile
CONTATTO = os.environ.get("CONTATTO_EMAIL")
USER_AGENT = "sito-personale/1.0"


def scarica_json(url, intestazioni=None):
    h = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    h.update(intestazioni or {})
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def h_index(citazioni):
    """h-index calcolato dalle citazioni dei singoli documenti."""
    valori = sorted((c for c in citazioni if isinstance(c, int)), reverse=True)
    return sum(1 for i, c in enumerate(valori, start=1) if c >= i)


def intero(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- Scopus

TIPI = {"Article": "articolo", "Review": "review", "Book Chapter": "capitolo", "Book": "libro",
        "Conference Paper": "atti di congresso", "Editorial": "editoriale", "Letter": "lettera",
        "Note": "nota", "Erratum": "errata corrige"}


def da_scopus(chiave, insttoken=None):
    h = {"X-ELS-APIKey": chiave}
    if insttoken:
        h["X-ELS-Insttoken"] = insttoken

    pubblicazioni, inizio = [], 0
    while True:
        q = urllib.parse.urlencode({
            "query": f"AU-ID({SCOPUS_AUTHOR_ID})",
            "start": inizio,
            "count": 25,
            "sort": "-coverDate",
        })
        ris = scarica_json("https://api.elsevier.com/content/search/scopus?" + q, h)["search-results"]
        voci = ris.get("entry") or []
        if voci and "error" in voci[0]:
            break
        for v in voci:
            link = {l.get("@ref"): l.get("@href") for l in v.get("link", [])}
            data = v.get("prism:coverDate") or ""
            pubblicazioni.append({
                "titolo": v.get("dc:title"),
                "rivista": v.get("prism:publicationName"),
                "anno": intero(data[:4]),
                "data": data or None,
                "doi": v.get("prism:doi"),
                "citazioni": intero(v.get("citedby-count")),
                "url_scheda": link.get("scopus"),
                "url_citazioni": link.get("scopus-citedby") or link.get("scopus"),
                "tipo": TIPI.get(v.get("subtypeDescription"), (v.get("subtypeDescription") or "").lower() or None),
                "scopus_id": (v.get("eid") or "").replace("2-s2.0-", "") or None,
                "open_access": str(v.get("openaccessFlag", "")).lower() == "true",
                "url_oa": ("https://doi.org/" + v["prism:doi"]) if v.get("prism:doi") and str(v.get("openaccessFlag", "")).lower() == "true" else None,
            })
        totale = intero(ris.get("opensearch:totalResults")) or 0
        inizio += len(voci)
        if not voci or inizio >= totale:
            break

    # Totali dal profilo autore; se l'API non li concede, si calcolano
    documenti = len(pubblicazioni)
    citazioni = sum(p["citazioni"] or 0 for p in pubblicazioni)
    hidx = h_index(p["citazioni"] for p in pubblicazioni)
    try:
        a = scarica_json(
            f"https://api.elsevier.com/content/author/author_id/{SCOPUS_AUTHOR_ID}?view=METRICS", h
        )["author-retrieval-response"]
        a = a[0] if isinstance(a, list) else a
        core = a.get("coredata", {})
        documenti = intero(core.get("document-count")) or documenti
        citazioni = intero(core.get("citation-count")) or citazioni
        hidx = intero(a.get("h-index")) or hidx
    except (urllib.error.URLError, KeyError, ValueError) as e:
        print(f"Profilo autore Scopus non disponibile ({e}): totali calcolati dai documenti.")

    return {
        "fonte": "Scopus",
        "profilo_url": f"https://www.scopus.com/authid/detail.uri?authorId={SCOPUS_AUTHOR_ID}",
        "documenti": documenti,
        "citazioni": citazioni,
        "h_index": hidx,
        "pubblicazioni": pubblicazioni,
    }


# -------------------------------------------------------------- OpenAlex

def da_openalex(chiave=None):
    extra = {}
    if chiave:
        extra["api_key"] = chiave
    elif CONTATTO:
        extra["mailto"] = CONTATTO
    autore = scarica_json(
        f"https://api.openalex.org/authors/orcid:{ORCID}?" + urllib.parse.urlencode(extra)
    )
    stat = autore.get("summary_stats") or {}

    pubblicazioni, cursore = [], "*"
    while cursore:
        q = urllib.parse.urlencode({
            "filter": f"author.orcid:{ORCID}",
            "sort": "publication_date:desc",
            "per_page": 100,
            "cursor": cursore,
            "select": "id,doi,title,publication_year,publication_date,cited_by_count,primary_location,type,open_access",
            **extra,
        })
        ris = scarica_json("https://api.openalex.org/works?" + q)
        for w in ris.get("results", []):
            fonte = ((w.get("primary_location") or {}).get("source") or {})
            doi = (w.get("doi") or "").replace("https://doi.org/", "") or None
            pubblicazioni.append({
                "titolo": w.get("title"),
                "rivista": fonte.get("display_name"),
                "anno": w.get("publication_year"),
                "data": w.get("publication_date"),
                "doi": doi,
                "citazioni": w.get("cited_by_count"),
                "url_scheda": w.get("id"),
                "url_citazioni": None,
                "tipo": w.get("type"),
                "open_access": bool((w.get("open_access") or {}).get("is_oa")),
                "url_oa": (w.get("open_access") or {}).get("oa_url"),
            })
        cursore = (ris.get("meta") or {}).get("next_cursor")
        if not ris.get("results"):
            break

    return {
        "fonte": "OpenAlex",
        "profilo_url": autore.get("id"),
        "documenti": autore.get("works_count") or len(pubblicazioni),
        "citazioni": autore.get("cited_by_count"),
        "h_index": stat.get("h_index") or h_index(p["citazioni"] for p in pubblicazioni),
        "pubblicazioni": pubblicazioni,
    }


# ------------------------------------------------- citazioni per anno

def citazioni_per_anno(chiave=None):
    """Citazioni ricevute anno per anno (ultimi dieci anni), dal profilo OpenAlex."""
    extra = {"api_key": chiave} if chiave else ({"mailto": CONTATTO} if CONTATTO else {})
    try:
        autore = scarica_json(f"https://api.openalex.org/authors/orcid:{ORCID}?" + urllib.parse.urlencode(extra))
    except (urllib.error.URLError, KeyError, ValueError):
        return None
    anni = {str(c["year"]): c.get("cited_by_count", 0) for c in autore.get("counts_by_year", []) if "year" in c}
    return dict(sorted(anni.items())) or None


# ------------------------------------------------------------------ main

def main():
    dati, errori = None, []
    chiave = os.environ.get("SCOPUS_API_KEY")
    if chiave:
        try:
            dati = da_scopus(chiave, os.environ.get("SCOPUS_INSTTOKEN"))
            if not dati["pubblicazioni"]:
                errori.append("Scopus: nessuna pubblicazione restituita")
                dati = None
        except (urllib.error.URLError, KeyError, ValueError) as e:
            errori.append(f"Scopus: {e}")
    if dati is None:
        try:
            dati = da_openalex(os.environ.get("OPENALEX_API_KEY"))
        except (urllib.error.URLError, KeyError, ValueError) as e:
            errori.append(f"OpenAlex: {e}")

    for e in errori:
        print("Avviso:", e)
    if not dati or not dati["pubblicazioni"]:
        sys.exit("Nessuna fonte disponibile: il file esistente resta invariato.")

    # Protezione da risposte parziali: non si scende sotto meta' dell'elenco attuale
    try:
        precedente = json.loads(FILE_DATI.read_text(encoding="utf-8"))
        prima = max(len(precedente.get("pubblicazioni", [])), precedente.get("documenti") or 0)
    except (OSError, ValueError):
        precedente, prima = {}, 0
    if prima and len(dati["pubblicazioni"]) < prima // 2:
        sys.exit(f"Risultato sospetto ({len(dati['pubblicazioni'])} contro {prima}): file invariato.")

    # L'elenco letto dalla pagina autore di Scopus (scripts/importa_scopus.py) è il più
    # preciso: OpenAlex non lo sostituisce, aggiunge soltanto gli articoli nuovi.
    if dati["fonte"] != "Scopus" and precedente.get("origine") == "scopus-pagina-autore":
        noti = {(p.get("doi") or "").lower() for p in precedente.get("pubblicazioni", [])}
        ultimo = max((p.get("anno") or 0) for p in precedente.get("pubblicazioni", [])) - 1
        nuovi = [dict(p, fonte_voce=dati["fonte"]) for p in dati["pubblicazioni"]
                 if p.get("doi") and p["doi"].lower() not in noti and (p.get("anno") or 0) >= ultimo]
        unito = dict(precedente)
        unito["pubblicazioni"] = nuovi + [p for p in precedente["pubblicazioni"] if not p.get("fonte_voce")] \
            + [p for p in precedente["pubblicazioni"] if p.get("fonte_voce")
               and p["doi"].lower() not in {n["doi"].lower() for n in nuovi}]
        unito["pubblicazioni"].sort(key=lambda p: p.get("data") or str(p.get("anno") or ""), reverse=True)
        print(f"Elenco Scopus mantenuto; articoli nuovi da {dati['fonte']}: {len(nuovi)}.")
        dati = unito

    # Autori completi, riferimenti e nomi delle riviste passano da un aggiornamento all'altro.
    # Si riconosce la stessa pubblicazione dal DOI, dall'ID Scopus o dal titolo.
    semplice = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())[:80]

    def indicizza(voci):
        ind = {}
        for v in voci:
            for k in (("doi", (v.get("doi") or "").lower()), ("id", v.get("scopus_id")), ("t", semplice(v.get("titolo")))):
                if k[1]:
                    ind.setdefault(k, v)
        return ind

    def trova(ind, p):
        return ((ind.get(("doi", p["doi"].lower())) if p.get("doi") else None)
                or (ind.get(("id", p.get("scopus_id"))) if p.get("scopus_id") else None)
                or ind.get(("t", semplice(p.get("titolo")))))

    riserva = []   # l'ultima esportazione dalla pagina autore di Scopus: riviste e riferimenti curati
    try:
        esp = json.loads((RADICE / "data" / "scopus_documenti.json").read_text(encoding="utf-8"))
        for r in (dict(zip(esp["campi"], x)) for x in esp["voci"]):
            rif = r["fonte"] + (f" {r['volume']}" if r.get("volume") else "") + (f" ({r['numero']})" if r.get("volume") and r.get("numero") else "")
            rif += f", {r['articolo']}" if r.get("articolo") else (f", {r['pagine']}" if r.get("pagine") else "")
            riserva.append({"titolo": r["titolo"], "doi": r["doi"] or None, "scopus_id": r["id"], "rivista": r["fonte"],
                            "riferimento": rif, "autori": r["autori"]})
    except (OSError, ValueError, KeyError):
        pass
    ind_prec, ind_esp = indicizza(precedente.get("pubblicazioni", [])), indicizza(riserva)
    for p in dati["pubblicazioni"]:
        v, e = trova(ind_prec, p) or {}, trova(ind_esp, p) or {}
        # autori: meglio un elenco completo (dal CV) che uno con «et al.»
        cand = [x.get("autori") for x in (v, e) if x.get("autori")]
        completi = [a for a in cand if not a.endswith("et al.")]
        if (not p.get("autori") or p["autori"].endswith("et al.")) and (completi or cand):
            p["autori"] = (completi or cand)[0]
        for campo in ("riferimento", "scopus_id"):
            if not p.get(campo):
                p[campo] = e.get(campo) or v.get(campo) or p.get(campo)
        # Scopus API scrive per esempio «LC GC North America»: si tiene la forma curata
        if e.get("rivista") or v.get("rivista"):
            p["rivista"] = e.get("rivista") or v.get("rivista")

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import correzioni
    correzioni.applica(dati["pubblicazioni"])
    dati["pubblicazioni"].sort(key=lambda p: p.get("data") or str(p.get("anno") or ""), reverse=True)

    cpa = citazioni_per_anno(os.environ.get("OPENALEX_API_KEY"))
    if cpa:
        dati["citazioni_per_anno"] = cpa
        dati["citazioni_per_anno_fonte"] = "OpenAlex"
    if dati.get("origine") != "scopus-pagina-autore":
        dati = {"fonte": dati["fonte"], "aggiornato": datetime.date.today().isoformat(), **dati}
    FILE_DATI.parent.mkdir(parents=True, exist_ok=True)
    FILE_DATI.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{dati['fonte']}: {len(dati['pubblicazioni'])} pubblicazioni, "
          f"{dati['citazioni']} citazioni, h-index {dati['h_index']}.")


if __name__ == "__main__":
    main()
