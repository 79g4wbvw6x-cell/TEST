// Flyer A5 recto verso pour l'impression : 148 × 210 mm + 3 mm de fond perdu, sans traits de coupe.
// Usage : node build-flyer.js            → ../flyer/Mandat-Zero-flyer-A5-impression-RVB.pdf (+ aperçus PNG)
// Le lien d'inscription se règle ci-dessous : tant qu'il est vide, un emplacement réservé remplace le QR code.
const LIEN = process.env.LIEN || 'https://mandatzero.fr';
const IMPRIMEUR = process.env.IMPRIMEUR || '[imprimeur]';
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const { seats, DOT } = require('./symbol.js');

const F = (f) => 'file://' + path.join(__dirname, 'fonts', f);
const read = (p) => fs.readFileSync(path.join(__dirname, '..', p), 'utf8').replace(/ width="\d+" height="\d+"/, '');

// Grand hémicycle de 348 sièges, avec des sièges dorés répartis de gauche à droite.
function chamber({ color, gold, op = 1, goldSet = [] }) {
  const rows = [24, 28, 32, 36, 40, 44, 46, 48, 50], rin = 110, rout = 330, dot = 8.6;
  const s = seats(rows, rin, rout);
  const pad = dot + 2, W = 2 * (rout + pad), H = rout + 2 * pad;
  return `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg">` + s.map((p) => {
    const g = goldSet.some(([r, k]) => r === p.row && k === p.k);
    return `<circle cx="${(rout + pad + p.x).toFixed(1)}" cy="${(rout + pad + p.y).toFixed(1)}" r="${dot}" fill="${g ? gold : color}" opacity="${g ? 1 : op}"/>`;
  }).join('') + '</svg>';
}

let qr = '<div class="qr-vide"><span>QR code<br>d\'inscription</span></div>';
if (LIEN) {
  execFileSync('python3', ['-c', `import segno; segno.make(${JSON.stringify(LIEN)}, error='m').save(${JSON.stringify(path.join(__dirname, '.qr.svg'))}, dark='#141B2D', light=None, border=0, xmldecl=False, omitsize=True)`]);
  qr = `<div class="qr">${fs.readFileSync(path.join(__dirname, '.qr.svg'), 'utf8')}</div>`;
}

const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face{font-family:G;src:url('${F('geist-sans-latin-400-normal.woff2')}');font-weight:400}
@font-face{font-family:G;src:url('${F('geist-sans-latin-500-normal.woff2')}');font-weight:500}
@font-face{font-family:G;src:url('${F('geist-sans-latin-600-normal.woff2')}');font-weight:600}
@font-face{font-family:G;src:url('${F('geist-sans-latin-700-normal.woff2')}');font-weight:700}
@font-face{font-family:IS;font-style:italic;src:url('${F('instrument-serif-latin-400-italic.woff2')}')}
@font-face{font-family:IS;font-style:normal;src:url('${F('instrument-serif-latin-400-normal.woff2')}')}
@page{size:154mm 216mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#141B2D;--ink2:#1E2740;--paper:#F7F3EA;--paper2:#EEE7D6;--gold:#B08A3E;--goldD:#86661F;--goldL:#D8BC7A;--stone:#6F6A5C;--mist:#B9BCC7;--line:#D9D0BC}
body{font-family:G,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:154mm;height:216mm;position:relative;overflow:hidden;page-break-after:always}
.safe{position:absolute;left:11mm;right:11mm;top:11mm;bottom:11mm}
em{font-family:IS,serif;font-style:italic;font-weight:400}
/* Recto */
.recto{background:var(--ink);color:var(--paper)}
.recto .logo{width:58mm}
.recto .tag{position:absolute;right:0;top:2.2mm;font-size:6.6pt;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--goldL)}
.recto .ch{position:absolute;left:-6mm;right:-6mm;top:24mm}
.recto h1{position:absolute;left:0;right:0;top:112mm;font-weight:600;font-size:37pt;line-height:.98;letter-spacing:-.035em}
.recto h1 em{display:block;color:var(--goldL);font-size:47pt;letter-spacing:-.01em;line-height:1}
.recto .lead{position:absolute;left:0;width:112mm;top:152mm;font-size:10.4pt;line-height:1.45;color:#D5D7DE}
.recto .lead b{color:var(--paper);font-weight:600}
.pills{position:absolute;left:0;bottom:0;display:flex;gap:2mm}
.pill{border:.35mm solid var(--goldL);color:var(--paper);border-radius:10mm;padding:1.3mm 3.4mm;font-size:7.6pt;font-weight:500}
.turn{position:absolute;right:0;bottom:1mm;font-size:7.6pt;color:var(--mist)}
/* Verso */
.verso{background:var(--paper);color:var(--ink)}
.verso h2{font-weight:600;font-size:22pt;letter-spacing:-.03em;line-height:1}
.verso h2 em{color:var(--goldD);font-size:27pt}
.kick{font-size:6.6pt;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--goldD)}
.steps{display:grid;grid-template-columns:1fr 1fr;gap:4.2mm 5mm;margin-top:5mm}
.step{border-top:.5mm solid var(--ink);padding-top:2.4mm}
.step .n{font-family:IS,serif;font-style:italic;font-size:19pt;color:var(--goldD);line-height:1}
.step h3{font-weight:600;font-size:11.5pt;letter-spacing:-.01em;margin:.6mm 0 1.2mm}
.step p{font-size:8.3pt;line-height:1.42;color:#2E3445}
.chips{display:flex;flex-wrap:wrap;gap:1.2mm;margin-top:1.8mm}
.chip{background:var(--white,#FFFDF8);border:.3mm solid var(--line);border-radius:6mm;padding:.7mm 2.2mm;font-size:6.8pt;font-weight:500}
.chip b{color:var(--goldD);font-weight:700}
.band{margin-top:5mm;background:var(--ink);color:var(--paper);border-radius:3mm;padding:4mm 4.5mm;display:grid;grid-template-columns:30mm 1fr 1fr 1fr;gap:3.5mm;align-items:start}
.band .t{font-weight:600;font-size:13pt;letter-spacing:-.02em;line-height:1.02}
.band .t em{color:var(--goldL);font-size:16pt}
.band .i{font-size:7.6pt;line-height:1.38;color:#D5D7DE}
.band .i b{display:block;color:var(--goldL);font-size:8.4pt;font-weight:600;margin-bottom:.6mm}
.bottom{margin-top:6mm;display:grid;grid-template-columns:1fr 57mm;gap:5mm;align-items:stretch}
.senat{display:flex;gap:3.5mm;align-items:center}
.senat .big{font-family:IS,serif;font-size:42pt;line-height:.9;color:var(--goldD)}
.senat p{font-size:8.2pt;line-height:1.4}
.senat p b{font-weight:600}
.cta{background:#FFFDF8;border:.4mm solid var(--gold);border-radius:3mm;padding:3.2mm;display:flex;gap:3mm;align-items:center}
.cta .txt{font-size:7.4pt;line-height:1.35}
.cta .txt b{display:block;white-space:nowrap;font-size:10pt;font-weight:600;letter-spacing:-.01em;margin-bottom:.8mm}
.qr,.qr-vide{width:20mm;height:20mm;flex:none}
.qr svg{width:100%;height:100%}
.qr-vide{border:.35mm dashed var(--stone);display:flex;align-items:center;justify-content:center;text-align:center;font-size:5.6pt;color:var(--stone)}
.elus{margin-top:3.5mm;font-size:7.6pt;line-height:1.4;color:#2E3445;border-left:.6mm solid var(--gold);padding-left:2.5mm}
.elus b{font-weight:600}
.legal{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;font-size:5.6pt;color:var(--stone);border-top:.25mm solid var(--line);padding-top:1.6mm}
</style></head><body>

<section class="page recto"><div class="safe">
  <img class="logo" src="data:image/svg+xml;utf8,${encodeURIComponent(read('logos/logo-horizontal/logo-horizontal-inverse.svg'))}">
  <div class="tag">Association transpartisane</div>
  <div class="ch">${chamber({ color: '#F7F3EA', gold: '#D8BC7A', op: 0.9, goldSet: [[1, 4], [4, 21], [7, 38], [2, 26], [6, 12], [0, 18], [8, 46]] })}</div>
  <h1>Entre en politique<em>sans piston.</em></h1>
  <p class="lead">Des <b>missions</b> de 5 minutes à une journée. Des <b>points</b>, des <b>niveaux</b>, des <b>badges</b>. Et des portes qui s'ouvrent : un café avec un élu, une immersion, un stage… <b>jusqu'au Sénat.</b></p>
  <div class="pills"><span class="pill">16 – 25 ans</span><span class="pill">Gratuit</span><span class="pill">Tous les bords</span></div>
  <div class="turn">Retourne le flyer →</div>
</div></section>

<section class="page verso"><div class="safe">
  <div class="kick">Mandat Zéro · Le réseau de ceux qui n'en ont pas</div>
  <h2 style="margin-top:2mm">Comment ça <em>marche.</em></h2>
  <div class="steps">
    <div class="step"><div class="n">1</div><h3>Fais des missions</h3><p>Près de chez toi ou depuis ton téléphone : assister au conseil municipal, donner ton avis sur une consultation, aider ta mairie.</p>
      <div class="chips"><span class="chip">Éclair · 5 min <b>+10</b></span><span class="chip">Terrain · 2 h <b>+50</b></span><span class="chip">Grande mission <b>+150</b></span></div></div>
    <div class="step"><div class="n">2</div><h3>Monte de niveau</h3><p>Chaque mission rapporte des points. Débloque des badges, relève le défi du lundi avec tes amis, grimpe dans le classement de ton département.</p>
      <div class="chips"><span class="chip">Badges</span><span class="chip">Défi du lundi</span><span class="chip">En équipe</span></div></div>
    <div class="step"><div class="n">3</div><h3>Gagne de l'expérience</h3><p>Tu comprends comment marche la vie publique et tu rencontres des élus. Tout s'inscrit dans ton carnet d'engagement, vérifié, à montrer partout.</p></div>
    <div class="step"><div class="n">4</div><h3>Ouvre des portes</h3><p>Plus tu montes, plus tu accèdes à des opportunités qu'on obtenait d'habitude par relation.</p>
      <div class="chips"><span class="chip">Café avec un élu</span><span class="chip">Immersion</span><span class="chip">Stage</span></div></div>
  </div>
  <div class="band">
    <div class="t">Ici, pas<br><em>de piston.</em></div>
    <div class="i"><b>Candidatures anonymes</b>Ni nom, ni école, ni ville : seul ton engagement compte.</div>
    <div class="i"><b>Trois finalistes</b>L'élu choisit parmi trois personnes qu'il ne connaît pas.</div>
    <div class="i"><b>Priorité Zéro</b>À mérite égal, la place va à celui qui n'a aucun contact.</div>
  </div>
  <div class="bottom">
    <div>
      <div class="senat"><div class="big">348</div><p><b>jeunes au Sénat chaque année.</b><br>Ils y votent une loi que des parlementaires déposent ensuite pour de vrai, et posent leur question au gouvernement.</p></div>
      <div class="elus"><b>Vous êtes élu, de n'importe quel bord ?</b> Ouvrez votre porte : un café, une immersion ou un stage par an, et des jeunes choisis sans relation.</div>
    </div>
    <div class="cta">${qr}<div class="txt"><b>Rejoins-nous</b>Scanne le code pour t'inscrire et recevoir tes premières missions.</div></div>
  </div>
  <div class="legal"><span>Mandat Zéro · association loi 1901 · RNA W662015270</span><span>Ne pas jeter sur la voie publique · Imprimé par ${IMPRIMEUR}</span></div>
</div></section>
</body></html>`;

(async () => {
  const OUT = path.join(__dirname, '..', 'flyer');
  fs.writeFileSync(path.join(__dirname, '.flyer.html'), html);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, '.flyer.html')); await p.evaluate(() => document.fonts.ready);
  const pdf = path.join(OUT, 'Mandat-Zero-flyer-A5-impression-RVB.pdf');
  await p.pdf({ path: pdf, width: '154mm', height: '216mm', printBackground: true, preferCSSPageSize: true });
  // Aperçus écran, coupés au format fini (sans le fond perdu).
  const px = (mm) => Math.round((mm / 25.4) * 96 * 3);
  await p.setViewportSize({ width: Math.round(154 / 25.4 * 96), height: Math.round(216 / 25.4 * 96) * 2 });
  const p2 = await b.newPage({ deviceScaleFactor: 3, viewport: { width: Math.round(154 / 25.4 * 96), height: Math.round(216 / 25.4 * 96) } });
  await p2.goto('file://' + path.join(__dirname, '.flyer.html')); await p2.evaluate(() => document.fonts.ready);
  const pages = await p2.$$('.page');
  for (const [i, el] of pages.entries()) {
    const bb = await el.boundingBox(); const bleed = 3 / 25.4 * 96;
    await p2.screenshot({ path: path.join(OUT, `apercu-${i ? 'verso' : 'recto'}.png`), clip: { x: bb.x + bleed, y: bb.y + bleed, width: bb.width - 2 * bleed, height: bb.height - 2 * bleed }, fullPage: true });
  }
  await b.close();
  console.log('ok', px(1));
})();
