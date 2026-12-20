// Génère le PDF « Fonctionnement interne » et ses aperçus : node docs/interne/build.js
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:794,height:1123}});
await p.goto('file://'+path.resolve(__dirname,'interne.html'));await p.waitForFunction('window.ready');await p.evaluate(()=>document.fonts.ready);
const over=await p.evaluate(()=>[...document.querySelectorAll('.page')].map((s,i)=>{const f=s.querySelector('.foot');const lim=f?f.getBoundingClientRect().top:s.getBoundingClientRect().bottom;let m=0;s.querySelectorAll(':scope > *:not(.foot):not(canvas)').forEach(e=>m=Math.max(m,e.getBoundingClientRect().bottom));return `p${i+1}: ${Math.round(lim-m)}px libres`}));console.log(over.join('\n'));
await p.pdf({path:path.resolve(__dirname,'../MANDAT-ZERO-Fonctionnement-interne.pdf'),format:'A4',printBackground:true,preferCSSPageSize:true});
const pages=await p.$$('.page');for(let i=0;i<pages.length;i++)await pages[i].screenshot({path:path.resolve(__dirname,`apercu-${i+1}.png`)});
await b.close();})();
