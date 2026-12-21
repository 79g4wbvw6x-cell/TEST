// Livret « Comment ça marche » : 24 pages A5.
// Usage : LIEN=… EMAIL=… SITE=… IMPRIMEUR=… node build.js
// Produit :
//   Mandat-Zero-livret-A5-imprimeur-CMJN.pdf  (pages A5 dans l'ordre, fond perdu 3 mm, pour un imprimeur : piqûre à cheval)
//   Mandat-Zero-livret-A5-imprimeur-RVB.pdf   (même fichier en RVB, aussi pour lire à l'écran)
//   Mandat-Zero-livret-A4-a-imprimer-soi-meme.pdf (feuilles A4 déjà imposées : recto verso, plier, agrafer)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const { execFileSync } = require('child_process');
const LIEN = process.env.LIEN || 'https://mandatzero.fr', EMAIL = process.env.EMAIL || 'contact@mandatzero.fr', SITE = process.env.SITE || 'mandatzero.fr', IMPRIMEUR = process.env.IMPRIMEUR || '[imprimeur]';
let qr = '<div class="qr">QR code d\'inscription</div>';
if (LIEN) {
  const f = path.join(__dirname, '.qr.svg');
  execFileSync('python3', ['-c', `import segno; segno.make(${JSON.stringify(LIEN)}, error='m').save(${JSON.stringify(f)}, dark='#141B2D', light=None, border=0, xmldecl=False, omitsize=True)`]);
  qr = `<div class="qrbox">${fs.readFileSync(f, 'utf8')}</div>`;
}
const src = fs.readFileSync(path.join(__dirname, 'livret.html'), 'utf8').replace('{{QR}}', qr).replace('{{EMAIL}}', EMAIL).replace('{{SITE}}', SITE).replace('{{IMPRIMEUR}}', IMPRIMEUR);
const tmp = path.join(__dirname, '.livret.html'); fs.writeFileSync(tmp, src);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const render = async (home, out, w, h) => {
    await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready);
    if (home) await p.evaluate(() => document.body.classList.add('home'));
    // contrôle : marge entre le contenu et le pied de page, en px (négatif = débordement)
    const m = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => { const f = s.querySelector('.foot'); const lim = f ? f.getBoundingClientRect().top - 6 : s.getBoundingClientRect().bottom - 30; let mx = 0; s.querySelectorAll(':scope > *:not(.foot)').forEach(e => { mx = Math.max(mx, e.getBoundingClientRect().bottom); }); return `${i + 1}:${Math.round(lim - mx)}`; }));
    console.log(home ? 'maison' : 'imprimeur', m.join(' '));
    await p.pdf({ path: out, width: w, height: h, printBackground: true, preferCSSPageSize: true });
  };
  const rgb = path.join(__dirname, 'Mandat-Zero-livret-A5-imprimeur-RVB.pdf');
  await render(false, rgb, '154mm', '216mm');
  const a5 = path.join(__dirname, '.a5-maison.pdf');
  await render(true, a5, '148mm', '210mm');
  // aperçus
  const p2 = await b.newPage({ deviceScaleFactor: 1.5, viewport: { width: 600, height: 900 } });
  await p2.goto('file://' + tmp); await p2.evaluate(() => document.fonts.ready);
  fs.mkdirSync(path.join(__dirname, 'apercus'), { recursive: true });
  for (const [i, el] of (await p2.$$('.page')).entries()) { const bb = await el.boundingBox(); const bl = 3 / 25.4 * 96; await p2.screenshot({ path: path.join(__dirname, 'apercus', `page-${String(i + 1).padStart(2, '0')}.png`), clip: { x: bb.x + bl, y: bb.y + bl, width: bb.width - 2 * bl, height: bb.height - 2 * bl }, fullPage: true }); }
  await b.close();
  execFileSync('gs', ['-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite', '-dPDFSETTINGS=/prepress', '-sColorConversionStrategy=CMYK', '-dProcessColorModel=/DeviceCMYK', '-dAutoRotatePages=/None', '-sOutputFile=' + rgb.replace('RVB', 'CMJN'), rgb]);
  execFileSync('python3', [path.join(__dirname, 'imposer.py'), a5, path.join(__dirname, 'Mandat-Zero-livret-A4-a-imprimer-soi-meme.pdf')], { stdio: 'inherit' });
  fs.unlinkSync(a5); fs.unlinkSync(tmp); fs.rmSync(path.join(__dirname, '.qr.svg'), { force: true });
})();
