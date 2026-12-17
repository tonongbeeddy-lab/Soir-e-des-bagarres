// Exporte la vidéo en MP4 1080x1920 30 i/s : node render.js sortie.mp4
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
(async()=>{
  const out=process.argv[2]||'datasave.mp4',FPS=30;
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.join(__dirname,'index.html')+'#render');
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  const dur=await p.evaluate(()=>window.__DUR),n=Math.ceil(dur*FPS);
  // sous-titres .srt à côté de la vidéo
  const ch=await p.evaluate(()=>__CH.map(c=>({a:c.a,e:c.end,txt:c.ws.map(w=>w.w).join(' ')})));
  const ts=x=>{const ms=Math.round(x*1000),h=Math.floor(ms/36e5),m=Math.floor(ms/6e4)%60,s=Math.floor(ms/1e3)%60;return `${String(h).padStart(2,'0')}:${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')},${String(ms%1000).padStart(3,'0')}`};
  require('fs').writeFileSync(out.replace(/\.mp4$/,'')+'.srt',ch.map((c,i)=>`${i+1}\n${ts(c.a)} --> ${ts(c.e)}\n${c.txt.replace(/\u00a0/g,' ')}\n`).join('\n'));
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-i',path.join(__dirname,'voix.mp3'),'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','medium','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){
    await p.evaluate(t=>__render(t),i/FPS);
    const buf=await p.screenshot({type:'jpeg',quality:92});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if(i%150===0)console.log(`${i}/${n}`);
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok',out);
})();
