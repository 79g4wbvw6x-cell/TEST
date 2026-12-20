const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1290,height:2796}});
await p.goto('file://'+__dirname+'/logo.html');await p.waitForFunction('window.ready');
for(const n of process.argv.slice(2)){await p.evaluate(n=>render(n),n);await (await p.$('canvas')).screenshot({path:__dirname+'/logo-'+n.replace(':','-')+'.png'});}
await b.close();})();
