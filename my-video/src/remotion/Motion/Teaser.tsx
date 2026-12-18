import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { C, Cam, Dust, Grain, IN, INOUT, Line, SANS, Stage, keys, lerp, loadFonts, spr, tw } from "./core";
import { DOOR_ROW_Y, Doors, HOME_ROW_Y, Home, BTN_Y, Level, Mission, Phone, SH, SW, Touch } from "./phone";
import { Count, DoorShot, Field, LogoBuild, Network, SeatHook } from "./scenes";
import credits from "../../../public/teaser/photos/credits.json";

loadFonts();
export const TEASER_DURATION = 1290; // 43 s à 30 i/s, calé sur la musique (120 BPM : un temps = 15 images)
const W = 1080, H = 1920;
const ABS = (top: number, extra: React.CSSProperties = {}): React.CSSProperties => ({ position: "absolute", left: 0, right: 0, top, ...extra });

/* 0–4 s · accroche : ta place, prise par piston */
const CLUSTERS = [{ x: 0.26, y: 0.2 }, { x: 0.73, y: 0.17 }, { x: 0.3, y: 0.44 }, { x: 0.75, y: 0.41 }];
const Hook: React.FC = () => (
  <Stage glow={0.16} gy={60}>
    <SeatHook cx={540} cy={1180} zoom={[[0, 10], [56, 3.6], [120, 2.9]]} take={60} />
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${C.ink} 0%, rgba(20,27,45,.92) 28%, rgba(20,27,45,0) 46%)` }} />
    <div style={ABS(250)}><Line text="Cette place" at={-16} out={46} size={130} dur={16} /></div>
    <div style={ABS(390)}><Line text="était pour toi." at={-8} out={48} size={150} serif color={C.goldL} /></div>
    <div style={ABS(250)}><Line text="Elle est prise." at={57} size={130} /></div>
    <div style={ABS(390)}><Line text="Par piston." at={74} size={190} serif color={C.goldL} /></div>
  </Stage>
);

/* 2–4 s · pas de réseau, pas de place */
const Net: React.FC = () => {
  const f = useCurrentFrame();
  const ty = tw(f, 22, 58, 0, -260, INOUT);
  return (
    <Stage glow={0.12}>
      <Network w={W} h={H} clusters={CLUSTERS} n={64} spread={150} seed="hook" build={-16} dot={7} color={C.paper} edge="rgba(247,243,234,.3)" lone={{ x: 540, y: 1560, at: 10, reach: 30 }} dim={tw(f, 26, 44)} ty={ty} />
      <div style={ABS(1090)}><Line text="Pas de réseau ?" at={0} out={28} size={120} /></div>
      <div style={ABS(960)}><Line text="Pas de place." at={30} out={56} size={170} serif color={C.goldL} /></div>
    </Stage>
  );
};

/* 4–8 s · et si on changeait les règles ? Le point devient lumière. */
const Rules: React.FC = () => {
  const f = useCurrentFrame();
  const y = tw(f, 0, 34, 1300, 1060, INOUT);
  const beat = f < 96 ? Math.exp(-((f % 15) / 15) / 0.25) : 0;
  const r = 10.5 * (1 + spr(f - 4, 0.5, 1.4) * 1.6) * (1 + beat * 0.18) + tw(f, 92, 120, 0, 1500, IN);
  return (
    <Stage glow={0.1 + tw(f, 0, 90, 0, 0.18)}>
      <Cam k={[[0, 1], [120, 1.1]]} ox={540} oy={1060}>
      <div style={{ position: "absolute", left: 540 - r * 3, top: y - r * 3, width: r * 6, height: r * 6, borderRadius: "50%", background: "radial-gradient(circle, rgba(216,188,122,.35), transparent 65%)" }} />
      <div style={{ position: "absolute", left: 540 - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: C.goldL }} />
      <div style={ABS(560)}><Line text="Et si on changeait" at={18} out={84} size={100} /></div>
      <div style={ABS(670)}><Line text="les règles ?" at={26} out={86} size={176} serif color={C.goldL} /></div>
      </Cam>
    </Stage>
  );
};

/* 8–12 s · Mandat Zéro */
const Logo: React.FC = () => {
  const f = useCurrentFrame();
  const z = tw(f, 98, 120, 1, 2.2, IN); const o = 1 - tw(f, 108, 120, 0, 1, IN);
  return (
    <Stage glow={0.22}>
      <AbsoluteFill style={{ transform: `scale(${z})`, opacity: o, transformOrigin: "540px 860px" }}>
        <Cam k={[[0, 1], [98, 1.06]]} ox={540} oy={860}><LogoBuild cx={540} cy={860} width={760} at={0} from={1500} word={150} wordGap={96} tagline="Le réseau de ceux qui n'en ont pas." tagSize={44} /></Cam>
      </AbsoluteFill>
    </Stage>
  );
};

/* 12–22 s · l'application */
const push = (t: number, at: number) => tw(t, at, at + 14, 0, 1, INOUT);
const Screen: React.FC<{ t: number; inAt?: number; outAt?: number; children: React.ReactNode }> = ({ t, inAt, outAt, children }) => {
  const i = inAt === undefined ? 1 : push(t, inAt); const o = outAt === undefined ? 0 : push(t, outAt);
  if (i <= 0 || o >= 1) return null;
  return <div style={{ position: "absolute", inset: 0, transform: `translateX(${(1 - i) * SW - o * SW * 0.3}px)`, filter: o > 0 ? `brightness(${1 - o * 0.35})` : undefined, boxShadow: i < 1 ? "-30px 0 60px rgba(0,0,0,.25)" : undefined }}>{children}</div>;
};
const App: React.FC = () => {
  const t = useCurrentFrame();
  const e = spr(t, 0.72, 1.05);
  const zoom = tw(t, 262, 294, 0, 1, INOUT);
  const scale = lerp(0.92, 4.6, zoom);
  const ry = lerp(keys(t, [[30, -14], [60, -14], [84, 12], [146, 12], [170, -12], [218, -12], [242, 10], [272, 10]]), 0, zoom) + (1 - e) * -26;
  const rx = lerp(9, 0, zoom) + (1 - e) * 34;
  const rz = lerp(keys(t, [[30, -2], [84, 1.5], [170, -1.5], [242, 1], [272, 0]]), 0, zoom) + (1 - e) * 10;
  // la caméra plonge dans la vignette de la première porte, qui devient la porte de la scène suivante
  const dx = 28 + 30 + 52 - SW / 2, dy = DOOR_ROW_Y(0) + 95 - SH / 2;
  const y = lerp(lerp(2500, 1130, e) + Math.sin(t / 24) * 8, 1250 - dy * scale, zoom);
  const x = lerp(540, 540 - dx * scale, zoom);
  return (
    <Stage glow={0.2} gy={60}>
      <div style={ABS(180)}><Line text="Des missions" at={10} out={84} size={112} /></div>
      <div style={ABS(292)}><Line text="près de chez toi." at={16} out={86} size={104} serif color={C.goldL} /></div>
      <div style={ABS(180)}><Line text="Des points" at={96} out={146} size={112} /></div>
      <div style={ABS(292)}><Line text="à chaque action." at={102} out={148} size={104} serif color={C.goldL} /></div>
      <div style={ABS(180)}><Line text="Tu montes" at={168} out={216} size={112} /></div>
      <div style={ABS(292)}><Line text="de niveau." at={174} out={218} size={104} serif color={C.goldL} /></div>
      <div style={ABS(180)}><Line text="Et des portes" at={230} out={268} size={112} /></div>
      <div style={ABS(292)}><Line text="s'ouvrent." at={236} out={270} size={104} serif color={C.goldL} /></div>
      <Phone x={x} y={y} scale={scale} rx={rx} ry={ry} rz={rz} shadow={1 - zoom}>
        <Screen t={t} outAt={52}><Home f={t} press={42} enter={6} /></Screen>
        <Screen t={t} inAt={52} outAt={150}><Mission f={t - 52} press={46} done={52} /></Screen>
        <Screen t={t} inAt={150} outAt={222}><Level f={t - 150} up={26} /></Screen>
        <Screen t={t} inAt={222}><Doors f={t - 222} unlock={[22, 34, 46]} /></Screen>
        <Touch f={t} x={300} y={HOME_ROW_Y(0) + 66} at={42} />
        <Touch f={t} x={SW / 2 + 60} y={BTN_Y + 52} at={98} />
      </Phone>
      <AbsoluteFill style={{ background: C.ink, opacity: tw(t, 290, 300, 0, 1) }} />
    </Stage>
  );
};

/* 22–26 s · la porte */
const Door: React.FC = () => (
  <Stage glow={0.16} gy={70}>
    <DoorShot cx={540} cy={1250} w={520} h={860} at={0} push={54} pushDur={48} photoPos="50% 60%" />
    <div style={ABS(180)}><Line text="Celles qu'on" at={8} out={56} size={96} /></div>
    <div style={ABS(290)}><Line text="n'ouvrait que" at={13} out={58} size={96} /></div>
    <div style={ABS(390)}><Line text="par relation." at={18} out={60} size={156} serif color={C.goldL} /></div>
    <AbsoluteFill style={{ background: C.paper, opacity: tw(useCurrentFrame(), 100, 120, 0, 1, INOUT) }} />
  </Stage>
);

/* 26–36 s · sans piston, puis les 348 au Sénat */
const FCL = [{ x: 0.25, y: 0.55 }, { x: 0.73, y: 0.51 }, { x: 0.3, y: 0.8 }, { x: 0.74, y: 0.77 }];
const Senate: React.FC = () => {
  const f = useCurrentFrame();
  // l'encre gagne l'écran depuis le centre de l'hémicycle
  const wipe = tw(f, 100, 134, 0, 2400, INOUT);
  const clip = `circle(${wipe}px at 540px 1240px)`;
  const fp = { w: W, h: H, clusters: FCL, spread: 170, cx: 540, cy: 1240, scale: 1.45, build: 0, snap: 60, morph: 112, vote: 212, mine: 250, zoom: [262, 300, 2.4] as [number, number, number], dot: 11, fade: 284, shift: 300 };
  return (
    <AbsoluteFill style={{ background: C.paper, overflow: "hidden" }}>
      <Cam k={[[0, 1], [262, 1.1]]} ox={553} oy={1221}>
      <Field {...fp} dark={0} />
      <AbsoluteFill style={{ clipPath: clip, background: C.ink }}>
        <Img src={staticFile("teaser/photos/senat-hemicycle-vertical.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) brightness(.8)", opacity: tw(f, 140, 180, 0, 0.1) * (1 - tw(f, 262, 290, 0, 1)), mixBlendMode: "screen" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 45% at 50% 52%, rgba(216,188,122,.16), transparent 70%)" }} />
        <Field {...fp} dark={1} />
      </AbsoluteFill>
      </Cam>
      <div style={ABS(220)}><Line text="Ici, on te choisit" at={6} out={52} size={92} color={C.ink} /></div>
      <div style={ABS(330)}><Line text="pour ce que tu fais." at={12} out={54} size={116} serif color={C.goldD} /></div>
      <div style={ABS(220)}><Line text="Pas pour qui" at={60} out={102} size={110} color={C.ink} /></div>
      <div style={ABS(345)}><Line text="tu connais." at={66} out={104} size={156} serif color={C.goldD} /></div>
      <div style={{ ...ABS(200), opacity: 1 - tw(f, 200, 210, 0, 1, IN) }}><Count from={0} to={348} a={146} b={186} size={300} color={C.goldL} /></div>
      <div style={ABS(500)}><Line text="jeunes au Sénat." at={156} out={200} size={110} serif color={C.paper} /></div>
      <div style={ABS(250)}><Line text="Ils votent une loi" at={210} out={246} size={96} color={C.paper} /></div>
      <div style={ABS(360)}><Line text="déposée au Parlement." at={216} out={248} size={104} serif color={C.goldL} /></div>
      <div style={ABS(170)}><Line text="Ta place" at={260} size={150} color={C.paper} /></div>
      <div style={ABS(330)}><Line text="t'attend." at={266} size={190} serif color={C.goldL} /></div>
    </AbsoluteFill>
  );
};

/* 36–41 s · fin */
const Outro: React.FC<{ music: boolean }> = ({ music }) => {
  const f = useCurrentFrame();
  const u = tw(f, 82, 104, 0, 1, INOUT);
  return (
    <Stage glow={0.2}>
      <Cam k={[[0, 1], [150, 1.07]]} ox={540} oy={1161}><LogoBuild cx={540} cy={1000} width={620} at={0} from={34} fromY={1221} word={140} wordGap={86} tagline="Le réseau de ceux qui n'en ont pas." tagSize={42} /></Cam>
      <div style={ABS(1470)}><Line text="Bientôt sur ton téléphone" at={70} size={54} weight={500} stagger={0.6} tracking="-0.03em" /></div>
      <div style={{ position: "absolute", left: 540 - 300 * u, top: 1546, width: 600 * u, height: 3, background: C.goldL, borderRadius: 2 }} />
      <div style={{ ...ABS(1780), padding: "0 80px", textAlign: "center", fontFamily: SANS, fontSize: 18, lineHeight: 1.5, color: "#7E8396", opacity: tw(f, 90, 110) }}>
        {music ? "Musique : « Exit the Premises », Kevin MacLeod (incompetech.com), CC BY 4.0 · " : ""}Photos : {(credits as { auteur: string; licence: string }[]).map((c) => `${c.auteur} (${c.licence})`).join(" · ")} · via Wikimedia Commons
      </div>
    </Stage>
  );
};


/* Enchaînement : chaque scène prolonge la précédente de quelques images, la suivante apparaît en fondu par-dessus. */
const Fade: React.FC<{ d: number; children: React.ReactNode }> = ({ d, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: d ? tw(f, 0, d, 0, 1, INOUT) : 1 }}>{children}</AbsoluteFill>;
};
const SCENES: [React.FC<any>, number, number, number][] = [[Hook, 0, 120, 0], [Net, 120, 60, 8], [Rules, 180, 120, 0], [Logo, 300, 120, 0], [App, 420, 300, 0], [Door, 720, 120, 0], [Senate, 840, 300, 0], [Outro, 1140, 150, 0]];

export const Teaser: React.FC<{ music?: boolean }> = ({ music = true }) => (
  <AbsoluteFill style={{ background: C.ink }}>
    {SCENES.map(([S, from, d, xf], i) => <Sequence key={i} from={from} durationInFrames={d + (SCENES[i + 1]?.[3] ?? 0)}><Fade d={xf}><S music={music} /></Fade></Sequence>)}
    <Dust w={W} h={H} />
    <Grain opacity={0.06} />
    {music && <Audio src={staticFile("teaser/musique.wav")} />}
  </AbsoluteFill>
);
