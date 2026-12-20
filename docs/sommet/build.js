// Sommet des 348 : carte de délégué (recto/verso, PNG + PDF 86×124 mm) et médaille (PNG).
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2600, height: 2000 } });
  await p.goto('file://' + path.join(__dirname, 'sommet.html')); await p.evaluate(() => document.fonts.ready);
  fs.mkdirSync(path.join(__dirname, 'images'), { recursive: true });
  const shots = { b1: 'carte-delegue-recto', b2: 'carte-delegue-verso', m1: 'medaille-avers', m2: 'medaille-revers', m3: 'medaille-ruban', hero: 'sommet-carte-et-medaille' };
  for (const [id, n] of Object.entries(shots)) await (await p.$('#' + id)).screenshot({ path: path.join(__dirname, 'images', n + '.png'), omitBackground: id[0] === 'm' || id[0] === 'b' });
  // PDF imprimeur : 86×124 mm, 2 pages
  const pdf = await b.newPage(); await pdf.goto('file://' + path.join(__dirname, 'sommet.html')); await pdf.evaluate(() => document.fonts.ready);
  await pdf.evaluate(() => { const r = document.getElementById('b1'), v = document.getElementById('b2');
    document.body.innerHTML = ''; document.body.style.background = 'none';
    for (const e of [r, v]) { const w = document.createElement('div'); w.style.cssText = 'width:86mm;height:124mm;overflow:hidden;page-break-after:always';
      e.style.transform = 'scale(' + (86 / 25.4 * 96 / 860) + ')'; e.style.transformOrigin = 'top left'; e.style.borderRadius = '0'; w.appendChild(e); document.body.appendChild(w); }
    const st = document.createElement('style'); st.textContent = '@page{size:86mm 124mm;margin:0}'; document.head.appendChild(st); });
  await pdf.pdf({ path: path.join(__dirname, 'Carte-delegue-Sommet-348-86x124.pdf'), width: '86mm', height: '124mm', printBackground: true });
  await b.close(); console.log('ok');
})();
