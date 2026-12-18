// Génère le PDF des propositions d'objets (A4 paysage).
const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'objets.html')); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'Mandat-Zero-objets-equipe.pdf'), width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true }); await b.close(); })();
