import React from "react";
import { Img, staticFile } from "remotion";
import { C, EXPO, IN, INOUT, SANS, SERIF, lerp, spr, tw } from "./core";

/* ------------------------------------------------------------------ */
/* Appareil                                                            */
/* ------------------------------------------------------------------ */
export const PW = 600, PH = 1260, BEZ = 14;
export const SW = PW - 2 * BEZ, SH = PH - 2 * BEZ;
const R = 100;

type PhoneProps = { x: number; y: number; scale?: number; rx?: number; ry?: number; rz?: number; children?: React.ReactNode; shadow?: number };
/** Téléphone en 3D : châssis métal, épaisseur, verre, ombre portée. */
export const Phone: React.FC<PhoneProps> = ({ x, y, scale = 1, rx = 0, ry = 0, rz = 0, children, shadow = 1 }) => {
  const glareX = 30 + ry * 2.2;
  return (
    <>
      <div style={{ position: "absolute", left: x - PW * scale * 0.5, top: y + PH * scale * 0.47, width: PW * scale, height: 80 * scale, borderRadius: "50%", background: "rgba(0,0,0,.55)", filter: `blur(${44 * scale}px)`, opacity: shadow, transform: `translateX(${-ry * 3 * scale}px) scaleX(${1 - Math.abs(ry) / 90})` }} />
      <div style={{ position: "absolute", left: x - PW / 2, top: y - PH / 2, width: PW, height: PH, perspective: 2600 }}>
        <div style={{ width: PW, height: PH, transformStyle: "preserve-3d", transform: `scale(${scale}) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)` }}>
          {Array.from({ length: 9 }, (_, i) => (
            <div key={i} style={{ position: "absolute", inset: 0, borderRadius: R, background: i === 8 ? "#0B0E15" : `linear-gradient(90deg, #5A6072, #23283A ${30 + i}%, #3B4152 70%, #686F82)`, transform: `translateZ(${-(i + 1) * 2.2}px)` }} />
          ))}
          {/* boutons latéraux */}
          <div style={{ position: "absolute", left: -5, top: 250, width: 6, height: 70, borderRadius: 3, background: "#3E4456", transform: "translateZ(-10px)" }} />
          <div style={{ position: "absolute", left: -5, top: 350, width: 6, height: 120, borderRadius: 3, background: "#3E4456", transform: "translateZ(-10px)" }} />
          <div style={{ position: "absolute", right: -5, top: 330, width: 6, height: 170, borderRadius: 3, background: "#3E4456", transform: "translateZ(-10px)" }} />
          <div style={{ position: "absolute", inset: 0, borderRadius: R, background: "linear-gradient(145deg, #6B7286 0%, #2B3042 18%, #191D29 50%, #333A4D 82%, #7A8196 100%)", boxShadow: "inset 0 0 0 1.5px rgba(255,255,255,.28), inset 0 0 0 6px #0A0C12" }}>
            <div style={{ position: "absolute", inset: BEZ, borderRadius: R - BEZ, overflow: "hidden", background: C.paper }}>
              {children}
              {/* île dynamique */}
              <div style={{ position: "absolute", left: SW / 2 - 92, top: 20, width: 184, height: 54, borderRadius: 27, background: "#05060A" }} />
              {/* reflet du verre */}
              <div style={{ position: "absolute", inset: 0, background: `linear-gradient(115deg, transparent ${glareX}%, rgba(255,255,255,.10) ${glareX + 8}%, transparent ${glareX + 22}%)`, pointerEvents: "none" }} />
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

/* ------------------------------------------------------------------ */
/* Icônes (trait 2, grille 24)                                         */
/* ------------------------------------------------------------------ */
const P: Record<string, React.ReactNode> = {
  hall: <><path d="M3 10 12 4l9 6" /><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8" /><path d="M3 20h18" /></>,
  chat: <><path d="M4 5h16v11H9l-5 4z" /><path d="M8 9.5h8M8 12.5h5" /></>,
  people: <><circle cx="9" cy="8" r="3.2" /><path d="M3 19c.6-3.3 3-5 6-5s5.4 1.7 6 5" /><circle cx="17" cy="9" r="2.4" /><path d="M16.5 14c2.3.2 3.9 1.7 4.5 4.5" /></>,
  search: <><circle cx="10.5" cy="10.5" r="6" /><path d="m15 15 5 5" /></>,
  target: <><circle cx="12" cy="12" r="8" /><circle cx="12" cy="12" r="4" /><circle cx="12" cy="12" r="0.8" /></>,
  map: <><path d="M9 4 3 6.5v13.5l6-2.5 6 2.5 6-2.5V4l-6 2.5z" /><path d="M9 4v13.5M15 6.5V20" /></>,
  door: <><path d="M6 21V4.5A1.5 1.5 0 0 1 7.5 3h9A1.5 1.5 0 0 1 18 4.5V21" /><path d="M3.5 21h17" /><circle cx="14.6" cy="12.5" r=".9" /></>,
  user: <><circle cx="12" cy="8" r="4" /><path d="M4.5 20c1-3.8 4-5.6 7.5-5.6s6.5 1.8 7.5 5.6" /></>,
  cal: <><rect x="3.5" y="5" width="17" height="15" rx="2.5" /><path d="M3.5 9.5h17M8 3v4M16 3v4" /></>,
  pin: <><path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z" /><circle cx="12" cy="10" r="2.3" /></>,
  back: <path d="M15 5l-7 7 7 7" />,
  share: <><path d="M12 15V3M7.5 7.5 12 3l4.5 4.5" /><path d="M5 12v7.5h14V12" /></>,
  coffee: <><path d="M4 9h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z" /><path d="M17 10.5h1.5a2.5 2.5 0 0 1 0 5H17" /><path d="M8 3.5c0 1.5 1.5 1.5 1.5 3M12 3.5c0 1.5 1.5 1.5 1.5 3" /></>,
  case: <><rect x="3" y="7" width="18" height="13" rx="2.5" /><path d="M9 7V5a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 15 5v2M3 12.5h18" /></>,
  star: <path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8-4.3-4.1 5.9-.8z" />,
};
export const Icon: React.FC<{ name: string; size: number; color: string; stroke?: number; style?: React.CSSProperties }> = ({ name, size, color, stroke = 1.9, style }) => (
  <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" style={{ display: "block", flex: "none", ...style }}>{P[name]}</svg>
);
/** Cadenas qui s'ouvre (o de 0 à 1). */
export const Lock: React.FC<{ o: number; size: number; color: string; open: string }> = ({ o, size, color, open }) => {
  const c = o > 0.5 ? open : color;
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} fill="none" style={{ display: "block", flex: "none", overflow: "visible" }}>
      <g style={{ transform: `translateY(${-o * 3.2}px) rotate(${o * -28}deg)`, transformOrigin: "17px 11px" }}><path d="M7 11V8a5 5 0 0 1 10 0v3" stroke={c} strokeWidth={2.2} strokeLinecap="round" /></g>
      <rect x="4.5" y="11" width="15" height="10" rx="2.6" fill={c} />
    </svg>
  );
};
/** Coche tracée (p de 0 à 1). */
export const Check: React.FC<{ p: number; size: number; color: string; stroke?: number }> = ({ p, size, color, stroke = 2.4 }) => (
  <svg viewBox="0 0 24 24" width={size} height={size} fill="none" style={{ display: "block" }}>
    <path d="M5 12.5l4.5 4.5L19 7.5" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={22} strokeDashoffset={22 * (1 - p)} />
  </svg>
);

/* ------------------------------------------------------------------ */
/* Éléments d'interface                                                */
/* ------------------------------------------------------------------ */
const StatusBar: React.FC<{ dark?: boolean }> = ({ dark }) => {
  const c = dark ? C.paper : C.ink;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 92, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "8px 52px 0 62px", fontFamily: SANS, fontWeight: 600, fontSize: 25, color: c, zIndex: 5 }}>
      <span style={{ letterSpacing: "-0.01em" }}>9:41</span>
      <div style={{ display: "flex", gap: 9, alignItems: "center" }}>
        <svg width="30" height="20" viewBox="0 0 30 20">{[0, 1, 2, 3].map((i) => <rect key={i} x={i * 8} y={14 - i * 4.4} width="5.5" height={6 + i * 4.4} rx="1.4" fill={c} />)}</svg>
        <svg width="28" height="20" viewBox="0 0 24 18" fill="none" stroke={c} strokeWidth="2.4" strokeLinecap="round"><path d="M2 6.5a14.5 14.5 0 0 1 20 0M5.5 10a9.5 9.5 0 0 1 13 0M9 13.5a4.5 4.5 0 0 1 6 0" /></svg>
        <svg width="44" height="22" viewBox="0 0 44 22"><rect x="1" y="1" width="37" height="20" rx="6" fill="none" stroke={c} strokeOpacity=".45" strokeWidth="2" /><rect x="4" y="4" width="28" height="14" rx="3.5" fill={c} /><rect x="40" y="7.5" width="3" height="7" rx="1.5" fill={c} fillOpacity=".45" /></svg>
      </div>
    </div>
  );
};
const Caption: React.FC<{ children: React.ReactNode; color?: string; style?: React.CSSProperties }> = ({ children, color = C.goldD, style }) => (
  <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 17, letterSpacing: "0.16em", textTransform: "uppercase", color, ...style }}>{children}</div>
);
const TabBar: React.FC<{ active: number }> = ({ active }) => (
  <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 124, background: "rgba(255,253,248,.88)", backdropFilter: "blur(18px)", borderTop: `1.5px solid ${C.line}`, display: "flex", justifyContent: "space-around", paddingTop: 16, zIndex: 4 }}>
    {[["target", "Missions"], ["map", "Carte"], ["door", "Portes"], ["user", "Profil"]].map(([ic, l], i) => (
      <div key={l} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6, fontFamily: SANS, fontWeight: 600, fontSize: 15, color: i === active ? C.ink : "#A39D8E" }}>
        <Icon name={ic} size={34} color={i === active ? C.ink : "#A39D8E"} stroke={i === active ? 2.2 : 1.9} />{l}
      </div>
    ))}
  </div>
);
/** Anneau de progression. */
export const Ring: React.FC<{ size: number; p: number; stroke: number; track: string; color: string; children?: React.ReactNode }> = ({ size, p, stroke, track, color, children }) => {
  const r = (size - stroke) / 2; const L = 2 * Math.PI * r;
  return (
    <div style={{ position: "relative", width: size, height: size, flex: "none" }}>
      <svg width={size} height={size} style={{ position: "absolute", inset: 0, transform: "rotate(-90deg)" }}>
        <circle cx={size / 2} cy={size / 2} r={r} stroke={track} strokeWidth={stroke} fill="none" />
        <circle cx={size / 2} cy={size / 2} r={r} stroke={color} strokeWidth={stroke} fill="none" strokeLinecap="round" strokeDasharray={`${Math.max(0.001, L * Math.min(1, p))} ${L}`} />
      </svg>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>{children}</div>
    </div>
  );
};
/** Doigt : point de contact translucide avec onde au toucher. */
export const Touch: React.FC<{ f: number; x: number; y: number; at: number; hold?: number }> = ({ f, x, y, at, hold = 10 }) => {
  const t = f - at; if (t < -8 || t > hold + 14) return null;
  const inn = tw(f, at - 8, at, 0, 1, EXPO); const out = tw(f, at + hold, at + hold + 10, 0, 1, IN);
  const ring = tw(f, at, at + 16, 0, 1, EXPO);
  return (
    <div style={{ position: "absolute", left: x, top: y, zIndex: 8, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: -38, top: -38, width: 76, height: 76, borderRadius: 38, background: "rgba(20,27,45,.22)", border: "2px solid rgba(255,255,255,.7)", transform: `scale(${lerp(1.4, t >= 0 && t < 4 ? 0.85 : 1, inn)})`, opacity: inn * (1 - out) }} />
      {t >= 0 && <div style={{ position: "absolute", left: -38, top: -38, width: 76, height: 76, borderRadius: 38, border: `3px solid ${C.gold}`, transform: `scale(${1 + ring * 1.6})`, opacity: (1 - ring) * 0.8 }} />}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Écran 1 : accueil                                                   */
/* ------------------------------------------------------------------ */
export const MISSIONS = [
  { ic: "hall", t: "Assiste au conseil municipal", m: "Ce soir · 19 h · 2 h", pts: 50 },
  { ic: "chat", t: "Donne ton avis : pistes cyclables", m: "En ligne · 5 min", pts: 10 },
  { ic: "people", t: "Aide au forum des associations", m: "Samedi · 3 h", pts: 50 },
  { ic: "search", t: "Qui est ton député ?", m: "Quiz · 3 min", pts: 10 },
];
export const HOME_ROW_Y = (i: number) => 556 + i * 146; // position verticale des missions dans l'écran
export const Home: React.FC<{ f: number; pts?: number; press?: number; enter?: number }> = ({ f, pts = 1190, press = -99, enter = 0 }) => {
  const a = (i: number) => tw(f, enter + i * 3, enter + i * 3 + 22, 0, 1, EXPO);
  const p = Math.min(1, (pts - 1000) / 250);
  return (
    <div style={{ position: "absolute", inset: 0, background: C.paper, fontFamily: SANS }}>
      <StatusBar />
      <div style={{ position: "absolute", left: 36, right: 36, top: 104, opacity: a(0), transform: `translateY(${(1 - a(0)) * 30}px)` }}>
        <Caption color={C.stone}>Mardi 14 octobre</Caption>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 6 }}>
          <div style={{ fontWeight: 600, fontSize: 56, letterSpacing: "-0.045em", color: C.ink }}>Salut Inès</div>
          <div style={{ width: 70, height: 70, borderRadius: 35, background: `linear-gradient(140deg, ${C.goldL}, ${C.gold})`, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, fontSize: 26, color: C.ink }}>IB</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 28, right: 28, top: 236, height: 236, borderRadius: 40, background: C.ink, display: "flex", alignItems: "center", gap: 30, padding: "0 32px", opacity: a(1), transform: `translateY(${(1 - a(1)) * 40}px)`, overflow: "hidden" }}>
        <div style={{ position: "absolute", right: -60, top: -80, width: 300, height: 300, borderRadius: 150, background: "radial-gradient(circle, rgba(216,188,122,.28), transparent 70%)" }} />
        <Ring size={168} p={p * a(1)} stroke={14} track="rgba(247,243,234,.12)" color={C.goldL}>
          <div style={{ fontWeight: 700, fontSize: 40, letterSpacing: "-0.04em", color: C.paper }}>{Math.round(pts).toLocaleString("fr-FR")}</div>
          <div style={{ fontWeight: 500, fontSize: 17, color: C.mist, marginTop: -2 }}>points</div>
        </Ring>
        <div>
          <Caption color={C.goldL}>Niveau 2</Caption>
          <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 50, color: C.paper, lineHeight: 1.05, marginTop: 2 }}>Engagée</div>
          <div style={{ width: 236, height: 10, borderRadius: 5, background: "rgba(247,243,234,.14)", marginTop: 16, overflow: "hidden" }}><div style={{ width: `${p * 100 * a(1)}%`, height: "100%", borderRadius: 5, background: C.goldL }} /></div>
          <div style={{ fontWeight: 500, fontSize: 18, color: C.mist, marginTop: 10 }}>Encore {Math.max(0, 1250 - Math.round(pts))} pts avant <span style={{ color: C.paper }}>Acteur</span></div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 36, right: 36, top: 500, display: "flex", justifyContent: "space-between", alignItems: "baseline", opacity: a(2) }}>
        <div style={{ fontWeight: 600, fontSize: 30, letterSpacing: "-0.03em", color: C.ink }}>Près de chez toi</div>
        <div style={{ fontWeight: 600, fontSize: 20, color: C.goldD }}>Voir la carte</div>
      </div>
      {MISSIONS.map((m, i) => {
        const k = a(3 + i); const pr = i === 0 ? tw(f, press, press + 4, 0, 1) * (1 - tw(f, press + 6, press + 12, 0, 1)) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: 28, right: 28, top: HOME_ROW_Y(i), height: 132, borderRadius: 32, background: C.white, border: `1.5px solid ${C.line}`, display: "flex", alignItems: "center", gap: 20, padding: "0 26px 0 22px", opacity: k, transform: `translateY(${(1 - k) * 60}px) scale(${1 - pr * 0.035})`, boxShadow: "0 10px 26px rgba(20,27,45,.05)" }}>
            <div style={{ width: 80, height: 80, borderRadius: 24, background: C.paper2, display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name={m.ic} size={40} color={C.goldD} /></div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontWeight: 600, fontSize: 24, letterSpacing: "-0.02em", color: C.ink, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{m.t}</div>
              <div style={{ fontWeight: 500, fontSize: 19, color: C.stone, marginTop: 4 }}>{m.m}</div>
            </div>
            <div style={{ fontWeight: 700, fontSize: 25, color: C.goldD, letterSpacing: "-0.02em" }}>+{m.pts}</div>
          </div>
        );
      })}
      <TabBar active={0} />
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Écran 2 : fiche mission, puis validation                            */
/* ------------------------------------------------------------------ */
export const BTN_Y = SH - 150; // position du bouton « Je participe »
export const Mission: React.FC<{ f: number; press: number; done: number }> = ({ f, press, done }) => {
  const pr = tw(f, press, press + 4, 0, 1) * (1 - tw(f, press + 6, press + 12, 0, 1));
  const sheet = spr(f - done, 0.78, 1.5);
  const chk = tw(f, done + 8, done + 24, 0, 1, INOUT);
  const plus = Math.round(tw(f, done + 10, done + 34, 0, 50, EXPO));
  return (
    <div style={{ position: "absolute", inset: 0, background: C.paper, fontFamily: SANS }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 500, overflow: "hidden" }}>
        <Img src={staticFile("teaser/photos/mairie-perpignan.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.15 - tw(f, 0, 120, 0, 0.1, (x) => x)})` }} />
        <div style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, rgba(20,27,45,.45) 0%, rgba(20,27,45,0) 30%, rgba(247,243,234,0) 62%, ${C.paper} 100%)` }} />
      </div>
      <StatusBar dark />
      <div style={{ position: "absolute", left: 28, top: 104, width: 66, height: 66, borderRadius: 33, background: "rgba(255,253,248,.85)", display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name="back" size={32} color={C.ink} stroke={2.4} /></div>
      <div style={{ position: "absolute", right: 28, top: 104, width: 66, height: 66, borderRadius: 33, background: "rgba(255,253,248,.85)", display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name="share" size={30} color={C.ink} stroke={2.2} /></div>
      <div style={{ position: "absolute", left: 36, right: 36, top: 470 }}>
        <Caption>Mission terrain · 2 h · +50 pts</Caption>
        <div style={{ fontWeight: 600, fontSize: 50, letterSpacing: "-0.045em", lineHeight: 1.04, color: C.ink, marginTop: 12 }}>Assiste au conseil municipal</div>
        <div style={{ display: "flex", gap: 28, marginTop: 22, fontWeight: 500, fontSize: 21, color: C.stone }}>
          <span style={{ display: "flex", gap: 8, alignItems: "center" }}><Icon name="cal" size={26} color={C.goldD} />Ce soir, 19 h</span>
          <span style={{ display: "flex", gap: 8, alignItems: "center" }}><Icon name="pin" size={26} color={C.goldD} />Hôtel de ville</span>
        </div>
        <div style={{ height: 1.5, background: C.line, margin: "30px 0 24px" }} />
        <div style={{ fontWeight: 600, fontSize: 25, color: C.ink, marginBottom: 14 }}>Ta mission</div>
        {["Arrive dix minutes avant", "Note une décision votée", "Raconte-la en trois lignes"].map((s, i) => (
          <div key={i} style={{ display: "flex", gap: 16, alignItems: "center", marginBottom: 16, fontWeight: 500, fontSize: 22, color: "#3A3F4E" }}>
            <div style={{ width: 40, height: 40, borderRadius: 20, border: `2px solid ${C.gold}`, display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700, fontSize: 18, color: C.goldD }}>{i + 1}</div>{s}
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 28, right: 28, top: BTN_Y, height: 104, borderRadius: 36, background: C.ink, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 34px", transform: `scale(${1 - pr * 0.04})` }}>
        <span style={{ fontWeight: 600, fontSize: 28, color: C.paper, letterSpacing: "-0.02em" }}>Je participe</span>
        <span style={{ fontWeight: 700, fontSize: 24, color: C.goldL }}>+50 pts</span>
      </div>
      {/* feuille de validation */}
      {f >= done && (
        <>
          <div style={{ position: "absolute", inset: 0, background: "rgba(20,27,45,.35)", opacity: Math.min(1, sheet) }} />
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 560, borderRadius: "48px 48px 0 0", background: C.white, transform: `translateY(${(1 - sheet) * 600}px)`, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 22 }}>
            <div style={{ width: 70, height: 7, borderRadius: 4, background: C.line }} />
            <div style={{ width: 168, height: 168, borderRadius: 84, background: C.ink, marginTop: 44, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.6 + 0.4 * spr(f - done - 4, 0.5, 1.8)})` }}><Check p={chk} size={96} color={C.goldL} stroke={2.6} /></div>
            <div style={{ fontWeight: 700, fontSize: 70, letterSpacing: "-0.05em", color: C.ink, marginTop: 30 }}>+{plus} <span style={{ fontSize: 34, fontWeight: 600, color: C.goldD, letterSpacing: "-0.02em" }}>points</span></div>
            <div style={{ fontWeight: 500, fontSize: 22, color: C.stone, marginTop: 8 }}>Mission validée par la mairie</div>
          </div>
        </>
      )}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Écran 3 : progression et niveau                                     */
/* ------------------------------------------------------------------ */
export const Level: React.FC<{ f: number; from?: number; up?: number }> = ({ f, from = 1190, up = 26 }) => {
  const pts = Math.round(tw(f, 4, up, from, 1250, INOUT));
  const p = (pts - 1000) / 250;
  const lv = f >= up;
  const burst = tw(f, up, up + 26, 0, 1, EXPO);
  const b = (i: number) => spr(f - up - 8 - i * 5, 0.5, 1.6);
  return (
    <div style={{ position: "absolute", inset: 0, background: C.paper, fontFamily: SANS }}>
      <StatusBar />
      <div style={{ position: "absolute", left: 36, top: 108 }}><Caption color={C.stone}>Ta progression</Caption></div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 170, display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative" }}>
          {lv && Array.from({ length: 18 }, (_, i) => {
            const a = (i / 18) * Math.PI * 2; const d = 210 + burst * 120;
            return <div key={i} style={{ position: "absolute", left: 210 + Math.cos(a) * d - 7, top: 210 + Math.sin(a) * d - 7, width: 14, height: 14, borderRadius: 7, background: i % 3 ? C.goldL : C.gold, opacity: 1 - burst, transform: `scale(${1 - burst * 0.5})` }} />;
          })}
          <Ring size={420} p={lv ? 1 : p} stroke={24} track={C.paper2} color={lv ? C.gold : C.goldL}>
            <div style={{ fontWeight: 700, fontSize: 96, letterSpacing: "-0.06em", color: C.ink, lineHeight: 1 }}>{pts.toLocaleString("fr-FR")}</div>
            <div style={{ fontWeight: 500, fontSize: 22, color: C.stone, marginTop: 4 }}>points</div>
          </Ring>
          <div style={{ position: "absolute", inset: -14, borderRadius: "50%", border: `3px solid ${C.goldL}`, transform: `scale(${1 + burst * 0.18})`, opacity: lv ? 1 - burst : 0 }} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center" }}>
        <Caption color={C.goldD}>{lv ? "Niveau 3 débloqué" : "Niveau 2"}</Caption>
        <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 76, color: C.ink, lineHeight: 1.05, marginTop: 6, transform: `scale(${lv ? 0.85 + 0.15 * spr(f - up, 0.45, 1.8) : 1})` }}>{lv ? "Acteur" : "Engagée"}</div>
      </div>
      <div style={{ position: "absolute", left: 36, right: 36, top: 840 }}>
        <div style={{ fontWeight: 600, fontSize: 25, color: C.ink, marginBottom: 22 }}>Tes badges</div>
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          {[["hall", "Premier conseil"], ["chat", "Consultation"], ["people", "Terrain ×5"]].map(([ic, l], i) => (
            <div key={l} style={{ width: 150, textAlign: "center", transform: `scale(${Math.max(0, b(i))})` }}>
              <div style={{ width: 128, height: 128, borderRadius: 64, margin: "0 auto", background: `conic-gradient(from 210deg, ${C.goldL}, ${C.gold}, ${C.goldD}, ${C.gold}, ${C.goldL})`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 12px 26px rgba(134,102,31,.25)" }}>
                <div style={{ width: 100, height: 100, borderRadius: 50, background: C.ink, display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name={ic} size={46} color={C.goldL} /></div>
              </div>
              <div style={{ fontWeight: 600, fontSize: 18, color: C.ink, marginTop: 12 }}>{l}</div>
            </div>
          ))}
        </div>
      </div>
      <TabBar active={3} />
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Écran 4 : les portes                                                */
/* ------------------------------------------------------------------ */
export const DOORS = [
  { ic: "coffee", k: "Café · 30 min", t: "Avec une sénatrice" },
  { ic: "door", k: "Immersion · 3 jours", t: "Aux côtés d'une députée" },
  { ic: "case", k: "Stage · 2 mois", t: "Dans une collectivité" },
];
export const DOOR_ROW_Y = (i: number) => 330 + i * 214;
export const Doors: React.FC<{ f: number; unlock: number[] }> = ({ f, unlock }) => (
  <div style={{ position: "absolute", inset: 0, background: C.ink, fontFamily: SANS }}>
    <StatusBar dark />
    <div style={{ position: "absolute", right: -160, top: -120, width: 600, height: 600, borderRadius: 300, background: "radial-gradient(circle, rgba(216,188,122,.22), transparent 70%)" }} />
    <div style={{ position: "absolute", left: 36, right: 36, top: 112 }}>
      <Caption color={C.goldL}>Tes portes</Caption>
      <div style={{ fontWeight: 600, fontSize: 50, letterSpacing: "-0.045em", lineHeight: 1.04, color: C.paper, marginTop: 10 }}>Ce que ton<br />engagement <span style={{ fontFamily: SERIF, fontStyle: "italic", fontWeight: 400, color: C.goldL, letterSpacing: "-0.01em" }}>ouvre</span></div>
    </div>
    {DOORS.map((d, i) => {
      const o = tw(f, unlock[i], unlock[i] + 12, 0, 1, INOUT);
      const glow = tw(f, unlock[i] + 4, unlock[i] + 26, 0, 1, EXPO);
      const k = tw(f, i * 4, i * 4 + 22, 0, 1, EXPO);
      return (
        <div key={i} style={{ position: "absolute", left: 28, right: 28, top: DOOR_ROW_Y(i), height: 190, borderRadius: 36, background: o > 0.5 ? C.paper : C.ink2, border: `1.5px solid ${o > 0.5 ? C.paper : "rgba(247,243,234,.1)"}`, display: "flex", alignItems: "center", gap: 26, padding: "0 30px", opacity: k, transform: `translateY(${(1 - k) * 60}px)`, boxShadow: `0 0 ${60 * (1 - glow)}px rgba(216,188,122,${0.7 * (o > 0.5 ? 1 - glow : 0)})` }}>
          <div style={{ width: 104, height: 132, borderRadius: "52px 52px 14px 14px", background: o > 0.5 ? C.ink : C.ink3, display: "flex", alignItems: "center", justifyContent: "center" }}><Icon name={d.ic} size={50} color={o > 0.5 ? C.goldL : C.mist} /></div>
          <div style={{ flex: 1 }}>
            <Caption color={o > 0.5 ? C.goldD : C.goldL}>{d.k}</Caption>
            <div style={{ fontWeight: 600, fontSize: 31, letterSpacing: "-0.03em", color: o > 0.5 ? C.ink : C.paper, marginTop: 8 }}>{d.t}</div>
          </div>
          <Lock o={o} size={46} color={C.mist} open={C.gold} />
        </div>
      );
    })}
  </div>
);
