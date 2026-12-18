// Charte graphique Mandat Zéro : PDF A4 paysage dans ../Mandat-Zero-charte-graphique.pdf
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { seats, LIT, DOT } = require('./symbol.js');

const R = (p) => 'file://' + path.join(__dirname, '..', p);
const F = (f) => 'file://' + path.join(__dirname, 'fonts', f);
const cmyk = (hex) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255); const k = 1 - Math.max(r, g, b); const f = (x) => Math.round(((1 - x - k) / (1 - k || 1)) * 100); return `C${f(r)} M${f(g)} J${f(b)} N${Math.round(k * 100)}`; };
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(' · ');
const COLORS = [
  ['Encre', '#141B2D', 'Le texte, les fonds sombres, le symbole.', '#F7F3EA'],
  ['Papier', '#F7F3EA', 'Le fond clair de tous les supports.', '#141B2D'],
  ['Or', '#B08A3E', 'Les sièges allumés, les filets, les chiffres.', '#141B2D'],
  ['Or foncé', '#86661F', '« Zéro » et les accents sur fond clair.', '#F7F3EA'],
  ['Or clair', '#D8BC7A', '« Zéro » et les accents sur fond sombre.', '#141B2D'],
  ['Pierre', '#6F6A5C', 'Les textes secondaires et les légendes.', '#F7F3EA'],
];

// Symbole avec une sélection de sièges allumés (pour illustrer l'animation)
function sym(lit, w, base = '#141B2D', gold = '#B08A3E') {
  const s = seats(); const pad = DOT + 0.6, W = 2 * (23.5 + pad), H = 23.5 + 2 * pad;
  return `<svg viewBox="0 0 ${W} ${H}" width="${w}" xmlns="http://www.w3.org/2000/svg">` + s.map((p) => `<circle cx="${(23.5 + pad + p.x).toFixed(2)}" cy="${(23.5 + pad + p.y).toFixed(2)}" r="${DOT}" fill="${lit.some(([r, k]) => r === p.row && k === p.k) ? gold : base}"/>`).join('') + '</svg>';
}
const SEQ = [[[2, 3], [0, 2], [1, 6]], [[0, 2], [1, 6], [2, 10]], [[1, 6], [2, 10], [1, 1]], [[2, 10], [1, 1], [0, 3]], [[1, 1], [0, 3], [2, 8]]];

const page = (cls, body, n) => `<section class="page ${cls}">${body}${n ? `<div class="foot"><span>Mandat Zéro · Charte graphique</span><span>${String(n).padStart(2, '0')}</span></div>` : ''}</section>`;

const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face{font-family:G;src:url('${F('geist-sans-latin-400-normal.woff2')}');font-weight:400}
@font-face{font-family:G;src:url('${F('geist-sans-latin-500-normal.woff2')}');font-weight:500}
@font-face{font-family:G;src:url('${F('geist-sans-latin-600-normal.woff2')}');font-weight:600}
@font-face{font-family:G;src:url('${F('geist-sans-latin-700-normal.woff2')}');font-weight:700}
@font-face{font-family:IS;font-style:italic;src:url('${F('instrument-serif-latin-400-italic.woff2')}')}
@font-face{font-family:IS;font-style:normal;src:url('${F('instrument-serif-latin-400-normal.woff2')}')}
@page{size:297mm 210mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:G,sans-serif;color:#141B2D;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:297mm;height:210mm;padding:16mm 18mm;position:relative;overflow:hidden;page-break-after:always;background:#F7F3EA}
.dark{background:#141B2D;color:#F7F3EA}
em{font-family:IS,serif;font-style:italic;font-weight:400}
.k{font-size:8pt;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:#86661F}
.dark .k{color:#D8BC7A}
h2{font-weight:600;font-size:30pt;letter-spacing:-.035em;line-height:1.02;margin:3mm 0 5mm}
h2 em{color:#86661F;font-size:36pt;letter-spacing:-.01em}
.dark h2 em{color:#D8BC7A}
p{font-size:10pt;line-height:1.5}
.lead{font-size:12pt;line-height:1.5;max-width:170mm;color:#2E3445}
.dark .lead{color:#D5D7DE}
.foot{position:absolute;left:18mm;right:18mm;bottom:9mm;display:flex;justify-content:space-between;font-size:7pt;letter-spacing:.12em;text-transform:uppercase;color:#6F6A5C}
.dark .foot{color:#8D92A3}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:8mm}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:6mm}.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm}
.tile{border-radius:3mm;padding:7mm;display:flex;align-items:center;justify-content:center}
.cap{font-size:8.5pt;line-height:1.4;color:#6F6A5C;margin-top:2.2mm}
.dark .cap{color:#8D92A3}
.cap b{color:#141B2D;font-weight:600}
.dark .cap b{color:#F7F3EA}
img{display:block;max-width:100%}
.sw{border-radius:3mm;height:42mm;padding:4mm;display:flex;flex-direction:column;justify-content:flex-end;font-size:8pt;line-height:1.45}
.sw b{font-size:12pt;font-weight:600;letter-spacing:-.01em}
.rule{border-top:.5mm solid #141B2D;padding-top:3mm}
.dont{position:relative;background:#FFFDF8;border:.3mm solid #D9D0BC;border-radius:3mm;height:40mm;display:flex;align-items:center;justify-content:center;overflow:hidden}
.dont:after{content:"";position:absolute;left:-10%;right:-10%;top:50%;height:.6mm;background:#B3402E;transform:rotate(-16deg)}
</style></head><body>

${page('dark', `
  <div style="display:flex;justify-content:space-between;align-items:flex-start"><span class="k">Charte graphique · version 1 · décembre 2026</span><span class="k">Usage interne et partenaires</span></div>
  <div style="position:absolute;left:18mm;right:18mm;top:44mm;display:flex;align-items:center;gap:16mm">
    <img src="${R('logos/symbole/symbole-inverse.svg')}" style="width:112mm">
    <div><div style="font-weight:600;font-size:54pt;letter-spacing:-.04em;line-height:.95">Mandat<br><em style="color:#D8BC7A;font-size:66pt">Zéro</em></div>
    <p style="font-size:13pt;color:#B9BCC7;margin-top:6mm">Le réseau de ceux qui n'en ont pas.</p></div>
  </div>
  <div style="position:absolute;left:18mm;bottom:16mm;font-size:10pt;color:#8D92A3;max-width:150mm;line-height:1.5">Ce document fixe les règles d'usage du logo, des couleurs et des typographies. Tous les fichiers cités sont dans le dossier <b style="color:#F7F3EA;font-weight:500">docs/identite</b>.</div>`)}

${page('', `
  <span class="k">01 · Le symbole</span>
  <h2>Un hémicycle, <em>et tous les sièges sont ouverts.</em></h2>
  <div class="g2" style="grid-template-columns:1.1fr 1fr;align-items:center">
    <div class="tile" style="background:#FFFDF8;height:96mm"><img src="${R('logos/symbole/symbole-couleur.svg')}" style="width:118mm"></div>
    <div>
      <p class="lead">Le symbole représente une assemblée : 27 sièges sur trois rangs, dessinés comme on dessine un hémicycle. Il dit en une image ce que propose l'association : <b>une place dans la vie publique, pour tout le monde</b>.</p>
      <div class="rule" style="margin-top:7mm"><p><b>Trois sièges dorés, pas un.</b> Un seul siège allumé au centre aurait laissé croire à un positionnement politique. Le logo fixe allume trois sièges, à gauche, au centre et à droite, sur trois rangs différents : aucun camp n'est privilégié.</p></div>
      <div class="rule" style="margin-top:5mm"><p><b>Des sièges qui circulent.</b> Dans l'animation, les sièges dorés changent sans cesse : quand l'un s'allume, le plus ancien s'éteint. Le logo fixe est une image arrêtée de ce mouvement.</p></div>
    </div>
  </div>`, 2)}

${page('', `
  <span class="k">02 · Le mouvement</span>
  <h2>Quand un siège s'allume, <em>un autre s'éteint.</em></h2>
  <p class="lead">L'animation alterne toujours gauche, droite et centre, sur les trois rangs. Elle existe en deux versions : <b>ouverture</b>, où les sièges apparaissent puis s'allument, jouée une fois ; et <b>boucle</b>, qui tourne sans fin.</p>
  <div style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5mm;margin-top:10mm">
    ${SEQ.map((l, i) => `<div><div class="tile" style="background:#FFFDF8;height:34mm">${sym(l, '36mm')}</div><div class="cap"><b>Temps ${i + 1}</b> · ${['logo fixe', 'un siège s\'allume à droite', 'un siège s\'allume à gauche', 'un siège s\'allume au centre', 'et ainsi de suite'][i]}</div></div>`).join('')}
  </div>
  <div class="g3" style="margin-top:12mm">
    <div class="rule"><p><b>Pour un site ou une présentation</b><br>logo-anime-horizontal-…-ouverture.gif ou .mp4</p></div>
    <div class="rule"><p><b>Pour un écran d'attente ou un stand</b><br>logo-anime-symbole-…-boucle.gif ou .mp4</p></div>
    <div class="rule"><p><b>Rythme</b><br>un changement toutes les 0,55 seconde, fondu de 0,3 seconde.</p></div>
  </div>`, 3)}

${page('', `
  <span class="k">03 · Le logo</span>
  <h2>Cinq versions, <em>un seul dessin.</em></h2>
  <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:8mm">
    <div>
      <div class="tile" style="background:#FFFDF8;height:42mm"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:120mm"></div>
      <div class="cap"><b>Logo horizontal</b> · la version principale, à utiliser par défaut.</div>
      <div class="tile" style="background:#FFFDF8;height:42mm;margin-top:6mm"><img src="${R('logos/logo-signature/logo-signature-couleur.svg')}" style="width:126mm"></div>
      <div class="cap"><b>Logo avec signature</b> · pour les supports de présentation : flyers, affiches, dossiers.</div>
    </div>
    <div>
      <div class="tile" style="background:#FFFDF8;height:56mm"><img src="${R('logos/logo-vertical/logo-vertical-couleur.svg')}" style="width:62mm"></div>
      <div class="cap"><b>Logo vertical</b> · pour les formats carrés et les espaces étroits.</div>
      <div class="g2" style="gap:5mm;margin-top:6mm">
        <div><div class="tile" style="background:#FFFDF8;height:28mm"><img src="${R('logos/symbole/symbole-couleur.svg')}" style="width:34mm"></div><div class="cap"><b>Symbole</b> · seul, quand le nom est déjà écrit à côté.</div></div>
        <div><div class="tile" style="background:#FFFDF8;height:28mm"><img src="${R('logos/logotype/logotype-couleur.svg')}" style="width:52mm"></div><div class="cap"><b>Logotype</b> · le nom seul, pour les petites signatures.</div></div>
      </div>
    </div>
  </div>`, 4)}

${page('', `
  <span class="k">04 · Les déclinaisons</span>
  <h2>Sur fond clair, sur fond sombre, <em>en une couleur.</em></h2>
  <div class="g4">
    <div><div class="tile" style="background:#F7F3EA;border:.3mm solid #D9D0BC;height:48mm"><img src="${R('logos/logo-vertical/logo-vertical-couleur.svg')}" style="width:46mm"></div><div class="cap"><b>Couleur</b> · sur papier ou blanc.</div></div>
    <div><div class="tile" style="background:#141B2D;height:48mm"><img src="${R('logos/logo-vertical/logo-vertical-inverse.svg')}" style="width:46mm"></div><div class="cap"><b>Inversé</b> · sur l'encre ou une photo sombre.</div></div>
    <div><div class="tile" style="background:#FFFFFF;border:.3mm solid #D9D0BC;height:48mm"><img src="${R('logos/logo-vertical/logo-vertical-encre.svg')}" style="width:46mm"></div><div class="cap"><b>Encre</b> · impression en une couleur, tampon, gravure.</div></div>
    <div><div class="tile" style="background:#86661F;height:48mm"><img src="${R('logos/logo-vertical/logo-vertical-blanc.svg')}" style="width:46mm"></div><div class="cap"><b>Blanc</b> · sur un fond coloré ou une photo.</div></div>
  </div>
  <div class="g3" style="margin-top:12mm">
    <div class="rule"><p><b>Zone de protection</b><br>Laisser autour du logo un espace vide égal à la hauteur du « M » de Mandat.</p></div>
    <div class="rule"><p><b>Tailles minimales</b><br>Logo horizontal : 30 mm de large à l'impression, 120 px à l'écran. Symbole seul : 8 mm, 24 px. En dessous, utiliser le favicon.</p></div>
    <div class="rule"><p><b>Fichiers</b><br>SVG pour le web et l'impression, PNG transparent de 2 000 px pour les outils bureautiques.</p></div>
  </div>`, 5)}

${page('', `
  <span class="k">05 · Ce qu'il ne faut pas faire</span>
  <h2>Le logo ne se <em>retouche pas.</em></h2>
  <div class="g4" style="margin-top:4mm">
    <div><div class="dont"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:52mm;transform:scaleX(1.35)"></div><div class="cap"><b>Ne pas déformer</b> le logo.</div></div>
    <div><div class="dont">${sym([[0, 2]], '40mm')}</div><div class="cap"><b>Ne pas allumer un seul siège</b>, surtout au centre : ce serait prendre position.</div></div>
    <div><div class="dont"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:52mm;filter:hue-rotate(160deg) saturate(3)"></div><div class="cap"><b>Ne pas changer les couleurs</b>, en particulier vers le rouge, le bleu vif, le vert ou l'orange, couleurs de partis.</div></div>
    <div><div class="dont" style="background:#B08A3E"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:52mm"></div><div class="cap"><b>Ne pas poser la version couleur</b> sur un fond qui l'efface : prendre la version blanche.</div></div>
  </div>
  <div class="g4" style="margin-top:7mm">
    <div><div class="dont"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:52mm;filter:drop-shadow(1.5mm 1.5mm 1mm rgba(0,0,0,.5))"></div><div class="cap"><b>Pas d'ombre</b>, de contour ni d'effet.</div></div>
    <div><div class="dont"><img src="${R('logos/logo-horizontal/logo-horizontal-couleur.svg')}" style="width:52mm;transform:rotate(-12deg)"></div><div class="cap"><b>Ne pas faire pivoter</b> le logo.</div></div>
    <div><div class="dont"><span style="font:600 19pt G;letter-spacing:-.03em">Mandat <span style="font:700 19pt G">ZERO</span></span></div><div class="cap"><b>Ne pas réécrire le nom</b> dans une autre police : utiliser les fichiers.</div></div>
    <div><div class="dont">${sym([], '40mm', '#B08A3E', '#B08A3E')}</div><div class="cap"><b>Ne pas colorer tout le symbole</b> en or : l'or est réservé aux sièges allumés.</div></div>
  </div>`, 6)}

${page('', `
  <span class="k">06 · Les couleurs</span>
  <h2>L'encre, le papier <em>et l'or.</em></h2>
  <p class="lead" style="margin-bottom:8mm">Une palette d'institution, sans couleur de parti. L'or reste rare : quelques sièges, un mot, un chiffre. Les valeurs CMJN sont indicatives et à valider avec l'imprimeur sur une épreuve.</p>
  <div style="display:grid;grid-template-columns:repeat(6,1fr);gap:4mm">
    ${COLORS.map(([n, h, u, t]) => `<div><div class="sw" style="background:${h};color:${t};${h === '#F7F3EA' ? 'border:.3mm solid #D9D0BC' : ''}"><b>${n}</b>${h}<br>RVB ${rgb(h)}<br>${cmyk(h)}</div><div class="cap">${u}</div></div>`).join('')}
  </div>
  <div class="g3" style="margin-top:10mm">
    <div class="rule"><p><b>Proportions</b><br>Environ 60 % de papier, 30 % d'encre, 10 % d'or.</p></div>
    <div class="rule"><p><b>Contraste</b><br>Texte en encre sur papier, ou en papier sur encre. L'or clair ne sert jamais pour un texte sur fond clair.</p></div>
    <div class="rule"><p><b>Neutralité</b><br>Pas de rouge, de bleu vif, de vert, d'orange ni de violet dans les supports : ce sont des couleurs de partis.</p></div>
  </div>`, 7)}

${page('', `
  <span class="k">07 · La typographie</span>
  <h2>Une linéale moderne, <em>une italique pour l'accent.</em></h2>
  <div class="g2" style="grid-template-columns:1.15fr 1fr;gap:12mm">
    <div>
      <div style="font-weight:600;font-size:46pt;letter-spacing:-.04em;line-height:1">Entre en politique</div>
      <div style="font-family:IS;font-style:italic;font-size:58pt;color:#86661F;line-height:1">sans piston.</div>
      <p style="font-size:12pt;margin-top:6mm;max-width:130mm">Des missions de 5 minutes à une journée. Des points, des niveaux, des badges. Et des portes qui s'ouvrent.</p>
      <div style="display:flex;gap:8mm;margin-top:8mm"><span class="k">Étiquette · 8 pt · capitales espacées</span></div>
    </div>
    <div>
      <div class="rule"><p style="font-size:20pt;font-weight:600;letter-spacing:-.03em">Geist</p><p class="cap" style="margin-top:1mm">Titres, textes, interfaces. Graisses : Regular 400, Medium 500, Semibold 600, Bold 700. Titres en Semibold avec un approche serrée (−3 à −4 %).</p></div>
      <div class="rule" style="margin-top:6mm"><p style="font-family:IS;font-style:italic;font-size:24pt">Instrument Serif <span style="font-style:normal">Italique</span></p><p class="cap" style="margin-top:1mm">Un mot ou une fin de phrase à souligner, toujours en or. Jamais un paragraphe entier. C'est elle qui donne « Zéro » dans le logo.</p></div>
      <div class="rule" style="margin-top:6mm"><p class="cap" style="margin-top:0"><b>Licences.</b> Les deux polices sont libres et gratuites (licence SIL Open Font), y compris pour l'impression et le web. Fichiers dans identite/src/fonts.</p></div>
    </div>
  </div>`, 8)}

${page('', `
  <span class="k">08 · Favicon et réseaux sociaux</span>
  <h2>Reconnaissable <em>même en 16 pixels.</em></h2>
  <div class="g2" style="grid-template-columns:1fr 1.2fr;gap:12mm;align-items:start">
    <div>
      <div class="tile" style="background:#FFFDF8;height:62mm;gap:8mm;align-items:flex-end">
        <img src="${R('favicon/favicon.svg')}" style="width:6mm"><img src="${R('favicon/favicon.svg')}" style="width:10mm"><img src="${R('favicon/favicon.svg')}" style="width:18mm"><img src="${R('favicon/favicon.svg')}" style="width:36mm">
      </div>
      <p class="cap"><b>Favicon</b> · le symbole simplifié à huit sièges, dans un carré à l'encre. Fichiers prêts à mettre en ligne : favicon.ico, favicon.svg, apple-touch-icon.png, icon-192 et 512, site.webmanifest, et le code à coller dans le site.</p>
    </div>
    <div>
      <div class="g2" style="gap:6mm">
        <div><img src="${R('logos/avatars/avatar-inverse.png')}" style="width:100%;border-radius:50%"><div class="cap"><b>Photo de profil</b> · Instagram, TikTok, LinkedIn.</div></div>
        <div><img src="${R('logos/avatars/avatar-couleur.png')}" style="width:100%;border-radius:50%;border:.3mm solid #D9D0BC"><div class="cap"><b>Variante claire</b> · pour les plateformes à fond sombre.</div></div>
      </div>
    </div>
  </div>`, 9)}

${page('', `
  <span class="k">09 · En situation</span>
  <h2>Le flyer, <em>recto verso.</em></h2>
  <div style="display:flex;gap:8mm;align-items:flex-start">
    <img src="${R('flyer/apercu-recto.png')}" style="height:132mm;border-radius:1.5mm;box-shadow:0 2mm 6mm rgba(20,27,45,.25)">
    <img src="${R('flyer/apercu-verso.png')}" style="height:132mm;border-radius:1.5mm;box-shadow:0 2mm 6mm rgba(20,27,45,.25)">
    <div style="flex:1">
      <div class="rule"><p><b>Format</b><br>A5, 148 × 210 mm, recto verso, avec 3 mm de fond perdu.</p></div>
      <div class="rule" style="margin-top:5mm"><p><b>Papier conseillé</b><br>Couché mat 350 g, ou 170 g pour un grand tirage économique.</p></div>
      <div class="rule" style="margin-top:5mm"><p><b>Fichier à envoyer</b><br>Mandat-Zero-flyer-A5-impression-CMJN.pdf</p></div>
    </div>
  </div>`, 10)}

${page('dark', `
  <span class="k">10 · Les fichiers</span>
  <h2>Où trouver <em>quoi.</em></h2>
  <div class="g3" style="gap:10mm">
    <div class="rule" style="border-color:#D8BC7A"><p><b>logos/</b><br>symbole, logo-horizontal, logo-vertical, logo-signature, logotype, chacun en couleur, inverse, encre et blanc, en SVG et PNG. avatars/ pour les réseaux.</p></div>
    <div class="rule" style="border-color:#D8BC7A"><p><b>favicon/</b><br>Tous les fichiers d'icône du site, et A-COLLER-DANS-LE-SITE.html.</p><p style="margin-top:4mm"><b>animation/</b><br>GIF et MP4, symbole ou horizontal, clair ou sombre, ouverture ou boucle.</p></div>
    <div class="rule" style="border-color:#D8BC7A"><p><b>flyer/</b><br>PDF d'impression CMJN et RVB, aperçus PNG.</p><p style="margin-top:4mm"><b>src/</b><br>Les scripts qui regénèrent tout, les polices, et la géométrie du symbole.</p></div>
  </div>
  <div style="position:absolute;left:18mm;bottom:22mm;display:flex;align-items:center;gap:8mm"><img src="${R('logos/logo-signature/logo-signature-inverse.svg')}" style="width:120mm"></div>`, 11)}
</body></html>`;

(async () => {
  fs.writeFileSync(path.join(__dirname, '.charte.html'), html);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, '.charte.html')); await p.waitForLoadState('networkidle'); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, '..', 'Mandat-Zero-charte-graphique.pdf'), width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
  await b.close(); console.log('ok');
})();
