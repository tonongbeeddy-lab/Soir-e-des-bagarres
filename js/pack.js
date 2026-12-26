// Chargement des modèles fabriqués dans Blender + matière unique : couleur, rugosité, métal, teinte par instance, lumières.
import * as T from 'three';
import { lis } from './charge.js';
const TY = { uint16: Uint16Array, uint32: Uint32Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array };
// Tableaux serrés par tools/serre.py : base64, zlib, puis octets rangés par poids et écarts. Rend le contenu exact du .bin d'origine.
export async function binaire(name, suite) {
  const t = await (await lis(name + '.txt')).text(); let z; if (Uint8Array.fromBase64) z = Uint8Array.fromBase64(t); else { const s = atob(t); z = new Uint8Array(s.length); for (let i = 0; i < z.length; i++) z[i] = s.charCodeAt(i); }
  const B = new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), [k, taille] = new Uint32Array(B.buffer, 0, 2), D = new Uint32Array(B.buffer, 8, k * 6), out = suite || new ArrayBuffer(taille); let p = 8 + k * 24;
  for (let e = 0; e < k * 6; e += 6) {
    const [o, n, w, c, m, ref] = D.subarray(e, e + 6), V = w === 1 ? Uint8Array : w === 2 ? Uint16Array : Uint32Array, a = new V(out, o, n), q = n / c | 0, reste = q * c;
    for (let j = 0; j < c; j++) for (let b = 0; b < w; b++) { const h = b * 8; if (b) for (let i = j; i < reste; i += c) a[i] |= B[p++] << h; else for (let i = j; i < reste; i += c) a[i] = B[p++]; }
    for (let i = reste; i < n; i++) for (let b = 0; b < w; b++) a[i] |= B[p++] << b * 8;
    if (m === 2) { let h = 0; for (let i = 0; i < n; i++) { a[i] = h - a[i]; const x = a[i]; if (x >= h) h = x + 1; } continue; }
    if (m) { for (let i = 0; i < reste; i++) { const v = a[i]; a[i] = (v >>> 1 ^ -(v & 1)) + (i < c ? 0 : a[i - c]); } if (m === 3) { const r = new V(out, ref, n); for (let i = 0; i < n; i++) a[i] += r[i]; } }
  }
  return out;
}
/** Image dessinée une fois pour toutes : dès que la carte graphique l'a reçue, la mémoire du dessin est rendue (Safari sur iPhone coupe la page au-delà d'environ 384 Mo de dessins). */
export const legere = t => { t.onUpdate = () => { const c = t.image; if (c?.getContext) c.width = c.height = 1; }; return t; };
export const GEO = {}, META = {};
export async function loadPack(name) {
  const [h, b] = await Promise.all([lis(name + '.json').then(async b => JSON.parse(await b.text())), binaire(name)]);
  for (const [k, e] of Object.entries(h)) { if (k[0] === '_') continue;
    const get = ([o, n, t]) => new TY[t](b, o, n), q = get(e.pos), p = new Float32Array(q.length); for (let i = 0; i < q.length; i++) p[i] = q[i] * e.s + e.o[i % 3];
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(get(e.nrm), 3, true));
    g.setAttribute('col', new T.BufferAttribute(get(e.col), 3, true)); g.setAttribute('prp', new T.BufferAttribute(get(e.prp), 4)); g.setIndex(new T.BufferAttribute(get(e.idx), 1));
    g.computeBoundingSphere(); g.computeBoundingBox(); for (const l of ['lod', 'lod2']) if (e[l]) g.userData[l] = new T.BufferAttribute(get(e[l]), 1); if (/^(palmier|cocotier|raphia|arbre|manguier|sv_feuillu\d|pn_bananier)$/.test(k)) { const a = g.attributes.prp, w = /pal|coco|raph/.test(k) ? 29 : 30; for (let i = 0; i < a.count; i++) if (!a.getW(i)) a.setW(i, w); } /* troncs : écorce photographiée */ GEO[k] = g; if (e.meta) META[k] = e.meta;
  }
}
// Bruit prêt à lire : une seule lecture par la carte graphique au lieu de huit calculs par pixel.
const oct = n => { const a = new Uint8Array(n); let s = 1337; for (let i = 0; i < n; i++) { s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; a[i] = (s ^ s >>> 13) >>> 8 & 255; } return a; };
const bruit = (t, ...d) => { t.format = T.RedFormat; t.type = T.UnsignedByteType; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = T.RepeatWrapping; if (d.length) t.wrapR = T.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
export const B3 = { value: bruit(new T.Data3DTexture(oct(32768), 32, 32, 32), 3) }, B2 = { value: bruit(new T.DataTexture(oct(65536), 256, 256)) };
export const U = { uB3: B3, uTime: { value: 0 }, uNight: { value: 0 }, uFill: { value: 1 }, uDet: { value: 1 }, uPA: { value: new T.DataArrayTexture(new Uint8Array(4), 1, 1, 1) }, uPh: { value: 0 } }; U.uPA.value.needsUpdate = true;
export const CIEL = { uCi: { value: null }, uCiK: { value: 0 } };
export const image = async u => { const l = URL.createObjectURL(await lis(u + '.webp')), i = new Image(); try { await new Promise((ok, no) => { i.onload = ok; i.onerror = no; i.src = l; }); return i; } finally { URL.revokeObjectURL(l); } }, repos = () => new Promise(r => setTimeout(r, 8));
/** Matières photographiées : murs, bois, tuiles, pierre (tableau de textures), sols et nuages. Avant leur arrivée, le jeu garde ses matières calculées. */
export async function photos(q, sols) {
  const n = q === 'bas' ? 256 : 512, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently: true }), [m, h, s, r, ci] = await Promise.all(['ph_murs', 'ph_murs_h', 'ph_sols', 'ph_sols_n', 'ph_ciel'].map(image)), d = new Uint8Array(n * n * 4 * 12);
  for (let k = 0; k < 12; k++) { const f = i => { g.drawImage(i, k % 4 * 512, (k >> 2) * 512, 512, 512, 0, 0, n, n); return g.getImageData(0, 0, n, n).data; }, o = k * n * n * 4; d.set(f(m), o); const a = f(h); for (let i = 0; i < a.length; i += 4) d[o + i + 3] = a[i]; await repos(); } c.width = c.height = 1;
  const t = new T.DataArrayTexture(d, n, n, 12); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = q === 'bas' ? 2 : 8; t.needsUpdate = true; U.uPA.value = t; U.uPh.value = 1;
  for (let k = 0; k < 6; k++) { sols(k, [s, r].map((i, j) => { const e = document.createElement('canvas'), w = q === 'bas' || j ? 512 : 1024, S = j ? 512 : 1024; e.width = e.height = w; e.getContext('2d').drawImage(i, k % 3 * S, (k / 3 | 0) * S, S, S, 0, 0, w, w); return e; })); await repos(); }
  let im = ci; if (q === 'bas') { im = document.createElement('canvas'); im.width = 2048; im.height = 1024; im.getContext('2d').drawImage(ci, 0, 0, 2048, 1024); } const y = new T.Texture(im); y.format = T.RedFormat; y.wrapS = T.RepeatWrapping; y.minFilter = y.magFilter = T.LinearFilter; y.generateMipmaps = false; y.needsUpdate = true; CIEL.uCi.value = y; CIEL.uCiK.value = 1;
}
// kind : 'laque' (véhicules), 'mat' (bâtiments, monuments)
export function packMat({ grain = 0, wet = 0, glass = false, side = T.FrontSide, wind = 0, facade = false, flood = false, camo = false, brique = false, trav = false, lisse = false, tole = false } = {}) {
  const m = new T.MeshStandardMaterial({ side, transparent: glass, opacity: glass ? .62 : 1, depthWrite: !glass, envMapIntensity: glass ? 1.5 : 1 });
  if (!facade) m.shadowSide = T.DoubleSide; m.defines = { ...m.defines, GRAIN: grain > 0 ? 'uGr' : '0.' }; if (facade) m.defines.FACADE = 1; if (flood) m.defines.FLOOD = 1; if (camo) m.defines.CAMO = 1; if (brique) m.defines.BRIQUE = 1; if (trav) m.defines.TRAV = 1; if (lisse) m.defines.LISSE = 1; if (tole) { m.defines.TOLE = 1; if (glass) m.defines.VITRE = 1; } /* tole : bosses et rayures par véhicule, huit zones autour de la caisse (js/physique.js) */
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.uniforms.uGr = { value: grain };
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec3 col; attribute vec4 prp;
      #ifdef USE_INSTANCING
      attribute vec4 tint;
      #else
      uniform vec4 tintU;
      #endif
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed; varying vec3 vL;
      #ifdef TOLE
      attribute vec4 dg0,dg1; varying float vDg; float zone(float i){ i=mod(i,8.); return i<3.5?(i<1.5?(i<.5?dg0.x:dg0.y):(i<2.5?dg0.z:dg0.w)):(i<5.5?(i<4.5?dg1.x:dg1.y):(i<6.5?dg1.z:dg1.w)); }
      #endif`).replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      vec4 tt=tint; mat4 iM=modelMatrix*instanceMatrix;
      #else
      vec4 tt=tintU; mat4 iM=modelMatrix;
      #endif
      float isT=step(127.,prp.z); vC=pow(col,vec3(2.2)); vC=mix(vC,vC*tt.rgb,isT); vP=vec4(prp.x/255.,prp.y/255.,isT,prp.w); vAux=tt.a; vW=(iM*vec4(position,1.)).xyz; vWN=normalize(mat3(iM)*normal); vSeed=iM[3].xyz; vL=position;
      #ifdef TOLE
      { vec2 q=vec2(position.x/.95,position.z/2.25); float e=max(abs(q.x),abs(q.y)), a=atan(q.x,q.y)/.785398+8., f=floor(a), D=mix(zone(f),zone(f+1.),a-f); vDg=D*smoothstep(.30,.80,e);
        if(D>.004){ float n1=sin(position.x*9.+position.z*5.+position.y*4.)*.6+sin(position.y*15.-position.z*11.+position.x*6.)*.4, h=smoothstep(.12,.40,position.y)*(1.-.55*smoothstep(.95,1.35,position.y));
          transformed.z-=sign(position.z)*D*h*(.34+.20*n1)*smoothstep(.52,.95,abs(q.y)); transformed.x-=sign(position.x)*D*h*(.13+.11*n1)*smoothstep(.55,.95,abs(q.x)); transformed.y+=D*h*(.05*n1+.07*smoothstep(.55,.9,position.y)*smoothstep(.40,.62,abs(q.y))*(1.-smoothstep(.80,1.,abs(q.y)))); } }
      #endif`);
    s.uniforms.tintU = m.userData.tint ||= { value: new T.Vector4(1, 1, 1, 0) };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed; varying vec3 vL; uniform float uTime,uNight,uDet,uGr;
      #ifdef TOLE
      varying float vDg; float ray=0.;
      #endif
      float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
      uniform mediump sampler2DArray uPA; uniform float uPh; const float TL[12]=float[12](2.6,2.4,3.,1.05,2.3,1.6,1.4,2.3,3.4,1.1,1.1,3.2), TB[12]=float[12](.006,.02,.008,.012,.05,.018,.014,.05,.05,.014,.03,.01); float phH=.5; vec3 phG=vec3(0.); uniform sampler3D uB3; float vn(vec3 x){vec3 i=floor(x),f=x-i;f=f*f*(3.-2.*f);return texture(uB3,(i+f+.5)/32.).r;}`)
      .replace('#include <color_fragment>', `diffuseColor.rgb=vC; float dV=length(vViewPosition); // de loin, le grain ne se voit plus : on ne le calcule pas
      #ifdef CAMO
      { vec3 q=vL.zyx*vec3(3.1,5.2,2.4)+7.3; float w=vn(q*.8+3.)*1.4, a=vn(q+w), b=vn(q*vec3(1.25,1.1,1.)+vec3(19.,5.,w*1.6)), c=vn(q*1.5+vec3(w*2.,31.,11.)); vec3 k=vec3(.035,.085,.33); k=mix(k,vec3(.13,.22,.56),smoothstep(.55,.58,c)); k=mix(k,vec3(.66,.72,.84),smoothstep(.62,.645,a)); k=mix(k,vec3(.008,.012,.05),smoothstep(.64,.665,b)); diffuseColor.rgb=mix(diffuseColor.rgb,vC*k,vP.z); }
      #endif
      #ifdef BRIQUE
      if(uPh<.5&&vP.w>10.5&&vP.w<11.5&&abs(vWN.y)<.5){ vec2 b=vec2(dot(vW.xz,vec2(vWN.z,-vWN.x))/.44,vW.y/.15); b.x+=.5*mod(floor(b.y),2.); vec2 f=fract(b), i=floor(b), w=fwidth(b); float k=smoothstep(.9,.25,max(w.x,w.y)); vec2 j=smoothstep(vec2(.0),vec2(.05,.13)+w,min(f,1.-f)*vec2(1.,1.)); float m=j.x*j.y, r=h1(vec3(i,3.)); diffuseColor.rgb*=mix(1.,mix(1.,.72+.55*r,m),k); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.32,.28)*dot(vC,vec3(1.6)),(1.-m)*k*.75); }
      #endif
      #ifdef TRAV
      if(vP.w>18.5&&vP.w<19.5){ /* pierre appareillée : assises, joints, veines */
        vec3 P=vL, n=abs(cross(dFdx(P),dFdy(P))); float u=n.x>max(n.y,n.z)?P.z:P.x, v=n.y>max(n.x,n.z)?P.z:P.y, y=v/.34, rg=floor(y), w=u/1.25+h1(vec3(rg,2.,5.))*7., bl=floor(w), k=smoothstep(.55,.10,fwidth(y)), t=h1(vec3(bl,rg,floor(vSeed.x*1.7+vSeed.y*3.1)));
        vec2 f=vec2(fract(w)*1.25,fract(y)*.34), g=vec2(fwidth(u),fwidth(v)); float j=smoothstep(.0,.008+g.y,min(f.y,.34-f.y))*smoothstep(.0,.006+g.x,min(f.x,1.25-f.x)); float s=vn(vec3(u*1.3,v*19.,t*40.))*.6+vn(vec3(u*4.,v*47.,t*17.))*.4;
        diffuseColor.rgb*=mix(1.,(.84+.30*t)*(.86+.28*s)*mix(.60,1.,j),k); diffuseColor.rgb*=mix(vec3(1.),vec3(1.04,.99,.92),t*k); }
      #endif
      if(uPh>.5){ float ly=-1., kf=1.; bool lo=false, sw=false; if(vP.w>19.5){ ly=vP.w-20.; lo=true; if(ly>19.5){ ly-=20.; sw=true; } }
        #ifdef BRIQUE
        else if(vP.w>10.5&&vP.w<11.5) ly=6.;
        #endif
        #ifndef LISSE
        else if(GRAIN>0.&&vP.w<.5&&vP.y<.3&&vP.x>.45){
          #ifdef FACADE
          ly=vP.z>.5?0.:2.;
          #else
          { float mx=max(vC.r,max(vC.g,vC.b)), mn=min(vC.r,min(vC.g,vC.b)); if(vP.z>.5||mx-mn<.45*mx){ ly=2.; kf=.7; } } /* meubles peints : lisses */
          #endif
        }
        #endif
        if(ly>-.5){ vec3 P=lo?vL:vW, px=dFdx(P), py=dFdy(P), n=abs(cross(px,py)); vec2 u,a,b; if(n.y>max(n.x,n.z)){ u=P.xz; a=px.xz; b=py.xz; } else if(n.x>n.z){ u=P.zy; a=px.zy; b=py.zy; } else { u=P.xy; a=px.xy; b=py.xy; } if(sw){ u=u.yx; a=a.yx; b=b.yx; }
          int li=int(ly+.5); float s=1./TL[li]; vec4 t=textureGrad(uPA,vec3(u*s,ly),a*s,b*s); diffuseColor.rgb*=mix(vec3(1.),4.*t.rgb*t.rgb,kf); phH=t.a; float am=TB[li]*kf; if(uDet>.5&&dV<26.){ phG=vec3(textureGrad(uPA,vec3((u+a)*s,ly),a*s,b*s).a-t.a,textureGrad(uPA,vec3((u+b)*s,ly),a*s,b*s).a-t.a,1.)*vec3(am,am,1.); } else phG=vec3(dFdx(t.a)*am,dFdy(t.a)*am,1.); } }
      if(GRAIN>0.){ float f1=smoothstep(130.,90.,dV), f2=smoothstep(46.,30.,dV), g=.5; if(f1>0.) g+=(vn(vW*3.)-.5)*.5*f1; if(f2>0.) g+=((vn(vW*11.)-.5)*.3+(vn(vW*31.)-.5)*.2)*f2; diffuseColor.rgb*=1.+GRAIN*(g-.5)*1.5; 
        #ifdef FACADE
        float run=vn(vec3(vW.x*2.3+vW.z*2.3,vW.y*.22,vW.z*.4)), grime=smoothstep(.55,.95,run)*.34+smoothstep(1.4,0.,vW.y-vn(vW*1.7)*.9)*.34; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.12,.08),grime*vP.z*GRAIN*2.); 
        #endif
      }
      #ifdef TOLE
      if(vDg>.015){
        #ifdef VITRE
        { vec2 c=vec2(vL.x+vL.z*.8,vL.y*1.2+vL.z*.2)*7., i=floor(c), f=c-i; float d1=9., d2=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){ vec2 g=vec2(x,y), o=vec2(h1(vec3(i+g,1.)),h1(vec3(i+g,7.))); float d=length(g+o-f); if(d<d1){ d2=d1; d1=d; } else if(d<d2) d2=d; } float cr=smoothstep(.09,.02,d2-d1)*smoothstep(.12,.55,vDg); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.82,.84),cr); diffuseColor.a=max(diffuseColor.a,cr*.9); }
        #else
        float s1=vn(vec3(vL.y*42.+vL.x*3.,(vL.z+vL.x)*1.5,3.)), s2=vn(vL*vec3(8.,12.,6.)+5.), s3=vn(vL*vec3(23.,31.,19.)); ray=smoothstep(1.-vDg*.44,1.07-vDg*.40,s1*.72+s2*.43); diffuseColor.rgb*=1.-vDg*.45*s2; diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.23,.23,.235),vec3(.075,.068,.06),smoothstep(.45,.70,s3)),ray*(.35+.65*vP.z));
        #endif
      }
      #endif`)
      .replace('#include <roughnessmap_fragment>', '#ifdef TOLE\nfloat roughnessFactor=mix(vP.x,.62,max(ray,vDg*.35));\n#else\nfloat roughnessFactor=vP.x;\n#endif\n if(GRAIN>0.&&dV<60.) roughnessFactor=clamp(roughnessFactor+(vn(vW*5.)-.5)*GRAIN*.6,.04,1.); if(phG.z>.5) roughnessFactor=clamp(roughnessFactor+(.5-phH)*.22,.04,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vP.y;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(phG.z>.5){ vec3 sX=dFdx(-vViewPosition), sY=dFdy(-vViewPosition), r1=cross(sY,normal), r2=cross(normal,sX); float dt=dot(sX,r1); normal=normalize(abs(dt)*normal-sign(dt)*(phG.x*r1+phG.y*r2)*(gl_FrontFacing?1.:-1.)); }
      if(vP.w>6.5&&vP.w<7.5) normal=normalize(normal*.55+(viewMatrix*vec4(0.,1.,0.,0.)).xyz);
      #ifdef TOLE
      if(vDg>.03){ vec3 fn=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition))); normal=normalize(mix(normal,fn,min(.5,vDg*.8))); vec3 b=vec3(vn(vL*7.),vn(vL*7.+9.),vn(vL*7.+17.))-.5; normal=normalize(normal+(viewMatrix*vec4(b,0.)).xyz*vDg*.9); }
      #endif
      if(GRAIN>0.&&uDet>.5&&vP.y<.4){ float pr=smoothstep(22.,3.,dV); if(pr>.01){ vec3 q=vW*46.; float n0=vn(q), k=.5; vec3 gr=vec3(vn(q+vec3(k,0.,0.))-n0,vn(q+vec3(0.,k,0.))-n0,vn(q+vec3(0.,0.,k))-n0); gr-=vWN*dot(gr,vWN); normal=normalize(normal-(viewMatrix*vec4(gr,0.)).xyz*pr*(.12+GRAIN*.5)*smoothstep(.30,.75,vP.x)*.5); diffuseColor.rgb*=1.+(n0-.5)*.14*pr; } }`)
      .replace('#include <emissivemap_fragment>', `float e=vP.w; vec3 em=vec3(0.);
      if(e>.5&&e<1.5) em=vec3(1.,.86,.62)*(.05+uNight*7.); else if(e>1.5&&e<2.5) em=vec3(1.,.03,.02)*(.03+uNight*1.6+max(0.,vAux-1.)*3.);
      else if(e>2.5&&e<3.5) em=vec3(.05,.2,1.)*step(.5,vAux)*step(0.,sin(uTime*16.))*9.; else if(e>3.5&&e<4.5) em=vec3(1.,.04,.03)*step(.5,vAux)*step(0.,-sin(uTime*16.))*9.;
      else if(e>4.5&&e<5.5){ float r=h1(vec3(floor(dot(vW.xz,vec2(-vWN.z,vWN.x))*.45+.13),floor(vW.y*.33+.1),floor(vSeed.x*.713+vSeed.z*.337+.21))+floor(vWN.x*2.+.5)*7.); em=mix(vec3(1.,.52,.17),vec3(.55,.75,1.),step(.86,r))*step(.55,r)*uNight*.75; }
      else if(e>5.5&&e<6.5) em=vec3(1.,.80,.50)*uNight*7.;
      else if(e>7.5&&e<8.5) em=vec3(1.,.80,.52)*(.03+uNight*.95); else if(e>8.5&&e<9.5) em=vC*3.2; else if(e>9.5&&e<10.5) em=vC*vec3(2.4,2.2,1.6)*uNight*3.;
      #ifdef TRAV
      if(e>17.5&&e<18.5){ float r=h1(vec3(floor(vSeed.x*.9+vL.x*.18),floor(vSeed.y*.61+vL.y*.3),floor(vSeed.z*.7))); em=mix(vec3(1.,.50,.17),vec3(1.,.66,.32),fract(r*7.))*step(.08,r)*uNight*(.24+.50*smoothstep(-.2,1.,fract(vL.y*.303)))*(.6+.6*vn(vec3(vL.x*2.3,vL.y*.8,r*9.)))+vec3(.030,.058,.078)*(1.-uNight); }
      if(e>18.5) { em+=diffuseColor.rgb*vec3(1.,.95,.86)*.10*(1.-uNight); if(vL.z>-.4&&vL.z<2.45) em+=diffuseColor.rgb*vec3(1.,.47,.15)*uNight*(.11+.85*exp(-max(vL.z,0.)*1.3)); else em+=diffuseColor.rgb*vec3(1.,.56,.24)*uNight*.10; }
      #endif
      #ifdef FLOOD
      em+=diffuseColor.rgb*vec3(1.,.70,.36)*uNight*(.35+.65*max(0.,-vWN.y*.5+.55))*(1.6*exp(-vW.y*.045)+.25);
      #endif
      #ifdef TOLE
      em*=1.-smoothstep(.35,.5,vDg); /* phare cassé */
      #endif
      totalEmissiveRadiance+=em;`);
  };
  m.customProgramCacheKey = () => 'pack' + (grain > 0) + glass + facade + flood + camo + brique + trav + lisse + tole; return m;
}
const M4 = new T.Matrix4(), C = new T.Color();
/** L'ombre est dessinée avec la version légère : même silhouette, trois fois moins de triangles. */
export function ombreLegere(m, lo) { if (!lo) return m; let hi; m.onBeforeShadow = (r, o, c, s, g) => { hi = g.index; g.index = lo; }; m.onAfterShadow = (r, o, c, s, g) => { g.index = hi; }; return m; }
/** Tout ce qui est posé dans les villes : { n, lot, c, relit }, lu par js/physique.js pour savoir ce qu'une voiture peut renverser. */
export const POSES = [];
/** Lot d'instances mobiles : place(i, matrice), teinte(i, couleur, aux). */
export class Lot {
  constructor(geo, mat, n, scene, cast = true, dyn = true, far = false) {
    const g = new T.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(far && geo.userData.lod || geo.index); g.boundingSphere = geo.boundingSphere; this.m = new T.InstancedMesh(g, mat, n); this.tint = new T.InstancedBufferAttribute(new Float32Array(n * 4).fill(1), 4); g.setAttribute('tint', this.tint);
    if (dyn) { this.m.instanceMatrix.setUsage(T.DynamicDrawUsage); this.tint.setUsage(T.DynamicDrawUsage); } this.m.castShadow = cast; this.m.receiveShadow = true; this.m.frustumCulled = !dyn; this.dyn = dyn; this.m.count = 0; this.m.visible = false; this.n = n; this.k = 0; scene?.add(this.m);
  }
  /** Bosses par véhicule : src est lu à chaque push. */
  degats() { const g = this.m.geometry; this.d = ['dg0', 'dg1'].map(k => { const a = new T.InstancedBufferAttribute(new Float32Array(this.n * 4), 4); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); return a; }); this.src = null; return this; }
  begin() { this.k = 0; }
  push(mat, r = 1, g = 1, b = 1, a = 0) { if (this.k >= this.n) return; this.m.setMatrixAt(this.k, mat); this.tint.setXYZW(this.k, r, g, b, a); if (this.d) { const s = this.src, o = this.k * 4; for (let i = 0; i < 8; i++) this.d[i >> 2].array[o + (i & 3)] = s ? s[i] : 0; } this.k++; }
  /** Sphère autour des objets du lot : hors de l'image et hors des ombres, la carte graphique ne reçoit rien. */
  borne() { const b = this.m.geometry.boundingSphere, a = this.m.instanceMatrix.array, n = this.k * 16; if (!b) return; let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9, s = 0; for (let i = 0; i < n; i += 16) { const x = a[i + 12], y = a[i + 13], z = a[i + 14]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; s = Math.max(s, a[i] * a[i] + a[i + 1] * a[i + 1] + a[i + 2] * a[i + 2], a[i + 4] * a[i + 4] + a[i + 5] * a[i + 5] + a[i + 6] * a[i + 6]); }
    const o = this.m.boundingSphere ||= new T.Sphere(); o.center.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); o.radius = Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2 + (b.center.length() + b.radius) * Math.sqrt(s) * 1.25 + .5; this.m.frustumCulled = Number.isFinite(o.radius); }
  end() { this.m.count = this.k; this.m.visible = this.k > 0; if (this.k && this.dyn) this.borne(); if (this.k) { this.m.instanceMatrix.needsUpdate = true; this.tint.needsUpdate = true; if (this.d) this.d[0].needsUpdate = this.d[1].needsUpdate = true; } }
}
