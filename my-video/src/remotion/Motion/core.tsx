import React from "react";
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame } from "remotion";

/* ------------------------------------------------------------------ */
/* Charte                                                              */
/* ------------------------------------------------------------------ */
export const C = {
  ink: "#141B2D", ink2: "#1E2740", ink3: "#2A3452", paper: "#F7F3EA", paper2: "#EEE7D6", white: "#FFFDF8",
  gold: "#B08A3E", goldD: "#86661F", goldL: "#D8BC7A", stone: "#6F6A5C", mist: "#B9BCC7", line: "#D9D0BC",
};
export const SANS = "'MG', 'Helvetica Neue', Arial, sans-serif";
export const SERIF = "'MS', Georgia, serif";

let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === "undefined") return; loaded = true;
  const h = delayRender("Polices");
  const f = (fam: string, file: string, d: FontFaceDescriptors) => new FontFace(fam, `url(${staticFile(`teaser/${file}`)}) format('woff2')`, d);
  Promise.all([
    f("MG", "geist-sans-latin-500-normal.woff2", { weight: "500" }), f("MG", "geist-sans-latin-600-normal.woff2", { weight: "600" }),
    f("MG", "geist-sans-latin-700-normal.woff2", { weight: "700" }),
    f("MS", "instrument-serif-latin-400-normal.woff2", { style: "normal" }), f("MS", "instrument-serif-latin-400-italic.woff2", { style: "italic" }),
  ].map((x) => x.load())).then((all) => { all.forEach((x) => document.fonts.add(x)); continueRender(h); });
};

/* ------------------------------------------------------------------ */
/* Courbes                                                             */
/* ------------------------------------------------------------------ */
export const EXPO = Easing.bezier(0.16, 1, 0.3, 1);       // sorties nettes
export const INOUT = Easing.bezier(0.65, 0, 0.35, 1);      // mouvements de caméra
export const IN = Easing.bezier(0.7, 0, 0.84, 0);          // accélérations
export const SOFT = Easing.bezier(0.33, 1, 0.68, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Valeur animée entre deux images clés. */
export const tw = (f: number, a: number, b: number, from = 0, to = 1, ease: (x: number) => number = EXPO) =>
  interpolate(f, [a, b], [from, to], { ...CL, easing: ease });
/** Suite d'images clés : [[image, valeur], ...]. */
export const keys = (f: number, k: [number, number][], ease: (x: number) => number = INOUT) => {
  if (f <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) if (f <= k[i + 1][0]) return interpolate(f, [k[i][0], k[i + 1][0]], [k[i][1], k[i + 1][1]], { ...CL, easing: ease });
  return k[k.length - 1][1];
};
/** Ressort amorti, déterministe (sans dépendre de fps). */
export const spr = (t: number, damping = 0.55, freq = 1.6) => {
  if (t <= 0) return 0;
  const s = t / 30; const w = 2 * Math.PI * freq; const z = damping;
  if (z >= 1) return 1 - (1 + w * s) * Math.exp(-w * s);
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * s) * (Math.cos(wd * s) + (z * w / wd) * Math.sin(wd * s));
};
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/* ------------------------------------------------------------------ */
/* Typographie cinétique                                               */
/* ------------------------------------------------------------------ */
type LineProps = {
  text: string; at: number; out?: number; size: number; serif?: boolean; color?: string; weight?: number;
  stagger?: number; align?: "left" | "center" | "right"; style?: React.CSSProperties; dur?: number; tracking?: string;
};
/** Ligne de texte révélée lettre à lettre derrière un masque, sortie vers le haut. */
export const Line: React.FC<LineProps> = ({ text, at, out, size, serif = false, color = C.paper, weight = 600, stagger = 1.1, align = "center", style, dur = 22, tracking }) => {
  const f = useCurrentFrame();
  if (f < at - 1) return <div style={{ height: size * 1.12, ...style }} />;
  let idx = 0;
  const words = text.split(" ");
  // sortie : la ligne entière s'efface en montant (pas de lettres tranchées par le masque)
  const xo = out === undefined ? 0 : tw(f, out, out + 12, 0, 1, INOUT);
  if (xo >= 1) return <div style={{ height: size * 1.12, ...style }} />;
  return (
    <div style={{ opacity: 1 - xo, transform: `translateY(${-xo * size * 0.28}px)`, filter: xo > 0 ? `blur(${xo * 10}px)` : undefined, textAlign: align, fontFamily: serif ? SERIF : SANS, fontStyle: serif ? "italic" : "normal", fontWeight: serif ? 400 : weight, fontSize: size, lineHeight: 1.12, color, letterSpacing: tracking ?? (serif ? "-0.015em" : "-0.045em"), whiteSpace: "nowrap", ...style }}>
      {words.map((w, wi) => (
        <span key={wi} style={{ display: "inline-block", overflow: "hidden", verticalAlign: "top", padding: "0.12em 0.04em 0.18em", margin: "-0.12em -0.04em -0.18em" }}>
          {Array.from(w).map((ch) => {
            const i = idx++;
            const tin = tw(f, at + i * stagger, at + i * stagger + dur, 0, 1, EXPO);
            const y = (1 - tin) * 130;
            return <span key={i} style={{ display: "inline-block", transform: `translateY(${y}%) rotate(${(1 - tin) * 6}deg)`, transformOrigin: "0% 100%" }}>{ch}</span>;
          })}
          {wi < words.length - 1 ? <span style={{ display: "inline-block", width: "0.26em" }} /> : null}
        </span>
      ))}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Fond : profondeur, lumière, grain                                   */
/* ------------------------------------------------------------------ */
export const Stage: React.FC<{ light?: string; tone?: "ink" | "paper"; glow?: number; gx?: number; gy?: number; children?: React.ReactNode }> = ({ tone = "ink", glow = 0.25, gx = 50, gy = 42, children }) => {
  const f = useCurrentFrame();
  const bg = tone === "ink" ? C.ink : C.paper;
  const g = tone === "ink" ? `rgba(216,188,122,${glow})` : `rgba(176,138,62,${glow * 0.6})`;
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at ${gx + Math.sin(f / 70) * 4}% ${gy + Math.cos(f / 90) * 3}%, ${g} 0%, transparent 70%)` }} />
      {tone === "ink" && <AbsoluteFill style={{ background: `radial-gradient(ellipse 120% 80% at 50% 120%, rgba(30,39,64,.9) 0%, transparent 60%)` }} />}
      {children}
    </AbsoluteFill>
  );
};
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.07 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "overlay", opacity }}>
      <svg width="100%" height="100%"><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 9} /><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.3 0" /></filter><rect width="100%" height="100%" filter="url(#grain)" /></svg>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Géométrie : hémicycles et réseau                                    */
/* ------------------------------------------------------------------ */
export type Pt = { x: number; y: number };
/** Sièges d'un hémicycle (même dessin que le logo), triés de gauche à droite. */
export const hemiSeats = (rows: number[], rin: number, rout: number): (Pt & { a: number; row: number; k: number })[] => {
  const s: (Pt & { a: number; row: number; k: number })[] = [];
  rows.forEach((n, ri) => {
    const r = rows.length === 1 ? rin : rin + ((rout - rin) * ri) / (rows.length - 1);
    for (let k = 0; k < n; k++) { const a = Math.PI - (Math.PI * k) / (n - 1); s.push({ x: r * Math.cos(a), y: -r * Math.sin(a), a, row: ri, k }); }
  });
  return s;
};
export const LOGO_ROWS = [5, 9, 13];
export const SENAT_ROWS = [24, 28, 32, 36, 40, 44, 46, 48, 50];
/** Sièges allumés du logo animé : trois à la fois, un qui s'allume quand un autre s'éteint. */
export const LIT_SEQ = [[23, 2, 12], [2, 12, 19], [12, 19, 7], [19, 7, 25], [7, 25, 4], [25, 4, 15], [4, 15, 21], [15, 21, 9]];
export const STATIC_LIT = [2, 12, 20]; // gauche, centre, droite (identique au logo officiel)

/** Réseau déterministe : amas de points reliés entre eux. */
export const makeNetwork = (n: number, w: number, h: number, clusters: Pt[], seed: string, spread: number) => {
  const nodes: (Pt & { c: number })[] = [];
  for (let i = 0; i < n; i++) {
    const c = i % clusters.length;
    const a = random(`${seed}a${i}`) * Math.PI * 2; const r = Math.sqrt(random(`${seed}r${i}`)) * spread;
    nodes.push({ x: clusters[c].x * w + Math.cos(a) * r, y: clusters[c].y * h + Math.sin(a) * r * 0.85, c });
  }
  const edges: [number, number][] = [];
  nodes.forEach((p, i) => {
    const near = nodes.map((q, j) => ({ j, d: Math.hypot(p.x - q.x, p.y - q.y) })).filter((o) => o.j !== i && nodes[o.j].c === p.c).sort((a, b) => a.d - b.d).slice(0, 3);
    near.forEach((o) => { if (!edges.some(([a, b]) => (a === o.j && b === i))) edges.push([i, o.j]); });
  });
  // quelques ponts entre amas : ceux qui se connaissent entre eux
  for (let c = 0; c < clusters.length; c++) {
    const a = nodes.findIndex((p) => p.c === c); const b = nodes.findIndex((p) => p.c === (c + 1) % clusters.length);
    if (a >= 0 && b >= 0) edges.push([a, b]);
  }
  return { nodes, edges };
};

/* ------------------------------------------------------------------ */
/* Mouvement continu                                                    */
/* ------------------------------------------------------------------ */
/** Caméra lente : poussée régulière autour d'un point fixe (le point de raccord reste en place). */
export const Cam: React.FC<{ k: [number, number][]; ox: number; oy: number; children: React.ReactNode }> = ({ k, ox, oy, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ transform: `scale(${keys(f, k, (x) => x)})`, transformOrigin: `${ox}px ${oy}px` }}>{children}</AbsoluteFill>;
};
/** Poussière dorée qui flotte en permanence au-dessus de tout. */
export const Dust: React.FC<{ w: number; h: number; n?: number }> = ({ w, h, n = 46 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={w} height={h}>
        {Array.from({ length: n }, (_, i) => {
          const r = (k: string) => random(`dust${k}${i}`);
          const vx = (r("vx") - 0.5) * 0.6, vy = 0.35 + r("vy") * 0.9;
          const x = (((r("x") * w + f * vx) % w) + w) % w;
          const y = (((r("y") * h - f * vy) % h) + h) % h;
          const tw2 = 0.5 + 0.5 * Math.sin(f / (14 + r("t") * 20) + i);
          return <circle key={i} cx={x} cy={y} r={1.4 + r("s") * 3.2} fill={C.goldL} opacity={(0.12 + 0.3 * r("o")) * (0.4 + 0.6 * tw2)} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};
