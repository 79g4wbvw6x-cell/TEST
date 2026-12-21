// Flyer partenaires (A5 recto verso, fond perdu 3 mm) : PDF RVB, PDF CMJN pour l'imprimeur et aperçus PNG.
// Les coordonnées se règlent par variables d'environnement, par exemple :
//   LIEN="https://mandatzero.fr/partenaires" EMAIL="contact@mandatzero.fr" SITE="mandatzero.fr" IMPRIMEUR="Exaprint, Montpellier" node build.js
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const { execFileSync } = require('child_process');
const LIEN = process.env.LIEN || 'https://mandatzero.fr', EMAIL = process.env.EMAIL || 'contact@mandatzero.fr', SITE = process.env.SITE || 'mandatzero.fr', IMPRIMEUR = process.env.IMPRIMEUR || '[imprimeur]';
let qr = '<div class="qr-vide">QR code<br>partenaires</div>';
if (LIEN) {
  const tmp = path.join(__dirname, '.qr.svg');
  execFileSync('python3', ['-c', `import segno; segno.make(${JSON.stringify(LIEN)}, error='m').save(${JSON.stringify(tmp)}, dark='#141B2D', light=None, border=0, xmldecl=False, omitsize=True)`]);
  qr = `<div class="qr">${fs.readFileSync(tmp, 'utf8')}</div>`; fs.unlinkSync(tmp);
}
const html = fs.readFileSync(path.join(__dirname, 'flyer.html'), 'utf8').replace('{{QR}}', qr).replace('{{EMAIL}}', EMAIL).replace('{{SITE}}', SITE).replace('{{IMPRIMEUR}}', IMPRIMEUR);
const page = path.join(__dirname, '.flyer-rendu.html'); fs.writeFileSync(page, html);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + page); await p.evaluate(() => document.fonts.ready);
  // contrôle : aucun bloc du verso ne doit chevaucher le bas de page
  console.log(await p.evaluate(() => { const s = document.querySelectorAll('.page')[1]; const end = s.querySelector('.end').getBoundingClientRect().top; const som = s.querySelector('.sommet').getBoundingClientRect().bottom; return `marge avant le bas du verso : ${Math.round(end - som)} px`; }));
  const rgb = path.join(__dirname, 'Mandat-Zero-flyer-partenaires-A5-impression-RVB.pdf');
  await p.pdf({ path: rgb, width: '154mm', height: '216mm', printBackground: true, preferCSSPageSize: true });
  const p2 = await b.newPage({ deviceScaleFactor: 3, viewport: { width: 582, height: 816 } });
  await p2.goto('file://' + page); await p2.evaluate(() => document.fonts.ready);
  for (const [i, el] of (await p2.$$('.page')).entries()) { const bb = await el.boundingBox(); const bl = 3 / 25.4 * 96; await p2.screenshot({ path: path.join(__dirname, `apercu-flyer-partenaires-${i ? 'verso' : 'recto'}.png`), clip: { x: bb.x + bl, y: bb.y + bl, width: bb.width - 2 * bl, height: bb.height - 2 * bl }, fullPage: true }); }
  await b.close(); fs.unlinkSync(page);
  execFileSync('gs', ['-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite', '-dPDFSETTINGS=/prepress', '-sColorConversionStrategy=CMYK', '-dProcessColorModel=/DeviceCMYK', '-dAutoRotatePages=/None', '-sOutputFile=' + rgb.replace('RVB', 'CMJN'), rgb]);
})();
