// Calque texte (sous-titres mot par mot, titres, fondus) de l'histoire, sur fond transparent,
// à superposer aux images Blender : node overlay.js FPS sortie.mov
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
(async()=>{
  const FPS=+(process.argv[2]||24),out=process.argv[3]||'overlay.mov';
  const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.join(__dirname,'../histoire/index.html')+'#render');
  await p.waitForFunction(()=>window.__ready,null,{timeout:120000});
  await p.addStyleTag({content:'html,body,body.render,#wrap,#stage,main{background:transparent!important}#gl{visibility:hidden}'});
  await p.evaluate(()=>{window.__X.R.render=()=>{}});
  const n=Math.ceil(await p.evaluate(()=>__DUR)*FPS);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','png','-i','-','-c:v','qtrle',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){
    await p.evaluate(t=>__render(t),i/FPS);
    const buf=await p.screenshot({type:'png',omitBackground:true});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if(i%480===0)console.log(`${i}/${n}`);
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok',out);
})();
