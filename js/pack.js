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
export const GEO = {}, META = {};
export async function loadPack(name) {
  const [h, b] = await Promise.all([lis(name + '.json').then(async b => JSON.parse(await b.text())), binaire(name)]);
  for (const [k, e] of Object.entries(h)) { if (k[0] === '_') continue;
    const get = ([o, n, t]) => new TY[t](b, o, n), q = get(e.pos), p = new Float32Array(q.length); for (let i = 0; i < q.length; i++) p[i] = q[i] * e.s + e.o[i % 3];
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(get(e.nrm), 3, true));
    g.setAttribute('col', new T.BufferAttribute(get(e.col), 3, true)); g.setAttribute('prp', new T.BufferAttribute(get(e.prp), 4)); g.setIndex(new T.BufferAttribute(get(e.idx), 1));
    g.computeBoundingSphere(); g.computeBoundingBox(); for (const l of ['lod', 'lod2']) if (e[l]) g.userData[l] = new T.BufferAttribute(get(e[l]), 1); GEO[k] = g; if (e.meta) META[k] = e.meta;
  }
}
// Bruit prêt à lire : une seule lecture par la carte graphique au lieu de huit calculs par pixel.
const oct = n => { const a = new Uint8Array(n); let s = 1337; for (let i = 0; i < n; i++) { s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; a[i] = (s ^ s >>> 13) >>> 8 & 255; } return a; };
const bruit = (t, ...d) => { t.format = T.RedFormat; t.type = T.UnsignedByteType; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = T.RepeatWrapping; if (d.length) t.wrapR = T.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
export const B3 = { value: bruit(new T.Data3DTexture(oct(32768), 32, 32, 32), 3) }, B2 = { value: bruit(new T.DataTexture(oct(65536), 256, 256)) };
export const U = { uB3: B3, uTime: { value: 0 }, uNight: { value: 0 }, uFill: { value: 1 }, uDet: { value: 1 } };
// kind : 'laque' (véhicules), 'mat' (bâtiments, monuments)
export function packMat({ grain = 0, wet = 0, glass = false, side = T.FrontSide, wind = 0, facade = false, flood = false, camo = false, brique = false } = {}) {
  const m = new T.MeshStandardMaterial({ side, transparent: glass, opacity: glass ? .62 : 1, depthWrite: !glass, envMapIntensity: glass ? 1.5 : 1 });
  if (!facade) m.shadowSide = T.DoubleSide; m.defines = { ...m.defines, GRAIN: grain > 0 ? 'uGr' : '0.' }; if (facade) m.defines.FACADE = 1; if (flood) m.defines.FLOOD = 1; if (camo) m.defines.CAMO = 1; if (brique) m.defines.BRIQUE = 1;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.uniforms.uGr = { value: grain };
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec3 col; attribute vec4 prp;
      #ifdef USE_INSTANCING
      attribute vec4 tint;
      #else
      uniform vec4 tintU;
      #endif
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed; varying vec3 vL;`).replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      vec4 tt=tint; mat4 iM=modelMatrix*instanceMatrix;
      #else
      vec4 tt=tintU; mat4 iM=modelMatrix;
      #endif
      float isT=step(127.,prp.z); vC=pow(col,vec3(2.2)); vC=mix(vC,vC*tt.rgb,isT); vP=vec4(prp.x/255.,prp.y/255.,isT,prp.w); vAux=tt.a; vW=(iM*vec4(position,1.)).xyz; vWN=normalize(mat3(iM)*normal); vSeed=iM[3].xyz; vL=position;`);
    s.uniforms.tintU = m.userData.tint ||= { value: new T.Vector4(1, 1, 1, 0) };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed; varying vec3 vL; uniform float uTime,uNight,uDet,uGr;
      float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
      uniform sampler3D uB3; float vn(vec3 x){vec3 i=floor(x),f=x-i;f=f*f*(3.-2.*f);return texture(uB3,(i+f+.5)/32.).r;}`)
      .replace('#include <color_fragment>', `diffuseColor.rgb=vC;
      #ifdef CAMO
      { vec3 q=vL.zyx*vec3(3.1,5.2,2.4)+7.3; float w=vn(q*.8+3.)*1.4, a=vn(q+w), b=vn(q*vec3(1.25,1.1,1.)+vec3(19.,5.,w*1.6)), c=vn(q*1.5+vec3(w*2.,31.,11.)); vec3 k=vec3(.035,.085,.33); k=mix(k,vec3(.13,.22,.56),smoothstep(.55,.58,c)); k=mix(k,vec3(.66,.72,.84),smoothstep(.62,.645,a)); k=mix(k,vec3(.008,.012,.05),smoothstep(.64,.665,b)); diffuseColor.rgb=mix(diffuseColor.rgb,vC*k,vP.z); }
      #endif
      #ifdef BRIQUE
      if(vP.w>10.5&&vP.w<11.5&&abs(vWN.y)<.5){ vec2 b=vec2(dot(vW.xz,vec2(vWN.z,-vWN.x))/.44,vW.y/.15); b.x+=.5*mod(floor(b.y),2.); vec2 f=fract(b), i=floor(b), w=fwidth(b); float k=smoothstep(.9,.25,max(w.x,w.y)); vec2 j=smoothstep(vec2(.0),vec2(.05,.13)+w,min(f,1.-f)*vec2(1.,1.)); float m=j.x*j.y, r=h1(vec3(i,3.)); diffuseColor.rgb*=mix(1.,mix(1.,.72+.55*r,m),k); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.32,.28)*dot(vC,vec3(1.6)),(1.-m)*k*.75); }
      #endif
      if(GRAIN>0.){ float g=vn(vW*3.)*.5+vn(vW*11.)*.3+vn(vW*31.)*.2; float run=vn(vec3(vW.x*2.3+vW.z*2.3,vW.y*.22,vW.z*.4)); diffuseColor.rgb*=1.+GRAIN*(g-.5)*1.5; 
        #ifdef FACADE
        float grime=smoothstep(.55,.95,run)*.34+smoothstep(1.4,0.,vW.y-vn(vW*1.7)*.9)*.34; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.12,.08),grime*vP.z*GRAIN*2.); 
        #endif
      }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vP.x; if(GRAIN>0.) roughnessFactor=clamp(roughnessFactor+(vn(vW*5.)-.5)*GRAIN*.6,.04,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vP.y;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(GRAIN>0.&&uDet>.5&&vP.y<.4){ float dv=length(vViewPosition), pr=smoothstep(22.,3.,dv); if(pr>.01){ vec3 q=vW*46.; float n0=vn(q), k=.5; vec3 gr=vec3(vn(q+vec3(k,0.,0.))-n0,vn(q+vec3(0.,k,0.))-n0,vn(q+vec3(0.,0.,k))-n0); gr-=vWN*dot(gr,vWN); normal=normalize(normal-(viewMatrix*vec4(gr,0.)).xyz*pr*(.12+GRAIN*.5)*smoothstep(.30,.75,vP.x)*.5); diffuseColor.rgb*=1.+(n0-.5)*.14*pr; } }`)
      .replace('#include <emissivemap_fragment>', `float e=vP.w; vec3 em=vec3(0.);
      if(e>.5&&e<1.5) em=vec3(1.,.86,.62)*(.05+uNight*7.); else if(e>1.5&&e<2.5) em=vec3(1.,.03,.02)*(.03+uNight*1.6+max(0.,vAux-1.)*3.);
      else if(e>2.5&&e<3.5) em=vec3(.05,.2,1.)*step(.5,vAux)*step(0.,sin(uTime*16.))*9.; else if(e>3.5&&e<4.5) em=vec3(1.,.04,.03)*step(.5,vAux)*step(0.,-sin(uTime*16.))*9.;
      else if(e>4.5&&e<5.5){ float r=h1(vec3(floor(dot(vW.xz,vec2(-vWN.z,vWN.x))*.45+.13),floor(vW.y*.33+.1),floor(vSeed.x*.713+vSeed.z*.337+.21))+floor(vWN.x*2.+.5)*7.); em=mix(vec3(1.,.52,.17),vec3(.55,.75,1.),step(.86,r))*step(.55,r)*uNight*.75; }
      else if(e>5.5&&e<6.5) em=vec3(1.,.80,.50)*uNight*7.;
      else if(e>7.5&&e<8.5) em=vec3(1.,.80,.52)*(.03+uNight*.95); else if(e>8.5&&e<9.5) em=vC*3.2; else if(e>9.5&&e<10.5) em=vC*vec3(2.4,2.2,1.6)*uNight*3.;
      #ifdef FLOOD
      em+=diffuseColor.rgb*vec3(1.,.70,.36)*uNight*(.35+.65*max(0.,-vWN.y*.5+.55))*(1.6*exp(-vW.y*.045)+.25);
      #endif
      totalEmissiveRadiance+=em;`);
  };
  m.customProgramCacheKey = () => 'pack' + (grain > 0) + glass + facade + flood + camo + brique; return m;
}
const M4 = new T.Matrix4(), C = new T.Color();
/** L'ombre est dessinée avec la version légère : même silhouette, trois fois moins de triangles. */
export function ombreLegere(m, lo) { if (!lo) return m; let hi; m.onBeforeShadow = (r, o, c, s, g) => { hi = g.index; g.index = lo; }; m.onAfterShadow = (r, o, c, s, g) => { g.index = hi; }; return m; }
/** Lot d'instances mobiles : place(i, matrice), teinte(i, couleur, aux). */
export class Lot {
  constructor(geo, mat, n, scene, cast = true, dyn = true, far = false) {
    const g = new T.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(far && geo.userData.lod || geo.index); g.boundingSphere = geo.boundingSphere; this.m = new T.InstancedMesh(g, mat, n); this.tint = new T.InstancedBufferAttribute(new Float32Array(n * 4).fill(1), 4); g.setAttribute('tint', this.tint);
    if (dyn) { this.m.instanceMatrix.setUsage(T.DynamicDrawUsage); this.tint.setUsage(T.DynamicDrawUsage); } this.m.castShadow = cast; this.m.receiveShadow = true; this.m.frustumCulled = !dyn; this.m.count = 0; this.m.visible = false; this.n = n; this.k = 0; scene?.add(this.m);
  }
  begin() { this.k = 0; }
  push(mat, r = 1, g = 1, b = 1, a = 0) { if (this.k >= this.n) return; this.m.setMatrixAt(this.k, mat); this.tint.setXYZW(this.k, r, g, b, a); this.k++; }
  end() { this.m.count = this.k; this.m.visible = this.k > 0; if (this.k) { this.m.instanceMatrix.needsUpdate = true; this.tint.needsUpdate = true; } }
}
