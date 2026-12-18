// Le logotype « Mandat Zéro » converti en tracés vectoriels (aucune police nécessaire à l'affichage).
const fs = require('fs'), path = require('path');
const opentype = require('opentype.js');
const F = (f) => opentype.parse(new Uint8Array(fs.readFileSync(path.join(__dirname, 'fonts', f))).buffer);
const SANS = F('geist-sans-latin-600-normal.woff');
const SERIF = F('instrument-serif-latin-400-italic.woff');

function run(font, text, size, tracking, x0, y) {
  const glyphs = font.stringToGlyphs(text);
  let x = x0, d = '', minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  glyphs.forEach((g, i) => {
    const p = g.getPath(x, y, size);
    const bb = p.getBoundingBox();
    if (bb.x1 !== bb.x2) { minX = Math.min(minX, bb.x1); maxX = Math.max(maxX, bb.x2); minY = Math.min(minY, bb.y1); maxY = Math.max(maxY, bb.y2); }
    d += p.toPathData(2);
    const kern = i < glyphs.length - 1 ? font.getKerningValue(g, glyphs[i + 1]) : 0;
    x += ((g.advanceWidth + kern) / font.unitsPerEm) * size + (i < glyphs.length - 1 ? tracking * size : 0);
  });
  return { d, x, minX, maxX, minY, maxY };
}

/** Logotype à la taille de corps 100 : « Mandat » (Geist) + « Zéro » (Instrument Serif italique). */
function wordmark() {
  const a = run(SANS, 'Mandat', 100, -0.045, 0, 0);
  const b = run(SERIF, 'Zéro', 114, -0.005, a.x + 20, 0);
  return { mandat: a.d, zero: b.d, minX: Math.min(a.minX, b.minX), maxX: Math.max(a.maxX, b.maxX), minY: Math.min(a.minY, b.minY), maxY: Math.max(a.maxY, b.maxY), capTop: a.minY };
}

module.exports = { wordmark };

const SANS500 = F('geist-sans-latin-500-normal.woff');
/** Une ligne de texte en Geist Medium, convertie en tracé. */
function line(text, size, tracking = 0) { return run(SANS500, text, size, tracking, 0, 0); }
module.exports.line = line;
