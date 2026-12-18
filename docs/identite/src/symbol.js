// Géométrie du symbole Mandat Zéro : un hémicycle de sièges.
// Utilisé par tous les générateurs (logos, favicon, animation, flyer, charte).
const ROWS = [5, 9, 13];          // sièges par rang, du premier au dernier (espacement régulier)
const RIN = 9.5, ROUT = 23.5, DOT = 2.45;

function seats(rows = ROWS, rin = RIN, rout = ROUT) {
  const out = [];
  rows.forEach((n, ri) => {
    const r = rows.length === 1 ? rin : rin + ((rout - rin) * ri) / (rows.length - 1);
    for (let k = 0; k < n; k++) {
      const a = Math.PI - (Math.PI * k) / (n - 1); // les extrémités touchent la base : silhouette nette
      out.push({ row: ri, k, a, x: r * Math.cos(a), y: -r * Math.sin(a) });
    }
  });
  return out;
}

// Sièges allumés dans le logo fixe : trois sièges, à gauche, au centre et à droite,
// sur trois rangs différents. Aucun camp n'est privilégié.
const LIT = [[2, 3], [0, 2], [1, 6]];

/** Renvoie le SVG du symbole. opts : { color, lit, litColor, size, dot, rows, rin, rout, litSet } */
function symbolSVG(opts = {}) {
  const { color = '#141B2D', litColor = '#B08A3E', dot = DOT, rows = ROWS, rin = RIN, rout = ROUT, litSet = LIT, width, extra = '' } = opts;
  const s = seats(rows, rin, rout);
  const pad = dot + 0.6, W = 2 * (rout + pad), H = rout + 2 * pad;
  const cx = rout + pad, cy = rout + pad;
  const c = s.map((p) => {
    const lit = litSet.some(([r, k]) => r === p.row && k === p.k);
    return `<circle cx="${(cx + p.x).toFixed(3)}" cy="${(cy + p.y).toFixed(3)}" r="${dot}" fill="${lit ? litColor : color}"/>`;
  }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W.toFixed(3)} ${H.toFixed(3)}"${width ? ` width="${width}"` : ''}>${extra}${c}</svg>`;
}

module.exports = { ROWS, RIN, ROUT, DOT, LIT, seats, symbolSVG };
