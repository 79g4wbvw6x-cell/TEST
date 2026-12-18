import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BAR, BEAT, C, CL, Flash, Grain, Hemi, Photo, Rise, SANS, SERIF, Slam, loadFonts, pop, pulse, ramp, shake } from "./kit";
import credits from "../../../public/teaser/photos/credits.json";

loadFonts();
export const TEASER_DURATION = 20 * BAR + 30;

const H = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 700, color: C.paper, letterSpacing: "-0.055em", lineHeight: 0.9, textTransform: "uppercase", ...s });
const I = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SERIF, fontStyle: "italic", color: C.goldL, letterSpacing: "-0.01em", lineHeight: 0.95, ...s });
const Center: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center", padding: "0 70px", ...style }}>{children}</AbsoluteFill>
);

/* 0 · T'AS PAS DE RÉSEAU ? (0–2 s) */
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const words = ["T'AS", "PAS", "DE", "RÉSEAU ?"];
  const i = Math.min(3, Math.floor(f / BEAT));
  return (
    <AbsoluteFill style={{ background: C.ink, translate: shake(f, pulse(f) * 18) }}>
      <Photo src="foule-bleue.jpg" dark={0.15 + (1 - pulse(f)) * 0.35} punch={0.08} dur={60} />
      <Center><div key={i} style={H({ fontSize: i === 3 ? 196 : 300, color: i === 3 ? C.goldL : C.paper, scale: String(1 + pulse(f, BEAT, 0.12) * 0.35) })}>{words[i]}</div></Center>
    </AbsoluteFill>
  );
};

/* 1 · TOUT PASSE PAR LE PISTON (2–4 s) */
const Piston: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Photo src="senat-palais.jpg" zoom={[1.5, 1.25]} dark={0.6} dur={60} />
      <Center style={{ flexDirection: "column", gap: 20 }}>
        <Rise at={0} style={H({ fontSize: 92 })}>En politique,</Rise>
        <Rise at={10} style={H({ fontSize: 92 })}>tout passe par</Rise>
        <div style={{ translate: shake(f, f > 30 ? pulse(f - 30, 60, 0.2) * 22 : 0) }}>
          <Slam at={30} from={2.4} style={I({ fontSize: 250, marginTop: 30 })}>le piston.</Slam>
        </div>
      </Center>
      <Flash at={30} d={6} color={C.goldL} />
    </AbsoluteFill>
  );
};

/* 2 · UN STAGE ? UN CONTACT ? UN CONSEIL ? → PISTON (4–6 s) */
const Cards: React.FC = () => {
  const f = useCurrentFrame();
  const items = ["Un stage ?", "Un contact ?", "Un conseil ?"];
  const stamp = pop(f, 45, 8);
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <Center style={{ flexDirection: "column", gap: 34 }}>
        {items.map((t, k) => {
          const a = pop(f, k * BEAT, 9);
          return (
            <div key={k} style={{ opacity: a > 0 ? 1 : 0, translate: `${(1 - a) * (k % 2 ? 1 : -1) * 900}px 0px`, rotate: `${(k - 1) * 3}deg`, background: k === 1 ? C.ink : C.white, color: k === 1 ? C.paper : C.ink, border: `4px solid ${C.ink}`, borderRadius: 34, padding: "34px 60px", fontFamily: SANS, fontWeight: 700, fontSize: 104, letterSpacing: "-0.045em" }}>{t}</div>
          );
        })}
      </Center>
      {f >= 45 && (
        <Center>
          <div style={{ scale: String(interpolate(stamp, [0, 1], [2.6, 1])), rotate: "-14deg", border: `14px solid ${C.gold}`, color: C.goldD, borderRadius: 30, padding: "10px 50px", fontFamily: SANS, fontWeight: 700, fontSize: 210, letterSpacing: "-0.05em", background: "rgba(247,243,234,.88)", translate: shake(f, pulse(f - 45, 60, 0.15) * 26) }}>PISTON.</div>
        </Center>
      )}
    </AbsoluteFill>
  );
};

/* 3 · ET SI ON CHANGEAIT LES RÈGLES ? (6–8 s) */
const Rules: React.FC = () => {
  const f = useCurrentFrame();
  const t1 = "ET SI ON CHANGEAIT";
  const n = Math.floor(interpolate(f, [0, 24], [0, t1.length], CL));
  return (
    <AbsoluteFill style={{ background: C.ink, scale: String(interpolate(f, [0, 60], [1, 1.12])), translate: shake(f, interpolate(f, [30, 58], [0, 14], CL)) }}>
      <Center style={{ flexDirection: "column", gap: 10 }}>
        <div style={H({ fontSize: 108 })}>{t1.slice(0, n)}<span style={{ opacity: f % 8 < 4 ? 1 : 0, color: C.goldL }}>|</span></div>
        <Slam at={28} style={I({ fontSize: 210 })}>les règles ?</Slam>
      </Center>
      <Flash at={56} d={10} />
    </AbsoluteFill>
  );
};

/* 4 · MANDAT ZÉRO (8–12 s) — drop */
const LIT_SEQ = [[23, 2, 12], [2, 12, 19], [12, 19, 7], [19, 7, 25], [7, 25, 4], [25, 4, 15], [4, 15, 21], [15, 21, 9]];
const Logo: React.FC = () => {
  const f = useCurrentFrame();
  const fly = interpolate(f, [0, 22], [0, 1], { ...CL, easing: (x) => 1 - Math.pow(1 - x, 4) });
  const lit = f < 20 ? [] : LIT_SEQ[Math.floor((f - 20) / 8) % LIT_SEQ.length];
  const glow = 0.35 + pulse(f) * 0.4;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 42%, rgba(216,188,122,${glow * 0.45}) 0%, transparent 55%)` }} />
      <Center style={{ flexDirection: "column" }}>
        <div style={{ scale: String(1 + pulse(f) * 0.04) }}><Hemi rows={[5, 9, 13]} rin={9.5} rout={23.5} dot={2.45} width={720} color={C.paper} lit={lit} fly={fly} /></div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 26, marginTop: 70 }}>
          <Slam at={22} style={{ fontFamily: SANS, fontWeight: 600, fontSize: 168, color: C.paper, letterSpacing: "-0.05em" }}>Mandat</Slam>
          <Slam at={30} style={I({ fontSize: 196 })}>Zéro</Slam>
        </div>
        <Rise at={62} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 52, color: C.mist, marginTop: 40, letterSpacing: "-0.02em" }}>Le réseau de ceux qui n'en ont pas.</Rise>
      </Center>
      <Flash at={0} d={10} color={C.goldL} />
    </AbsoluteFill>
  );
};

/* 5 · POUR QUI (12–14 s) */
const ForWho: React.FC = () => {
  const f = useCurrentFrame();
  const w = ["16 – 25 ANS", "GRATUIT", "PARTOUT", "TOUS LES BORDS"];
  const i = Math.min(3, Math.floor(f / BEAT));
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Photo src="foule-scene.jpg" dark={0.25} punch={0.06} dur={60} pos="50% 40%" />
      <Center><div key={i} style={H({ fontSize: i === 3 ? 150 : 190, color: i % 2 ? C.goldL : C.paper, scale: String(1 + pulse(f, BEAT, 0.1) * 0.25) })}>{w[i]}</div></Center>
    </AbsoluteFill>
  );
};

/* 6 · LES MISSIONS (14–18 s) */
const MISS = [
  { tag: "Éclair · 5 min", pts: "+10", t: "Trouve qui est ton député" },
  { tag: "Éclair · 5 min", pts: "+10", t: "Donne ton avis sur une consultation" },
  { tag: "Terrain · 2 h", pts: "+50", t: "Assiste au conseil municipal" },
  { tag: "Terrain · 3 h", pts: "+50", t: "Aide ta mairie pour le forum" },
  { tag: "Grande mission", pts: "+150", t: "Une journée avec un élu" },
];
const Missions: React.FC = () => {
  const f = useCurrentFrame();
  const phone = pop(f, 4, 16);
  const chips = [{ t: "+10", x: -400, y: -330, at: 15 }, { t: "+50", x: 380, y: -120, at: 45 }, { t: "+50", x: -390, y: 160, at: 75 }, { t: "+150", x: 360, y: 420, at: 105 }];
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <AbsoluteFill style={{ clipPath: `inset(0 0 ${interpolate(f, [0, 14], [100, 52], CL)}% 0)` }}><Photo src="mairie-perpignan.jpg" dark={0.5} dur={120} /></AbsoluteFill>
      <AbsoluteFill style={{ clipPath: `inset(${interpolate(f, [60, 74], [100, 48], CL)}% 0 0 0)` }}><Photo src="panneau-perpignan.jpg" dark={0.5} dur={120} zoom={[1.3, 1.1]} /></AbsoluteFill>
      <div style={{ position: "absolute", top: 150, left: 0, right: 0, textAlign: "center" }}>
        <Rise at={0} style={H({ fontSize: 120 })}>Fais des</Rise>
        <Slam at={8} style={I({ fontSize: 190 })}>missions.</Slam>
      </div>
      <Center style={{ paddingTop: 330 }}>
        <div style={{ width: 600, height: 1080, borderRadius: 78, background: C.ink, padding: 18, boxShadow: "0 50px 120px rgba(0,0,0,.55)", translate: `0px ${(1 - phone) * 1200}px`, rotate: `${(1 - phone) * 8 - 2}deg` }}>
          <div style={{ width: "100%", height: "100%", borderRadius: 62, background: C.paper, overflow: "hidden", padding: "56px 36px", fontFamily: SANS }}>
            <div style={{ fontSize: 22, fontWeight: 600, letterSpacing: "0.16em", color: C.stone }}>PRÈS DE CHEZ TOI</div>
            <div style={{ fontFamily: SERIF, fontSize: 62, color: C.ink, marginTop: 8 }}>Tes missions</div>
            <div style={{ marginTop: 26, translate: `0px ${interpolate(f, [70, 110], [0, -160], CL)}px` }}>
              {MISS.map((m, k) => {
                const a = pop(f, 12 + k * BEAT * 1.6, 10);
                const done = k === 2 && f > 80;
                return (
                  <div key={k} style={{ opacity: a > 0 ? 1 : 0, translate: `${(1 - a) * 500}px 0px`, background: k === 2 ? C.ink : C.white, color: k === 2 ? C.paper : C.ink, border: k === 2 ? "none" : `3px solid ${C.line}`, borderRadius: 26, padding: "24px 26px", marginBottom: 18 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 21, fontWeight: 700, letterSpacing: "0.1em", textTransform: "uppercase", color: k === 2 ? C.goldL : C.goldD }}><span>{m.tag}</span><span>{m.pts}</span></div>
                    <div style={{ fontFamily: SERIF, fontSize: 40, lineHeight: 1.08, marginTop: 8 }}>{m.t}</div>
                    {done && <div style={{ marginTop: 12, fontSize: 24, fontWeight: 700, color: C.goldL, opacity: ramp(f, 80, 6) }}>✓ Validée par la mairie · +50</div>}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </Center>
      {chips.map((c, k) => {
        const a = pop(f, c.at, 10);
        return f >= c.at ? <div key={k} style={{ position: "absolute", left: 540 + c.x - 110, top: 1080 + c.y - 70, width: 220, textAlign: "center", scale: String(a * (1 + pulse(f, BEAT, 0.2) * 0.08)), background: C.gold, color: C.ink, borderRadius: 60, padding: "18px 0", fontFamily: SANS, fontWeight: 700, fontSize: 76, letterSpacing: "-0.04em", boxShadow: "0 20px 60px rgba(0,0,0,.4)" }}>{c.t}</div> : null;
      })}
    </AbsoluteFill>
  );
};

/* 7 · POINTS, NIVEAUX, BADGES (18–22 s) */
const Points: React.FC = () => {
  const f = useCurrentFrame();
  const xp = Math.round(interpolate(f, [0, 50], [0, 1240], { ...CL, easing: (x) => 1 - Math.pow(1 - x, 3) }));
  const prog = interpolate(f, [0, 50], [0, 1], CL);
  const lvl = f >= 50;
  const ring = ramp(f, 50, 22);
  const badges = ["Premier conseil", "Consultation", "Terrain ×5", "Débat", "Équipe", "Ambassadeur"];
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <div style={{ position: "absolute", top: 140, left: 0, right: 0, textAlign: "center" }}>
        <Rise at={0} style={H({ fontSize: 110, color: C.ink })}>Monte de</Rise>
        <Slam at={8} style={I({ fontSize: 180, color: C.goldD })}>niveau.</Slam>
      </div>
      <Center style={{ paddingTop: 60 }}>
        <div style={{ position: "relative", width: 640, height: 640 }}>
          <svg viewBox="0 0 640 640" style={{ position: "absolute", inset: 0, rotate: "-90deg" }}>
            <circle cx="320" cy="320" r="280" stroke={C.line} strokeWidth="30" fill="none" />
            <circle cx="320" cy="320" r="280" stroke={C.gold} strokeWidth="30" fill="none" strokeLinecap="round" strokeDasharray={`${2 * Math.PI * 280 * (lvl ? 0.12 : prog)} 9999`} />
          </svg>
          {lvl && <div style={{ position: "absolute", inset: -ring * 200, borderRadius: "50%", border: `${(1 - ring) * 26}px solid ${C.goldL}`, opacity: 1 - ring }} />}
          <Center style={{ flexDirection: "column", padding: 0 }}>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 190, letterSpacing: "-0.06em", color: C.ink, lineHeight: 1 }}>{xp.toLocaleString("fr-FR")}</div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 40, color: C.stone, letterSpacing: "0.1em" }}>POINTS</div>
            {lvl && <div style={{ marginTop: 26, background: C.ink, color: C.goldL, borderRadius: 50, padding: "14px 34px", fontFamily: SANS, fontWeight: 700, fontSize: 40, scale: String(pop(f, 50, 10)) }}>NIVEAU 3 · ACTEUR</div>}
          </Center>
        </div>
      </Center>
      <div style={{ position: "absolute", bottom: 170, left: 70, right: 70, display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 28 }}>
        {badges.map((b, k) => (
          <div key={k} style={{ textAlign: "center", scale: String(pop(f, 62 + k * 7, 9)) }}>
            <div style={{ width: 120, height: 120, borderRadius: 60, margin: "0 auto", background: k < 5 ? C.gold : C.line, display: "flex", alignItems: "center", justifyContent: "center" }}><div style={{ width: 44, height: 44, borderRadius: 22, background: C.white }} /></div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, marginTop: 12, color: C.ink }}>{b}</div>
          </div>
        ))}
      </div>
      <Flash at={50} d={6} color={C.goldL} />
    </AbsoluteFill>
  );
};

/* 8 · LES PORTES (22–26 s) */
const DOORS = [{ k: "Café · 30 min", t: "Avec une sénatrice" }, { k: "Immersion · 3 jours", t: "Aux côtés d'une députée" }, { k: "Stage · 2 mois", t: "Dans une collectivité" }];
const Doors: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <div style={{ position: "absolute", top: 150, left: 70, right: 70 }}>
        <Rise at={0} style={H({ fontSize: 104 })}>Plus tu montes,</Rise>
        <Rise at={8} style={I({ fontSize: 150 })}>plus les portes</Rise>
        <Rise at={14} style={I({ fontSize: 150 })}>s'ouvrent.</Rise>
      </div>
      <div style={{ position: "absolute", top: 760, left: 70, right: 70, display: "flex", flexDirection: "column", gap: 34 }}>
        {DOORS.map((d, k) => {
          const at = 12 + k * BEAT; const a = pop(f, at, 8); const open = ramp(f, at + 7, 6);
          return (
            <div key={k} style={{ opacity: a > 0 ? 1 : 0, translate: `${(1 - a) * 1100}px 0px`, background: open > 0.5 ? C.paper : C.ink2, color: open > 0.5 ? C.ink : C.paper, borderRadius: 34, padding: "38px 44px", display: "flex", alignItems: "center", gap: 34, boxShadow: open > 0.5 ? `0 0 ${80 * (1 - open) + 20}px rgba(216,188,122,.6)` : "none" }}>
              <svg viewBox="0 0 24 24" style={{ width: 90, height: 90, flex: "none" }}>
                <path d={`M7 11V8a5 5 0 0 1 10 0${open > 0.5 ? "" : "v3"}`} stroke={open > 0.5 ? C.gold : C.mist} strokeWidth="2.3" fill="none" strokeLinecap="round" style={{ translate: `0px ${-open * 3}px` }} />
                <rect x="4.5" y="11" width="15" height="10" rx="2.5" fill={open > 0.5 ? C.gold : C.mist} />
              </svg>
              <div>
                <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 30, letterSpacing: "0.12em", textTransform: "uppercase", color: open > 0.5 ? C.goldD : C.goldL }}>{d.k}</div>
                <div style={{ fontFamily: SERIF, fontSize: 70, lineHeight: 1.05, marginTop: 6 }}>{d.t}</div>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* 9 · SANS PISTON (24–26 s) */
const NoPiston: React.FC = () => {
  const f = useCurrentFrame();
  const real = "HUGO D. · PARIS";
  const anon = "CANDIDAT #027";
  const glyphs = "ABCDEFGHIJKLMNOPQRSTUVWXYZ#0123456789";
  const p = interpolate(f, [8, 30], [0, 1], CL);
  const txt = p >= 1 ? anon : Array.from({ length: anon.length }, (_, i) => (i / anon.length < p ? anon[i] : f < 8 ? real[i] ?? " " : glyphs[(f * 7 + i * 13) % glyphs.length])).join("");
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <Center style={{ flexDirection: "column", gap: 50 }}>
        <div style={{ background: C.white, border: `4px solid ${C.ink}`, borderRadius: 30, padding: "36px 50px", width: 860, textAlign: "left", rotate: "-2deg" }}>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 28, letterSpacing: "0.16em", color: C.stone }}>CANDIDATURE</div>
          <div style={{ fontFamily: "monospace", fontWeight: 700, fontSize: 74, color: C.ink, marginTop: 10 }}>{txt}</div>
          <div style={{ height: 18, background: C.line, borderRadius: 9, marginTop: 22, filter: `blur(${p * 8}px)` }} />
          <div style={{ height: 18, width: "70%", background: C.line, borderRadius: 9, marginTop: 14, filter: `blur(${p * 8}px)` }} />
        </div>
        <Slam at={30} style={H({ fontSize: 170, color: C.ink })}>Sans</Slam>
        <Slam at={36} style={I({ fontSize: 220, color: C.goldD, marginTop: -60 })}>piston.</Slam>
      </Center>
    </AbsoluteFill>
  );
};

/* 10 · LE SÉNAT (26–32 s) */
const Senat: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [6, 50], [0, 348], { ...CL, easing: (x) => 1 - Math.pow(1 - x, 3) }));
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Sequence durationInFrames={60}>
        <Photo src="senat-hemicycle-vertical.jpg" zoom={[1.05, 1.25]} dark={0.35} dur={60} tint={C.goldL} />
        <Center style={{ flexDirection: "column" }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 380, color: C.goldL, letterSpacing: "-0.06em", lineHeight: 0.85, scale: String(1 + pulse(f, BEAT, 0.15) * 0.05) }}>{n}</div>
          <Rise at={18} style={H({ fontSize: 120 })}>jeunes</Rise>
          <Rise at={26} style={I({ fontSize: 150, color: C.paper })}>au Sénat.</Rise>
        </Center>
      </Sequence>
      <Sequence from={60} durationInFrames={60}>
        <Photo src="senat-dome.jpg" zoom={[1.3, 1.08]} dark={0.4} dur={60} />
        <Center style={{ flexDirection: "column", gap: 10 }}>
          <Rise at={0} style={H({ fontSize: 120 })}>Ils écrivent</Rise>
          <Slam at={8} style={I({ fontSize: 230 })}>une loi.</Slam>
          <Slam at={32} from={2.2} style={{ marginTop: 60, rotate: "-6deg", border: `10px solid ${C.goldL}`, color: C.goldL, borderRadius: 24, padding: "12px 34px", fontFamily: SANS, fontWeight: 700, fontSize: 62, letterSpacing: "0.02em" }}>DÉPOSÉE AU PARLEMENT</Slam>
        </Center>
      </Sequence>
      <Sequence from={120} durationInFrames={60}>
        <Photo src="senat-hemicycle.jpg" zoom={[1.1, 1.3]} dark={0.4} dur={60} pos="50% 50%" />
        <Center style={{ flexDirection: "column", gap: 10 }}>
          <Rise at={0} style={H({ fontSize: 112 })}>Ils interrogent</Rise>
          <Slam at={8} style={I({ fontSize: 176 })}>le gouvernement.</Slam>
          <LiveBadge at={30} />
        </Center>
      </Sequence>
      <Flash at={60} d={6} /><Flash at={120} d={6} />
    </AbsoluteFill>
  );
};
const LiveBadge: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  return (
    <div style={{ marginTop: 60, display: "flex", alignItems: "center", gap: 20, background: C.paper, color: C.ink, borderRadius: 60, padding: "18px 40px", scale: String(pop(f, at, 10)), fontFamily: SANS, fontWeight: 700, fontSize: 58, letterSpacing: "0.04em" }}>
      <div style={{ width: 30, height: 30, borderRadius: 15, background: C.gold, opacity: Math.floor(f / 8) % 2 ? 0.35 : 1 }} />EN DIRECT
    </div>
  );
};

/* 11 · TA PLACE T'ATTEND (32–36 s) */
const YourSeat: React.FC = () => {
  const f = useCurrentFrame();
  const rows = [24, 28, 32, 36, 40, 44, 46, 48, 50];
  const lit = [10, 70, 133, 201, 250, 302, 340].map((x) => (x + Math.floor(f / 6) * 37) % 348);
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <div style={{ position: "absolute", top: 220, left: -40, right: -40 }}>
        <Hemi rows={rows} rin={110} rout={330} dot={8.6} width={1160} color={C.paper} opacity={0.85} lit={f > 40 ? lit : []} visible={interpolate(f, [0, 40], [0, 348], CL)} />
      </div>
      <div style={{ position: "absolute", top: 930, left: 70, right: 70, textAlign: "center" }}>
        <Slam at={30} style={H({ fontSize: 190 })}>Ta place</Slam>
        <Slam at={40} style={I({ fontSize: 240 })}>t'attend.</Slam>
      </div>
      <div style={{ position: "absolute", bottom: 230, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 20 }}>
        {["16 – 25 ans", "Gratuit", "Tous les bords"].map((p, k) => (
          <div key={k} style={{ border: `3px solid ${C.goldL}`, color: C.paper, borderRadius: 60, padding: "16px 30px", fontFamily: SANS, fontWeight: 600, fontSize: 38, scale: String(pop(f, 70 + k * 8, 10)) }}>{p}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* 12 · FIN (36–41 s) */
const Outro: React.FC<{ music?: boolean }> = ({ music = true }) => {
  const f = useCurrentFrame();
  const lit = f < 6 ? [23, 2, 12] : LIT_SEQ[Math.floor((f - 6) / 12) % LIT_SEQ.length];
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(216,188,122,.22) 0%, transparent 55%)" }} />
      <Center style={{ flexDirection: "column", paddingBottom: 180 }}>
        <div style={{ scale: String(pop(f, 0, 14)) }}><Hemi rows={[5, 9, 13]} rin={9.5} rout={23.5} dot={2.45} width={560} color={C.paper} lit={lit} /></div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: 56 }}>
          <Slam at={4} style={{ fontFamily: SANS, fontWeight: 600, fontSize: 140, color: C.paper, letterSpacing: "-0.05em" }}>Mandat</Slam>
          <Slam at={10} style={I({ fontSize: 164 })}>Zéro</Slam>
        </div>
        <Rise at={24} style={{ fontFamily: SANS, fontWeight: 500, fontSize: 50, color: C.mist, marginTop: 34 }}>Le réseau de ceux qui n'en ont pas.</Rise>
        <Rise at={40} style={{ marginTop: 70 }}><div style={{ background: C.goldL, color: C.ink, borderRadius: 70, padding: "26px 56px", fontFamily: SANS, fontWeight: 700, fontSize: 52, letterSpacing: "-0.02em" }}>Bientôt sur ton téléphone</div></Rise>
      </Center>
      <div style={{ position: "absolute", bottom: 70, left: 70, right: 70, textAlign: "center", fontFamily: SANS, fontSize: 19, lineHeight: 1.45, color: "#8D92A3", opacity: ramp(f, 40, 12) }}>
        {music ? "Musique : « Take a Chance », Kevin MacLeod (incompetech.com), CC BY 4.0 · " : ""}Photos : {(credits as { auteur: string; licence: string }[]).map((c) => `${c.auteur} (${c.licence})`).join(" · ")} · via Wikimedia Commons
      </div>
    </AbsoluteFill>
  );
};

const SCENES: [React.FC, number, number][] = [
  [Hook, 0, 60], [Piston, 60, 60], [Cards, 120, 60], [Rules, 180, 60], [Logo, 240, 120], [ForWho, 360, 60],
  [Missions, 420, 120], [Points, 540, 120], [Doors, 660, 60], [NoPiston, 720, 60], [Senat, 780, 180], [YourSeat, 960, 120], [Outro, 1080, 150],
];

export const Teaser: React.FC<{ music?: boolean }> = ({ music = true }) => (
  <AbsoluteFill style={{ background: C.ink }}>
    {SCENES.map(([S, from, d], i) => (
      <Sequence key={i} from={from} durationInFrames={d}>{S === Outro ? <Outro music={music} /> : <S />}</Sequence>
    ))}
    <Grain />
    {music && <Audio src={staticFile("teaser/musique.wav")} />}
  </AbsoluteFill>
);
