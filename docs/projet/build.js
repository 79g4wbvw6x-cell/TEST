// Génère le dossier de la réunion des associés à partir de la feuille de style du dossier de lancement.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const d = __dirname, dos = path.join(d, '..', 'dossier'), r = f => fs.readFileSync(f, 'utf8');
const foot = '<div class="foot"><span>Mandat Zéro · Le projet</span><span class="n"></span></div>';
let i = 0;
const body = r(path.join(d, 'pages.html')).replace(/<!--F-->/g, foot)
  .replace(/<div class="kicker">\d+ — /g, () => `<div class="kicker">${String(++i).padStart(2, '0')} — `);
const out = path.join(dos, 'projet.html');
fs.writeFileSync(out, r(path.join(dos, 'head.html')) + body + r(path.join(dos, 'tail.html')));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + out); await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => { const f = s.querySelector('.foot'); const lim = f ? f.getBoundingClientRect().top : s.getBoundingClientRect().bottom; let m = 0; s.querySelectorAll(':scope > *:not(.foot):not(.meta)').forEach(e => m = Math.max(m, e.getBoundingClientRect().bottom)); return `p${i + 1}:${Math.round(lim - m)}`; }).join(' ')));
  await p.pdf({ path: path.join(d, '..', 'MANDAT-ZERO-Projet-reunion-associes.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
