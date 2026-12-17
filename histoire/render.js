// Exporte l'histoire en MP4 1080x1920 30 i/s avec la voix : node render.js sortie.mp4
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
(async()=>{
  const out=process.argv[2]||'histoire.mp4',FPS=30;
  const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.join(__dirname,'index.html')+'#render');
  await p.waitForFunction(()=>window.__ready,null,{timeout:120000});
  const dur=await p.evaluate(()=>window.__DUR),n=Math.ceil(dur*FPS);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-i',path.join(__dirname,'voix.mp3'),
    '-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','medium','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){
    await p.evaluate(t=>__render(t),i/FPS);
    const buf=await p.screenshot({type:'jpeg',quality:92});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if(i%300===0)console.log(`${i}/${n}`);
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok',out);
})();
