"""Elenchi completi degli autori, presi dal CV solo quando si è sicuri che siano giusti.

Scopus, dalla pagina autore, dà al massimo i primi cinque autori («et al.»).
Il CV li ha tutti, ma la lettura automatica del PDF a volte sbaglia voce.
Qui un elenco del CV si usa solo se contiene, nello stesso ordine, tutti i cognomi
che Scopus riporta e se il titolo corrisponde; altrimenti resta quello di Scopus.
"""
import difflib
import re
import unicodedata


def semplice(t):
    t = unicodedata.normalize("NFKD", t or "")
    return re.sub(r"[^a-z0-9]", "", t.encode("ascii", "ignore").decode().lower())


def cognomi_scopus(autori):
    """'G. Rinaldi, M. Zoccali, P.Q. Tranchida et al.' -> ['rinaldi', 'zoccali', 'tranchida']"""
    testo = re.sub(r"\s*et al\.?\s*$", "", autori or "")
    out = []
    for nome in testo.split(","):
        parole = [w for w in nome.strip().split() if not re.fullmatch(r"(?:[A-Z][a-z]?\.-?)+", w)]
        if parole:
            out.append(semplice(" ".join(parole)))
    return out


def stesso_titolo(a, b):
    a, b = semplice(a), semplice(b)
    if not a or not b:
        return False
    if a[:60] in b or b[-60:] in a:
        return True
    return difflib.SequenceMatcher(None, a[:150], b[:150]).ratio() > 0.9


def _nomi_propri(elenco_cv):
    """Nomi di battesimo del CV: compaiono in testa molto più spesso che in coda."""
    primi, ultimi = {}, {}
    for v in elenco_cv:
        for n in (v.get("autori") or "").split(","):
            parole = n.split()
            if len(parole) >= 2 and not parole[0].endswith("."):
                primi[parole[0].lower()] = primi.get(parole[0].lower(), 0) + 1
                ultimi[parole[-1].lower()] = ultimi.get(parole[-1].lower(), 0) + 1
    return {k for k, c in primi.items() if c >= 2 and c >= 3 * ultimi.get(k, 0)}


def _sistema(autori_cv, cognomi, propri):
    """Virgole mancanti e nomi scritti «Cognome Nome»."""
    pezzi, girati = [], set()
    for p in (x.strip() for x in autori_cv.split(",")):
        if not p:
            continue
        parole = p.split()
        # «Luigi Mondello Mariosimone Zoccali»: due persone senza virgola
        if len(parole) == 4 and parole[1].lower() in cognomi and parole[3].lower() in cognomi:
            pezzi += [" ".join(parole[:2]), " ".join(parole[2:])]
            continue
        # «Arena Katia» -> «Katia Arena»
        if len(parole) == 2 and semplice(parole[0]) in cognomi and semplice(parole[1]) not in cognomi:
            p = f"{parole[1]} {parole[0]}"
            girati.add(len(pezzi))
        pezzi.append(p)
    if girati:  # l'elenco usa «Cognome Nome»: si girano anche gli altri
        for i, p in enumerate(pezzi):
            parole = p.split()
            if (i not in girati and len(parole) == 2 and parole[0].lower() not in propri
                    and semplice(parole[0]) not in cognomi and not parole[0].endswith(".")):
                pezzi[i] = f"{parole[1]} {parole[0]}"
    return ", ".join(pezzi)


PARTICELLE = {"de", "da", "di", "del", "della", "dos", "das", "van", "von", "der", "la", "le"}


def iniziali(nome):
    """'Peter Quinto' -> 'P.Q.'; 'Hans-Gerd' -> 'H.-G.'; 'Tania M. G.' -> 'T.M.G.'"""
    out = ""
    for w in nome.split():
        if re.fullmatch(r"(?:[A-Z]\.)+", w):
            out += w
            continue
        out += "-".join(x[0].upper() + "." for x in w.split("-") if x)
    return out


def abbrevia(nomi_cv, scopus):
    """Scrive i nomi del CV come Scopus: iniziali e cognome.

    Per i cognomi che Scopus riporta usa la sua forma; gli altri si abbreviano qui."""
    forme = {}
    for f in re.sub(r"\s*et al\.?\s*$", "", scopus).split(","):
        f = f.strip()
        if f:
            forme[cognomi_scopus(f)[0]] = f
    out = []
    for n in (x.strip() for x in nomi_cv.split(",")):
        chiave = semplice(n)
        forma = next((v for k, v in forme.items()
                      if chiave.endswith(k) and v[:1].upper() == n[:1].upper()), None)
        if forma:
            out.append(forma)
            continue
        parole = n.split()
        i = len(parole) - 1
        while i > 1 and parole[i - 1].lower() in PARTICELLE:
            i -= 1
        out.append(f"{iniziali(' '.join(parole[:i]))} {' '.join(parole[i:])}".strip())
    return ", ".join(out)


def completi(autori_scopus, titolo, elenco_cv):
    """Elenco completo dal CV se affidabile, altrimenti None."""
    cognomi = cognomi_scopus(autori_scopus)
    if not cognomi:
        return None
    for voce in elenco_cv:
        if not voce.get("autori") or not stesso_titolo(titolo, voce.get("titolo")):
            continue
        cand = _sistema(voce["autori"], set(cognomi), _nomi_propri(elenco_cv))
        nomi = [semplice(x) for x in cand.split(",")]
        if not nomi or not nomi[0].endswith(cognomi[0]):
            continue
        # ogni cognome di Scopus deve chiudere un nome del CV, nello stesso ordine
        i = 0
        for c in cognomi:
            while i < len(nomi) and not nomi[i].endswith(c):
                i += 1
            if i == len(nomi):
                break
            i += 1
        else:
            if all(len(x.split()) >= 2 for x in cand.split(",")) and len(nomi) >= len(cognomi):
                return abbrevia(cand, autori_scopus)
    return None
