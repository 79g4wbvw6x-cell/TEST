import React from "react";
import { C, SANS, SERIF } from "./theme";

/** Hémicycle de points ; `hi` met des sièges en or. */
export const Hemicycle: React.FC<{
  counts: number[]; rin: number; rout: number; dot: number; color: string;
  hi?: [number, number][]; hiColor?: string; visible?: number; opacity?: number; width: number; inclusive?: boolean;
}> = ({ counts, rin, rout, dot, color, hi = [], hiColor = C.gold, visible, opacity = 1, width, inclusive = false }) => {
  const rows = counts.length;
  const pad = dot + 1;
  const W = 2 * (rout + pad), H = rout + 2 * pad;
  // Ordre d'apparition : de gauche à droite, comme un hémicycle qui se remplit.
  const seats: { x: number; y: number; a: number; hi: boolean }[] = [];
  counts.forEach((n, ri) => {
    const r = rows === 1 ? rin : rin + ((rout - rin) * ri) / (rows - 1);
    for (let k = 0; k < n; k++) {
      const a = inclusive ? Math.PI - (Math.PI * k) / (n - 1) : Math.PI - (Math.PI * (k + 0.5)) / n;
      seats.push({ x: rout + pad + r * Math.cos(a), y: rout + pad - r * Math.sin(a), a, hi: hi.some(([hr, hk]) => hr === ri && hk === k) });
    }
  });
  seats.sort((p, q) => q.a - p.a);
  const shown = visible === undefined ? seats.length : Math.floor(visible);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width, display: "block" }}>
      {seats.map((s, i) => (
        <circle key={i} cx={s.x} cy={s.y} r={s.hi ? dot * 1.25 : dot}
          fill={s.hi ? hiColor : color} opacity={i < shown ? (s.hi ? 1 : opacity) : 0} />
      ))}
    </svg>
  );
};

export const Logo: React.FC<{ size: number; dark?: boolean; visible?: number }> = ({ size, dark = true, visible }) => (
  // Même dessin que le logo officiel (docs/identite) : trois sièges dorés, à gauche, au centre et à droite.
  <Hemicycle counts={[5, 9, 13]} rin={9.5} rout={23.5} dot={2.45} width={size} visible={visible} inclusive
    color={dark ? C.ink : C.paper} hi={[[2, 3], [0, 2], [1, 6]]} hiColor={dark ? C.gold : C.goldL} />
);

export const Kicker: React.FC<{ children: React.ReactNode; color?: string; style?: React.CSSProperties }> = ({ children, color = C.goldD, style }) => (
  <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 22, letterSpacing: "0.22em", textTransform: "uppercase", color, ...style }}>{children}</div>
);

export const Title: React.FC<{ children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties }> = ({ children, size = 104, color = C.ink, style }) => (
  <div style={{ fontFamily: SERIF, fontSize: size, lineHeight: 1.02, color, letterSpacing: "-0.01em", ...style }}>{children}</div>
);

export const Phone: React.FC<{ children: React.ReactNode; style?: React.CSSProperties; h?: number; w?: number }> = ({ children, style, h = 860, w = 430 }) => (
  <div style={{ width: w, height: h, borderRadius: 64, background: C.ink, padding: 14, boxShadow: "0 40px 80px rgba(20,27,45,.28)", ...style }}>
    <div style={{ width: "100%", height: "100%", borderRadius: 52, background: C.paper, overflow: "hidden", padding: "38px 30px", fontFamily: SANS, color: C.ink, position: "relative" }}>
      {children}
    </div>
  </div>
);

export const Tag: React.FC<{ children: React.ReactNode; color?: string; style?: React.CSSProperties }> = ({ children, color = C.goldD, style }) => (
  <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 15, letterSpacing: "0.14em", textTransform: "uppercase", color, ...style }}>{children}</div>
);

export const Card: React.FC<{ children: React.ReactNode; dark?: boolean; style?: React.CSSProperties }> = ({ children, dark, style }) => (
  <div style={{ background: dark ? C.ink : C.white, color: dark ? C.paper : C.ink, border: dark ? "none" : `2px solid ${C.line}`, borderRadius: 18, padding: "18px 20px", ...style }}>{children}</div>
);

export const Check: React.FC<{ size?: number; color?: string }> = ({ size = 34, color = C.gold }) => (
  <svg viewBox="0 0 24 24" style={{ width: size, height: size, flex: "none" }}>
    <circle cx="12" cy="12" r="11" fill={color} />
    <path d="M7 12.5l3.2 3.2L17 9" stroke="#fff" strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Lock: React.FC<{ size?: number; color?: string; open?: number }> = ({ size = 30, color = C.stone, open = 0 }) => (
  <svg viewBox="0 0 24 24" style={{ width: size, height: size, flex: "none" }}>
    <path d={`M7 11V8a5 5 0 0 1 10 0${open > 0.5 ? "" : "v3"}`} stroke={color} strokeWidth="2.2" fill="none" strokeLinecap="round" style={{ translate: `0px ${-open * 3}px` }} />
    <rect x="4.5" y="11" width="15" height="10" rx="2.5" fill={color} />
  </svg>
);
