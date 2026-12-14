// Renders the demo frames: node scripts/demo/frames.js, then assemble with ffmpeg (palettegen/paletteuse, 10 fps).
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:960,height:540},deviceScaleFactor:1});
for(const lang of ['de','en']){await p.goto('file://'+require('path').join(__dirname,'scene.html')+'?lang='+lang);
 require('fs').mkdirSync('/tmp/ks-demo/f_'+lang,{recursive:true});
 for(let i=0;i<300;i++){await p.evaluate(x=>render(x),i/10);await p.screenshot({path:`/tmp/ks-demo/f_${lang}/${String(i).padStart(4,'0')}.png`});}}
await b.close();})();
