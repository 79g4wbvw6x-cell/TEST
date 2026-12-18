import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, CL, Hemi, Photo, SANS, SERIF, loadFonts, pop, ramp } from "../Teaser/kit";
import credits from "../../../public/teaser/photos/credits.json";

// Version institutionnelle, 16:9, à envoyer aux élus, partenaires et financeurs.
// Musique : « Inspired », Kevin MacLeod, calée à 120 BPM (une mesure = 60 images).
loadFonts();
const BAR = 60;
export const PRESENTATION_DURATION = 41 * BAR;

const k = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: "0.22em", textTransform: "uppercase", color: C.goldD, ...s });
const h = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 600, letterSpacing: "-0.035em", lineHeight: 1.02, color: C.ink, ...s });
const it = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SERIF, fontStyle: "italic", fontWeight: 400, letterSpacing: "-0.01em", color: C.goldD, ...s });
const body = (s: React.CSSProperties = {}): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 400, fontSize: 30, lineHeight: 1.45, color: "#2E3445", ...s });

/** Apparition douce : fondu et montée légère. */
const In: React.FC<{ at: number; children: React.ReactNode; style?: React.CSSProperties; d?: number; y?: number }> = ({ at, children, style, d = 24, y = 28 }) => {
  const f = useCurrentFrame(); const a = ramp(f, at, d);
  return <div style={{ opacity: a, translate: `0px ${(1 - a) * y}px`, ...style }}>{children}</div>;
};
/** Fondu d'entrée et de sortie de chaque scène. */
const Scene: React.FC<{ dur: number; bg?: string; children: React.ReactNode }> = ({ dur, bg = C.paper, children }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 14, dur - 14, dur], [0, 1, 1, 0], CL);
  return <AbsoluteFill style={{ background: bg, opacity: o }}>{children}</AbsoluteFill>;
};
const Foot: React.FC<{ n: string; dark?: boolean }> = ({ n, dark }) => (
  <div style={{ position: "absolute", left: 120, right: 120, bottom: 56, display: "flex", justifyContent: "space-between", fontFamily: SANS, fontSize: 18, letterSpacing: "0.18em", textTransform: "uppercase", color: dark ? "#8D92A3" : C.stone, borderTop: `1.5px solid ${dark ? "#33405e" : C.line}`, paddingTop: 16 }}>
    <span>Mandat Zéro · Le réseau de ceux qui n'en ont pas</span><span>{n}</span>
  </div>
);
const Rule: React.FC<{ at: number; w?: number; color?: string }> = ({ at, w = 140, color = C.gold }) => {
  const f = useCurrentFrame();
  return <div style={{ height: 4, width: w, background: color, scale: `${ramp(f, at, 30)} 1`, transformOrigin: "left" }} />;
};

/* 1 · Ouverture (0–8 s) */
const Open: React.FC = () => (
  <Scene dur={4 * BAR} bg={C.ink}>
    <Photo src="senat-palais.jpg" zoom={[1.04, 1.14]} punch={0} dark={0.5} dur={240} />
    <AbsoluteFill style={{ padding: "0 140px", justifyContent: "center" }}>
      <In at={20}><div style={k({ color: C.goldL })}>Mandat Zéro · Association transpartisane</div></In>
      <In at={40} style={{ marginTop: 30 }}><div style={h({ fontSize: 92, color: C.paper, maxWidth: 1600 })}>En politique, les premières portes</div></In>
      <In at={60}><div style={it({ fontSize: 118, color: C.goldL })}>s'ouvrent par relation.</div></In>
    </AbsoluteFill>
  </Scene>
);

/* 2 · Le constat (8–16 s) */
const Problem: React.FC = () => {
  const cols = [{ t: "Un stage", d: "Souvent pourvu avant d'être publié." }, { t: "Un premier contact", d: "Une recommandation qui rassure celui qui recrute." }, { t: "Un conseil", d: "Les codes du milieu, transmis en famille." }];
  return (
    <Scene dur={4 * BAR}>
      <AbsoluteFill style={{ padding: "150px 140px 0" }}>
        <In at={10}><div style={k()}>Le constat</div></In>
        <In at={22} style={{ marginTop: 24 }}><div style={h({ fontSize: 76, maxWidth: 1500 })}>Ceux qui n'ont pas de réseau <span style={it({ fontSize: 90 })}>restent à l'écart.</span></div></In>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 60, marginTop: 170 }}>
          {cols.map((c, i) => (
            <In key={i} at={60 + i * 20}>
              <Rule at={60 + i * 20} w={460} color={C.ink} />
              <div style={h({ fontSize: 54, marginTop: 30 })}>{c.t}</div>
              <div style={body({ marginTop: 14, fontSize: 32 })}>{c.d}</div>
            </In>
          ))}
        </div>
        <In at={170} style={{ marginTop: 150 }}><div style={body({ fontSize: 40, color: C.ink })}>Personne ne leur refuse la porte. <b style={{ fontWeight: 600 }}>Personne ne la leur ouvre.</b></div></In>
      </AbsoluteFill>
      <Foot n="01" />
    </Scene>
  );
};

/* 3 · La réponse (16–22 s) */
const LIT = [[23, 2, 12], [2, 12, 19], [12, 19, 7], [19, 7, 25], [7, 25, 4]];
const Brand: React.FC = () => {
  const f = useCurrentFrame();
  const lit = f < 50 ? [] : LIT[Math.floor((f - 50) / 24) % LIT.length];
  return (
    <Scene dur={3 * BAR} bg={C.ink}>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ opacity: ramp(f, 6, 30) }}><Hemi rows={[5, 9, 13]} rin={9.5} rout={23.5} dot={2.45} width={420} color={C.paper} lit={lit} visible={interpolate(f, [6, 46], [0, 27], CL)} /></div>
        <In at={40} style={{ marginTop: 46, display: "flex", alignItems: "baseline", gap: 18 }}>
          <span style={h({ fontSize: 110, color: C.paper, letterSpacing: "-0.045em" })}>Mandat</span><span style={it({ fontSize: 128, color: C.goldL })}>Zéro</span>
        </In>
        <In at={70} style={{ marginTop: 22 }}><div style={body({ fontSize: 34, color: "#B9BCC7" })}>Le réseau de ceux qui n'en ont pas.</div></In>
      </AbsoluteFill>
    </Scene>
  );
};

/* 4 · Fonctionnement (22–34 s) */
const How: React.FC = () => {
  const steps = [
    { n: "1", t: "Des missions", d: "De 5 minutes à une journée, publiées par des mairies, des élus et des associations : assister au conseil municipal, mener une enquête, aider à un événement.", tags: ["Éclair · 5 min", "Terrain · 2 h", "Grande mission"] },
    { n: "2", t: "Des points et des niveaux", d: "Chaque mission validée rapporte des points. Les niveaux attestent d'un engagement réel et régulier, inscrit dans un carnet vérifié.", tags: ["Carnet vérifié", "Badges", "Défis"] },
    { n: "3", t: "Des portes qui s'ouvrent", d: "Les niveaux donnent accès à des opportunités offertes par les élus : un café, une immersion, un stage.", tags: ["Café · 30 min", "Immersion", "Stage"] },
  ];
  return (
    <Scene dur={6 * BAR}>
      <AbsoluteFill style={{ padding: "130px 140px 0" }}>
        <In at={10}><div style={k()}>Comment ça marche</div></In>
        <In at={22} style={{ marginTop: 22 }}><div style={h({ fontSize: 72 })}>Une application pour les 16-25 ans, <span style={it({ fontSize: 86 })}>de la mission à la porte.</span></div></In>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 56, marginTop: 70 }}>
          {steps.map((s, i) => {
            const at = 60 + i * 60;
            return (
              <In key={i} at={at}>
                <div style={{ background: i === 2 ? C.ink : C.white, border: `2px solid ${i === 2 ? C.ink : C.line}`, borderRadius: 24, padding: "36px 40px 40px", height: 480 }}>
                  <div style={it({ fontSize: 76, color: i === 2 ? C.goldL : C.goldD, lineHeight: 1 })}>{s.n}</div>
                  <div style={h({ fontSize: 44, marginTop: 18, color: i === 2 ? C.paper : C.ink })}>{s.t}</div>
                  <div style={body({ fontSize: 26, marginTop: 16, color: i === 2 ? "#D5D7DE" : "#2E3445" })}>{s.d}</div>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 26 }}>
                    {s.tags.map((t, j) => <PopTag key={j} at={at + 30 + j * 8} dark={i === 2}>{t}</PopTag>)}
                  </div>
                </div>
              </In>
            );
          })}
        </div>
      </AbsoluteFill>
      <Foot n="02" />
    </Scene>
  );
};
const PopTag: React.FC<{ at: number; dark?: boolean; children: React.ReactNode }> = ({ at, dark, children }) => {
  const f = useCurrentFrame();
  return <span style={{ scale: String(pop(f, at, 12)), border: `2px solid ${dark ? C.goldL : C.line}`, color: dark ? C.paper : C.ink, borderRadius: 40, padding: "8px 18px", fontFamily: SANS, fontWeight: 500, fontSize: 21 }}>{children}</span>;
};

/* 5 · Sélection (34–42 s) */
const Select: React.FC = () => {
  const f = useCurrentFrame();
  const blur = interpolate(f, [70, 100], [0, 1], CL);
  const rules = [{ t: "Candidatures anonymes", d: "Ni nom, ni école, ni ville : seul l'engagement est jugé." }, { t: "Trois finalistes", d: "L'élu choisit parmi trois personnes qu'il ne connaît pas." }, { t: "Priorité Zéro", d: "À mérite égal, la place va à celui qui n'a aucun contact." }];
  return (
    <Scene dur={4 * BAR}>
      <AbsoluteFill style={{ padding: "130px 140px 0", display: "grid", gridTemplateColumns: "1fr 700px", gap: 90 }}>
        <div>
          <In at={10}><div style={k()}>La règle</div></In>
          <In at={22} style={{ marginTop: 22 }}><div style={h({ fontSize: 76 })}>L'élu choisit, <span style={it({ fontSize: 92 })}>mais pas parmi ses amis.</span></div></In>
          <div style={{ marginTop: 60 }}>
            {rules.map((r, i) => (
              <In key={i} at={80 + i * 22} style={{ borderTop: `2px solid ${C.line}`, padding: "22px 0" }}>
                <div style={h({ fontSize: 36 })}>{r.t}</div><div style={body({ fontSize: 26, marginTop: 6 })}>{r.d}</div>
              </In>
            ))}
          </div>
        </div>
        <In at={40} style={{ alignSelf: "center" }}>
          <div style={{ background: C.white, border: `2px solid ${C.line}`, borderRadius: 26, padding: 44, boxShadow: "0 30px 80px rgba(20,27,45,.12)" }}>
            <div style={k({ color: C.stone, fontSize: 18 })}>Candidature · Immersion de 3 jours</div>
            <div style={{ position: "relative", height: 76, marginTop: 16 }}>
              <div style={h({ position: "absolute", fontSize: 54, opacity: 1 - blur, filter: `blur(${blur * 12}px)` })}>Hugo D. · Paris</div>
              <div style={h({ position: "absolute", fontSize: 54, opacity: blur })}>Candidat n° 027</div>
            </div>
            {[1, 0.8, 0.9, 0.6].map((w, i) => <div key={i} style={{ height: 14, width: `${w * 100}%`, background: C.paper2, borderRadius: 7, marginTop: 16, filter: `blur(${blur * 3}px)` }} />)}
            <div style={{ display: "flex", gap: 12, marginTop: 30, opacity: ramp(f, 110, 20) }}>
              {["Niveau 3", "12 missions", "Sans contact"].map((t, i) => <span key={i} style={{ background: i === 2 ? C.gold : C.paper, color: C.ink, borderRadius: 30, padding: "8px 18px", fontFamily: SANS, fontWeight: 600, fontSize: 20 }}>{t}</span>)}
            </div>
          </div>
        </In>
      </AbsoluteFill>
      <Foot n="03" />
    </Scene>
  );
};

/* 6 · Les élus (42–54 s) */
const Officials: React.FC = () => {
  const tiers = [{ l: "Niveau 1", t: "Porte entrouverte", d: "≈ 2 heures par an", x: "Trois missions publiées, deux cafés de 30 minutes." }, { l: "Niveau 2", t: "Porte ouverte", d: "≈ 1 journée par an", x: "En plus : une immersion et trois entretiens avec des finalistes." }, { l: "Niveau 3", t: "Hôte", d: "quelques jours par an", x: "En plus : un stage, un parrainage, le Sommet des 348." }];
  const gains = ["Des missions accomplies sur votre territoire", "Un vivier de stagiaires et de collaborateurs", "Trois finalistes préparés au lieu de deux cents CV", "Le label « Élu Porte ouverte » et un compte rendu annuel"];
  return (
    <Scene dur={6 * BAR} bg={C.ink}>
      <AbsoluteFill style={{ padding: "130px 140px 0" }}>
        <In at={10}><div style={k({ color: C.goldL })}>Pour les élus, de tous les bords</div></In>
        <In at={22} style={{ marginTop: 22 }}><div style={h({ fontSize: 76, color: C.paper })}>Ouvrez votre porte, <span style={it({ fontSize: 92, color: C.goldL })}>à votre mesure.</span></div></In>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 36, marginTop: 70 }}>
          {tiers.map((t, i) => (
            <In key={i} at={60 + i * 24}>
              <div style={{ background: i === 2 ? C.paper : C.ink2, borderRadius: 22, padding: "34px 36px", height: 300 }}>
                <div style={k({ fontSize: 17, color: i === 2 ? C.goldD : C.goldL })}>{t.l}</div>
                <div style={h({ fontSize: 42, marginTop: 10, color: i === 2 ? C.ink : C.paper })}>{t.t}</div>
                <div style={it({ fontSize: 34, marginTop: 4, color: i === 2 ? C.goldD : C.goldL })}>{t.d}</div>
                <div style={body({ fontSize: 24, marginTop: 14, color: i === 2 ? "#2E3445" : "#D5D7DE" })}>{t.x}</div>
              </div>
            </In>
          ))}
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 30, marginTop: 56 }}>
          {gains.map((g, i) => (
            <In key={i} at={170 + i * 16} style={{ borderTop: `3px solid ${C.goldL}`, paddingTop: 16 }}><div style={body({ fontSize: 25, color: C.paper })}>{g}</div></In>
          ))}
        </div>
      </AbsoluteFill>
      <Foot n="04" dark />
    </Scene>
  );
};

/* 7 · Le Sommet (54–66 s) */
const Summit: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [30, 110], [0, 348], { ...CL, easing: (x) => 1 - Math.pow(1 - x, 3) }));
  const items = [{ t: "La loi des 348", d: "Un texte voté par les délégués, déposé comme proposition de loi par des parlementaires de plusieurs groupes." }, { t: "La question des 348", d: "Posée au gouvernement lors des questions d'actualité, en direct." }, { t: "Le binôme de siège", d: "Chaque délégué rencontre le sénateur de son département et siège à sa place." }];
  return (
    <Scene dur={6 * BAR} bg={C.ink}>
      <AbsoluteFill style={{ left: "52%" }}><Photo src="senat-hemicycle.jpg" zoom={[1.06, 1.16]} punch={0} dark={0.35} dur={360} /></AbsoluteFill>
      <AbsoluteFill style={{ background: `linear-gradient(90deg, ${C.ink} 50%, rgba(20,27,45,.0) 70%)` }} />
      <AbsoluteFill style={{ padding: "130px 140px 0", width: "62%" }}>
        <In at={10}><div style={k({ color: C.goldL })}>Le Sommet des 348 · au Sénat</div></In>
        <div style={{ display: "flex", alignItems: "baseline", gap: 24, marginTop: 20 }}>
          <div style={h({ fontSize: 150, color: C.goldL, letterSpacing: "-0.05em", width: 330 })}>{n}</div>
          <In at={40}><div style={h({ fontSize: 46, color: C.paper, maxWidth: 520 })}>délégués, un par siège de sénateur, <span style={it({ fontSize: 54, color: C.goldL })}>chaque année.</span></div></In>
        </div>
        <div style={{ marginTop: 50 }}>
          {items.map((x, i) => (
            <In key={i} at={110 + i * 40} style={{ borderTop: "2px solid #33405e", padding: "22px 0" }}>
              <div style={h({ fontSize: 38, color: C.paper })}>{x.t}</div>
              <div style={body({ fontSize: 25, color: "#D5D7DE", marginTop: 6, maxWidth: 860 })}>{x.d}</div>
            </In>
          ))}
        </div>
      </AbsoluteFill>
      <Foot n="05" dark />
    </Scene>
  );
};

/* 8 · Garanties (66–72 s) */
const Trust: React.FC = () => {
  const g = [["Aucune étiquette", "Les élus participent à titre personnel."], ["Aucun parti partenaire", "Ni membre, ni financeur."], ["Réserve électorale", "Les candidats se retirent pendant les campagnes."], ["Protection des mineurs", "Règles écrites, accord des parents."], ["Comptes publiés", "Aucun financeur au-delà de 20 %."]];
  return (
    <Scene dur={3 * BAR}>
      <AbsoluteFill style={{ padding: "150px 140px 0" }}>
        <In at={8}><div style={k()}>Nos garanties</div></In>
        <In at={18} style={{ marginTop: 22 }}><div style={h({ fontSize: 76 })}>Transpartisan, <span style={it({ fontSize: 92 })}>par construction.</span></div></In>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 34, marginTop: 100 }}>
          {g.map(([t, d], i) => (
            <In key={i} at={40 + i * 12} style={{ borderTop: `4px solid ${C.gold}`, paddingTop: 22 }}>
              <div style={h({ fontSize: 36 })}>{t}</div><div style={body({ fontSize: 26, marginTop: 10 })}>{d}</div>
            </In>
          ))}
        </div>
        <In at={110} style={{ marginTop: 130, borderLeft: `6px solid ${C.gold}`, paddingLeft: 36 }}><div style={it({ fontSize: 76, color: C.ink })}>Le mérite n'a pas de parti.</div></In>
      </AbsoluteFill>
      <Foot n="06" />
    </Scene>
  );
};

/* 9 · Rejoindre (72–82 s) */
const Join: React.FC = () => {
  const f = useCurrentFrame();
  const lit = f < 40 ? [23, 2, 12] : LIT[Math.floor((f - 40) / 24) % LIT.length];
  return (
    <Scene dur={5 * BAR} bg={C.ink}>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 90 }}>
        <In at={10}><Hemi rows={[5, 9, 13]} rin={9.5} rout={23.5} dot={2.45} width={300} color={C.paper} lit={lit} /></In>
        <In at={22} style={{ marginTop: 40, display: "flex", alignItems: "baseline", gap: 16 }}><span style={h({ fontSize: 92, color: C.paper, letterSpacing: "-0.045em" })}>Mandat</span><span style={it({ fontSize: 108, color: C.goldL })}>Zéro</span></In>
        <In at={50} style={{ marginTop: 50 }}><div style={h({ fontSize: 50, color: C.paper, textAlign: "center" })}>Rejoignez les cinquante <span style={it({ fontSize: 60, color: C.goldL })}>élus fondateurs.</span></div></In>
        <In at={80} style={{ marginTop: 20 }}><div style={body({ fontSize: 30, color: "#B9BCC7", textAlign: "center" })}>Tous les échelons, tous les bords · [adresse e-mail] · [site internet]</div></In>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 140, right: 140, bottom: 50, textAlign: "center", fontFamily: SANS, fontSize: 15, lineHeight: 1.5, color: "#7E8496", opacity: ramp(f, 100, 30) }}>
        Musique : « Inspired », Kevin MacLeod (incompetech.com), CC BY 4.0 · Photos : {(credits as { auteur: string; licence: string; fichier: string }[]).filter((c) => /senat|palais/.test(c.fichier)).map((c) => `${c.auteur} (${c.licence})`).join(" · ")} · via Wikimedia Commons
      </div>
    </Scene>
  );
};

const PARTS: [React.FC, number, number][] = [[Open, 0, 4], [Problem, 4, 4], [Brand, 8, 3], [How, 11, 6], [Select, 17, 4], [Officials, 21, 6], [Summit, 27, 6], [Trust, 33, 3], [Join, 36, 5]];
export const Presentation: React.FC = () => (
  <AbsoluteFill style={{ background: C.ink }}>
    {PARTS.map(([P, from, bars], i) => <Sequence key={i} from={from * BAR} durationInFrames={bars * BAR}><P /></Sequence>)}
    <Audio src={staticFile("presentation/musique.wav")} />
  </AbsoluteFill>
);
