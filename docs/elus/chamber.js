// Grand hémicycle de 348 sièges avec sept sièges dorés répartis (même dessin que le flyer).
(function () {
  const rows = [24, 28, 32, 36, 40, 44, 46, 48, 50], rin = 110, rout = 330, dot = 8.6, pad = dot + 2;
  const gold = [[1, 4], [4, 21], [7, 38], [2, 26], [6, 12], [0, 18], [8, 46]];
  let c = '';
  rows.forEach((n, ri) => {
    const r = rin + ((rout - rin) * ri) / (rows.length - 1);
    for (let k = 0; k < n; k++) {
      const a = Math.PI - (Math.PI * k) / (n - 1);
      const g = gold.some(([gr, gk]) => gr === ri && gk === k);
      c += `<circle cx="${(rout + pad + r * Math.cos(a)).toFixed(1)}" cy="${(rout + pad - r * Math.sin(a)).toFixed(1)}" r="${dot}" fill="${g ? '#D8BC7A' : '#F7F3EA'}" opacity="${g ? 1 : 0.9}"/>`;
    }
  });
  const el = document.getElementById('chamber');
  if (el) el.innerHTML = `<svg viewBox="0 0 ${2 * (rout + pad)} ${rout + 2 * pad}" xmlns="http://www.w3.org/2000/svg">${c}</svg>`;
})();
