// Mandat Zéro : le logo, le jour depuis la création de l'association, et une mission citoyenne du jour.
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    main: (label, action, args, o) => Button({ action, args, hidden: o?.hidden }, pill(label, ground, { height: 40, padding: { horizontal: 16 }, background: ink, ...o, hidden: undefined })),
    quiet: (label, action, args, o) => Button({ action, args, hidden: o?.hidden }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o, hidden: undefined })),
    round: (icon, label, action, args, o) => Button({ action, args, hidden: o?.hidden }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o, hidden: undefined })),
    tile: (name, o = {}) => Icon(name, { font: 20, color: accent, width: 36, height: 36, background: well, cornerRadius: 12, ...o }),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    pair: (title, line, font = 15, o = {}) => VStack({ align: "leading", spacing: font > 13 ? 6 : 4, maxWidth: "infinity", frameAlign: "leading" }, t(title, font, "semibold", o), line ? t(line, font, "regular", { color: gray, ...o }) : null),
    chip: (value, font = 15, o = {}) => t(value, font, "bold", { color: ground, background: accent, cornerRadius: 10, height: 36, padding: { horizontal: 8 }, ...o }),
    box: (o, ...kids) => VStack({ align: "leading", spacing: 6, padding: 12, background: well, cornerRadius: 16, ...o }, kids),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const NAVY = "#141B2D", CREAM = "#F4EFE4", GOLD = "#D8BC7A";
const { t, second, main, round, box, pair, hero, root } = system({ ground: NAVY, well: "#1F2840", ink: CREAM, gray: "#F4EFE4B3", accent: GOLD, muted: "#F4EFE49E" });
const FOUNDED = dayAt(2026, 5, 7);
const MISSIONS = [
  "Trouve le nom de ton député et un texte qu'il a voté.",
  "Lis l'ordre du jour du prochain conseil municipal.",
  "Explique à un ami à quoi sert le Sénat.",
  "Repère une décision de ta mairie qui change ta rue.",
  "Pose une question à un élu de ta ville.",
  "Vérifie que tu es inscrit sur les listes électorales.",
  "Note une idée que tu défendrais si tu étais élu.",
  "Lis un sujet qui te fait réagir, avec les deux camps.",
  "Écoute dix minutes d'une séance publique en ligne.",
  "Demande à un adulte pour qui il a voté, et pourquoi.",
];
// le logo : 27 sièges sur 3 rangs, 3 allumés en or, dessinés en 2 Paths (crème et or)
const SEATS = [];
[5, 9, 13].forEach((n, ri) => { const r = 9.5 + 7 * ri; for (let k = 0; k < n; k++) { const a = Math.PI - Math.PI * k / (n - 1); SEATS.push([r * Math.cos(a), -r * Math.sin(a) + 13, [[2, 3], [0, 2], [1, 6]].some(([x, y]) => x === ri && y === k)]); } });
const dotsPath = lit => SEATS.filter(p => p[2] === lit).flatMap(([x, y]) => { const cx = (x + 26) / 52, cy = (y + 12) / 27.5, r = 2.5 / 27.5; return [["M", cx + r * 27.5 / 52, cy], ["A", cx, cy, r, 0, 360], ["Z"]]; });
const CREAM_D = dotsPath(false), GOLD_D = dotsPath(true);
const logo = w => ZStack({ width: w, height: 27.5 * w / 52, label: "Logo Mandat Zéro" }, Path({ d: CREAM_D, fill: CREAM }), Path({ d: GOLD_D, fill: GOLD, accentable: true }));

// écran verrouillé : iOS enlève les couleurs, donc les 3 sièges allumés en plein et les autres en secondaire
const lockLogo = w => ZStack({ width: w, height: 27.5 * w / 52, label: "Logo Mandat Zéro" }, Path({ d: CREAM_D, fill: "secondary", opacity: 0.7 }), Path({ d: GOLD_D, fill: "white" }));

const LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const info = ctx => { const today = dayOf(ctx.now, ctx.timeZone), n = today - FOUNDED + 1, i = ((today + ctx.state.skip) % MISSIONS.length + MISSIONS.length) % MISSIONS.length; return { today, n, i, jour: n >= 1 ? "Jour " + n : "Bientôt" }; };
const mission = (text, font, lines, o = {}) => t(text, font, "semibold", { lineLimit: lines, ...LEFT, ...o });
const missionBox = (m, font = 15, o = {}) => box({ spacing: 6, ...LEFT, padding: { horizontal: 16, vertical: 12 }, margin: { horizontal: -4 }, ...o }, second("Mission du jour", 15), mission(m, font, 3));
const dayName = (k, j) => j === 0 ? "Demain" : sayDay(k.today + j + 1, "fr-FR", { weekday: "long", day: "numeric", month: "long" }).replace(/^./, c => c.toUpperCase());
const later = (k, n, title) => VStack({ align: "leading", spacing: 14, ...LEFT }, title ? t("Les jours suivants", 17, "semibold") : null,
  Array.from({ length: n }, (_, j) => pair(dayName(k, j), MISSIONS[(k.i + j + 1) % MISSIONS.length], 15, { lineLimit: 2 })));
const top = (k, w) => HStack({ spacing: 16, align: "center", ...LEFT }, logo(w), hero("Mandat Zéro", k.jour, 34, { color: GOLD }));
const go = () => VStack({ margin: { horizontal: -4, bottom: -4 } }, main("Autre mission", "next", undefined, { icon: "shuffle", maxWidth: "infinity" }));

widget = {
  layout: 2,
  initialState: { skip: 0 },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  actions: { next(ctx) { ctx.state.skip = (ctx.state.skip + 1) % MISSIONS.length; } },
  leftOut: { small: ["next"] },
  render(ctx) {
    const f = ctx.family, k = info(ctx), m = MISSIONS[k.i];
    const col = { ...root, align: "leading", spacing: 0 };
    if (f === "small") return VStack(col, logo(84), Spacer({ minLength: 8 }), second("Mandat Zéro", 15),
      HStack({ spacing: 1, align: "baseline" }, t(k.n >= 1 ? String(k.n) : "0", 28, "bold", { color: GOLD, accentable: true, contentTransition: "numericText" }), second(k.n >= 1 ? "ᵉ jour" : " bientôt", 15)));
    if (f === "medium") return ZStack({ ...root, align: "topTrailing" },
      VStack({ align: "leading", spacing: 0, ...FULL }, HStack({ spacing: 16, align: "center", ...LEFT }, logo(116), hero("Mandat Zéro", k.jour, 28, { color: GOLD })),
        Spacer({ minLength: 8 }), mission(m, 15, 2)),
      round("shuffle", "Autre mission", "next", {}, { frameAlign: "topTrailing" }));
    if (f === "extraWide") return HStack({ ...root, spacing: 32, align: "top" },
      VStack({ align: "leading", spacing: 0, ...FULL }, top(k, 120), Spacer({ minLength: 16 }), missionBox(m), Spacer({ minLength: 12 }), go()),
      VStack({ align: "leading", spacing: 0, ...FULL }, later(k, 3, true), Spacer()));
    const xl = f === "extraLarge";
    if (f === "large") return ZStack({ ...root, align: "topTrailing" },
      VStack({ align: "leading", spacing: 0, ...FULL }, logo(204), Spacer({ minLength: 16 }),
        HStack({ spacing: 8, align: "baseline", ...LEFT }, t("Mandat Zéro", 20, "semibold"), Spacer({ minLength: 4 }), t(k.jour, 28, "bold", { color: GOLD, accentable: true, contentTransition: "numericText" })),
        Spacer({ minLength: 16 }), missionBox(m, 17, { margin: { horizontal: 0 }, cornerRadius: "concentric" })),
      round("shuffle", "Autre mission", "next", {}, { frameAlign: "topTrailing" }));
    return VStack(col, top(k, 120), Spacer({ minLength: 16, maxHeight: 20 }), missionBox(m), Spacer({ minLength: 16, maxHeight: 20 }),
      later(k, 3, true), Spacer({ minLength: 12 }), go());
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => lockLogo(50),
    rectangular: ctx => HStack({ spacing: 10, align: "center", maxWidth: "infinity", frameAlign: "leading" }, lockLogo(72),
      VStack({ align: "leading", spacing: 0 }, Text("Mandat", { font: 17, weight: "semibold", lineLimit: 1 }), Text("Zéro", { font: 17, weight: "semibold", italic: true, lineLimit: 1 }))),
    inline: ctx => Text("Mandat Zéro · " + info(ctx).jour, { lineLimit: 1 }),
  },
};
