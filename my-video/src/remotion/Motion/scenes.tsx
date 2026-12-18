import React from "react";
import { AbsoluteFill, Easing, Img, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EXPO, IN, INOUT, LIT_SEQ, LOGO_ROWS, Line, Pt, SANS, SENAT_ROWS, SERIF, SOFT, STATIC_LIT, hemiSeats, keys, lerp, makeNetwork, spr, tw } from "./core";

/* ------------------------------------------------------------------ */
/* Réseau : les gens qui se connaissent, et toi à l'écart              */
/* ------------------------------------------------------------------ */
type NetProps = { w: number; h: number; clusters: Pt[]; n: number; spread: number; seed: string; build: number; dot: number; color: string; edge: string; snap?: number; lone?: Pt & { at: number; reach?: number }; dim?: number; ty?: number };
export const Network: React.FC<NetProps> = ({ w, h, clusters, n, spread, seed, build, dot, color, edge, snap, lone, dim = 0, ty = 0 }) => {
  const f = useCurrentFrame();
  const net = React.useMemo(() => makeNetwork(n, w, h, clusters, seed, spread), [n, w, h, clusters, seed, spread]);
  const t = f - build;
  return (
    <svg width={w} height={h} style={{ position: "absolute", inset: 0, overflow: "visible", transform: `translateY(${ty}px)` }}>
      <g opacity={1 - dim * 0.7}>
        {net.edges.map(([a, b], i) => {
          const pa = net.nodes[a], pb = net.nodes[b];
          const d0 = 8 + random(`${seed}e${i}`) * 40;
          const p = tw(t, d0, d0 + 18, 0, 1, EXPO);
          let x1 = pa.x, y1 = pa.y, x2 = lerp(pa.x, pb.x, p), y2 = lerp(pa.y, pb.y, p);
          if (snap !== undefined) {
            const s = tw(f, snap + random(`${seed}s${i}`) * 14, snap + random(`${seed}s${i}`) * 14 + 9, 0, 1, IN);
            const mx = (pa.x + pb.x) / 2, my = (pa.y + pb.y) / 2;
            // le lien casse en son milieu et chaque moitié se rétracte
            x1 = lerp(pa.x, pa.x, s); y1 = lerp(pa.y, pa.y, s);
            const half = (k: number) => lerp(1, 0, k);
            return s >= 1 ? null : (
              <g key={i} stroke={edge} strokeWidth={2} strokeLinecap="round">
                <line x1={pa.x} y1={pa.y} x2={lerp(pa.x, mx, half(s))} y2={lerp(pa.y, my, half(s))} />
                <line x1={pb.x} y1={pb.y} x2={lerp(pb.x, mx, half(s))} y2={lerp(pb.y, my, half(s))} />
              </g>
            );
          }
          return p > 0 ? <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={edge} strokeWidth={2} strokeLinecap="round" /> : null;
        })}
        {net.nodes.map((p, i) => {
          const s = spr(t - random(`${seed}n${i}`) * 26, 0.6, 1.8);
          return <circle key={i} cx={p.x} cy={p.y} r={Math.max(0, dot * s)} fill={color} />;
        })}
      </g>
      {lone && (() => {
        const s = spr(f - lone.at, 0.45, 1.6);
        const pulse = 1 + 0.25 * Math.max(0, Math.sin(((f - lone.at) / 15) * Math.PI)) * (f > lone.at ? 1 : 0);
        // tentative de lien vers le réseau : part, n'arrive pas, revient
        const reach = lone.reach !== undefined ? tw(f, lone.reach, lone.reach + 16, 0, 1, EXPO) * (1 - tw(f, lone.reach + 22, lone.reach + 34, 0, 1, IN)) : 0;
        const target = net.nodes[net.nodes.length - 1];
        return (
          <g>
            {reach > 0 && <line x1={lone.x} y1={lone.y} x2={lerp(lone.x, target.x, reach * 0.62)} y2={lerp(lone.y, target.y, reach * 0.62)} stroke={C.goldL} strokeWidth={3} strokeDasharray="2 12" strokeLinecap="round" />}
            <circle cx={lone.x} cy={lone.y} r={Math.max(0, dot * 3.2 * s * pulse)} fill="none" stroke={C.goldL} strokeOpacity={0.35} strokeWidth={2} />
            <circle cx={lone.x} cy={lone.y} r={Math.max(0, dot * 1.5 * s)} fill={C.goldL} />
          </g>
        );
      })()}
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Logo qui se construit depuis un point                               */
/* ------------------------------------------------------------------ */
type LogoProps = { fromY?: number; cx: number; cy: number; width: number; at?: number; word?: number; tagline?: string; tagSize?: number; wordGap?: number; from?: number; litFrom?: number; dotColor?: string };
export const LogoBuild: React.FC<LogoProps> = ({ fromY, cx, cy, width, at = 0, word = 160, tagline, tagSize = 44, wordGap = 70, from = 0, litFrom = 30, dotColor = C.paper }) => {
  const f = useCurrentFrame();
  const seats = React.useMemo(() => hemiSeats(LOGO_ROWS, 9.5, 23.5), []);
  const k = width / (2 * 26);
  const origin = { x: 0, y: -16.5 }; // centre du logo : les sièges partent de là
  const lit = f < at + litFrom ? STATIC_LIT : LIT_SEQ[Math.floor((f - at - litFrom) / 10) % LIT_SEQ.length];
  // disque d'or qui se resserre jusqu'au siège central (raccord avec la scène précédente)
  const disk = from > 0 ? lerp(from, 2.45 * k, tw(f, at, at + 26, 0, 1, INOUT)) : 0;
  return (
    <>
      {from > 0 && disk > 2.45 * k + 0.5 && <div style={{ position: "absolute", left: cx + origin.x * k - disk, top: lerp(fromY ?? cy + origin.y * k, cy + origin.y * k, tw(f, at, at + 26, 0, 1, INOUT)) - disk, width: disk * 2, height: disk * 2, borderRadius: "50%", background: C.goldL }} />}
      <svg width={width * 1.2} height={width * 0.7} viewBox={`${-26 * 1.2} -30 ${52 * 1.2} 36`} style={{ position: "absolute", left: cx - width * 0.6, top: cy - (30 / 36) * width * 0.7, overflow: "visible" }}>
        {seats.map((s, i) => {
          const dist = Math.hypot(s.x - origin.x, s.y - origin.y);
          const p = spr(f - at - 12 - dist * 0.55, 0.62, 1.5);
          const x = lerp(origin.x, s.x, p), y = lerp(origin.y, s.y, p);
          const isLit = lit.includes(i);
          return <circle key={i} cx={x} cy={y} r={2.45 * Math.min(1, p * 1.4)} fill={isLit ? C.goldL : dotColor} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: cy + wordGap, display: "flex", justifyContent: "center", alignItems: "baseline", gap: word * 0.16 }}>
        <Line text="Mandat" at={at + 22} size={word} weight={600} />
        <Line text="Zéro" at={at + 28} size={word * 1.14} serif color={C.goldL} />
      </div>
      {tagline && <div style={{ position: "absolute", left: 0, right: 0, top: cy + wordGap + word * 1.45 }}><Line text={tagline} at={at + 44} size={tagSize} weight={500} color={C.mist} stagger={0.5} tracking="-0.02em" /></div>}
    </>
  );
};

/* ------------------------------------------------------------------ */
/* Porte qui s'ouvre sur la lumière                                    */
/* ------------------------------------------------------------------ */
const DOOR_EASE = Easing.bezier(0.55, 0, 0.12, 1);
/* Une grande porte à deux battants. Un filet de lumière, elle s'ouvre vers l'intérieur,
   et la caméra traverse le seuil pour entrer dans l'hémicycle du Sénat (photo). */
export const DoorShot: React.FC<{ cx: number; cy: number; w: number; h: number; at?: number; push?: number; pushDur?: number; photo?: string; photoPos?: string; zEnd?: number }> = ({ cx, cy, w, h, at = 0, push = 60, pushDur = 46, zEnd = 7, photo = "senat-hemicycle.jpg", photoPos = "50% 62%" }) => {
  const f = useCurrentFrame();
  const { width: VW, height: VH } = useVideoConfig();
  const draw = tw(f, at, at + 20, 0, 1, INOUT);
  const seam = tw(f, at + 6, at + 20, 0, 1, INOUT);
  const open = tw(f, at + 18, at + 66, 0, 1, DOOR_EASE);
  // travelling : lente approche, puis traversée (interpolation exponentielle = vitesse perçue constante)
  const Z = (1 + tw(f, at, push + 10, 0, 0.1, (x) => x)) * Math.exp(Math.log(zEnd) * tw(f, push, push + pushDur, 0, 1, Easing.bezier(0.5, 0, 0.3, 1)));
  const P = Math.pow(Z, 0.22) * (1 + tw(f, push + pushDur, push + pushDur + 90, 0, 0.06, (x) => x)); // la photo est « loin » : parallaxe
  const hw = (w / 2) * Z, top = cy - (h / 2) * Z, bot = cy + (h / 2) * Z, spring = top + hw;
  const hole = `path('M ${cx - hw} ${bot} L ${cx - hw} ${spring} A ${hw} ${hw} 0 0 1 ${cx + hw} ${spring} L ${cx + hw} ${bot} Z')`;
  const per = 2 * (w + h) - (w / 2) * (4 - Math.PI);
  const pth = `M ${-w / 2} ${h / 2} L ${-w / 2} ${-h / 2 + w / 2} A ${w / 2} ${w / 2} 0 0 1 ${w / 2} ${-h / 2 + w / 2} L ${w / 2} ${h / 2}`;
  const bloom = open * (1 - tw(f, push + 10, push + pushDur, 0, 0.75, INOUT));
  const leaf = (side: -1 | 1) => {
    const lw = w / 2;
    return (
      <div style={{ position: "absolute", left: side < 0 ? 0 : lw, top: 0, width: lw, height: h, transformStyle: "preserve-3d", transformOrigin: side < 0 ? "0% 50%" : "100% 50%", transform: `rotateY(${side * -open * 78}deg)` }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: side < 0 ? `${lw}px 0 0 0` : `0 ${lw}px 0 0`, background: `linear-gradient(${side < 0 ? 90 : 270}deg, #121827, #1D2438 70%, #283150)`, filter: `brightness(${1 - open * 0.55})`, overflow: "hidden" }}>
          {/* moulures */}
          <div style={{ position: "absolute", left: lw * 0.18, right: lw * 0.18, top: lw * 0.42, height: h * 0.38, borderRadius: side < 0 ? `${lw * 0.6}px 6px 6px 6px` : `6px ${lw * 0.6}px 6px 6px`, border: "2px solid rgba(216,188,122,.32)", boxShadow: "inset 0 0 0 9px rgba(20,27,45,.35), inset 0 0 0 11px rgba(216,188,122,.12)" }} />
          <div style={{ position: "absolute", left: lw * 0.18, right: lw * 0.18, bottom: h * 0.07, height: h * 0.3, borderRadius: 6, border: "2px solid rgba(216,188,122,.32)", boxShadow: "inset 0 0 0 9px rgba(20,27,45,.35), inset 0 0 0 11px rgba(216,188,122,.12)" }} />
          {/* reflet qui glisse quand le battant tourne */}
          <div style={{ position: "absolute", inset: 0, background: `linear-gradient(${side < 0 ? 100 : 260}deg, transparent ${20 + open * 50}%, rgba(255,240,205,${0.1 * (1 - open)}) ${30 + open * 50}%, transparent ${42 + open * 50}%)` }} />
        </div>
        {/* poignée */}
        <div style={{ position: "absolute", [side < 0 ? "right" : "left"]: lw * 0.08, top: h * 0.53, width: 10, height: 64, borderRadius: 5, background: `linear-gradient(180deg, #F0DDA8, ${C.gold})`, boxShadow: "0 2px 6px rgba(0,0,0,.4)" } as React.CSSProperties} />
        {/* tranche du battant (épaisseur) */}
        <div style={{ position: "absolute", top: lw * 0.02, height: h - lw * 0.02, width: 22, [side < 0 ? "left" : "left"]: side < 0 ? lw - 11 : -11, transform: "rotateY(90deg)", background: `linear-gradient(180deg, #F3E3B5, ${C.goldL})`, opacity: 0.9 * tw(open, 0.02, 0.2) } as React.CSSProperties} />
      </div>
    );
  };
  return (
    <AbsoluteFill>
      {/* l'hémicycle, derrière la porte : visible à travers l'ouverture, en parallaxe */}
      <AbsoluteFill style={{ clipPath: hole, opacity: tw(open, 0, 0.2) }}>
        <AbsoluteFill style={{ background: "#FFF6DF" }} />
        <Img src={staticFile(`teaser/photos/${photo}`)} style={{ position: "absolute", inset: 0, width: VW, height: VH, objectFit: "cover", objectPosition: photoPos, transform: `scale(${P})`, transformOrigin: `${cx}px ${Math.min(cy, VH * 0.62)}px`, filter: `saturate(.85) sepia(.18) contrast(1.06) brightness(${1 + bloom * 0.7})`, opacity: tw(open, 0, 0.35) }} />
        <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 55% at ${cx}px ${cy + h * 0.2 * Z}px, rgba(255,248,228,${0.95 * bloom}), rgba(255,240,205,${0.25 * bloom}) 55%, transparent 80%)` }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 70% at 50% 50%, transparent 55%, rgba(20,27,45,.45))" }} />
      </AbsoluteFill>
      {/* la porte, le chambranle et la lumière : avancent avec la caméra */}
      <AbsoluteFill style={{ transform: `scale(${Z})`, transformOrigin: `${cx}px ${cy}px` }}>
        {/* lumière au sol qui sort de la porte */}
        <div style={{ position: "absolute", left: cx - w * 1.6, top: cy + h / 2, width: w * 3.2, height: h, background: `radial-gradient(ellipse 50% 70% at 50% 0%, rgba(255,236,190,${0.6 * open}), rgba(216,188,122,${0.18 * open}) 45%, transparent 75%)`, clipPath: `polygon(${50 - 15.6 - 0.4 * (1 - open)}% 0, ${50 + 15.6 + 0.4 * (1 - open)}% 0, ${100 - 40 * (1 - open)}% 100%, ${40 * (1 - open)}% 100%)` }} />
        {/* filet de lumière sous la porte et entre les battants, avant l'ouverture */}
        <div style={{ position: "absolute", left: cx - w / 2, top: cy + h / 2 - 3, width: w, height: 6, background: "#FFF1CC", opacity: seam * (1 - open) * 0.9, filter: "blur(2px)", boxShadow: "0 0 30px 8px rgba(255,226,160,.6)" }} />
        <div style={{ position: "absolute", left: cx - 3, top: cy - h / 2 + 10, width: 6, height: h - 10, background: "#FFF1CC", opacity: seam * (1 - tw(open, 0.3, 0.6)), filter: "blur(1.5px)", boxShadow: "0 0 40px 10px rgba(255,226,160,.55)", transform: `scaleX(${1 + open * 10})` }} />
        {/* les battants */}
        <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, width: w, height: h, perspective: 1100, perspectiveOrigin: "50% 50%", transformStyle: "preserve-3d", opacity: tw(draw, 0, 0.5) }}>
          {leaf(-1)}{leaf(1)}
        </div>
        {/* halo autour de l'ouverture */}
        <div style={{ position: "absolute", left: cx - w * 1.2, top: cy - h * 0.85, width: w * 2.4, height: h * 1.7, background: `radial-gradient(ellipse 45% 45% at 50% 55%, rgba(255,230,170,${0.22 * open}), transparent 70%)`, mixBlendMode: "screen" }} />
        {/* chambranle tracé, double filet */}
        <svg style={{ position: "absolute", left: cx, top: cy, overflow: "visible" }} width="1" height="1">
          <path d={pth} fill="none" stroke={C.goldL} strokeWidth={5} strokeDasharray={per} strokeDashoffset={per * (1 - draw)} strokeLinecap="round" />
          <g transform={`scale(${(w + 44) / w} ${(h + 22) / h}) translate(0 ${-11 * h / (h + 22) * 0})`}>
            <path d={pth} fill="none" stroke="rgba(216,188,122,.35)" strokeWidth={2} strokeDasharray={per} strokeDashoffset={per * (1 - tw(f, at + 6, at + 30, 0, 1, INOUT))} />
          </g>
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Le champ de 348 points : réseau → hémicycle du Sénat                */
/* ------------------------------------------------------------------ */
type FieldProps = { w: number; h: number; clusters: Pt[]; spread: number; cx: number; cy: number; scale: number; build: number; snap: number; morph: number; dark: number; vote?: number; mine?: number; zoom?: [number, number, number]; dot: number; fade?: number; shift?: number; front?: number };
export const MINE = 140; // ton siège, au centre de l'hémicycle
export const Field: React.FC<FieldProps> = ({ w, h, clusters, spread, cx, cy, scale, build, snap, morph, dark, vote, mine, zoom, dot, fade, shift = 0, front }) => {
  const others = fade === undefined ? 1 : 1 - tw(useCurrentFrame(), fade, fade + 12, 0, 1, IN);
  const f = useCurrentFrame();
  const seats = React.useMemo(() => hemiSeats(SENAT_ROWS, 110, 330), []);
  const net = React.useMemo(() => makeNetwork(348, w, h, clusters, "f348", spread), [w, h, clusters, spread]);
  const order = React.useMemo(() => seats.map((_, i) => i).sort((p, q) => seats[q].a - seats[p].a), [seats]);
  const rank = React.useMemo(() => { const r: number[] = []; order.forEach((s, k) => { r[s] = k; }); return r; }, [order]);
  const z = zoom ? tw(f, zoom[0], zoom[1], 1, zoom[2], INOUT) : 1;
  const ms = seats[MINE];
  const ox = cx + ms.x * scale, oy = cy + ms.y * scale;
  const drift = (i: number, m = 0) => ({ x: net.nodes[i].x + (1 - m) * Math.sin(f / 19 + i * 1.7) * 6, y: net.nodes[i].y + (1 - m) * Math.cos(f / 23 + i * 2.3) * 6 });
  const inkC = (t: number) => `rgb(${Math.round(lerp(20, 247, t))},${Math.round(lerp(27, 243, t))},${Math.round(lerp(45, 234, t))})`;
  return (
    <svg width={w} height={h} style={{ position: "absolute", inset: 0, overflow: "visible", transform: `translateY(${zoom ? tw(f, zoom[0], zoom[1], 0, shift, INOUT) : 0}px) scale(${z})`, transformOrigin: `${ox}px ${oy}px` }}>
      {net.edges.map(([a, b], i) => {
        const pa = drift(a), pb = drift(b);
        const d0 = random(`fe${i}`) * 30; const p = tw(f, build + d0, build + d0 + 16, 0, 1, EXPO);
        const s = tw(f, snap + random(`fs${i}`) * 16, snap + random(`fs${i}`) * 16 + 8, 0, 1, IN);
        if (p <= 0 || s >= 1) return null;
        const mx = (pa.x + pb.x) / 2, my = (pa.y + pb.y) / 2;
        const ex = lerp(pa.x, pb.x, p), ey = lerp(pa.y, pb.y, p);
        return (
          <g key={i} stroke={inkC(dark)} strokeOpacity={0.35} strokeWidth={1.6} strokeLinecap="round">
            <line x1={pa.x} y1={pa.y} x2={s > 0 ? lerp(pa.x, mx, 1 - s) : ex} y2={s > 0 ? lerp(pa.y, my, 1 - s) : ey} />
            {s > 0 && <line x1={pb.x} y1={pb.y} x2={lerp(pb.x, mx, 1 - s)} y2={lerp(pb.y, my, 1 - s)} />}
          </g>
        );
      })}
      {net.nodes.map((_, i) => {
        // le i-ème point du réseau rejoint le siège de même rang (de gauche à droite)
        const seat = seats[order[i]];
        const m = tw(f, morph + (i / 348) * 26, morph + (i / 348) * 26 + 30, 0, 1, INOUT);
        const p = drift(i, m);
        const x = lerp(p.x, cx + seat.x * scale, m), y = lerp(p.y, cy + seat.y * scale, m);
        const appear = spr(f - build - random(`fn${i}`) * 20, 0.6, 1.8);
        const r = lerp(dot * 0.62, dot, m) * Math.max(0, appear);
        const si = order[i];
        const voted = vote !== undefined && f > vote + rank[si] * 0.08 && f < vote + rank[si] * 0.08 + 22 && (si * 7) % 10 < 7;
        const isMine = (mine !== undefined && si === MINE && f > mine) || (front !== undefined && seats[si].row === 0 && f > front + seats[si].k * 1.2);
        const glow = isMine ? 1 + 0.25 * Math.sin((f - (mine ?? 0)) / 5) : 1;
        return <circle key={i} cx={x} cy={y} r={r * (isMine ? 1.25 * glow : 1)} fill={isMine || voted ? C.goldL : inkC(dark)} opacity={isMine ? 1 : (voted ? 1 : lerp(1, 0.9, dark)) * others} />;
      })}
    </svg>
  );
};

/* Compteur aux chiffres fixes. */
export const Count: React.FC<{ from: number; to: number; a: number; b: number; size: number; color: string; serif?: boolean }> = ({ from, to, a, b, size, color, serif }) => {
  const f = useCurrentFrame();
  const v = Math.round(tw(f, a, b, from, to, EXPO));
  const k = tw(f, a - 4, a + 10, 0, 1, EXPO);
  return <div style={{ fontFamily: serif ? SERIF : SANS, fontWeight: serif ? 400 : 700, fontSize: size, color, letterSpacing: "-0.06em", lineHeight: 0.9, fontVariantNumeric: "tabular-nums", opacity: k, transform: `translateY(${(1 - k) * 40}px)`, textAlign: "center" }}>{v}</div>;
};

/* ------------------------------------------------------------------ */
/* Accroche : un siège vide, le tien, qu'un autre vient prendre        */
/* ------------------------------------------------------------------ */
type SeatHookProps = { cx: number; cy: number; zoom: [number, number][]; take: number; dim?: number };
export const SEAT = 140;
export const SeatHook: React.FC<SeatHookProps> = ({ cx, cy, zoom, take, dim = 0.32 }) => {
  const f = useCurrentFrame();
  const seats = React.useMemo(() => hemiSeats(SENAT_ROWS, 110, 330), []);
  const t = seats[SEAT];
  // caméra : part collée au siège, recule pour montrer l'hémicycle, petit choc à l'impact
  const hit = Math.exp(-Math.max(0, f - take) / 5) * (f >= take ? 1 : 0);
  const s = keys(f, zoom, SOFT) * (1 + hit * 0.05);
  const fly = tw(f, take - 9, take, 0, 1, IN);
  const sx = t.x + 150, sy = t.y - 260; // l'intrus arrive d'en haut à droite
  const wave = tw(f, take, take + 22, 0, 1, EXPO);
  const breathe = f < take ? 1 + 0.12 * Math.sin(f / 4) : 1;
  return (
    <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <g transform={`translate(${cx} ${cy}) scale(${s}) translate(${-t.x} ${-t.y})`}>
        {seats.map((p, i) => i === SEAT ? null : <circle key={i} cx={p.x} cy={p.y} r={8.6} fill={C.paper} opacity={dim + 0.25 * Math.max(0, 1 - Math.hypot(p.x - t.x, p.y - t.y) / 200)} />)}
        <defs><radialGradient id="halo"><stop offset="0%" stopColor={C.goldL} stopOpacity=".55" /><stop offset="100%" stopColor={C.goldL} stopOpacity="0" /></radialGradient></defs>
        {f < take + 6 && <circle cx={t.x} cy={t.y} r={30 * breathe} fill="url(#halo)" opacity={1 - tw(f, take, take + 6, 0, 1)} />}
        <circle cx={t.x} cy={t.y} r={8.6 * breathe} fill="none" stroke={C.goldL} strokeWidth={2.2} opacity={f < take ? 1 : 0.5} />
        {f < take && <circle cx={t.x} cy={t.y} r={4} fill={C.goldL} opacity={0.35 + 0.35 * Math.sin(f / 4)} />}
        {f >= take - 9 && <circle cx={lerp(sx, t.x, fly)} cy={lerp(sy, t.y, fly)} r={8.6} fill={C.paper} />}
        {f >= take && <circle cx={t.x} cy={t.y} r={8.6 + wave * 34} fill="none" stroke={C.goldL} strokeWidth={2.4 * (1 - wave)} opacity={1 - wave} />}
      </g>
    </svg>
  );
};
