import React from "react";
import { AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";

export const C = { ink: "#141B2D", ink2: "#1E2740", paper: "#F7F3EA", paper2: "#EEE7D6", gold: "#B08A3E", goldD: "#86661F", goldL: "#D8BC7A", stone: "#6F6A5C", mist: "#B9BCC7", line: "#D9D0BC", white: "#FFFDF8" };
export const SANS = "'TG', Arial, sans-serif";
export const SERIF = "'TS', Georgia, serif";
export const BEAT = 15; // 120 BPM à 30 images/s
export const BAR = 60;
export const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const EASE = Easing.bezier(0.16, 1, 0.3, 1);
const BACK = Easing.bezier(0.34, 1.56, 0.64, 1);

let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === "undefined") return; loaded = true;
  const h = delayRender("Polices teaser");
  const f = (fam: string, file: string, d: FontFaceDescriptors) => new FontFace(fam, `url(${staticFile(`teaser/${file}`)}) format('woff2')`, d);
  Promise.all([
    f("TG", "geist-sans-latin-500-normal.woff2", { weight: "500" }), f("TG", "geist-sans-latin-600-normal.woff2", { weight: "600" }),
    f("TG", "geist-sans-latin-700-normal.woff2", { weight: "700" }),
    f("TS", "instrument-serif-latin-400-normal.woff2", { style: "normal" }), f("TS", "instrument-serif-latin-400-italic.woff2", { style: "italic" }),
  ].map((x) => x.load())).then((all) => { all.forEach((x) => document.fonts.add(x)); continueRender(h); });
};

export const ramp = (f: number, s: number, d = 12) => interpolate(f, [s, s + d], [0, 1], { ...CL, easing: EASE });
export const pop = (f: number, s: number, d = 10) => interpolate(f, [s, s + d], [0, 1], { ...CL, easing: BACK });
/** Coup sur chaque temps : 1 au temps, décroît ensuite. */
export const pulse = (f: number, every = BEAT, k = 0.25) => Math.exp(-((f % every) / every) / k);
/** Tremblement déterministe. */
export const shake = (f: number, amp: number) => `${(Math.sin(f * 12.9898) * 43758.5453 % 1) * amp}px ${(Math.sin(f * 78.233) * 12345.678 % 1) * amp}px`;

/** Mot qui « claque » : arrive gros, se pose avec rebond. */
export const Slam: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties; from?: number }> = ({ at, children, style, from = 1.6 }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const a = pop(f, at, 9);
  return <div style={{ opacity: ramp(f, at, 3), scale: String(interpolate(a, [0, 1], [from, 1])), filter: `blur(${(1 - ramp(f, at, 6)) * 14}px)`, ...style }}>{children}</div>;
};

/** Texte qui monte, ligne masquée. */
export const Rise: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties; d?: number }> = ({ at, children, style, d = 12 }) => {
  const f = useCurrentFrame(); const a = ramp(f, at, d);
  return <div style={{ overflow: "hidden", paddingTop: "0.16em", marginTop: "-0.16em", ...style }}><div style={{ translate: `0px ${(1 - a) * 115}%` }}>{children}</div></div>;
};

/** Photo traitée en bichromie encre / or, avec poussée lente et coups de zoom sur les temps. */
export const Photo: React.FC<{ src: string; zoom?: [number, number]; punch?: number; dark?: number; pos?: string; tint?: string; style?: React.CSSProperties; dur?: number }> = ({ src, zoom = [1.08, 1.22], punch = 0.03, dark = 0.55, pos = "center", tint = C.gold, style, dur = 120 }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, dur], zoom, CL) + pulse(f) * punch;
  return (
    <AbsoluteFill style={{ overflow: "hidden", ...style }}>
      <Img src={staticFile(`teaser/photos/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, scale: String(s), filter: "grayscale(1) contrast(1.25) brightness(0.95)" }} />
      <AbsoluteFill style={{ background: tint, mixBlendMode: "multiply", opacity: 0.55 }} />
      <AbsoluteFill style={{ background: C.ink, mixBlendMode: "multiply", opacity: dark }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, transparent 35%, ${C.ink} 100%)`, opacity: 0.85 }} />
    </AbsoluteFill>
  );
};

/** Grain de film et éclair blanc optionnel. */
export const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "overlay", opacity: 0.16 }}>
      <svg width="100%" height="100%"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 12} /><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.2 0" /></filter><rect width="100%" height="100%" filter="url(#g)" /></svg>
    </AbsoluteFill>
  );
};
export const Flash: React.FC<{ at: number; d?: number; color?: string }> = ({ at, d = 8, color = "#fff" }) => {
  const f = useCurrentFrame(); const o = interpolate(f, [at, at + 1, at + d], [0, 0.95, 0], CL);
  return o > 0 ? <AbsoluteFill style={{ background: color, opacity: o }} /> : null;
};

/** Hémicycle de points (identique au symbole officiel quand rows = [5, 9, 13]). */
export const Hemi: React.FC<{ rows: number[]; rin: number; rout: number; dot: number; width: number; color: string; lit?: number[]; litColor?: string; visible?: number; fly?: number; opacity?: number }> = ({ rows, rin, rout, dot, width, color, lit = [], litColor = C.goldL, visible, fly = 1, opacity = 1 }) => {
  const seats: { x: number; y: number; a: number }[] = [];
  rows.forEach((n, ri) => { const r = rows.length === 1 ? rin : rin + ((rout - rin) * ri) / (rows.length - 1); for (let k = 0; k < n; k++) { const a = Math.PI - (Math.PI * k) / (n - 1); seats.push({ x: r * Math.cos(a), y: -r * Math.sin(a), a }); } });
  const order = seats.map((_, i) => i).sort((p, q) => seats[q].a - seats[p].a);
  const pad = dot + 2, W = 2 * (rout + pad), H = rout + 2 * pad;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width, display: "block", overflow: "visible" }}>
      {seats.map((s, i) => {
        const rank = order.indexOf(i);
        const shown = visible === undefined || rank < visible;
        // départ dispersé, arrivée en place quand fly = 1
        const sx = Math.sin(i * 91.7) * rout * 2.4, sy = Math.cos(i * 37.3) * rout * 1.8;
        const x = rout + pad + s.x + (1 - fly) * sx, y = rout + pad + s.y + (1 - fly) * sy;
        return <circle key={i} cx={x} cy={y} r={dot * (lit.includes(i) ? 1.15 : 1)} fill={lit.includes(i) ? litColor : color} opacity={shown ? (lit.includes(i) ? 1 : opacity) : 0} />;
      })}
    </svg>
  );
};
