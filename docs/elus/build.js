// Génère le dossier élus (A4) et le flyer élus (A5 recto verso, fond perdu 3 mm) dans ce dossier.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const { execFileSync } = require('child_process');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const check = async () => console.log((await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => { const f = s.querySelector('.foot,.legal'); const lim = f ? f.getBoundingClientRect().top : s.getBoundingClientRect().bottom; let m = 0; s.querySelectorAll(':scope > *:not(.foot):not(.legal)').forEach(e => { const r = e.getBoundingClientRect(); if (getComputedStyle(e).position !== 'absolute') m = Math.max(m, r.bottom); }); return `p${i + 1}:${Math.round(lim - m)}`; }))).join(' '));
  await p.goto('file://' + path.join(__dirname, 'dossier.html')); await p.evaluate(() => document.fonts.ready); await check();
  await p.pdf({ path: path.join(__dirname, 'Mandat-Zero-dossier-elus.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await p.goto('file://' + path.join(__dirname, 'flyer.html')); await p.evaluate(() => document.fonts.ready); await check();
  const rgb = path.join(__dirname, 'Mandat-Zero-flyer-elus-A5-impression-RVB.pdf');
  await p.pdf({ path: rgb, width: '154mm', height: '216mm', printBackground: true, preferCSSPageSize: true });
  const p2 = await b.newPage({ deviceScaleFactor: 3, viewport: { width: 582, height: 816 } });
  await p2.goto('file://' + path.join(__dirname, 'flyer.html')); await p2.evaluate(() => document.fonts.ready);
  for (const [i, el] of (await p2.$$('.page')).entries()) { const bb = await el.boundingBox(); const bl = 3 / 25.4 * 96; await p2.screenshot({ path: path.join(__dirname, `apercu-flyer-elus-${i ? 'verso' : 'recto'}.png`), clip: { x: bb.x + bl, y: bb.y + bl, width: bb.width - 2 * bl, height: bb.height - 2 * bl }, fullPage: true }); }
  await b.close();
  execFileSync('gs', ['-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite', '-dPDFSETTINGS=/prepress', '-sColorConversionStrategy=CMYK', '-dProcessColorModel=/DeviceCMYK', '-dAutoRotatePages=/None', '-sOutputFile=' + rgb.replace('RVB', 'CMJN'), rgb]);
})();
