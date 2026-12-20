// Surprises : affiche « 348 », cartes de niveau, planche d'autocollants (PNG + PDF).
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 3600, height: 2000 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(__dirname, 'surprises.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const out = path.join(__dirname, 'images'); fs.mkdirSync(out, { recursive: true });
  const shots = { poster: 'affiche-348', k1: 'carte-1-curieux', k2: 'carte-2-engage', k3: 'carte-3-acteur', k4: 'carte-4-mandat-zero', k0: 'carte-dos', stk: 'planche-autocollants' };
  for (const [id, n] of Object.entries(shots)) await (await p.$('#' + id)).screenshot({ path: path.join(out, n + '.png'), omitBackground: id[0] === 'k' });
  await (await p.$('.cards')).screenshot({ path: path.join(out, 'cartes-ensemble.png'), omitBackground: true });
  await b.close(); console.log('ok');
})();
