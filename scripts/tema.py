"""Tema chiaro/scuro con scelta del visitatore.

Le regole scritte dentro @media (prefers-color-scheme:dark){...} valgono:
  - quando il sistema è scuro e il visitatore non ha scelto «chiaro»;
  - sempre, quando il visitatore ha scelto «scuro» (html[data-tema="scuro"]).
"""
import re

CHIARO = 'html:not([data-tema="chiaro"])'
SCURO = 'html[data-tema="scuro"]'
# Da mettere in <head> prima degli stili: applica subito la scelta salvata (niente lampo)
SCRIPT_TESTA = ('<script>try{var t=localStorage.getItem("tema");'
                'if(t==="scuro"||t==="chiaro")document.documentElement.dataset.tema=t}catch(e){}</script>')


def _blocco(css, inizio):
    """Indice della graffa che chiude il blocco aperto in css[inizio-1]."""
    livello = 1
    i = inizio
    while livello and i < len(css):
        if css[i] == "{":
            livello += 1
        elif css[i] == "}":
            livello -= 1
        i += 1
    return i - 1


def _dividi(selettori):
    """Divide sulle virgole che non stanno tra virgolette, parentesi o quadre."""
    pezzi, buf, livello, apice = [], "", 0, None
    for ch in selettori:
        if apice:
            if ch == apice:
                apice = None
        elif ch in "\"'":
            apice = ch
        elif ch in "([":
            livello += 1
        elif ch in ")]":
            livello -= 1
        elif ch == "," and livello == 0:
            pezzi.append(buf)
            buf = ""
            continue
        buf += ch
    pezzi.append(buf)
    return pezzi


def _prefissa(regole, radice):
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", regole):
        selettori = []
        for sel in _dividi(m.group(1)):
            sel = sel.strip()
            if not sel:
                continue
            if sel == "html":
                selettori.append(radice)
            elif sel.startswith("html"):
                selettori.append(radice + sel[4:])
            else:
                selettori.append(f"{radice} {sel}")
        out.append(",".join(selettori) + "{" + m.group(2) + "}")
    return "".join(out)


def doppio(testo):
    """Riscrive ogni blocco @media (prefers-color-scheme:dark) del testo (CSS o HTML)."""
    segno = re.compile(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{")
    pezzi, pos = [], 0
    for m in segno.finditer(testo):
        if m.start() < pos:
            continue
        fine = _blocco(testo, m.end())
        regole = testo[m.end():fine]
        pezzi.append(testo[pos:m.start()])
        pezzi.append("@media (prefers-color-scheme:dark){" + _prefissa(regole, CHIARO) + "}"
                     + _prefissa(regole, SCURO))
        pos = fine + 1
    pezzi.append(testo[pos:])
    return "".join(pezzi)
