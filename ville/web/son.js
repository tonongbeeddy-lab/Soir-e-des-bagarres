// Tous les sons sont synthétisés : pas, moteurs, tirs, sirène, musique de la salle de fête.
export class Son {
  constructor() { this.muet = false; }
  demarrer() {
    if (this.c) return; try { this.c = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    const c = this.c, n = c.sampleRate; this.sortie = c.createGain(); this.sortie.gain.value = this.muet ? 0 : .9; this.sortie.connect(c.destination);
    this.bruit = c.createBuffer(1, n, n); const d = this.bruit.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    this.mo = c.createOscillator(); this.mo.type = 'sawtooth'; this.mo2 = c.createOscillator(); this.mo2.type = 'square'; this.mf = c.createBiquadFilter(); this.mf.type = 'lowpass'; this.mf.frequency.value = 300; this.mg = c.createGain(); this.mg.gain.value = 0; this.mo.connect(this.mf); this.mo2.connect(this.mf); this.mf.connect(this.mg).connect(this.sortie); this.mo.start(); this.mo2.start();
    this.si = c.createOscillator(); this.si.type = 'triangle'; this.sg = c.createGain(); this.sg.gain.value = 0; this.si.connect(this.sg).connect(this.sortie); this.si.start();
    const v = c.createBufferSource(); v.buffer = this.bruit; v.loop = true; const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420; this.vg = c.createGain(); this.vg.gain.value = .012; v.connect(f).connect(this.vg).connect(this.sortie); v.start();
    this.fg = c.createGain(); this.fg.gain.value = 0; this.ff = c.createBiquadFilter(); this.ff.type = 'lowpass'; this.ff.frequency.value = 400; this.ff.connect(this.fg).connect(this.sortie); this.temps = 0; this.prochain = c.currentTime;
    setInterval(() => this.#musique(), 90);
  }
  couper(m) { this.muet = m; if (this.sortie) this.sortie.gain.value = m ? 0 : .9; }
  note(f, at, d, v, type = 'sine', vers, dest = this.sortie) { const c = this.c; if (!c) return; const t = c.currentTime + at, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (vers) o.frequency.exponentialRampToValueAtTime(vers, t + d); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(dest); o.start(t); o.stop(t + d + .03); }
  souffle(at, d, v, freq, type = 'lowpass', dest = this.sortie) { const c = this.c; if (!c) return; const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime + at; s.buffer = this.bruit; f.type = type; f.frequency.setValueAtTime(freq, t); if (type === 'lowpass') f.frequency.exponentialRampToValueAtTime(Math.max(60, freq * .15), t + d); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0001, t + d); s.connect(f).connect(g).connect(dest); s.start(t, Math.random() * .4, d + .05); }
  pas() { this.souffle(0, .09, .1, 700 + Math.random() * 400); }
  tir(arme, v = 1) { const [f, d, k] = { pistolet: [5200, .22, .5], fusil: [3000, .42, .75], mitraillette: [6200, .13, .4] }[arme] || [900, .1, .3]; this.souffle(0, d, k * v, f); this.note(arme === 'fusil' ? 120 : 190, 0, d * .7, .35 * v, 'square', 40); }
  coup() { this.souffle(0, .1, .4, 900); this.note(110, 0, .12, .3, 'sine', 50); }
  choc(v = 1) { this.souffle(0, .3, .5 * v, 1600); this.note(90, 0, .2, .3 * v, 'square', 40); }
  boum() { this.souffle(0, 1.3, .9, 1200); this.note(80, 0, .9, .7, 'sine', 25); }
  argent() { [880, 1175].forEach((f, i) => this.note(f, i * .08, .2, .12)); }
  bulle() { this.note(520, 0, .07, .12, 'triangle', 820); }
  gagne() { [523, 659, 784, 1047].forEach((f, i) => this.note(f, i * .12, .3, .14, 'triangle')); }
  perdu() { [330, 262, 196].forEach((f, i) => this.note(f, i * .22, .4, .16, 'triangle')); }
  ambiance(dt, { moteur = 0, type = '', sirene = 0, fete = 0, dedans = false }) {
    const c = this.c; if (!c) return; const t = c.currentTime; this.temps += dt; const av = type === 'avion', mt = type === 'moto', f = moteur ? (av ? 62 : mt ? 58 : 38) + moteur * (av ? 60 : mt ? 130 : 95) : 30;
    this.mo.frequency.setTargetAtTime(f, t, .08); this.mo2.frequency.setTargetAtTime(f * .5, t, .08); this.mf.frequency.setTargetAtTime(240 + moteur * 900, t, .1); this.mg.gain.setTargetAtTime(type ? .05 + moteur * .06 : 0, t, .1);
    this.si.frequency.setTargetAtTime(Math.sin(this.temps * 5) > 0 ? 780 : 560, t, .03); this.sg.gain.setTargetAtTime(sirene * .07, t, .2); this.fg.gain.setTargetAtTime(fete * .55, t, .3); this.ff.frequency.setTargetAtTime(dedans ? 9000 : 320, t, .2); this.fete = fete;
  }
  #musique() { // rythme de danse original, 112 bpm
    const c = this.c, pas = 60 / 112 / 4; if (this.prochain < c.currentTime) this.prochain = c.currentTime + .05;
    while (this.prochain < c.currentTime + .25) { const k = this.k = ((this.k ?? -1) + 1) % 64, at = this.prochain - c.currentTime, D = this.ff; this.prochain += pas; if (!(this.fete > .01)) continue;
      if (k % 4 === 0) this.note(120, at, .22, .9, 'sine', 42, D); if (k % 8 === 4) this.souffle(at, .14, .35, 1800, 'bandpass', D); if (k % 2) this.souffle(at, .04, .14, 7000, 'highpass', D); if ([3, 6, 11, 14].includes(k % 16)) this.note(880, at, .05, .12, 'square', 700, D);
      const b = [55, 55, 65.4, 49][k >> 4]; if ([0, 3, 6, 10, 12].includes(k % 16)) this.note(b, at, .2, .5, 'triangle', b, D);
      if ([0, 3, 6, 8, 11, 14].includes(k % 16)) { const m = [[440, 523, 659], [440, 523, 659], [523, 659, 784], [392, 494, 587]][k >> 4]; this.note(m[(k * 5 + (k >> 3)) % 3], at, .22, .13, 'sawtooth', null, D); } }
  }
}
