// Comportamenti del sito:
//  - menu a scomparsa sul telefono;
//  - elenchi lunghi chiusi con "Mostra tutti";
//  - numeri, novità e pubblicazioni da data/pubblicazioni.json (Scopus/OpenAlex);
//  - congressi e premi da data/cv.json (letto dal CV).
// Se i file di dati non si caricano, restano i contenuti scritti nella pagina.
{
  const EN = document.documentElement.lang === 'en';
  const T = EN
    ? { pub: 'publications', cit: 'citations', cit1: '1 citation', mostra: (n) => `Show all (${n})`, meno: 'Show fewer',
        dati: (f, d) => `${f} data updated on ${d}. `, profilo: 'Full profile', attr: 'Citations and h-index: ', loc: 'en-GB',
        congr: (n, a) => `${n} conference contributions since ${a}. Some by invitation.`,
        premi: (n) => `${parola(n, true)} awards since 2015.`,
        ultimo: 'Latest paper' }
    : { pub: 'pubblicazioni', cit: 'citazioni', cit1: '1 citazione', mostra: (n) => `Mostra tutte (${n})`, meno: 'Mostra meno',
        dati: (f, d) => `Dati ${f} aggiornati al ${d}. `, profilo: 'Profilo completo', attr: 'Citazioni e h-index: ', loc: 'it-IT',
        congr: (n, a) => `${n} comunicazioni dal ${a}. Alcune su invito.`,
        premi: (n) => `${parola(n, false)} riconoscimenti dal 2015.`,
        ultimo: 'Ultimo articolo' };
  const SEP = EN ? ',' : '.';
  const BASE = document.currentScript.src;
  const MOSTRATE = 8;

  function parola(n, en) {
    const it = ['Zero', 'Un', 'Due', 'Tre', 'Quattro', 'Cinque', 'Sei', 'Sette', 'Otto', 'Nove', 'Dieci', 'Undici', 'Dodici',
      'Tredici', 'Quattordici', 'Quindici', 'Sedici', 'Diciassette', 'Diciotto', 'Diciannove', 'Venti'];
    const eng = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve',
      'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty'];
    return (en ? eng : it)[n] || String(n);
  }
  const numero = (n) => String(Math.round(Number(n))).replace(/\B(?=(\d{3})+(?!\d))/g, SEP);
  const $ = (id) => document.getElementById(id);
  const intero = (x) => Number.isFinite(x);
  const carica = (file) => fetch(new URL('../data/' + file, BASE), { cache: 'no-cache' })
    .then((r) => (r.ok ? r.json() : Promise.reject(r.status)));

  const link = (href, testo, stile) => {
    const a = document.createElement('a');
    a.href = href;
    a.textContent = testo;
    a.rel = 'noopener';
    if (stile) a.style.cssText = stile;
    return a;
  };

  const bottone = (testo) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = testo;
    b.style.cssText = 'margin-top: 14px; padding: 8px 16px; border: 1.5px solid #111111; border-radius: 999px; background: #fdfdfd; color: #111111; font: inherit; font-size: 14px; font-weight: 700; cursor: pointer';
    return b;
  };

  // ---------------------------------------------------------------- menu
  const menuBtn = $('menu-btn');
  const voci = $('menu-voci');
  if (menuBtn && voci) {
    menuBtn.addEventListener('click', () => {
      const aperto = voci.classList.toggle('aperto');
      menuBtn.setAttribute('aria-expanded', aperto ? 'true' : 'false');
    });
    voci.addEventListener('click', (e) => {
      if (e.target.closest('a')) { voci.classList.remove('aperto'); menuBtn.setAttribute('aria-expanded', 'false'); }
    });
  }

  // ------------------------------------------------- elenchi da comprimere
  document.querySelectorAll('[data-comprimi]').forEach((box) => {
    const n = Number(box.dataset.comprimi) || 3;
    const figli = [...box.children];
    if (figli.length <= n) return;
    const extra = figli.slice(n);
    const b = bottone('');
    const etichetta = (aperto) => (aperto ? (EN ? 'Show fewer' : 'Mostra meno') : (EN ? `Show all (${figli.length})` : `Mostra tutti (${figli.length})`));
    let aperto = false;
    const applica = () => { extra.forEach((el) => (el.style.display = aperto ? '' : 'none')); b.textContent = etichetta(aperto); };
    b.addEventListener('click', () => { aperto = !aperto; applica(); });
    box.after(b);
    applica();
  });

  // -------------------------------------------------------- pubblicazioni
  const riga = (p) => {
    const r = document.createElement('div');
    r.style.cssText = 'display: flex; flex-wrap: wrap; gap: 4px 32px; padding: 20px 0; border-bottom: 1px solid #dddddd; align-items: baseline';

    const meta = document.createElement('span');
    meta.style.cssText = 'flex: 0 0 180px; color: #555555; font-size: 14px; line-height: 1.4';
    const anno = document.createElement('span');
    anno.style.cssText = 'display: block; font-size: 16px; font-weight: 700; color: #111111';
    anno.textContent = p.anno || '';
    const rivista = document.createElement('span');
    rivista.style.cssText = 'display: block; font-style: italic';
    rivista.textContent = p.rivista || '';
    meta.append(anno, rivista);

    const titolo = document.createElement('span');
    titolo.style.cssText = 'flex: 1 1 420px; font-weight: 700';
    if (p.doi) titolo.append(link('https://doi.org/' + p.doi, p.titolo || p.doi, 'color: #111111; text-decoration: none'));
    else titolo.textContent = p.titolo || '';

    const cit = document.createElement('span');
    cit.style.cssText = 'flex: 0 0 auto; font-size: 14px; color: #c2410c; font-weight: 700';
    if (intero(p.citazioni)) {
      const t = p.citazioni === 1 ? T.cit1 : numero(p.citazioni) + ' ' + T.cit;
      // Scopus chiede che il conteggio rimandi alla sua pagina
      if (p.url_citazioni) cit.append(link(p.url_citazioni, t, 'color: #c2410c'));
      else cit.textContent = t;
    }

    if (p.open_access) {
      const oa = link(p.url_oa || (p.doi ? 'https://doi.org/' + p.doi : '#'), 'Open Access',
        'margin-left: 10px; padding: 2px 8px; border-radius: 999px; background: #e7f2dc; color: #2f5d0a; font-size: 12px; font-weight: 700; text-decoration: none; white-space: nowrap');
      titolo.append(oa);
    }
    r.append(meta, titolo, cit);
    return r;
  };

  const dataDi = (p) => p.data || (p.anno ? `${p.anno}-01-01` : '');

  const disegnaPubblicazioni = (d) => {
    if (intero(d.documenti) && $('stat-pub')) $('stat-pub').textContent = numero(d.documenti);
    if (intero(d.citazioni) && $('stat-cit')) $('stat-cit').textContent = numero(d.citazioni);
    if (intero(d.h_index) && $('stat-h')) $('stat-h').textContent = d.h_index;

    const pubs = Array.isArray(d.pubblicazioni) ? d.pubblicazioni : [];
    if (!pubs.length) return;
    const recenti = [...pubs].sort((a, b) => dataDi(b).localeCompare(dataDi(a)));

    // Novità in apertura: l'articolo più recente
    const nov = $('novita');
    if (nov) {
      const p = recenti[0];
      const etich = nov.querySelector('span');
      if (etich) etich.textContent = T.ultimo;
      const a = p.doi ? link('https://doi.org/' + p.doi, p.titolo || p.doi, 'color: #111111; font-weight: 700; text-decoration: none')
        : Object.assign(document.createElement('b'), { textContent: p.titolo || '' });
      nov.replaceChildren(...(etich ? [etich] : []), a, document.createTextNode(' · ' + [p.rivista, p.anno].filter(Boolean).join(', ')));
    }

    const parti = [];
    if (intero(d.documenti)) parti.push(numero(d.documenti) + ' ' + T.pub);
    if (intero(d.citazioni)) parti.push(numero(d.citazioni) + ' ' + T.cit);
    if (intero(d.h_index)) parti.push('h-index ' + d.h_index);
    if (parti.length) $('pub-titolo').textContent = parti.join(', ') + '.';

    const f = $('pub-fonte');
    const [a, m, g] = String(d.aggiornato).split('-').map(Number);
    const quando = a && m && g ? new Date(a, m - 1, g).toLocaleDateString(T.loc, { day: 'numeric', month: 'long', year: 'numeric' }) : d.aggiornato;
    f.textContent = T.dati(d.fonte || '', quando);
    if (d.profilo_url) f.append(link(d.profilo_url, T.profilo), document.createTextNode('.'));

    const lista = $('pub-lista');
    const btn = $('pub-altre');
    let aperte = false;
    const mostraRecenti = () => {
      lista.replaceChildren(...recenti.map(riga));
      const righe = [...lista.children];
      righe.slice(MOSTRATE).forEach((el) => (el.style.display = aperte ? 'flex' : 'none'));
      btn.hidden = righe.length <= MOSTRATE;
      btn.textContent = aperte ? T.meno : T.mostra(righe.length);
    };
    btn.addEventListener('click', () => { aperte = !aperte; mostraRecenti(); });
    mostraRecenti();

    // Schede "Più recenti" / "Più citati", solo se ci sono le citazioni
    const citati = pubs.filter((p) => intero(p.citazioni)).sort((x, y) => y.citazioni - x.citazioni).slice(0, 5);
    const schede = $('pub-schede');
    if (schede && citati.length >= 3) {
      schede.style.display = 'flex';
      if (EN) schede.querySelectorAll('[data-scheda]').forEach((b) => (b.textContent = b.dataset.scheda === 'citati' ? 'Most cited' : 'Most recent'));
      schede.addEventListener('click', (e) => {
        const b = e.target.closest('[data-scheda]');
        if (!b) return;
        schede.querySelectorAll('[data-scheda]').forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        if (b.dataset.scheda === 'citati') { lista.replaceChildren(...citati.map(riga)); btn.hidden = true; }
        else mostraRecenti();
      });
    }

    const attr = $('pub-attribuzione');
    if (String(d.fonte).startsWith('Scopus')) {
      attr.textContent = T.attr;
      attr.append(link('https://www.scopus.com', 'powered by Scopus', 'color: #555555'));
    } else if (d.fonte === 'OpenAlex') {
      attr.textContent = T.attr;
      attr.append(link('https://openalex.org', 'OpenAlex', 'color: #555555'));
    }
  };

  // ----------------------------------------------------- dati dal CV
  const graficoCongressi = (perAnno) => {
    const anni = Object.keys(perAnno).map(Number).filter(Number.isFinite).sort((x, y) => x - y);
    if (anni.length < 2) return null;
    const W = 1200, B = 215, x0 = 50, x1 = 1150;
    const max = Math.max(...anni.map((a) => Number(perAnno[a]) || 0));
    const sc = Math.min(7, 170 / Math.max(max, 1));
    const X = (i) => x0 + (i * (x1 - x0)) / (anni.length - 1);
    let d = `M0 ${B} `;
    anni.forEach((a, i) => {
      const x = X(i), h = (Number(perAnno[a]) || 0) * sc, t = B - h, w = 16;
      d += `L${(x - w).toFixed(0)} ${B} C${(x - w / 2).toFixed(1)} ${B} ${(x - w * 0.35).toFixed(1)} ${t.toFixed(0)} ${x.toFixed(0)} ${t.toFixed(0)} C${(x + w * 0.35).toFixed(1)} ${t.toFixed(0)} ${(x + w / 2).toFixed(1)} ${B} ${(x + w).toFixed(0)} ${B} `;
    });
    d += `L${W} ${B}`;
    const ultimo = anni[anni.length - 1];
    const testi = anni.map((a, i) => {
      const n = Number(perAnno[a]) || 0, x = X(i).toFixed(0);
      const col = a === ultimo ? '#c2410c' : '#111111';
      const et = i === 0 || a === ultimo ? a : String(a).slice(2);
      return `<text x="${x}" y="${(B - n * sc - 10).toFixed(0)}" text-anchor="middle" fill="${col}" font-size="14" font-weight="700" font-family="Manrope, sans-serif">${n}</text>`
        + `<text x="${x}" y="${B + 22}" text-anchor="middle" fill="#666666" font-size="13" font-family="Manrope, sans-serif">${et}</text>`;
    }).join('');
    return `<svg viewBox="0 0 ${W} 250" style="display: block; width: 100%; height: auto" aria-hidden="true">`
      + `<line x1="0" y1="${B}" x2="${W}" y2="${B}" stroke="#cccccc" stroke-width="1" vector-effect="non-scaling-stroke"></line>`
      + `<path d="${d}" stroke="#111111" stroke-width="1.5" fill="none" vector-effect="non-scaling-stroke" stroke-linejoin="round"></path>${testi}</svg>`;
  };

  const disegnaCV = (cv) => {
    const per = cv.comunicazioni_per_anno || {};
    const anni = Object.keys(per).map(Number).filter(Number.isFinite).sort((x, y) => x - y);
    if (intero(cv.comunicazioni_totale) && anni.length && $('congr-titolo')) $('congr-titolo').textContent = T.congr(cv.comunicazioni_totale, anni[0]);
    const svg = graficoCongressi(per);
    if (svg && $('congr-grafico')) $('congr-grafico').innerHTML = svg;
    if (Array.isArray(cv.premi) && cv.premi.length && $('premi-titolo')) $('premi-titolo').textContent = T.premi(cv.premi.length);
  };



  // ------------------------- il viaggio di una molecola (animazione a scorrimento)
  // Iniezione → separazione nella colonna → ionizzazione e quadrupolo → rivelazione.
  // Tutto dipende da p, l'avanzamento (0–1) dentro la sezione #n-processo.
  (() => {
    const sez = $('n-processo'), col = $('proc-colonna');
    if (!sez || !col || !col.getTotalLength) return;
    const L = col.getTotalLength();
    const bande = [...sez.querySelectorAll('.proc-banda')];
    const barre = [...sez.querySelectorAll('.proc-barra')];
    const stantuffo = $('proc-stantuffo'), liquido = $('proc-liquido'), lampo = $('proc-lampo');
    const filamento = $('proc-filamento'), traccia = $('proc-traccia'), penna = $('proc-penna'), didascalia = $('proc-didascalia');
    const fermo = matchMedia('(prefers-reduced-motion: reduce)');
    const COLORI = ['#111111', '#f2540e', '#777777', '#a1350a'];
    const VEL = [1.25, 1.0, 0.85, 0.7];               // velocità relative nella colonna
    const ALT = [45, 75, 55, 90];                      // altezza dei picchi
    const SPETTRI = [[60, 120, 40, 90, 20], [30, 70, 140, 50, 80], [110, 40, 60, 25, 100], [50, 150, 90, 120, 35]];
    const iniz = 0.18, durata = 0.5, volo = 0.05;
    const uscita = VEL.map((v) => iniz + durata / v);  // quando la banda lascia la colonna
    const arrivo = uscita.map((u) => u + volo);         // quando tocca il rivelatore
    const tx = (t) => 170 + Math.min(1, Math.max(0, (t - 0.55) / 0.43)) * 980;
    const picchiX = arrivo.map(tx);
    const T = EN
      ? ['<b>1 · Injection.</b> The sample enters the chromatograph.',
         '<b>2 · Separation.</b> In the column, each molecule travels at its own speed.',
         '<b>3 · Ionisation and mass filter.</b> The molecules reach the mass spectrometer one at a time.',
         '<b>4 · Detection.</b> Each chromatographic peak comes with its own mass spectrum.']
      : ['<b>1 · Iniezione.</b> Il campione entra nel cromatografo.',
         '<b>2 · Separazione.</b> Nella colonna ogni molecola viaggia alla sua velocità.',
         '<b>3 · Ionizzazione e filtro di massa.</b> Le molecole arrivano allo spettrometro una alla volta.',
         '<b>4 · Rivelazione.</b> Ogni picco del cromatogramma ha il suo spettro di massa.'];
    let fase = -1;

    const disegna = (p) => {
      // 1. iniezione: lo stantuffo scende e il liquido si svuota
      const qi = Math.min(1, Math.max(0, (p - 0.04) / 0.12));
      stantuffo.setAttribute('transform', `translate(0 ${(qi * 48).toFixed(1)})`);
      liquido.setAttribute('y', (60 + qi * 48).toFixed(1));
      liquido.setAttribute('height', (50 - qi * 48).toFixed(1));

      // 2–3. bande lungo la colonna, poi nel quadrupolo fino al rivelatore
      let lampoOn = 0, ultimo = -1, ionizza = false;
      bande.forEach((g, i) => {
        let x, y, vis = 1;
        if (p < iniz - 0.02) { vis = 0; x = 210; y = 160; }
        else if (p < uscita[i]) {
          const pt = col.getPointAtLength(Math.max(0, Math.min(1, (p - iniz) / durata * VEL[i])) * L);
          x = pt.x; y = pt.y;
        } else if (p < arrivo[i]) {
          const q = (p - uscita[i]) / volo;
          x = 700 + q * 300; y = 350 + Math.sin(q * Math.PI * 6) * 9 * (1 - q * 0.6);
          if (q < 0.25) ionizza = true;
        } else { vis = 0; x = 1015; y = 350; }
        if (p >= arrivo[i]) ultimo = i;
        if (Math.abs(p - arrivo[i]) < 0.012) lampoOn = 1;
        g.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
        g.setAttribute('opacity', vis);
      });
      lampo.setAttribute('opacity', lampoOn ? 0.35 : 0);
      filamento.setAttribute('stroke', ionizza ? '#f2540e' : '#999999');

      // 4. cromatogramma: la penna avanza nel tempo, i picchi compaiono all'arrivo
      const xNow = tx(p);
      const f = (x) => 520 - picchiX.reduce((h, c, i) => h + ALT[i] * Math.exp(-(((x - c) / 9) ** 2) / 2), 0);
      let d = 'M170 520';
      for (let x = 172; x <= xNow; x += 2) d += ` L${x} ${f(x).toFixed(1)}`;
      traccia.setAttribute('d', p > 0.55 ? d : '');
      penna.setAttribute('cx', xNow.toFixed(1));
      penna.setAttribute('cy', f(xNow).toFixed(1));
      penna.setAttribute('opacity', p > 0.55 && p < 0.99 ? 1 : 0);

      // spettro di massa dell'ultima molecola rivelata
      barre.forEach((b, k) => {
        const h = ultimo >= 0 ? SPETTRI[ultimo][k] : 0;
        b.setAttribute('height', h);
        b.setAttribute('y', 210 - h);
        b.setAttribute('fill', ultimo >= 0 ? COLORI[ultimo] : '#111111');
      });

      const nf = p < iniz ? 0 : p < 0.55 ? 1 : p < arrivo[0] + 0.02 ? 2 : 3;
      if (nf !== fase) { fase = nf; didascalia.innerHTML = T[nf]; }
    };

    const avanzamento = () => {
      const r = sez.getBoundingClientRect();
      const corsa = sez.offsetHeight - innerHeight;
      return corsa > 0 ? Math.min(1, Math.max(0, -r.top / corsa)) : 1;
    };
    const applicaFermo = () => {
      // con "riduci movimento" la sezione è una figura ferma, già completa
      sez.style.height = fermo.matches ? 'auto' : '320vh';
      $('proc-palco').style.position = fermo.matches ? 'static' : 'sticky';
      $('proc-palco').style.height = fermo.matches ? 'auto' : '100vh';
      disegna(fermo.matches ? 1 : avanzamento());
    };
    let attesa = false;
    addEventListener('scroll', () => {
      if (attesa || fermo.matches) return;
      attesa = true;
      requestAnimationFrame(() => { attesa = false; disegna(avanzamento()); });
    }, { passive: true });
    fermo.addEventListener?.('change', applicaFermo);
    applicaFermo();
  })();

  // ------------------------------------------- cromatogramma che scorre
  // Una striscia in fondo allo schermo: ogni sezione è un picco, e la traccia
  // si disegna man mano che si scende nella pagina, come in una corsa reale.
  (() => {
    const box = document.createElement('div');
    box.id = 'scorri';
    box.setAttribute('aria-hidden', 'true');
    box.innerHTML = '<span id="scorri-sezione"></span><svg id="scorri-svg"><defs><clipPath id="scorri-clip"><rect id="scorri-rett" x="0" y="0" width="0" height="100"></rect></clipPath></defs>'
      + '<path id="scorri-tutta" fill="none" stroke="#dddddd" stroke-width="1.2"></path>'
      + '<path id="scorri-fatta" fill="none" stroke="#111111" stroke-width="1.6" clip-path="url(#scorri-clip)"></path>'
      + '<circle id="scorri-punto" r="4" fill="#f2540e"></circle></svg>';
    document.body.append(box);
    const svg = box.querySelector('svg'), tutta = $('scorri-tutta'), fatta = $('scorri-fatta');
    const rett = $('scorri-rett'), punto = $('scorri-punto'), etich = $('scorri-sezione');
    const sezioni = [...document.querySelectorAll('header, section[id], footer[id]')];
    let W = 0, H = 0, picchi = [], f = () => 0, ultimaSez = null;

    const misura = () => {
      W = svg.clientWidth; H = svg.clientHeight;
      if (!W || !H) return;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      const tot = document.documentElement.scrollHeight - innerHeight;
      const base = H - 4;
      picchi = sezioni.map((s, i) => {
        const centro = s.offsetTop + s.offsetHeight / 2 - innerHeight / 2;
        const x = Math.max(0.02, Math.min(0.98, centro / Math.max(tot, 1))) * W;
        return { x, h: (0.45 + 0.5 * ((i * 37) % 11) / 10) * (H - 10), s: Math.max(3, W / 260) };
      });
      f = (x) => base - picchi.reduce((y, p) => y + p.h * Math.exp(-(((x - p.x) / p.s) ** 2) / 2), 0);
      let d = '';
      for (let x = 0; x <= W; x += 1.5) d += (x ? 'L' : 'M') + x.toFixed(1) + ' ' + f(x).toFixed(1);
      tutta.setAttribute('d', d);
      fatta.setAttribute('d', d);
      rett.setAttribute('height', H);
      aggiorna();
    };

    const aggiorna = () => {
      const tot = document.documentElement.scrollHeight - innerHeight;
      const p = tot > 0 ? Math.min(1, Math.max(0, scrollY / tot)) : 0;
      const x = p * W;
      rett.setAttribute('width', x.toFixed(1));
      punto.setAttribute('cx', x.toFixed(1));
      punto.setAttribute('cy', f(x).toFixed(1));
      // sezione in corso: l'ultima il cui inizio è sopra la metà dello schermo
      const sez = sezioni.filter((s) => s.getBoundingClientRect().top < innerHeight / 2).pop();
      if (sez !== ultimaSez) {
        ultimaSez = sez;
        const t = sez && ([...sez.querySelectorAll('p, h1 > span')].find((e) => /^\d\d\s—/.test(e.textContent.trim())) || sez.querySelector('p'));
        etich.textContent = t ? t.textContent.trim().split(' · ')[0] : '';
      }
    };

    let attesa = false;
    addEventListener('scroll', () => {
      if (attesa) return;
      attesa = true;
      requestAnimationFrame(() => { attesa = false; aggiorna(); });
    }, { passive: true });
    addEventListener('resize', misura);
    addEventListener('load', misura);
    if (document.fonts) document.fonts.ready.then(misura);
    // la pagina cambia altezza quando arrivano i dati o si apre un elenco
    let rimisura;
    if ('ResizeObserver' in window) new ResizeObserver(() => { clearTimeout(rimisura); rimisura = setTimeout(misura, 120); }).observe(document.body);
    misura();
  })();


  // ------------------------------------------------ apertura: la traccia si disegna
  const fermoGenerale = matchMedia('(prefers-reduced-motion: reduce)').matches;
  (() => {
    const t = $('apertura-traccia'), pt = $('apertura-punto');
    if (!t || fermoGenerale) return;
    t.setAttribute('pathLength', '1');
    t.style.strokeDasharray = '1';
    t.style.strokeDashoffset = '1';
    if (pt) pt.style.opacity = '0';
    requestAnimationFrame(() => requestAnimationFrame(() => {
      t.style.transition = 'stroke-dashoffset 2.4s cubic-bezier(.3,.1,.2,1)';
      t.style.strokeDashoffset = '0';
      if (pt) { pt.style.transition = 'opacity .4s 2.2s'; pt.style.opacity = '1'; }
    }));
  })();

  // --------------------------------- mappa GC×GC: gli spot si accendono e si leggono
  (() => {
    const svg = $('gcxgc');
    if (!svg) return;
    const ell = [...svg.querySelectorAll('ellipse')];
    const CLASSI = EN
      ? ['Monoterpenes', 'Alcohols and aldehydes', 'Esters', 'Sesquiterpenes', 'Pesticides', 'Hydrocarbons']
      : ['Monoterpeni', 'Alcoli e aldeidi', 'Esteri', 'Sesquiterpeni', 'Pesticidi', 'Idrocarburi'];
    const banda = (e) => Math.max(0, Math.min(5, Math.floor((Number(e.getAttribute('cx')) - 55) / 85)));
    const nota = document.createElement('p');
    nota.style.cssText = 'margin: 8px 0 0; min-height: 1.5em; font-size: 14px; font-weight: 700; color: #ff8a57';
    nota.textContent = EN ? 'Hover over the spots: each band is a class of compounds (illustrative).' : 'Passa sopra gli spot: ogni banda è una classe di composti (illustrativo).';
    svg.after(nota);
    if (!fermoGenerale && 'IntersectionObserver' in window) {
      ell.forEach((e) => { e.dataset.op = e.getAttribute('fill-opacity'); e.setAttribute('fill-opacity', '0'); });
      const io = new IntersectionObserver((voci) => {
        if (!voci.some((v) => v.isIntersecting)) return;
        io.disconnect();
        ell.forEach((e) => {
          e.style.transition = `fill-opacity .5s ${(Number(e.getAttribute('cx')) - 60) * 3}ms`;
          requestAnimationFrame(() => e.setAttribute('fill-opacity', e.dataset.op));
        });
      }, { threshold: 0.4 });
      io.observe(svg);
    }
    svg.addEventListener('pointermove', (ev) => {
      const m = svg.getScreenCTM();
      if (!m) return;
      const p = new DOMPoint(ev.clientX, ev.clientY).matrixTransform(m.inverse());
      let migliore = null, d0 = 400;
      ell.forEach((e) => {
        const d = (Number(e.getAttribute('cx')) - p.x) ** 2 + (Number(e.getAttribute('cy')) - p.y) ** 2;
        if (d < d0) { d0 = d; migliore = e; }
      });
      if (migliore) nota.textContent = (EN ? 'Class: ' : 'Classe: ') + CLASSI[banda(migliore)];
    });
  })();

  // ------------------------------------------- le sezioni entrano mentre si scorre
  (() => {
    if (fermoGenerale || !('IntersectionObserver' in window)) return;
    const blocchi = [...document.querySelectorAll('section[id]:not(#n-processo) > *')];
    const io = new IntersectionObserver((voci) => voci.forEach((v) => {
      if (!v.isIntersecting) return;
      v.target.style.opacity = '1';
      v.target.style.transform = 'none';
      io.unobserve(v.target);
    }), { rootMargin: '0px 0px -8% 0px' });
    blocchi.forEach((b) => {
      if (b.getBoundingClientRect().top < innerHeight) return; // già visibili: non si toccano
      b.style.opacity = '0';
      b.style.transform = 'translateY(18px)';
      b.style.transition = 'opacity .6s ease, transform .6s ease';
      io.observe(b);
    });
  })();

  // ---------------------------------------- articoli e citazioni per anno
  let datiCV = null, datiPub = null;
  const graficoAnni = () => {
    const box = $('grafico-anni-svg'), leg = $('grafico-anni-legenda');
    if (!box) return;
    // Lavori per anno: dall'elenco Scopus se c'è, altrimenti dal CV
    let art = datiCV && datiCV.articoli_per_anno, daScopus = false;
    if (datiPub && datiPub.fonte === 'Scopus' && Array.isArray(datiPub.pubblicazioni) && datiPub.pubblicazioni.length) {
      art = {};
      datiPub.pubblicazioni.forEach((p) => { if (p.anno) art[p.anno] = (art[p.anno] || 0) + 1; });
      daScopus = true;
    }
    if (!art) return;
    const cit = (datiPub && datiPub.citazioni_per_anno) || null;
    const anni = [...new Set([...Object.keys(art), ...Object.keys(cit || {})].map(Number))].filter(Number.isFinite).sort((a, b) => a - b);
    if (anni.length < 2) return;
    const da = anni[0], a = anni[anni.length - 1], n = a - da;
    const W = 1200, B = 190, x0 = 40, x1 = 1160;
    const X = (y) => x0 + ((y - da) / n) * (x1 - x0);
    const maxA = Math.max(...Object.values(art).map(Number));
    const sA = 120 / Math.max(maxA, 1);
    let d = `M0 ${B}`;
    for (let y = da; y <= a; y++) {
      const v = Number(art[y] || 0), x = X(y), w = 14, t = B - v * sA;
      if (!v) continue;
      d += ` L${(x - w).toFixed(0)} ${B} C${(x - w / 2).toFixed(1)} ${B} ${(x - w * 0.35).toFixed(1)} ${t.toFixed(0)} ${x.toFixed(0)} ${t.toFixed(0)} C${(x + w * 0.35).toFixed(1)} ${t.toFixed(0)} ${(x + w / 2).toFixed(1)} ${B} ${(x + w).toFixed(0)} ${B}`;
    }
    d += ` L${W} ${B}`;
    let etichette = '';
    for (let y = da; y <= a; y++) {
      const v = Number(art[y] || 0);
      etichette += `<text x="${X(y).toFixed(0)}" y="${B + 22}" text-anchor="middle" fill="#666666" font-size="13" font-family="Manrope, sans-serif">${y === da || y === a ? y : String(y).slice(2)}</text>`;
      if (v) etichette += `<text x="${X(y).toFixed(0)}" y="${(B - v * sA - 10).toFixed(0)}" text-anchor="middle" fill="#111111" font-size="14" font-weight="700" font-family="Manrope, sans-serif">${v}</text>`;
    }
    let linea = '';
    if (cit) {
      const ys = Object.keys(cit).map(Number).sort((p, q) => p - q);
      const maxC = Math.max(...ys.map((y) => Number(cit[y]) || 0));
      const sC = 150 / Math.max(maxC, 1);
      const pts = ys.map((y) => `${X(y).toFixed(0)},${(B - (Number(cit[y]) || 0) * sC).toFixed(0)}`).join(' ');
      linea = `<polyline points="${pts}" fill="none" stroke="#f2540e" stroke-width="2" stroke-dasharray="6 4" vector-effect="non-scaling-stroke"></polyline>`
        + ys.map((y) => `<circle cx="${X(y).toFixed(0)}" cy="${(B - (Number(cit[y]) || 0) * sC).toFixed(0)}" r="4" fill="#f2540e"></circle>`).join('');
    }
    box.innerHTML = `<svg viewBox="0 0 ${W} 225" style="display: block; width: 100%; height: auto" role="img" aria-label="${EN ? 'Papers per year' : 'Articoli per anno'}">`
      + `<line x1="0" y1="${B}" x2="${W}" y2="${B}" stroke="#cccccc" stroke-width="1" vector-effect="non-scaling-stroke"></line>`
      + `<path d="${d}" fill="none" stroke="#111111" stroke-width="1.6" stroke-linejoin="round" vector-effect="non-scaling-stroke"></path>${linea}${etichette}</svg>`;
    leg.textContent = EN
      ? `Black peaks: publications per year (${daScopus ? 'Scopus' : 'from the CV'}).` + (cit ? ' Orange line: citations received per year (OpenAlex).' : '')
      : `Picchi neri: pubblicazioni per anno (${daScopus ? 'Scopus' : 'dal CV'}).` + (cit ? ' Linea arancio: citazioni ricevute per anno (OpenAlex).' : '');
  };


  // ------------------------------------------------- temi di ricerca nel tempo
  let datiTemi = null;
  const graficoTemi = () => {
    const box = $('temi-svg');
    if (!box || !datiTemi || !datiPub || !Array.isArray(datiPub.pubblicazioni)) return;
    const pubs = datiPub.pubblicazioni.filter((p) => p.anno && p.titolo);
    const temi = datiTemi.map((t) => ({ ...t, re: new RegExp(t.schema, 'i'), per: {} , tot: 0 }));
    pubs.forEach((p) => temi.forEach((t) => {
      if (t.re.test(p.titolo)) { t.per[p.anno] = (t.per[p.anno] || 0) + 1; t.tot++; }
    }));
    const righe = temi.filter((t) => t.tot >= 3).sort((a, b) => b.tot - a.tot);
    const anni = [...new Set(pubs.map((p) => p.anno))].sort((a, b) => a - b);
    if (!righe.length || anni.length < 2) return;
    const da = anni[0], a = anni[anni.length - 1];
    const stretto = box.clientWidth && box.clientWidth < 640;  // telefono: scritte più grandi
    const W = stretto ? 600 : 1200, L = stretto ? 200 : 230, R = W - 16, H = stretto ? 40 : 34, top = 10;
    const X = (y) => L + ((y - da) / (a - da)) * (R - L);
    const max = Math.max(...righe.flatMap((t) => Object.values(t.per)));
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    const alto = top + righe.length * H + 30;
    svg.setAttribute('viewBox', `0 0 ${W} ${alto}`);
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', EN ? 'Research topics per year' : 'Temi di ricerca per anno');
    svg.style.cssText = 'display: block; width: 100%; height: auto';
    const el = (tag, attr, testo) => {
      const e = document.createElementNS(ns, tag);
      Object.entries(attr).forEach(([k, v]) => e.setAttribute(k, v));
      if (testo != null) e.textContent = testo;
      return e;
    };
    righe.forEach((t, i) => {
      const y = top + i * H + H / 2;
      const g = el('a', { href: `pubblicazioni.html?tema=${t.id}` });
      g.append(el('line', { x1: L, y1: y, x2: R, y2: y, stroke: '#dddddd', 'stroke-width': 1, 'vector-effect': 'non-scaling-stroke' }));
      g.append(el('text', { x: 0, y: y + 5, fill: '#111111', 'font-size': 15, 'font-weight': 700, 'font-family': 'Manrope, sans-serif' }, EN ? t.en : t.it));
      g.append(el('text', { x: L - 14, y: y + 5, fill: '#666666', 'font-size': 13, 'text-anchor': 'end', 'font-family': 'Manrope, sans-serif' }, String(t.tot)));
      Object.entries(t.per).forEach(([anno, n]) => {
        const c = el('circle', { cx: X(Number(anno)).toFixed(1), cy: y, r: (3 + 11 * Math.sqrt(n / max)).toFixed(1),
          fill: i === 0 ? '#f2540e' : '#111111', 'fill-opacity': i === 0 ? 0.85 : 0.75 });
        c.append(el('title', {}, `${EN ? t.en : t.it} · ${anno}: ${n}`));
        g.append(c);
      });
      svg.append(g);
    });
    anni.filter((y) => y === da || y === a || (y % 5 === 0 && y - da > 2 && a - y > 2)).forEach((y) => {
      svg.append(el('text', { x: X(y), y: alto - 6, fill: '#666666', 'font-size': 13, 'text-anchor': 'middle', 'font-family': 'Manrope, sans-serif' }, String(y)));
    });
    box.replaceChildren(svg);
  };


  // ------------------------------------------- interventi su invito (data/eventi.json)
  const disegnaEventi = (d) => {
    const griglia = $('interventi');
    const voci = d && Array.isArray(d.eventi) ? d.eventi.filter((e) => e.inizio) : [];
    if (!griglia || !voci.length) return;
    const oggi = new Date().toISOString().slice(0, 10);
    const futuri = voci.filter((e) => (e.fine || e.inizio) >= oggi).sort((a, b) => a.inizio.localeCompare(b.inizio));
    const passati = voci.filter((e) => (e.fine || e.inizio) < oggi).sort((a, b) => b.inizio.localeCompare(a.inizio));
    const scelti = [...futuri, ...passati].slice(0, Math.max(6, futuri.length));
    const fmt = (iso, opz) => new Date(iso + 'T12:00:00').toLocaleDateString(T.loc, opz);
    const quando = (e) => {
      const a = e.inizio, b = e.fine || e.inizio;
      if (a === b) return fmt(a, { day: 'numeric', month: 'long', year: 'numeric' });
      if (a.slice(0, 7) === b.slice(0, 7)) return `${Number(a.slice(8))}–${fmt(b, { day: 'numeric', month: 'long', year: 'numeric' })}`;
      return `${fmt(a, { day: 'numeric', month: 'long' })} – ${fmt(b, { day: 'numeric', month: 'long', year: 'numeric' })}`;
    };
    const p = (testo, stile) => Object.assign(document.createElement('p'), { textContent: testo, style: stile });
    griglia.replaceChildren(...scelti.map((e, i) => {
      const arrivo = futuri.includes(e);
      const evidenza = arrivo || (!futuri.length && i === 0);
      const c = document.createElement(e.url ? 'a' : 'div');
      if (e.url) { c.href = e.url; c.rel = 'noopener'; }
      c.style.cssText = `display: block; text-decoration: none; padding: 28px; border-radius: 20px; ${evidenza ? 'background: #c2410c; color: #ffffff' : 'background: #efefef; color: #111111'}`;
      const testa = arrivo
        ? p((EN ? 'Coming up · ' : 'In arrivo · ') + quando(e), 'margin: 0 0 10px; font-weight: 800; font-size: 18px; line-height: 1.3')
        : p(e.inizio.slice(0, 4), 'margin: 0 0 10px; font-weight: 800; font-size: 28px');
      c.append(testa, p(`${EN ? e.ruolo_en : e.ruolo_it}, ${e.evento}, ${EN ? e.luogo_en : e.luogo_it}`, 'margin: 0; font-weight: 500'));
      if (e.titolo) c.append(p(`«${e.titolo}»`, `margin: 10px 0 0; font-size: 14px; line-height: 1.45; ${evidenza ? 'color: #ffe6da' : 'color: #555555'}`));
      return c;
    }));
    const tit = $('interventi-titolo');
    if (tit) tit.textContent = futuri.length ? (EN ? 'Coming up and invited talks' : 'In arrivo e interventi su invito') : (EN ? 'Invited talks' : 'Interventi su invito');
  };


  // ------------------------------------------- collaborazioni (data/collaborazioni.json)
  const disegnaCollab = (d) => {
    const g = { europa: $('collab-punti-europa'), mondo: $('collab-punti-mondo') };
    if (!g.europa || !g.mondo || !d || !Array.isArray(d.citta)) return;
    const ns = 'http://www.w3.org/2000/svg';
    const info = $('collab-info');
    const max = Math.max(...d.citta.map((c) => c.lavori));
    [...d.citta].sort((a, b) => b.lavori - a.lavori).forEach((c) => {
      const scala = c.mappa === 'mondo' ? 0.6 : 1;
      const k = document.createElementNS(ns, 'circle');
      k.setAttribute('cx', c.x); k.setAttribute('cy', c.y);
      k.setAttribute('r', ((4 + 18 * Math.sqrt(c.lavori / max)) * scala).toFixed(1));
      k.setAttribute('fill', '#111111'); k.setAttribute('fill-opacity', '0.55');
      k.setAttribute('stroke', '#fdfdfd'); k.setAttribute('stroke-width', '1');
      k.style.cursor = 'pointer';
      const testo = `${EN ? c.city : c.citta} · ${c.lavori} ${c.lavori === 1 ? (EN ? 'joint paper' : 'lavoro in comune') : (EN ? 'joint papers' : 'lavori in comune')}`;
      const t = document.createElementNS(ns, 'title'); t.textContent = testo; k.append(t);
      const mostra = () => { info.textContent = testo; k.setAttribute('fill', '#f2540e'); k.setAttribute('fill-opacity', '0.9'); };
      k.addEventListener('pointerenter', mostra);
      k.addEventListener('click', mostra);
      k.addEventListener('pointerleave', () => { k.setAttribute('fill', '#111111'); k.setAttribute('fill-opacity', '0.55'); });
      g[c.mappa].append(k);
    });
    // Messina: la casa, un quadratino arancio
    const casa = document.createElementNS(ns, 'rect');
    Object.entries({ x: 515, y: 529, width: 10, height: 10, fill: '#f2540e' }).forEach(([a, v]) => casa.setAttribute(a, v));
    const tc = document.createElementNS(ns, 'title'); tc.textContent = 'Messina'; casa.append(tc);
    g.europa.append(casa);
    if (EN && info) info.textContent = 'Hover over a dot to see the city.';
  };


  // ------------------------------------------------- tema chiaro / scuro
  (() => {
    const b = $('tema-btn');
    if (!b) return;
    const radice = document.documentElement;
    const scuro = () => radice.dataset.tema ? radice.dataset.tema === 'scuro' : matchMedia('(prefers-color-scheme: dark)').matches;
    const etichetta = () => {
      const s = scuro();
      const t = s ? (EN ? 'Light theme' : 'Tema chiaro') : (EN ? 'Dark theme' : 'Tema scuro');
      b.setAttribute('aria-label', t); b.title = t; b.setAttribute('aria-pressed', String(s));
    };
    b.addEventListener('click', () => {
      radice.dataset.tema = scuro() ? 'chiaro' : 'scuro';
      try { localStorage.setItem('tema', radice.dataset.tema); } catch (e) { /* anteprime */ }
      etichetta();
    });
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', etichetta);
    etichetta();
  })();

  // ------------------------------------------- indice laterale (schermi larghi)
  (() => {
    const voci = [...document.querySelectorAll('header, section, footer[id]')].map((el, n) => {
      const e = [...el.querySelectorAll('p, h1 > span')].find((x) => /^\d\d\s—/.test(x.textContent.trim()));
      if (!e) return null;
      const [num, resto] = e.textContent.trim().split(/\s—\s/);
      if (!el.id) el.id = el.tagName === 'HEADER' ? 'n-inizio' : 'n-sez-' + num;
      return { el, num, nome: (resto || '').split(' · ')[0] };
    }).filter(Boolean);
    if (voci.length < 3) return;
    const nav = document.createElement('nav');
    nav.id = 'indice';
    nav.setAttribute('aria-label', EN ? 'Sections' : 'Sezioni');
    voci.forEach((v) => {
      const a = document.createElement('a');
      a.href = '#' + v.el.id;
      a.textContent = v.num;
      const s = document.createElement('span');
      s.textContent = v.nome;
      a.append(s);
      v.a = a;
      nav.append(a);
    });
    document.body.append(nav);
    let attiva = null;
    const aggiorna = () => {
      const y = innerHeight * 0.35;
      let cur = voci[0];
      voci.forEach((v) => { if (v.el.getBoundingClientRect().top <= y) cur = v; });
      if (cur === attiva) return;
      if (attiva) attiva.a.removeAttribute('aria-current');
      cur.a.setAttribute('aria-current', 'true');
      attiva = cur;
    };
    addEventListener('scroll', aggiorna, { passive: true });
    addEventListener('resize', aggiorna);
    aggiorna();
  })();

  // ------------------------------------------------- mappa dei congressi
  const disegnaMappa = (cv, luoghi) => {
    const per = cv.congressi_per_citta || {};
    const g = { europa: $('punti-europa'), mondo: $('punti-mondo') };
    if (!g.europa || !g.mondo) return;
    const ns = 'http://www.w3.org/2000/svg';
    const info = $('mappa-info');
    const voci = Object.entries(per).filter(([c]) => luoghi[c]).sort((p, q) => q[1] - p[1]);
    voci.reverse().forEach(([citta, n]) => {   // i più piccoli sopra
      const L = luoghi[citta];
      const c = document.createElementNS(ns, 'circle');
      const scala = L.mappa === 'mondo' ? 0.6 : 1;
      c.setAttribute('cx', L.x); c.setAttribute('cy', L.y);
      c.setAttribute('r', ((3 + 2.6 * Math.sqrt(n)) * scala).toFixed(1));
      c.setAttribute('fill', '#f2540e'); c.setAttribute('fill-opacity', '0.55');
      c.setAttribute('stroke', '#a1350a'); c.setAttribute('stroke-width', '1');
      c.style.cursor = 'pointer';
      const t = document.createElementNS(ns, 'title');
      const testo = `${citta} · ${n} ${n === 1 ? (EN ? 'contribution' : 'comunicazione') : (EN ? 'contributions' : 'comunicazioni')}`;
      t.textContent = testo; c.append(t);
      const mostra = () => { info.textContent = testo; c.setAttribute('fill-opacity', '0.9'); };
      c.addEventListener('pointerenter', mostra);
      c.addEventListener('click', mostra);
      c.addEventListener('pointerleave', () => c.setAttribute('fill-opacity', '0.55'));
      g[L.mappa].append(c);
    });
    const nc = voci.length;
    if ($('mappa-titolo')) $('mappa-titolo').textContent = EN ? `In person in ${nc} cities.` : `In presenza in ${nc} città.`;
    if ($('mappa-testo') && Number.isFinite(cv.congressi_online)) $('mappa-testo').textContent = EN
      ? `Each dot is a place where I presented: the bigger it is, the more contributions. Another ${cv.congressi_online} were online.`
      : `Ogni punto è un luogo in cui ho presentato: più è grande, più comunicazioni. Altre ${cv.congressi_online} sono state online.`;
    if (EN && info) info.textContent = 'Hover over a dot to see the city.';
  };

  carica('pubblicazioni.json').then((d) => { datiPub = d; disegnaPubblicazioni(d); graficoAnni(); graficoTemi(); }).catch(() => {});
  carica('collaborazioni.json').then(disegnaCollab).catch(() => {});
  carica('eventi.json').then(disegnaEventi).catch(() => {});
  carica('temi.json').then((t) => { datiTemi = t.temi; graficoTemi(); }).catch(() => {});
  carica('cv.json').then((cv) => {
    datiCV = cv; disegnaCV(cv); graficoAnni();
    return carica('luoghi.json').then((l) => disegnaMappa(cv, l));
  }).catch(() => {});
}
