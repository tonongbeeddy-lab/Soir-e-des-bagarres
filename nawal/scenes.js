// Les scènes du Nawal, minutées sur la voix (voir data.js) ; repère 1080x1920.
const DUR = 76.0, FPS = 30;
let T = 0;
function cam(x, y, z, rot = 0) {
  const sx = nz(T, .5, 1) * 3, sy = nz(T, .6, 2) * 3;
  g.setTransform(z, 0, 0, z, W / 2 - x * z + sx, H / 2 - y * z + sy);
  if (rot) { g.translate(x, y); g.rotate(rot); g.translate(-x, -y); }
}
const lipAt = t => D.lip[Math.min(D.lip.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const talk = (t, a, b) => (t > a && t < b) ? lipAt(t) : 0;
const SC = [];
const scene = (t0, t1, f) => SC.push({t0, t1, f});
const NIGHT = 'rgba(10,16,46,';
function shade(a) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = NIGHT + a + ')'; g.fillRect(0, 0, W, H); g.restore(); }

// chambre chez l'oncle : murs en adobe, fenêtre aux volets bleus, lit, porte en bois
function room(o = {}) {
  const dk = o.dark ?? .62;
  fullRect(mix('#d8b48a', '#161a30', dk));
  g.fillStyle = mix('#c49a70', '#12152a', dk); g.fillRect(-400, 1180, 2000, 900);
  g.strokeStyle = mix('#a88058', '#0e1020', dk); g.lineWidth = 5; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(-400, 1220 + i * i * 12); g.lineTo(1500, 1220 + i * i * 12); g.stroke(); }
  // fenêtre
  const wx = 120, wy = 380;
  sh(rr(wx, wy, 360, 420, 6), o.winSky || '#0c1430', 7);
  if (o.winDraw) { g.save(); g.beginPath(); g.rect(wx, wy, 360, 420); g.clip(); o.winDraw(wx, wy); g.restore(); }
  g.fillStyle = mix('#6a4a32', '#101010', dk); g.fillRect(wx + 176, wy, 8, 420); g.fillRect(wx, wy + 206, 360, 8);
  for (const k of [0, 1]) sh(rr(k ? wx + 370 : wx - 130, wy - 10, 120, 440, 6), mix('#2f6fb0', '#0e1428', dk), 6);
  // porte de la chambre
  const dx = 640, dy = 1180, open = o.open || 0;
  sh(rr(dx - 10, dy - 640, 340, 650, 4), mix('#5a3a24', '#0a0a10', dk), 6);
  g.fillStyle = o.doorLight || '#05060c'; g.fillRect(dx, dy - 630, 320, 630);
  if (o.inDoor) o.inDoor(dx, dy);
  g.save(); g.translate(dx, dy); g.scale(1 - open * .82, 1); door(0, 0, 320, 630, mix('#8a5a34', '#151020', dk), {}); g.restore();
  // cadre « croix » au mur
  sh(rr(520, 420, 60, 90, 4), mix('#6a4a32', '#101010', dk), 4); g.fillStyle = mix('#e8e0c8', '#3a3a48', dk); g.fillRect(546, 430, 8, 70); g.fillRect(530, 450, 40, 8);
  return {wx, wy, dx, dy};
}
function bed(x, y, s, o = {}) {   // le garçon couché, tête à gauche
  g.save(); g.translate(x, y); g.scale(s, s);
  sh(rr(-380, -40, 760, 120, 14), '#5a3a24', 6); sh(rr(-380, -140, 40, 220, 8), '#5a3a24', 6);
  sh(rr(-360, -110, 720, 80, 20), '#e8e4dc', 5);
  sh(el(-260, -130, 90, 40), '#f4f2ec', 5);
  g.save(); g.translate(-250, -190); g.scale(.7, .7);
  sh(el(0, 0, 100, 97), o.pale ? mix(SKIN, '#d8dee6', o.pale) : SKIN, 6);
  sh(() => { g.arc(0, 0, 104, Math.PI * 1.0, Math.PI * 2.0); const sp = [[92, -18], [60, -50], [30, -26], [0, -58], [-30, -30], [-62, -52], [-94, -16]]; for (const [px, py] of sp) g.lineTo(px, py); g.closePath(); }, '#6b3e22', 6);
  sh(() => { g.moveTo(-6, -98); g.quadraticCurveTo(12, -148, 40, -132); g.quadraticCurveTo(18, -120, 16, -94); }, '#6b3e22', 5);
  face(0, 18, {eyes: o.eyes || 'closed', mouth: o.mouth || 'flat', look: o.look || [0, 0], worry: o.worry});
  g.restore();
  sh(() => { g.moveTo(-180, -110); g.quadraticCurveTo(-170, -220, 0, -210); g.quadraticCurveTo(300, -210, 360, -110); g.closePath(); }, '#c84a3a', 6);
  g.strokeStyle = '#a83a2e'; g.lineWidth = 8; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-120 + i * 100, -205); g.lineTo(-110 + i * 100, -112); g.stroke(); }
  g.restore();
}
function clock(x, y, s, txt) { sh(rr(x - 130 * s, y - 70 * s, 260 * s, 140 * s, 20 * s), '#1a1a1e', 5); g.fillStyle = '#ff3a2e'; g.shadowColor = '#ff3a2e'; g.shadowBlur = 25;
  g.font = `bold ${100 * s}px "DejaVu Sans Condensed", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, x, y + 4); g.shadowBlur = 0; }
function flash(t, t0, d = .25) { const a = 1 - P(t, t0, d); if (t > t0 && a > 0) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = `rgba(255,240,200,${a * .85})`; g.fillRect(0, 0, W, H); g.restore(); } }
function courtyard(t, night = 1, o = {}) {   // la cour de l'oncle : mur, feu, porte de la cour
  sky(night ? '#0d1430' : '#8cc8ee', night ? '#26325a' : '#e8f4fa', 0, 900);
  if (night) { g.fillStyle = '#f4f0dc'; g.beginPath(); g.arc(840, 200, 56, 0, 7); g.fill(); }
  sh(rr(-300, 760, 1700, 500, 0), mix('#d98c5f', '#1a1e34', night ? .66 : 0), 6);
  door(720, 1260, 240, 420, mix('#3a7d4f', '#101428', night ? .66 : 0), {});
  g.fillStyle = mix('#c8a27a', '#1a1a26', night ? .66 : 0); g.fillRect(-300, 1260, 1700, 800);
}

// =============================== SCÈNES
// 1 · « au Mexique… on peint une croix blanche sur sa porte avant la nuit »
scene(0, 4.1, t => { const k = E(t, 0, 4.1); cam(520, 1150, lerp(1.25, 1.4, k));
  street(0, [1, 0, 1], {sunset: 1}); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.restore();
  const c = E(t, 2.3, 1.5); door(430, 1500, 220, 420, '#3a7d4f', {cross: c});
  const bx = 540 + (c < .5 ? 0 : (c - .5) * 2 * 50 - 25), by = 1500 - 420 * .62 + (c < .5 ? -70 + c * 2 * 140 : -28);
  granny(300, 1560, .8, {kim: '#8a4a3a', apron: '#e8dcc0', arms: [[.12, .2], [2.2, -.2]], flip: 1});
  line([[bx - 60, by + 40], [bx, by]], 10, '#8a5a34', 3); sh(rr(bx - 8, by - 14, 22, 28, 4), '#f8f6f0', 3);
  sh(rr(200, 1480, 70, 80, 10), '#9aa0a8', 4); });
// 2 · « si on oublie… quelque chose entre, à quatre pattes »
scene(4.1, 7.45, t => { cam(540, 1250, lerp(1.2, 1.35, E(t, 4.1, 3.3))); street(1, [1, 0, 1]);
  const op = E(t, 5.3, .8); g.fillStyle = '#05060c'; g.fillRect(430, 1080, 220, 420);
  if (t > 6.0) { g.save(); g.beginPath(); g.rect(430, 1080, 220, 420); g.clip(); nawal(lerp(780, 520, E(t, 6.0, 1.4)), 1500, .5, {run: t * 9, runA: 1, flip: 1}); g.restore(); }
  g.save(); g.translate(430, 1500); g.scale(1 - op * .8, 1); door(0, 0, 220, 420, mix('#3a7d4f', '#101428', .68), {}); g.restore();
  if (t > 6.0) nawal(lerp(780, 380, E(t, 6.0, 1.4)), 1560, .55, {run: t * 9, runA: 1, flip: 1}); });
// 3 · « là-bas, on l'appelle le nawal »
scene(7.45, 9.3, t => { const k = E(t, 7.45, 1.9); cam(540, 900, lerp(1.0, 1.12, k)); fullRect('#06070c');
  g.fillStyle = rg(540, 900, 50, 700, [[0, 'rgba(40,60,40,.5)'], [1, 'rgba(0,0,0,0)']]); g.fillRect(0, 0, W, H);
  nawalFace(540, 860, 1.9, {jaw: .3 + .2 * Math.sin(t * 3), breath: (t * .8) % 1}); });
// 4 · « le jour, c'est quelqu'un du village » : son ombre est celle d'un chien
scene(9.3, 11.05, t => { cam(540, 1150, 1.05); sky('#f6d8a0', '#fbe8c8', 0, 900);
  sh(rr(-300, 620, 1700, 900, 0), '#e2b36a', 6); g.fillStyle = '#c8a27a'; g.fillRect(-300, 1500, 1700, 600);
  const x = lerp(760, 640, E(t, 9.3, 1.8));
  g.save(); g.globalAlpha = .45; g.fillStyle = '#5a3a20'; g.translate(x - 360, 1500); g.transform(1, 0, -.4, .95, 0, 0); g.scale(-1, 1);
  g.filter = 'blur(2px)'; nawalSil(); g.restore(); g.filter = 'none';
  neighbour(x, 1520, .95, {arms: [[.12, .15], [.2, .2]]}); });
// 5 · « la nuit, il laisse ses jambes près du feu, et il part avec des pattes de chien »
scene(11.05, 14.85, t => { cam(540, 1180, 1); courtyard(t, 1);
  const gone = E(t, 12.9, .6);
  fire(300, 1560, 1.0, t); legsAlone(560, 1640, .9);
  if (t < 13.3) { g.globalAlpha = 1 - gone; neighbour(560, 1640, .9, {}); g.globalAlpha = 1; }
  if (t > 12.9) nawal(lerp(620, 1400, E(t, 13.3, 1.5)), 1700, .7, {run: t * 12, runA: t > 13.3 ? 1 : 0}); shade(.15); });
// 6 · « si on le blesse, au matin, quelqu'un du village se réveille avec la même blessure »
scene(14.85, 19.1, t => {
  if (t < 16.4) { cam(540, 1300, 1.1); courtyard(t, 1); nawal(lerp(300, 700, E(t, 14.85, 1.5)), 1700, .75, {run: t * 12, runA: 1, wound: t > 15.4 ? 1 : 0, howl: t > 15.4 && t < 16});
    if (t > 15.35 && t < 15.6) { g.fillStyle = '#ffd27a'; g.beginPath(); g.arc(860, 1400, 40, 0, 7); g.fill(); } return; }
  const k = E(t, 16.4, 2.6); cam(540, 1000, lerp(1.15, 1.35, k)); room({dark: .1, winSky: '#a8d8f0'});
  sh(rr(100, 1180, 880, 140, 14), '#5a3a24', 6); sh(rr(120, 1080, 840, 110, 20), '#e8e4dc', 5);
  neighbour(540, 1560, 1.0, {arms: [[.12, .15], [2.4, 1.0]], angry: 0});
  g.fillStyle = '#b01820'; g.beginPath(); g.ellipse(470, 1015, 26 * E(t, 17, .6) + 4, 20 * E(t, 17, .6) + 4, .3, 0, 7); g.fill(); });
// 7 · « cet été, tu dors chez ton oncle… sa porte est la seule de la rue sans croix »
scene(19.1, 22.7, t => { const k = E(t, 19.1, 3.6); cam(lerp(540, 540, k), lerp(1200, 1250, k), lerp(1.0, 1.15, k)); street(0, [1, 0, 1], {sunset: 1});
  kid(lerp(-100, 330, E(t, 19.1, 2.2)), 1760, .75, {bag: 1, run: t * 9, runA: t < 21.3 ? .6 : 0, look: [1, 0]});
  if (t > 21.4) { g.strokeStyle = '#ff3b3b'; g.lineWidth = 10; g.globalAlpha = E(t, 21.4, .3); g.beginPath(); g.ellipse(540, 1290, 160, 250, 0, 0, 7); g.stroke(); g.globalAlpha = 1; } });
// 8 · « quand tu lui demandes pourquoi, il sourit. Chez nous, on n'en a pas besoin »
scene(22.7, 26.12, t => { cam(500, 1100, 1.25); street(0, [1, 0, 1], {sunset: 1});
  uncle(600, 1560, .95, {smile: t > 23.6, mo: talk(t, 24.5, 26.1), arms: t > 24.5 ? [[.12, .12], [2.5, .2]] : [[.12, .12], [.12, .12]]});
  kid(260, 1640, .72, {look: [1, -1], mouth: t < 23.6 ? 'o' : 'flat', flip: 0}); });
// 9 · « cette nuit-là, des griffes grattent aux portes des voisins, une par une »
scene(26.12, 30.05, t => {
  if (t < 27.9) { cam(540, 1150, 1.2); room({}); bed(540, 1420, 1.0, {eyes: 'wide', mouth: 'flat', look: [1, -.5]}); clawMarks(800, 700, t, 1, .7); shade(.1); return; }
  cam(540, 1300, 1.05); street(1, [1, 0, 1]);
  const px = lerp(160, 960, E(t, 27.9, 2.2)); nawal(px - 100, 1560, .45, {run: t * 8, runA: .5});
  const d = px < 450 ? 0 : px < 850 ? 1 : 2; clawMarks([140, 540, 940][d], 1260, t, 1, .8); });
// 10 · « devant chaque croix, elles s'arrêtent, puis elles repartent »
scene(30.05, 32.75, t => { cam(240, 1260, 1.6); street(1, [1, 0, 1]);
  const stop = t > 30.4 && t < 31.9; nawal(lerp(-300, 200, E(t, 30.05, .4)) + (t > 31.9 ? (t - 31.9) * 700 : 0), 1560, .55, {run: t * 8, runA: stop ? 0 : .6, sniff: stop ? .6 : 0}); });
// 11 · « un coup de feu claque, suivi d'un hurlement qui n'a rien d'un chien »
scene(32.75, 36.2, t => { const howl = t > 33.6;
  cam(540, 1300, howl ? lerp(1.2, 1.5, E(t, 33.6, 2.6)) : 1.05, howl ? Math.sin(t * 40) * .008 : 0); street(1, [1, 0, 1]);
  nawal(560, 1600, .7, {howl, wound: t > 33.1 ? 1 : 0, flip: 1});
  if (t > 32.95 && t < 33.15) { g.fillStyle = '#ffe08a'; g.beginPath(); g.arc(760, 950, 50, 0, 7); g.fill(); }
  flash(t, 32.95, .3); });
// 12 · « au matin, le voisin montre du sang sur sa porte. Il l'a touché à l'épaule »
scene(36.2, 40.05, t => { cam(400, 1150, 1.2); street(0, [1, 0, 1], {blood: [E(t, 36.4, .6), 0, 0]});
  neighbour(330, 1620, .9, {point: 1, arms: [[.12, .15], [1.5, .4]], rifle: 1, mo: talk(t, 36.3, 40), angry: 1, flip: 1});
  kid(650, 1700, .7, {eyes: 'wide', mouth: 'o', look: [-1, 0], worry: 1}); });
// 13 · « ton oncle sort voir, en chemise à manches longues, en plein mois d'août »
scene(40.05, 43.25, t => { const k = E(t, 40.05, 3.2); cam(560, 1100, lerp(1.0, 1.2, k)); street(0, [1, 0, 1]);
  g.fillStyle = 'rgba(255,230,140,.25)'; g.fillRect(-500, -500, 2200, 3000);
  g.fillStyle = '#fff2a0'; g.shadowColor = '#ffd84a'; g.shadowBlur = 60; g.beginPath(); g.arc(900, 250, 80, 0, 7); g.fill(); g.shadowBlur = 0;
  uncle(560, 1570, .95, {smile: 0}); kid(220, 1660, .7, {look: [1, -1]});
  if (t > 41.7) { g.fillStyle = '#7ac0f0'; for (const [dx, dy] of [[-60, -770], [70, -740]]) { g.beginPath(); g.ellipse(560 + dx * .95, 1570 + dy * .95 + (t - 41.7) * 30, 8, 12, 0, 0, 7); g.fill(); } } });
// 14 · « quand il lève le bras, il grimace »
scene(43.25, 45.35, t => { const up = E(t, 43.4, .6); cam(560, 900, 1.6); street(0, [1, 0, 1]);
  uncle(560, 1570, .95, {grimace: t > 44, arms: [[.12, .12], [lerp(.12, 2.7, up), .2]], blood: E(t, 44.2, .8)}); });
// 15 · « la nuit suivante, tu fais semblant de dormir. À deux heures, la porte de la cour grince »
scene(45.35, 50.0, t => {
  if (t < 47.55) { cam(400, 1250, 1.5); room({}); bed(540, 1420, 1.0, {eyes: t > 46.6 ? 'wink' : 'closed', mouth: 'flat'}); shade(.1); return; }
  cam(540, 1150, 1.05); courtyard(t, 1); fire(260, 1560, .9, t, 1); clock(540, 340, .9, '2:00');
  g.save(); g.translate(720, 1260); g.scale(1 - E(t, 48.3, 1.2) * .7, 1); door(0, 0, 240, 420, mix('#3a7d4f', '#101428', .66), {}); g.restore(); shade(.12); });
// 16 · « par la fenêtre, près des braises, tu vois deux jambes, debout, toutes seules »
scene(50.0, 53.9, t => { const k = E(t, 50, 3.9); cam(300, 600, lerp(1.4, 2.2, k));
  room({winDraw: (wx, wy) => { g.save(); g.translate(wx, wy); g.scale(.5, .5); g.translate(-80, -1000); courtyard(t, 1); fire(260, 1560, .9, t, 1); legsAlone(560, 1640, .9); g.restore(); }});
  bed(540, 1420, 1.0, {eyes: 'wide', mouth: 'scared', look: [-1, -1]}); shade(.08); });
// 17 · « puis la porte de ta chambre s'ouvre, et quelque chose entre à quatre pattes »
scene(53.9, 57.7, t => { cam(640, 1100, 1.1); const op = E(t, 54.3, 1.4);
  room({open: op, inDoor: (dx, dy) => { if (t > 55.4) nawal(lerp(dx + 500, dx + 140, E(t, 55.4, 1.6)), dy, .55, {run: t * 6, runA: .5, flip: 1}); }});
  bed(380, 1560, .85, {eyes: 'wink', mouth: 'flat', look: [1, 0]});
  if (t > 56.4) nawal(lerp(760, 640, E(t, 56.4, 1.3)), 1300, .62, {run: t * 6, runA: .5, flip: 1}); shade(.1); });
// 18 · « il renifle ton cou, longtemps, puis il repart sans un bruit »
scene(57.7, 61.15, t => { cam(480, 880, 1.6);
  room({}); bed(540, 1420, 1.0, {eyes: 'closed', mouth: 'scared', worry: 1, pale: .4});
  const away = E(t, 59.8, 1.3);
  g.save(); g.globalAlpha = 1 - away; nawalFace(lerp(560, 760, away), 830 + Math.sin(t * 6) * 10, .9, {breath: (t * 1.2) % 1, jaw: .1}); g.restore(); shade(.1); });
// 19 · « dix ans plus tard, tu peins toujours une croix blanche sur ta porte, chaque soir »
scene(61.15, 64.85, t => { const k = E(t, 61.15, 3.7); cam(540, 1050, lerp(1.0, 1.1, k));
  fullRect('#3a4058'); g.fillStyle = '#2a2e40'; g.fillRect(-300, 1500, 1700, 600);
  door(380, 1500, 320, 620, '#5a3a2a', {cross: E(t, 62.2, 2)});
  kid(240, 1640, 1.15, {shirt: '#2f8a8a', stripe: '#2a7070', pants: '#2f3e5e', view: 'back', arms: [[.12, .15], [-2.1, -.2]]});
  sh(rr(130, 1580, 80, 90, 10), '#9aa0a8', 4); });
// 20 · « ce soir, la pluie l'a effacée »
scene(64.85, 66.8, t => { cam(540, 1000, 1.3); fullRect('#1a1e2c'); g.fillStyle = '#141824'; g.fillRect(-300, 1500, 1700, 600);
  door(380, 1500, 320, 620, '#3a2a22', {cross: 1, crossA: 1 - E(t, 65, 1.6), drip: E(t, 64.9, 1.6)}); rainFx(t); });
// 21 · « à deux heures, des griffes grattent à ta porte, puis une voix que tu connais »
scene(66.8, 70.65, t => { cam(540, 1000, lerp(1.0, 1.2, E(t, 66.8, 3.8))); fullRect('#121626'); g.fillStyle = '#0c0e18'; g.fillRect(-300, 1500, 1700, 600);
  door(380, 1500, 320, 620, '#3a2a22', {scratch: t > 67.4 ? 1 : 0});
  clock(870, 400, .7, '2:00');
  kid(540, 1950, 1.6, {shirt: '#2f8a8a', stripe: '#2a7070', pants: '#2f3e5e', view: 'back'});
  if (t > 67.0 && t < 68.8) clawMarks(540, 1150, t, 1.2, .9); });
// 22 · « bonsoir, mon grand. Tu as oublié ta croix »
scene(70.65, DUR, t => { const k = E(t, 70.65, 3); cam(540, 900, lerp(1.0, 1.3, k)); fullRect('#05060a');
  g.save(); g.beginPath(); g.arc(540, 900, 420, 0, 7); g.clip(); fullRect('#20263a');
  g.save(); g.translate(540, 900); g.scale(1.35, 1.35); g.translate(-540, -900); uncle(540, 2000, 1.6, {grin: 1, glow: t > 71.8, mo: talk(t, 70.7, 72.8)}); g.restore();
  g.fillStyle = rg(540, 900, 200, 430, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.85)']]); g.fillRect(0, 0, W, H); g.restore();
  sh(el(540, 900, 430, 430), null, 24, '#3a3a40'); });
function nawalSil() { g.save(); g.scale(.9, .9); g.translate(0, 0);
  g.beginPath(); g.ellipse(0, -380, 240, 90, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(250, -470, 110, 60, -.4, 0, 7); g.fill();
  g.beginPath(); g.moveTo(320, -540); g.lineTo(300, -640); g.lineTo(260, -520); g.fill(); g.beginPath(); g.moveTo(330, -470); g.lineTo(440, -420); g.lineTo(320, -420); g.fill();
  for (const [x, a] of [[-180, -.2], [-120, .2], [150, -.1], [200, .2]]) { g.save(); g.translate(x, -340); g.rotate(a); g.fillRect(-14, 0, 28, 340); g.restore(); }
  g.beginPath(); g.moveTo(-230, -380); g.quadraticCurveTo(-380, -420, -400, -280); g.lineTo(-380, -280); g.quadraticCurveTo(-360, -380, -230, -350); g.fill(); g.restore(); }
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
  let f = 1 - P(t, 0, .35); for (const c of [26.12, 45.35, 61.15]) f = Math.max(f, 1 - Math.abs(t - c) / .18); f = Math.max(f, P(t, 74.4, 1.2));
  if (f > 0) { g.fillStyle = `rgba(0,0,0,${cl(f)})`; g.fillRect(0, 0, W, H); }
  if (t < 73.4) subs(t);
  g.setTransform(1, 0, 0, 1, 0, 0);
}
window.__render = render; window.__DUR = DUR;
document.fonts.load('700 86px "DejaVu Sans Condensed"').then(() => { render(0); window.__ready = true;
  if (!location.hash.includes('render')) { const a = document.querySelector('audio'); const loop = () => { render(a.currentTime % DUR); requestAnimationFrame(loop); }; loop(); } });
