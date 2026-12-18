// Animation du logo : les sièges apparaissent, puis trois sièges dorés circulent dans
// l'hémicycle (gauche, centre, droite) — quand un siège s'allume, le plus ancien s'éteint.
// Produit des GIF et des MP4 dans ../animation. Usage : node build-anim.js
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const { seats, LIT, ROUT, DOT, ROWS } = require('./symbol.js');
const { wordmark } = require('./wordmark.js');

const FPS = 25, STEP = 0.55, FADE = 0.32;
const S = seats();
const idx = (r, k) => S.findIndex((p) => p.row === r && p.k === k);
const zone = (p) => (p.x < -7 ? 'G' : p.x > 7 ? 'D' : 'C');

// Suite des sièges qui s'allument : on alterne gauche, droite, centre, sans répétition,
// et on termine sur les trois sièges du logo fixe pour que la boucle soit parfaite.
function sequence(n = 15) {
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const order = ['D', 'C', 'G']; const seq = []; const banned = new Set(LIT.map(([r, k]) => idx(r, k)));
  for (let i = 0; i < n - 3; i++) {
    const z = order[i % 3];
    const pool = S.map((p, j) => j).filter((j) => zone(S[j]) === z && !banned.has(j) && !seq.slice(-4).includes(j));
    seq.push(pool[Math.floor(rnd() * pool.length)]);
  }
  return seq.concat(LIT.map(([r, k]) => idx(r, k)));
}
const SEQ = sequence();
const LOOP = SEQ.length * STEP; // durée d'une boucle

// Niveau d'allumage (0 à 1) de chaque siège à l'instant t de la boucle.
function lightLevels(t) {
  const lv = new Array(S.length).fill(0);
  const ev = []; // [siège, début, fin]
  const init = LIT.map(([r, k]) => idx(r, k));
  const all = init.concat(SEQ); // l'état initial puis la suite
  // le siège all[i] s'allume à (i-3)*STEP et s'éteint quand all[i+3] s'allume
  for (let i = 0; i < all.length; i++) ev.push([all[i], (i - 3) * STEP, (i) * STEP]);
  for (const [s, on, off] of ev) {
    for (const shift of [0, LOOP, -LOOP]) {
      const a = Math.min(1, Math.max(0, (t + shift - on) / FADE));
      const b = Math.min(1, Math.max(0, (t + shift - off) / FADE));
      lv[s] = Math.max(lv[s], Math.min(a, 1 - b));
    }
  }
  return lv;
}

const mix = (c1, c2, a) => { const h = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); const x = h(c1), y = h(c2); return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * a)).join(',')})`; };
const ease = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);

function frameSVG(t, theme, withWord, introLen) {
  const { bg, base, gold, mandat, zero } = theme;
  const sc = withWord ? 7.2 : 11, W = withWord ? 1600 : 760, H = withWord ? 420 : 440;
  const cx = withWord ? 60 + (ROUT + DOT) * sc : W / 2, by = withWord ? 310 : H / 2 + ((ROUT + 2 * DOT) * sc) / 2 - DOT * sc;
  const order = S.map((p, j) => j).sort((a, b) => S[b].a - S[a].a);
  const tl = t - introLen; // temps dans la boucle de lumière
  const lv = tl >= 0 ? lightLevels(tl % LOOP) : new Array(S.length).fill(0);
  const firstLight = tl < 0 ? 0 : Math.min(1, tl / 0.5);
  let c = '';
  S.forEach((p, j) => {
    const rank = order.indexOf(j);
    const appear = introLen ? ease((t - rank * (0.95 / S.length)) / 0.35) : 1;
    const r = DOT * (appear < 1 ? 0.3 + 0.7 * appear + Math.sin(appear * Math.PI) * 0.12 : 1);
    let level = lv[j];
    // À l'ouverture, les trois premiers sièges dorés s'allument en douceur.
    if (introLen && tl < 3 * STEP && LIT.some(([rr, kk]) => idx(rr, kk) === j)) level *= firstLight;
    c += `<circle cx="${(cx + p.x * sc).toFixed(2)}" cy="${(by + p.y * sc).toFixed(2)}" r="${(r * sc * (1 + 0.06 * level)).toFixed(2)}" fill="${mix(base, gold, level)}" opacity="${appear.toFixed(3)}"/>`;
  });
  let word = '';
  if (withWord) {
    const wm = wordmark(), s = 1.55, a = introLen ? ease((t - 0.7) / 0.6) : 1;
    const x = cx + (ROUT + DOT) * sc + 52 - wm.minX * s;
    word = `<g opacity="${a.toFixed(3)}" transform="translate(${(x + (1 - a) * 24).toFixed(2)} ${(by + DOT * sc).toFixed(2)}) scale(${s})"><path d="${wm.mandat}" fill="${mandat}"/><path d="${wm.zero}" fill="${zero}"/></g>`;
  }
  return { svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><rect width="100%" height="100%" fill="${bg}"/>${c}${word}</svg>`, W, H };
}

const THEMES = {
  clair: { bg: '#F7F3EA', base: '#141B2D', gold: '#B08A3E', mandat: '#141B2D', zero: '#86661F' },
  sombre: { bg: '#141B2D', base: '#F7F3EA', gold: '#D8BC7A', mandat: '#F7F3EA', zero: '#D8BC7A' },
};

(async () => {
  const OUT = path.join(__dirname, '..', 'animation'); fs.mkdirSync(OUT, { recursive: true });
  const TMP = process.env.TMPFRAMES || require('os').tmpdir() + '/mandat-zero-frames'; fs.mkdirSync(TMP, { recursive: true });
  const b = await chromium.launch(); const page = await b.newPage();
  const jobs = [];
  for (const th of Object.keys(THEMES)) for (const word of [false, true]) for (const intro of [true, false]) jobs.push({ th, word, intro });
  for (const j of jobs) {
    const name = `logo-anime-${j.word ? 'horizontal' : 'symbole'}-${j.th}-${j.intro ? 'ouverture' : 'boucle'}`;
    const introLen = j.intro ? 1.6 : 0;
    const dur = introLen + LOOP;
    const n = Math.round(dur * FPS);
    const dir = path.join(TMP, name); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir);
    for (let i = 0; i < n; i++) {
      const { svg, W, H } = frameSVG(i / FPS, THEMES[j.th], j.word, introLen);
      await page.setViewportSize({ width: W, height: H });
      await page.setContent(`<body style="margin:0">${svg}</body>`);
      await page.screenshot({ path: path.join(dir, `f${String(i).padStart(4, '0')}.png`) });
    }
    const scale = j.word ? 'scale=960:-1:flags=lanczos' : 'scale=520:-1:flags=lanczos';
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.png'), '-vf', `${scale},split[a][b];[a]palettegen=max_colors=64:stats_mode=full[p];[b][p]paletteuse=dither=none`, '-loop', j.intro ? '-1' : '0', path.join(OUT, `${name}.gif`)]);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', path.join(OUT, `${name}.mp4`)]);
    console.log(name, n, 'images');
  }
  await b.close();
})();
