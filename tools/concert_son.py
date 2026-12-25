"""Son du concert. Morceau original écrit ici note par note (tambours, cloche, basse, guitares, cuivres, chœur) et cris du public tirés de la vidéo du joueur.
Usage : python tools/concert_son.py <dossier de sortie> [vidéo.wav 44,1 kHz stéréo]"""
import sys, wave, subprocess, os, numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR = 44100; BPM = 104.; T = 60 / BPM; S16 = T / 4; BARS = 32; N = int(BARS * 4 * T * SR); R = np.random.default_rng(7); QUEUE = SR * 3
hz = lambda m: 440 * 2 ** ((m - 69) / 12); env = lambda n, a, d: np.minimum(1, np.arange(n) / (a * SR + 1)) * np.exp(-np.arange(n) / (d * SR)); bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x); lp = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
PISTE = {}
def pose(p, x, t, v=1., pan=0.):
    b = PISTE.setdefault(p, np.zeros((N + QUEUE, 2))); i = max(0, int(t * SR)); x = x[:N + QUEUE - i]; b[i:i + len(x), 0] += x * v * np.cos((pan + 1) * np.pi / 4); b[i:i + len(x), 1] += x * v * np.sin((pan + 1) * np.pi / 4)
# ---- percussions
def kick(): n = int(.42 * SR); t = np.arange(n) / SR; return np.tanh(1.7 * np.sin(2 * np.pi * (46 * t + 95 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .16)) + .25 * hp(R.normal(size=n), 2500) * np.exp(-t / .004)
def caisse(): n = int(.28 * SR); t = np.arange(n) / SR; return .8 * bp(R.normal(size=n), 900, 7000) * np.exp(-t / .07) + .5 * np.sin(2 * np.pi * 195 * t) * np.exp(-t / .05)
def main(): n = int(.22 * SR); x = np.zeros(n); [x.__iadd__(np.roll(np.pad(bp(R.normal(size=n // 2), 900, 3200) * np.exp(-np.arange(n // 2) / SR / .028), (0, n - n // 2)), int(d * SR))) for d in (0, .011, .019, .028)]; return x * .5
def charley(o=0): n = int((.20 if o else .05) * SR); return hp(R.normal(size=n), 7500) * np.exp(-np.arange(n) / SR / (.07 if o else .013))
def peau(f, d=.18, g=1.5): n = int(.5 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * (t + g * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / d) + .5 * bp(R.normal(size=n), 400, 2600) * np.exp(-t / .010)
def parleur(f0, f1): n = int(.42 * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * np.clip(t / .22, 0, 1); p = np.cumsum(f) / SR; return (np.sin(2 * np.pi * p) + .35 * np.sin(4.02 * np.pi * p)) * np.exp(-t / .20) + .3 * bp(R.normal(size=n), 700, 3000) * np.exp(-t / .007)
def cloche(f): n = int(.3 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.483 * t) + .3 * np.sin(2 * np.pi * f * 2.72 * t)) * np.exp(-t / .07)
def grain(): n = int(.07 * SR); return bp(R.normal(size=n), 4500, 11000) * np.sin(np.pi * np.arange(n) / n) ** 2
# ---- instruments
def corde(f, d, br=.5, dur=1.6): # corde pincée
    n = int(dur * SR); L = SR / f; k = int(L); a = L - k; b = R.uniform(-1, 1, k); b = lp(np.tile(b, 3), 1500 + 7000 * br)[k:2 * k]; x = np.zeros(n); x[:k] = b; c = d
    den = np.zeros(k + 3); den[0] = 1; den[k] = -c * .5 * (1 - a); den[k + 1] = -c * .5; den[k + 2] = -c * .5 * a; return lfilter([1], den, x) * np.minimum(1, (n - np.arange(n)) / 900)
def basse(f, d): n = int((d + .06) * SR); t = np.arange(n) / SR; x = np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .18 * np.sin(6 * np.pi * f * t))); return lp(x, 900) * np.minimum(1, t / .006) * np.exp(-t / .5) * np.clip((n - np.arange(n)) / (.05 * SR), 0, 1)
def scie(f, n, vib=0, det=(0,)): t = np.arange(n) / SR; return sum(2 * ((f * 2 ** (c / 1200) * t + vib * f * .0016 * np.sin(2 * np.pi * 5.4 * t) + R.random()) % 1) - 1 for c in det) / len(det)
def cuivre(f, d): n = int((d + .08) * SR); x = scie(f, n, 1, (-7, 0, 6)); e = np.minimum(1, np.arange(n) / (.022 * SR)) * np.clip((n - np.arange(n)) / (.07 * SR), 0, 1); return (lp(x, 1100) * .5 + lp(x, 3400) * .5 * np.minimum(1, np.arange(n) / (.05 * SR))) * e
VOY = {'a': (760, 1250, 2600, 3400), 'e': (480, 1850, 2550, 3400), 'o': (460, 860, 2500, 3300), 'i': (300, 2150, 2900, 3500), 'u': (340, 780, 2300, 3200)}
def voix(notes, haut=1., det=(0,)): # notes : [début, durée, note midi, voyelle, consonne] ; une ligne chantée d'un trait, avec glissés
    n = int(max(q[0] + q[1] for q in notes) * SR + .3 * SR); f = np.zeros(n); e = np.zeros(n); V = {k: np.zeros(n) for k in VOY}; br = np.zeros(n)
    for (d, l, m, v, c) in notes:
        i, j = int(d * SR), int((d + l) * SR); f[i:] = hz(m) * haut; k = j - i; a = np.clip(np.minimum(np.arange(k) / (.030 * SR), (k - np.arange(k)) / (.05 * SR)), 0, 1); e[i:j] = np.maximum(e[i:j], a); V[v][i:j] = 1
        if c: m_ = int(.05 * SR); br[i:i + m_] += np.sin(np.pi * np.arange(m_) / m_)[:len(br[i:i + m_])]
    f[f == 0] = hz(notes[0][2]) * haut; g = np.exp(-1 / (.022 * SR)); f = lfilter([1 - g], [1, -g], f - f[0]) + f[0]; t = np.arange(n) / SR; o = np.zeros(n)
    for c in det:
        ph = np.cumsum(f * 2 ** (c / 1200) * (1 + .009 * np.sin(2 * np.pi * (5.2 + c * .01) * t + c) * np.clip(t * 2, 0, 1) + .003 * lp(R.normal(size=n), 8) * 20)) / SR; s = 2 * (ph % 1) - 1; s = lp(s, 3800, 1) + .03 * R.normal(size=n)
        for v, m in V.items():
            if not m.any(): continue
            w = lp(m, 14, 1); o += sum(g_ * bp(s, F * .90, F * 1.11, 1) for F, g_ in zip(VOY[v], (1., .62, .30, .16))) * w
    return (o * lp(e, 40, 1) + .10 * bp(R.normal(size=n), 2500, 8000) * br) / len(det)
# ---- morceau : la mineur, quatre accords, clave 3-2, guitare en dialogue
AC = [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))]
G1 = [(0, 2), (3, 1), (4, 2), (6, 0), (8, 1), (10, 2), (11, 1), (14, 0)]; G2 = [(2, 0), (5, 2), (7, 1), (9, 2), (12, 1), (13, 0), (15, 2)]
K = kick(); C = caisse(); M_ = main(); H, HO = charley(), charley(1)
for b in range(BARS):
    t0 = b * 4 * T; base, tri = AC[b % 4]; coupe = 24 <= b < 28; sw = lambda s: t0 + s * S16 + (.012 if s % 2 else 0)
    for s in range(16):
        if s % 4 == 0 and not (coupe and b % 2 and s > 7): pose('kick', K, sw(s), .95)
        if s in (4, 12): pose('bat', C, sw(s), .42); pose('bat', M_, sw(s), .55)
        pose('bat', H, sw(s), (.13 if s % 2 else .20) * (.85 + .3 * R.random()), .25)
        if s in (2, 10): pose('bat', HO, sw(s), .10, .25)
        pose('perc', grain(), sw(s), .22 if s % 4 == 2 else .11, -.45)
        if s in (0, 3, 6, 10, 12): pose('perc', cloche(805 if s in (0, 10) else 1190), sw(s), .10, .5)
        if s in (3, 6, 7, 11, 14, 15): pose('perc', peau(210 if s in (6, 14) else 300 if s != 15 else 165), sw(s), .26, -.3)
        if b % 2 and s in (8, 10, 13) or coupe and s % 3 == 0: a = R.uniform(150, 190); pose('perc', parleur(a, a * R.choice([1.5, .72, 1.3])), sw(s), .34, .35)
        if b % 8 == 7 and s > 11: pose('bat', C, sw(s), .2 + .07 * (s - 12))
    if not coupe or b % 2 == 0:
        for s, d, m in ((0, 2.6, 0), (3, 1.6, 0), (6, 1.8, 12), (8, 1.7, 7), (11, 1.6, 0), (14, 1.7, 10 if b % 4 != 1 else 12)): pose('basse', basse(hz(base - 12 + m), d * S16), sw(s), .52)
    if not coupe:
        for s, i in G1: pose('gtr', corde(hz(tri[i] + 12), .994, .6), sw(s), .30, -.55)
        for s, i in G2: pose('gtr', corde(hz(tri[i] + (24 if i == 0 else 12)), .993, .75), sw(s), .22, .6)
    if 16 <= b < 24 or b >= 28 or b in (7, 15):
        for s, d in ((0, 2.4), (3, .9), (6, 1.8), (11, .9), (12, 2.6)) if b % 2 == 0 else ((0, 5.5), (10, .8), (12, .8), (14, 1.6)):
            for m in tri: pose('cuiv', cuivre(hz(m + 12), d * S16), sw(s), .085, .15)
# couplets : une voix d'homme sur des syllabes ; refrain : le chœur répond
L1 = [(0, 2, 69, 'e', 1), (2, 2, 69, 'o', 1), (4, 3, 72, 'a', 1), (7, 3, 71, 'e', 0), (10, 5, 69, 'e', 0), (18, 2, 67, 'o', 1), (20, 2, 69, 'a', 1), (22, 3, 65, 'e', 1), (25, 6, 64, 'o', 0)]; L2 = [(0, 3, 72, 'a', 1), (3, 3, 74, 'e', 1), (6, 2, 72, 'o', 0), (8, 4, 71, 'e', 1), (12, 3, 69, 'a', 1), (18, 2, 71, 'e', 1), (20, 2, 72, 'o', 1), (22, 2, 71, 'a', 1), (24, 7, 67, 'e', 0)]
RF = [(0, 3, 76, 'o', 1), (3, 3, 76, 'e', 0), (6, 6, 74, 'o', 0), (12, 3, 72, 'e', 1), (16, 3, 72, 'o', 1), (19, 3, 74, 'e', 0), (22, 8, 71, 'o', 0)]
u = lambda l, d=0: [(a * S16, b * S16 * .94, m + d, v, c) for a, b, m, v, c in l]
for b, l in ((8, L1), (10, L2), (12, L1), (14, L2), (24, L1), (26, L2)): pose('voix', voix(u(l, -12), 1, (-5, 4)), b * 4 * T, .95)
for b in (16, 18, 20, 22, 28, 30):
    for d, det, pn in ((-12, (-9, 3), -.4), (0, (-6, 8), .4), (-5 if b % 4 == 0 else -5, (5,), 0), (-12, (12, -14), .1)): pose('choeur', voix(u(RF, d), 1, det), b * 4 * T, .30, pn)
    pose('voix', voix([(q[0] + 12.4 * S16, 2.4 * S16, 57 + a, v, 1) for q, a, v in (((0,), 0, 'a'), ((3 * S16,), 3, 'e'), ((16 * S16,), 0, 'o'))], 1, (0, 6)), b * 4 * T, .55)
def norme(x, v): return x * v / (np.abs(x).max() + 1e-9)
ir = R.normal(size=(int(1.5 * SR), 2)) * np.exp(-np.arange(int(1.5 * SR)) / SR / .38)[:, None]; ir[:int(.025 * SR)] = 0; ir = np.stack([bp(ir[:, i], 250, 5200) for i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum())
MIX = dict(kick=(.62, 0), bat=(.44, .10), perc=(.36, .16), basse=(.46, 0), gtr=(.30, .22), cuiv=(.30, .22), voix=(.50, .28), choeur=(.46, .34)); o = 0
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, (v, rv) in MIX.items(): x = norme(PISTE[k], v); o = o + x + (rv * np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1) * 1.2 if rv else 0)
    b = o[:N].copy(); b[:QUEUE] += o[N:N + QUEUE]; b = np.tanh(b * 1.15) # la fin déborde sur le début : la boucle ne s'entend pas
    def ecrit(x, nom, deb, mono=0):
        w = wave.open('/tmp/_c.wav', 'wb'); x = np.clip(x, -1, 1); x = x.mean(1, keepdims=True) if mono else x; w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype(np.int16).tobytes()); w.close(); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '/tmp/_c.wav', '-map_metadata', '-1', '-b:a', deb, f'{out}/{nom}.mp3'], check=True); print(nom, round(len(x) / SR, 2), 's', os.path.getsize(f'{out}/{nom}.mp3'))
    ecrit(norme(b, .92), 'concert', '88k')
    if len(sys.argv) > 2:
        w = wave.open(sys.argv[2]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()) / 32768.; g = lambda a, b: np.stack([hp(x[int(a * SR):int(b * SR), i], 170) for i in (0, 1)], 1)
        def bords(y, a=.05, b=.35): n = len(y); return y * np.clip(np.minimum(np.arange(n) / (a * SR), (n - np.arange(n)) / (b * SR)), 0, 1)[:, None]
        # moments où le public crie seul, sans la musique
        for i, (a, c) in enumerate(((159.1, 163.0), (10.1, 13.9), (163.2, 166.0), (169.0, 170.9), (177.0, 179.3))): ecrit(norme(bords(g(a, c)), .9), f'foule{i + 1}', '56k', 1)
        # fond de foule : ces mêmes cris superposés et fondus, qui tournent en boucle
        L = 10 * SR; f = np.zeros((L, 2)); P = [bords(g(a, c), .6, .6) for a, c in ((159.1, 163.0), (10.1, 13.9), (163.2, 166.0), (169.0, 170.9), (177.0, 179.3))]
        for k in range(30):
            y = P[k % 5]; r = R.uniform(.86, 1.08); y = np.stack([np.interp(np.arange(0, len(y) - 1, r), np.arange(len(y)), y[:, j]) for j in ((0, 1), (1, 0))[k % 2]], 1); y = np.stack([lp(y[:, j], 2600) for j in (0, 1)], 1); s = int(R.random() * L); np.add.at(f, (np.arange(s, s + len(y)) % L), y * R.uniform(.25, .5))
        ecrit(norme(f, .8), 'foule0', '56k', 1)
