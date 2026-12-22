// Décor : une cour de village, petite et fermée.
import * as THREE from 'three';
export const HALF = 11;
export const obstacles = [];
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

function canvasTex(size, draw, rep = 1) {
  const c = document.createElement('canvas'); c.width = c.height = size; draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t;
}
const grain = (base, dots, n, r, fade = 1) => (g, s) => {
  g.fillStyle = base; g.fillRect(0, 0, s, s);
  for (let i = 0; i < n; i++) { g.fillStyle = dots[i % dots.length]; g.globalAlpha = (.15 + rnd() * .5) * fade; const x = rnd() * s, y = rnd() * s, w = .6 + rnd() * r; for (const dx of [-s, 0, s]) for (const dy of [-s, 0, s]) { g.beginPath(); g.ellipse(x + dx, y + dy, w, w * (.5 + rnd() * .5), rnd() * 3, 0, 7); g.fill(); } }
  g.globalAlpha = 1;
};
const std = (o) => new THREE.MeshStandardMaterial({ roughness: .9, ...o });

export function buildWorld(scene) {
  const add = (geo, mat, x = 0, y = 0, z = 0, ry = 0, cast = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m; };
  const box = (w, h, d, mat, x, y, z, ry) => add(new THREE.BoxGeometry(w, h, d), mat, x, y, z, ry);
  const cyl = (r0, r1, h, mat, x, y, z, n = 20) => add(new THREE.CylinderGeometry(r0, r1, h, n), mat, x, y, z);

  // ciel et lumière de fin d'après-midi
  const sky = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 p;
      float h(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}
      float n(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){vec3 d=normalize(p);float y=max(d.y,0.);
      vec3 c=mix(vec3(.93,.72,.52),vec3(.20,.42,.72),pow(y,.55));
      vec2 q=d.xz/(y+.12)*1.6;float cl=n(q)*.55+n(q*2.3)*.3+n(q*5.)*.15;c=mix(c,vec3(1.,.92,.84),smoothstep(.55,.85,cl)*smoothstep(.02,.25,y)*.8);
      vec3 sun=normalize(vec3(.55,.55,.62));c+=vec3(1.,.75,.45)*pow(max(dot(d,sun),0.),350.)*2.+vec3(.3,.18,.08)*pow(max(dot(d,sun),0.),6.);
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
      }` }));
  scene.add(sky);
  scene.fog = new THREE.Fog(0xe0b896, 28, 75);
  scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x8a5a3a, .55));
  const sun = new THREE.DirectionalLight(0xffe2b8, 2.5); sun.position.set(9, 13, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); const c = sun.shadow.camera; c.left = c.bottom = -15; c.right = c.top = 15; c.near = 1; c.far = 45; sun.shadow.bias = -.0004; sun.shadow.normalBias = .025; scene.add(sun);

  // sol en terre rouge, allée de pavés, herbe
  const soil = canvasTex(512, grain('#a9603a', ['#8a4a2a', '#c07a4e', '#6e3a22', '#d29468'], 2600, 3, .65), 9);
  add(new THREE.PlaneGeometry(90, 90), std({ map: soil }), 0, 0, 0, 0, false).rotation.x = -Math.PI / 2;
  const pave = canvasTex(512, (g, s) => { g.fillStyle = '#8a6a52'; g.fillRect(0, 0, s, s); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const o = (i % 2) * 32; g.fillStyle = `hsl(${18 + rnd() * 14},${22 + rnd() * 18}%,${52 + rnd() * 14}%)`; for (const dx of [0, -s]) { g.beginPath(); g.roundRect(j * 64 + o + dx + 3, i * 64 + 3, 58, 58, 12); g.fill(); } } g.globalAlpha = .35; grain('rgba(0,0,0,0)', ['#3a2a1a', '#e8d0b0'], 900, 2)(g, s); }, 1);
  const flat = (geo, mat, y) => { const m = add(geo, mat, 0, y, 0, 0, false); m.rotation.x = -Math.PI / 2; return m; };
  const ringTex = pave.clone(); ringTex.repeat.set(5, 5); ringTex.needsUpdate = true;
  flat(new THREE.RingGeometry(3.3, 5.3, 72), std({ map: ringTex }), .006);
  const pathTex = pave.clone(); pathTex.repeat.set(1.2, 4); pathTex.needsUpdate = true;
  add(new THREE.PlaneGeometry(2, 6), std({ map: pathTex }), 0, .008, 8, 0, false).rotation.x = -Math.PI / 2;
  const grass = canvasTex(256, grain('#5d7a30', ['#46601f', '#7d9a40', '#8fae4c', '#385018'], 1800, 2.5), 3);
  flat(new THREE.CircleGeometry(2.3, 48), std({ map: grass }), .012);
  const blade = new THREE.ConeGeometry(.018, .16, 3); blade.translate(0, .08, 0);
  const tufts = new THREE.InstancedMesh(blade, std({ color: 0x6f9236 }), 1800), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < 1800; i++) {
    let x, z;
    if (i < 700) { const a = rnd() * 7, r = Math.sqrt(rnd()) * 2.25; x = Math.sin(a) * r; z = Math.cos(a) * r; }
    else { const side = i % 4, u = rnd() * 2 * HALF - HALF, v = HALF - rnd() * rnd() * 1.4; x = side < 2 ? u : (side === 2 ? v : -v); z = side < 2 ? (side ? v : -v) : u; }
    const s = .6 + rnd(); m4.compose(new THREE.Vector3(x, 0, z), q.setFromEuler(e.set((rnd() - .5) * .5, rnd() * 3, (rnd() - .5) * .5)), new THREE.Vector3(s, s, s)); tufts.setMatrixAt(i, m4);
  }
  tufts.receiveShadow = true; scene.add(tufts);

  // maisons tout autour : murs enduits, portes, volets, toits en tôle
  const plaster = hex => std({ map: canvasTex(256, (g, s) => { g.fillStyle = hex; g.fillRect(0, 0, s, s); grain('rgba(0,0,0,0)', ['#ffffff', '#5a3a20'], 260, 9, .25)(g, s); }, 1) });
  const colors = ['#d8a24a', '#c4603c', '#4f8f8a', '#e0c48c', '#9a5a7a', '#6a8a4a', '#d07a3a'].map(plaster);
  const doorMat = [0x2f5f9a, 0x2f7a52, 0x8a3a2a, 0x6a4428].map(c => std({ color: c, roughness: .6 }));
  const dark = std({ color: 0x1c1410, roughness: .4 }), wood = std({ color: 0x6b4426 }), white = std({ color: 0xeee4d0 }), base = std({ color: 0x6a4030 });
  const tin = std({ map: canvasTex(128, (g, s) => { for (let x = 0; x < s; x++) { g.fillStyle = `hsl(12,${28 + Math.sin(x / s * 50) * 6}%,${36 + Math.sin(x / s * 100) * 12}%)`; g.fillRect(x, 0, 1, s); } grain('rgba(0,0,0,0)', ['#6a2a10', '#c0b0a0'], 200, 3)(g, s); }, 3), metalness: .35, roughness: .55 });
  let ci = 0;
  for (let side = 0; side < 4; side++) {
    const house = new THREE.Group(); house.rotation.y = side * Math.PI / 2; scene.add(house);
    const put = (geo, mat, x, y, z, rx = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.x = rx; m.castShadow = m.receiveShadow = true; house.add(m); return m; };
    let x = -HALF - .5;
    while (x < HALF + .4) {
      const w = Math.min(HALF + .5 - x, 5 + rnd() * 2.5), h = 2.9 + rnd() * .9, mat = colors[ci++ % colors.length], cx = x + w / 2, f = -HALF - .05;
      put(new THREE.BoxGeometry(w - .04, h, 2), mat, cx, h / 2, f - 1);
      put(new THREE.BoxGeometry(w - .02, .45, .06), base, cx, .22, f + .03);
      put(new THREE.BoxGeometry(w + .1, .07, 2.7), tin, cx, h + .2, f - .85, .16);
      if (w > 3) {
        const dx = cx - w * .2;
        put(new THREE.BoxGeometry(1.14, 2.2, .08), white, dx, 1.1, f + .03);
        put(new THREE.BoxGeometry(.98, 2.1, .1), doorMat[ci % 4], dx, 1.05, f + .05);
        put(new THREE.SphereGeometry(.04, 12, 8), tin, dx + .35, 1.05, f + .12);
        const wx = cx + w * .22;
        put(new THREE.BoxGeometry(1.16, 1.06, .07), white, wx, 1.65, f + .03);
        put(new THREE.BoxGeometry(1, .9, .09), dark, wx, 1.65, f + .04);
        for (const k of [-.25, 0, .25]) put(new THREE.BoxGeometry(.035, .9, .04), wood, wx + k, 1.65, f + .11);
        for (const k of [-1, 1]) put(new THREE.BoxGeometry(.5, 1.04, .05), doorMat[ci % 4], wx + k * .84, 1.65, f + .05);
      }
      x += w;
    }
  }

  // le grand manguier au centre, entouré d'un banc
  const bark = std({ map: canvasTex(256, (g, s) => { g.fillStyle = '#5a3e28'; g.fillRect(0, 0, s, s); for (let i = 0; i < 500; i++) { g.strokeStyle = rnd() < .5 ? '#3a2616' : '#7a5a3e'; g.lineWidth = 1 + rnd() * 3; const x = rnd() * s, y = rnd() * s; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd() * 8 - 4, y + 10 + rnd() * 30); g.stroke(); } }, 2) });
  const trunk = (from, to, r0, r1) => { const d = new THREE.Vector3().subVectors(to, from), m = add(new THREE.CylinderGeometry(r1, r0, d.length(), 12), bark); m.position.copy(from).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  trunk(V(0, 0, 0), V(.1, 2.4, .05), .52, .32);
  const tips = [V(-1.9, 4.2, .6), V(1.8, 4.4, .9), V(.4, 5.2, -1.2), V(-.8, 4.8, -1.4), V(1.6, 4.1, -.9), V(-.3, 5.1, 1.4)];
  tips.forEach(t => trunk(V(.1, 2.2, .05), t, .2, .07));
  const leafTex = canvasTex(256, (g, s) => { g.clearRect(0, 0, s, s); for (let i = 0; i < 90; i++) { const a = rnd() * 7, r = Math.sqrt(rnd()) * s * .42, x = s / 2 + Math.cos(a) * r, y = s / 2 + Math.sin(a) * r; g.save(); g.translate(x, y); g.rotate(rnd() * 7); g.fillStyle = `hsl(${85 + rnd() * 35},${45 + rnd() * 25}%,${22 + rnd() * 22}%)`; g.beginPath(); g.ellipse(0, 0, 22, 7, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(220,240,160,.35)'; g.beginPath(); g.moveTo(-20, 0); g.lineTo(20, 0); g.stroke(); g.restore(); } });
  const leafMat = std({ map: leafTex, alphaTest: .5, side: THREE.DoubleSide, roughness: .7, emissive: 0x1a2a08 });
  const sway = { value: 0 };
  leafMat.onBeforeCompile = sh => { sh.uniforms.uT = sway; sh.vertexShader = 'uniform float uT;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat ph=instanceMatrix[3][0]*1.7+instanceMatrix[3][2]*2.3;transformed.xy+=vec2(sin(uT*1.6+ph),cos(uT*1.2+ph))*.035;'); };
  const leaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(.75, .75), leafMat, 1300);
  for (let i = 0; i < 1300; i++) {
    const t = tips[i % tips.length], u = V(rnd() - .5, rnd() - .5, rnd() - .5).normalize().multiplyScalar(.35 + Math.cbrt(rnd()) * 1.15);
    m4.compose(V(t.x + u.x, t.y + u.y * .7, t.z + u.z), q.setFromEuler(e.set(rnd() * 3, rnd() * 3, rnd() * 3)), V(1, 1, 1).multiplyScalar(.7 + rnd() * .6)); leaves.setMatrixAt(i, m4);
  }
  leaves.castShadow = true; leaves.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: leafTex, alphaTest: .5 }); scene.add(leaves);
  const mango = std({ color: 0xf2a52a, roughness: .45 });
  const mg = new THREE.SphereGeometry(.09, 14, 10); mg.scale(.85, 1.2, .85);
  for (let i = 0; i < 26; i++) { const t = tips[i % tips.length]; add(mg, mango, t.x + rnd() * 1.6 - .8, t.y - .6 - rnd() * .45, t.z + rnd() * 1.6 - .8); }
  const bench = add(new THREE.TorusGeometry(1.15, .13, 8, 48), wood, 0, .46, 0); bench.rotation.x = Math.PI / 2; bench.scale.set(1, 1, .45);
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; box(.09, .44, .09, wood, Math.sin(a) * 1.15, .22, Math.cos(a) * 1.15, a); }
  obstacles.push({ x: 0, z: 0, r: 1.3 });

  // étal de fruits
  const stall = { x: -6.4, z: -3.6 };
  box(1.1, .1, 2.6, wood, stall.x, .82, stall.z);
  for (const [dx, dz] of [[-.5, -1.2], [.5, -1.2], [-.5, 1.2], [.5, 1.2]]) { cyl(.04, .05, 2.3, wood, stall.x + dx, 1.15, stall.z + dz, 8); }
  for (let i = 0; i < 9; i++) box(1.5, .05, .3, std({ color: i % 2 ? 0xf2ead8 : 0xc83a2a }), stall.x, 2.32, stall.z - 1.2 + i * .3);
  [[0xf2a52a, -.8], [0xc8302a, 0], [0x5a9a2a, .8]].forEach(([col, dz]) => {
    cyl(.34, .26, .16, std({ color: 0x9a6a34 }), stall.x, .95, stall.z + dz);
    for (let i = 0; i < 22; i++) { const a = rnd() * 7, r = Math.sqrt(rnd()) * .26; add(new THREE.SphereGeometry(.07, 10, 8), std({ color: col, roughness: .4 }), stall.x + Math.sin(a) * r, 1.05 + (.26 - r) * .35, stall.z + dz + Math.cos(a) * r); }
  });
  obstacles.push({ x0: stall.x - .65, x1: stall.x + .65, z0: stall.z - 1.35, z1: stall.z + 1.35 });

  // puits
  const stone = std({ map: canvasTex(256, grain('#9a8a7a', ['#6a5a4a', '#c0b0a0', '#4a4038'], 700, 9), 2) });
  const well = { x: 6.6, z: 4 };
  add(new THREE.CylinderGeometry(.75, .8, .8, 28, 1, true), stone, well.x, .4, well.z);
  const rim = add(new THREE.TorusGeometry(.75, .09, 10, 36), stone, well.x, .8, well.z); rim.rotation.x = Math.PI / 2;
  add(new THREE.CircleGeometry(.72, 32), std({ color: 0x0c1a22, roughness: .05, metalness: .6 }), well.x, .45, well.z).rotation.x = -Math.PI / 2;
  for (const dx of [-.72, .72]) cyl(.05, .06, 2, wood, well.x + dx, 1, well.z, 8);
  box(1.8, .09, .09, wood, well.x, 1.95, well.z);
  add(new THREE.ConeGeometry(1.25, .6, 4), tin, well.x, 2.35, well.z, Math.PI / 4);
  cyl(.12, .1, .2, std({ color: 0x8a8a90, metalness: .7, roughness: .35 }), well.x + .1, 1.35, well.z);
  cyl(.008, .008, .55, dark, well.x + .1, 1.72, well.z, 5);
  obstacles.push({ x: well.x, z: well.z, r: .92 });

  // jarres, fleurs, banc, guirlande de fanions
  const clay = std({ color: 0xa8502c, roughness: .65 });
  const jar = new THREE.LatheGeometry([[0, 0], [.18, 0], [.3, .2], [.33, .38], [.22, .58], [.14, .66], [.19, .74]].map(([x, y]) => new THREE.Vector2(x, y)), 24);
  const bush = (x, y, z, col) => { for (let i = 0; i < 26; i++) add(new THREE.IcosahedronGeometry(.07 + rnd() * .06, 0), std({ color: i % 5 ? 0x3f6a24 : col }), x + rnd() * .5 - .25, y + rnd() * .3, z + rnd() * .5 - .25); };
  [[-9.9, 7.5], [-9.9, -8.6], [9.8, -9.2], [9.9, 8.8], [-2, -10.1], [3.6, -10.1], [8.2, -3], [-8.4, 3.2], [-1.9, 10.2], [1.9, 10.2]].forEach(([x, z], i) => {
    add(jar, clay, x, 0, z); if (i % 3 !== 2) bush(x, .78, z, [0xd8325a, 0xf2c030, 0xe86a20][i % 3]); obstacles.push({ x, z, r: .42 });
  });
  const seat = { x: 4.6, z: -6.6 };
  box(2, .09, .55, wood, seat.x, .46, seat.z); for (const dx of [-.85, .85]) box(.1, .44, .45, wood, seat.x + dx, .22, seat.z);
  obstacles.push({ x0: seat.x - 1, x1: seat.x + 1, z0: seat.z - .3, z1: seat.z + .3 });
  const flags = [0xe84a3a, 0xf2c030, 0x2a9a6a, 0x3a70c0, 0xf4efe4];
  const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-.14, 0, 0, .14, 0, 0, 0, -.3, 0], 3)); tri.computeVertexNormals();
  const pennants = [];
  for (const [a, b] of [[V(-11, 3.3, -7), V(11, 3.4, -3)], [V(-11, 3.4, 6), V(11, 3.3, 7)]]) {
    const curve = new THREE.QuadraticBezierCurve3(a, a.clone().add(b).multiplyScalar(.5).add(V(0, -.9, 0)), b);
    add(new THREE.TubeGeometry(curve, 40, .008, 4), dark);
    const ang = Math.atan2(-(b.z - a.z), b.x - a.x);
    for (let i = 1; i < 44; i++) { const p = curve.getPoint(i / 44); const m = add(tri, std({ color: flags[i % 5], side: THREE.DoubleSide }), p.x, p.y, p.z, ang); pennants.push(m); }
  }
  return { update(t) { sway.value = t; pennants.forEach((m, i) => m.rotation.x = Math.sin(t * 2.4 + i * .7) * .25); } };
}
