// Visuels de lancement Instagram : node build.js   (fonds unis, une phrase, les places de l'hémicycle)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const F=path.resolve(__dirname,'../../../my-video/public/teaser'),b=f=>'data:font/woff2;base64,'+fs.readFileSync(F+'/'+f).toString('base64');
const E='#141B2D',P='#F7F3EA',O='#D8BC7A';
// hémicycle : le symbole officiel (27 places, trois dorées), jamais redessiné ni recadré
const {seats,LIT,DOT}=require('../../identite/src/symbol.js');
const hemi=(x,y,w,c,g)=>{const k=w/53.1;return seats().map(a=>`<circle cx="${x+(26.55+a.x)*k}" cy="${y+(26.55+a.y)*k}" r="${DOT*k}" fill="${LIT.some(([r,n])=>r==a.row&&n==a.k)?g:c}"/>`).join('')};
const d=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
const logo=(c,g,x,y,s=1,l=g)=>`<div style="position:absolute;left:${x}px;top:${y}px;display:flex;align-items:center;gap:${18*s}px;color:${c};font:600 ${42*s}px G;letter-spacing:-.03em"><svg width="${74*s}" height="${42*s}" viewBox="0 0 53.1 29.6">${hemi(0,0,53.1,c,l)}</svg><span>Mandat<i style="margin-left:.24em;font:italic 400 ${48*s}px S;letter-spacing:-.01em;color:${g}">Zéro</i></span></div>`;
const t=(s,c,x,y,z,w=920,o='')=>`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;color:${c};font:600 ${z}px/1.0 G;letter-spacing:-.05em;text-wrap:balance;${o}">${s}</div>`;
const p=(s,c,x,y,w=860,z=46)=>`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;color:${c};font:500 ${z}px/1.3 G;letter-spacing:-.02em;text-wrap:balance">${s}</div>`;
const H=1350,V=1920,L=[];const add=(n,h,bg,svg,html)=>L.push({n,h,bg,svg,html});
add('1-lundi-a1',H,E,hemi(80,720,920,P,O),t(`C’est quoi,<br>Mandat <i style="margin-left:.04em;font:italic 400 172px/0 S;letter-spacing:-.01em;color:${O}">Zéro</i> ?`,P,80,96,148,1000,"line-height:1.24;top:78px"));
add('1-lundi-a2',H,P,d(1080,1010,150,O)+[0,1,2].map(i=>d(190+i*250,1010,88,E)).join(''),t('Tu fais des missions.',E,80,96,150)+p('Près de chez toi, pour des choses qui comptent.',E,80,440));
add('1-lundi-a3',H,P,d(0,1010,150,O)+[0,1,2,3].map(i=>`<rect x="${270+i*210}" y="${1180-i*150}" width="${810}" height="600" fill="${E}"/>`).join('')+d(1005,1180-450-104,104,O),t('À chaque mission, tu montes.',E,80,96,150,700));
add('1-lundi-a4',H,E,`<path d="M290 1350V820a250 250 0 0 1 500 0V1350Z" fill="${P}"/>`+d(540,1230,120,O),t('Et des portes s’ouvrent.',P,80,96,150));
add('1-lundi-a5',H,O,'',t('Avec ou sans réseau.',E,80,96,196)+p('16-25 ans<br>Gratuit<br>Sans étiquette',E,80,830,860,72)+logo(E,E,80,1210,1.1,P));
add('2-lundi-piston',H,O,'',t('Qui tu connais ne devrait pas décider pour toi.',E,80,96,168,900)+logo(E,E,80,1210,1.1,P));
add('3-lundi-ce-que-tu-fais',H,P,d(260,960,180,E)+d(660,960,180,O),t('On regarde ce que tu fais, pas d’où tu viens.',E,80,96,144,930)+logo(E,'#A8843A',80,1210,1.1));
add('4-vos-reponses-1',H,E,d(300,960,170,P)+d(660,960,170,P)+d(1020,960,170,O),t('Vous nous avez répondu.',P,80,96,170));
add('4-vos-reponses-vide',H,P,d(150,190,70,O),logo(E,'#A8843A',80,1210,1.1));
add('5-on-cherche-les-premiers',H,E,[0,1,2,3].map(c=>c==0?d(170,830,92,O):`<circle cx="${170+c*247}" cy="830" r="89" fill="none" stroke="${P}" stroke-width="6"/>`).join(''),t('On cherche les premiers.',P,80,96,170)+p('Écris-nous MISSION<br>en message privé.',P,80,970,900,72)+logo(P,O,80,1210,1.1));
add('story-0-sondage',V,E,'',t('T’as déjà eu un stage ou un job grâce à quelqu’un que tu connaissais ?',P,80,290,132,930)+logo(P,O,80,1540,1.1));
add('story-1-et-les-autres',V,O,'',t('Et ceux qui connaissent personne ?',E,80,290,150,930)+p('On a fait un film là-dessus.<br>Samedi, 18&nbsp;h.',E,80,960,900,68)+logo(E,E,80,1540,1.1,P));
add('story-2-question',V,O,'',t('Si tu pouvais changer une seule chose dans ta ville ?',E,80,270,150)+logo(E,E,80,1540,1.1,P));
add('story-3-vos-reponses',V,P,d(150,350,70,O),t('Vos réponses.',E,80,470,150)+logo(E,'#A8843A',80,1540,1.1));
add('story-4-17-ans',V,E,d(540,1180,190,O),t('Tu as 17&nbsp;ans. Tu as des idées.',P,80,270,170)+logo(P,O,80,1540,1.1));
add('story-5-piston',V,O,'',t('Mais il faut un piston.',E,80,270,230)+logo(E,E,80,1540,1.1,P));
add('story-6-demain',V,E,'',t('Demain, 18&nbsp;h.',P,80,270,230)+logo(P,O,80,1540,1.1));
add('story-7-membres-samedi',V,P,hemi(80,1000,920,E,O),t('Le film sort samedi.',E,80,270,200));
add('story-8-demande-nous-tout',V,O,'',t('Demande-nous tout.',E,80,270,190)+logo(E,E,80,1540,1.1,P));
add('couverture-du-film',V,E,hemi(190,1010,700,P,O),t('La dernière place',P,80,400,180,920,'text-align:center'));
(async()=>{const B=await chromium.launch(),g=await B.newPage();
for(const {n,h,bg,svg,html} of L){await g.setViewportSize({width:1080,height:h});await g.setContent(`<style>@font-face{font-family:G;font-weight:500;src:url(${b('geist-sans-latin-500-normal.woff2')})}@font-face{font-family:G;font-weight:600;src:url(${b('geist-sans-latin-600-normal.woff2')})}@font-face{font-family:S;font-style:italic;src:url(${b('instrument-serif-latin-400-italic.woff2')})}body{margin:0;background:${bg};overflow:hidden}</style><svg style="position:absolute;inset:0" width="1080" height="${h}">${svg}</svg>${html}`);await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:`${__dirname}/${n}.png`})}
await B.close()})();
