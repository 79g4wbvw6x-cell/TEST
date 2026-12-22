// Les trois chartes à signer, alignées sur le livret -> docs/MANDAT-ZERO-Chartes.pdf
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),d=__dirname,r=f=>fs.readFileSync(path.join(d,f),'utf8');
const bloc=(t,n)=>{const i=t.indexOf(`<!-- ============ TEXTE ${n} `),j=t.indexOf('<!-- ============ TEXTE',i+9);return t.slice(i,j<0?undefined:j)};
let s=[bloc(r('t2.html'),2),bloc(r('t2.html'),4),bloc(r('t3.html'),6)].join('');let k=0;
s=s.replace(/<div class="kicker">Texte \d+<\/div>/g,()=>`<div class="kicker">Charte ${++k}</div>`);
const R=[
["Les missions, les décisions confiées et les saisines portent","Les missions et les portes portent"],
["relit chaque décision confiée et chaque saisine avant publication","relit chaque porte avant publication"],
["Aucun critère de notation ne porte sur l'orientation d'une proposition. Les évaluateurs notent l'exactitude, la prise en compte des objections, la faisabilité et la clarté.","Aucun critère de lecture ne porte sur les opinions d'un candidat. Deux lecteurs notent chaque réponse sans voir le nom, l'âge, l'école ni la ville."],
["ne publie ni mission, ni décision, ni saisine","ne publie ni mission, ni porte"],
["Lorsqu'il confie une décision, s'engager par écrit avant le vote à en appliquer le résultat, annoncer une date et la tenir.","Lorsqu'il ouvre une porte (café, immersion, stage, recommandation), annoncer une date et la tenir."],
["Lorsqu'il pose une saisine, répondre par écrit, dans les trois mois, aux trois propositions qui lui sont transmises. Sa réponse est publiée.","Choisir parmi les trois finalistes sur leurs réponses, expliquer son choix à chacun, et signaler s'il connaît l'un d'eux."],
["Lui communiquer le résultat des votes sous forme agrégée et anonyme.","Lui présenter trois finalistes retenus à l'aveugle, sans lui en recommander un."],
["La part des décisions appliquées par chaque élu partenaire est publique. La commune dont le maire a confié une décision et l'a appliquée peut utiliser le label « Commune partenaire » pendant la saison suivante.","Le nombre de portes ouvertes et tenues par chaque élu partenaire est public. La commune dont le maire a ouvert une porte et l'a tenue peut utiliser le label « Commune partenaire » pendant la saison suivante."],
["avoir lu le règlement de la saison et","avoir lu le livret et"],["l'autorise à participer aux Assises de sa région","l'autorise à participer aux cafés et aux immersions organisés avec des élus"]];
for(const[a,b]of R){if(!s.includes(a))throw Error('absent : '+a);s=s.replace(a,b)}
s=s.replace(/jurés/g,'lecteurs');if(/saisine|décision confiée|barème/i.test(s))throw Error('reste ancien modèle');
(async()=>{const f=path.join(d,'.chartes.html');fs.writeFileSync(f,r('head.html')+`<style>@page :first{size:A4;margin:13mm 19mm 15mm}.a{margin-bottom:2.2mm}</style>`+s+r('tail.html'));const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:path.join(d,'..','MANDAT-ZERO-Chartes.pdf'),format:'A4',scale:.93,printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="width:100%;padding:0 19mm;font:7pt Arial,sans-serif;color:#6F6A5C;display:flex;justify-content:space-between"><span>Mandat Zéro · Chartes · à relire avant signature</span><span class="pageNumber"></span></div>'});await b.close();fs.unlinkSync(f)})()
