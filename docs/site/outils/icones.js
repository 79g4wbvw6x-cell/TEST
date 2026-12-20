const { chromium } = require('playwright'); const fs = require('fs');
const path = require('path'), D = path.resolve(__dirname, '../../../site') + '/', G = require('os').tmpdir() + '/';
fs.writeFileSync(G + 'blank.html', '<!doctype html><html><body></body></html>');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const svg = fs.readFileSync(D + 'favicon.svg', 'utf8');
  for (const [n, s, full] of [['favicon-32.png', 32], ['apple-touch-icon.png', 180, 1], ['icon-192.png', 192, 1], ['icon-512.png', 512, 1]]) {
    // icônes pleine surface (iOS et Android arrondissent eux-mêmes)
    const src = full ? svg.replace('rx="14"', 'rx="0"').replace('viewBox="-32 -38 64 64"', 'viewBox="-35 -41 70 70"').replace('x="-32" y="-38" width="64" height="64"', 'x="-35" y="-41" width="70" height="70"') : svg;
    await p.setViewportSize({ width: s, height: s });
    await p.setContent(`<style>html,body{margin:0;background:transparent}svg{display:block;width:${s}px;height:${s}px}</style>${src}`);
    await p.screenshot({ path: D + n, omitBackground: true });
  }
  // image de partage 1200 x 630
  const ROWS = [24, 28, 32, 36, 40, 44, 46, 48, 50]; let dots = '', i = 0;
  ROWS.forEach((n, ri) => { for (let k = 0; k < n; k++, i++) { const a = Math.PI - Math.PI * k / (n - 1), rr = 150 + 270 * ri / 8; const x = 600 + rr * 1.02 * Math.cos(a), y = 600 - rr * .92 * Math.sin(a); const me = i === 140; dots += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${me ? 7 : 4.6}" fill="${me ? '#FFF0CD' : 'rgba(244,239,228,.42)'}"/>`; if (me) dots += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="60" fill="url(#g)"/>`; } });
  await p.setViewportSize({ width: 1200, height: 630 });
  
  await p.goto('file://' + G + 'blank.html'); await p.setContent(`<style>@font-face{font-family:Geist;font-weight:500;src:url(file://${D}fonts/geist-sans-latin-500-normal.woff2)}html,body{margin:0}body{width:1200px;height:630px;background:radial-gradient(70% 70% at 50% 75%,#151c30,#0A0D16 70%);position:relative;overflow:hidden;font-family:Geist}
  svg.h{position:absolute;inset:0}.t{position:absolute;left:0;right:0;top:64px;text-align:center;color:#F4EFE4;font-weight:500;font-size:76px;letter-spacing:-.05em;line-height:1}.t span{color:#8E93A3}
  .l{position:absolute;left:56px;top:52px;width:46px}</style>
  <svg class="h" viewBox="0 0 1200 630"><defs><radialGradient id="g"><stop offset="0" stop-color="rgba(255,238,196,.9)"/><stop offset=".25" stop-color="rgba(216,188,122,.45)"/><stop offset="1" stop-color="rgba(216,188,122,0)"/></radialGradient></defs>${dots}</svg>
  <div class="t">Ta place <span>t'attend.</span></div>`);
  await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
  await p.screenshot({ path: G + 'partage.png' });
  await b.close();
})();
