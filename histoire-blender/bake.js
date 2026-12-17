// Exporte la scène three.js de ../histoire (géométries, matériaux, textures) et l'état de chaque image
// (transformations, visibilité, matériaux, caméra) pour la reconstruire dans Blender.
// node bake.js FPS sortie.json
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{
  const FPS=+(process.argv[2]||12),out=process.argv[3]||'bake.json';
  const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.join(__dirname,'../histoire/index.html')+'#render');
  await p.waitForFunction(()=>window.__ready,null,{timeout:120000});
  await p.evaluate(()=>{const {scene,sun,CH}=window.__X;
    const N=[],idx=new Map();
    scene.traverse(o=>{if(o===scene||o.isLight||o.isCamera||o===sun.target||o.isLineSegments)return;idx.set(o,N.length);N.push(o)});
    const geos=[],gi=new Map(),mats=[],mi=new Map(),texs=[],ti=new Map();
    const r4=x=>Math.round(x*1e4)/1e4;
    const tid=t=>{if(!t)return -1;if(!ti.has(t)){ti.set(t,texs.length);texs.push(t)}return ti.get(t)};
    const mid=m=>{const t=m.map;const k=m.uuid+'/'+(t?t.uuid:'');if(!mi.has(k)){mi.set(k,mats.length);
      mats.push({basic:!!m.isMeshBasicMaterial,col:m.color.getHexString(),rough:m.roughness??1,metal:m.metalness??0,
        em:m.emissive?m.emissive.getHexString():'000000',emI:m.emissiveIntensity??0,map:tid(t),rep:t?[t.repeat.x,t.repeat.y]:[1,1],
        tr:!!m.transparent,op:m.opacity,ds:m.side===THREE.DoubleSide})}return mi.get(k)};
    const gid=g=>{if(!gi.has(g)){gi.set(g,geos.length);const a=g.attributes;
      geos.push({type:g.type,par:g.parameters||null,pos:Array.from(a.position.array,r4),nrm:a.normal?Array.from(a.normal.array,r4):null,uv:a.uv?Array.from(a.uv.array,r4):null,idx:g.index?Array.from(g.index.array):null})}return gi.get(g)};
    const nodes=N.map(o=>({p:o.parent===scene?-1:idx.get(o.parent),k:o.isMesh?'m':'g',g:o.isMesh?gid(o.geometry):-1}));
    const chars=CH.map(c=>{const hgk=c.hg.children;return {g:idx.get(c.g),hg:idx.get(c.hg),face:idx.get(c.face),head:idx.get(hgk[0]),
      hair:hgk.slice(2).filter(m=>m!==hgk[hgk.length-1]||!c.o.beard).map(m=>idx.get(m)),style:c.o.style,col:c.o.hair,beard:c.o.beard?idx.get(hgk[hgk.length-1]):-1,skin:c.o.skin,base:c.base}});
    const prev=new Map();const frames=[];
    const vis=o=>{for(let x=o;x&&x.parent;x=x.parent)if(!x.visible)return false;return true};
    window.__bake={N,idx,nodes,chars,geos,mats,texs,mid,prev,frames,vis,r4};
  });
  const n=Math.ceil(await p.evaluate(()=>__DUR)*FPS);
  for(let i=0;i<n;i+=60){
    await p.evaluate(([a,b,FPS])=>{const B=window.__bake;const {sun,SH,cam,rain,rainGeo,tmpL}=window.__X;
      for(let f=a;f<b;f++){const t=f/FPS;__render(t);const ch=[];
        B.N.forEach((o,k)=>{const v=B.vis(o)?1:0;
          const s=[...o.position.toArray(),...o.quaternion.toArray(),...o.scale.toArray()].map(B.r4);s.push(v,o.isMesh?B.mid(o.material):-1);
          const key=s.join(',');if(B.prev.get(k)!==key){B.prev.set(k,key);ch.push([k,...s])}});
        cam.updateMatrixWorld();const sid=SH.findLastIndex(x=>t>=x.a);
        let rn=null;if(rain.visible)rn=Array.from(rainGeo.attributes.position.array,x=>Math.round(x*100)/100);
        B.frames.push({t,set:SH[Math.max(0,sid)].set,cam:[...cam.position.toArray(),...cam.quaternion.toArray()].map(B.r4).concat([cam.fov]),
          sun:sun.position.toArray().map(B.r4),look:tmpL.toArray().map(B.r4),ch,rain:rn})}
    },[i,Math.min(n,i+60),FPS]);
    if(i%600===0)console.log(i+'/'+n);
  }
  const data=await p.evaluate(()=>{const B=window.__bake;
    const {FACES}=window.__X;const faces={};for(const e in FACES){const k=B.texs.indexOf(FACES[e]);if(k>=0)faces[k]=e}
    return {faces,nodes:B.nodes,chars:B.chars,geos:B.geos,mats:B.mats,
      texs:B.texs.map(t=>({url:t.image.toDataURL('image/png'),wrap:t.wrapS===THREE.RepeatWrapping})),frames:B.frames}});
  data.fps=FPS;fs.writeFileSync(out,JSON.stringify(data));
  console.log('ok',out,(fs.statSync(out).size/1e6).toFixed(1)+' Mo',data.nodes.length,'nœuds',data.frames.length,'images');
  await b.close();
})();
