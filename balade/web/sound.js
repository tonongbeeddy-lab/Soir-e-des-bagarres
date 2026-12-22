// Ambiance synthétisée : oiseaux, pas, petites notes.
export class Sound {
  constructor() { this.muted = false; }
  start() {
    if (this.ctx) return;
    try { this.ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; }
    const c = this.ctx, n = c.sampleRate;
    this.noise = c.createBuffer(1, n, n); const d = this.noise.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    const chirp = () => { if (!this.muted) { const f = 2200 + Math.random() * 2200, k = 2 + (Math.random() * 4 | 0); for (let i = 0; i < k; i++) this.tone(f * (1 + Math.random() * .15), i * .11, .08, .018, f * 1.3); } setTimeout(chirp, 900 + Math.random() * 3200); };
    chirp();
  }
  tone(f, at, dur, vol, to) {
    const c = this.ctx; if (!c || this.muted) return;
    const t = c.currentTime + at, o = c.createOscillator(), g = c.createGain();
    o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .01); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + .02);
  }
  step() {
    const c = this.ctx; if (!c || this.muted) return;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime;
    s.buffer = this.noise; f.type = 'lowpass'; f.frequency.value = 600 + Math.random() * 500;
    g.gain.setValueAtTime(.12, t); g.gain.exponentialRampToValueAtTime(.0001, t + .09);
    s.connect(f).connect(g).connect(c.destination); s.start(t, Math.random() * .8, .1);
  }
  hello(name) { const f = { awa: 660, koffi: 392, adjo: 523, senan: 330 }[name]; this.tone(f, 0, .18, .07); this.tone(f * 1.25, .14, .24, .07); }
  win() { [523, 659, 784, 1047].forEach((f, i) => this.tone(f, .35 + i * .13, .35, .08)); }
}
