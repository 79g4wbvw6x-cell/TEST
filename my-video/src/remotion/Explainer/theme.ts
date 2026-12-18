import { continueRender, delayRender, Easing, interpolate, staticFile } from "remotion";

export const C = {
  ink: "#141B2D",
  ink2: "#1E2740",
  paper: "#F7F3EA",
  paper2: "#EEE7D6",
  white: "#FFFDF8",
  gold: "#B08A3E",
  goldD: "#86661F",
  goldL: "#D8BC7A",
  stone: "#6F6A5C",
  line: "#D9D0BC",
  mist: "#B9BCC7",
};

export const SERIF = "'IS', Georgia, serif";
export const SANS = "'DM', Arial, sans-serif";
export const GEIST = "'GE', Arial, sans-serif"; // logotype « Mandat »
export const FPS = 30;

let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === "undefined") return;
  loaded = true;
  const h = delayRender("Polices");
  const f = (fam: string, file: string, desc: FontFaceDescriptors) =>
    new FontFace(fam, `url(${staticFile(`explainer/${file}`)}) format('woff2')`, desc);
  const faces = [
    f("IS", "instrument-serif-latin-400-normal.woff2", { style: "normal" }),
    f("IS", "instrument-serif-latin-400-italic.woff2", { style: "italic" }),
    f("DM", "dm-sans-latin-400-normal.woff2", { weight: "400" }),
    f("DM", "dm-sans-latin-500-normal.woff2", { weight: "500" }),
    f("DM", "dm-sans-latin-700-normal.woff2", { weight: "700" }),
    f("GE", "geist-sans-latin-600-normal.woff2", { weight: "600" }),
  ];
  Promise.all(faces.map((x) => x.load())).then((all) => {
    all.forEach((x) => document.fonts.add(x));
    continueRender(h);
  });
};

const EASE = Easing.bezier(0.16, 1, 0.3, 1);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0 → 1 entre start et start + dur, avec une courbe douce. */
export const ramp = (frame: number, start: number, dur = 18) =>
  interpolate(frame, [start, start + dur], [0, 1], { ...CL, easing: EASE });

/** Style d'apparition : fondu + légère montée. */
export const rise = (frame: number, start: number, dist = 36, dur = 20): React.CSSProperties => {
  const a = ramp(frame, start, dur);
  return { opacity: a, translate: `0px ${(1 - a) * dist}px` };
};

/** Style d'apparition par la gauche ou la droite. */
export const slide = (frame: number, start: number, dx = 60, dur = 22): React.CSSProperties => {
  const a = ramp(frame, start, dur);
  return { opacity: a, translate: `${(1 - a) * dx}px 0px` };
};

/** Effet « pop » pour les points et badges. */
export const pop = (frame: number, start: number): React.CSSProperties => {
  const s = interpolate(frame, [start, start + 8, start + 16], [0.4, 1.12, 1], CL);
  return { opacity: ramp(frame, start, 6), scale: String(frame < start ? 0.4 : s) };
};
