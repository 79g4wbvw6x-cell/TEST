const {chromium}=require('playwright');
const L=JSON.parse(process.argv[2]);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1290,height:2796}});
await p.goto('file://'+__dirname+'/fond.html');
await p.evaluate(async()=>{await document.fonts.load('italic 190px IS');await document.fonts.load('500 34px Geist');await document.fonts.load('normal 20px IS')});
for(const o of L){await p.evaluate(o=>draw(o),o);await (await p.$('canvas')).screenshot({path:__dirname+'/'+o.file,type:'png'});console.log(o.file);}
await b.close();})();
