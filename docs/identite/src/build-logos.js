// Génère les logos (SVG + PNG), le favicon et les avatars dans ../logos et ../favicon.
// Usage : node build-logos.js   (OPENTYPE doit pointer vers le module opentype.js)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { seats, LIT, ROUT, DOT } = require('./symbol.js');
const { wordmark, line } = require('./wordmark.js');

const COL = { ink: '#141B2D', paper: '#F7F3EA', gold: '#B08A3E', goldD: '#86661F', goldL: '#D8BC7A', white: '#FFFFFF' };
const THEMES = {
  couleur: { sym: COL.ink, lit: COL.gold, mandat: COL.ink, zero: COL.goldD, sub: '#6F6A5C', bg: COL.paper },
  inverse: { sym: COL.paper, lit: COL.goldL, mandat: COL.paper, zero: COL.goldL, sub: '#B9BCC7', bg: COL.ink },
  encre: { sym: COL.ink, lit: COL.ink, mandat: COL.ink, zero: COL.ink, sub: COL.ink, bg: '#FFFFFF' },
  blanc: { sym: COL.white, lit: COL.white, mandat: COL.white, zero: COL.white, sub: COL.white, bg: COL.ink },
};
const OUT = path.join(__dirname, '..');
const mk = (p) => fs.mkdirSync(p, { recursive: true });

// Symbole : cercles dans un repère où le centre de l'hémicycle est (0,0) et le dernier rang touche y = 0.
function symbolGroup(t, scale, tx, ty, lit = LIT) {
  const s = seats();
  return `<g transform="translate(${tx.toFixed(2)} ${ty.toFixed(2)}) scale(${scale.toFixed(4)})">` + s.map((p) => {
    const on = lit.some(([r, k]) => r === p.row && k === p.k);
    return `<circle cx="${p.x.toFixed(3)}" cy="${p.y.toFixed(3)}" r="${DOT}" fill="${on ? t.lit : t.sym}"/>`;
  }).join('') + '</g>';
}
const SYM_W = 2 * (ROUT + DOT), SYM_H = ROUT + 2 * DOT; // emprise du symbole en unités

const WM = wordmark();
const svg = (w, h, body, bg) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w.toFixed(1)} ${h.toFixed(1)}" width="${w.toFixed(0)}" height="${h.toFixed(0)}">${bg ? `<rect width="100%" height="100%" fill="${bg}"/>` : ''}${body}</svg>`;
const wmBody = (t, tx, ty, s = 1) => `<g transform="translate(${tx.toFixed(2)} ${ty.toFixed(2)}) scale(${s})"><path d="${WM.mandat}" fill="${t.mandat}"/><path d="${WM.zero}" fill="${t.zero}"/></g>`;

const PAD = 24;
const builders = {
  // Symbole seul
  symbole: (t) => { const s = 10; const w = SYM_W * s, h = SYM_H * s; return svg(w + 2 * PAD, h + 2 * PAD, symbolGroup(t, s, PAD + w / 2, PAD + h - DOT * s)); },
  // Logotype seul
  logotype: (t) => { const w = WM.maxX - WM.minX, h = WM.maxY - WM.minY; return svg(w + 2 * PAD, h + 2 * PAD, wmBody(t, PAD - WM.minX, PAD - WM.minY)); },
  // Symbole à gauche, logotype à droite
  'logo-horizontal': (t) => {
    const sh = 88, s = sh / SYM_H, sw = SYM_W * s, gap = 30;
    const top = Math.min(-sh, WM.minY), base = 0;
    const w = sw + gap + (WM.maxX - WM.minX), h = base - top + 2;
    return svg(w + 2 * PAD, h + 2 * PAD, symbolGroup(t, s, PAD + sw / 2, PAD - top + base - DOT * s) + wmBody(t, PAD + sw + gap - WM.minX, PAD - top));
  },
  // Symbole au-dessus, logotype centré
  'logo-vertical': (t) => {
    const ww = WM.maxX - WM.minX, sw = ww * 0.46, s = sw / SYM_W, sh = SYM_H * s, gap = 34;
    const w = ww, h = sh + gap + (WM.maxY - WM.minY);
    return svg(w + 2 * PAD, h + 2 * PAD, symbolGroup(t, s, PAD + w / 2, PAD + sh - DOT * s) + wmBody(t, PAD - WM.minX, PAD + sh + gap - WM.minY));
  },
  // Horizontal avec la signature
  'logo-signature': (t) => {
    const sh = 120, s = sh / SYM_H, sw = SYM_W * s, gap = 34;
    const tag = line("Le réseau de ceux qui n'en ont pas.", 34, -0.01);
    const top = Math.min(-sh + 4, WM.minY);
    const tagY = 52;
    const w = sw + gap + Math.max(WM.maxX - WM.minX, tag.maxX), h = tagY + 4 - top;
    return svg(w + 2 * PAD, h + 2 * PAD,
      symbolGroup(t, s, PAD + sw / 2, PAD - top + tagY - DOT * s) + wmBody(t, PAD + sw + gap - WM.minX, PAD - top) +
      `<path transform="translate(${(PAD + sw + gap + 2).toFixed(2)} ${(PAD - top + tagY).toFixed(2)})" d="${tag.d}" fill="${t.sub}"/>`);
  },
};

// Favicon : symbole simplifié (2 rangs) dans un carré arrondi, lisible dès 16 px.
function faviconSVG() {
  const rows = [3, 5], rin = 5.2, rout = 10.6, dot = 2.55;
  const S = 32, cx = 16, base = 21.6;
  const lit = [[1, 0], [0, 1], [1, 4]];
  let c = '';
  rows.forEach((n, ri) => {
    const r = rin + (rout - rin) * ri;
    for (let k = 0; k < n; k++) {
      const a = Math.PI - (Math.PI * k) / (n - 1);
      const on = lit.some(([rr, kk]) => rr === ri && kk === k);
      c += `<circle cx="${(cx + r * Math.cos(a)).toFixed(2)}" cy="${(base - r * Math.sin(a)).toFixed(2)}" r="${dot}" fill="${on ? COL.goldL : COL.paper}"/>`;
    }
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${S} ${S}"><rect width="${S}" height="${S}" rx="7.5" fill="${COL.ink}"/>${c}</svg>`;
}

function avatarSVG(theme) {
  const t = THEMES[theme], S = 1080, s = 15.5, w = SYM_W * s, h = SYM_H * s;
  return svg(S, S, symbolGroup(t, s, S / 2, S / 2 + h / 2 - DOT * s), t.bg);
}

(async () => {
  const files = [];
  for (const [name, fn] of Object.entries(builders)) for (const th of Object.keys(THEMES)) {
    const dir = path.join(OUT, 'logos', name); mk(dir);
    const f = path.join(dir, `${name}-${th}.svg`); fs.writeFileSync(f, fn(THEMES[th])); files.push({ f, th });
  }
  mk(path.join(OUT, 'favicon')); mk(path.join(OUT, 'logos', 'avatars'));
  fs.writeFileSync(path.join(OUT, 'favicon', 'favicon.svg'), faviconSVG());
  for (const th of ['inverse', 'couleur']) fs.writeFileSync(path.join(OUT, 'logos', 'avatars', `avatar-${th}.svg`), avatarSVG(th));

  const b = await chromium.launch();
  const page = await b.newPage();
  const raster = async (svgText, out, width, height) => {
    await page.setViewportSize({ width, height });
    await page.setContent(`<html><body style="margin:0;background:transparent">${svgText.replace(/width="[\d.]+" height="[\d.]+"/, `width="${width}" height="${height}"`)}</body></html>`);
    await page.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width, height } });
  };
  // PNG transparents, 2000 px de large
  for (const { f } of files) {
    const s = fs.readFileSync(f, 'utf8'); const [, vw, vh] = s.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
    const W = 2000, H = Math.round((W * vh) / vw);
    await raster(s, f.replace(/\.svg$/, '.png'), W, H);
  }
  for (const th of ['inverse', 'couleur']) await raster(avatarSVG(th), path.join(OUT, 'logos', 'avatars', `avatar-${th}.png`), 1080, 1080);
  // Favicon dans toutes les tailles utiles
  const fav = faviconSVG().replace('<svg ', '<svg width="32" height="32" ');
  for (const [n, size] of [['favicon-16.png', 16], ['favicon-32.png', 32], ['favicon-48.png', 48], ['apple-touch-icon.png', 180], ['icon-192.png', 192], ['icon-512.png', 512]]) {
    await raster(n === 'apple-touch-icon.png' ? fav.replace(/rx="7.5"/, 'rx="0"') : fav, path.join(OUT, 'favicon', n), size, size);
  }
  await b.close();
  fs.writeFileSync(path.join(OUT, 'favicon', 'site.webmanifest'), JSON.stringify({ name: 'Mandat Zéro', short_name: 'Mandat Zéro', icons: [{ src: '/icon-192.png', sizes: '192x192', type: 'image/png' }, { src: '/icon-512.png', sizes: '512x512', type: 'image/png' }], theme_color: COL.ink, background_color: COL.paper, display: 'standalone' }, null, 2));
  fs.writeFileSync(path.join(OUT, 'favicon', 'A-COLLER-DANS-LE-SITE.html'), `<!-- À placer dans le <head> de chaque page du site. Les fichiers vont à la racine du site. -->
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="${COL.ink}">
`);
  console.log(files.length, 'logos');
})();
