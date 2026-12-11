const {chromium}=require('playwright');const path=require('path');
const [,,dir,out]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(dir,'index.html'));await p.evaluate(()=>document.fonts.ready);
const n=await p.evaluate(()=>window.COUNT);
for(let i=0;i<n;i++){await p.evaluate(i=>show(i),i);await p.waitForTimeout(150);await p.screenshot({path:`${out}/slide_${String(i+1).padStart(2,'0')}.png`});}
await b.close();console.log(n,'slides');})();
