/* Filtri della pagina Pubblicazioni: l'elenco è già scritto nella pagina,
   qui si nascondono soltanto le voci che non corrispondono. */
(() => {
  const $ = (id) => document.getElementById(id);
  const testo = $('f-testo'), anno = $('f-anno'), rivista = $('f-rivista'), oa = $('f-oa'), tema = $('f-tema');
  const voci = [...document.querySelectorAll('li[data-testo]')];
  const gruppi = [...document.querySelectorAll('[data-gruppo]')];
  const conteggio = $('conteggio'), vuoto = $('vuoto');
  const modello = conteggio.dataset.modello || '{n} / {t}';
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

  // i filtri restano nell'indirizzo, così una ricerca si può condividere
  const qs = new URLSearchParams(location.search);
  if (qs.get('q')) testo.value = qs.get('q');
  if (qs.get('anno')) anno.value = qs.get('anno');
  if (tema && qs.get('tema')) tema.value = qs.get('tema');
  if (qs.get('rivista')) rivista.value = qs.get('rivista');
  if (oa && qs.get('oa') === '1') oa.checked = true;

  const applica = () => {
    const parole = norm(testo.value.trim()).split(/\s+/).filter(Boolean);
    let n = 0;
    voci.forEach((v) => {
      const ok = (!anno.value || v.dataset.anno === anno.value)
        && (!rivista.value || v.dataset.rivista === rivista.value)
        && (!tema || !tema.value || (' ' + v.dataset.temi + ' ').includes(' ' + tema.value + ' '))
        && (!oa || !oa.checked || v.dataset.oa === '1')
        && parole.every((p) => norm(v.dataset.testo).includes(p));
      v.hidden = !ok;
      if (ok) n++;
    });
    gruppi.forEach((g) => { g.hidden = !g.querySelector('li:not([hidden])'); });
    conteggio.textContent = modello.replace('{n}', n).replace('{t}', voci.length);
    vuoto.style.display = n ? 'none' : 'block';
    const p = new URLSearchParams();
    if (testo.value.trim()) p.set('q', testo.value.trim());
    if (anno.value) p.set('anno', anno.value);
    if (rivista.value) p.set('rivista', rivista.value);
    if (tema && tema.value) p.set('tema', tema.value);
    document.querySelectorAll('.tema').forEach((b) => b.setAttribute('aria-pressed', String(!!tema && b.dataset.tema === tema.value)));
    if (oa && oa.checked) p.set('oa', '1');
    try { history.replaceState(null, '', p.toString() ? '?' + p : location.pathname); } catch (e) { /* anteprime */ }
  };
  [testo, anno, rivista, oa, tema].forEach((el) => el && el.addEventListener('input', applica));
  // clic su un'etichetta: filtra per quel tema (un secondo clic lo toglie)
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.tema');
    if (!b || !tema) return;
    tema.value = tema.value === b.dataset.tema ? '' : b.dataset.tema;
    applica();
    document.getElementById('filtri').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  if (oa) oa.addEventListener('change', applica);
  applica();
})();
