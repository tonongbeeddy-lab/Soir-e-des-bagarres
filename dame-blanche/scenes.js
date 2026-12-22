// Les scènes, minutées sur la voix (voir data.js) ; chaque scène dessine dans le repère 1080x1920.
const DUR = 75.0, FPS = 30;
let T = 0;
function cam(x, y, z, rot = 0) {            // (x,y) = point du décor au centre de l'écran
  const sx = nz(T, .5, 1) * 3, sy = nz(T, .6, 2) * 3;
  g.setTransform(z, 0, 0, z, W / 2 - x * z + sx, H / 2 - y * z + sy);
  if (rot) { g.translate(x, y); g.rotate(rot); g.translate(-x, -y); }
}
const lipAt = t => D.lip[Math.min(D.lip.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const SC = [];
const scene = (t0, t1, f) => SC.push({t0, t1, f});

// ---------- décors réutilisés
function road(night = 0) {      // route de campagne entre deux haies, poteaux électriques
  sky(night ? '#141c34' : '#8ccaf2', night ? '#2a3456' : '#d8efff', 0, 900);
  if (!night) { cloud(140, 260, 1.1); cloud(760, 180, .9); cloud(560, 420, .6, '#f2f8ff'); }
  sh(() => { g.moveTo(-300, 900); for (let i = 0; i <= 12; i++) g.quadraticCurveTo(-300 + i * 140 - 70, 820 - (i % 2) * 50, -300 + i * 140, 870); g.lineTo(1400, 1000); g.lineTo(-300, 1000); g.closePath(); }, night ? '#1d3424' : '#4f8f52', 0);
  poles(120, 960, 760, 3, 480);
  hedge(-300, 690, 1700, 330, night);
  g.fillStyle = night ? '#3a3226' : '#b98b5c'; g.beginPath(); g.moveTo(-400, 1920); g.lineTo(470, 1010); g.lineTo(610, 1010); g.lineTo(1480, 1920); g.fill();
  g.fillStyle = night ? '#2a4a2a' : '#6fb85a'; g.beginPath(); g.moveTo(330, 1920); g.lineTo(530, 1010); g.lineTo(550, 1010); g.lineTo(750, 1920); g.fill();
  g.fillStyle = night ? '#24402a' : '#5fa850'; g.fillRect(-400, 1005, 1900, 12);
  for (const k of [-1, 1]) { g.fillStyle = night ? '#203a24' : '#5aa04a'; g.beginPath(); g.moveTo(540 + k * 900, 1920); g.lineTo(540 + k * 80, 1010); g.lineTo(540 + k * 600, 1010); g.lineTo(540 + k * 1600, 1920); g.fill(); }
}
function house(x, y, s, night = 0, lit = 0) {   // maison japonaise de la grand-mère
  g.save(); g.translate(x, y); g.scale(s, s);
  const wall = night ? '#55546a' : '#efe2c8', wood = night ? '#2c2430' : '#6b4a32', roof = night ? '#1a1c26' : '#3c4150';
  sh(rr(-420, -560, 840, 560, 0), wall, 6);
  for (let i = -420; i <= 420; i += 140) sh(rr(i - 7, -560, 14, 560, 0), wood, 0);
  sh(rr(-430, -300, 860, 26, 0), wood, 5);
  sh(poly([[-520, -560], [520, -560], [380, -720], [-380, -720]]), roof, 6);
  for (let i = -500; i < 500; i += 40) { g.strokeStyle = night ? '#2a2c38' : '#555c6c'; g.lineWidth = 4; g.beginPath(); g.moveTo(i, -562); g.lineTo(i * .74, -718); g.stroke(); }
  sh(poly([[-560, -290], [560, -290], [470, -340], [-470, -340]]), roof, 6);
  // fenêtres shoji du premier étage
  for (const wx of [-250, 110]) { sh(rr(wx, -510, 150, 150, 4), lit && wx > 0 ? '#ffd27a' : (night ? '#8a8aa0' : '#fbf6ea'), 5);
    for (let j = 1; j < 3; j++) { g.fillStyle = wood; g.fillRect(wx + j * 50 - 3, -510, 6, 150); g.fillRect(wx, -510 + j * 50 - 3, 150, 6); } }
  // porte coulissante et fenêtres du bas
  sh(rr(-110, -250, 220, 250, 4), night ? '#7a7a92' : '#f6efdc', 6); for (let j = 1; j < 4; j++) { g.fillStyle = wood; g.fillRect(-110, -250 + j * 62, 220, 6); } g.fillRect(-4, -250, 8, 250);
  for (const wx of [-350, 200]) { sh(rr(wx, -230, 150, 130, 4), night ? '#6a6a82' : '#fbf6ea', 5); for (let j = 1; j < 3; j++) { g.fillStyle = wood; g.fillRect(wx + j * 50 - 3, -230, 6, 130); } }
  g.restore();
}
function bedroom(night = 1, k = 0) {   // chambre : tatamis, fenêtre shoji, futon
  const dark = night ? .55 : 0;
  sky(mix('#d9c8a8', '#2c2a3c', dark), mix('#c8b48e', '#232233', dark), 0, 1100);
  // mur et fenêtre shoji
  const wx = 300, wy = 260;
  sh(rr(wx, wy, 480, 520, 6), night ? '#3e4664' : '#fbf3e2', 8);
  g.fillStyle = night ? '#1e1a24' : '#7a5a3a'; for (let j = 1; j < 4; j++) { g.fillRect(wx + j * 120 - 4, wy, 8, 520); } for (let j = 1; j < 5; j++) g.fillRect(wx, wy + j * 104 - 4, 480, 8);
  sh(rr(wx - 20, wy - 20, 520, 20, 2), '#5a3e28', 5); sh(rr(wx - 20, wy + 520, 520, 20, 2), '#5a3e28', 5);
  sh(rr(-200, 1080, 1500, 14, 0), '#5a3e28', 0);
  // tatamis
  g.fillStyle = mix('#c9c07a', '#3a3a30', dark); g.fillRect(-300, 1090, 1700, 900);
  g.strokeStyle = mix('#5a7a3a', '#20281c', dark); g.lineWidth = 10; for (const yy of [1300, 1600]) { g.beginPath(); g.moveTo(-300, yy); g.lineTo(1400, yy); g.stroke(); }
  for (const xx of [140, 640]) { g.beginPath(); g.moveTo(xx, 1090); g.lineTo(xx - 120, 1920); g.stroke(); }
  return {wx, wy};
}
function saltPile(x, y, s, black = 0) { sh(() => { g.moveTo(x - 50 * s, y); g.quadraticCurveTo(x, y - 70 * s, x + 50 * s, y); g.closePath(); }, mix('#ffffff', '#141218', black), 4 * s); sh(el(x, y + 2, 60 * s, 14 * s), mix('#d8d4cc', '#222', black), 3); }
function shadowAt(x, y, s, a, grin = 0) {    // ombre de la dame sur le papier shoji
  g.save(); g.globalAlpha = a; g.fillStyle = '#0c0a14';
  g.beginPath(); g.ellipse(x, y - 120 * s, 230 * s, 40 * s, 0, 0, 7); g.fill();
  g.beginPath(); g.ellipse(x, y - 160 * s, 95 * s, 70 * s, 0, 0, 7); g.fill();
  g.beginPath(); g.ellipse(x, y, 90 * s, 115 * s, 0, 0, 7); g.fill();
  g.fillRect(x - 110 * s, y, 220 * s, 500 * s); g.restore();
}
function clock(x, y, s, txt) { sh(rr(x - 130 * s, y - 70 * s, 260 * s, 140 * s, 20 * s), '#1a1a1e', 5); g.fillStyle = '#ff3a2e'; g.shadowColor = '#ff3a2e'; g.shadowBlur = 25;
  g.font = `bold ${100 * s}px "DejaVu Sans Condensed", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, x, y + 4); g.shadowBlur = 0; }
function van(x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s);
  sh(rr(-380, -420, 760, 340, 50), '#eef0ee', 6); sh(rr(-380, -150, 760, 70, 10), '#c8ccd0', 5);
  for (const wx of [-320, -120, 80]) sh(rr(wx, -380, 170, 140, 16), '#3c4a5c', 5);
  sh(rr(250, -380, 110, 140, 16), '#3c4a5c', 5);
  for (const k of [-1, 1]) { sh(el(k * 230, -80, 70, 70), '#1e1e22', 6); sh(el(k * 230, -80, 30, 30), '#8a8e94', 4); }
  if (o.lights) { g.fillStyle = 'rgba(255,240,180,.8)'; g.fillRect(350, -150, 26, 30); }
  g.restore();
}
function livingRoom() {       // salon en France, la nuit, lueur de télé
  sky('#2a2a40', '#1e1e30', 0, 1200);
  const wx = 560, wy = 300; sh(rr(wx, wy, 380, 520, 6), '#0c1020', 8); g.fillStyle = '#e8e2d4'; g.fillRect(wx + 186, wy, 8, 520); g.fillRect(wx, wy + 256, 380, 8);
  sh(rr(wx - 40, wy - 40, 120, 640, 20), '#6a3a4a', 5); sh(rr(wx + 300, wy - 40, 120, 640, 20), '#6a3a4a', 5);
  g.fillStyle = '#2e2a3a'; g.fillRect(-300, 1080, 1700, 900);
  sh(rr(-140, 860, 760, 260, 50), '#7a3a3a', 6); sh(rr(-160, 760, 800, 160, 60), '#8a4444', 6);
  return {wx, wy};
}
function tvGlow(t) { g.fillStyle = `rgba(120,170,255,${.12 + .05 * Math.sin(t * 13) * Math.sin(t * 3.1)})`; g.fillRect(-500, -500, 2200, 3000); }

// =============================== SCÈNES
// 1 · la grand-mère dans les rizières, au coucher du soleil : la règle
scene(0, 3.5, t => { const k = E(t, 0, 3.5); cam(540, 900, lerp(1, 1.08, k));
  sky('#f3a65e', '#fbe2b0', 0, 1000); g.fillStyle = '#ffd68a'; g.beginPath(); g.arc(780, 820, 90, 0, 7); g.fill();
  for (let i = 0; i < 14; i++) { g.fillStyle = i % 2 ? '#7aa84a' : '#8cba56'; g.fillRect(-200, 900 + i * i * 6, 1500, 6 + i * 3); }
  g.fillStyle = '#7aa84a'; g.fillRect(-200, 1000, 1500, 1000);
  for (let i = 0; i < 30; i++) { g.strokeStyle = '#5a8a3a'; g.lineWidth = 6; g.beginPath(); g.moveTo(-200 + i * 50, 1920); g.lineTo(540 + (i - 15) * 8, 960); g.stroke(); }
  granny(540, 1720, 2.1, {finger: 1, arms: [[.2, .3], [2.75, .35]], stern: 1, eyes: 'open', mo: t > .4 && t < 3.2 ? .3 + .3 * Math.abs(Math.sin(t * 9)) : 0}); });
// 2 · « si tu entends po po po, tu rentres en courant »
scene(3.5, 7.85, t => { cam(540, 960, 1);
  road(); const run = E(t, 5.6, 2.2);
  if (t > 4.2 && t < 5.8) rings(540, 760, t);
  kid(540, lerp(1060, 1960, run), lerp(.32, 1.3, run), {run: t * 14, runA: t > 5.6 ? 1 : 0, eyes: t > 5.6 ? 'wide' : 'open', mouth: t > 5.6 ? 'o' : 'smile', worry: t > 5.6, look: t > 4.4 && t < 5.6 ? [-1, 0] : [0, 0]}); });
// 3 · « si elle te voit… » : le visage au-dessus de la haie
scene(7.85, 11.15, t => { const k = E(t, 7.85, 3.3); cam(540, 900, lerp(1, 1.15, k));
  sky('#8ccaf2', '#d8efff', 0, 900); hedge(-200, 1020, 1500, 1000);
  ladyHead(540, lerp(930, 880, k), 2.4, {grin: 0, stare: 1}); hedge(-200, 1180, 1500, 900); });
// 4 · « elle s'appelle Hachishakusama » : l'affiche
scene(11.15, 13.1, t => { const k = E(t, 11.15, 2); cam(540, 960, lerp(1.05, 1.15, k), -.03);
  fullRect('#0c0c10'); sh(rr(170, 380, 740, 1060, 10), '#efe4c8', 6);
  g.fillStyle = '#1d1a24'; g.font = 'bold 120px "DejaVu Sans Condensed", sans-serif'; g.textAlign = 'center'; g.fillText('八尺様', 540, 530);
  g.fillStyle = '#c8302a'; g.font = 'bold 56px "DejaVu Sans Condensed", sans-serif'; g.fillText('HACHISHAKUSAMA', 540, 610);
  sh(rr(250, 650, 580, 560, 6), '#202028', 5); g.save(); g.beginPath(); g.rect(250, 650, 580, 560); g.clip(); ladyHead(540, 980, 1.6, {grin: 0}); g.restore();
  g.fillStyle = '#c8302a'; g.font = 'bold 64px "DejaVu Sans Condensed", sans-serif'; g.fillText('DANGER  ■■■■■', 540, 1330);
  g.fillStyle = 'rgba(80,60,30,.25)'; for (let i = 0; i < 40; i++) g.fillRect(170 + (i * 97) % 740, 380 + (i * 61) % 1060, 30, 4); });
// 5 · « cet été, tu es chez ta grand-mère »
scene(13.1, 15.65, t => { const k = E(t, 13.1, 2.5); cam(540, 1000, lerp(1, 1.06, k));
  sky('#8ccaf2', '#d8efff', 0, 1000); cloud(700, 240, 1);
  hedge(-300, 760, 1700, 300); g.fillStyle = '#c9a77a'; g.fillRect(-300, 1040, 1700, 900);
  house(540, 1130, .95); poles(-60, 1060, 700, 1);
  granny(640, 1140, .5, {arms: [[.2, .3], [2.6, .5 + .3 * Math.sin(t * 8)]]});
  kid(500, 1930, 1.1, {view: 'back', bag: 1, bob: Math.abs(Math.sin(t * 3)) * 4}); });
// 6–7 · le jardin, un après-midi : « tu l'entends… po po po »
scene(15.65, 19.85, t => { cam(540, 1000, 1);
  sky('#8ccaf2', '#d8efff', 0, 900); hedge(-300, 640, 1700, 470); g.fillStyle = pat(GRASS, 'gr'); g.fillRect(-300, 1100, 1700, 900);
  for (const [x, y, r] of [[160, 1300, 90], [880, 1400, 70], [700, 1650, 110]]) sh(el(x, y, r, r * .45), '#a8a8a0', 4);
  sh(rr(260, 1500, 120, 110, 14), '#4a8ac8', 5); sh(el(320, 1500, 60, 16), '#3a70a8', 4);
  const hear = t > 18.4;
  if (hear) rings(540, 560, t);
  kid(560, 1900, 1.0, {arms: [[.6, 1.2], [.5, 1.3]], eyes: hear ? 'wide' : (t % 3.2 < .12 ? 'closed' : 'open'), mouth: hear ? 'o' : 'smile', look: hear ? [0, -1] : [-.5, .5]}); });
// 8 · « tu oublies la règle et tu te retournes »
scene(19.85, 21.85, t => { const k = E(t, 20.4, .5); cam(540, 900, lerp(1.55, 1.7, E(t, 19.85, 2)));
  sky('#8ccaf2', '#d8efff', 0, 900); hedge(-300, 520, 1700, 900);
  if (k < .5) kid(540, 1560, 1.25, {view: 'front', eyes: 'open', mouth: 'flat', look: [1, 0], turn: -k * 2});
  else kid(540, 1560, 1.25, {view: 'back', bag: 0}); });
// 9 · « au-dessus de la haie, un chapeau blanc avance… la haie fait deux mètres »
scene(21.85, 25.7, t => { const k = E(t, 21.85, 3.8); cam(540, 1000, lerp(1, .92, k));
  sky('#8ccaf2', '#d8efff', 0, 900); cloud(150, 220, .9);
  const hx = lerp(-260, 700, E(t, 21.9, 3.6)), bob = Math.sin(t * 5) * 6;
  g.save(); g.translate(hx, 650 + bob); g.scale(1.3, 1.3); sh(el(0, 0, 230, 46), HAT, 6); sh(() => { g.moveTo(-95, -4); g.quadraticCurveTo(-98, -106, 0, -112); g.quadraticCurveTo(98, -106, 95, -4); g.closePath(); }, HAT, 6);
  sh(() => { g.moveTo(-96, -16); g.quadraticCurveTo(0, 0, 96, -16); g.lineTo(95, -44); g.quadraticCurveTo(0, -28, -95, -44); g.closePath(); }, '#141216', 0); g.restore();
  hedge(-400, 620, 1900, 1000); g.fillStyle = pat(GRASS, 'gr'); g.fillRect(-400, 1560, 1900, 600);
  kid(540, 1880, .62, {view: 'back'});
  if (t > 24.2) { const a = E(t, 24.2, .3); g.globalAlpha = a; g.strokeStyle = '#ffffff'; g.lineWidth = 6; g.setLineDash([18, 14]);
    g.beginPath(); g.moveTo(980, 620); g.lineTo(980, 1560); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#ffffff'; g.font = 'bold 64px "DejaVu Sans Condensed", sans-serif'; g.textAlign = 'right'; g.fillText('2 m', 950, 1100); g.globalAlpha = 1; } });
// 10 · « sous le chapeau, deux yeux te regardent, puis ils sourient »
scene(25.7, 28.5, t => { const k = E(t, 25.7, 2.8); cam(540, 900, lerp(1.0, 1.25, k));
  sky('#9ccfee', '#dff1ff', 0, 900);
  ladyHead(540, 860, 2.6, {grin: E(t, 27.25, .55), stare: 1, lx: Math.sin(t * .7) * .3});
  hedge(-300, 1190, 1700, 900);
  g.fillStyle = '#2f6b33'; for (let i = 0; i < 26; i++) { const x = (i * 97) % 1200 - 60, y = 1080 + (i * 37) % 80; g.beginPath(); g.ellipse(x, y + 80, 40, 22, i, 0, 7); g.fill(); } });
// 11 · « ta grand-mère devient toute pâle »
scene(28.5, 30.3, t => { const k = E(t, 28.6, 1.2); cam(540, 820, 1.5);
  sky('#e8d8b8', '#cdb890', 0, 1920); house(540, 1500, 1.3);
  granny(540, 1500, 1.7, {pale: k, eyes: 'wide', worry: 1, arms: [[.3, 1.6], [.3, 1.6]]});
  if (k > .3) { g.strokeStyle = `rgba(30,30,40,${.6 * k})`; g.lineWidth = 6; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(700 + i * 30, 560 - i * 20); g.lineTo(730 + i * 30, 520 - i * 20); g.stroke(); } } });
// 12 · « elle t'enferme dans ta chambre avec du sel aux quatre coins »
scene(30.3, 33.45, t => { cam(540, 1000, 1); bedroom(0);
  sh(rr(220, 1380, 640, 300, 30), '#e9eef6', 6); sh(rr(220, 1380, 640, 80, 30), '#ffffff', 5);
  kid(540, 1500, .7, {blanket: 0, eyes: 'open', mouth: 'flat', worry: 1});
  const S = [[60, 1180, 30.9], [1020, 1180, 31.6], [60, 1880, 32.3], [1020, 1880, 33.0]];
  for (const [x, y, ts] of S) if (t > ts) saltPile(x, y, .8 * E(t, ts, .2) + .01);
  const gp = t < 31.3 ? [140, 1400] : t < 32 ? [900, 1400] : t < 32.7 ? [160, 1900] : [920, 1900];
  granny(gp[0], gp[1], .8, {arms: [[.6, .9], [.7, .8]], stern: 1}); });
// 13 · « n'ouvre à personne avant sept heures »
scene(33.45, 35.65, t => { cam(540, 820, 1.35); bedroom(0);
  granny(540, 1620, 1.6, {finger: 1, arms: [[.2, .3], [2.7, .35]], stern: 1, mo: lipAt(t) * 1.1}); });
// 14 · une heure du matin, ça tapote à la fenêtre
scene(35.65, 37.72, t => { cam(540, 1000, lerp(1, 1.08, E(t, 35.65, 2))); const r = bedroom(1);
  g.fillStyle = 'rgba(160,180,255,.15)'; g.fillRect(r.wx, r.wy, 480, 520);
  for (const tk of [35.9, 36.3, 36.7, 37.1]) if (t > tk && t < tk + .15) { g.fillStyle = 'rgba(10,8,16,.6)'; g.beginPath(); g.ellipse(560, 520, 26, 40, .2, 0, 7); g.fill(); }
  sh(rr(220, 1380, 640, 300, 30), '#3a4a70', 6);
  kid(540, 1560, .9, {blanket: 1, eyes: 'wide', mouth: 'scared', look: [.3, -1]});
  clock(860, 1760, .8, '1:00'); });
// 15 · « mon chéri, c'est maman… ouvre-moi, il fait froid » : une ombre sur le shoji
scene(37.72, 41.1, t => { const k = E(t, 37.72, 3.4); cam(540, 700, lerp(1.2, 1.4, k)); const r = bedroom(1);
  g.save(); g.beginPath(); g.rect(r.wx, r.wy, 480, 520); g.clip(); g.fillStyle = 'rgba(170,190,255,.18)'; g.fillRect(r.wx, r.wy, 480, 520);
  shadowAt(540, 560, 1.0, .75); g.restore();
  g.fillStyle = '#1e1a24'; for (let j = 1; j < 4; j++) g.fillRect(r.wx + j * 120 - 4, r.wy, 8, 520); for (let j = 1; j < 5; j++) g.fillRect(r.wx, r.wy + j * 104 - 4, 480, 8);
  kid(540, 1300, .9, {blanket: 1, eyes: 'wide', mouth: 'scared', look: [0, -1]}); });
// 16 · « ta mère est en France… ta chambre est au premier étage »
scene(41.1, 43.9, t => {
  if (t < 42.25) { cam(540, 960, lerp(1, 1.05, P(t, 41.1, 1.2)));
    sky('#a8d8ff', '#eaf6ff', 0, 1920); cloud(160, 300, .8); cloud(820, 480, .6);
    const tw = (x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = '#5a6878'; g.strokeStyle = '#5a6878';
      g.beginPath(); g.moveTo(0, -1000); g.lineTo(40, -560); g.lineTo(-40, -560); g.fill(); g.fillRect(-70, -580, 140, 30);
      g.beginPath(); g.moveTo(-60, -560); g.quadraticCurveTo(-90, -350, -150, -300); g.lineTo(150, -300); g.quadraticCurveTo(90, -350, 60, -560); g.fill(); g.fillRect(-170, -320, 340, 34);
      g.beginPath(); g.moveTo(-150, -290); g.quadraticCurveTo(-200, -100, -290, 0); g.lineTo(-170, 0); g.quadraticCurveTo(0, -230, 170, 0); g.lineTo(290, 0); g.quadraticCurveTo(200, -100, 150, -290); g.fill();
      g.strokeStyle = 'rgba(200,220,240,.35)'; g.lineWidth = 3; for (let i = -1000; i < 0; i += 40) { g.beginPath(); g.moveTo(-300, i); g.lineTo(300, i + 60); g.stroke(); } g.restore(); };
    tw(800, 1500, .9); g.fillStyle = '#9ab89a'; g.fillRect(-300, 1480, 1700, 600);
    mom(380, 2050, 1.15, {smile: 1}); g.fillStyle = '#fff'; g.font = 'bold 90px "DejaVu Sans Condensed", sans-serif'; g.textAlign = 'center'; return; }
  const k = E(t, 42.25, 1.6); cam(540, 1050, lerp(.95, 1.05, k));
  sky('#0e1430', '#283258', 0, 1300); g.fillStyle = '#f4f0dc'; g.beginPath(); g.arc(820, 260, 70, 0, 7); g.fill();
  hedge(-300, 1180, 1700, 200, 1); g.fillStyle = '#20242e'; g.fillRect(-300, 1360, 1700, 700);
  house(540, 1400, 1.0, 1, 1);
  lady(800, 1520, .68, {grin: .2, arms: [[.1, .05], [.35, -.2]], headTilt: -.15}); });
// 17 · « le sel devient noir, puis la voix se met à rire »
scene(43.9, 47.72, t => { const laugh = t > 45.9;
  cam(laugh ? 540 : 820, laugh ? 1000 : 1770, laugh ? 1 : 2.6, laugh ? Math.sin(t * 30) * .012 : 0); const r = bedroom(1);
  g.save(); g.beginPath(); g.rect(r.wx, r.wy, 480, 520); g.clip(); g.fillStyle = 'rgba(170,190,255,.18)'; g.fillRect(r.wx, r.wy, 480, 520); if (laugh) shadowAt(540, 560, 1.0, .8); g.restore();
  for (const [x, y] of [[60, 1180], [1020, 1180], [60, 1880]]) saltPile(x, y, .8, E(t, 44.6, 1.5));
  saltPile(820, 1820, 1.0, E(t, 44.4, 1.4));
  if (laugh) { sh(rr(220, 1380, 640, 300, 30), '#3a4a70', 6); kid(540, 1560, .9, {blanket: 1, eyes: 'wide', mouth: 'scared', pale: .5}); } });
// 18 · « po po po »
scene(47.72, 49.05, t => { cam(540, 650, 1.5); const r = bedroom(1);
  g.save(); g.beginPath(); g.rect(r.wx, r.wy, 480, 520); g.clip(); g.fillStyle = 'rgba(170,190,255,.18)'; g.fillRect(r.wx, r.wy, 480, 520); shadowAt(540, 560, 1.05, .85); g.restore();
  g.fillStyle = '#1e1a24'; for (let j = 1; j < 4; j++) g.fillRect(r.wx + j * 120 - 4, r.wy, 8, 520); for (let j = 1; j < 5; j++) g.fillRect(r.wx, r.wy + j * 104 - 4, 480, 8);
  rings(540, 520, t, 'rgba(255,80,80,'); });
// 19 · « à sept heures, on te met dans une camionnette, les yeux fermés »
scene(49.05, 52.0, t => { cam(540, 1050, 1);
  sky('#c8d8e8', '#eef4f8', 0, 1000); hedge(-300, 760, 1700, 300); g.fillStyle = '#b0a080'; g.fillRect(-300, 1040, 1700, 900);
  house(540, 1100, .85); clock(540, 230, .9, '7:00');
  van(560, 1560, 1.0);
  const w = E(t, 49.3, 2.4);
  granny(lerp(120, 330, w), 1760, .9, {arms: [[.2, .3], [1.2, .5]], worry: 1});
  kid(lerp(250, 450, w), 1780, .75, {eyes: 'closed', mouth: 'flat', run: t * 8, runA: t < 51.7 ? .4 : 0}); });
// 20–21 · dans la camionnette : « contre ta vitre, ça tapote… tu ouvres un œil »
function vanInside(t, shake = 1) {
  fullRect('#3a3e4a'); const wx = 120, wy = 340;
  g.save(); g.beginPath(); g.roundRect(wx, wy, 840, 700, 40); g.clip();
  sky('#b8cce0', '#e6eef4', wy, wy + 400);
  const off = (t * 900) % 600;
  for (let i = -1; i < 4; i++) { g.fillStyle = '#7aa84a'; g.fillRect(wx - off + i * 600, wy + 420, 600, 400); g.fillStyle = '#5a8a3a'; for (let j = 0; j < 12; j++) g.fillRect(wx - off + i * 600 + j * 50, wy + 420, 20, 400); }
  hedge(wx - (t * 300) % 400 - 400, wy + 300, 2400, 160);
  return {wx, wy, end: () => { g.restore(); sh(rr(wx, wy, 840, 700, 40), null, 14); sh(rr(wx - 30, wy - 30, 900, 760, 60), null, 18, '#24262e'); }};
}
scene(52.0, 55.45, t => { const wink = t > 53.75; cam(540, wink ? 1100 : 960, wink ? 1.35 : 1, 0);
  const v = vanInside(t); if (t > 52.1 && t < 53.6) for (const tk of [52.2, 52.6, 53.0]) if (t > tk && t < tk + .14) { g.fillStyle = 'rgba(240,240,236,.85)'; g.beginPath(); g.ellipse(860, 700, 18, 40, 0, 0, 7); g.fill(); }
  v.end();
  sh(rr(-100, 1250, 1300, 700, 60), '#5a3a3a', 6);
  kid(wink ? 500 : 540, wink ? 2170 : 2080, wink ? 1.5 : 1.3, {eyes: wink ? 'wink' : 'closed', mouth: 'flat', worry: wink, look: wink ? [1, -.3] : [0, 0], bob: Math.sin(t * 20) * 3});
  g.fillStyle = '#2a2a30'; g.save(); g.translate(540, wink ? 1850 : 1780); g.rotate(-.5); g.fillRect(-400, -18, 800, 36); g.restore(); });
// 22 · « une robe blanche court à côté… et une tête se penche vers toi »
scene(55.45, 57.35, t => { cam(540, 760, lerp(1.25, 1.45, E(t, 55.45, 1.9)));
  const v = vanInside(t);
  const lean = E(t, 56.15, .7);
  if (lean < 1) { g.save(); g.translate(0, lean * -200); lady(560, 1450, .9, {run: t * 16, runA: 1}); g.restore(); }
  if (lean > 0) { g.save(); g.globalAlpha = cl(lean * 1.5); ladyHead(540, lerp(150, 690, lean), 2.3, {grin: E(t, 56.6, .4), stare: 1}); g.restore(); }
  v.end(); });
// 23 · « au panneau du village, elle s'arrête net »
scene(57.35, 59.88, t => { cam(540, 960, 1);
  sky('#a8b8c8', '#dde6ee', 0, 1000);
  g.fillStyle = '#7a8a7a'; for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(i * 250 - 100, 990, 240, 120, 0, Math.PI, 0); g.fill(); }
  g.fillStyle = '#5f9050'; g.fillRect(-300, 990, 1700, 1000);
  g.fillStyle = '#5a5e66'; g.beginPath(); g.moveTo(140, 1920); g.lineTo(500, 1000); g.lineTo(580, 1000); g.lineTo(940, 1920); g.fill();
  g.strokeStyle = '#f0f0e0'; g.lineWidth = 10; g.setLineDash([60, 50]); g.beginPath(); g.moveTo(540, 1920); g.lineTo(540, 1000); g.stroke(); g.setLineDash([]);
  sh(rr(130, 1060, 16, 360, 4), '#6a6e76', 4); sh(rr(30, 1000, 220, 130, 10), '#2a5aa8', 5);
  g.fillStyle = '#fff'; g.font = 'bold 60px "DejaVu Sans Condensed", sans-serif'; g.textAlign = 'center'; g.fillText('川原村', 140, 1062); g.font = 'bold 30px "DejaVu Sans Condensed", sans-serif'; g.fillText('KAWAHARA', 140, 1108);
  const d = E(t, 57.4, 2.4); van(lerp(560, 545, d), lerp(1700, 1080, d), lerp(.95, .16, d));
  const stop = 59.25; const lx = t < stop ? lerp(-60, 250, P(t, 57.35, stop - 57.35)) : 250;
  lady(lx, 1500, .48, {run: t * 15, runA: t < stop ? 1 : 0, lean: t < stop ? .06 : 0, grin: .1}); });
// 24 · « une semaine plus tard, en France, tu regardes un film avec ta mère »
scene(59.88, 63.12, t => { cam(540, 1000, lerp(1, 1.05, E(t, 59.9, 3.2))); livingRoom();
  mom(330, 1220, .95, {sit: 1, smile: 1, look: .6}); kid(700, 1240, .78, {eyes: 'open', mouth: 'smile', look: [-.5, .3]});
  tvGlow(t); });
// 25 · « quelqu'un tapote à la fenêtre du salon : mon chéri, c'est maman, ouvre-moi »
scene(63.12, 67.22, t => { const k = E(t, 63.12, 4); cam(750, 600, lerp(1.25, 1.55, k)); const r = livingRoom();
  for (const tk of [63.3, 63.7, 64.1]) if (t > tk && t < tk + .15) { g.fillStyle = '#e8e6e3'; g.beginPath(); g.ellipse(r.wx + 300, r.wy + 340, 16, 36, 0, 0, 7); g.fill(); }
  if (t > 64.6) { g.save(); g.beginPath(); g.rect(r.wx, r.wy, 380, 520); g.clip(); g.globalAlpha = E(t, 64.6, 1.5) * .9; ladyHead(r.wx + 270, r.wy + 360, 1.2, {grin: 0, stare: 1}); g.restore();
    g.fillStyle = '#e8e2d4'; g.fillRect(r.wx + 186, r.wy, 8, 520); g.fillRect(r.wx, r.wy + 256, 380, 8); }
  tvGlow(t); });
// 26 · « ta mère, à côté de toi, n'a pas ouvert la bouche »
scene(67.22, 70.05, t => { cam(420, 760, 1.5); livingRoom();
  mom(330, 1220, .95, {sit: 1, eyes: 'wide', worry: 1, look: .9, arms: [[.3, 1.2], [.2, .4]]});
  kid(700, 1240, .78, {eyes: 'wide', mouth: 'scared', look: [-1, 0], pale: .4}); tvGlow(t); });
// 27 · « po po po » : le visage collé à la vitre
scene(70.05, DUR, t => { const k = E(t, 70.05, 4); cam(540, 900, lerp(1.0, 1.45, k));
  fullRect('#06070c'); const wx = 140, wy = 300;
  g.save(); g.beginPath(); g.rect(wx, wy, 800, 1100); g.clip(); fullRect('#0c1020');
  ladyHead(540, 790, 3.0, {grin: 1, stare: 1}); g.restore();
  g.fillStyle = '#e8e2d4'; g.fillRect(wx + 396, wy, 10, 1100); g.fillRect(wx, wy + 548, 800, 10); sh(rr(wx, wy, 800, 1100, 4), null, 18, '#e8e2d4');
  if (t < 72) rings(540, 1500, t, 'rgba(255,255,255,'); });

// ---------- sous-titres (majuscules, mot clé en rouge) + vignette + grain
const GRAIN = offscreen(540, 960, (q, w, h) => { const d = q.createImageData(w, h); const r = rnd(9); for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 22; } q.putImageData(d, 0, 0); });
function subs(t) {
  const c = D.chunks.find(c => t >= c.s - .02 && t < c.e2); if (!c) return;
  const pop = 1 + .12 * Math.max(0, 1 - (t - c.s) / .12);
  g.setTransform(pop, 0, 0, pop, W / 2 * (1 - pop), 1250 * (1 - pop));
  g.font = '700 86px "DejaVu Sans Condensed", sans-serif'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.lineJoin = 'round';
  const ws = c.ws, sp = 22, wd = ws.map(w => g.measureText(w).width), tot = wd.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  let x = W / 2 - tot / 2;
  ws.forEach((w, i) => { g.lineWidth = 16; g.strokeStyle = '#0a0a0c'; g.strokeText(w, x, 1250); g.fillStyle = i === c.k ? '#ff3b3b' : '#ffffff'; g.fillText(w, x, 1250); x += wd[i] + sp; });
}
function render(t) {
  T = t; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  const s = SC.find(s => t >= s.t0 && t < s.t1) || SC[SC.length - 1];
  g.save(); s.f(t); g.restore();
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  g.fillStyle = rg(540, 900, 500, 1300, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.55)']]); g.fillRect(0, 0, W, H);
  g.drawImage(GRAIN, -((t * 997) % 40), -((t * 613) % 40), W + 80, H + 80);
  // fondus : entrée, coupes clés, fin
  let f = 1 - P(t, 0, .35); for (const c of [35.65, 49.05, 59.88]) f = Math.max(f, 1 - Math.abs(t - c) / .18); f = Math.max(f, P(t, 73.6, 1.2));
  if (f > 0) { g.fillStyle = `rgba(0,0,0,${cl(f)})`; g.fillRect(0, 0, W, H); }
  if (t < 72.2) subs(t);
  g.setTransform(1, 0, 0, 1, 0, 0);
}
window.__render = render; window.__DUR = DUR;
document.fonts.load('700 86px "DejaVu Sans Condensed"').then(() => { render(0); window.__ready = true;
  if (!location.hash.includes('render')) { const a = document.querySelector('audio'); const loop = () => { render(a.currentTime % DUR); requestAnimationFrame(loop); }; loop(); } });
