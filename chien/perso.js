// Personnages « cartoon » : grosse tête ronde, visage dessiné (yeux, sourcils, bouche
// synchronisée sur la voix, joues roses, larmes), corps simple articulé, contour noir.

// ---------- visage (dessiné sur un canevas, en radians de la sphère : s = pixels par radian)
const INK = '#141012';
function drawFace(g, cx, cy, s, F, S) {
  const L = Math.max(2, s * .026);
  g.lineCap = 'round'; g.lineJoin = 'round';
  const ex = S.eyeSep * s, ey = cy - S.eyeY * s, er = S.eyeR * s;
  // joues
  if ((F.blush ?? S.blush ?? .5) > 0) {
    g.fillStyle = `rgba(240,120,130,${.45 * (F.blush ?? S.blush ?? .5)})`;
    for (const k of [-1, 1]) { g.beginPath(); g.ellipse(cx + k * (ex + er * .55), ey + er * 1.45, er * .62, er * .36, 0, 0, 7); g.fill(); }
  }
  if (S.freckles) { g.fillStyle = 'rgba(150,90,60,.5)'; for (const k of [-1, 1]) for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(cx + k * (ex + er * (.1 + i * .25)), ey + er * (1.25 + (i % 2) * .2), s * .008, 0, 7); g.fill(); } }
  if (S.stubble) { g.fillStyle = 'rgba(60,40,30,.28)'; let r = 11;
    for (let i = 0; i < 70; i++) { r = (r * 9301 + 49297) % 233280; const a = r / 233280; r = (r * 9301 + 49297) % 233280; const b = r / 233280;
      const x = cx + (a - .5) * s * .62, y = cy + S.mouthY * s + (b - .2) * s * .26; if (Math.abs(x - cx) < s * (.33 - (b) * .1)) { g.beginPath(); g.arc(x, y, s * .006, 0, 7); g.fill(); } } }
  // rides
  if (S.wrinkles) { g.strokeStyle = 'rgba(120,70,60,.55)'; g.lineWidth = L * .5;
    for (const k of [-1, 1]) { for (let i = 0; i < 2; i++) { g.beginPath(); g.moveTo(cx + k * (ex + er * 1.15), ey + er * (.1 + i * .3)); g.lineTo(cx + k * (ex + er * 1.45), ey + er * (.0 + i * .45)); g.stroke(); }
      g.beginPath(); g.arc(cx + k * ex, ey + er * 1.05, er * .55, .25 * Math.PI, .75 * Math.PI); g.stroke(); }
    g.beginPath(); g.arc(cx - s * .17, cy + S.mouthY * s - s * .03, s * .07, .6 * Math.PI, 1.05 * Math.PI); g.stroke();
    g.beginPath(); g.arc(cx + s * .17, cy + S.mouthY * s - s * .03, s * .07, -.05 * Math.PI, .4 * Math.PI); g.stroke(); }
  // yeux
  const open = cl(F.open ?? 1), shock = F.shock || 0;
  for (const k of [-1, 1]) {
    const x = cx + k * ex, y = ey;
    if (F.happy > .5) { g.strokeStyle = INK; g.lineWidth = L * 1.4; g.beginPath(); g.arc(x, y + er * .3, er * .7, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke(); continue; }
    if (open < .12) { g.strokeStyle = INK; g.lineWidth = L * 1.3; g.beginPath(); g.arc(x, y - er * .25, er * .75, .2 * Math.PI, .8 * Math.PI); g.stroke();
      if (S.lashes) for (let i = 0; i < 3; i++) { const a = (.25 + i * .1) * Math.PI * (k > 0 ? 1 : 1); g.beginPath(); const px = x + k * Math.cos(a) * er * .75, py = y - er * .25 + Math.sin(a) * er * .75; g.moveTo(px, py); g.lineTo(px + k * er * .15, py + er * .2); g.stroke(); }
      continue; }
    const rx = er * .86, ry = er;
    g.save(); g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fillStyle = '#fff'; g.fill(); g.clip();
    // pupille
    const pr = er * (.56 - shock * .26) * (S.pupil || 1);
    const px = x + (F.lx || 0) * er * .32, py = y + (F.ly || 0) * er * .3 + er * .05;
    if (S.iris) { g.fillStyle = S.iris; g.beginPath(); g.arc(px, py, pr * 1.18, 0, 7); g.fill(); }
    g.fillStyle = INK; g.beginPath(); g.arc(px, py, pr, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(px + pr * .38, py - pr * .42, pr * .36, 0, 7); g.fill();
    g.beginPath(); g.arc(px - pr * .35, py + pr * .38, pr * .15, 0, 7); g.fill();
    // paupière supérieure (fatigue, colère, soupçon)
    const lid = y - ry + (1 - open) * 2 * ry, tilt = (F.lidTilt || 0) * k;    // tilt>0 : coin intérieur plus bas (colère)
    g.fillStyle = S.skin; g.beginPath(); g.moveTo(x - rx * 1.2, y - ry * 1.3); g.lineTo(x + rx * 1.2, y - ry * 1.3);
    g.lineTo(x + rx * 1.2, lid + tilt * ry * .5 * -1); g.lineTo(x - rx * 1.2, lid + tilt * ry * .5); g.closePath(); g.fill();
    if (F.lower) { g.beginPath(); g.moveTo(x - rx * 1.2, y + ry * 1.3); g.lineTo(x + rx * 1.2, y + ry * 1.3); g.lineTo(x + rx * 1.2, y + ry * (1 - F.lower * 1.2)); g.lineTo(x - rx * 1.2, y + ry * (1 - F.lower * 1.2)); g.fill(); }
    g.restore();
    g.strokeStyle = INK; g.lineWidth = L; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.stroke();
    if (open < .97) { g.lineWidth = L * 1.25; g.beginPath(); g.moveTo(x - rx * .98, lid + tilt * ry * .5); g.lineTo(x + rx * .98, lid - tilt * ry * .5); g.stroke(); }
    if (S.lashes) { g.lineWidth = L * .9; const ox = x + k * rx * .9, oy = y - ry * .35; g.beginPath(); g.moveTo(ox, oy); g.lineTo(ox + k * er * .28, oy - er * .22); g.stroke();
      g.beginPath(); g.moveTo(ox - k * er * .12, oy - er * .3); g.lineTo(ox + k * er * .1, oy - er * .55); g.stroke(); }
    // larmes
    if ((F.tear || 0) > 0) { const tk = F.tear, tx = x + k * rx * .3, ty = y + ry * .9 + tk * er * .9;
      g.fillStyle = 'rgba(110,180,240,.95)'; g.strokeStyle = '#2a5a8a'; g.lineWidth = L * .6;
      g.beginPath(); g.moveTo(tx, ty - er * .38); g.quadraticCurveTo(tx + er * .26, ty, tx, ty + er * .2); g.quadraticCurveTo(tx - er * .26, ty, tx, ty - er * .38); g.fill(); g.stroke(); }
    if (S.glasses) { g.strokeStyle = S.glasses; g.lineWidth = L * .8; g.beginPath(); g.arc(x, y, er * 1.32, 0, 7); g.stroke();
      if (k < 0) { g.beginPath(); g.moveTo(x + er * 1.32, y - er * .1); g.quadraticCurveTo(cx, y - er * .4, cx + ex - er * 1.32, y - er * .1); g.stroke(); }
      g.beginPath(); g.moveTo(x + k * er * 1.32, y - er * .1); g.lineTo(x + k * er * 2.1, y - er * .3); g.stroke(); }
  }
  // sourcils
  const bh = F.bh || 0, ba = F.ba || 0;   // ba>0 : coin intérieur levé (triste/inquiet), ba<0 : froncé
  g.strokeStyle = S.brow || INK; g.lineWidth = L * (S.browW || 1.6);
  for (const k of [-1, 1]) { const x = cx + k * ex, y = ey - er * (1.45 + bh * .5) - (S.glasses ? er * .15 : 0);
    g.beginPath(); g.moveTo(x - k * er * .65, y - ba * er * .45); g.quadraticCurveTo(x, y - er * .18, x + k * er * .7, y + ba * er * .25 + er * .05); g.stroke(); }
  // nez
  if (S.nose) { g.strokeStyle = 'rgba(120,60,50,.7)'; g.lineWidth = L * .8; g.beginPath(); g.arc(cx, cy + S.noseY * s, s * .035, .15 * Math.PI, .85 * Math.PI); g.stroke(); }
  // bouche
  const my = cy + S.mouthY * s, M = F.m || {}, o = cl(M.o || 0), v = M.v || 'R', smile = M.smile || 0, sk = M.smirk || 0, mw = (S.mouthW || 1) * (M.w || 1);
  g.strokeStyle = INK; g.lineWidth = L * 1.05;
  if (o < .07 || v === 'M' || v === 'R') {
    const w = s * .13 * mw, yl = my - sk * s * .03, yr = my + sk * s * .03 * -1;
    g.beginPath(); g.moveTo(cx - w, yl - smile * s * .035); g.quadraticCurveTo(cx, my + smile * s * .07, cx + w, yr - smile * s * .035 - sk * s * .05); g.stroke();
    if (S.lip) { g.strokeStyle = S.lip; g.lineWidth = L * .7; g.beginPath(); g.moveTo(cx - w * .7, my + smile * s * .02 + s * .018); g.quadraticCurveTo(cx, my + smile * s * .06 + s * .03, cx + w * .7, my + smile * s * .02 + s * .018 - sk * s * .03); g.stroke(); }
    if (M.wobble) { g.strokeStyle = INK; g.lineWidth = L; g.beginPath(); for (let i = 0; i <= 8; i++) { const xx = cx - s * .12 + i * s * .03, yy = my + (i % 2 ? -1 : 1) * s * .018; i ? g.lineTo(xx, yy) : g.moveTo(xx, yy); } g.stroke(); }
    return;
  }
  const sh = {A: [.15, .17], O: [.09, .15], E: [.17, .085], C: [.13, .09], F: [.14, .05]}[v] || [.13, .1];
  const w = s * sh[0] * mw * (1 + smile * .15), h = s * sh[1] * (.35 + o * .75);
  g.save(); g.translate(cx, my + h * .25);
  g.beginPath();
  g.moveTo(-w, -smile * s * .03); g.bezierCurveTo(-w * .6, -h * .55, w * .6, -h * .55, w, -smile * s * .03 - sk * s * .04);
  g.bezierCurveTo(w * .7, h * (1.05 + smile * .2), -w * .7, h * (1.05 + smile * .2), -w, -smile * s * .03); g.closePath();
  g.fillStyle = '#5c1a22'; g.fill(); g.save(); g.clip();
  g.fillStyle = '#e87882'; g.beginPath(); g.ellipse(0, h * .85, w * .65, h * .45, 0, 0, 7); g.fill();
  if (v === 'E' || v === 'A' || v === 'F' || v === 'C') { g.fillStyle = '#fff'; g.fillRect(-w, -h, w * 2, h * .62 + (v === 'F' ? h * .2 : 0)); }
  g.restore(); g.stroke();
  if (S.lip) { g.strokeStyle = S.lip; g.lineWidth = L * .9; g.stroke(); }
  g.restore();
}

// ---------- tête + corps
const FACE_W = 1024, FACE_H = 512, FS = FACE_W / (2 * Math.PI);
function makePerson(C) {
  const p = {C, F: {}, st: {}};
  const root = new THREE.Group(), hip = new THREE.Group(), torso = new THREE.Group(), neck = new THREE.Group(), head = new THREE.Group();
  root.add(hip); hip.add(torso); torso.add(neck); neck.add(head); scene.add(root);
  Object.assign(p, {root, hip, torso, neck, head});
  const S = C.face; S.skin = C.skin;
  // visage
  const cv = document.createElement('canvas'); cv.width = FACE_W; cv.height = FACE_H; p.cv = cv; p.g = cv.getContext('2d');
  p.tex = new THREE.CanvasTexture(cv); p.tex.colorSpace = THREE.SRGBColorSpace; p.tex.anisotropy = 4;
  const hr = C.headR; neck.position.y = C.torsoL + hr * .78;
  const hm = mesh(new THREE.SphereGeometry(hr, 48, 32), new THREE.MeshToonMaterial({map: p.tex, gradientMap: gradFace}));
  hm.scale.set(1, C.headSY || .96, C.headSZ || .97); head.add(hm); p.headMesh = hm;
  for (const k of [-1, 1]) { const e = sph(hr * .16, C.skin, k * hr * .97, -hr * .05, 0, {p: head}); e.scale.set(.55, 1, .8); }
  hair(p, C, hr);
  // tronc
  const tr = C.torsoR, top = toon(C.top);
  const body = caps(tr, Math.max(.01, C.torsoL - tr * 1.2), top); body.position.y = C.torsoL / 2; body.scale.set(1.05, 1, C.torsoZ || .82); torso.add(body);
  if (C.collar) { const c = cyl(tr * .55, tr * .62, .06, C.collar, 0, C.torsoL - .02, 0, {p: torso}); }
  if (C.tie) { box(.07, C.torsoL * .55, .03, C.tie, 0, C.torsoL * .62, tr * (C.torsoZ || .82) * 1.02, {p: torso, thin: true});
    const sh = box(tr * .7, .12, .04, '#f4f1ea', 0, C.torsoL - .08, tr * (C.torsoZ || .82) * .92, {p: torso, thin: true}); sh.rotation.x = -.3; }
  if (C.buttons) for (let i = 0; i < 3; i++) sph(.025, C.buttons, 0, C.torsoL * (.25 + i * .2), tr * (C.torsoZ || .82) * 1.0, {p: torso, seg: 10, thin: true});
  if (C.pearls) for (let i = 0; i < 16; i++) { const a = -Math.PI * .1 + i / 15 * Math.PI * 1.2 - Math.PI * .5 + Math.PI * .5;
    const ang = Math.PI * (.15 + .7 * i / 15); sph(.018, '#f6f2ea', Math.cos(ang) * tr * .5, C.torsoL - .02 - Math.sin(ang) * .07, tr * (C.torsoZ || .82) * .72 + Math.sin(ang) * .05, {p: torso, seg: 10, thin: true}); }
  if (C.shawl) { const s = caps(tr * 1.08, .1, C.shawl); s.position.y = C.torsoL - .1; s.scale.set(1.15, .7, (C.torsoZ || .82) * 1.15); torso.add(s); }
  if (C.skirt) { const sk = new THREE.Group(); hip.add(sk); p.skirt = sk;
    const m = mesh(new THREE.CylinderGeometry(tr * .95, C.skirt[1], C.skirt[0], 28, 1, true), toon(C.bottom, {side: THREE.DoubleSide})); m.position.y = -C.skirt[0] / 2 + .06; sk.add(m); }
  // bras
  p.sh = []; p.el = [];
  for (const k of [1, -1]) {
    const s = new THREE.Group(); s.position.set(k * (tr * 1.02), C.torsoL - .1, 0); torso.add(s);
    const ua = caps(C.armR, C.armL * .5, C.sleeve || C.top); ua.position.y = -C.armL * .28; s.add(ua);
    const e = new THREE.Group(); e.position.y = -C.armL * .55; s.add(e);
    const fa = caps(C.armR * .92, C.armL * .4, C.sleeve || C.top); fa.position.y = -C.armL * .22; e.add(fa);
    const hd = sph(C.armR * 1.25, C.skin, 0, -C.armL * .5, 0, {p: e}); hd.scale.set(.9, 1.05, .8);
    p.sh.push(s); p.el.push(e);
  }
  // jambes
  p.th = []; p.kn = [];
  const legL = C.legL; hip.position.y = legL;
  for (const k of [1, -1]) {
    const h = new THREE.Group(); h.position.set(k * tr * .48, 0, 0); hip.add(h);
    const t = caps(C.legR, legL * .4, C.bottom); t.position.y = -legL * .25; h.add(t);
    const kn = new THREE.Group(); kn.position.y = -legL * .5; h.add(kn);
    const s = caps(C.legR * .9, legL * .35, C.legCol || C.bottom); s.position.y = -legL * .22; kn.add(s);
    const sh = sph(C.legR * 1.3, C.shoes, 0, -legL * .47, C.legR * .5, {p: kn}); sh.scale.set(1, .62, 1.55);
    p.th.push(h); p.kn.push(kn);
  }
  const pel = caps(tr * .95, .05, C.bottom); pel.position.y = .02; pel.scale.set(1.08, .9, (C.torsoZ || .82)); hip.add(pel);
  if (C.extra) C.extra(p);
  p.visible = v => { root.visible = v; };
  return p;
}
function hair(p, C, hr) {
  const hc = toon(C.hair), h = p.head;
  const cap = sph(hr * 1.045, hc, 0, hr * (C.hairUp ?? .12), -hr * (C.hairBack ?? .1), {p: h}); cap.scale.set(1.02, .97, 1);
  if (C.hairStyle === 'bun') { sph(hr * .36, hc, 0, hr * .78, -hr * .55, {p: h}); const b = sph(hr * .3, hc, 0, hr * .55, -hr * .82, {p: h});
    for (const k of [-1, 1]) { const s = sph(hr * .3, hc, k * hr * .72, hr * .2, -hr * .2, {p: h}); s.scale.set(.6, 1, 1); } }
  if (C.hairStyle === 'short') { for (const [x, y, z, r] of [[-.45, .62, .32, .3], [-.1, .78, .3, .28], [.3, .74, .28, .26], [.62, .45, .12, .22], [-.72, .35, .1, .2]])
      sph(hr * r, hc, x * hr, y * hr, z * hr, {p: h}); }
  if (C.hairStyle === 'pony') { for (const [x, y, z, r] of [[-.5, .62, .3, .3], [.05, .8, .3, .28], [.5, .6, .28, .27]]) sph(hr * r, hc, x * hr, y * hr, z * hr, {p: h});
    const t = caps(hr * .22, hr * .9, hc); t.position.set(0, -hr * .05, -hr * 1.05); t.rotation.x = .35; h.add(t);
    for (const k of [-1, 1]) { const s = sph(hr * .32, hc, k * hr * .78, hr * .05, -hr * .05, {p: h}); s.scale.set(.5, 1.25, .9); } }
  if (C.hairStyle === 'baby') { p.head.children[0].material.needsUpdate = true; const c2 = sph(hr * .16, hc, 0, hr * 1.0, hr * .15, {p: h}); c2.scale.set(1, .6, 1);
    cap.visible = false; const curl = new THREE.Mesh(new THREE.TorusGeometry(hr * .12, hr * .045, 8, 16, 4.5), hc); curl.position.set(0, hr * 1.05, hr * .2); h.add(curl); }
  if (C.bow) { for (const k of [-1, 1]) { const b = sph(hr * .16, C.bow, k * hr * .2, hr * 1.0, -hr * .1, {p: h}); b.scale.set(1.3, .8, .6); } sph(hr * .08, C.bow, 0, hr * 1.0, -hr * .1, {p: h}); }
  if (C.earrings) for (const k of [-1, 1]) sph(hr * .06, C.earrings, k * hr * .98, -hr * .25, .02, {p: h, seg: 10, thin: true});
}

// pose : appliquée chaque image
function pose(p, s) {
  const C = p.C;
  p.root.position.set(s.x || 0, s.y || 0, s.z || 0); p.root.rotation.y = s.ry || 0;
  const sit = s.sit || 0, walk = s.walkA || 0, ph = s.walk || 0;
  p.hip.position.y = lerp(C.legL + Math.abs(Math.sin(ph)) * .03 * walk, C.seat || C.legL * .78, sit);
  p.torso.rotation.set(s.lean || 0, s.twist || 0, s.tilt || 0);
  p.head.rotation.set(s.hp || 0, s.hy || 0, s.hr || 0);
  const A = s.a || [[0, .08, .1], [0, .08, .1]];
  for (let i = 0; i < 2; i++) { const k = i === 0 ? 1 : -1, a = A[i];
    const sw = walk * Math.sin(ph + (i ? 0 : Math.PI)) * .45;
    p.sh[i].rotation.set(-(a[0] + sw), a[3] || 0, k * a[1]); p.el[i].rotation.set(-(a[2] || 0), 0, 0); }
  const Lg = s.l || [[0, 0], [0, 0]];
  for (let i = 0; i < 2; i++) {
    const sw = walk * Math.sin(ph + (i ? Math.PI : 0)) * .55;
    const th = Lg[i][0] + sit * Math.PI / 2 + sw, kn = Lg[i][1] + sit * Math.PI / 2 + walk * Math.max(0, -Math.sin(ph + (i ? Math.PI : 0))) * .7;
    p.th[i].rotation.set(-th, 0, (i ? -1 : 1) * (Lg[i][2] || 0)); p.kn[i].rotation.set(kn, 0, 0);
  }
  if (p.skirt) { p.skirt.scale.y = lerp(1, .5, sit); p.skirt.rotation.x = -sit * .5; }
  p.F = s.F || {};
}
function drawHead(p) {
  const g = p.g; g.fillStyle = p.C.skin; g.fillRect(0, 0, FACE_W, FACE_H);
  drawFace(g, FACE_W * .25, FACE_H * .5, FS, p.F, p.C.face); p.tex.needsUpdate = true;
}

// ---------- chien (petit compagnon de Madeleine)
function makeDog(c1, c2) {
  const p = {F: {}, st: {}}, root = new THREE.Group(); scene.add(root); p.root = root;
  const body = new THREE.Group(); body.position.y = .32; root.add(body); p.body = body;
  const b = caps(.2, .32, c1); b.rotation.x = Math.PI / 2; body.add(b);
  const belly = sph(.17, c2, 0, -.06, .1, {p: body, outline: false}); belly.scale.set(1, .8, 1.4);
  p.legs = [];
  for (const [x, z] of [[.12, .22], [-.12, .22], [.12, -.2], [-.12, -.2]]) { const g = new THREE.Group(); g.position.set(x, -.05, z); body.add(g);
    const l = caps(.065, .14, c1); l.position.y = -.12; g.add(l); const f = sph(.075, c2, 0, -.24, .02, {p: g}); f.scale.set(1, .6, 1.3); p.legs.push(g); }
  const tail = new THREE.Group(); tail.position.set(0, .1, -.32); body.add(tail); const tl = caps(.04, .2, c1); tl.position.y = .13; tl.rotation.x = -.4; tail.add(tl); p.tail = tail;
  const head = new THREE.Group(); head.position.set(0, .3, .32); body.add(head); p.head = head;
  const cv = document.createElement('canvas'); cv.width = FACE_W; cv.height = FACE_H; p.g = cv.getContext('2d'); p.cv = cv;
  p.tex = new THREE.CanvasTexture(cv); p.tex.colorSpace = THREE.SRGBColorSpace;
  const hm = mesh(new THREE.SphereGeometry(.27, 40, 28), new THREE.MeshToonMaterial({map: p.tex, gradientMap: gradFace})); head.add(hm);
  const mz = sph(.14, c2, 0, -.08, .2, {p: head}); mz.scale.set(1.15, .8, 1);
  sph(.06, '#1a1416', 0, -.02, .33, {p: head, seg: 16});
  p.ears = []; for (const k of [-1, 1]) { const e = new THREE.Group(); e.position.set(k * .22, .1, -.02); head.add(e);
    const m = caps(.07, .16, c1 === '#f2ead8' ? '#c08a55' : '#8a5a33'); m.position.y = -.12; m.scale.set(1, 1, .45); e.add(m); e.rotation.z = k * .35; p.ears.push(e); }
  p.c1 = c1; p.visible = v => root.visible = v;
  return p;
}
function poseDog(d, s) {
  d.root.position.set(s.x, 0, s.z); d.root.rotation.y = s.ry || 0;
  const w = s.walk || 0, wa = s.walkA || 0, lie = s.lie || 0;
  d.body.position.y = .32 - lie * .17 + Math.abs(Math.sin(w * 2)) * .02 * wa;
  d.legs.forEach((l, i) => { l.rotation.x = wa * Math.sin(w * 2 + (i === 0 || i === 3 ? 0 : Math.PI)) * .5 + lie * (i < 2 ? -1.3 : 1.3); });
  d.tail.rotation.z = Math.sin((s.t || 0) * (s.wag ? 14 : 3)) * (s.wag ? .6 : .15);
  d.head.rotation.set(s.hp || 0, s.hy || 0, s.hr || 0);
  d.ears.forEach((e, i) => e.rotation.x = Math.sin((s.t || 0) * 2 + i) * .05 + (s.earUp || 0) * -.5);
  d.F = s.F || {};
}
const DOGFACE = {eyeSep: .24, eyeY: .1, eyeR: .13, mouthY: .5, blush: .3, brow: '#5a3a24', browW: 1.3};
function drawDog(d) {
  const g = d.g; g.fillStyle = d.c1; g.fillRect(0, 0, FACE_W, FACE_H);
  g.fillStyle = '#fbf6ea'; g.beginPath(); g.ellipse(FACE_W * .25, FACE_H * .5 - FS * .55, FS * .12, FS * .4, 0, 0, 7); g.fill();
  DOGFACE.skin = d.c1; const F = Object.assign({}, d.F, {m: {o: 0, v: 'R'}}); drawFace(g, FACE_W * .25, FACE_H * .5, FS, F, Object.assign({}, DOGFACE, {mouthY: 9}));
  d.tex.needsUpdate = true;
}

// ---------- portraits (cadres photo) dessinés avec les mêmes visages
function portrait(C, F, bg, w = 512, h = 640) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    const cx = w / 2, cy = h * .45, r = w * .3;
    g.fillStyle = C.top; g.beginPath(); g.ellipse(cx, h * 1.02, w * .36, h * .3, 0, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 8; g.stroke();
    g.fillStyle = C.hair; g.beginPath(); g.arc(cx, cy - r * .1, r * 1.08, 0, 7); g.fill(); g.stroke();
    if (C.hairStyle === 'bun') { g.beginPath(); g.arc(cx, cy - r * 1.1, r * .4, 0, 7); g.fill(); g.stroke(); }
    g.fillStyle = C.skin; g.beginPath(); g.arc(cx, cy + r * .08, r * .98, 0, 7); g.fill(); g.stroke();
    g.fillStyle = C.hair; g.beginPath(); g.ellipse(cx, cy - r * .78, r * .82, r * .32, 0, 0, 7); g.fill();
    const S = Object.assign({}, C.face, {skin: C.skin}); drawFace(g, cx, cy + r * .08, r, F, S);
    if (C.mustache) { g.fillStyle = C.hair; g.beginPath(); g.ellipse(cx - r * .13, cy + r * .38, r * .14, r * .06, .2, 0, 7); g.ellipse(cx + r * .13, cy + r * .38, r * .14, r * .06, -.2, 0, 7); g.fill(); }
  });
}
