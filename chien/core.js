// Noyau : rendu toon (ombrage en aplats + contours noirs épais), primitives, utilitaires.
const W = 1080, H = 1920;
const R = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
R.setPixelRatio(1); R.setSize(W, H);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('scene').appendChild(R.domElement);
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(40, W / H, .05, 200);

// ---------- utilitaires
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = k => { k = cl(k); return k * k * (3 - 2 * k); };
const P = (t, a, d) => cl((t - a) / d);           // progression 0..1 de a à a+d
const ease = (t, a, d) => sm(P(t, a, d));
const nz = (t, f = 1, s = 0) => Math.sin(t * f * 1.7 + s * 3.1) * .5 + Math.sin(t * f * 2.9 + s * 1.3 + 1) * .3 + Math.sin(t * f * 5.3 + s * 7) * .2;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const col = c => new THREE.Color(c);

// ---------- matériaux toon
const grad = (() => { const d = new Uint8Array([95, 95, 95, 255, 170, 170, 170, 255, 235, 235, 235, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const gradFace = (() => { const d = new Uint8Array([175, 175, 175, 255, 215, 215, 215, 255, 238, 238, 238, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();
const MATS = {};
function toon(c, o = {}) {
  const k = c + JSON.stringify(o);
  if (!o.map && MATS[k]) return MATS[k];
  const m = new THREE.MeshToonMaterial(Object.assign({color: col(c), gradientMap: grad}, o));
  if (!o.map) MATS[k] = m; return m;
}
const glow = (c, i = 1) => new THREE.MeshBasicMaterial({color: col(c).multiplyScalar(i), toneMapped: false});

// contour : coque inversée, épaisseur constante à l'écran
const OUT = new THREE.ShaderMaterial({
  uniforms: {th: {value: .0042}, ink: {value: col('#141012')}},
  vertexShader: `uniform float th; attribute float odir;
    void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); vec4 c = projectionMatrix * mv;
      vec3 n = normalize(normalMatrix * normal);
      vec2 d = normalize((projectionMatrix * vec4(n,0.)).xy + 1e-6);
      c.xy += d * th * c.w * vec2(1., ${(W / H).toFixed(4)}) * 1.0; gl_Position = c; }`,
  fragmentShader: `uniform vec3 ink; void main(){ gl_FragColor = vec4(ink,1.); }`,
  side: THREE.BackSide});
const OUT_THIN = OUT.clone(); OUT_THIN.uniforms = {th: {value: .0022}, ink: OUT.uniforms.ink};
// normales lissées (pour que les boîtes aient un contour continu)
function smoothNormals(g) {
  g = g.clone(); const p = g.attributes.position, n = g.attributes.normal, map = new Map();
  for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(4)).join();
    const a = map.get(k) || [0, 0, 0]; a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i); map.set(k, a); }
  for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(4)).join();
    const a = map.get(k), l = Math.hypot(...a) || 1; n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l); }
  return g;
}
function mesh(geo, mat, o = {}) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = o.shadow !== false; m.receiveShadow = true;
  if (o.outline !== false) { const ol = new THREE.Mesh(o.smooth ? smoothNormals(geo) : geo, o.thin ? OUT_THIN : OUT); ol.castShadow = false; ol.receiveShadow = false; m.add(ol); }
  return m;
}
function at(m, x, y, z, parent) { m.position.set(x, y, z); (parent || scene).add(m); return m; }
function box(w, h, d, c, x, y, z, o = {}) {
  const g = o.r ? roundBox(w, h, d, o.r) : new THREE.BoxGeometry(w, h, d);
  return at(mesh(g, typeof c === 'string' ? toon(c) : c, {smooth: !o.r, outline: o.outline, thin: o.thin, shadow: o.shadow}), x, y, z, o.p);
}
function roundBox(w, h, d, r) {
  const s = new THREE.Shape(), x = -w / 2 + r, y = -h / 2 + r, ww = w - 2 * r, hh = h - 2 * r;
  s.moveTo(x, -h / 2); s.lineTo(x + ww, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, y); s.lineTo(w / 2, y + hh);
  s.quadraticCurveTo(w / 2, h / 2, x + ww, h / 2); s.lineTo(x, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, y + hh);
  s.lineTo(-w / 2, y); s.quadraticCurveTo(-w / 2, -h / 2, x, -h / 2);
  const g = new THREE.ExtrudeGeometry(s, {depth: d - 2 * r, bevelEnabled: true, bevelSize: r * .9, bevelThickness: r, bevelSegments: 3, curveSegments: 4});
  g.translate(0, 0, -(d - 2 * r) / 2); g.computeVertexNormals(); return g;
}
function cyl(rt, rb, h, c, x, y, z, o = {}) {
  return at(mesh(new THREE.CylinderGeometry(rt, rb, h, o.seg || 24), typeof c === 'string' ? toon(c) : c, {smooth: true, outline: o.outline, thin: o.thin}), x, y, z, o.p);
}
function sph(r, c, x, y, z, o = {}) {
  return at(mesh(new THREE.SphereGeometry(r, o.seg || 40, o.seg ? o.seg * .7 | 0 : 28), typeof c === 'string' ? toon(c) : c, {outline: o.outline, thin: o.thin}), x, y, z, o.p);
}
function caps(r, l, c, o = {}) { return mesh(new THREE.CapsuleGeometry(r, l, 6, 16), typeof c === 'string' ? toon(c) : c, {outline: o.outline, thin: o.thin}); }

// texte / images sur canevas
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function plane(w, h, tex, x, y, z, o = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), o.basic ? new THREE.MeshBasicMaterial({map: tex, transparent: !!o.alpha, toneMapped: false})
    : new THREE.MeshToonMaterial({map: tex, gradientMap: grad, transparent: !!o.alpha}));
  m.receiveShadow = !o.basic; return at(m, x, y, z, o.p);
}

// ---------- lumières (une seule installation, réglée à chaque plan)
const hemi = new THREE.HemisphereLight(0xffffff, 0x554433, .9); scene.add(hemi);
const amb = new THREE.AmbientLight(0xffffff, .35); scene.add(amb);
const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02;
Object.assign(sun.shadow.camera, {left: -7, right: 7, top: 7, bottom: -7, near: .5, far: 40}); scene.add(sun, sun.target);
const lamps = []; for (let i = 0; i < 3; i++) { const l = new THREE.PointLight(0xffc880, 0, 8, 1.6); scene.add(l); lamps.push(l); }
function lightRig(o) {
  hemi.color.set(o.sky || '#ffffff'); hemi.groundColor.set(o.ground || '#5a4a3a'); hemi.intensity = (o.hemi ?? .9) * .4;
  amb.color.set(o.amb || '#ffffff'); amb.intensity = (o.ambI ?? .35) * .32;
  sun.color.set(o.sun || '#fff4e0'); sun.intensity = (o.sunI ?? 1.6) * .48;
  const c = o.c; sun.target.position.set(c[0], 0, c[2]); sun.position.set(c[0] + (o.dir || [3, 8, 5])[0], (o.dir || [3, 8, 5])[1], c[2] + (o.dir || [3, 8, 5])[2]);
  lamps.forEach((l, i) => { const L = (o.lamps || [])[i]; if (L) { l.position.set(...L.p); l.color.set(L.c || '#ffc880'); l.intensity = L.i * .45; l.distance = L.d || 8; } else l.intensity = 0; });
  scene.background = col(o.bg || '#202028');
  scene.fog = o.fog ? new THREE.Fog(o.fog[0], o.fog[1], o.fog[2]) : null;
}
function headPos(p, dy = 0) { p.root.updateMatrixWorld(true); const v = new THREE.Vector3(0, dy, 0); p.head.localToWorld(v); return [v.x, v.y, v.z]; }
