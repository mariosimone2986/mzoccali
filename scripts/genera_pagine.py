#!/usr/bin/env python3
"""Pagine generate dai dati, e ritocchi per i motori di ricerca.

Uso:
  python scripts/genera_pagine.py
      crea pubblicazioni.html e en/pubblicazioni.html da data/pubblicazioni.json
      (elenco completo scritto nella pagina, così Google lo legge tutto).

  python scripts/genera_pagine.py --sito _site --url https://nomecognome.it
      sui file pronti per la pubblicazione: indirizzi assoluti (canonical,
      hreflang, og:url, og:image, dati strutturati), sitemap.xml e robots.txt.

Solo libreria standard.
"""
import argparse
import datetime
import html
import json
import pathlib
import re
import sys

RADICE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
FONT = "".join(
    f"@font-face{{font-family:'Manrope';font-weight:{w};font-display:swap;"
    f"src:url({{pre}}assets/fonts/manrope-latin-{w}-normal.woff2) format('woff2')}}"
    for w in (400, 500, 700, 800)
)

TESTI = {
    "it": {
        "titolo": "Pubblicazioni · Mariosimone Zoccali",
        "descr": "Elenco completo delle pubblicazioni scientifiche di Mariosimone Zoccali, "
                 "Professore Associato di Chimica Analitica all'Università di Messina: "
                 "cromatografia multidimensionale, GC×GC, LC–GC, SFC e spettrometria di massa.",
        "h1": "Pubblicazioni", "torna": "← Torna al sito", "lingua": ("EN", "en/pubblicazioni.html"),
        "cerca": "Cerca per titolo, autore o rivista", "anno": "Anno", "tema": "Tema", "rivista": "Rivista",
        "tutti": "Tutti", "tutte": "Tutte", "solo_oa": "Solo Open Access",
        "art": "pubblicazioni", "cit": "citazioni", "dati": "Dati {f} al {d}.",
        "mostrati": "{n} su {t} pubblicazioni", "in_stampa": "in stampa", "capitolo": "capitolo di libro",
        "c1": "1 citazione", "cn": "{n} citazioni", "base": "", "home": "index.html",
        "nessuna": "Nessuna pubblicazione corrisponde alla ricerca.",
    },
    "en": {
        "titolo": "Publications · Mariosimone Zoccali",
        "descr": "Full list of scientific publications by Mariosimone Zoccali, Associate Professor "
                 "of Analytical Chemistry at the University of Messina: multidimensional "
                 "chromatography, GC×GC, LC–GC, SFC and mass spectrometry.",
        "h1": "Publications", "torna": "← Back to the site", "lingua": ("IT", "../pubblicazioni.html"),
        "cerca": "Search by title, author or journal", "anno": "Year", "tema": "Topic", "rivista": "Journal",
        "tutti": "All", "tutte": "All", "solo_oa": "Open Access only",
        "art": "publications", "cit": "citations", "dati": "{f} data as of {d}.",
        "mostrati": "{n} of {t} publications", "in_stampa": "in press", "capitolo": "book chapter",
        "c1": "1 citation", "cn": "{n} citations", "base": "../", "home": "index.html",
        "nessuna": "No publication matches your search.",
    },
}


def esc(x):
    return html.escape(str(x), quote=True)


def numero(n, lingua):
    s = f"{int(n):,}"
    return s.replace(",", ".") if lingua == "it" else s


def carica_temi():
    try:
        return json.loads((RADICE / "data" / "temi.json").read_text(encoding="utf-8"))["temi"]
    except (OSError, ValueError, KeyError):
        return []


def temi_di(p, temi):
    titolo = (p.get("titolo") or "").lower()
    return [x for x in temi if re.search(x["schema"], titolo)]


def pagina_pubblicazioni(dati, lingua):
    t = TESTI[lingua]
    temi = carica_temi()
    pre = t["base"]
    pubs = [p for p in dati.get("pubblicazioni", []) if p.get("titolo")]
    pubs.sort(key=lambda p: ((p.get("anno") or 0), p.get("data") or ""), reverse=True)
    anni = sorted({p["anno"] for p in pubs if p.get("anno")}, reverse=True)
    riviste = sorted({p["rivista"] for p in pubs if p.get("rivista")}, key=str.lower)
    ci_sono_oa = any(p.get("open_access") for p in pubs)

    riepilogo = []
    if dati.get("documenti"):
        riepilogo.append(f'{numero(dati["documenti"], lingua)} {t["art"]}')
    if dati.get("citazioni"):
        riepilogo.append(f'{numero(dati["citazioni"], lingua)} {t["cit"]}')
    if dati.get("h_index"):
        riepilogo.append(f'h-index {dati["h_index"]}')
    if dati.get("aggiornato"):
        d = str(dati["aggiornato"])[:10]
        try:
            g = datetime.date.fromisoformat(d)
            mesi = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            d = f"{g.day:02d}/{g.month:02d}/{g.year}" if lingua == "it" else f"{g.day} {mesi[g.month - 1]} {g.year}"
        except ValueError:
            pass
        riepilogo.append(t["dati"].format(f=dati.get("fonte", ""), d=d))

    gruppi, articoli_ld = [], []
    for anno in anni + [None]:
        voci = [p for p in pubs if (p.get("anno") or None) == anno]
        if not voci:
            continue
        righe = []
        for p in voci:
            autori = esc(p.get("autori") or "")
            autori = re.sub(r"(Mariosimone Zoccali|M\. Zoccali|Zoccali M\.?)", r"<b>\1</b>", autori)
            titolo = esc(p["titolo"])
            if p.get("doi"):
                titolo = f'<a href="https://doi.org/{esc(p["doi"])}">{titolo}</a>'
            extra = []
            etichetta = {"in stampa": t["in_stampa"], "online first": "online first",
                         "review": "review", "capitolo": t["capitolo"]}.get(p.get("tipo"))
            if etichetta:
                extra.append(f'<span class="et">{etichetta}</span>')
            if p.get("open_access"):
                oa = p.get("url_oa") or (f'https://doi.org/{p["doi"]}' if p.get("doi") else "")
                extra.append(f'<a class="oa" href="{esc(oa)}">Open Access</a>' if oa else '<span class="oa">Open Access</span>')
            cit = ""
            if isinstance(p.get("citazioni"), int):
                c = t["c1"] if p["citazioni"] == 1 else t["cn"].format(n=numero(p["citazioni"], lingua))
                cit = f'<a class="cit" href="{esc(p["url_citazioni"])}">{c}</a>' if p.get("url_citazioni") else f'<span class="cit">{c}</span>'
            suoi = temi_di(p, temi)
            testo = " ".join(str(x or "") for x in (p["titolo"], p.get("autori"), p.get("rivista"), p.get("anno"), p.get("doi"))).lower()
            chip = "".join(f'<button type="button" class="tema" data-tema="{x["id"]}">{esc(x[lingua])}</button>' for x in suoi)
            righe.append(
                f'<li data-anno="{esc(p.get("anno") or "")}" data-rivista="{esc(p.get("rivista") or "")}" '
                f'data-oa="{1 if p.get("open_access") else 0}" data-temi="{" ".join(x["id"] for x in suoi)}" data-testo="{esc(testo)}">'
                f'<p class="t">{titolo} {" ".join(extra)}</p>'
                + (f'<p class="a">{autori}</p>' if autori else "")
                + f'<p class="r"><i>{esc(p.get("riferimento") or p.get("rivista") or "")}</i>{", " + esc(p["anno"]) if p.get("anno") else ""}'
                + (f' · <span class="doi">DOI {esc(p["doi"])}</span>' if p.get("doi") else "")
                + f'{" · " + cit if cit else ""}</p>'
                + (f'<p class="temi">{chip}</p>' if chip else "") + '</li>'
            )
            art = {"@type": "ScholarlyArticle", "headline": p["titolo"][:110], "name": p["titolo"],
                   "author": {"@id": "#persona"}}
            if p.get("anno"):
                art["datePublished"] = str(p["anno"])
            if p.get("rivista"):
                art["isPartOf"] = {"@type": "Periodical", "name": p["rivista"]}
            if p.get("doi"):
                art["sameAs"] = f'https://doi.org/{p["doi"]}'
            articoli_ld.append(art)
        intest = esc(anno) if anno else t["in_stampa"]
        gruppi.append(f'<section class="anno" data-gruppo><h2>{intest}</h2><ol>{"".join(righe)}</ol></section>')

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": "#pagina", "name": t["titolo"], "description": t["descr"],
         "inLanguage": lingua, "about": {"@id": "#persona"}},
        {"@type": "Person", "@id": "#persona", "name": "Mariosimone Zoccali",
         "sameAs": ["https://orcid.org/0000-0002-7469-7408",
                    "https://www.scopus.com/authid/detail.uri?authorId=54975058100"]},
        *articoli_ld]}

    conta = {x["id"]: sum(1 for p in pubs if x in temi_di(p, temi)) for x in temi}
    opzioni_temi = "".join(f'<option value="{x["id"]}">{esc(x[lingua])} ({conta[x["id"]]})</option>'
                           for x in sorted(temi, key=lambda x: -conta[x["id"]]) if conta[x["id"]])
    opzioni_anni = "".join(f'<option value="{a}">{a}</option>' for a in anni)
    opzioni_riv = "".join(f'<option value="{esc(r)}">{esc(r)}</option>' for r in riviste)
    filtro_oa = (f'<label class="chk"><input type="checkbox" id="f-oa"> {t["solo_oa"]}</label>' if ci_sono_oa else "")
    altra = "it" if lingua == "en" else "en"
    return f'''<!DOCTYPE html>
<html lang="{lingua}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["titolo"]}</title>
<meta name="description" content="{esc(t["descr"])}">
<link rel="alternate" hreflang="{lingua}" href="pubblicazioni.html">
<link rel="alternate" hreflang="{altra}" href="{t["lingua"][1]}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t["titolo"]}">
<meta property="og:description" content="{esc(t["descr"])}">
<meta property="og:image" content="{pre}assets/anteprima.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{pre}assets/icona.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}assets/icona-180.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{FONT.replace("{pre}", pre)}
*{{box-sizing:border-box}}
body{{margin:0;background:#fdfdfd;color:#111;font:17px/1.55 'Manrope',system-ui,sans-serif}}
a{{color:#111}}a:hover{{color:#c2410c}}
.w{{max-width:1040px;margin:0 auto;padding:22px 24px 80px}}
nav{{display:flex;flex-wrap:wrap;gap:10px 24px;align-items:center;justify-content:space-between}}
nav .logo{{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:19px;text-decoration:none}}
nav div{{display:flex;gap:18px;font-size:15px}}nav div a{{color:#555;text-decoration:none}}
h1{{font-size:48px;line-height:1.05;font-weight:800;margin:40px 0 10px}}
.rie{{color:#555;margin:0 0 28px}}
form{{display:flex;flex-wrap:wrap;gap:12px 16px;align-items:end;padding:20px;background:#efefef;border-radius:20px;margin:0 0 12px}}
form label{{display:flex;flex-direction:column;gap:4px;font-size:14px;font-weight:700}}
form .q{{flex:2 1 280px}}form .s{{flex:1 1 150px}}
input[type=search],select{{font:inherit;font-size:16px;padding:10px 12px;border:1.5px solid #111;border-radius:12px;background:#fdfdfd;color:#111;min-height:44px;width:100%}}
.chk{{flex-direction:row!important;align-items:center;gap:8px!important;min-height:44px}}
.chk input{{width:20px;height:20px;accent-color:#c2410c}}
#conteggio{{font-size:14px;color:#555;margin:0 0 8px}}
.anno h2{{font-size:28px;margin:36px 0 6px;color:#c2410c}}
ol{{list-style:none;margin:0;padding:0;border-top:1px solid #ddd}}
li{{padding:16px 0;border-bottom:1px solid #ddd}}
li p{{margin:0}}.t{{font-weight:700}}.t a{{text-decoration:none}}.a{{font-size:15px;color:#444;margin-top:4px!important}}
.r{{font-size:14px;color:#555;margin-top:4px!important}}
.oa{{display:inline-block;margin-left:6px;padding:1px 8px;border-radius:999px;background:#e7f2dc;color:#2f5d0a;font-size:12px;font-weight:700;text-decoration:none}}
.et{{display:inline-block;margin-left:6px;padding:1px 8px;border-radius:999px;background:#fde7dc;color:#a1350a;font-size:12px;font-weight:700}}
.cit{{color:#c2410c;font-weight:700}}
.temi{{margin-top:8px!important;display:flex;flex-wrap:wrap;gap:6px}}
.tema{{font:inherit;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;border:1px solid #ccc;background:transparent;color:#444;cursor:pointer;min-height:28px}}
.tema:hover,.tema[aria-pressed="true"]{{border-color:#c2410c;color:#c2410c}}
#vuoto{{display:none;padding:24px 0;color:#555}}
a:focus-visible,input:focus-visible,select:focus-visible{{outline:2px solid #c2410c;outline-offset:2px}}
@media (max-width:560px){{h1{{font-size:36px}}}}
@media (prefers-color-scheme:dark){{
body{{background:#141414;color:#ededed}}a{{color:#ededed}}a:hover{{color:#ff8a57}}
nav div a,.rie,#conteggio,.r,#vuoto{{color:#b8b8b8}}.a{{color:#c8c8c8}}
form{{background:#222}}.tema{{border-color:#444;color:#c8c8c8}}.tema:hover{{border-color:#ff8a57;color:#ff8a57}}input[type=search],select{{background:#141414;color:#ededed;border-color:#ededed}}
.anno h2,.cit{{color:#ff8a57}}ol,li{{border-color:#333}}.et{{background:#4a2412;color:#ffb38f}}
}}
</style>
</head>
<body>
<div class="w">
<nav><a class="logo" href="{t["home"]}"><img src="{pre}assets/icona.svg" alt="" width="26" height="26">mz.</a><div><a href="{t["home"]}">{t["torna"]}</a><a href="{t["lingua"][1]}" lang="{altra}"><b>{t["lingua"][0]}</b></a></div></nav>
<h1>{t["h1"]}</h1>
<p class="rie">{" · ".join(esc(x) for x in riepilogo)}</p>
<form id="filtri" role="search" onsubmit="return false">
<label class="q">{t["cerca"]}<input type="search" id="f-testo" autocomplete="off"></label>
<label class="s">{t["tema"]}<select id="f-tema"><option value="">{t["tutti"]}</option>{opzioni_temi}</select></label>
<label class="s">{t["anno"]}<select id="f-anno"><option value="">{t["tutti"]}</option>{opzioni_anni}</select></label>
<label class="s">{t["rivista"]}<select id="f-rivista"><option value="">{t["tutte"]}</option>{opzioni_riv}</select></label>
{filtro_oa}
</form>
<p id="conteggio" aria-live="polite" data-modello="{esc(t["mostrati"])}">{t["mostrati"].format(n=len(pubs), t=len(pubs))}</p>
<p id="vuoto">{t["nessuna"]}</p>
{"".join(gruppi)}
</div>
<script src="{pre}assets/pubblicazioni.js" defer></script>
</body>
</html>
'''


def numeri_in_pagina(dati):
    """Aggiorna i numeri scritti nella home (li vede anche chi non esegue JavaScript, e Google)."""
    for file, lingua in ((RADICE / "index.html", "it"), (RADICE / "en" / "index.html", "en")):
        if not file.exists():
            continue
        s = file.read_text(encoding="utf-8")
        valori = {"stat-pub": dati.get("documenti"), "stat-cit": dati.get("citazioni"), "stat-h": dati.get("h_index")}
        for ident, v in valori.items():
            if isinstance(v, int):
                s = re.sub(rf'(id="{ident}"[^>]*>)[^<]*', lambda m: m.group(1) + numero(v, lingua), s, count=1)
        parti = []
        if isinstance(dati.get("documenti"), int):
            parti.append(f'{numero(dati["documenti"], lingua)} {"pubblicazioni" if lingua == "it" else "publications"}')
        if isinstance(dati.get("citazioni"), int):
            parti.append(f'{numero(dati["citazioni"], lingua)} {"citazioni" if lingua == "it" else "citations"}')
        if isinstance(dati.get("h_index"), int):
            parti.append(f'h-index {dati["h_index"]}')
        if parti:
            s = re.sub(r'(id="pub-titolo"[^>]*>)[^<]*', lambda m: m.group(1) + esc(", ".join(parti) + "."), s, count=1)
        file.write_text(s, encoding="utf-8")


def finale(pagina):
    """Tema scelto dal visitatore (vedi scripts/tema.py)."""
    import tema
    return tema.doppio(pagina).replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + tema.SCRIPT_TESTA, 1)


def genera():
    dati = json.loads((RADICE / "data" / "pubblicazioni.json").read_text(encoding="utf-8"))
    (RADICE / "pubblicazioni.html").write_text(finale(pagina_pubblicazioni(dati, "it")), encoding="utf-8")
    (RADICE / "en").mkdir(exist_ok=True)
    (RADICE / "en" / "pubblicazioni.html").write_text(finale(pagina_pubblicazioni(dati, "en")), encoding="utf-8")
    import pagina_relatore
    (RADICE / "relatore.html").write_text(finale(pagina_relatore.pagina("it", FONT)), encoding="utf-8")
    (RADICE / "en" / "relatore.html").write_text(finale(pagina_relatore.pagina("en", FONT)), encoding="utf-8")
    numeri_in_pagina(dati)
    print(f"Pagine pubblicazioni: {len(dati.get('pubblicazioni', []))} voci.")


def indirizzi_assoluti(sito, url):
    from urllib.parse import urljoin
    sito = pathlib.Path(sito)
    base = url.rstrip("/") + "/"
    pagine = sorted(p for p in sito.rglob("*.html"))
    oggi = datetime.date.today().isoformat()
    voci = []
    for p in pagine:
        rel = p.relative_to(sito).as_posix()
        if rel.startswith(("assets/", "data/")):
            continue
        indirizzo = urljoin(base, rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        s = p.read_text(encoding="utf-8")
        completo = lambda v: v if re.match(r"^(https?:|mailto:|data:)", v) else urljoin(indirizzo, v)

        # hreflang e immagine di anteprima con indirizzi completi
        s = re.sub(r'(<link rel="alternate" hreflang="[a-z-]+" href=")([^"]*)"',
                   lambda m: m.group(1) + completo(m.group(2)) + '"', s)
        s = re.sub(r'(<meta property="og:image" content=")([^"]*)"',
                   lambda m: m.group(1) + completo(m.group(2)) + '"', s)
        # dati strutturati: la persona ha un solo identificativo per tutto il sito
        s = re.sub(r'"@id":\s*"#persona"', f'"@id":"{base}#persona"', s)
        s = re.sub(r'"@id":\s*"#pagina"', f'"@id":"{indirizzo}#pagina"', s)
        s = re.sub(r'"(url|image)":"([^"]*)"', lambda m: f'"{m.group(1)}":"{completo(m.group(2))}"', s)
        s = re.sub(r'"sameAs":"([^"]*)"', lambda m: f'"sameAs":"{completo(m.group(1))}"', s)
        if 'rel="canonical"' not in s:
            s = s.replace("</title>", f'</title>\n<link rel="canonical" href="{indirizzo}">\n'
                          f'<meta property="og:url" content="{indirizzo}">', 1)
        p.write_text(s, encoding="utf-8")
        if 'name="robots" content="noindex' not in s:
            voci.append(f"<url><loc>{indirizzo}</loc><lastmod>{oggi}</lastmod></url>")

    (sito / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(voci) + "\n</urlset>\n",
        encoding="utf-8")
    (sito / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8")
    print(f"Indirizzi completi su {len(pagine)} pagine; sitemap con {len(voci)} voci.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sito")
    ap.add_argument("--url")
    a = ap.parse_args()
    if a.sito:
        if a.url:
            indirizzi_assoluti(a.sito, a.url)
        else:
            print("Nessun indirizzo del sito (variabile SITO_URL): canonical e sitemap saltati.")
    else:
        genera()
