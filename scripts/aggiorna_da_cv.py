#!/usr/bin/env python3
"""Legge il CV in PDF (stesso formato di "Zoccali_CV_ENG.pdf") e aggiorna:

  data/cv.json            numeri e elenchi usati dal sito
  assets/cv-zoccali.pdf   il CV scaricabile dal sito
  novita_cv.md            (solo se ci sono voci nuove) l'elenco delle novità,
                          che il workflow trasforma in una notifica

Il CV va messo nella cartella cv/ (un solo file PDF).
Per proteggere i dati personali, lo script si ferma se il CV contiene
data o luogo di nascita: il PDF viene pubblicato sul sito.

Richiede il programma `pdftotext` (pacchetto poppler-utils).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
CARTELLA_CV = RADICE / "cv"
FILE_DATI = RADICE / "data" / "cv.json"
CV_PUBBLICO = RADICE / "assets" / "cv-zoccali.pdf"
NOVITA = RADICE / "novita_cv.md"

SEZIONI = [
    "EDUCATION/WORK", "TEACHING", "AWARDS", "NATIONAL RESEARCH PROJECT",
    "EUROPEAN UNION RESEARCH PROJECT", "PAPERS", "BOOK CHAPTERS",
    "CONFERENCE PROCEEDINGS", "REVIEWER ACTIVITIES", "EDITOR ACTIVITIES",
    "CONFERENCES ORGANIZATION", "COMMITTEE PUBLIC EXAMS",
    "SCIENTIFIC TRAINING, AND COURSES",
]


def testo_pdf(pdf):
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    righe = []
    for r in out.splitlines():
        s = r.strip()
        # intestazioni e piè di pagina ripetuti su ogni pagina
        if re.fullmatch(r"_+\s*CV\s*_+", s) or re.fullmatch(r"Mariosimone Zoccali", s):
            continue
        if re.match(r"Updated \w+ \d{4}\.\s+Page \d+/\d+", s):
            continue
        righe.append(r.rstrip())
    return "\n".join(righe), out


def dividi_sezioni(testo):
    pos = []
    for nome in SEZIONI:
        m = re.search(r"^\s*" + re.escape(nome) + r"\s*$", testo, re.M)
        if m:
            pos.append((m.start(), m.end(), nome))
    pos.sort()
    sezioni = {}
    for i, (inizio, fine, nome) in enumerate(pos):
        termine = pos[i + 1][0] if i + 1 < len(pos) else len(testo)
        sezioni[nome] = testo[fine:termine]
    return sezioni


def voci_numerate(blocco):
    """Divide un blocco in voci che iniziano con 'N. ' a inizio riga."""
    parti = re.split(r"^\s*(\d{1,3})\.\s+", blocco, flags=re.M)
    voci = {}
    for i in range(1, len(parti), 2):
        n = int(parti[i])
        if n not in voci:
            voci[n] = " ".join(parti[i + 1].split())
    return [voci[k] for k in sorted(voci)]


def elenco_puntato(blocco, segno):
    voci, corrente = [], None
    for r in blocco.splitlines():
        s = r.strip()
        if not s:
            continue
        if s.startswith(segno):
            if corrente:
                voci.append(corrente)
            corrente = s.lstrip(segno).strip()
        elif corrente is not None:
            corrente += " " + s
    if corrente:
        voci.append(corrente)
    return [" ".join(v.split()) for v in voci]


def paragrafi(blocco):
    """Una voce per ogni riga che inizia con la maiuscola dopo una riga chiusa da un punto."""
    voci, corrente, chiusa = [], "", True
    for r in blocco.splitlines():
        s = r.strip()
        if not s:
            continue
        if chiusa and s[:1].isupper() and corrente:
            voci.append(corrente)
            corrente = s
        else:
            corrente = (corrente + " " + s).strip()
        chiusa = s.endswith((".", ")"))
    if corrente:
        voci.append(corrente)
    return [" ".join(v.split()) for v in voci]


def estrai_articoli(blocco, anno_cv=None):
    """Dalla sezione PAPERS: titolo, rivista, anno, DOI e autori di ogni articolo."""
    RIF = re.compile(r"(\b(19|20)\d{2}\b.*(\d+\s*[:–-]\s*\d+|\d{5,}|\(\d+\))|\((19|20)\d{2}\)|\bdoi\b|DOI|doi\.org)", re.I)
    parti = re.split(r"^\s*(\d{1,3})\.\s+", blocco, flags=re.M)
    voci = {}
    for i in range(1, len(parti), 2):
        n = int(parti[i])
        if n in voci:
            continue
        righe = [r.strip() for r in parti[i + 1].splitlines() if r.strip()]
        if not righe:
            continue
        # autori: la prima riga, più quelle che la proseguono (nomi separati da virgole)
        autori, k = [righe[0]], 1
        while k < len(righe):
            parole = [w for w in re.findall(r"[A-Za-zÀ-ÿ'’.-]+", righe[k]) if w not in ("and", "de", "di", "del", "van", "von")]
            maiusc = sum(1 for w in parole if w[:1].isupper()) / max(1, len(parole))
            if not autori[-1].endswith(".") and ((("," in righe[k]) and maiusc >= 0.6) or (len(parole) <= 3 and maiusc >= 0.9)):
                autori.append(righe[k]); k += 1
            else:
                break
        resto = righe[k:]
        # riferimento: la prima riga con anno e volume/pagine o un DOI
        j = next((x for x in range(1, len(resto)) if RIF.search(resto[x])), None)
        if j is None:
            titolo, j = [], 0
            while j < len(resto):
                titolo.append(resto[j]); j += 1
                if titolo[-1].endswith("."):
                    break
        else:
            titolo = resto[:j]
        rif = re.split(r"\s*Total Citations", " ".join(resto[j:]))[0]
        titolo = re.sub(r"(\w)- (\w)", r"\1-\2", " ".join(" ".join(titolo).split())).rstrip(".")
        m = re.search(r"\b(19|20)\d{2}\b", rif)
        rivista = rif[:m.start()] if m else rif
        rivista = re.split(r"https?://|DOI:?|doi:", rivista)[0]
        rivista = re.sub(r"[\s(]+\d*\s*\(?$", "", rivista).strip(" ;,.(") or None
        if not rivista and ". " in titolo and len(titolo.rsplit(". ", 1)[1]) < 60:
            titolo, rivista = titolo.rsplit(". ", 1)
        doi = re.search(r"10\.\d{4,9}/[^\s;,]+", rif)
        voci[n] = {
            "titolo": titolo,
            "rivista": rivista,
            "anno": int(m.group(0)) if m else anno_cv,
            "data": None,
            "doi": doi.group(0).rstrip(".") if doi else None,
            "citazioni": None,
            "url_scheda": None,
            "url_citazioni": None,
            "tipo": None if m else "in stampa",
            "autori": " ".join(" ".join(autori).split()).rstrip("."),
        }
    return [voci[k] for k in sorted(voci)]


def main():
    pdf = sorted(CARTELLA_CV.glob("*.pdf")) if CARTELLA_CV.exists() else []
    if not pdf:
        sys.exit("Nessun CV in cv/: niente da aggiornare.")
    if len(pdf) > 1:
        sys.exit("In cv/ deve esserci un solo PDF: " + ", ".join(p.name for p in pdf))
    pdf = pdf[0]

    testo, grezzo = testo_pdf(pdf)
    if re.search(r"Date of Birth|Place of Birth|Data di nascita|Luogo di nascita", grezzo, re.I):
        sys.exit("Il CV contiene data o luogo di nascita: tolga quelle righe prima di caricarlo, "
                 "perché il PDF viene pubblicato sul sito.")

    sez = dividi_sezioni(testo)
    for necessaria in ("PAPERS", "CONFERENCE PROCEEDINGS", "AWARDS"):
        if necessaria not in sez:
            sys.exit(f"Sezione '{necessaria}' non trovata: il CV ha cambiato formato?")

    # Comunicazioni a congresso per anno: le voci sono in ordine cronologico,
    # quindi una voce senza anno prende quello della voce precedente.
    per_anno, anno = {}, None
    for v in voci_numerate(sez["CONFERENCE PROCEEDINGS"]):
        m = re.search(r"\b(20[0-4]\d)\b", v[:600])
        if m:
            anno = int(m.group(1))
        if anno:
            per_anno[str(anno)] = per_anno.get(str(anno), 0) + 1

    # Città dei congressi in presenza, per la mappa (dizionario in data/luoghi.json)
    try:
        luoghi_noti = json.loads((RADICE / "data" / "luoghi.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        luoghi_noti = {}
    per_citta, online, senza_citta, ignote = {}, 0, 0, []
    for v in voci_numerate(sez["CONFERENCE PROCEEDINGS"]):
        # intestazione: nome del congresso, luogo e data, prima dell'elenco autori
        fine = v.find("Zoccali")
        testa = v[:fine] if fine > 0 else v[:260]
        if re.search(r"\b(on-?line|virtual|e-\s?conference)\b", testa, re.I):
            online += 1
            continue
        trovata = None
        for nome, info in luoghi_noti.items():
            for alias in info.get("alias", []):
                m = re.search(r"(?<![\w])" + re.escape(alias) + r"(?![\w])", testa)
                if m and (trovata is None or m.start() < trovata[1]):
                    trovata = (nome, m.start())
        if trovata:
            per_citta[trovata[0]] = per_citta.get(trovata[0], 0) + 1
        else:
            senza_citta += 1
            ignote.append(re.sub(r"\s+", " ", testa).strip()[:200])

    aggiornato = re.search(r"Updated (\w+ \d{4})", grezzo)
    anno_cv = int(aggiornato.group(1)[-4:]) if aggiornato else None
    elenco = estrai_articoli(sez["PAPERS"], anno_cv)
    art_per_anno = {}
    for a in elenco:
        if a["anno"]:
            art_per_anno[str(a["anno"])] = art_per_anno.get(str(a["anno"]), 0) + 1
    cit = re.search(r"Total Citations\s+(\d{2})/(\d{2})/(\d{4})\s+Scopus\s+(\d+)", grezzo)
    dati = {
        "cv_aggiornato": aggiornato.group(1) if aggiornato else None,
        "articoli_per_anno": dict(sorted(art_per_anno.items())),
        "citazioni_scopus": int(cit.group(4)) if cit else None,
        "citazioni_data": f"{cit.group(3)}-{cit.group(2)}-{cit.group(1)}" if cit else None,
        "articoli": len(voci_numerate(sez["PAPERS"])),
        "capitoli": len(voci_numerate(sez.get("BOOK CHAPTERS", ""))),
        "comunicazioni_totale": sum(per_anno.values()),
        "comunicazioni_per_anno": dict(sorted(per_anno.items())),
        "congressi_per_citta": dict(sorted(per_citta.items(), key=lambda x: -x[1])),
        "congressi_online": online,
        "congressi_senza_citta": senza_citta,
        "premi": elenco_puntato(sez["AWARDS"], "•"),
        "incarichi_editoriali": elenco_puntato(sez.get("EDITOR ACTIVITIES", ""), "-"),
        "organizzazione_congressi": paragrafi(sez.get("CONFERENCES ORGANIZATION", "")),
        "progetti": elenco_puntato(sez.get("NATIONAL RESEARCH PROJECT", "") + "\n"
                                   + sez.get("EUROPEAN UNION RESEARCH PROJECT", ""), "•"),
    }

    # Novità rispetto alla versione precedente
    try:
        prima = json.loads(FILE_DATI.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prima = {}
    nuove = []
    etichette = {"premi": "Premi", "incarichi_editoriali": "Incarichi editoriali",
                 "organizzazione_congressi": "Organizzazione di congressi", "progetti": "Progetti"}
    for chiave, etichetta in etichette.items():
        vecchie = set(prima.get(chiave, []))
        for voce in dati[chiave]:
            if prima and voce not in vecchie:
                nuove.append(f"- **{etichetta}:** {voce}")
    if prima:
        for chiave, etichetta in (("articoli", "Articoli"), ("comunicazioni_totale", "Comunicazioni a congresso")):
            if dati[chiave] != prima.get(chiave):
                nuove.append(f"- **{etichetta}:** da {prima.get(chiave)} a {dati[chiave]}")

    if prima and dati.get("congressi_senza_citta", 0) > (prima.get("congressi_senza_citta") or 0):
        nuove.append("- **Congressi in una città non ancora sulla mappa** (da aggiungere a "
                      "`data/luoghi.json`; finché manca, il punto non compare):\n"
                      + "\n".join(f"  - {t}" for t in ignote[:10]))

    FILE_DATI.parent.mkdir(parents=True, exist_ok=True)
    FILE_DATI.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # Finché Scopus/OpenAlex non hanno mai risposto, l'elenco pubblicazioni viene dal CV
    file_pub = RADICE / "data" / "pubblicazioni.json"
    try:
        pub = json.loads(file_pub.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pub = {"origine": "cv"}
    if pub.get("origine") == "cv" and elenco:
        elenco_ord = sorted(elenco, key=lambda a: (a["anno"] or 0), reverse=True)
        pub.update({
            "origine": "cv",
            "fonte": "Scopus",
            "aggiornato": dati["citazioni_data"] or pub.get("aggiornato"),
            "profilo_url": pub.get("profilo_url"),
            "documenti": len(elenco),
            "citazioni": dati["citazioni_scopus"] or pub.get("citazioni"),
            "h_index": pub.get("h_index"),
            "pubblicazioni": elenco_ord,
        })
        file_pub.write_text(json.dumps(pub, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    elif elenco and pub.get("pubblicazioni"):
        # Elenco da Scopus/OpenAlex: si completano soltanto gli autori troncati,
        # e solo quando il CV corrisponde con certezza (vedi scripts/autori.py).
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import autori
        cambiate = 0
        for p in pub["pubblicazioni"]:
            if (p.get("autori") or "").endswith("et al."):
                pieno = autori.completi(p["autori"], p.get("titolo"), elenco)
                if pieno:
                    p["autori"] = pieno
                    cambiate += 1
        if cambiate:
            file_pub.write_text(json.dumps(pub, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    CV_PUBBLICO.parent.mkdir(parents=True, exist_ok=True)
    if pdf.resolve() != CV_PUBBLICO.resolve():
        shutil.copyfile(pdf, CV_PUBBLICO)

    if nuove:
        NOVITA.write_text(
            "Il CV caricato contiene queste novità. I numeri e il grafico dei congressi sono già "
            "aggiornati sul sito; le voci qui sotto vanno aggiunte a mano nella pagina, se si vuole "
            "che compaiano nelle sezioni Premi, Incarichi o Progetti.\n\n" + "\n".join(nuove) + "\n",
            encoding="utf-8")
    elif NOVITA.exists():
        NOVITA.unlink()

    print(f"CV ({dati['cv_aggiornato']}): {dati['articoli']} articoli, {dati['capitoli']} capitoli, "
          f"{dati['comunicazioni_totale']} comunicazioni, {len(dati['premi'])} premi. "
          f"Novità: {len(nuove)}.")


if __name__ == "__main__":
    main()
