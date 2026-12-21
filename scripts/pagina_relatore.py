"""Pagina «Per chi organizza»: biografie brevi da copiare, foto, temi per un intervento.

I testi sono qui sotto: li modifichi liberamente. La pagina si rigenera con
  python scripts/genera_pagine.py
"""
import html

BIO = {
    "it": {
        "breve": (
            "Mariosimone Zoccali è Professore Associato di Chimica Analitica all'Università di Messina. "
            "Sviluppa metodi di cromatografia multidimensionale (GC×GC, LC–GC, SFE–SFC) accoppiata alla "
            "spettrometria di massa per l'analisi di campioni complessi, soprattutto alimenti. "
            "È autore di oltre 90 pubblicazioni e ha ricevuto il John B. Phillips Award 2022."
        ),
        "lunga": (
            "Mariosimone Zoccali è Professore Associato di Chimica Analitica al Dipartimento MIFT dell'Università "
            "di Messina. Si è laureato in Chimica e Tecnologia Farmaceutiche e ha conseguito il dottorato in Chimica "
            "e Sicurezza degli Alimenti a Messina, con una tesi sui metodi di separazione multidimensionale per "
            "l'analisi degli alimenti; ha poi lavorato come specialista GC-MS in Chromaleont. La sua ricerca riguarda "
            "la gascromatografia bidimensionale completa (GC×GC) con modulatori a flusso e criogenici, l'accoppiamento "
            "LC–GC, l'estrazione e la cromatografia con fluidi supercritici, la Low Pressure GC-MS e l'enantioselettività, "
            "applicate a contaminanti (pesticidi, oli minerali, ftalati, IPA), composti bioattivi e oli essenziali, con "
            "attenzione a metodi più sostenibili. È autore di oltre 90 pubblicazioni e di un brevetto. Tra i "
            "riconoscimenti: John B. Phillips Award 2022, Premio Giovane Ricercatore della Divisione di Chimica "
            "Analitica SCI 2021 e The Analytical Scientist Innovation Award 2015. Coordina il WG3 dello Study Group "
            "Sample Preparation della EuChemS-DAC ed è nei comitati editoriali di Advances in Sample Preparation, "
            "Separation Science Plus, Discover Chemistry e Discover Analytical Chemistry."
        ),
    },
    "en": {
        "breve": (
            "Mariosimone Zoccali is Associate Professor of Analytical Chemistry at the University of Messina, Italy. "
            "He develops multidimensional chromatography methods (GC×GC, LC–GC, SFE–SFC) coupled with mass "
            "spectrometry for the analysis of complex samples, especially food. He has authored more than 90 "
            "publications and received the 2022 John B. Phillips Award."
        ),
        "lunga": (
            "Mariosimone Zoccali is Associate Professor of Analytical Chemistry at the MIFT Department of the "
            "University of Messina, Italy. He graduated in Pharmaceutical Chemistry and Technology and earned his PhD "
            "in Food Chemistry and Safety in Messina, with a thesis on multidimensional separation methods for food "
            "analysis; he then worked as a GC-MS specialist at Chromaleont. His research covers comprehensive "
            "two-dimensional gas chromatography (GC×GC) with flow and cryogenic modulators, LC–GC coupling, "
            "supercritical fluid extraction and chromatography, Low Pressure GC-MS and enantioselective separations, "
            "applied to contaminants (pesticides, mineral oils, phthalates, PAHs), bioactive compounds and essential "
            "oils, with a focus on more sustainable methods. He has authored more than 90 publications and one "
            "patent. His awards include the 2022 John B. Phillips Award, the 2021 Young Researcher Award of the "
            "Analytical Chemistry Division of the Italian Chemical Society and a 2015 The Analytical Scientist "
            "Innovation Award. He leads WG3 of the EuChemS-DAC Sample Preparation Study Group and serves on the "
            "editorial boards of Advances in Sample Preparation, Separation Science Plus, Discover Chemistry and "
            "Discover Analytical Chemistry."
        ),
    },
}

TEMI = {
    "it": [
        "GC×GC in pratica: scegliere il modulatore, ottimizzare, risolvere i problemi",
        "Low Pressure GC-MS e GC rapida per il controllo dei residui di pesticidi",
        "Oli minerali (MOSH/MOAH) negli alimenti: LC–GC e GC×GC",
        "Fluidi supercritici dall'estrazione alla separazione: SFE–SFC–MS",
        "Preparazione del campione semplificata e chimica analitica più verde",
    ],
    "en": [
        "GC×GC in practice: choosing the modulator, optimisation, troubleshooting",
        "Low Pressure GC-MS and fast GC for pesticide residue control",
        "Mineral oils (MOSH/MOAH) in food: LC–GC and GC×GC",
        "Supercritical fluids from extraction to separation: SFE–SFC–MS",
        "Simplified sample preparation and greener analytical chemistry",
    ],
}

T = {
    "it": {
        "titolo": "Per chi organizza · Mariosimone Zoccali",
        "descr": "Biografia breve, foto e temi per un intervento di Mariosimone Zoccali, "
                 "Professore Associato di Chimica Analitica all'Università di Messina.",
        "h1": "Per chi organizza",
        "intro": "Testi e foto pronti per programmi, presentazioni e comunicati. Per invitarmi a un congresso, "
                 "un seminario o un corso, mi scriva.",
        "breve": "Biografia breve", "lunga": "Biografia estesa", "parole": "parole",
        "copia": "Copia", "copiato": "Copiato", "foto": "Foto",
        "foto_testo": "Ritratto a colori, JPEG. Libero per programmi e materiali del congresso, citando il nome.",
        "scarica": "Scarica la foto", "temi": "Temi per un intervento",
        "scrivi": "Scrivimi", "oggetto": "Invito a un intervento",
        "torna": "← Torna al sito", "lingua": ("EN", "en/relatore.html"), "home": "index.html", "pre": "",
    },
    "en": {
        "titolo": "For organisers · Mariosimone Zoccali",
        "descr": "Short biography, photo and talk topics of Mariosimone Zoccali, Associate Professor of "
                 "Analytical Chemistry at the University of Messina.",
        "h1": "For organisers",
        "intro": "Texts and a photo ready for programmes, introductions and press releases. To invite me to a "
                 "conference, a seminar or a course, write to me.",
        "breve": "Short biography", "lunga": "Extended biography", "parole": "words",
        "copia": "Copy", "copiato": "Copied", "foto": "Photo",
        "foto_testo": "Colour portrait, JPEG. Free to use in conference programmes and materials, with credit.",
        "scarica": "Download the photo", "temi": "Talk topics",
        "scrivi": "Write to me", "oggetto": "Invitation to speak",
        "torna": "← Back to the site", "lingua": ("IT", "../relatore.html"), "home": "index.html", "pre": "../",
    },
}


def pagina(lingua, font):
    t, b = T[lingua], BIO[lingua]
    pre = t["pre"]
    altra = "en" if lingua == "it" else "it"
    e = lambda x: html.escape(x, quote=True)
    blocco = lambda chiave, testo: (
        f'<section class="bio"><div class="testa"><h2>{t[chiave]}</h2>'
        f'<span class="n">{len(testo.split())} {t["parole"]}</span>'
        f'<button type="button" class="copia" data-per="b-{chiave}" data-fatto="{t["copiato"]}">{t["copia"]}</button></div>'
        f'<p id="b-{chiave}">{e(testo)}</p></section>')
    temi = "".join(f"<li>{e(x)}</li>" for x in TEMI[lingua])
    return f'''<!DOCTYPE html>
<html lang="{lingua}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t["titolo"]}</title>
<meta name="description" content="{e(t["descr"])}">
<link rel="alternate" hreflang="{lingua}" href="relatore.html">
<link rel="alternate" hreflang="{altra}" href="{t["lingua"][1]}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{t["titolo"]}">
<meta property="og:description" content="{e(t["descr"])}">
<meta property="og:image" content="{pre}assets/anteprima.jpg">
<link rel="icon" href="{pre}assets/icona.svg" type="image/svg+xml">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"ProfilePage","@id":"#pagina","inLanguage":"{lingua}","mainEntity":{{"@type":"Person","@id":"#persona","name":"Mariosimone Zoccali","description":"{e(b["breve"])}","image":"{pre}assets/ritratto.jpg"}}}}</script>
<style>
{font.replace("{pre}", pre)}
*{{box-sizing:border-box}}
body{{margin:0;background:#fdfdfd;color:#111;font:17px/1.6 'Manrope',system-ui,sans-serif}}
a{{color:#111}}a:hover{{color:#c2410c}}
.w{{max-width:1040px;margin:0 auto;padding:22px 24px 80px}}
nav{{display:flex;flex-wrap:wrap;gap:10px 24px;align-items:center;justify-content:space-between}}
nav .logo{{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:19px;text-decoration:none}}
nav div{{display:flex;gap:18px;font-size:15px}}nav div a{{color:#555;text-decoration:none}}
h1{{font-size:48px;line-height:1.05;font-weight:800;margin:40px 0 10px}}
.intro{{color:#444;max-width:640px;margin:0 0 32px}}
.griglia{{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:24px;align-items:start}}
.bio{{background:#efefef;border-radius:20px;padding:24px 28px;margin:0 0 16px}}
.testa{{display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
h2{{font-size:20px;margin:0;font-weight:800}}
.n{{font-size:13px;color:#666;flex:1}}
.copia{{font:inherit;font-size:14px;font-weight:700;padding:8px 16px;min-height:40px;border-radius:999px;border:1.5px solid #111;background:transparent;color:#111;cursor:pointer}}
.copia:hover{{border-color:#c2410c;color:#c2410c}}
.bio p{{margin:12px 0 0}}
.foto{{background:#efefef;border-radius:20px;padding:16px}}
.foto img{{display:block;width:100%;height:auto;border-radius:12px}}
.foto p{{font-size:14px;color:#555;margin:12px 4px 12px}}
.btn{{display:inline-block;padding:10px 18px;border-radius:999px;background:#111;color:#fff;text-decoration:none;font-weight:700;font-size:15px}}
.btn:hover{{background:#c2410c;color:#fff}}
.temi{{margin:24px 0 0;padding:24px 28px;border:1.5px solid #ddd;border-radius:20px}}
.temi ol{{margin:12px 0 20px;padding-left:22px}}.temi li{{margin:6px 0}}
a:focus-visible,button:focus-visible{{outline:2px solid #c2410c;outline-offset:2px}}
@media (max-width:760px){{.griglia{{grid-template-columns:minmax(0,1fr)}}h1{{font-size:36px}}}}
@media (prefers-color-scheme:dark){{
body{{background:#141414;color:#ededed}}a{{color:#ededed}}nav div a,.intro,.n,.foto p{{color:#b8b8b8}}
.bio,.foto{{background:#222}}.copia{{color:#ededed;border-color:#ededed}}.temi{{border-color:#333}}
.btn{{background:#ededed;color:#111}}
}}
</style>
</head>
<body>
<div class="w">
<nav><a class="logo" href="{t["home"]}"><img src="{pre}assets/icona.svg" alt="" width="26" height="26">mz.</a><div><a href="{t["home"]}">{t["torna"]}</a><a href="{t["lingua"][1]}" lang="{altra}"><b>{t["lingua"][0]}</b></a></div></nav>
<h1>{t["h1"]}</h1>
<p class="intro">{t["intro"]}</p>
<div class="griglia">
<div>{blocco("breve", b["breve"])}{blocco("lunga", b["lunga"])}</div>
<aside class="foto"><img src="{pre}assets/ritratto.jpg" alt="Mariosimone Zoccali" width="1125" height="1172" loading="lazy">
<p><b>{t["foto"]}.</b> {t["foto_testo"]}</p>
<a class="btn" href="{pre}assets/ritratto.jpg" download="Mariosimone-Zoccali.jpg">{t["scarica"]}</a></aside>
</div>
<section class="temi"><h2>{t["temi"]}</h2><ol>{temi}</ol>
<a class="btn" href="mailto:mzoccali@unime.it?subject={e(t["oggetto"])}">{t["scrivi"]}</a></section>
</div>
<script>
document.addEventListener('click', async (ev) => {{
  const b = ev.target.closest('.copia');
  if (!b) return;
  const testo = document.getElementById(b.dataset.per).textContent;
  try {{ await navigator.clipboard.writeText(testo); }} catch (e) {{
    const r = document.createRange(); r.selectNodeContents(document.getElementById(b.dataset.per));
    const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('copy');
  }}
  const prima = b.textContent; b.textContent = b.dataset.fatto;
  setTimeout(() => (b.textContent = prima), 1600);
}});
</script>
</body>
</html>
'''
