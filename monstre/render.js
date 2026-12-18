// node render.js [sortie.mp4] [--stills=t1,t2,...]  (rendu image par image, 30 i/s, 1080x1920)
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');const fs=require('fs');
(async()=>{
  const a=process.argv.slice(2),out=a.find(x=>!x.startsWith('--'))||'monstre.mp4',st=(a.find(x=>x.startsWith('--stills='))||'').slice(9),FPS=30;
  const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERREUR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('console',m.text())});
  await p.goto('file://'+path.join(__dirname,'index.html')+'#render');
  await p.waitForFunction(()=>window.__ready,null,{timeout:180000});
  if(a.includes('--sfx')){fs.writeFileSync(path.join(__dirname,'sfx.json'),JSON.stringify(await p.evaluate(()=>__sfx())));await b.close();return}
  if(st){fs.mkdirSync(path.join(__dirname,'stills'),{recursive:true});
    for(const s of st.split(',')){await p.evaluate(t=>__render(t),+s);await p.screenshot({path:path.join(__dirname,'stills',(+s).toFixed(1).padStart(5,'0')+'.jpg'),type:'jpeg',quality:85})}
    await b.close();return}
  const dur=await p.evaluate(()=>__DUR),n=Math.round(dur*FPS);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-i',path.join(__dirname,'mix.wav'),
    '-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','medium','-movflags','+faststart','-t',String(dur),out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){
    await p.evaluate(t=>__render(t),i/FPS);
    const buf=await p.screenshot({type:'jpeg',quality:92});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if(i%300===0)console.log(`${i}/${n}`);
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok',out);
})();
