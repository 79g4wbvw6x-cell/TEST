import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame } from "remotion";
import { C, Cam, Dust, Grain, IN, INOUT, Line, SANS, Stage, keys, lerp, loadFonts, spr, tw } from "./core";
import { BTN_Y, DOOR_ROW_Y, Doors, HOME_ROW_Y, Home, Level, Mission, Phone, SH, SW, Touch } from "./phone";
import { Count, DoorShot, Field, LogoBuild, Network, SeatHook } from "./scenes";
import credits from "../../../public/teaser/photos/credits.json";

loadFonts();
export const PRESENTATION_DURATION = 2460; // 82 s, calé sur « Inspired » (120 BPM)
const W = 1920, H = 1080;
const AT = (left: number, top: number, extra: React.CSSProperties = {}): React.CSSProperties => ({ position: "absolute", left, top, ...extra });
const MID = (top: number): React.CSSProperties => ({ position: "absolute", left: 0, right: 0, top });

/* Titre en deux temps : une ligne droite, une ligne italique dorée, une précision discrète. */
const Title: React.FC<{ x: number; y: number; a: string; b: string; note?: string; at: number; out?: number; size?: number; dark?: boolean; align?: "left" | "center" }> = ({ x, y, a, b, note, at, out, size = 70, dark, align = "left" }) => {
  const box: React.CSSProperties = align === "left" ? AT(x, y) : MID(y);
  return (
    <div style={box}>
      <Line text={a} at={at} out={out} size={size} align={align} color={dark ? C.ink : C.paper} />
      <Line text={b} at={at + 7} out={out === undefined ? undefined : out + 2} size={size * 1.32} serif align={align} color={dark ? C.goldD : C.goldL} style={{ marginTop: -size * 0.12 }} />
      {note && <Line text={note} at={at + 16} out={out === undefined ? undefined : out + 4} size={size * 0.46} weight={500} stagger={0.35} tracking="-0.01em" align={align} color={dark ? C.stone : C.mist} style={{ marginTop: size * 0.32 }} />}
    </div>
  );
};

/* 0–10 s · le réseau */
const CL = [{ x: 0.18, y: 0.3 }, { x: 0.4, y: 0.22 }, { x: 0.62, y: 0.34 }, { x: 0.83, y: 0.24 }];
const Hook: React.FC = () => (
  <Stage glow={0.14} gy={40}>
    <SeatHook cx={960} cy={360} zoom={[[0, 8], [60, 2.2], [150, 1.9]]} take={78} dim={0.26} />
    <AbsoluteFill style={{ background: `linear-gradient(0deg, ${C.ink} 0%, rgba(20,27,45,.92) 36%, rgba(20,27,45,0) 56%)` }} />
    <Title x={0} y={560} align="center" a="Qui obtient le premier stage" b="en politique ?" at={6} out={70} size={68} />
    <Title x={0} y={560} align="center" a="Celui qui connaît" b="déjà quelqu'un." at={84} out={140} size={68} />
  </Stage>
);
const Net: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Stage glow={0.1}>
      <Cam k={[[0, 1], [160, 1.16]]} ox={960} oy={900}><Network w={W} h={H} clusters={CL} n={84} spread={120} seed="pres" build={-10} dot={6} color={C.paper} edge="rgba(247,243,234,.28)" lone={{ x: 960, y: 960, at: 30, reach: 66 }} dim={tw(f, 30, 70) * 0.5} ty={tw(f, 0, 160, 0, -60, (x) => x)} /></Cam>
      <Title x={0} y={590} align="center" a="Ceux qui n'ont aucun réseau" b="restent à la porte." at={14} out={128} size={64} />
    </Stage>
  );
};

/* 10–14 s · et si le mérite suffisait ? */
const Turn: React.FC = () => {
  const f = useCurrentFrame();
  const y = tw(f, 0, 36, 900, 700, INOUT);
  const beat = f < 96 ? Math.exp(-((f % 30) / 30) / 0.25) : 0;
  const r = 9 * (1 + spr(f - 4, 0.5, 1.2) * 1.6) * (1 + beat * 0.14) + tw(f, 90, 120, 0, 1300, IN);
  return (
    <Stage glow={0.1 + tw(f, 0, 90, 0, 0.16)}>
      <Cam k={[[0, 1], [120, 1.1]]} ox={960} oy={700}>
      <div style={{ position: "absolute", left: 960 - r * 3, top: y - r * 3, width: r * 6, height: r * 6, borderRadius: "50%", background: "radial-gradient(circle, rgba(216,188,122,.32), transparent 65%)" }} />
      <div style={{ position: "absolute", left: 960 - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: C.goldL }} />
      <Title x={0} y={300} align="center" a="Et si le mérite" b="suffisait ?" at={14} out={80} size={84} />
      </Cam>
    </Stage>
  );
};

/* 14–22 s · Mandat Zéro */
const Logo: React.FC = () => {
  const f = useCurrentFrame();
  const z = tw(f, 214, 240, 1, 1.8, IN); const o = 1 - tw(f, 226, 240, 0, 1, IN);
  return (
    <Stage glow={0.2}>
      <AbsoluteFill style={{ transform: `scale(${z})`, opacity: o, transformOrigin: "960px 470px" }}>
        <Cam k={[[0, 1], [214, 1.08]]} ox={960} oy={470}><LogoBuild cx={960} cy={470} width={560} at={0} from={1300} word={124} wordGap={72} tagline="Le réseau de ceux qui n'en ont pas." tagSize={40} /></Cam>
      </AbsoluteFill>
    </Stage>
  );
};

/* 22–44 s · l'application */
const push = (t: number, at: number) => tw(t, at, at + 16, 0, 1, INOUT);
const Screen: React.FC<{ t: number; inAt?: number; outAt?: number; children: React.ReactNode }> = ({ t, inAt, outAt, children }) => {
  const i = inAt === undefined ? 1 : push(t, inAt); const o = outAt === undefined ? 0 : push(t, outAt);
  if (i <= 0 || o >= 1) return null;
  return <div style={{ position: "absolute", inset: 0, transform: `translateX(${(1 - i) * SW - o * SW * 0.3}px)`, filter: o > 0 ? `brightness(${1 - o * 0.35})` : undefined, boxShadow: i < 1 ? "-30px 0 60px rgba(0,0,0,.25)" : undefined }}>{children}</div>;
};
const App: React.FC = () => {
  const t = useCurrentFrame();
  const e = spr(t, 0.8, 0.8);
  const zoom = tw(t, 612, 654, 0, 1, INOUT);
  const scale = lerp(0.7, 4.4, zoom);
  const ry = lerp(keys(t, [[40, -16], [150, -16], [180, -8], [330, -8], [360, -18], [480, -18], [510, -10], [624, -10]]), 0, zoom) + (1 - e) * -30;
  const rx = lerp(7, 0, zoom) + (1 - e) * 26;
  const rz = lerp(keys(t, [[40, -1.5], [180, 1], [360, -1], [510, 0.5], [624, 0]]), 0, zoom) + (1 - e) * 6;
  const dx = 28 + 30 + 52 - SW / 2, dy = DOOR_ROW_Y(0) + 95 - SH / 2;
  const y = lerp(lerp(1700, 560, e) + Math.sin(t / 30) * 6, 600 - dy * scale, zoom);
  const x = lerp(lerp(1500, 1360, e), 1340 - dx * scale, zoom);
  return (
    <Stage glow={0.18} gx={70} gy={50}>
      <Title x={150} y={330} a="Une application" b="de missions citoyennes." note="De cinq minutes à une journée, près de chez soi." at={14} out={130} />
      <Title x={150} y={330} a="Chaque mission validée" b="rapporte des points." note="Validée par la structure qui accueille le jeune." at={156} out={300} />
      <Title x={150} y={330} a="Les points font" b="monter de niveau." note="Une progression visible, des badges, un parcours." at={330} out={460} />
      <Title x={150} y={330} a="Les niveaux ouvrent" b="des portes réelles." note="Un café avec un élu, une immersion, un stage." at={490} out={610} />
      <Phone x={x} y={y} scale={scale} rx={rx} ry={ry} rz={rz} shadow={1 - zoom}>
        <Screen t={t} outAt={136}><Home f={t} press={124} enter={10} /></Screen>
        <Screen t={t} inAt={136} outAt={320}><Mission f={t - 136} press={70} done={78} /></Screen>
        <Screen t={t} inAt={320} outAt={476}><Level f={t - 320} from={1190} up={40} /></Screen>
        <Screen t={t} inAt={476}><Doors f={t - 476} unlock={[40, 60, 80]} /></Screen>
        <Touch f={t} x={300} y={HOME_ROW_Y(0) + 66} at={124} />
        <Touch f={t} x={SW / 2 + 60} y={BTN_Y + 52} at={206} />
      </Phone>
      <AbsoluteFill style={{ background: C.ink, opacity: tw(t, 648, 660, 0, 1) }} />
    </Stage>
  );
};

/* 44–52 s · la porte */
const Door: React.FC = () => (
  <Stage glow={0.14} gx={70} gy={60}>
    <Cam k={[[0, 1], [204, 1.12]]} ox={1340} oy={600}><DoorShot cx={1340} cy={600} w={420} h={700} at={0} push={150} pushDur={56} zEnd={12} /></Cam>
    <Title x={150} y={360} a="Des opportunités" b="qui passaient par relation." note="Désormais, elles se gagnent." at={14} out={152} />
    <AbsoluteFill style={{ background: C.paper, opacity: tw(useCurrentFrame(), 212, 240, 0, 1, INOUT) }} />
  </Stage>
);

/* 52–72 s · sélection à l'aveugle, puis le Sénat */
const FCL = [{ x: 0.56, y: 0.3 }, { x: 0.82, y: 0.28 }, { x: 0.6, y: 0.72 }, { x: 0.85, y: 0.7 }];
const Senate: React.FC = () => {
  const f = useCurrentFrame();
  const wipe = tw(f, 196, 236, 0, 2400, INOUT);
  const fp = { w: W, h: H, clusters: FCL, spread: 130, cx: 1270, cy: 880, scale: 1.25, build: 0, snap: 124, morph: 210, vote: 376, front: 486, dot: 9.5 };
  return (
    <AbsoluteFill style={{ background: C.paper, overflow: "hidden" }}>
      <Cam k={[[0, 1], [196, 1.04], [600, 1.14]]} ox={1760} oy={900}>
      <Field {...fp} dark={0} />
      <AbsoluteFill style={{ clipPath: `circle(${wipe}px at 1270px 880px)`, background: C.ink }}>
        <Img src={staticFile("teaser/photos/senat-hemicycle.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) brightness(.8)", opacity: tw(f, 240, 290, 0, 0.08), mixBlendMode: "screen" }} />
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 50% 50% at 66% 70%, rgba(216,188,122,.16), transparent 70%)" }} />
        <Field {...fp} dark={1} />
      </AbsoluteFill>
      </Cam>
      <Title x={150} y={330} dark a="Une sélection" b="à l'aveugle." note="Ni nom, ni école, ni ville : seul l'engagement compte." at={10} out={110} />
      <Title x={150} y={330} dark a="L'élu choisit parmi trois" b="finalistes inconnus." note="Les liens de connivence n'ont plus de prise." at={124} out={196} />
      <div style={{ ...AT(150, 250), opacity: 1 - tw(f, 356, 366, 0, 1, IN) }}><Count from={0} to={348} a={256} b={300} size={230} color={C.goldL} /></div>
      <div style={AT(150, 480)}><Line text="jeunes au Sénat," at={266} out={354} size={92} serif color={C.paper} align="left" /></div>
      <div style={AT(150, 590)}><Line text="un par siège de sénateur." at={274} out={356} size={40} weight={500} color={C.mist} align="left" tracking="-0.01em" /></div>
      <Title x={150} y={330} a="Ils votent une loi," b="déposée au Parlement." note="Et posent leur question au gouvernement." at={372} out={470} />
      <Title x={150} y={330} a="Le premier rang" b="vous est réservé." note="Élus, entreprises, fondations." at={486} />
    </AbsoluteFill>
  );
};

/* 72–82 s · fin */
const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const u = tw(f, 78, 104, 0, 1, INOUT);
  return (
    <Stage glow={0.18}>
      <Cam k={[[0, 1], [300, 1.08]]} ox={960} oy={560}><LogoBuild cx={960} cy={360} width={400} at={0} word={100} wordGap={58} tagline="Le réseau de ceux qui n'en ont pas." tagSize={34} /></Cam>
      <div style={MID(700)}><Line text="Rejoignez l'aventure dès le premier jour." at={60} size={52} weight={500} stagger={0.4} tracking="-0.025em" /></div>
      <div style={{ position: "absolute", left: 960 - 360 * u, top: 778, width: 720 * u, height: 2, background: C.goldL }} />
      <div style={{ ...MID(806), textAlign: "center", fontFamily: SANS, fontWeight: 500, fontSize: 32, color: C.mist, opacity: tw(f, 92, 112) }}>[adresse e-mail] · [site internet]</div>
      <div style={{ ...MID(1010), padding: "0 120px", textAlign: "center", fontFamily: SANS, fontSize: 15, lineHeight: 1.5, color: "#7E8396", opacity: tw(f, 100, 120) }}>
        Musique : « Inspired », Kevin MacLeod (incompetech.com), CC BY 4.0 · Photos : {(credits as { auteur: string; licence: string }[]).map((c) => `${c.auteur} (${c.licence})`).join(" · ")} · via Wikimedia Commons
      </div>
    </Stage>
  );
};


/* Enchaînement : chaque scène prolonge la précédente de quelques images, la suivante apparaît en fondu par-dessus. */
const Fade: React.FC<{ d: number; children: React.ReactNode }> = ({ d, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: d ? tw(f, 0, d, 0, 1, INOUT) : 1 }}>{children}</AbsoluteFill>;
};
const SCENES: [React.FC<any>, number, number, number][] = [[Hook, 0, 150, 0], [Net, 150, 150, 12], [Turn, 300, 120, 0], [Logo, 420, 240, 0], [App, 660, 660, 0], [Door, 1320, 240, 0], [Senate, 1560, 600, 0], [Outro, 2160, 300, 16]];

export const Presentation: React.FC = () => (
  <AbsoluteFill style={{ background: C.ink }}>
    {SCENES.map(([S, from, d, xf], i) => <Sequence key={i} from={from} durationInFrames={d + (SCENES[i + 1]?.[3] ?? 0)}><Fade d={xf}><S /></Fade></Sequence>)}
    <Dust w={W} h={H} n={60} />
    <Grain opacity={0.05} />
    <Audio src={staticFile("presentation/musique.wav")} />
  </AbsoluteFill>
);
