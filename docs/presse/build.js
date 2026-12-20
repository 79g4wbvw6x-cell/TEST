// Génère le dossier de presse en PDF et ses aperçus : node docs/presse/build.js
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:794,height:1123}});
await p.goto('file://'+path.resolve(__dirname,'presse.html'));await p.waitForFunction('window.ready');await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:path.resolve(__dirname,'../MANDAT-ZERO-Dossier-de-presse.pdf'),format:'A4',printBackground:true,preferCSSPageSize:true});
const pages=await p.$$('.page');for(let i=0;i<pages.length;i++)await pages[i].screenshot({path:path.resolve(__dirname,`apercu-${i+1}.png`)});
await b.close();})();
