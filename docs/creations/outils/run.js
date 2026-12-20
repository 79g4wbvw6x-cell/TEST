const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1000,height:1000}});
await p.goto('file://'+__dirname+'/neuf.html');await p.waitForFunction('window.ready');
const mode=process.argv[2];
if(mode==='stills'){for(const n of ['billet','affiche']){const d=await p.evaluate(async n=>{await go(n);return document.getElementById('c').toDataURL('image/png')},n);fs.writeFileSync(__dirname+'/'+n+'.png',Buffer.from(d.split(',')[1],'base64'))}}
else{const ts=mode==='test'?[1,2.5,3.6,5,7,9.5]:Array.from({length:300},(_,i)=>i/30);fs.mkdirSync(__dirname+'/fr',{recursive:true});
 for(let i=0;i<ts.length;i++){const d=await p.evaluate(async t=>{await go('voeux',t);return document.getElementById('c').toDataURL('image/jpeg',.94)},ts[i]);fs.writeFileSync(__dirname+(mode==='test'?`/t${i}.jpg`:`/fr/${String(i).padStart(4,'0')}.jpg`),Buffer.from(d.split(',')[1],'base64'))}}
await b.close();})();
