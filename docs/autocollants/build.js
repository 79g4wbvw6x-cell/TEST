// Planche d'autocollants : aperçu PNG + PDF imprimeur (A4, contour de découpe magenta).
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const url = 'file://' + path.join(__dirname, 'planche.html');
  const p = await b.newPage({ viewport: { width: 1240, height: 1754 }, deviceScaleFactor: 2 });
  await p.goto(url); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
  await (await p.$('#sheet')).screenshot({ path: path.join(__dirname, 'Mandat-Zero-autocollants-apercu.png') });
  const q = await b.newPage(); await q.goto(url + '#print'); await q.evaluate(() => document.fonts.ready);
  await q.addStyleTag({ content: '@page{size:210mm 297mm;margin:0}body{background:#fff}' });
  await q.pdf({ path: path.join(__dirname, 'Mandat-Zero-autocollants-A4-imprimeur.pdf'), width: '210mm', height: '297mm', printBackground: true, scale: 210 / 25.4 * 96 / 1240 });
  await b.close(); console.log('ok');
})();
