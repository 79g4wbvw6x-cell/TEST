// Dessine l'hémicycle Mandat Zéro dans un SVG. opts: cx, cy, r (rayon extérieur), color, lit, litColor, rows, dot
function hemi(o) {
  const rows = o.rows || [5, 9, 13], rin = (o.r || 23.5) * (9.5 / 23.5), rout = o.r || 23.5, dot = o.dot || rout * (2.45 / 23.5);
  const lit = o.lit || [[2, 3], [0, 2], [1, 6]];
  let c = '';
  rows.forEach((n, ri) => {
    const r = rin + ((rout - rin) * ri) / (rows.length - 1);
    for (let k = 0; k < n; k++) {
      const a = Math.PI - (Math.PI * k) / (n - 1);
      const on = lit.some(([rr, kk]) => rr === ri && kk === k);
      c += `<circle cx="${(o.cx + r * Math.cos(a)).toFixed(2)}" cy="${(o.cy - r * Math.sin(a)).toFixed(2)}" r="${dot.toFixed(2)}" fill="${on ? (o.litColor || '#D8BC7A') : (o.color || '#F7F3EA')}" ${o.stroke ? `stroke="${o.stroke}" stroke-width="${o.stroke_w || 0.6}"` : ''}/>`;
    }
  });
  return c;
}
document.querySelectorAll('svg[data-draw]').forEach((s) => { s.innerHTML = s.innerHTML.replace(/<!--H(\{.*?\})-->/g, (_, j) => hemi(JSON.parse(j))); });
