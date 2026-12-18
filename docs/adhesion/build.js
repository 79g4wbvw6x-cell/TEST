// Bulletin d'adhésion, charte du bénévole, autorisation parentale (A4, 4 pages).
// Usage : COTIS_ACTIF="10 €" COTIS_BIENFAITEUR="50 €" SAISON="2026-2027" EMAIL=… SITE=… REFERENT=… node build.js
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const v = { SAISON: process.env.SAISON || '2026-2027', COTIS_ACTIF: process.env.COTIS_ACTIF || '______ €', COTIS_BIENFAITEUR: process.env.COTIS_BIENFAITEUR || '______ €', EMAIL: process.env.EMAIL || '[adresse e-mail]', SITE: process.env.SITE || '[site internet]', REFERENT: process.env.REFERENT || '[nom et téléphone du référent]' };
let s = fs.readFileSync(path.join(__dirname, 'adhesion.html'), 'utf8');
for (const [k, x] of Object.entries(v)) s = s.split(`{{${k}}}`).join(x);
const tmp = path.join(__dirname, '.adhesion.html'); fs.writeFileSync(tmp, s);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready);
  console.log((await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => { const f = s.querySelector('.cut') || s.querySelector('.foot'); const lim = f.getBoundingClientRect().top - 4; let m = 0; s.querySelectorAll(':scope > *:not(.foot):not(.cut)').forEach(e => { m = Math.max(m, e.getBoundingClientRect().bottom); }); return `p${i + 1}:${Math.round(lim - m)}`; }))).join(' '));
  await p.pdf({ path: path.join(__dirname, 'Mandat-Zero-bulletin-adhesion.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  const p2 = await b.newPage({ deviceScaleFactor: 1.2, viewport: { width: 794, height: 1123 } });
  await p2.goto('file://' + tmp); await p2.evaluate(() => document.fonts.ready);
  for (const [i, el] of (await p2.$$('.page')).entries()) await el.screenshot({ path: path.join(__dirname, `.apercu-${i + 1}.png`) });
  await b.close(); fs.unlinkSync(tmp);
})();
