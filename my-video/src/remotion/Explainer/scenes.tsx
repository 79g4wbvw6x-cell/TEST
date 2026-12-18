import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, GEIST, SANS, SERIF, pop, ramp, rise, slide } from "./theme";
import { Card, Check, Hemicycle, Kicker, Lock, Logo, Phone, Tag, Title } from "./parts";

export const LEAD = 10; // la voix démarre 10 images après le début de la scène
type P = { v: number }; // v = durée de la voix, en images
const useAt = (v: number) => (p: number) => Math.round(LEAD + p * v);
const CL = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Full: React.FC<{ dark?: boolean; children: React.ReactNode; pad?: string }> = ({ dark, children, pad = "0 140px" }) => (
  <AbsoluteFill style={{ background: dark ? C.ink : C.paper, color: dark ? C.paper : C.ink, fontFamily: SANS, padding: pad, justifyContent: "center" }}>{children}</AbsoluteFill>
);

/* 1 · Le réseau ---------------------------------------------------------- */
export const S01: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const nodes = [[0, 0], [-210, -150], [220, -170], [-250, 130], [200, 170], [0, -290], [40, 280], [-390, -20], [390, 10]];
  const labels = [{ t: "Un stage", n: 1, p: 0.48 }, { t: "Un premier contact", n: 2, p: 0.58 }, { t: "Un bon conseil", n: 4, p: 0.68 }];
  return (
    <Full dark>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 820 }}>
          <Kicker color={C.goldL} style={rise(f, at(0))}>Le constat</Kicker>
          <Title color={C.paper} size={98} style={{ marginTop: 26, ...rise(f, at(0.02)) }}>Pour entrer en politique,</Title>
          <Title color={C.goldL} size={98} style={{ fontStyle: "italic", ...rise(f, at(0.2)) }}>il faut souvent connaître quelqu'un.</Title>
          <div style={{ marginTop: 44, fontSize: 36, color: C.mist, ...rise(f, at(0.78)) }}>Presque tout passe par le réseau.</div>
        </div>
        <div style={{ position: "relative", width: 840, height: 760 }}>
          <svg viewBox="-420 -380 840 760" style={{ position: "absolute", inset: 0 }}>
            {nodes.slice(1).map(([x, y], i) => {
              const a = ramp(f, at(0.3 + i * 0.04), 16);
              return <line key={i} x1={0} y1={0} x2={x * a} y2={y * a} stroke={C.goldL} strokeOpacity={0.5} strokeWidth={2} />;
            })}
            {nodes.map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={i === 0 ? 30 : 16} fill={i === 0 ? C.goldL : C.paper}
                opacity={ramp(f, at(0.28 + i * 0.04), 10)} />
            ))}
          </svg>
          {labels.map((l, i) => {
            const [x, y] = nodes[l.n];
            return (
              <div key={i} style={{ position: "absolute", left: 420 + x + 26, top: 380 + y - 22, background: C.ink2, border: `2px solid ${C.goldL}`, color: C.paper, borderRadius: 40, padding: "8px 22px", fontSize: 28, whiteSpace: "nowrap", ...pop(f, at(l.p)) }}>{l.t}</div>
            );
          })}
        </div>
      </div>
    </Full>
  );
};

/* 2 · La porte ----------------------------------------------------------- */
export const S02: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const people = Array.from({ length: 14 }, (_, i) => i);
  const insiders = [2, 7, 11];
  const t = ramp(f, at(0.05), 50);
  return (
    <Full>
      <div style={{ display: "flex", alignItems: "center", gap: 120 }}>
        <div style={{ width: 760 }}>
          <Title size={96} style={rise(f, at(0))}>Ceux qui n'en ont pas</Title>
          <Title size={96} color={C.goldD} style={{ fontStyle: "italic", ...rise(f, at(0.12)) }}>restent à la porte.</Title>
          <div style={{ marginTop: 50, fontSize: 38, lineHeight: 1.45, color: C.stone }}>
            <div style={rise(f, at(0.42))}>Pas parce qu'on la leur refuse.</div>
            <div style={{ color: C.ink, fontWeight: 500, ...rise(f, at(0.68)) }}>Parce que personne ne la leur ouvre.</div>
          </div>
        </div>
        <div style={{ position: "relative", width: 760, height: 620 }}>
          {/* Le mur et la porte */}
          <div style={{ position: "absolute", left: 470, top: 0, width: 26, height: 620, background: C.ink }} />
          <div style={{ position: "absolute", left: 470, top: 230, width: 26, height: 170, background: C.paper }} />
          <div style={{ position: "absolute", left: 496, top: 230, width: 110, height: 170, background: C.goldL, transformOrigin: "left center", rotate: `0deg`, scale: `${interpolate(t, [0, 1], [1, 0.35])} 1`, opacity: 0.9 }} />
          {people.map((p) => {
            const row = Math.floor(p / 4), col = p % 4;
            const x0 = 40 + col * 100, y0 = 90 + row * 130;
            const ins = insiders.includes(p);
            const k = ins ? ramp(f, at(0.1 + insiders.indexOf(p) * 0.08), 40) : 0;
            const x = x0 + k * (640 - x0), y = y0 + k * (315 - y0 - 50 + insiders.indexOf(p) * 50);
            return <div key={p} style={{ position: "absolute", left: x, top: y, width: 46, height: 46, borderRadius: 23, background: ins ? C.gold : C.line, opacity: ramp(f, at(0) + p, 8) }} />;
          })}
        </div>
      </div>
    </Full>
  );
};

/* 3 · Mandat Zéro -------------------------------------------------------- */
export const S03: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  return (
    <Full dark>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center" }}>
        <div style={pop(f, at(0))}><Logo size={300} dark={false} visible={interpolate(f, [at(0), at(0.3)], [0, 24], CL)} /></div>
        <Title color={C.paper} size={150} style={{ marginTop: 40, ...rise(f, at(0.05)) }}><span style={{ fontFamily: GEIST, fontWeight: 600, fontSize: 132, letterSpacing: "-0.045em" }}>Mandat</span> <span style={{ fontStyle: "italic", color: C.goldL }}>Zéro</span></Title>
        <div style={{ marginTop: 34, fontSize: 40, color: C.mist, ...rise(f, at(0.45)) }}>L'application qui donne ce réseau <span style={{ color: C.paper }}>à tout le monde.</span></div>
      </div>
    </Full>
  );
};

/* 4 · Les missions ------------------------------------------------------- */
const MISSIONS = [
  { tier: "Éclair · 5 min", pts: 10, t: "Trouve qui est ton député", where: "En ligne", p: 0.16 },
  { tier: "Éclair · 5 min", pts: 10, t: "Donne ton avis sur une consultation publique", where: "En ligne", p: 0.28 },
  { tier: "Terrain · 2 h", pts: 50, t: "Assiste au conseil municipal", where: "Mairie · jeudi 18 h 30", p: 0.52 },
  { tier: "Terrain · 3 h", pts: 50, t: "Aide la mairie à organiser le forum", where: "Salle des fêtes · samedi", p: 0.66 },
  { tier: "Terrain · 2 h", pts: 50, t: "Interroge les habitants du quartier", where: "Centre-ville · avec ton équipe", p: 0.8 },
];
export const S04: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const scroll = interpolate(f, [at(0.6), at(0.85)], [0, -170], { ...CL });
  return (
    <Full>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 860 }}>
          <Kicker style={rise(f, at(0))}>01 · Agir</Kicker>
          <Title style={{ marginTop: 24, ...rise(f, at(0.01)) }}>Des missions.</Title>
          <Title color={C.goldD} style={{ fontStyle: "italic", ...rise(f, at(0.06)) }}>Courtes, réelles, partout.</Title>
          <div style={{ display: "flex", gap: 28, marginTop: 60 }}>
            {[
              { k: "Éclair", d: "5 minutes, depuis ton téléphone", pts: "+10", p: 0.14 },
              { k: "Terrain", d: "1 à 3 heures, près de chez toi", pts: "+50", p: 0.48 },
              { k: "Grande mission", d: "Une journée, pour un élu", pts: "+150", p: 0.86 },
            ].map((m, i) => (
              <div key={i} style={{ flex: 1, borderTop: `4px solid ${i === 2 ? C.gold : C.ink}`, paddingTop: 20, ...rise(f, at(m.p)) }}>
                <div style={{ fontFamily: SERIF, fontSize: 46, lineHeight: 1 }}>{m.k}</div>
                <div style={{ fontSize: 25, color: C.stone, marginTop: 10, lineHeight: 1.35 }}>{m.d}</div>
                <div style={{ fontFamily: SERIF, fontSize: 52, color: C.goldD, marginTop: 14 }}>{m.pts}</div>
              </div>
            ))}
          </div>
        </div>
        <Phone style={slide(f, at(0.02), 120, 26)}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <Logo size={58} /><Tag color={C.stone}>Près de toi</Tag>
          </div>
          <div style={{ fontFamily: SERIF, fontSize: 46, lineHeight: 1.05, marginTop: 26 }}>Tes missions</div>
          <div style={{ marginTop: 22, height: 650, overflow: "hidden" }}><div style={{ translate: `0px ${scroll}px` }}>
            {MISSIONS.map((m, i) => {
              const done = i === 2 ? ramp(f, at(0.72), 10) : 0;
              return (
                <Card key={i} dark={i === 2} style={{ marginBottom: 16, ...slide(f, at(m.p), 80, 16) }}>
                  <div style={{ display: "flex", justifyContent: "space-between" }}>
                    <Tag color={i === 2 ? C.goldL : C.goldD}>{m.tier}</Tag>
                    <Tag color={i === 2 ? C.goldL : C.goldD}>+{m.pts}</Tag>
                  </div>
                  <div style={{ fontFamily: SERIF, fontSize: 30, lineHeight: 1.1, marginTop: 8 }}>{m.t}</div>
                  <div style={{ fontSize: 19, marginTop: 6, color: i === 2 ? C.mist : C.stone }}>{m.where}</div>
                  {i === 2 && (
                    <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 12, opacity: done }}>
                      <Check size={28} /><span style={{ fontSize: 20, color: C.goldL, fontWeight: 700 }}>Présence validée par la mairie · +50</span>
                    </div>
                  )}
                </Card>
              );
            })}
          </div></div>
        </Phone>
      </div>
    </Full>
  );
};

/* 5 · Points, niveaux, défis --------------------------------------------- */
export const S05: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const xp = Math.round(interpolate(f, [at(0.05), at(0.3)], [240, 300], CL));
  const bar = interpolate(f, [at(0.05), at(0.3)], [0.8, 1], CL);
  const lvlUp = ramp(f, at(0.3), 12);
  const badges = ["Premier conseil", "Consultation", "Terrain ×5", "Ambassadeur", "Équipe", "Débat"];
  return (
    <Full dark>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 820 }}>
          <Kicker color={C.goldL} style={rise(f, at(0))}>02 · Progresser</Kicker>
          <Title color={C.paper} style={{ marginTop: 24, ...rise(f, at(0.01)) }}>Des points,</Title>
          <Title color={C.paper} style={rise(f, at(0.2))}>des niveaux,</Title>
          <Title color={C.goldL} style={{ fontStyle: "italic", ...rise(f, at(0.4)) }}>des badges.</Title>
          <div style={{ marginTop: 50, display: "flex", gap: 20, ...rise(f, at(0.72)) }}>
            <div style={{ border: `2px solid ${C.goldL}`, borderRadius: 18, padding: "18px 26px" }}>
              <Tag color={C.goldL}>Chaque lundi</Tag>
              <div style={{ fontFamily: SERIF, fontSize: 40, marginTop: 6 }}>Un nouveau défi</div>
            </div>
            <div style={{ border: `2px solid ${C.ink2}`, background: C.ink2, borderRadius: 18, padding: "18px 26px", ...rise(f, at(0.84)) }}>
              <Tag color={C.mist}>Seul ou</Tag>
              <div style={{ fontFamily: SERIF, fontSize: 40, marginTop: 6 }}>avec tes amis</div>
            </div>
          </div>
        </div>
        <Phone style={slide(f, at(0), 120, 26)}>
          <Tag color={C.stone}>Ton mandat</Tag>
          <div style={{ fontFamily: SERIF, fontSize: 44, marginTop: 8 }}>Salut Léa.</div>
          <div style={{ marginTop: 22, display: "flex", alignItems: "baseline", gap: 12 }}>
            <div style={{ fontFamily: SERIF, fontSize: 96, lineHeight: 1 }}>{xp}</div><div style={{ fontSize: 22, color: C.stone }}>points</div>
            <div style={{ marginLeft: "auto", fontFamily: SERIF, fontSize: 40, color: C.goldD, ...pop(f, at(0.06)) }}>+50</div>
          </div>
          <div style={{ height: 14, borderRadius: 7, background: C.paper2, marginTop: 14 }}>
            <div style={{ height: 14, borderRadius: 7, background: C.gold, width: `${(lvlUp > 0.5 ? 0.12 : bar) * 100}%` }} />
          </div>
          <div style={{ display: "flex", justifyContent: "space-between", marginTop: 10, fontSize: 19, color: C.stone }}>
            <span>{lvlUp > 0.5 ? "Niveau 3 · Acteur" : "Niveau 2 · Engagé"}</span><span>{lvlUp > 0.5 ? "600 pour le niveau 4" : "300 pour le niveau 3"}</span>
          </div>
          <Card dark style={{ marginTop: 20, textAlign: "center", ...pop(f, at(0.31)) }}>
            <Tag color={C.goldL}>Nouveau niveau</Tag>
            <div style={{ fontFamily: SERIF, fontSize: 38, marginTop: 4 }}>Niveau 3 · Acteur</div>
            <div style={{ fontSize: 18, color: C.mist, marginTop: 4 }}>Les immersions sont débloquées</div>
          </Card>
          <Tag color={C.stone} style={{ marginTop: 26 }}>Tes badges</Tag>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginTop: 12 }}>
            {badges.map((b, i) => {
              const on = i < 4;
              return (
                <div key={i} style={{ textAlign: "center", ...pop(f, at(0.42 + i * 0.04)) }}>
                  <div style={{ width: 70, height: 70, borderRadius: 35, margin: "0 auto", background: on ? C.gold : C.paper2, border: on ? "none" : `2px dashed ${C.line}`, display: "flex", alignItems: "center", justifyContent: "center" }}>
                    <div style={{ width: 26, height: 26, borderRadius: 13, background: on ? C.white : "transparent" }} />
                  </div>
                  <div style={{ fontSize: 15, marginTop: 6, color: on ? C.ink : C.stone }}>{b}</div>
                </div>
              );
            })}
          </div>
          <div style={{ position: "absolute", left: 30, right: 30, bottom: 30, borderTop: `2px solid ${C.line}`, paddingTop: 14, display: "flex", justifyContent: "space-between", fontSize: 20, ...rise(f, at(0.6)) }}>
            <span style={{ color: C.stone }}>Pyrénées-Orientales</span><b>4ᵉ sur 212</b>
          </div>
        </Phone>
      </div>
    </Full>
  );
};

/* 6 · Le carnet ---------------------------------------------------------- */
const LOG = [
  { t: "Conseil municipal de Bompas", d: "Présence validée par la mairie", p: 0.3 },
  { t: "Consultation publique sur les transports", d: "Contribution déposée", p: 0.4 },
  { t: "Rencontre avec la maire", d: "Entretien de 30 minutes", p: 0.52 },
  { t: "Forum des associations", d: "3 heures de bénévolat attestées", p: 0.62 },
  { t: "Note pour un conseiller départemental", d: "Évaluée 15 sur 20", p: 0.72 },
];
export const S06: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  return (
    <Full>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 760 }}>
          <Kicker style={rise(f, at(0))}>03 · Apprendre</Kicker>
          <Title style={{ marginTop: 24, ...rise(f, at(0.01)) }}>Le vrai gain,</Title>
          <Title color={C.goldD} style={{ fontStyle: "italic", ...rise(f, at(0.06)) }}>c'est l'expérience.</Title>
          <div style={{ marginTop: 48, fontSize: 34, lineHeight: 1.5, color: C.stone }}>
            <div style={rise(f, at(0.22))}>Comprendre la vie publique.</div>
            <div style={rise(f, at(0.4))}>Rencontrer des élus.</div>
            <div style={{ color: C.ink, fontWeight: 500, ...rise(f, at(0.62)) }}>Le prouver, partout.</div>
          </div>
        </div>
        <div style={{ width: 860, background: C.white, border: `2px solid ${C.gold}`, outline: `2px solid ${C.gold}`, outlineOffset: -16, padding: "56px 60px", ...rise(f, at(0.12), 50, 26) }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <Tag>Carnet d'engagement · vérifié</Tag>
              <div style={{ fontFamily: SERIF, fontSize: 52, marginTop: 6 }}>Léa M., 17 ans</div>
            </div>
            <Logo size={90} />
          </div>
          <div style={{ marginTop: 28 }}>
            {LOG.map((l, i) => (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, padding: "16px 0", borderTop: `2px solid ${C.line}`, ...slide(f, at(l.p), 50, 16) }}>
                <Check size={36} />
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 28, fontWeight: 500 }}>{l.t}</div>
                  <div style={{ fontSize: 21, color: C.stone, marginTop: 2 }}>{l.d}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Full>
  );
};

/* 7 · Les portes --------------------------------------------------------- */
const DOORS = [
  { k: "Café · 30 min", t: "Avec une collaboratrice du Sénat", lvl: "Niveau 2", p: 0.28 },
  { k: "Immersion · 3 jours", t: "Aux côtés d'une députée", lvl: "Niveau 3", p: 0.48 },
  { k: "Stage · 2 mois", t: "Dans une collectivité", lvl: "Niveau 4", p: 0.66 },
];
export const S07: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  return (
    <Full dark>
      <Kicker color={C.goldL} style={rise(f, at(0))}>04 · Entrer</Kicker>
      <div style={{ display: "flex", alignItems: "baseline", gap: 30, marginTop: 20 }}>
        <Title color={C.paper} style={rise(f, at(0.01))}>Plus tu montes,</Title>
        <Title color={C.goldL} style={{ fontStyle: "italic", ...rise(f, at(0.1)) }}>plus les portes s'ouvrent.</Title>
      </div>
      <div style={{ display: "flex", gap: 34, marginTop: 70 }}>
        {DOORS.map((d, i) => {
          const open = ramp(f, at(d.p) + 8, 14);
          return (
            <div key={i} style={{ flex: 1, borderRadius: 24, padding: "36px 36px 40px", background: open > 0.5 ? C.paper : C.ink2, color: open > 0.5 ? C.ink : C.paper, ...rise(f, at(d.p - 0.06)) }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <Tag color={open > 0.5 ? C.goldD : C.goldL}>{d.k}</Tag>
                <Lock size={36} open={open} color={open > 0.5 ? C.gold : C.mist} />
              </div>
              <div style={{ fontFamily: SERIF, fontSize: 52, lineHeight: 1.08, marginTop: 22 }}>{d.t}</div>
              <div style={{ fontSize: 24, marginTop: 22, color: open > 0.5 ? C.stone : C.mist }}>{open > 0.5 ? `Débloqué · ${d.lvl}` : `Se débloque au ${d.lvl.toLowerCase()}`}</div>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 60, fontSize: 36, color: C.mist, ...rise(f, at(0.84)) }}>Des opportunités qu'on obtenait <span style={{ color: C.goldL, fontStyle: "italic", fontFamily: SERIF, fontSize: 44 }}>jusqu'ici par relation.</span></div>
    </Full>
  );
};

/* 8 · Pas de piston ------------------------------------------------------ */
export const S08: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const blur = interpolate(f, [at(0.16), at(0.28)], [0, 1], CL);
  return (
    <Full>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 720 }}>
          <Kicker style={rise(f, at(0))}>La règle</Kicker>
          <Title size={130} style={{ marginTop: 20, ...rise(f, at(0.01)) }}>Ici,</Title>
          <Title size={130} color={C.goldD} style={{ fontStyle: "italic", ...rise(f, at(0.05)) }}>pas de piston.</Title>
        </div>
        <div style={{ width: 920 }}>
          <div style={{ display: "flex", gap: 22 }}>
            {[0, 1, 2].map((i) => (
              <Card key={i} style={{ flex: 1, padding: "26px 24px", ...rise(f, at(0.14 + i * 0.05)) }}>
                <Tag color={C.stone}>Candidature</Tag>
                <div style={{ position: "relative", height: 58, marginTop: 10 }}>
                  <div style={{ position: "absolute", fontFamily: SERIF, fontSize: 40, opacity: 1 - blur, filter: `blur(${blur * 10}px)` }}>{["Hugo D.", "Inès B.", "Sami K."][i]}</div>
                  <div style={{ position: "absolute", fontFamily: SERIF, fontSize: 40, opacity: blur }}>N° {[27, 104, 61][i]}</div>
                </div>
                <div style={{ height: 10, borderRadius: 5, background: C.paper2, marginTop: 12, filter: `blur(${blur * 4}px)` }} />
                <div style={{ height: 10, width: "70%", borderRadius: 5, background: C.paper2, marginTop: 8, filter: `blur(${blur * 4}px)` }} />
                <div style={{ fontSize: 20, color: C.stone, marginTop: 16, opacity: blur }}>Nom, école et ville masqués</div>
              </Card>
            ))}
          </div>
          <div style={{ marginTop: 34, display: "flex", gap: 22 }}>
            <div style={{ flex: 1, borderTop: `4px solid ${C.ink}`, paddingTop: 18, ...rise(f, at(0.36)) }}>
              <div style={{ fontFamily: SERIF, fontSize: 64, lineHeight: 1 }}>3</div>
              <div style={{ fontSize: 26, color: C.stone, marginTop: 8, lineHeight: 1.35 }}>finalistes, choisis à l'aveugle. L'élu choisit parmi eux.</div>
            </div>
            <div style={{ flex: 1, borderTop: `4px solid ${C.gold}`, paddingTop: 18, ...rise(f, at(0.66)) }}>
              <div style={{ fontFamily: SERIF, fontSize: 64, lineHeight: 1, color: C.goldD }}>Priorité Zéro</div>
              <div style={{ fontSize: 26, color: C.stone, marginTop: 8, lineHeight: 1.35 }}>À mérite égal, la place va à celui qui n'a aucun contact.</div>
            </div>
          </div>
        </div>
      </div>
    </Full>
  );
};

/* 9 · Le Sénat ----------------------------------------------------------- */
export const S09: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const n = interpolate(f, [at(0.12), at(0.72)], [0, 348], { ...CL });
  const counts = [24, 28, 32, 36, 40, 44, 46, 48, 50];
  return (
    <Full dark pad="0 120px">
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
        <div style={rise(f, at(0))}>
          <Hemicycle counts={counts} rin={110} rout={330} dot={9} width={1080} color={C.paper} opacity={0.85} visible={n} hi={[[1, 4], [4, 21], [7, 38], [2, 26], [6, 12], [0, 18], [8, 46]]} hiColor={C.goldL} />
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 40, marginTop: 34 }}>
          <div style={{ fontFamily: SERIF, fontSize: 180, lineHeight: 1, color: C.goldL, width: 340, textAlign: "right" }}>{Math.round(n)}</div>
          <div style={{ width: 720 }}>
            <Title color={C.paper} size={64} style={rise(f, at(0.05))}>jeunes au Sénat, chaque année.</Title>
            <div style={{ fontSize: 30, color: C.mist, marginTop: 14, ...rise(f, at(0.4)) }}>Un par siège de sénateur, dans chaque département.</div>
            <div style={{ fontSize: 30, color: C.goldL, marginTop: 6, fontStyle: "italic", fontFamily: SERIF, ...rise(f, at(0.78)) }}>Arrivés là par leur engagement.</div>
          </div>
        </div>
      </div>
    </Full>
  );
};

/* 10 · Les élus ---------------------------------------------------------- */
export const S10: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const items = [
    { t: "Motivés", d: "Des jeunes qui ont déjà fait leurs preuves.", p: 0.5 },
    { t: "Préparés", d: "Formés aux codes, suivis par un parrain.", p: 0.62 },
    { t: "Sans relation", d: "Choisis à l'aveugle, en toute transparence.", p: 0.76 },
  ];
  return (
    <Full>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ width: 820 }}>
          <Kicker style={rise(f, at(0))}>Les élus, de tous les bords</Kicker>
          <Title style={{ marginTop: 24, ...rise(f, at(0.02)) }}>Ils ouvrent</Title>
          <Title color={C.goldD} style={{ fontStyle: "italic", ...rise(f, at(0.12)) }}>leur porte.</Title>
          <div style={{ marginTop: 50, display: "inline-flex", alignItems: "center", gap: 22, border: `3px solid ${C.gold}`, borderRadius: 60, padding: "16px 34px 16px 20px", ...pop(f, at(0.3)) }}>
            <Logo size={70} /><span style={{ fontFamily: SERIF, fontSize: 44 }}>Élu Porte ouverte</span>
          </div>
        </div>
        <div style={{ width: 780 }}>
          {items.map((it, i) => (
            <div key={i} style={{ display: "flex", gap: 26, alignItems: "flex-start", padding: "28px 0", borderTop: `2px solid ${C.line}`, ...slide(f, at(it.p), 60, 18) }}>
              <Check size={46} />
              <div>
                <div style={{ fontFamily: SERIF, fontSize: 54, lineHeight: 1 }}>{it.t}</div>
                <div style={{ fontSize: 28, color: C.stone, marginTop: 8 }}>{it.d}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Full>
  );
};

/* 11 · Fin --------------------------------------------------------------- */
export const S11: React.FC<P> = ({ v }) => {
  const f = useCurrentFrame(); const at = useAt(v);
  const words = [{ w: "Agis.", p: 0.2 }, { w: "Progresse.", p: 0.3 }, { w: "Entre.", p: 0.4 }];
  return (
    <Full dark>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center" }}>
        <div style={pop(f, at(0))}><Logo size={210} dark={false} /></div>
        <Title color={C.paper} size={120} style={{ marginTop: 30, ...rise(f, at(0.02)) }}><span style={{ fontFamily: GEIST, fontWeight: 600, fontSize: 106, letterSpacing: "-0.045em" }}>Mandat</span> <span style={{ fontStyle: "italic", color: C.goldL }}>Zéro</span></Title>
        <div style={{ display: "flex", gap: 36, marginTop: 34 }}>
          {words.map((w, i) => (
            <div key={i} style={{ fontFamily: SERIF, fontSize: 64, color: i === 2 ? C.goldL : C.paper, ...rise(f, at(w.p)) }}>{w.w}</div>
          ))}
        </div>
        <div style={{ width: 160, height: 3, background: C.gold, marginTop: 44, scale: `${ramp(f, at(0.55), 20)} 1` }} />
        <div style={{ fontSize: 36, color: C.mist, marginTop: 34, ...rise(f, at(0.6)) }}>Le réseau de ceux qui n'en ont pas.</div>
      </div>
    </Full>
  );
};

export const SCENES = [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11];
