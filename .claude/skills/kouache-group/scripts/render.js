const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
const [,,dir,mode,out]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(dir,process.env.PAGE||'index.html'));await p.evaluate(()=>document.fonts.ready);
if(mode==='preview'){for(const t of (process.env.TS||'5').split(',').map(Number)){await p.evaluate(t=>render(t),t);await p.screenshot({path:`${out}/f_${t}.png`});}}
else{const FPS=30,N=Math.round((await p.evaluate(()=>window.TOTAL||112.5))*FPS);const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',''+FPS,'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',out],{stdio:['pipe','ignore','ignore']});
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/FPS);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300===0)console.log('frame',i,'/',N);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));}
await b.close();})();
