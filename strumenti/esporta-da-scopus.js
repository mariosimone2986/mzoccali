// Esporta l'elenco dei documenti dalla pagina autore di Scopus.
// Uso: dal computer dell'ufficio (rete di ateneo) apra
//   https://www.scopus.com/authid/detail.uri?authorId=54975058100
// poi apra la console del browser (F12 → Console), incolli questo testo e premi Invio.
// Il browser scarica scopus_documenti.json: lo carichi nella cartella data/ del repository.
(async () => {
  const id = '54975058100';
  const j = { items: [], metadata: { totalCount: 0 } };
  do {  // Scopus dà al massimo 200 documenti per richiesta
    const r = await fetch(`/gateway/author-profile-api/authors/${id}/documents?itemCount=200&offset=${j.items.length}&sort=PUBLICATION_DATE&direction=DESC`, { credentials: 'include' });
    if (!r.ok) { console.error('Scopus non ha risposto (' + r.status + '): è sulla rete di ateneo e ha aperto la pagina autore?'); return; }
    const parte = await r.json();
    j.items.push(...parte.items);
    j.metadata.totalCount = parte.metadata.totalCount;
    if (!parte.items.length) break;
  } while (j.items.length < j.metadata.totalCount);
  const sr = (d) => d.sourceRelationship || {};
  const voci = j.items.map((d) => [
    d.documentId, d.documentType, d.publicationDate, d.publicationStage, d.isOpenAccess ? 1 : 0, d.citationCount,
    d.doi || '', (d.source && d.source.title) || '', sr(d).volume || '', sr(d).issue || '', sr(d).articleNumber || '',
    [sr(d).pageFirst, sr(d).pageLast].filter(Boolean).join('-'), (d.titles || [''])[0],
    d.authors.map((a) => (a.initials || '') + ' ' + a.familyName).join(', ') + (d.totalAuthors > d.authors.length ? ' et al.' : ''),
  ]);
  const cit = voci.map((v) => v[5]).sort((a, b) => b - a);
  const out = {
    fonte: 'Scopus, pagina autore ' + id, letto: new Date().toISOString().slice(0, 10),
    documenti: j.metadata.totalCount, citazioni: cit.reduce((a, b) => a + b, 0),
    h_index: cit.filter((c, i) => c >= i + 1).length,
    campi: ['id', 'tipo', 'data', 'stadio', 'oa', 'citazioni', 'doi', 'fonte', 'volume', 'numero', 'articolo', 'pagine', 'titolo', 'autori'],
    voci,
  };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(out)], { type: 'application/json' }));
  a.download = 'scopus_documenti.json';
  a.click();
  console.log(`Pronto: ${out.documenti} documenti, ${out.citazioni} citazioni, h-index ${out.h_index}.`);
})();
