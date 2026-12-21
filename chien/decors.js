// Décors (un par lieu, espacés de 100 unités sur x). Le mur du fond est en z négatif, la caméra côté z positif.
const SET = {};
function room(cx, w, d, h, wall, floor, o = {}) {
  const g = {};
  g.floor = box(w, .1, d, floor, cx, -.05, 0, {outline: false});
  g.back = box(w, h, .12, wall, cx, h / 2, -d / 2, {outline: false});
  g.left = box(.12, h, d, o.side || wall, cx - w / 2, h / 2, 0, {outline: false});
  g.right = box(.12, h, d, o.side || wall, cx + w / 2, h / 2, 0, {outline: false});
  if (o.ceil) g.ceil = box(w, .1, d, o.ceil, cx, h + .05, 0, {outline: false});
  if (o.base !== false) { box(w, .14, .04, o.base || '#e9e1d0', cx, .07, -d / 2 + .08, {thin: true}); box(.04, .14, d, o.base || '#e9e1d0', cx - w / 2 + .08, .07, 0, {thin: true}); box(.04, .14, d, o.base || '#e9e1d0', cx + w / 2 - .08, .07, 0, {thin: true}); }
  if (o.planks) { for (let i = -w / 2 + .5; i < w / 2; i += .5) box(.012, .004, d, o.planks, cx + i, .002, 0, {outline: false, shadow: false}); }
  return g;
}
function windowAt(x, y, z, w, h, glass, frame = '#f4efe6', ry = 0) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g);
  box(w, h, .03, glass, 0, 0, 0, {p: g, outline: false});
  for (const [ww, hh, xx, yy] of [[w + .12, .09, 0, h / 2], [w + .12, .09, 0, -h / 2], [.09, h, -w / 2, 0], [.09, h, w / 2, 0], [.05, h, 0, 0], [w, .05, 0, 0]])
    box(ww, hh, .08, frame, xx, yy, .03, {p: g, thin: true});
  return g;
}
function frame(tex, w, h, x, y, z, fc = '#b08a3a', ry = 0, p) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; (p || scene).add(g);
  box(w + .14, h + .14, .05, fc, 0, 0, 0, {p: g, thin: true});
  plane(w, h, tex, 0, 0, .03, {p: g}); return g;
}
function door(x, y, z, c, hinge = -1, ry = 0) {      // porte pivotante (renvoie le pivot)
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g);
  const piv = new THREE.Group(); piv.position.x = hinge * .5; g.add(piv);
  const d = box(1.0, 2.15, .07, c, -hinge * .5, 1.075, 0, {p: piv, r: .02});
  sph(.045, '#d9b24a', -hinge * .88, 1.05, .07, {p: piv, seg: 12, thin: true});
  for (const yy of [.6, 1.55]) box(.7, .6, .02, col(c).multiplyScalar(.9).getStyle(), -hinge * .5, yy, .045, {p: piv, thin: true});
  for (const [ww, hh, xx, yy] of [[1.18, .1, 0, 2.2], [.1, 2.2, -.55, 1.1], [.1, 2.2, .55, 1.1]]) box(ww, hh, .14, '#efe6d6', xx, yy, 0, {p: g, thin: true});
  return piv;
}
function chair(x, z, ry, c, hb = 1.1, p) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; (p || scene).add(g);
  box(.6, .1, .55, c, 0, .48, 0, {p: g, r: .03});
  box(.6, hb, .1, c, 0, .48 + hb / 2, -.26, {p: g, r: .04});
  for (const [a, b] of [[-.25, -.22], [.25, -.22], [-.25, .22], [.25, .22]]) box(.06, .46, .06, '#4a3020', a, .23, b, {p: g, thin: true});
  return g;
}
const signTex = (txt, bg, fg, w = 1024, h = 256, f = 120) => canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.fillStyle = fg; g.font = `900 ${f}px "DejaVu Serif Condensed", serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, h / 2 + 6); });

function buildSets(cast) {
  // ---------------- 0 · pouponnière, la nuit
  { const X = 0; room(X, 6, 6, 3.2, '#3d5478', '#6b4f3c', {planks: '#4a362a', base: '#2e3f5c'});
    windowAt(X - 1.4, 1.9, -2.92, 1.4, 1.3, glow('#1d2a4a'));
    for (let i = 0; i < 14; i++) sph(.02, glow('#fff6c8', 1.4), X - 1.95 + (i * 37 % 11) / 11 * 1.1, 1.4 + (i * 53 % 7) / 7 * 1.0, -2.9, {seg: 6, outline: false});
    const crib = new THREE.Group(); crib.position.set(X + .2, 0, -.6); scene.add(crib); SET.crib = crib;
    box(1.6, .1, .9, '#c79a62', 0, .7, 0, {p: crib, r: .03}); box(1.5, .14, .8, '#f3eee4', 0, .8, 0, {p: crib, r: .05});
    for (let i = 0; i <= 12; i++) for (const z of [-.45, .45]) cyl(.025, .025, .8, '#d8ad72', -.75 + i * .125, 1.1, z, {p: crib, seg: 8, thin: true});
    for (const z of [-.45, .45]) for (const y of [.72, 1.52]) box(1.65, .07, .07, '#c79a62', 0, y, z, {p: crib, thin: true});
    for (const x of [-.8, .8]) box(.09, 1.6, .95, '#c79a62', x, .8, 0, {p: crib, r: .03});
    const blank = box(.9, .08, .7, '#f2b8c6', .25, .9, 0, {p: crib, r: .03});
    const mob = new THREE.Group(); mob.position.set(X + .2, 2.4, -.6); scene.add(mob); SET.mobile = mob;
    cyl(.01, .01, .6, '#ddd', 0, .3, 0, {p: mob, outline: false}); cyl(.35, .35, .02, '#e8d8b0', 0, 0, 0, {p: mob, thin: true});
    ['#ffd75e', '#9fd3ff', '#ffb3c7', '#c7f0b2'].forEach((c, i) => { const a = i * Math.PI / 2; cyl(.004, .004, .3, '#ccc', Math.cos(a) * .3, -.15, Math.sin(a) * .3, {p: mob, outline: false});
      const s = sph(.07, c, Math.cos(a) * .3, -.32, Math.sin(a) * .3, {p: mob}); if (i % 2) s.scale.set(1, 1, .4); });
    box(.5, .7, .45, '#e7d6bd', X - 1.8, .35, -2.2, {r: .03}); cyl(.08, .13, .35, '#f3d7a0', X - 1.8, .9, -2.2); sph(.18, glow('#ffd79a', 1.2), X - 1.8, 1.17, -2.2);
    const rug = cyl(1.3, 1.3, .02, '#7a5ea8', X, .01, .2, {outline: false}); rug.scale.z = .7;
    SET.babyCrib = [X + .2, .86, -.6];
  }
  // ---------------- 1 · portrait voilé de noir
  { const X = 100; room(X, 7, 6, 3.4, '#2a2228', '#2c2422', {base: '#1e181c'});
    const ez = new THREE.Group(); ez.position.set(X, 0, -1.6); scene.add(ez);
    for (const k of [-1, 1]) { const l = box(.07, 2.1, .07, '#5a3a24', k * .45, 1.05, 0, {p: ez}); l.rotation.z = k * -.1; }
    SET.portraitM = frame(portrait(cast.M.C, {open: 1, m: {smile: .5}, blush: .4}, '#6b4a5a'), 1.0, 1.25, 0, 1.75, .06, '#c9a04a', 0, ez);
    const rb = box(.13, 1.75, .03, '#111', .0, 1.75, .14, {p: ez, thin: true}); rb.rotation.z = .78;
    for (const k of [-1, 1]) { cyl(.06, .06, .5, '#f3ead2', X + k * 1.1, .55 + .25, -1.3); box(.3, .6, .3, '#3a2c24', X + k * 1.1, .3, -1.3, {r: .03});
      sph(.05, glow('#ffcf6a', 1.6), X + k * 1.1, 1.1, -1.3, {outline: false}); }
    for (let i = 0; i < 9; i++) sph(.11, i % 3 ? '#f4f0ea' : '#d9d2e8', X - .5 + (i % 5) * .25, .55 + (i / 5 | 0) * .14, -1.35);
    box(1.4, .5, .5, '#3a2c24', X, .25, -1.35, {r: .03});
  }
  // ---------------- 2 · chambre de maternité
  { const X = 200; room(X, 7, 6, 3.2, '#cfe3e0', '#b9c3c8', {base: '#9fb2b4'});
    windowAt(X + 1.6, 1.8, -2.92, 1.6, 1.4, glow('#cfe6ff', 1.0));
    const bed = new THREE.Group(); bed.position.set(X - .4, 0, -1.4); scene.add(bed);
    box(1.4, .5, 2.4, '#e9edf1', 0, .55, 0, {p: bed, r: .05}); box(1.45, .1, 2.45, '#8f9aa4', 0, .28, 0, {p: bed});
    box(1.5, 1.0, .1, '#8f9aa4', 0, .9, -1.2, {p: bed, r: .03}); box(1.1, .25, .5, '#ffffff', 0, .88, -.95, {p: bed, r: .1});
    box(1.38, .18, 1.5, '#a9cbe8', 0, .85, .4, {p: bed, r: .08});
    box(.5, .8, .4, '#d4dde2', X + .7, .4, -2.4, {r: .02}); cyl(.06, .08, .3, '#9fc7e8', X + .7, .95, -2.4); sph(.12, '#ffb8c8', X + .7, 1.2, -2.4); sph(.1, '#fff0a0', X + .62, 1.25, -2.35);
    const mon = box(.5, .4, .1, '#33404a', X - 1.6, 1.8, -2.85, {r: .02}); plane(.42, .3, canvasTex(256, 180, (g) => { g.fillStyle = '#0d2a22'; g.fillRect(0, 0, 256, 180); g.strokeStyle = '#4dff9a'; g.lineWidth = 5;
      g.beginPath(); for (let x = 0; x < 256; x += 4) { const y = 90 + (x % 64 > 30 && x % 64 < 40 ? -50 : 0) * Math.sin(x); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }), X - 1.6, 1.8, -2.79, {basic: true});
    SET.bed = bed;
  }
  // ---------------- 3 · grand salon
  { const X = 300; room(X, 9, 7, 3.6, '#6e2f36', '#5a3a28', {side: '#6e2f36', planks: '#4a2e20', base: '#d8c39a'});
    for (let i = -4; i <= 4; i += .9) box(.05, 3.4, .03, '#7c3b42', X + i, 1.8, -3.43, {outline: false, shadow: false});
    box(9, .12, .06, '#d8c39a', X, 1.05, -3.42, {thin: true});
    // cheminée
    box(1.9, 1.3, .5, '#efe6d6', X - 2.2, .65, -3.2, {r: .03}); box(1.1, .75, .1, '#1a1210', X - 2.2, .45, -2.95, {outline: false}); box(2.1, .12, .62, '#efe6d6', X - 2.2, 1.36, -3.2, {thin: true});
    sph(.18, glow('#ff9a3a', 1.6), X - 2.2, .3, -3.0, {outline: false}); sph(.12, glow('#ffd36a', 1.8), X - 2.1, .38, -2.95, {outline: false});
    // tableaux et lustre
    frame(canvasTex(512, 380, (g) => { const gr = g.createLinearGradient(0, 0, 0, 380); gr.addColorStop(0, '#f6c98a'); gr.addColorStop(1, '#d9755a'); g.fillStyle = gr; g.fillRect(0, 0, 512, 380);
      g.fillStyle = '#4a6a4a'; g.beginPath(); g.moveTo(0, 300); for (let x = 0; x <= 512; x += 32) g.lineTo(x, 260 - Math.sin(x / 60) * 40); g.lineTo(512, 380); g.lineTo(0, 380); g.fill(); }), 1.5, 1.1, X + 1.6, 2.2, -3.38);
    const lus = new THREE.Group(); lus.position.set(X, 3.0, -1.0); scene.add(lus); cyl(.02, .02, .6, '#c9a04a', 0, .3, 0, {p: lus, outline: false});
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.5, .04, 8, 32), toon('#d6ad4a')); ring.rotation.x = Math.PI / 2; lus.add(ring);
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; sph(.07, glow('#ffe2a0', 1.5), Math.cos(a) * .5, .1, Math.sin(a) * .5, {p: lus, outline: false}); }
    // canapé, rideaux, guéridon
    const so = new THREE.Group(); so.position.set(X + 2.6, 0, -2.4); scene.add(so);
    box(2.2, .5, .9, '#2f4d48', 0, .35, 0, {p: so, r: .1}); box(2.2, .8, .25, '#2f4d48', 0, .75, -.38, {p: so, r: .1}); for (const k of [-1, 1]) box(.25, .7, .9, '#2f4d48', k * 1.05, .45, 0, {p: so, r: .1});
    for (const k of [-1, 1]) { const c = box(.6, 3.2, .15, '#b8a06a', X + k * 4.1, 1.7, -3.2, {r: .05}); }
    // buffet et photo du mari
    const bf = box(1.6, .9, .5, '#4a2c1c', X - 3.8, .45, -.6, {r: .03}); bf.rotation.y = Math.PI / 2;
    SET.photoMari = frame(portrait(cast.husband, {open: 1, m: {smile: .6}, blush: .2}, '#cdb89a', 400, 500), .42, .52, X - 3.95, 1.25, -.4, '#c9a04a', Math.PI / 2);
    SET.photoMari.rotation.z = 0; box(.08, .3, .05, '#c9a04a', X - 4.02, 1.08, -.4, {thin: true});
    cyl(.08, .12, .4, '#3a6a9a', X - 3.85, 1.1, -1.0); for (let i = 0; i < 4; i++) sph(.08, ['#ffffff', '#f6c6d0', '#ffe08a'][i % 3], X - 3.85 + (i % 2) * .08 - .04, 1.38 + (i / 2 | 0) * .06, -1.0 + (i % 3) * .05 - .05);
    // vase (cassé par Julien)
    SET.vase = cyl(.12, .16, .5, '#3e7ab8', X + .9, .78, -1.9); cyl(.3, .3, .5, '#4a2c1c', X + .9, .25, -1.9);
    SET.shards = []; for (let i = 0; i < 6; i++) { const s = box(.12, .03, .09, '#3e7ab8', X + .7 + (i % 3) * .18, .02, -1.6 + (i / 3 | 0) * .2, {thin: true}); s.rotation.y = i; s.visible = false; SET.shards.push(s); }
    const tap = cyl(2.2, 2.2, .02, '#8a2a3a', X, .01, -.8, {outline: false}); tap.scale.z = .6;
  }
  // ---------------- 4 · la ville : hôtels, immeubles, entreprises
  { const X = 400; box(40, .1, 30, '#7f8a90', X, -.05, 0, {outline: false}); box(40, .02, 2.4, '#4a5258', X, .01, 2, {outline: false});
    for (let i = -18; i < 18; i += 2) box(.9, .02, .12, '#f0f0e8', X + i, .03, 2, {outline: false});
    const B = [[-4.5, 3.2, 9, '#e8d2b0', 'HÔTEL BEAUMONT', '#7a2a32'], [0, 3.6, 12, '#a9c4d8', 'RÉSIDENCES BEAUMONT', '#1f3a5a'], [4.6, 3.0, 15, '#d8dde2', 'GROUPE BEAUMONT', '#c9a04a']];
    SET.city = [];
    for (const [x, w, h, c, name, sc] of B) { const g = new THREE.Group(); g.position.set(X + x, 0, -3); scene.add(g); SET.city.push(g);
      box(w, h, 3, c, 0, h / 2, 0, {p: g});
      for (let yy = 1.6; yy < h - .8; yy += 1.1) for (let xx = -w / 2 + .5; xx < w / 2 - .3; xx += .7) box(.42, .62, .04, glow('#ffe7a8', .9 + ((xx * 7 + yy * 3) % 1) * .3), xx, yy, 1.51, {p: g, thin: true});
      box(w * .9, .7, .1, '#22252a', 0, h - .5, 1.55, {p: g, thin: true}); plane(w * .86, .6, signTex(name, '#22252a', sc === '#c9a04a' ? '#f0c95a' : '#ffffff', 1024, 160, 92), 0, h - .5, 1.61, {p: g, basic: true});
      box(1.2, 1.4, .1, '#3a2a1a', 0, .7, 1.55, {p: g, thin: true}); }
    for (let i = -14; i < 14; i += 3.4) { cyl(.06, .08, 1.0, '#5a3a24', X + i, .5, .7); sph(.55, '#4f8a4a', X + i, 1.4, .7); }
  }
  // ---------------- 5 · le bureau de Madeleine
  { const X = 500; room(X, 7, 6, 3.4, '#3e5a4a', '#5a3a28', {planks: '#4a2e20', base: '#c9b48a'});
    for (let i = 0; i < 3; i++) { const sx = X - 3.0 + i * 1.0; box(.95, 2.8, .4, '#4a2c1c', sx, 1.4, -2.75, {r: .02});
      for (let r = 0; r < 4; r++) { box(.88, .04, .36, '#3a2014', sx, .4 + r * .65, -2.73, {outline: false});
        for (let b = 0; b < 6; b++) box(.1, .42 + (b * 7 % 3) * .05, .26, ['#8a2a2a', '#2a4a7a', '#c9a04a', '#3a6a3a', '#6a3a6a'][(b + r + i) % 5], sx - .36 + b * .14, .64 + r * .65, -2.7, {thin: true}); } }
    SET.carte = frame(canvasTex(512, 512, (g) => { g.fillStyle = '#efe4c8'; g.fillRect(0, 0, 512, 512); g.fillStyle = '#9cc49a'; g.strokeStyle = '#3a4a3a'; g.lineWidth = 6;
      const pts = [[250, 40], [330, 80], [440, 110], [420, 230], [450, 330], [400, 430], [300, 470], [190, 440], [110, 400], [130, 300], [60, 200], [130, 150], [200, 120]];
      g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); g.stroke();
      for (const [x, y] of [[250, 150], [330, 260], [200, 340], [380, 400], [160, 240]]) { g.fillStyle = '#c8303a'; g.beginPath(); g.arc(x, y, 16, 0, 7); g.fill(); g.strokeStyle = '#3a1010'; g.lineWidth = 4; g.stroke(); } }),
      1.2, 1.2, X + 1.6, 2.0, -2.9, '#c9a04a');
    SET.win5 = windowAt(X + 3.38, 1.9, -.6, 1.4, 1.5, toon('#9fc8e8'), '#efe6d6', -Math.PI / 2);
    // bureau
    const dk = new THREE.Group(); dk.position.set(X, 0, -.9); scene.add(dk); SET.desk = dk;
    box(2.4, .1, 1.1, '#5a3420', 0, .86, 0, {p: dk, r: .03}); for (const k of [-1, 1]) box(.6, .82, 1.0, '#4a2c1c', k * .85, .41, 0, {p: dk, r: .02});
    box(1.1, .6, .05, '#4a2c1c', 0, .55, .4, {p: dk, thin: true});
    cyl(.12, .16, .06, '#c9a04a', -.85, .94, -.25, {p: dk}); cyl(.02, .02, .45, '#c9a04a', -.85, 1.17, -.25, {p: dk, outline: false});
    const lsh = cyl(.12, .22, .22, '#2f6a4a', -.85, 1.45, -.25, {p: dk}); SET.deskLamp = sph(.08, glow('#ffe2a0', 1.4), -.85, 1.36, -.25, {p: dk, outline: false});
    SET.papers = []; for (let i = 0; i < 3; i++) { const pa = box(.32, .012, .44, '#fbf8f0', .3 + i * .06, .92 + i * .013, .05 - i * .03, {p: dk, thin: true}); pa.rotation.y = .15 * i - .1; SET.papers.push(pa); }
    plane(.3, .4, canvasTex(256, 340, (g) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, 256, 340); g.fillStyle = '#334'; g.font = 'bold 26px serif'; g.fillText('RELEVÉ', 20, 40);
      for (let i = 0; i < 8; i++) { g.fillRect(20, 70 + i * 30, 120, 6); g.fillStyle = '#1a5a2a'; g.fillText((i * 731 % 900 + 100) + ' 000 €', 140, 80 + i * 30); g.fillStyle = '#334'; } }), .42, .955, .0, {p: dk}).rotation.x = -Math.PI / 2;
    SET.chairM = chair(X, -1.75, 0, '#6a1f28', 1.4); SET.chairJ = chair(X + .1, .35, Math.PI, '#3a2a20', 1.0);
    SET.door5 = door(X - 2.6, 0, 2.9, '#6a4a30', 1, Math.PI);    // porte côté caméra (Julien sort par là)
    SET.door5b = door(X - 3.44, 0, .6, '#6a4a30', -1, Math.PI / 2);
    const tap = cyl(2.0, 2.0, .02, '#7a3a2a', X, .01, -.4, {outline: false}); tap.scale.z = .65;
    box(.5, .02, .5, '#7a5a3a', X + 2.6, .01, -2.0, {outline: false});
    SET.dogBed = cyl(.45, .5, .14, '#a86a3a', X + 2.4, .07, -1.9);
  }
  // ---------------- 6 · la grande salle à manger
  { const X = 600; room(X, 8, 10, 3.6, '#4a3a5a', '#3a2a22', {planks: '#2e2018', base: '#c9b48a'});
    box(1.6, .1, 6.5, '#5a3420', X, .82, -1.2, {r: .03}); for (const [a, b] of [[-.65, -4.2], [.65, -4.2], [-.65, 1.8], [.65, 1.8]]) box(.12, .8, .12, '#4a2c1c', X + a, .4, b);
    box(1.5, .015, 6.4, '#efe8dc', X, .88, -1.2, {outline: false});
    for (let i = 0; i < 4; i++) for (const k of [-1, 1]) chair(X + k * 1.05, -3.6 + i * 1.55, -k * Math.PI / 2, '#6a3a3a', 1.0);
    chair(X, 2.4, Math.PI, '#8a2a3a', 1.5);
    for (const z of [-3.4, -1.2, .9]) { cyl(.05, .1, .45, '#c9a04a', X, 1.1, z); for (const k of [-1, 0, 1]) { cyl(.03, .03, .2, '#f3ead2', X + k * .15, 1.4, z); sph(.03, glow('#ffcf6a', 1.6), X + k * .15, 1.53, z, {outline: false}); } }
    box(.4, .02, .4, '#ffffff', X, .9, 1.7, {thin: true}); cyl(.16, .16, .02, '#f6f2ea', X, .91, 1.6, {thin: true});
    windowAt(X - 1.8, 2.0, -4.92, 1.3, 1.8, glow('#20284a')); windowAt(X + 1.8, 2.0, -4.92, 1.3, 1.8, glow('#20284a'));
    const lus = new THREE.Group(); lus.position.set(X, 3.0, -1.2); scene.add(lus); const r2 = new THREE.Mesh(new THREE.TorusGeometry(.6, .04, 8, 32), toon('#d6ad4a')); r2.rotation.x = Math.PI / 2; lus.add(r2);
  }
  // ---------------- 7 · couloir de nuit + chambre d'amis (porte entrouverte)
  { const X = 700; box(2.4, .1, 14, '#3a2a22', X, -.05, -3, {outline: false}); box(1.0, .015, 13, '#6a2430', X, .01, -3, {outline: false});
    box(.12, 3.2, 14, '#5a5470', X - 1.2, 1.6, -3, {outline: false});
    box(.12, 3.2, 10, '#5a5470', X + 1.2, 1.6, -1, {outline: false}); box(.12, 3.2, 3, '#5a5470', X + 1.2, 1.6, -8.5, {outline: false});
    box(.12, 1.0, 1.0, '#5a5470', X + 1.2, 2.7, -6.5, {outline: false});
    box(2.4, 3.2, .12, '#4a4460', X, 1.6, -10, {outline: false});
    for (let i = 0; i < 4; i++) { const z = 1 - i * 3; for (const k of [-1, 1]) { box(.08, .3, .2, '#c9a04a', X + k * 1.13, 2.0, z); sph(.08, glow('#ffcf8a', 1.1), X + k * 1.08, 2.15, z, {outline: false}); }
      if (i < 3) frame(canvasTex(200, 260, (g) => { g.fillStyle = ['#7a8aa0', '#a07a6a', '#6a8a6a'][i]; g.fillRect(0, 0, 200, 260); g.fillStyle = 'rgba(255,255,255,.3)'; g.beginPath(); g.arc(100, 110, 50, 0, 7); g.fill(); }), .4, .52, X - 1.13, 1.6, z - 1.5, '#c9a04a', Math.PI / 2); }
    for (let i = 0; i < 2; i++) door(X - 1.16, 0, -2 - i * 3, '#6a4a30', -1, Math.PI / 2);
    // porte entrouverte (à droite) et chambre derrière
    SET.door7 = door(X + 1.16, 0, -6.5, '#6a4a30', 1, -Math.PI / 2);
    const RX = X + 3.8; box(5, .1, 5, '#4a3428', RX, -.05, -6.5, {outline: false}); box(5, 3.2, .12, '#6a5a48', RX, 1.6, -9.0, {outline: false});
    box(5, 3.2, .12, '#6a5a48', RX, 1.6, -4.0, {outline: false}); box(.12, 3.2, 5, '#6a5a48', RX + 2.5, 1.6, -6.5, {outline: false});
    box(1.6, .5, 2.2, '#3a4a6a', RX + 1.2, .3, -7.4, {r: .08}); box(.5, .6, .4, '#4a2c1c', RX - .1, .3, -8.6, {r: .02});
    cyl(.1, .14, .3, '#c9a04a', RX - .1, .75, -8.6); const ab = cyl(.16, .26, .3, '#f3e0b0', RX - .1, 1.05, -8.6); SET.lamp7 = ab;
    windowAt(RX + 2.44, 1.9, -6.0, 1.2, 1.3, glow('#1a2240'), '#d8d0c0', -Math.PI / 2);
  }
}
