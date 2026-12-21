# Sito personale di Mariosimone Zoccali

Sito statico (HTML, CSS e un piccolo script) che si aggiorna da solo:

- **ogni giorno** con pubblicazioni, DOI, citazioni e h-index presi da **Scopus**
  (o, se Scopus non è disponibile, da **OpenAlex**);
- **ogni volta che carica un nuovo CV** nella cartella `cv/`: comunicazioni a congresso
  (numero e grafico per anno), numero dei premi e CV scaricabile.

## Cosa c'è nella cartella

| File | A cosa serve |
|---|---|
| `index.html` | La pagina del sito in italiano. |
| `en/index.html` | La versione in inglese. |
| `privacy.html`, `en/privacy.html` | La nota sulla privacy. |
| `assets/sito.js` | Menu sul telefono, elenchi "Mostra tutti", lettura dei dati e aggiornamento della pagina. |
| `assets/fonts/` | Il carattere Manrope, ospitato sul sito (licenza SIL OFL in `OFL.txt`). |
| `assets/ritratto.jpg` | La foto. |
| `assets/anteprima.jpg` | L'immagine che appare quando il link viene condiviso. |
| `assets/cv-zoccali.pdf` | Il CV scaricabile (viene sostituito dal CV caricato in `cv/`). |
| `cv/` | Qui si carica il CV aggiornato (vedi sotto). |
| `data/pubblicazioni.json` | Pubblicazioni e metriche (scritto dallo script Scopus/OpenAlex). |
| `data/cv.json` | Dati letti dal CV (scritto dallo script del CV). |
| `scripts/aggiorna_pubblicazioni.py` | Scarica i dati da Scopus o OpenAlex. |
| `scripts/aggiorna_da_cv.py` | Legge il CV in PDF. |
| `pubblicazioni.html`, `en/pubblicazioni.html` | Elenco completo con ricerca e filtri (rigenerato a ogni aggiornamento). |
| `assets/pubblicazioni.js` | Ricerca e filtri della pagina Pubblicazioni. |
| `data/luoghi.json` | Posizione sulla mappa delle città dei congressi (vedi sotto). |
| `scripts/importa_scopus.py`, `scripts/autori.py` | Importano l'elenco esportato da Scopus; completano gli autori dal CV solo se corrispondono. |
| `strumenti/esporta-da-scopus.js` | Da incollare nella console del browser sulla pagina autore di Scopus. |
| `data/scopus_documenti.json` | Ultima esportazione da Scopus. |
| `scripts/genera_pagine.py` | Crea le pagine Pubblicazioni; alla pubblicazione aggiunge indirizzi completi, `sitemap.xml` e `robots.txt`. |
| `.github/workflows/aggiorna-e-pubblica.yml` | Lancia gli script e pubblica il sito su GitHub Pages. |

## Messa online con GitHub Pages (gratuito)

1. Crei un account su github.com e un nuovo repository (per esempio `sito`).
2. Carichi tutti i file di questa cartella, compresa la cartella nascosta `.github`.
3. In **Settings → Pages**, alla voce *Source* scelga **GitHub Actions**.
4. In **Settings → Secrets and variables → Actions** aggiunga i segreti (vedi sotto).
5. Nella scheda **Actions** apra *Aggiorna e pubblica il sito* e prema **Run workflow**.

### Dominio personale (es. `nomecognome.it`)

- Acquisti il dominio presso un registrar.
- Crei nel repository un file `CNAME` con dentro solo il dominio, per esempio `nomecognome.it`.
- Presso il registrar imposti i record DNS indicati da GitHub in **Settings → Pages → Custom domain**.

## Aggiornare il CV

1. Prepari il CV in PDF **nello stesso formato di sempre**, **senza la riga con data e luogo di nascita**
   (il PDF viene pubblicato sul sito come "CV (PDF)").
2. Su GitHub apra la cartella `cv/`, elimini il PDF vecchio e carichi il nuovo (*Add file → Upload files*).
   Nella cartella deve restare un solo PDF.
3. In pochi minuti il sito mostra il nuovo totale delle comunicazioni a congresso, il grafico per anno,
   il numero dei premi e il CV scaricabile aggiornato.

Se nel nuovo CV ci sono **premi, incarichi o progetti nuovi**, GitHub apre una segnalazione
(*Issues*) con l'elenco e le invia una notifica: quelle voci vanno aggiunte nella pagina (anche
chiedendolo a Claude), perché nel sito sono scritte in italiano e con una grafica propria.

Lo script si ferma senza cambiare nulla se:
- il CV contiene ancora data o luogo di nascita;
- mancano le sezioni `PAPERS`, `CONFERENCE PROCEEDINGS` o `AWARDS` (cioè il formato è cambiato).

## Le chiavi (segreti)

Le chiavi restano nei segreti di GitHub e non finiscono mai nella pagina pubblica.

| Segreto | Obbligatorio | Dove si ottiene |
|---|---|---|
| `SCOPUS_API_KEY` | per usare Scopus | dev.elsevier.com → *I want an API Key*, con l'e-mail istituzionale. Indichi come sito l'indirizzo del suo sito. |
| `SCOPUS_INSTTOKEN` | per usare Scopus da GitHub | Si richiede a Elsevier tramite la biblioteca d'ateneo (vedi nota). |
| `OPENALEX_API_KEY` | consigliato | openalex.org → impostazioni → API key (gratuita). |

**Nota su Scopus.** Le API di Scopus riconoscono l'università dall'indirizzo IP: dentro la rete
Unime la chiave basta, ma i server di GitHub sono fuori rete. Per far funzionare Scopus
dall'aggiornamento automatico serve quindi anche un *insttoken*, oppure bisogna lanciare lo script
da un computer collegato alla rete dell'università. Senza nessuno dei due, lo script passa da solo
a OpenAlex: il sito resta aggiornato, ma con i numeri di OpenAlex.

**Regole Scopus.** Mostrare pubblicazioni, citazioni e h-index sul proprio sito è consentito.
La pagina riporta la dicitura "powered by Scopus" e collega ogni conteggio di citazioni alla
pagina Scopus corrispondente, come richiesto da Elsevier.

## Da completare prima della messa online

- I link a **Google Scholar**, **ResearchGate** e **LinkedIn** in fondo alla pagina (ora puntano a `#`),
  in `index.html` e in `en/index.html`.
- Il nome e il logo dell'ateneo, secondo le indicazioni che riceverà.

## Elenco pubblicazioni da Scopus (consigliato, dal computer dell'ufficio)

Scopus, dalla rete d'ateneo, mostra l'elenco completo senza chiave API: anno, rivista,
volume e pagine, DOI, citazioni e Open Access giusti. Per rinnovarlo (per esempio una volta
al mese, o quando esce un articolo):

1. dal computer dell'ufficio apra la Sua pagina autore su Scopus
   (https://www.scopus.com/authid/detail.uri?authorId=54975058100);
2. apra la console del browser (F12, scheda «Console»), incolli tutto il contenuto di
   `strumenti/esporta-da-scopus.js` e prema Invio: il browser scarica `scopus_documenti.json`;
3. su GitHub, nella cartella `data/`, scelga «Add file → Upload files» e carichi quel file
   (sostituisce il precedente).

Il workflow lo importa da solo (`scripts/importa_scopus.py`). Scopus elenca al massimo i primi
cinque autori di ogni lavoro: l'elenco completo viene preso dal CV, ma solo quando titolo e
autori corrispondono con certezza; altrimenti resta «et al.».
Tra un'esportazione e l'altra, se c'è un articolo nuovo, OpenAlex lo aggiunge in coda; i numeri
(citazioni, h-index) restano quelli di Scopus fino all'esportazione successiva. Con una chiave
API Scopus (vedi sopra) anche i numeri si aggiornano ogni giorno.

## Contenuti da aggiornare a mano (file semplici, si modificano anche da GitHub)

| File | Cosa contiene |
|---|---|
| `data/eventi.json` | Interventi su invito. Aggiunga in cima i prossimi (date AAAA-MM-GG): compaiono in arancio come «In arrivo» e dopo la data passano da soli tra quelli fatti. |
| `data/temi.json` | Temi di ricerca: ogni lavoro riceve un tema se il suo titolo contiene una delle parole indicate. Si possono aggiungere temi o parole. |
| `data/correzioni.json` | Correzioni agli errori delle banche dati, per DOI (oggi: l'anno del capitolo dell'Encyclopedia). |
| `data/collaborazioni.json` | Città degli enti dei coautori (da OpenAlex, dicembre 2026). Si aggiorna su richiesta: chieda a Claude. |
| `scripts/pagina_relatore.py` | Testi della pagina «Per chi organizza»: biografie brevi e temi per un intervento. |

## Farsi trovare su Google

La parte tecnica è già pronta e si aggiorna da sola a ogni pubblicazione:

- titolo, descrizione e titolo principale della pagina contengono nome, ruolo e ateneo;
- dati strutturati (schema.org `ProfilePage` e `Person`: ruolo, ateneo, premi, temi di ricerca,
  ORCID e Scopus) per aiutare Google a riconoscere che il sito è il Suo profilo ufficiale;
- versione italiana e inglese collegate tra loro (`hreflang`);
- pagina Pubblicazioni con tutti i titoli scritti nella pagina, ciascuno marcato come articolo
  scientifico con il suo DOI;
- `sitemap.xml`, `robots.txt` e indirizzi completi (canonical, anteprima per i social), creati al
  momento della pubblicazione con l'indirizzo che GitHub Pages comunica. Se vuole forzarne uno,
  imposti la variabile `SITO_URL` (Settings → Secrets and variables → Actions → Variables).

Restano tre passaggi che solo Lei può fare, e sono quelli che contano di più:

1. **Google Search Console** (search.google.com/search-console): aggiunga il sito come
   «Prefisso URL», scelga la verifica con file HTML, carichi quel file (`google….html`)
   nella cartella principale del repository (il workflow lo pubblica da solo), poi in
   «Sitemap» inserisca `sitemap.xml`. Con «Controllo URL» può chiedere subito l'indicizzazione
   della home e della pagina Pubblicazioni.
2. **Link verso il sito**: sono il segnale più forte. Inserisca l'indirizzo nella pagina docente
   del sito Unime, nel profilo ORCID (sezione «Websites & social links»), in Google Scholar
   («Homepage»), LinkedIn, ResearchGate, Scopus/Elsevier (se il profilo lo consente) e nella firma
   e-mail. Poi aggiunga gli stessi profili ai link in fondo alla pagina.
3. **Dominio personale** (consigliato): un indirizzo come `mariosimonezoccali.it` è più facile
   da ricordare e da collegare; vedi «Dominio personale» sopra.

Tempi: dopo la verifica, Google di solito mostra il sito per la ricerca del Suo nome entro
qualche giorno o qualche settimana.

## Privacy

Il sito non usa cookie né strumenti di tracciamento e non carica nulla da servizi esterni
(anche i caratteri sono sul sito). La nota in `privacy.html` lo spiega ai visitatori; è un testo
di base, da far verificare se l'ateneo ha indicazioni specifiche.

Se vuole sapere quante visite riceve senza introdurre cookie, può aggiungere in seguito un
contatore rispettoso della privacy (per esempio GoatCounter o Plausible): basta una riga nella pagina.

## Aggiornare a mano dal proprio computer

Con Python 3 (e, per il CV, il programma `pdftotext`), dalla cartella del sito:

```
export SCOPUS_API_KEY="la-sua-chiave"     # su Windows: set SCOPUS_API_KEY=la-sua-chiave
python3 scripts/aggiorna_pubblicazioni.py
python3 scripts/aggiorna_da_cv.py
```

## Città dei congressi sulla mappa

La mappa conta le comunicazioni per città leggendo il CV. Se compare una città nuova, il
workflow la segnala nella issue «Novità nel CV»: va aggiunta a `data/luoghi.json` con le sue
coordinate sulla mappa (chieda pure a Claude di farlo). Finché manca, la città non appare
come punto ma resta contata nei totali.

## Vedere il sito sul proprio computer

Aprendo `index.html` con un doppio clic la pagina si vede, ma i dati aggiornati non si caricano
(il browser blocca la lettura dei file JSON). Per vederla completa:

```
python3 -m http.server 8000
```

e poi apra `http://localhost:8000` nel browser.
