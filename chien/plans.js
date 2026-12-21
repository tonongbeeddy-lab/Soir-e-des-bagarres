// Distribution, découpage en plans, mise en scène, lèvres, sous-titres.
const FPS = 30, VOICE = D.dur, DUR = 143.6;
const FACE_M = {eyeSep: .32, eyeY: .1, eyeR: .15, mouthY: .4, lashes: true, glasses: '#9a7a2a', wrinkles: true, lip: '#b0303a', nose: true, noseY: .2, brow: '#8a8480', blush: .35, iris: '#4f7aa8'};
const cast = {};
cast.M = makePerson({skin: '#f6dac6', hair: '#7d7a8a', hairStyle: 'bun', top: '#7a1f35', sleeve: '#7a1f35', bottom: '#5e1828', skirt: [.62, .34], legCol: '#f0cdb8', shoes: '#2a1a1a',
  pearls: true, earrings: '#f6f2ea', headR: .42, torsoL: .62, torsoR: .24, armL: .6, armR: .065, legL: .62, legR: .07, seat: .5, face: FACE_M});
cast.J = makePerson({skin: '#f0cfb4', hair: '#4a2e1e', hairStyle: 'short', top: '#1f2a44', bottom: '#2a2e36', shoes: '#141414', tie: '#8a1f2a',
  headR: .42, torsoL: .7, torsoR: .26, armL: .66, armR: .07, legL: .72, legR: .08, seat: .5,
  face: {eyeSep: .3, eyeY: .1, eyeR: .14, mouthY: .4, stubble: true, nose: true, noseY: .2, brow: '#3a2418', browW: 2.0, blush: .2, iris: '#6a4a2a'}});
cast.C = makePerson({skin: '#e8c3a4', hair: '#7a4a2a', hairStyle: 'pony', top: '#a8cfe4', bottom: '#a8cfe4', shoes: '#ddd',
  headR: .4, torsoL: .6, torsoR: .23, armL: .58, armR: .062, legL: .6, legR: .07, seat: .85,
  face: {eyeSep: .3, eyeY: .1, eyeR: .15, mouthY: .38, lashes: true, blush: .55, iris: '#4a3a2a', lip: '#c0505a', nose: true, noseY: .2}});
cast.B = makePerson({skin: '#fbe2d2', hair: '#a87a4a', hairStyle: 'baby', bow: '#ff8aa8', top: '#f6b6c8', bottom: '#f6b6c8', shoes: '#f6b6c8',
  headR: .3, headSY: .98, torsoL: .26, torsoR: .16, armL: .22, armR: .048, legL: .2, legR: .055, seat: .1,
  face: {eyeSep: .3, eyeY: .04, eyeR: .2, mouthY: .36, blush: .7, iris: '#4f7aa8', lashes: true, mouthW: .7}});
cast.husband = {skin: '#f0d0b8', hair: '#a0a0a0', top: '#2a3a5a', mustache: true, face: {eyeSep: .3, eyeY: .1, eyeR: .14, mouthY: .42, nose: true, noseY: .2, wrinkles: true, brow: '#777', blush: .25}};
cast.dog = makeDog('#d9a066', '#fbf1de');
// téléphone de Julien
const phone = box(.07, .16, .03, '#111', 0, -cast.J.C.armL * .5, .07, {p: cast.J.el[1], thin: true}); phone.visible = false;
const card = box(.16, .1, .012, '#e8c45a', 0, -cast.M.C.armL * .52, .08, {p: cast.M.el[1], thin: true}); card.visible = false;
buildSets(cast);

// ---------- voix : qui parle, lèvres
const LINES = D.lines;
function lineAt(t) { for (let i = LINES.length - 1; i >= 0; i--) if (LINES[i].s <= t + .08) return t < LINES[i].e + .25 ? LINES[i] : null; return null; }
function lip(t) { const f = D.lip[Math.min(D.lip.length - 1, Math.max(0, Math.round(t * FPS)))]; return {o: f[0], v: f[1]}; }
function talking(who, t) { const l = lineAt(t); return l && l.who === who; }
function mouth(who, t, base = {}) { if (!talking(who, t)) return base; const L = lip(t); return Object.assign({}, base, {o: L.o, v: L.v}); }
const blink = (t, s = 0, per = 3.4) => { const k = ((t + s * 1.37) % per) / per * per; return k < .13 ? Math.abs(k - .065) / .065 : 1; };
// gestes en parlant
function gest(t, s, amt = 1, rest = .12) {
  const a = amt * (.5 + .5 * nz(t, .8, s));
  return [[rest + .25 * a + .1 * nz(t, 1.3, s + 1), .12 + .1 * a, .35 + .7 * a * (.5 + .5 * nz(t, 1.1, s + 2))],
          [rest + .1 * a * nz(t, .9, s + 3), .1 + .05 * a, .2 + .3 * a * (.5 + .5 * nz(t, 1.4, s + 4))]];
}
const REST = [[.05, .1, .15], [.05, .1, .15]];
const walkTo = (t, t0, t1, a, b) => { const k = sm(P(t, t0, t1 - t0)); const x = lerp(a[0], b[0], k), z = lerp(a[1], b[1], k);
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]) * k; return {x, z, walk: d / .55 * Math.PI, walkA: t > t0 && t < t1 ? cl(Math.min(t - t0, t1 - t) * 4) : 0}; };

// ---------- caméra
let camShake = .6;
function look(p, q, fov = 40, roll = 0) {
  const t = TT, sh = camShake * .012;
  cam.position.set(p[0] + nz(t, .6, 1) * sh, p[1] + nz(t, .7, 2) * sh, p[2] + nz(t, .5, 3) * sh);
  cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.lookAt(q[0], q[1], q[2]); cam.fov = fov; cam.updateProjectionMatrix();
}
const LV = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
let TT = 0;

// ---------- éclairages
const L_NUIT = X => ({c: [X, 0, 0], sky: '#6a7ab0', ground: '#2a2030', hemi: .7, ambI: .25, sun: '#9ab0ff', sunI: .55, dir: [-3, 7, 4], bg: '#0e1220'});
const L_INT = (X, o = {}) => Object.assign({c: [X, 0, 0], sky: '#fff2dc', ground: '#6a4a3a', hemi: .95, ambI: .35, sun: '#fff0d6', sunI: 1.5, dir: [3, 8, 6], bg: '#1a1a20'}, o);

// ---------- les plans
const SHOTS = [];
const shot = (t0, t1, f) => SHOTS.push({t0, t1, f});
const show = (...ks) => { for (const k of ['M', 'J', 'C', 'B']) cast[k].visible(ks.includes(k)); cast.dog.visible(ks.includes('dog')); };

// 0 · titre : pouponnière la nuit, le bébé dort
shot(0, 6.4, t => {
  lightRig(Object.assign(L_NUIT(0), {lamps: [{p: [-1.8, 1.3, -2.0], i: 6, c: '#ffc070', d: 6}, {p: [.2, 2.2, .6], i: 2.5, c: '#b0c0ff', d: 5}]}));
  show('B'); const k = sm(t / 6.4);
  pose(cast.B, {x: .2, y: .97, z: -.25, ry: 0, F: {open: 0, m: {smile: .3}, blush: .8}, a: [[.4, .5, 1.2], [.3, .5, 1.0]], l: [[.2, .1], [.1, .2]]});
  cast.B.root.rotation.x = -Math.PI / 2;
  SET.mobile.rotation.y = t * .35;
  look(LV([.2, 3.4, 1.2], [.2, 2.95, .45], k), [.2, .9, -.62], 38);
});
// 1 · « Mon fils m'a assassinée » : le portrait voilé, Julien de dos
shot(6.4, 10.5, t => {
  lightRig(Object.assign(L_INT(100, {sky: '#5a4a6a', ground: '#1a1012', hemi: .45, ambI: .18, sunI: .5, sun: '#c0b0ff', bg: '#100c10'}),
    {lamps: [{p: [98.9, 1.3, -1.0], i: 3, c: '#ffb060', d: 5}, {p: [101.1, 1.3, -1.0], i: 3, c: '#ffb060', d: 5}, {p: [100, 3, 1], i: 2, c: '#8070c0', d: 7}]}));
  show('J'); const turn = ease(t, 8.6, .8);
  pose(cast.J, {x: 100.55, z: .1, ry: lerp(Math.PI * 1.02, Math.PI * .2, turn), hy: lerp(0, .35, turn), hp: .05,
    a: [[.1, .08, .2], [.05, .08, .15]], F: {open: lerp(1, .62, turn), lidTilt: .35 * turn, ba: -.25 * turn, lx: -.3 * turn, m: {smile: .7 * turn, smirk: .6 * turn}}});
  const k = sm(P(t, 6.4, 4.1));
  look(LV([99.4, 1.65, 3.2], [99.6, 1.7, 2.4], k), [100.1, 1.6, -1.4], 40);
});
// 2 · maternité : Camille et le bébé ; le bébé ouvre les yeux… c'est Madeleine
shot(10.5, 14.9, t => {
  lightRig(L_INT(200, {sky: '#f4fbff', ground: '#9aa8b0', hemi: 1.0, sunI: 1.3, dir: [4, 7, 3], bg: '#cfe3e0'}));
  show('C', 'B');
  pose(cast.C, {x: 199.6, z: -2.25, y: .02, sit: 1, l: [[0, -Math.PI / 2], [0, -Math.PI / 2]], lean: .12, hp: .3, hy: .15,
    a: [[.75, .35, 1.3], [.6, .3, 1.5]], F: {open: .8 * blink(t, 2), ly: .7, lx: .1, m: {smile: .7}, blush: .7}});
  const awake = ease(t, 13.1, .5);
  pose(cast.B, {x: 199.66, y: .92, z: -1.72, ry: -.15, F: {open: lerp(0, .62, awake), lidTilt: .25 * awake, ba: -.3 * awake, lx: .3 * awake, ly: -.2,
    m: {smile: lerp(.4, .5, awake), smirk: .7 * awake}, blush: .7}, a: [[.6, .4, .6], [.5, .4, .8]], l: [[.4, .2], [.3, .3]]});
  cast.B.root.rotation.x = -.45; cast.B.root.scale.setScalar(.72);
  if (t < 12.6) look(LV([199.1, 2.05, 1.2], [199.25, 2.0, .8], P(t, 10.5, 2.1)), [199.62, 1.45, -1.95], 38);
  else { const h = headPos(cast.B); look(LV([h[0] + .25, h[1] + .7, h[2] + 1.9], [h[0] + .2, h[1] + .55, h[2] + 1.5], P(t, 12.6, 2.3)), h, 34); }
});
// 3 · le salon : Madeleine se présente face caméra
shot(14.9, 22.4, t => {
  lightRig(Object.assign(L_INT(300, {dir: [2, 8, 6]}), {lamps: [{p: [297.8, .6, -2.6], i: 3, c: '#ff9a3a', d: 5}, {p: [300, 2.8, -1], i: 2.2, c: '#ffe0a0', d: 7}]}));
  show('M');
  const sad = ease(t, 17.4, .3) * (1 - ease(t, 19.0, .4)), proud = ease(t, 20.5, .6);
  pose(cast.M, {x: 299.7, z: -1.4, ry: .05, hy: .05 * nz(t, .4), hr: .04 * nz(t, .5, 2), a: gest(t, 1, talking('N', t) ? .8 : 0),
    F: {open: blink(t, 1) * (1 - sad * .2), ba: sad * .6 - proud * .1, lx: 0, m: mouth('N', t, {smile: .45 - sad * .7 + proud * .3})}});
  const k = sm(P(t, 14.9, 7.5));
  look(LV([299.85, 1.72, 2.3], [299.8, 1.68, 1.4], k), [299.72, 1.5, -1.4], 36);
});
// 4 · la ville : hôtels, immeubles, entreprises
shot(22.4, 25.5, t => {
  lightRig({c: [400, 0, 0], sky: '#bfe0ff', ground: '#7a8a7a', hemi: 1.0, ambI: .4, sun: '#fff2d8', sunI: 1.7, dir: [4, 10, 8], bg: '#8cc8f0', fog: ['#bfe0ff', 25, 60]});
  show(); const k = sm(P(t, 22.5, 2.6)); const x = 400 + lerp(-4.6, 4.7, k);
  look([x - .6, 1.4, 7.5], [x, 4.6, -3], 44);
});
// 5 · le bureau, le jour : propriétés, comptes
shot(25.5, 34.0, t => {
  lightRig(Object.assign(L_INT(500, {dir: [5, 8, 3], sky: '#fff6e6'}), {lamps: [{p: [499.15, 1.3, -1.15], i: 1.5, c: '#ffe0a0', d: 4}]}));
  SET.win5.children[0].material = toon('#9fc8e8');
  show('M', 'dog');
  poseDog(cast.dog, {x: 502.4, z: -1.9, ry: -.6, lie: 1, t, F: {open: .3 + .7 * blink(t, 3)}});
  const point = ease(t, 27.9, .5) * (1 - ease(t, 30.4, .4));
  const A = gest(t, 2, talking('N', t) ? .7 : 0); if (point > 0) A[1] = LV(A[1], [1.5, .55, .2], point);
  pose(cast.M, {x: 500.7, z: -2.05, ry: lerp(.15, -.35, point), hy: lerp(0, .5, point) * (1 - ease(t, 29.6, .5)), a: A,
    F: {open: blink(t, 4), lx: point * .6, m: mouth('N', t, {smile: .55})}});
  if (t < 30.6) look(LV([500.4, 1.7, 1.6], [500.6, 1.65, 1.1], P(t, 25.5, 5.1)), [500.95, 1.55, -2.3], 40);
  else if (t < 32.6) look(LV([500.25, 1.75, -.3], [500.3, 1.6, -.5], P(t, 30.6, 2)), [500.3, .93, -.88], 36);
  else look([500.5, 1.65, .9], [500.72, 1.5, -2.05], 34);
});
// 6 · seule au bout de la grande table
shot(34.0, 40.5, t => {
  lightRig(Object.assign(L_INT(600, {sky: '#c8b0d8', hemi: .6, ambI: .2, sunI: .6, sun: '#d0c0ff', dir: [-2, 8, -3], bg: '#100c14'}),
    {lamps: [{p: [600, 1.7, -3.4], i: 2.5, c: '#ffb060', d: 5}, {p: [600, 1.7, -1.2], i: 2.5, c: '#ffb060', d: 5}, {p: [600, 1.7, .9], i: 3, c: '#ffb060', d: 5}]}));
  show('M');
  const tear = P(t, 38.4, 1.6);
  pose(cast.M, {x: 600, z: 2.42, ry: Math.PI, sit: 1, hp: .12 + .1 * ease(t, 36, 1), a: [[.55, .12, .9], [.55, .12, .9]],
    F: {open: blink(t, 5) * .8, ly: .5, ba: .65, m: {smile: -.45}, tear: tear > 0 && tear < 1 ? tear : 0, blush: .25}});
  if (t < 37.9) look(LV([600.75, 1.9, -4.6], [600.7, 1.85, -3.6], P(t, 34, 3.9)), [600, 1.45, 2.4], 32);
  else look(LV([600.05, 1.55, .9], [600.05, 1.5, 1.2], P(t, 37.9, 2.6)), [600, 1.42, 2.42], 34);
});
// 7 · la photo du mari
shot(40.5, 45.8, t => {
  lightRig(Object.assign(L_INT(300, {hemi: .75, ambI: .25, sunI: .9}), {lamps: [{p: [297.8, .6, -2.6], i: 2.5, c: '#ff9a3a', d: 5}, {p: [296.5, 2.2, -.3], i: 2, c: '#ffe0a0', d: 4}]}));
  show('M'); const turn = ease(t, 43.4, .9);
  pose(cast.M, {x: 296.85, z: -.15, ry: lerp(-Math.PI / 2 - .1, -.5, turn), hp: .15 * (1 - turn), hy: -.2 * turn,
    a: [[lerp(.9, .1, turn), .1, lerp(1.3, .2, turn)], [.1, .1, .2]], F: {open: blink(t, 6) * .85, ba: .55, ly: .2, lx: -.3, m: {smile: lerp(-.3, .2, turn)}, tear: P(t, 41.5, 2) * (1 - turn)}});
  if (t < 43.3) look(LV([297.45, 1.78, -1.2], [297.3, 1.74, -1.05], P(t, 40.5, 2.8)), [296.05, 1.3, -.4], 36);
  else look(LV([297.6, 1.62, 1.2], [297.5, 1.6, 1.0], P(t, 43.3, 2.5)), [296.85, 1.5, -.15], 36);
});
// 8 · Julien, le fils gâté (la carte, le vase cassé)
shot(45.8, 55.2, t => {
  lightRig(Object.assign(L_INT(300), {lamps: [{p: [297.8, .6, -2.6], i: 3, c: '#ff9a3a', d: 5}, {p: [300, 2.8, -1], i: 2.2, c: '#ffe0a0', d: 7}]}));
  show('M', 'J');
  const w = walkTo(t, 45.9, 47.6, [302.6, -2.6], [300.95, -1.3]);
  const give = ease(t, 51.0, .6), took = t > 51.9, oops = ease(t, 53.7, .25);
  card.visible = t > 50.6 && !took;
  pose(cast.M, {x: 299.7, z: -1.25, ry: .85, hy: .1, a: [[.1, .1, .2], [lerp(.05, 1.2, give), .1, lerp(.15, .5, give)]],
    F: {open: blink(t, 7), lx: .4, m: {smile: .6 - oops * .3}, ba: oops * .5, blush: .5}});
  const grab = ease(t, 51.6, .3);
  pose(cast.J, {x: w.x, z: w.z, walk: w.walk, walkA: w.walkA, ry: -.9 + oops * .9, lean: -oops * .1,
    a: t > 53.7 ? [[.6 * oops, .9 * oops, 1.4], [.6 * oops, .9 * oops, 1.4]] : [[.1, .1, .2], [lerp(.05, 1.1, grab) * (t < 52.6 ? 1 : 1 - ease(t, 52.6, .5)), .1, .4]],
    hy: oops * -.4, F: {open: blink(t, 8) * (1 - oops * .2), lx: -.4 + oops * .4, m: {smile: .8 - oops * .5, o: oops * .3, v: 'O'}, ba: oops * .5, blush: .4}});
  // le vase tombe
  const fall = P(t, 53.8, .35); SET.vase.visible = fall < 1; SET.vase.rotation.z = -fall * 1.5; SET.vase.position.y = .78 - fall * fall * .6; SET.vase.position.x = 300.9 + fall * .2;
  SET.shards.forEach(s => s.visible = fall >= 1);
  if (t < 48.0) look(LV([301.6, 1.7, 2.2], [301.3, 1.68, 1.7], P(t, 45.8, 2.2)), [301.2, 1.55, -1.2], 38);
  else if (t < 50.95) look([300.3, 1.75, 1.8], [300.3, 1.5, -1.3], 38);
  else if (t < 53.6) look(LV([300.9, 1.6, 1.1], [300.85, 1.55, .85], P(t, 51, 2.6)), [300.3, 1.2, -1.3], 34);
  else look([300.4, 1.7, 2.4], [300.6, 1.0, -1.5], 40);
  if (t < 45.8 + .01) { SET.vase.visible = true; }
});
// 9 · gros plan : « cet amour… ma plus grande faiblesse »
shot(55.2, 59.9, t => {
  lightRig(Object.assign(L_INT(300, {hemi: .7, ambI: .25, sunI: .8}), {lamps: [{p: [297.8, .6, -2.6], i: 3, c: '#ff9a3a', d: 5}]}));
  show('M'); SET.vase.visible = false; SET.shards.forEach(s => s.visible = true); card.visible = false;
  pose(cast.M, {x: 299.7, z: -1.25, ry: .2, hp: .05 + .12 * ease(t, 57.5, 1), a: gest(t, 3, talking('N', t) ? .5 : 0),
    F: {open: blink(t, 9) * .9, ba: .55, ly: ease(t, 57.5, 1) * .5, m: mouth('N', t, {smile: -.2})}});
  look(LV([300.0, 1.7, .75], [299.95, 1.68, .4], sm(P(t, 55.2, 4.7))), [299.75, 1.55, -1.25], 32);
});
// 10 · le soir, Julien arrive dans le bureau
const NIGHT5 = () => { lightRig(Object.assign(L_INT(500, {sky: '#8a90c0', ground: '#3a2a22', hemi: .55, ambI: .2, sun: '#a0b0ff', sunI: .5, dir: [5, 7, 2], bg: '#0e1018'}),
  {lamps: [{p: [499.15, 1.35, -1.15], i: 3.2, c: '#ffcf80', d: 6}, {p: [500.5, 2.8, .5], i: 1.2, c: '#ffd8a0', d: 7}, {p: [502.5, 1.8, -.6], i: 1.0, c: '#7a8ad0', d: 5}]}));
  SET.win5.children[0].material = glow('#1a2240'); };
const JSIT = {x: 500.1, z: .38, ry: Math.PI, sit: 1}, MSIT = {x: 500, z: -1.72, ry: 0, sit: 1};
shot(59.9, 64.6, t => {
  NIGHT5(); show('M', 'J', 'dog'); poseDog(cast.dog, {x: 502.4, z: -1.9, ry: -.9, lie: 1, t, F: {open: 0}});
  SET.door5b.rotation.y = -ease(t, 60.2, .6) * 1.3 + ease(t, 62.0, .6) * 1.3;
  const w = walkTo(t, 60.6, 62.8, [496.9, .6], [500.1, .95]);
  const sit = ease(t, 63.0, .6);
  if (t < 62.8) pose(cast.J, {x: w.x, z: w.z, walk: w.walk, walkA: w.walkA, ry: Math.atan2(500.1 - 496.9, .95 - .6) * (1 - P(t, 62.2, .6)) + Math.PI * P(t, 62.2, .6),
    F: {open: blink(t, 10), m: {smile: .3}}});
  else pose(cast.J, {x: 500.1, z: lerp(.95, .38, sit), ry: Math.PI, sit, F: {open: blink(t, 10), m: {smile: .25}}});
  pose(cast.M, Object.assign({}, MSIT, {a: [[.55, .15, .9], [.55, .15, .9]], hy: -.4 * (1 - ease(t, 62.5, 1)), F: {open: blink(t, 11), m: {smile: .3}, lx: -.4 * (1 - ease(t, 62.5, 1))}}));
  look(LV([502.6, 2.1, 2.4], [502.3, 2.0, 2.1], P(t, 59.9, 4.7)), [499.6, 1.1, -.7], 42);
});
// 11 · le dialogue (champ / contrechamp)
const EXP = [  // [t, qui, expression]
  [64.6, 'M', {ba: .1, m: {smile: .15}}], [68.5, 'J', {ba: .3, m: {smile: .2}}], [70.9, 'M', {ba: .05, m: {smile: 0}}],
  [76.9, 'J', {ba: .6, shock: .3, m: {smile: -.1}}], [78.1, 'J', {ba: -.3, lidTilt: .2, m: {smile: -.4}}], [79.4, 'M', {ba: .35, m: {smile: .2}}],
  [84.4, 'J', {ba: -.6, lidTilt: .4, open: .8, m: {smile: -.6}}], [88.3, 'M', {ba: .5, m: {smile: -.2}}],
  [92.7, 'J', {ba: -.2, lidTilt: .45, open: .6, m: {smile: .3, smirk: .7}}], [95.8, 'J', {ba: -.45, lidTilt: .5, open: .55, m: {smile: .1, smirk: .5}}]];
function expr(who, t) { let e = {}; for (const [tt, w, x] of EXP) if (w === who && tt <= t) e = x; return e; }
const reactM = t => t > 84.4 && t < 88.3 ? {ba: .6, shock: .15, m: {smile: -.3}} : t > 92.7 ? {ba: .7, shock: .25, m: {smile: -.35}} : null;
const reactJ = t => t > 70.9 && t < 76.9 ? {ba: .2, lx: 0, m: {smile: .1}} : t > 79.4 && t < 84.4 ? {ba: -.3, lidTilt: .25, m: {smile: -.4}} : t > 88.3 && t < 92.7 ? {ba: -.4, lidTilt: .35, open: .75, m: {smile: -.5}} : null;
shot(64.6, 98.7, t => {
  NIGHT5(); show('M', 'J', 'dog'); poseDog(cast.dog, {x: 502.4, z: -1.9, ry: -.9, lie: 1, t, hy: .3 * nz(t, .2), F: {open: t > 84 ? .8 : .3 * blink(t, 3)}});
  const l = lineAt(t), who = l ? l.who : (t < 80 ? 'M' : 'J');
  const eM = Object.assign({}, expr('M', t), reactM(t) && !talking('M', t) ? reactM(t) : {});
  const eJ = Object.assign({}, expr('J', t), reactJ(t) && !talking('J', t) ? reactJ(t) : {});
  pose(cast.M, Object.assign({}, MSIT, {a: talking('M', t) ? gest(t, 5, .6, .5) : [[.55, .15, .9], [.55, .15, .9]], hy: .05 * nz(t, .3), hr: .04 * nz(t, .4, 1),
    F: Object.assign({}, eM, {open: (eM.open ?? 1) * blink(t, 12), m: mouth('M', t, eM.m || {})})}));
  const angry = t > 84.4 && t < 88.4 ? 1 : 0;
  pose(cast.J, Object.assign({}, JSIT, {lean: angry * .15, a: talking('J', t) ? gest(t, 6, .8 + angry * .4, .45) : [[.5, .2, .9], [.5, .2, .9]], hy: .06 * nz(t, .35, 2),
    F: Object.assign({}, eJ, {open: (eJ.open ?? 1) * blink(t, 13), m: mouth('J', t, eJ.m || {})})}));
  // plans (cadrés sur la position réelle des têtes)
  const close = (t > 82.3 && t < 84.4) || (t > 90 && t < 92.6) || (t > 95.8);
  const hm = headPos(cast.M), hj = headPos(cast.J);
  if (who === 'M') { if (close) look([500.55, hm[1] + .05, hm[2] + 1.75], [hm[0], hm[1] - .08, hm[2]], 44); else look([501.25, hm[1] + .28, .1], [hm[0], hm[1] - .25, hm[2]], 58); }
  else { if (close || (t > 84.4 && t < 88.4)) look([499.5, hj[1] + .05, hj[2] - 1.75], [hj[0], hj[1] - .08, hj[2]], 44); else look([498.85, hj[1] + .28, -1.5], [hj[0], hj[1] - .25, hj[2]], 58); }
});
// 12 · Julien se lève et claque la porte
shot(98.7, 102.7, t => {
  NIGHT5(); show('M', 'J', 'dog');
  poseDog(cast.dog, {x: 502.4, z: -1.9, ry: -.9, lie: 1 - ease(t, 101.4, .3), t, earUp: ease(t, 101.4, .2), hy: -.6 * ease(t, 101.4, .3), F: {open: 1, shock: ease(t, 101.4, .2) * .3}});
  const up = ease(t, 98.75, .35), w = walkTo(t, 99.3, 101.1, [500.1, .7], [496.9, .6]);
  if (t < 99.3) pose(cast.J, {x: 500.1, z: lerp(.38, .7, up), ry: Math.PI, sit: 1 - up, F: {ba: -.6, lidTilt: .5, open: .6, m: {smile: -.5}}});
  else pose(cast.J, {x: w.x, z: w.z, walk: w.walk, walkA: w.walkA, ry: -Math.PI / 2 - .1, a: [[.1, .12, .3], [.1, .12, .3]], F: {ba: -.6, lidTilt: .5, open: .6, m: {smile: -.5}}});
  cast.J.visible(t < 101.15);
  SET.door5b.rotation.y = -ease(t, 100.4, .4) * 1.3 + ease(t, 101.1, .18) * 1.3;
  pose(cast.M, Object.assign({}, MSIT, {a: [[.55, .15, .9], [.55, .15, .9]], hy: -.7 * ease(t, 99.2, 1.2), hp: -.05,
    F: {ba: .7, shock: t > 101.3 && t < 101.9 ? .5 : .15, lx: -.6 * ease(t, 99.2, 1.2), open: t > 101.3 && t < 101.5 ? .3 : 1, m: {smile: -.3, o: t > 101.3 && t < 101.9 ? .4 : 0, v: 'O'}}}));
  look([502.9, 2.0, 2.6], [499.0, 1.1, -.3], 46);
});
// 13 · seule dans le bureau, le chien la console
shot(102.7, 112.7, t => {
  NIGHT5(); show('M', 'dog'); SET.door5b.rotation.y = 0;
  const w = {x: lerp(502.4, 501.5, sm(P(t, 104.6, 2.4))), z: lerp(-1.9, -1.55, sm(P(t, 104.6, 2.4)))};
  poseDog(cast.dog, {x: w.x, z: w.z, ry: t < 107 ? -2.1 : -1.9, walk: t * 3, walkA: t > 104.6 && t < 107 ? 1 : 0, lie: 0, t, wag: t > 107.5, hp: t > 107 ? -.4 : 0, hy: t > 107 ? .3 : 0, F: {open: blink(t, 14), ba: .4, ly: -.4}});
  const pet = ease(t, 108.6, .8);
  pose(cast.M, Object.assign({}, MSIT, {ry: lerp(0, .5, ease(t, 107.4, 1)), hp: .1 + .25 * pet, hy: .25 * pet, a: [[.55, .15, .9], [lerp(.55, .6, pet), lerp(.15, .55, pet), lerp(.9, .2, pet)]],
    F: {open: blink(t, 15) * .85, ba: .55, ly: .3 + .4 * pet, lx: .5 * pet, m: {smile: -.2 + .5 * pet}}}));
  if (t < 107.2) look(LV([500.2, 1.62, .1], [500.15, 1.6, -.2], P(t, 102.7, 4.5)), [500, 1.45, -1.72], 34);
  else look(LV([502.4, 1.45, .6], [502.2, 1.4, .35], P(t, 107.2, 5.5)), [500.95, .95, -1.6], 50);
});
// 14 · le couloir, la nuit ; une porte entrouverte
const CORR = () => lightRig({c: [700, 0, -4], sky: '#5a6aa0', ground: '#201820', hemi: .55, ambI: .15, sun: '#8090d0', sunI: .35, dir: [-2, 8, 2], bg: '#08080e',
  lamps: [{p: [700.9, 2.15, -2], i: 1.6, c: '#ffcf8a', d: 4}, {p: [703, 1.5, -6.5], i: 7, c: '#ffc070', d: 7}, {p: [699.1, 2.15, -5], i: 1.2, c: '#ffcf8a', d: 4}]});
const MNIGHT = {top: '#7a1f35'};
shot(112.7, 122.9, t => {
  CORR(); show('M'); SET.door7.rotation.y = .5;
  const w = walkTo(t, 112.9, 119.4, [700, 1.4], [700.15, -5.6]);
  const turn = ease(t, 119.5, .6);
  pose(cast.M, {x: w.x, z: w.z, walk: w.walk, walkA: w.walkA * .8, ry: lerp(Math.PI, Math.PI - .2, turn), hy: -.9 * turn, a: [[.1, .1, .3], [.1, .1, .3]],
    F: {open: blink(t, 16) * (1 - .1 * turn), ba: .2 + .4 * turn, lx: .8 * turn, m: {smile: 0}}});
  if (t < 116.5) { const h = headPos(cast.M); look([700.25, 1.8, h[2] - 2.7], [h[0], h[1] - .2, h[2]], 50); }
  else if (t < 121.2) look([700.75, 1.75, w.z + 2.4], [700.45, 1.2, w.z - 1.4], 52);
  else look(LV([700.4, 1.5, -5.0], [700.6, 1.45, -5.4], P(t, 121.2, 1.7)), [701.2, 1.2, -6.5], 40);
});
// 15 · par l'entrebâillement : Julien au téléphone
shot(122.9, 129.5, t => {
  lightRig({c: [703.8, 0, -6.5], sky: '#a08060', ground: '#201410', hemi: .4, ambI: .12, sun: '#ffd0a0', sunI: .4, dir: [-3, 6, 2], bg: '#08080e',
    lamps: [{p: [703.7, 1.2, -8.4], i: 6, c: '#ffb860', d: 6}, {p: [702.3, 1.6, -5.5], i: 1.2, c: '#6070c0', d: 5}]});
  show('J'); phone.visible = true; card.visible = false;
  const e = t > 126.9 ? {ba: -.5, lidTilt: .55, open: .55, m: {smile: .35, smirk: .8}} : {ba: -.3, lidTilt: .3, open: .75, m: {smile: .1, smirk: .3}};
  pose(cast.J, {x: 703.5, z: -7.6, ry: -.5 + .1 * nz(t, .3), hp: .08, hy: .15 * nz(t, .25), a: [[.3, .25, .3], [.35, 1.05, 2.35, 0]],
    F: Object.assign({}, e, {open: e.open * blink(t, 17), m: mouth('P', t, e.m)})});
  if (t < 126.9) look(LV([701.0, 1.62, -6.3], [701.3, 1.6, -6.4], P(t, 122.9, 4)), [703.5, 1.5, -7.6], 38);
  else look(LV([701.9, 1.65, -6.5], [702.1, 1.64, -6.65], P(t, 126.9, 2.6)), headPos(cast.J, -.05), 34);
  camShake = .9;
});
// 16 · Madeleine, sous le choc
shot(129.5, DUR, t => {
  CORR(); show('M'); camShake = .6; SET.door7.rotation.y = .35;
  const hand = ease(t, 129.7, .4);
  pose(cast.M, {x: 700.15, z: -5.6, ry: Math.PI - .25, hy: -.3 + .3 * ease(t, 131.6, .8), a: [[.1, .1, .3], [lerp(.1, 1.0, hand), lerp(.1, .3, hand), lerp(.3, 2.3, hand), .2]],
    F: {open: blink(t, 18, 4.5), shock: .55, ba: .8, lx: t > 131.6 && t < 133.2 ? -.7 : .3, m: {o: .6, v: 'O'}, blush: .2}});
  const k = sm(P(t, 133.2, 8.5));
  const h = headPos(cast.M), ry = Math.PI - .25, fx = Math.sin(ry), fz = Math.cos(ry);
  const d = t < 131.6 ? 2.7 : lerp(2.3, 1.55, k);
  look([h[0] + fx * d, h[1] + .05, h[2] + fz * d], [h[0], h[1] - (t < 131.6 ? .3 : .08), h[2]], t < 131.6 ? 48 : lerp(42, 36, k));
});

// ---------- sous-titres (morceaux de 1 à 3 mots, comme la vidéo de référence)
const CHUNKS = [];
{ let cur = null;
  D.words.forEach((w, i) => { const L = LINES[w.l]; if (L.who === 'T') return;
    if (!cur || cur.l !== w.l || cur.ws.length >= 3 || (cur.ws.join(' ') + ' ' + w.w).length > 20) { cur = {l: w.l, ws: [], s: w.s}; CHUNKS.push(cur); }
    cur.ws.push(w.w); cur.e = w.e; });
  CHUNKS.forEach((c, i) => { const n = CHUNKS[i + 1]; c.e2 = n && n.l === c.l ? n.s : Math.min(c.e + .35, n ? n.s : 1e9); }); }
const SUB = document.getElementById('sub'), TITLE = document.getElementById('title'), FADE = document.getElementById('fade');
function ui(t) {
  const c = CHUNKS.find(c => t >= c.s - .02 && t < c.e2);
  const txt = c ? c.ws.join(' ') : ''; if (SUB.textContent !== txt) SUB.textContent = txt;
  SUB.style.transform = `translate(-50%,0) scale(${c ? 1 + .08 * Math.max(0, 1 - (t - c.s) / .12) : 1})`;
  TITLE.style.opacity = t < 6.6 ? Math.min(1, t / .4) * (1 - P(t, 6.0, .5)) : 0;
  document.getElementById('t1').style.opacity = P(t, .05, .4);
  document.getElementById('t2').style.opacity = P(t, 3.0, .4);
  const fin = document.getElementById('fin'); fin.style.opacity = P(t, 141.9, .6);
  let f = 0;
  for (const s of SHOTS) if (s.t0 > 0) { const d = Math.abs(t - s.t0); if ([6.4, 34.0, 59.9, 112.7].includes(s.t0)) f = Math.max(f, 1 - d / .25); }
  f = Math.max(f, P(t, 141.3, .6));
  FADE.style.opacity = cl(f);
}

// ---------- rendu d'une image
function render(t) {
  TT = t; camShake = .6;
  const s = SHOTS.find(s => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];
  for (const k of ['M', 'J', 'C', 'B']) { cast[k].root.rotation.x = 0; cast[k].root.scale.setScalar(1); }
  phone.visible = false; card.visible = false;
  SET.vase.visible = true; SET.vase.rotation.z = 0; SET.vase.position.set(300.9, .78, -1.9); SET.shards.forEach(x => x.visible = false);
  SET.door5b.rotation.y = 0; SET.door7.rotation.y = 0;
  s.f(t);
  for (const k of ['M', 'J', 'C', 'B']) if (cast[k].root.visible) drawHead(cast[k]);
  if (cast.dog.root.visible) drawDog(cast.dog);
  ui(t);
  R.render(scene, cam);
}
window.__render = render; window.__DUR = DUR;
document.fonts.ready.then(() => { render(0); window.__ready = true;
  if (!location.hash.includes('render')) { const t0 = performance.now(), a = document.querySelector('audio');
    const loop = () => { render(a && !a.paused ? a.currentTime : ((performance.now() - t0) / 1000) % DUR); requestAnimationFrame(loop); }; loop(); } });
