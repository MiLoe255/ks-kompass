const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [lang,w,h,out] of [['en',1280,640,'ks-kompass-social-preview.png'],['de',1200,630,'ks-kompass-og.png']]){
const p=await b.newPage({viewport:{width:w,height:h}});await p.goto(`file://${require("path").join(__dirname,"still.html")}?lang=${lang}&w=${w}&h=${h}`);await p.screenshot({path:out});await p.close();}
await b.close();})();
