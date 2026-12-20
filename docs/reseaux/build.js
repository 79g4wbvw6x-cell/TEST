// Kit Instagram : carrousel 1080×1350 (8 visuels) et stories 1080×1920 (3 visuels), en PNG.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1200, height: 2000 } });
  await p.goto('file://' + path.join(__dirname, 'kit.html')); await p.evaluate(() => document.fonts.ready);
  for (const d of ['carrousel', 'stories']) fs.mkdirSync(path.join(__dirname, d), { recursive: true });
  for (const el of await p.$$('.s')) { const id = await el.getAttribute('id'); const dir = id[0] === 'c' ? 'carrousel' : 'stories'; await el.screenshot({ path: path.join(__dirname, dir, `${dir}-${id.slice(1)}.png`) }); }
  await b.close(); console.log('ok');
})();
