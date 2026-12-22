import * as THREE from 'three';
import { GLTFLoader } from './lib/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from './lib/addons/environments/RoomEnvironment.js';
import { buildWorld, HALF, obstacles } from './world.js';
import { Sound } from './sound.js';

const $ = id => document.getElementById(id);
const mobile = matchMedia('(pointer:coarse)').matches;
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, mobile ? 1.6 : 2));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, .1, 300);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture;
const world = buildWorld(scene);
const sound = new Sound();

const NAMES = { awa: 'Awa', koffi: 'Koffi', adjo: 'Maman Adjo', senan: 'Papa Sènan' };
const LINES = {
  awa: ['Coucou ! Tu as vu ces belles mangues ?', 'Il fait bon sous le manguier, non ?'],
  koffi: ['Salut ! Tu fais un tour ?', 'La journée est belle, profite !'],
  adjo: ['Bonne arrivée, mon enfant !', 'Tu as mangé ? Viens voir mes fruits.'],
  senan: ['Bonjour ! La famille va bien ?', 'Qui marche doucement va loin.'],
};
const chars = {};
let player = null, npcs = [], greeted = new Set();

// ---------- chargement
const loader = new GLTFLoader(), prog = {};
document.querySelectorAll('#cards button').forEach(b => b.disabled = true);
async function load(name) {
  const g = await loader.loadAsync(`assets/${name}.glb`, e => { prog[name] = e.total ? e.loaded / e.total : .5; $('pc').textContent = Math.round(Object.values(prog).reduce((a, b) => a + b, 0) * 25); });
  const root = new THREE.Group(); root.add(g.scene);
  const morphs = [];
  g.scene.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true; o.frustumCulled = false;
    const m = o.material; m.envMapIntensity = .55;
    if (m.alphaTest) m.alphaToCoverage = true;
    if (m.map) m.map.anisotropy = renderer.capabilities.getMaxAnisotropy();
    if (o.morphTargetDictionary) morphs.push(o);
  });
  const mixer = new THREE.AnimationMixer(g.scene);
  const clip = k => g.animations.find(a => a.name.includes(k));
  const idle = mixer.clipAction(clip('repos')), walk = mixer.clipAction(clip('marche'));
  idle.play(); walk.play(); walk.weight = 0;
  // vitesse au sol qui correspond à une lecture normale de la marche (pour ne pas glisser)
  const stride = { awa: 1.25, koffi: 1.54, adjo: .91, senan: 1.11 }[name];
  chars[name] = { name, root, mixer, idle, walk, morphs, natural: stride / walk.getClip().duration, move: 0, blink: Math.random() * 4, smile: 0, t: Math.random() * 10, step: 0 };
  idle.time = Math.random() * 5;
}
function morph(c, key, v) { for (const m of c.morphs) { const i = m.morphTargetDictionary[key]; if (i !== undefined) m.morphTargetInfluences[i] = v; } }
function animate(c, dt, speed) {
  c.move += ((speed > .05 ? 1 : 0) - c.move) * Math.min(1, dt * 8);
  c.walk.weight = c.move; c.idle.weight = 1 - c.move;
  if (speed > .05) c.walk.timeScale = speed / c.natural;
  const before = c.walk.time;
  c.mixer.update(dt);
  const half = c.walk.getClip().duration / 2;
  if (c === player && c.move > .5 && Math.floor(before / half) !== Math.floor(c.walk.time / half)) sound.step();
  c.blink -= dt; if (c.blink < -.16) c.blink = 2 + Math.random() * 4;
  morph(c, 'cligne', c.blink < 0 ? .22 + .78 * Math.sin(Math.PI * -c.blink / .16) : .22);
  c.smile += ((c.happy ? .9 : .1) - c.smile) * Math.min(1, dt * 4);
  morph(c, 'sourire', c.smile);
}

// ---------- collisions
function collide(p, r, self) {
  for (const o of obstacles) {
    if (o.r) { const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), m = o.r + r; if (d < m && d > 1e-4) { p.x = o.x + dx / d * m; p.z = o.z + dz / d * m; } }
    else {
      const cx = Math.max(o.x0, Math.min(p.x, o.x1)), cz = Math.max(o.z0, Math.min(p.z, o.z1)), dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz);
      if (d < r && d > 1e-4) { p.x = cx + dx / d * r; p.z = cz + dz / d * r; }
    }
  }
  for (const n of npcs) if (n !== self) { const q = n.root.position, dx = p.x - q.x, dz = p.z - q.z, d = Math.hypot(dx, dz); if (d < .7 && d > 1e-4) { p.x = q.x + dx / d * .7; p.z = q.z + dz / d * .7; } }
  p.x = Math.max(-HALF + r, Math.min(HALF - r, p.x)); p.z = Math.max(-HALF + r, Math.min(HALF - r, p.z));
}
const turn = (from, to, k) => from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * Math.min(1, k);

// ---------- mise en place
const SPOTS = [ { x: -5.2, z: -3.2, a: 1.2 }, { x: 5.4, z: 2.6, a: -1.9 }, null ];
function fov() { camera.fov = camera.aspect >= .9 ? (player ? 45 : 36) : (player ? 58 : 62); camera.updateProjectionMatrix(); }
function start(name) {
  player = chars[name]; fov();
  const others = Object.keys(chars).filter(k => k !== name).map(k => chars[k]);
  // Maman Adjo tient l'étal, un habitant se promène autour du manguier, l'autre se tient près du puits
  others.sort((a, b) => (b.name === 'adjo') - (a.name === 'adjo'));
  npcs = others;
  npcs.forEach((n, i) => {
    n.patrol = i === 2; n.angle = 2.2;
    const s = SPOTS[i]; if (s) { n.root.position.set(s.x, 0, s.z); n.root.rotation.y = n.home = s.a; }
  });
  player.patrol = false; player.happy = false;
  player.root.position.set(0, 0, 7.5); player.root.rotation.y = Math.PI;
  for (const c of Object.values(chars)) { scene.add(c.root); }
  greeted = new Set(); $('n').textContent = 0;
  camYaw = 0; camPitch = .2; camDist = 4.4;
  $('menu').hidden = true; $('hud').hidden = false;
  sound.start();
}
function menu() {
  player = null; npcs = []; fov(); $('menu').hidden = false; $('hud').hidden = true; $('bubble').hidden = true;
  Object.keys(NAMES).map(k => chars[k]).forEach((c, i) => { scene.add(c.root); c.happy = false; c.root.position.set((i - 1.5) * (camera.aspect < .9 ? .68 : .95), 0, 5.2); c.root.rotation.y = 0; });
}
document.querySelectorAll('#cards button').forEach(b => b.onclick = () => start(b.dataset.c));
$('chg').onclick = menu;
$('son').onclick = () => { sound.muted = !sound.muted; $('son').textContent = 'Son : ' + (sound.muted ? 'non' : 'oui'); };

// ---------- commandes
const keys = new Set(); let camYaw = 0, camPitch = .2, camDist = 4.4, runBtn = false;
const stick = { x: 0, y: 0, id: null };
addEventListener('keydown', e => { keys.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault(); });
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());
const pointers = new Map(); let pinch = 0;
const cv = renderer.domElement;
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pointers.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; });
cv.addEventListener('pointermove', e => {
  const p = pointers.get(e.pointerId); if (!p) return;
  if (pointers.size === 1) { camYaw -= (e.clientX - p[0]) * .005; camPitch = Math.max(-.05, Math.min(.9, camPitch + (e.clientY - p[1]) * .004)); }
  pointers.set(e.pointerId, [e.clientX, e.clientY]);
  if (pointers.size === 2) { const [a, b] = [...pointers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) camDist = Math.max(1.3, Math.min(8, camDist * pinch / d)); pinch = d; }
});
for (const ev of ['pointerup', 'pointercancel']) cv.addEventListener(ev, e => { pointers.delete(e.pointerId); pinch = 0; });
cv.addEventListener('wheel', e => { e.preventDefault(); camDist = Math.max(1.3, Math.min(8, camDist * (1 + Math.sign(e.deltaY) * .1))); }, { passive: false });
const st = $('stick'), knob = st.firstElementChild;
function stickMove(e) {
  const r = st.getBoundingClientRect(); let x = (e.clientX - r.left - r.width / 2) / 46, y = (e.clientY - r.top - r.height / 2) / 46;
  const d = Math.hypot(x, y); if (d > 1) { x /= d; y /= d; }
  stick.x = x; stick.y = y; knob.style.transform = `translate(${x * 40}px,${y * 40}px)`;
}
st.addEventListener('pointerdown', e => { st.setPointerCapture(e.pointerId); stick.id = e.pointerId; stickMove(e); });
st.addEventListener('pointermove', e => { if (e.pointerId === stick.id) stickMove(e); });
for (const ev of ['pointerup', 'pointercancel']) st.addEventListener(ev, () => { stick.id = null; stick.x = stick.y = 0; knob.style.transform = ''; });
$('run').onclick = () => { runBtn = !runBtn; $('run').classList.toggle('on', runBtn); };
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; fov(); renderer.setSize(innerWidth, innerHeight); });

// ---------- boucle
const tmp = new THREE.Vector3(), look = new THREE.Vector3(0, 1.2, 7), want = new THREE.Vector3();
let talk = null, talkT = 0, time = 0;
function update(dt) {
  time += dt; world.update(time);
  if (!player) {
    for (const c of Object.values(chars)) animate(c, dt, 0);
    camera.position.lerp(want.set(Math.sin(time * .15) * .4, 1.5, 9.9), .08); look.lerp(tmp.set(0, camera.aspect < .9 ? .55 : .75, 5.2), .1); camera.lookAt(look);
    return;
  }
  // joueur
  let ix = (keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0) + stick.x;
  let iz = (keys.has('KeyS') || keys.has('ArrowDown') ? 1 : 0) - (keys.has('KeyW') || keys.has('ArrowUp') ? 1 : 0) + stick.y;
  const mag = Math.min(1, Math.hypot(ix, iz));
  let speed = 0;
  const p = player.root.position;
  if (mag > .12) {
    const fast = keys.has('ShiftLeft') || keys.has('ShiftRight') || runBtn;
    speed = mag * (fast ? 1.75 : 1.2) * player.natural;
    const dir = Math.atan2(ix, iz) + camYaw;
    player.root.rotation.y = turn(player.root.rotation.y, dir, dt * 9);
    const bx = p.x, bz = p.z;
    p.x += Math.sin(dir) * speed * dt; p.z += Math.cos(dir) * speed * dt;
    collide(p, .3, player);
    if (Math.hypot(p.x - bx, p.z - bz) < speed * dt * .25) speed = 0;
    // la caméra suit doucement quand on ne la touche pas
    if (!pointers.size && Math.abs(ix) > .1) camYaw -= ix * dt * .7;
  }
  animate(player, dt, speed);
  // habitants
  let near = null, best = 1.9;
  for (const n of npcs) {
    const q = n.root.position, d = Math.hypot(p.x - q.x, p.z - q.z);
    let v = 0;
    n.happy = d < 1.9;
    if (d < 1.9) { n.root.rotation.y = turn(n.root.rotation.y, Math.atan2(p.x - q.x, p.z - q.z), dt * 4); if (d < best) { best = d; near = n; } }
    else if (n.patrol) {
      v = n.natural * .85; n.angle += v * dt / 4.3;
      const tx = Math.sin(n.angle) * 4.3, tz = Math.cos(n.angle) * 4.3;
      n.root.rotation.y = turn(n.root.rotation.y, Math.atan2(tx - q.x, tz - q.z) + 0, dt * 5);
      q.x += (tx - q.x) * Math.min(1, dt * 3); q.z += (tz - q.z) * Math.min(1, dt * 3);
      if (!n.placed) { q.set(tx, 0, tz); n.placed = true; }
    } else n.root.rotation.y = turn(n.root.rotation.y, n.home, dt * 2);
    animate(n, dt, v);
  }
  player.happy = !!near;
  // bulle
  if (near !== talk) {
    talk = near;
    if (near) {
      const l = LINES[near.name]; talkT = (talkT + 1) % l.length;
      $('bubble').firstElementChild.textContent = NAMES[near.name];
      $('bubble').lastElementChild.textContent = l[talkT];
      sound.hello(near.name);
      if (!greeted.has(near.name)) {
        greeted.add(near.name); $('n').textContent = greeted.size;
        if (greeted.size === 3) { $('bubble').lastElementChild.textContent = l[talkT] + ' Tu as salué tout le monde, bravo !'; sound.win(); }
      }
    }
  }
  // caméra
  tmp.set(p.x, 1.25, p.z); look.lerp(tmp, Math.min(1, dt * 10));
  want.set(look.x + Math.sin(camYaw) * Math.cos(camPitch) * camDist, look.y + Math.sin(camPitch) * camDist, look.z + Math.cos(camYaw) * Math.cos(camPitch) * camDist);
  const lim = HALF - .25;
  let k = 1;
  for (const ax of ['x', 'z']) if (Math.abs(want[ax]) > lim && Math.abs(want[ax] - look[ax]) > 1e-3) k = Math.min(k, (Math.sign(want[ax]) * lim - look[ax]) / (want[ax] - look[ax]));
  want.sub(look).multiplyScalar(Math.max(.25, k)).add(look);
  if (k < 1) want.y += (1 - k) * 1.2;
  camera.position.lerp(want, Math.min(1, dt * 8)); camera.lookAt(look);
  if (talk) {
    tmp.copy(talk.root.position); tmp.y = 2.05; tmp.project(camera);
    $('bubble').hidden = tmp.z > 1;
    $('bubble').style.left = Math.max(120, Math.min(innerWidth - 120, (tmp.x + 1) / 2 * innerWidth)) + 'px';
    $('bubble').style.top = Math.max(120, (1 - tmp.y) / 2 * innerHeight) + 'px';
  } else $('bubble').hidden = true;
}

Promise.all(Object.keys(NAMES).map(load)).then(() => {
  $('load').hidden = true;
  document.querySelectorAll('#cards button').forEach(b => b.disabled = false);
  menu();
  // reprend la partie si la page est mise à jour pendant qu'on joue
  const hot = window.claude?.hot;
  hot?.snapshot?.(() => player ? { c: player.name, p: player.root.position.toArray() } : {});
  const resume = d => { if (d?.c && chars[d.c]) { start(d.c); player.root.position.fromArray(d.p); } };
  if (hot?.ready) hot.ready(resume); else resume(hot?.data);
  let last = performance.now();
  renderer.setAnimationLoop(now => { const dt = Math.min(.05, (now - last) / 1000); last = now; update(dt); renderer.render(scene, camera); });
  window.game = { start, step: (dt, n = 1) => { for (let i = 0; i < n; i++) update(dt); renderer.render(scene, camera); }, keys, chars, state: () => ({ p: player?.root.position, greeted: greeted.size }), cam: (y, p, d) => { camYaw = y; camPitch = p; camDist = d; }, info: () => renderer.info.render };
}).catch(e => { $('load').textContent = 'Le chargement a échoué : ' + e.message; });
