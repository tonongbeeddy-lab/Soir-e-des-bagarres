// Personnages personnalisables : corps, visage, coiffure, vêtements, couleurs et animations.
import * as THREE from 'three';
import { GLTFLoader } from './lib/addons/loaders/GLTFLoader.js';
import { clone } from './lib/addons/utils/SkeletonUtils.js';

export const CHOIX = {
  sexe: { homme: 'Homme', femme: 'Femme' },
  teint: { clair: 'Clair', mat: 'Mat', fonce: 'Foncé' },
  coif: {
    homme: { court_: 'Court', mi: 'Mi-long', meche: 'Mèche', afro_: 'Afro', tresses: 'Tresses', aucune: 'Rasé' },
    femme: { long: 'Longs', carre: 'Carré', court_: 'Court', afro_: 'Afro', tresses: 'Tresses', aucune: 'Rasé' },
  },
  haut: { tshirt: 'T-shirt', sweat: 'Sweat', veste: 'Veste en cuir', debardeur: 'Débardeur' },
  bas: { homme: { jean: 'Jean', cargo: 'Cargo', short: 'Short' }, femme: { jean: 'Jean', cargo: 'Cargo', short: 'Short', jupe: 'Jupe' } },
  pieds: { baskets: 'Baskets', bottes: 'Bottes' },
  acc: { rien: 'Aucun', lunettes: 'Lunettes', casquette: 'Casquette', tout: 'Les deux' },
};
export const VISAGE = { nez: 'Nez', levres: 'Lèvres', machoire: 'Mâchoire', menton: 'Menton', rond: 'Rondeur', ovale: 'Ovale' };
export const LOOK = { sexe: 'homme', teint: 'mat', coif: 'court_', haut: 'veste', bas: 'jean', pieds: 'baskets', acc: 'rien',
  cCoif: '#2a1a12', cHaut: '#7a3f22', cBas: '#3f5f94', cPieds: '#f4f4f4', cAcc: '#c8322c', visage: {} };

// vitesse au sol d'un cycle joué normalement (m/s)
const ALLURE = { marche: 1.1, course: 3.6 };
const BODIES = {}, SKINS = {};
export async function charger(onProgress) {
  const L = new GLTFLoader(), T = new THREE.TextureLoader(), part = {}, tick = () => onProgress?.(Object.values(part).reduce((a, b) => a + b, 0) / 2);
  await Promise.all(['homme', 'femme'].map(async s => {
    BODIES[s] = await L.loadAsync(`assets/${s}.glb`, e => { part[s] = e.total ? e.loaded / e.total : .5; tick(); });
    BODIES[s].scene.traverse(o => { if (o.isMesh) { o.name = o.name.replace(s + '_', ''); o.frustumCulled = false; } });
    for (const t of Object.keys(CHOIX.teint)) { const x = await T.loadAsync(`assets/${s}_peau_${t}.jpg`); x.flipY = false; x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 4; SKINS[s + t] = x; }
    part[s] = 1; tick();
  }));
}

export function lookAuHasard(r = Math.random) {
  const pick = a => a[Math.floor(r() * a.length)], sexe = pick(['homme', 'femme']), v = {};
  for (const k in VISAGE) v[k] = (r() - .5) * .9;
  return { sexe, teint: pick(['clair', 'mat', 'fonce', 'fonce', 'fonce']), coif: pick(Object.keys(CHOIX.coif[sexe]).filter(k => k !== 'aucune')),
    haut: pick(Object.keys(CHOIX.haut)), bas: pick(Object.keys(CHOIX.bas[sexe])), pieds: pick(['baskets', 'baskets', 'bottes']), acc: pick(['rien', 'rien', 'lunettes', 'casquette']),
    cCoif: pick(['#17100c', '#2a1a12', '#4a2c18', '#8a5a2c', '#c89a5a', '#b03a5a']), cHaut: pick(['#e8e6e0', '#22252b', '#c8322c', '#2f6fb0', '#e8b23a', '#3a8a5a', '#8a4ab0', '#ef7a9a']),
    cBas: pick(['#3f5f94', '#22252b', '#6a5a44', '#8a8f98', '#27364f']), cPieds: pick(['#f4f4f4', '#22252b', '#c8322c']), cAcc: pick(['#c8322c', '#22252b', '#f4f4f4']), visage: v };
}

const lin = c => new THREE.Color(c);
export class Avatar {
  constructor(look, { leger = false } = {}) { this.root = new THREE.Group(); this.leger = leger; this.poids = {}; this.etat = 'repos'; this.cligne = Math.random() * 4; this.geste = 0; this.habiller(look); }
  habiller(look) {
    const old = this.look; this.look = look = { ...LOOK, ...look };
    if (!old || old.sexe !== look.sexe || this.leger) this.#corps(look.sexe);
    const top = look.haut, longues = top === 'sweat' || top === 'veste', chapeau = look.acc === 'casquette' || look.acc === 'tout';
    const jupe = look.bas === 'jupe', long = look.bas === 'jean' || look.bas === 'cargo';
    let coif = look.coif; if (chapeau && coif === 'afro_') coif = 'court_';
    const drop = [];
    this.corps.traverse(o => {
      if (!o.isMesh) return; const n = o.name; let v = true, col = null;
      if (n.startsWith('peau_')) {
        o.material.map = SKINS[look.sexe + look.teint];
        if (n === 'peau_torse') v = top === 'debardeur'; if (n === 'peau_brashaut') v = !longues; if (n === 'peau_bassin') v = false; if (n === 'peau_jambes') v = !long;
      } else if (n.startsWith('coif_') || n === 'tresses') { v = n === 'tresses' ? coif === 'tresses' : coif.endsWith('_') ? n.startsWith('coif_' + coif) : n === 'coif_' + coif; col = look.cCoif; }
      else if (n.startsWith('haut_')) { v = n === 'haut_' + top; col = look.cHaut; }
      else if (n.startsWith('bas_')) { v = n === 'bas_' + look.bas; col = look.cBas; }
      else if (n.startsWith('pieds_')) { v = n.startsWith('pieds_' + look.pieds); col = look.cPieds; }
      else if (n.startsWith('acc_lunettes')) v = look.acc === 'lunettes' || look.acc === 'tout';
      else if (n === 'acc_casquette') { v = chapeau; col = look.cAcc; }
      o.visible = v; if (col) o.material.color = lin(col);
      if (this.leger && !v) drop.push(o);
    });
    drop.forEach(o => o.parent.remove(o));
    for (const k in VISAGE) this.morph(k, look.visage?.[k] || 0);
  }
  #corps(sexe) {
    if (this.corps) this.root.remove(this.corps);
    const b = BODIES[sexe]; this.corps = clone(b.scene); this.root.add(this.corps); this.morphs = []; this.os = {};
    this.corps.traverse(o => {
      if (o.isBone) this.os[o.name] = o;
      if (!o.isMesh) return;
      o.material = o.material.clone(); o.material.envMapIntensity = .5; o.castShadow = o.receiveShadow = true;
      if (o.material.alphaTest) { o.material.alphaToCoverage = true; if (/^coif_(long|carre|mi|meche)/.test(o.name)) o.material.alphaTest = .28; }
      if (o.morphTargetDictionary) { o.morphTargetInfluences = o.morphTargetInfluences.slice(); this.morphs.push(o); }
    });
    this.avant = null; this.mixer = new THREE.AnimationMixer(this.corps); this.act = {};
    for (const k of ['repos', 'marche', 'course', 'salut']) { const c = b.animations.find(a => a.name.includes(k)); const a = this.act[k] = this.mixer.clipAction(c); a.play(); a.weight = this.poids[k] = k === 'repos' ? 1 : 0; a.time = k === 'repos' ? Math.random() * 5 : 0; }
  }
  morph(k, v) { for (const m of this.morphs) { const i = m.morphTargetDictionary[k]; if (i !== undefined) m.morphTargetInfluences[i] = v; } }
  saluer() { this.geste = 56 / 24; this.act.salut.time = 0; }
  // vitesse en m/s ; vise : bras droit tendu ; assis : pose de conduite ; mort : couché
  animer(dt, vitesse = 0, { vise = false, assis = false, danse = 0 } = {}) {
    const mode = vitesse < .12 ? 'repos' : vitesse < 2.3 ? 'marche' : 'course';
    if (this.geste > 0) this.geste -= dt;
    const but = mode === 'repos' && this.geste > .1 ? 'salut' : mode;
    for (const k in this.act) { this.poids[k] += ((k === but ? 1 : 0) - this.poids[k]) * Math.min(1, dt * 9); this.act[k].weight = this.poids[k]; }
    if (mode !== 'repos') this.act[mode].timeScale = vitesse / ALLURE[mode];
    if (this.avant) { for (const [b, q] of this.avant) b.quaternion.copy(q); this.avant.clear(); }
    this.mixer.update(dt);
    if (assis) this.#assis();
    if (vise) this.#vise();
    this.corps.position.y = danse ? Math.abs(Math.sin(danse * .8)) * .05 : 0; this.corps.rotation.y = danse ? Math.sin(danse * .4) * .35 : 0;
    if (danse) this.#danse(danse);
    this.cligne -= dt; if (this.cligne < -.15) this.cligne = 2 + Math.random() * 4;
    this.morph('cligne', this.cligne < 0 ? .15 + .85 * Math.sin(Math.PI * -this.cligne / .15) : .15);
  }
  // oriente un os vers une direction donnée dans le repère du personnage
  #dir(nom, x, y, z) {
    const b = this.os[nom], c = b?.children.find(o => o.isBone); if (!c) return;
    this.root.updateWorldMatrix(true, false); b.updateWorldMatrix(true, true);
    const a = b.getWorldPosition(new THREE.Vector3()), e = c.getWorldPosition(new THREE.Vector3()).sub(a).normalize();
    const d = new THREE.Vector3(x, y, z).normalize().transformDirection(this.root.matrixWorld);
    (this.avant ??= new Map()).has(b) || this.avant.set(b, b.quaternion.clone()); const q = new THREE.Quaternion().setFromUnitVectors(e, d), pw = b.parent.getWorldQuaternion(new THREE.Quaternion()), w = b.getWorldQuaternion(new THREE.Quaternion());
    b.quaternion.copy(pw.invert().multiply(q.multiply(w)));
  }
  #danse(t) { for (const [s, k] of [['l', 1], ['r', -1]]) { const a = Math.sin(t * .8 + k), b = Math.sin(t * .4 + k * 1.3); this.#dir('upperarm_' + s, k * .7, -.35 + b * .5, .45); this.#dir('lowerarm_' + s, k * (.25 + a * .3), .75 + b * .4, .55); } }
  #vise() { this.#dir('upperarm_r', .12, -.08, 1); this.#dir('lowerarm_r', .14, .02, 1); this.#dir('hand_r', .1, 0, 1); }
  #assis() {
    for (const [s, k] of [['l', 1], ['r', -1]]) { this.#dir('thigh_' + s, k * .12, -.12, 1); this.#dir('calf_' + s, k * .05, -1, .35); this.#dir('upperarm_' + s, k * .15, -.55, .8); this.#dir('lowerarm_' + s, -k * .1, .12, 1); }
  }
  main() { return this.os.hand_r; }
  liberer() { this.root.removeFromParent(); this.corps.traverse(o => { if (o.isMesh) o.material.dispose(); }); }
}
