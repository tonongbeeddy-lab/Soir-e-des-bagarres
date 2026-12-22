# Bande-son : python son.py <voix.mp3> <sortie.wav>. Tous les bruitages sont synthétisés ici.
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
def gaussian_filter1d(x, s): f = np.fft.rfftfreq(len(x)); return np.fft.irfft(np.fft.rfft(x) * np.exp(-2 * (np.pi * f * s) ** 2), len(x))   # par FFT : rapide même pour de longues durées
from scipy.io import wavfile
SR = 48000; D = 41.6; n = int(SR * D); g = np.random.default_rng(3); M = np.zeros((n, 2)); MU = np.zeros((n, 2)); T = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x); lp = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x); br = lambda d: g.normal(0, 1, int(d * SR)); nz = lambda x: x / (np.abs(x).max() + 1e-9)
def met(x, t, v=.3, p=0., B=None):
    B = M if B is None else B; i = int(t * SR); x = x[:max(0, n - i)]; B[i:i + len(x), 0] += x * v * np.sqrt((1 - p) / 2) * 1.41; B[i:i + len(x), 1] += x * v * np.sqrt((1 + p) / 2) * 1.41
env = lambda d, a, r: np.minimum(1, T(d) / a) * np.minimum(1, (d - T(d)) / r)
def souffle(d, f0, f1, pic=.6):  # passage d'air dont la couleur glisse
    t = T(d) / d; x = br(d); o = np.zeros_like(x); B = 14
    for k in range(B): c = 180 * (9000 / 180) ** (k / (B - 1)); f = f0 * (f1 / f0) ** t; o += bp(x, c * .8, min(c * 1.25, 20000)) * np.exp(-(np.log2(f / c) / .55) ** 2)
    return nz(o * np.where(t < pic, (t / pic) ** 2.2, ((1 - t) / (1 - pic)) ** 1.5))
def coup(f=60, d=.7, cl=.3): t = T(d); return nz(np.sin(2 * np.pi * (f * t + f * .9 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / (d * .26)) + cl * lp(br(d), 2500) * np.exp(-t / .012))
def pop(f=520): t = T(.16); return nz(np.sin(2 * np.pi * (f * t + 500 * t * t * 3)) * np.exp(-t / .035))
def cloche(f, d=1.6): t = T(d); return nz(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (d * q)) for m, a, q in ((1, 1, .3), (2.0, .5, .2), (3.01, .25, .12), (5.4, .12, .06))))
def pas(f=1.): d = .22; t = T(d); gr = (g.random(len(t)) > .985) * g.random(len(t)); return nz(bp(fftconvolve(gr, np.exp(-T(.004) / .0012))[:len(t)] + br(d) * .10, 500 * f, 6500) * np.minimum(1, t / .02) * np.exp(-t / .075))
def grogne(d, f=52, dur=.8): t = T(d); vib = f * (1 + .12 * np.sin(2 * np.pi * 3.1 * t) - .25 * t / d) + gaussian_filter1d(br(d), 900) * 60; ph = np.cumsum(vib) / SR; s = (2 * (ph % 1) - 1) * (1 + .6 * np.sign(np.sin(np.pi * ph * 2 * .5))); s = s + br(d) * .35; o = bp(s, 90, 380) + .55 * bp(s, 480, 900) + .15 * bp(s, 1500, 2600); return nz(np.tanh(o * 2) * np.minimum(1, t / (.25 * d)) * np.minimum(1, (d - t) / (.45 * d)))
def lit(d, t0, a, b, lent, v, fi=.6, fo=.6):
    for c in (-.7, .7): x = bp(br(d), a, b); m = nz(gaussian_filter1d(br(d), int(lent * SR))); met(nz(x * (1 + .8 * m)) * env(d, fi, fo), t0, v, c)
# --- nuit polaire ---
lit(12.9, 0, 120, 700, .35, .13, .8, .5); lit(12.9, 0, 900, 2200, .25, .018, .8, .5)
met(bp(br(.05), 1500, 6000) * np.exp(-T(.05) / .006), 2.62, .8, -.2); met(coup(130, .16, 1), 2.66, .22, -.2); t = T(1.5); met(nz(bp(2 * ((np.cumsum(330 + 60 * np.sin(t * 5)) / SR) % 1) - 1, 700, 2600) * env(1.5, .3, .8) * (g.random(len(t)) * .4 + .6)), 2.9, .035, -.2)
met(coup(42, 2.2, 0), 5.3, .5); met(grogne(2.0), 5.75, .30, .2)
for i in range(5): met(pas(.55), 5.5 + i * .46, .28, .15); met(coup(48, .3, .05), 5.5 + i * .46, .22, .15)
for i in range(8): met(pas(), 7.82 + i * .262, .42, -.25)
for i in range(6): met(coup(52, .3, .1), 7.95 + i * .33, .35, .3); met(pas(.6), 7.95 + i * .33, .22, .3)
met(grogne(1.5, 64), 8.35, .42, .3); 
for i in range(4): x = bp(br(.24), 700, 3200) * env(.24, .1, .13); met(nz(x), 7.95 + i * .5, .07, -.25)
met(coup(74, .55, .9), 10.37, .95, -.1); met(nz(bp(br(.09), 900, 5000) * np.exp(-T(.09) / .012)), 10.37, .5, -.1); met(coup(120, .2, .6), 10.62, .16, -.1); met(grogne(1.3, 47), 10.95, .22, .4); x = nz(bp(br(.7), 300, 1500) * env(.7, .2, .45)); met(x, 11.35, .10, .35)
met(souffle(1.7, 260, 5200, .62), 11.35, .60)
# --- Bénin ---
lit(9.1, 12.75, 250, 1400, .4, .018, .4, .4)
for i in range(16):
    a = g.uniform(12.9, 14.7) if i < 7 else g.uniform(17.3, 21.4); f = g.uniform(2600, 4300)
    for k in range(g.integers(2, 5)): d = g.uniform(.05, .10); t = T(d); met(np.sin(2 * np.pi * (f * t + g.uniform(-9000, 9000) * t * t)) * np.sin(np.pi * t / d), a + k * .13, .035, g.uniform(-.8, .8))
lit(2.1, 14.95, 1200, 9000, .3, .10, .08, .7); lit(2.1, 14.95, 200, 900, .3, .05, .08, .7); t = T(2.4); met(nz(lp(br(2.4), 130, 3) * np.exp(-t / .7) * (1 + .7 * nz(gaussian_filter1d(br(2.4), 2500)))), 14.98, .42)
for a in (18.95, 19.8, 20.25): met(pop(420), a, .16)
# --- motion design ---
for a in (21.75, 24.6, 28.32, 29.75, 31.35, 33.95, 37.8): met(souffle(.62, 500, 6500, .55), a - .33, .24); met(coup(58, .5, .15), a + .02, .24)
met(coup(44, .9, .7), 22.28, .55); met(souffle(.4, 3000, 300, .3), 21.98, .16)
for i in range(5): met(nz(hp(br(.07), 3000) * np.exp(-T(.07) / .012)), 25.78 + i * .05, .16, (i - 2) * .3); met(coup(150 + i * 22, .22, .7), 26.80 + i * .24, .28, (i - 2) * .3); met(cloche([523, 587, 659, 784, 880][i], .7), 26.80 + i * .24, .085, (i - 2) * .3)
def moteur(d, f0, f1): t = T(d); f = f0 + (f1 - f0) * np.sin(np.pi * np.minimum(1, t / d * 1.1)); p = np.cumsum(f) / SR; return nz(lp(sum(np.sin(2 * np.pi * p * k) / k ** .8 for k in range(1, 9)) + br(d) * .3, 420) * env(d, .5, .7))
met(moteur(1.9, 46, 92), 26.15, .20, -.3); met(souffle(1.0, 300, 1800, .5), 28.2, .18, .4); met(nz(bp(br(.35), 1600, 3800) * env(.35, .03, .3)), 28.85, .05, .2)
for a in (25.55, 26.1, 28.7, 30.15, 31.85, 22.35, 23.2): met(souffle(.28, 900, 3800, .4), a - .04, .08)
met(coup(95, .5, .6), 29.9, .42); met(cloche(698, 1.5), 29.95, .12, -.2); met(cloche(1047, 1.5), 30.1, .10, .2)
for i in range(3): met(pop(480 + 90 * i), 32.45 + i * .5, .20, (i - 1) * .5)
for r in (34.0,): 
    t = T(.34); s = (np.sin(2 * np.pi * 1318 * t) + np.sin(2 * np.pi * 1661 * t)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 22 * t))) * env(.34, .01, .08); met(nz(s), r, .07)
for i, a in enumerate((34.35, 34.95, 35.6, 36.2, 36.8)): met(coup(170, .14, .8), a, .20, (i - 2) * .3); met(cloche([587, 659, 784, 880, 1175][i], .5), a, .07, (i - 2) * .3)
met(souffle(.9, 400, 3500, .7), 37.85, .16, -.3); met(moteur(1.0, 60, 95), 38.2, .13, .4); met(coup(66, .9, .4), 38.8, .48)
for i, f in enumerate((523, 659, 784, 1047)): met(cloche(f, 2.4), 38.8 + i * .07, .11, (i - 1.5) * .4)
for a in (39.3, 39.95, 40.3): met(souffle(.3, 900, 4200, .4), a - .04, .10)
# --- musique : nappe sombre la nuit, puis rythme clair à 100 bpm ---
def note(f, d, br_=1200): t = T(d); s = sum(np.sin(2 * np.pi * f * k * (1 + dt) * t + k) / k ** 1.4 for k in range(1, 7) for dt in (-.0018, .0021)); return nz(lp(s, br_))
for f in (55, 82.4, 110, 130.8): met(note(f, 12.6, 500) * env(12.6, 2.5, .8), .1, .07, 0, MU)
for i in range(6): met(coup(46, .3, 0), 5.4 + i * .8, .25, 0, MU); met(coup(46, .3, 0), 5.62 + i * .8, .16, 0, MU)
b = .6; AC = [(261.6, 329.6, 392), (196, 246.9, 392), (220, 261.6, 329.6), (174.6, 261.6, 349.2)]; t0 = 21.75
for k in range(4): a = 12.8 + k * 2.4; [met(note(f, 2.6, 900) * env(2.6, .5, .5), a, .032, (j - 1) * .5, MU) for j, f in enumerate(AC[k % 4]) if a < 21]
for k in range(33):
    a = t0 + k * b
    if a > 38.6: break
    met(coup(54, .28, .25), a, .30, 0, MU); met(hp(br(.05), 7000) * np.exp(-T(.05) / .012), a + b / 2, .025, .3, MU)
    if k % 2: met(nz(bp(br(.14), 900, 5000) * np.exp(-T(.14) / .035)), a, .10, -.1, MU)
    c = AC[(k // 4) % 4]; met(note(c[0] / 2, b * .9, 420) * env(b * .9, .01, .12), a, .12, 0, MU)
    for j, h in enumerate((0, .25, .75)): t = T(.4); f = c[(k + j) % 3] * 2; met(nz(np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .03)) * np.exp(-t / .10), a + h * b, .05, .45 * (-1) ** j, MU)   # balafon
[met(note(f, 2.7, 1100) * env(2.7, .05, 1.8), 38.8, .05, (j - 1) * .5, MU) for j, f in enumerate((261.6, 329.6, 392, 130.8))]
# salle, voix, atténuation sous la voix
ir = br(1.3) * np.exp(-T(1.3) / .28); ir = lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum()); W = np.stack([fftconvolve(M[:, c], np.roll(ir, c * 37))[:n] for c in (0, 1)], 1); F = M + .16 * W
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = v / np.abs(v).max() * .80; e = gaussian_filter1d(np.minimum(1, np.abs(v) * 7), int(.07 * SR)); e = np.clip(e * 2.2, 0, 1)[:, None]
X = v[:, None] + F * (1 - .45 * e) * .80 + MU * (1 - .50 * e) * .75; X[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]; X = np.tanh(X * 1.05) ; X /= max(1, np.abs(X).max() / .95); wavfile.write(sys.argv[2], SR, (X * 32767).astype(np.int16)); r = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9); a = (e[:, 0] > .5); print('crête', np.abs(X).max().round(3), 'voix', r(v[a]).round(1), 'dB ; bruitages sous la voix', r((F * (1 - .45 * e) * .8)[a]).round(1), 'dB ; musique', r((MU * (1 - .5 * e) * .75)[a]).round(1), 'dB')
