#!/usr/bin/env python3
"""Aggiorna data/pubblicazioni.json con l'elenco letto dalla pagina autore di Scopus.

Scopus, dalla rete d'ateneo, mostra l'elenco completo dei documenti senza chiave API.
Per rinnovarlo:
  1. dal computer dell'ufficio apra la pagina autore su Scopus;
  2. incolli nella console del browser lo snippet descritto nel README:
     scarica il file scopus_documenti.json;
  3. lo metta nella cartella data/ del repository (o lanci questo script indicandolo):
       python scripts/importa_scopus.py data/scopus_documenti.json

Anno, rivista, DOI, citazioni e Open Access vengono da Scopus; gli elenchi completi
degli autori vengono dal CV quando corrispondono (vedi scripts/autori.py).
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import autori  # noqa: E402
import correzioni  # noqa: E402

RADICE = pathlib.Path(__file__).resolve().parent.parent
FILE_PUB = RADICE / "data" / "pubblicazioni.json"
AUTORE = "54975058100"
TIPI = {"ARTICLE": "articolo", "REVIEW": "review", "CHAPTER": "capitolo", "BOOK": "libro",
        "CONFERENCE_PAPER": "atti di congresso", "EDITORIAL": "editoriale", "LETTER": "lettera",
        "NOTE": "nota", "ERRATUM": "errata corrige"}


def elenco_cv():
    """Articoli e capitoli letti dal CV in cv/ (solo per gli autori)."""
    try:
        import aggiorna_da_cv as cv
        pdf = sorted((RADICE / "cv").glob("*.pdf"))
        if not pdf:
            return []
        testo, _ = cv.testo_pdf(pdf[0])
        sez = cv.dividi_sezioni(testo)
        voci = cv.estrai_articoli(sez.get("PAPERS", ""))
        if sez.get("BOOK CHAPTERS"):
            voci += cv.estrai_articoli(sez["BOOK CHAPTERS"])
        return voci
    except Exception as e:  # il CV è un aiuto, non è necessario
        print("CV non letto, restano gli autori di Scopus:", e)
        return []


def main(percorso, solo_se_nuovo=False):
    if not pathlib.Path(percorso).exists():
        print("Nessun file esportato da Scopus: niente da importare.")
        return
    d = json.loads(pathlib.Path(percorso).read_text(encoding="utf-8"))
    if solo_se_nuovo:
        try:
            ora = json.loads(FILE_PUB.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ora = {}
        if ora.get("origine") == "scopus-pagina-autore" and str(ora.get("aggiornato")) >= str(d["letto"]):
            print(f"Esportazione Scopus del {d['letto']} già importata.")
            return
    campi = d["campi"]
    voci = [dict(zip(campi, v)) for v in d["voci"]]
    cv = elenco_cv()

    pubs, completati = [], 0
    for v in voci:
        eid = f"2-s2.0-{v['id']}"
        aut = v["autori"]
        if aut.endswith("et al.") and cv:
            pieno = autori.completi(aut, v["titolo"], cv)
            if pieno:
                aut, completati = pieno, completati + 1
        rif = v["fonte"]
        if v.get("volume"):
            rif += f" {v['volume']}"
            if v.get("numero"):
                rif += f" ({v['numero']})"
        if v.get("articolo"):
            rif += f", {v['articolo']}"
        elif v.get("pagine"):
            rif += f", {v['pagine']}"
        pubs.append({
            "titolo": v["titolo"],
            "rivista": v["fonte"],
            "riferimento": rif,
            "anno": int(v["data"][:4]),
            "data": v["data"],
            "doi": v["doi"] or None,
            "citazioni": int(v["citazioni"]),
            "url_scheda": f"https://www.scopus.com/record/display.uri?eid={eid}&origin=AuthorProfile",
            "url_citazioni": f"https://www.scopus.com/search/submit/citedby.uri?eid={eid}&src=s&origin=AuthorProfile",
            "tipo": "online first" if v["stadio"] == "aip" else TIPI.get(v["tipo"], v["tipo"].lower()),
            "open_access": bool(v["oa"]),
            "url_oa": f"https://doi.org/{v['doi']}" if v["oa"] and v["doi"] else None,
            "autori": aut,
            "scopus_id": v["id"],
        })
    correzioni.applica(pubs)
    pubs.sort(key=lambda p: (p["data"], p["titolo"]), reverse=True)

    try:
        vecchio = json.loads(FILE_PUB.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        vecchio = {}
    nuovo = {
        "fonte": "Scopus",
        "origine": "scopus-pagina-autore",
        "aggiornato": d["letto"],
        "profilo_url": f"https://www.scopus.com/authid/detail.uri?authorId={AUTORE}",
        "documenti": d["documenti"],
        "citazioni": d["citazioni"],
        "h_index": d["h_index"],
        "pubblicazioni": pubs,
    }
    for k in ("citazioni_per_anno", "citazioni_per_anno_fonte"):
        if vecchio.get(k):
            nuovo[k] = vecchio[k]
    FILE_PUB.write_text(json.dumps(nuovo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(pubs)} documenti da Scopus ({d['citazioni']} citazioni, h-index {d['h_index']}); "
          f"autori completati dal CV: {completati} su {sum(v['autori'].endswith('et al.') for v in voci)}.")


if __name__ == "__main__":
    argomenti = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(argomenti[0] if argomenti else RADICE / "data" / "scopus_documenti.json",
         solo_se_nuovo="--se-nuovo" in sys.argv)
