const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+__dirname+'/pack.html');await p.waitForFunction('window.ready');
for(const k of await p.evaluate('jobs')){const d=await p.evaluate(k=>{go(k);return document.getElementById('c').toDataURL('image/png')},k);fs.writeFileSync(__dirname+'/'+k+'.png',Buffer.from(d.split(',')[1],'base64'))}
await b.close();})();
