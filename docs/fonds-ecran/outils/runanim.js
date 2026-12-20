const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1290,height:2796}});
await p.goto('file://'+__dirname+'/logo.html');await p.waitForFunction('window.ready');
fs.mkdirSync(__dirname+'/fr',{recursive:true});const N=150;
for(let i=0;i<N;i++){const d=await p.evaluate(t=>{frame(t);return document.getElementById('c').toDataURL('image/jpeg',.95)},i/30);
fs.writeFileSync(__dirname+`/fr/${String(i).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await b.close();})();
