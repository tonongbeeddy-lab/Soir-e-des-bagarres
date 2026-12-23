// Chargement des modèles fabriqués dans Blender + matière unique : couleur, rugosité, métal, teinte par instance, lumières.
import * as T from 'three';
const TY = { uint16: Uint16Array, uint32: Uint32Array, int16: Int16Array, uint8: Uint8Array, int8: Int8Array };
// données binaires livrées en base64
export async function binaire(name) {
  const t = await (await fetch(`assets/${name}.txt`)).text();
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t).buffer;
  const s = atob(t), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); return b.buffer;
}
export const GEO = {}, META = {};
export async function loadPack(name) {
  const [h, b] = await Promise.all([fetch(`assets/${name}.json`).then(r => r.json()), binaire(name)]);
  for (const [k, e] of Object.entries(h)) { if (k[0] === '_') continue;
    const get = ([o, n, t]) => new TY[t](b, o, n), q = get(e.pos), p = new Float32Array(q.length); for (let i = 0; i < q.length; i++) p[i] = q[i] * e.s + e.o[i % 3];
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(get(e.nrm), 3, true));
    g.setAttribute('col', new T.BufferAttribute(get(e.col), 3, true)); g.setAttribute('prp', new T.BufferAttribute(get(e.prp), 4)); g.setIndex(new T.BufferAttribute(get(e.idx), 1));
    g.computeBoundingSphere(); g.computeBoundingBox(); if (e.lod) g.userData.lod = new T.BufferAttribute(get(e.lod), 1); GEO[k] = g; if (e.meta) META[k] = e.meta;
  }
}
export const U = { uTime: { value: 0 }, uNight: { value: 0 }, uFill: { value: 1 }, uDet: { value: 1 } };
// kind : 'laque' (véhicules), 'mat' (bâtiments, monuments)
export function packMat({ grain = 0, wet = 0, glass = false, side = T.FrontSide, wind = 0, facade = false, flood = false } = {}) {
  const m = new T.MeshStandardMaterial({ side, transparent: glass, opacity: glass ? .62 : 1, depthWrite: !glass, envMapIntensity: glass ? 1.5 : 1 });
  if (!facade) m.shadowSide = T.DoubleSide; m.defines = { ...m.defines, GRAIN: grain.toFixed(3) }; if (facade) m.defines.FACADE = 1; if (flood) m.defines.FLOOD = 1;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec3 col; attribute vec4 prp;
      #ifdef USE_INSTANCING
      attribute vec4 tint;
      #else
      uniform vec4 tintU;
      #endif
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed;`).replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      vec4 tt=tint; mat4 iM=modelMatrix*instanceMatrix;
      #else
      vec4 tt=tintU; mat4 iM=modelMatrix;
      #endif
      float isT=step(127.,prp.z); vC=pow(col,vec3(2.2)); vC=mix(vC,vC*tt.rgb,isT); vP=vec4(prp.x/255.,prp.y/255.,isT,prp.w); vAux=tt.a; vW=(iM*vec4(position,1.)).xyz; vWN=normalize(mat3(iM)*normal); vSeed=iM[3].xyz;`);
    s.uniforms.tintU = m.userData.tint ||= { value: new T.Vector4(1, 1, 1, 0) };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vC; varying vec4 vP; varying vec3 vW; varying vec3 vWN; varying float vAux; varying vec3 vSeed; uniform float uTime,uNight,uDet;
      float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
      float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace('#include <color_fragment>', `diffuseColor.rgb=vC;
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
  m.customProgramCacheKey = () => 'pack' + grain + glass + facade + flood; return m;
}
const M4 = new T.Matrix4(), C = new T.Color();
/** Lot d'instances mobiles : place(i, matrice), teinte(i, couleur, aux). */
export class Lot {
  constructor(geo, mat, n, scene, cast = true, dyn = true, far = false) {
    const g = new T.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(far && geo.userData.lod || geo.index); g.boundingSphere = geo.boundingSphere; this.m = new T.InstancedMesh(g, mat, n); this.tint = new T.InstancedBufferAttribute(new Float32Array(n * 4).fill(1), 4); g.setAttribute('tint', this.tint);
    if (dyn) { this.m.instanceMatrix.setUsage(T.DynamicDrawUsage); this.tint.setUsage(T.DynamicDrawUsage); } this.m.castShadow = cast; this.m.receiveShadow = true; this.m.frustumCulled = !dyn; this.m.count = 0; this.n = n; this.k = 0; scene?.add(this.m);
  }
  begin() { this.k = 0; }
  push(mat, r = 1, g = 1, b = 1, a = 0) { if (this.k >= this.n) return; this.m.setMatrixAt(this.k, mat); this.tint.setXYZW(this.k, r, g, b, a); this.k++; }
  end() { this.m.count = this.k; this.m.visible = this.k > 0; if (this.k) { this.m.instanceMatrix.needsUpdate = true; this.tint.needsUpdate = true; } }
}
