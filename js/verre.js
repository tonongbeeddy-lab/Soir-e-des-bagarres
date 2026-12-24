// Boutons en verre optique : l'image du jeu est vraiment déviée par chaque bouton, comme par une loupe épaisse (bord bombé, léger arc-en-ciel, ombre).
// Le reflet net du bord et les icônes restent en CSS. Réglage « Rapide » ou téléphone trop lent : le CSS seul prend le relais.
import * as T from 'three';
const N = 22, L = [], MARGE = 20; let sc, ca, g, m, tex = null, sale = 1, t0 = 0, casse = false, actif = false, larg = [0, 0], els;
export const S = { x: 0, y: 0, dx: 0, dy: 0, on: 0, guide: null }; // manette et repère du but, tenus à jour par js/jeu.js
const TEINTE = { 'b-veh': [1, .66, .08, .72], action: [.10, .70, .38, .74], guide: [1, .68, .10, .80] }, SEL = [1, .66, .08, .62], RIEN = [1, 1, 1, 0], presse = new Map();
const pose = (k, i, a) => g.attributes[k].array.set(a, i * a.length);
export function installe() {
  els = [...document.querySelectorAll('#tact button, #b-pause, #action')]; const q = new T.PlaneGeometry(2, 2); g = new T.InstancedBufferGeometry(); g.setAttribute('position', q.attributes.position); g.setIndex(q.index);
  for (const [k, n] of [['boite', 4], ['etat', 2], ['teinte', 4]]) { const a = new T.InstancedBufferAttribute(new Float32Array(N * n), n); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); }
  m = new T.ShaderMaterial({ transparent: true, side: T.DoubleSide, depthTest: false, depthWrite: false, toneMapped: false, uniforms: { uT: { value: null }, uV: { value: new T.Vector2() }, uP: { value: 1 } },
    vertexShader: `attribute vec4 boite,teinte; attribute vec2 etat; uniform vec2 uV; varying vec2 vP,vC; varying vec4 vB,vT;
      void main(){ float s=1.+etat.y*.11; vB=vec4(boite.zw*s,etat.x*s,etat.y); vT=teinte; vC=boite.xy; vP=position.xy*(vB.xy+${MARGE}.); vec2 q=(vC+vP)/uV; gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,0.,1.); }`,
    fragmentShader: `uniform sampler2D uT; uniform vec2 uV; uniform float uP; varying vec2 vP,vC; varying vec4 vB,vT;
      float sd(vec2 p){ vec2 q=abs(p)-vB.xy+vB.z; return min(max(q.x,q.y),0.)+length(max(q,0.))-vB.z; }
      vec3 im(vec2 p){ vec2 q=(vC+p)/uV; return texture2D(uT,vec2(q.x,1.-q.y)).rgb; }
      void main(){
        float d=sd(vP), a=clamp(.5-d*uP,0.,1.), o=.24*exp(-max(0.,sd(vP-vec2(0.,4.)))/6.)*smoothstep(${MARGE}.,8.,d); vec3 c=vec3(0.);
        if(a>0.){
          float r=min(vB.x,vB.y), b=min(r*.56,20.), t=clamp(1.+d/b,0.,1.); vec2 e=vec2(.6,0.), n=vec2(sd(vP+e.xy)-sd(vP-e.xy),sd(vP+e.yx)-sd(vP-e.yx)); n/=max(length(n),1e-4);
          float f=pow(t,2.6)*b*1.75; vec2 p=vP*.94, k=n*f; /* le centre grossit un peu, le bord ramène ce qui est à l'intérieur */
          c=vec3(im(p-k*.86).r,im(p-k).g,im(p-k*1.14).b); vec3 s=im(p-k+vec2(1.5,.7))+im(p-k+vec2(-.7,1.5))+im(p-k+vec2(-1.5,-.7))+im(p-k+vec2(.7,-1.5)); c=mix(c,s*.25,.3);
          float l=dot(s*.25,vec3(.25,.6,.15)); c*=mix(1.,.78,smoothstep(.35,.9,l)); c+=.03; /* fond clair : verre un peu fumé, l'icône blanche reste lisible */
          float lu=dot(n,vec2(-.55,-.83)); c+=(.34*max(lu,0.)+.20*max(-lu,0.)+.04)*pow(t,5.); c-=.10*pow(t,2.)*(1.-t)*3.; c+=.05*smoothstep(vB.y*.2,-vB.y,vP.y);
          c=mix(c,vT.rgb*(.62+.75*dot(c,vec3(.3,.6,.1))),vT.a); c+=vB.w*.26*exp(-dot(vP,vP)/(r*r*.9));
        }
        float A=a+o*(1.-a); gl_FragColor=vec4(c*a/max(A,1e-4),A);
      }` });
  const q2 = new T.Mesh(g, m); q2.frustumCulled = false; sc = new T.Scene(); sc.matrixWorldAutoUpdate = false; sc.add(q2); ca = new T.Camera();
  const change = () => { sale = 1; }; new MutationObserver(change).observe(document.body, { attributes: true, attributeFilter: ['class'] }); new MutationObserver(change).observe(document.querySelector('#action'), { attributes: true, attributeFilter: ['class'], childList: true, characterData: true, subtree: true }); new MutationObserver(change).observe(document.querySelector('#guide'), { attributes: true, attributeFilter: ['class'] }); new MutationObserver(change).observe(document.querySelector('#b-veh'), { childList: true, characterData: true, subtree: true }); addEventListener('resize', change);
}
/** Place de chaque bouton visible, relue seulement quand l'écran change. */
function mesure() { sale = 0; L.length = 0; for (const e of els) { const r = e.getBoundingClientRect(); if (r.width < 4) continue; const w = e.offsetWidth / 2, h = e.offsetHeight / 2; L.push([e, r.left + r.width / 2, r.top + r.height / 2, w, h, Math.min(parseFloat(getComputedStyle(e).borderRadius) || 0, w, h)]); } const u = document.querySelector('#guide'); larg = [u.offsetWidth / 2, u.offsetHeight / 2]; }
/** À appeler après le dessin du jeu. veut : qualité suffisante et partie en cours. */
export function rendu(R, dt, veut) {
  const on = !!veut && !casse; if (on !== actif) { actif = on; document.body.classList.toggle('verre', on); sale = 1; } if (!on) return; const t = performance.now(); if (sale || t - t0 > 900) { mesure(); t0 = t; }
  let n = 0; const met = (x, y, w, h, r, p, c) => { if (n >= N || w < 2) return; pose('boite', n, [x, y, w, h]); pose('etat', n, [r, p]); pose('teinte', n++, c); };
  for (const [e, x, y, w, h, r] of L) { const b = e.classList.contains('p') || e.matches(':active') ? 1 : 0, p = presse.get(e) || 0, q = p + (b - p) * (1 - Math.exp(-dt * (b ? 26 : 11))); presse.set(e, q < .004 ? 0 : q); met(x, y, w, h, r, q, TEINTE[e.id] || (e.classList.contains('sel') ? SEL : RIEN)); }
  if (S.on) { met(S.x, S.y, 58, 58, 58, 0, RIEN); met(S.x + S.dx * 40, S.y + S.dy * 40, 25, 25, 25, .5, RIEN); } if (S.guide) met(S.guide[0], S.guide[1] - larg[1], ...larg, larg[1], 0, TEINTE.guide); if (!n) return;
  const z = R.getDrawingBufferSize(m.uniforms.uV.value); if (!tex || tex.image.width !== z.x || tex.image.height !== z.y) { tex?.dispose(); tex = new T.FramebufferTexture(z.x, z.y); tex.minFilter = tex.magFilter = T.LinearFilter; m.uniforms.uT.value = tex; }
  try { R.copyFramebufferToTexture(tex); } catch (e) { console.warn('verre', e); casse = true; return; }
  m.uniforms.uP.value = z.x / innerWidth; m.uniforms.uV.value.set(innerWidth, innerHeight); g.instanceCount = n; for (const k of ['boite', 'etat', 'teinte']) g.attributes[k].needsUpdate = true;
  const c = R.autoClear; R.autoClear = false; R.render(sc, ca); R.autoClear = c;
}
