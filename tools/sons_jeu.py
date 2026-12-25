"""Moteurs et coups de feu du jeu, tirés des enregistrements fournis par l'auteur du jeu.
usage : sons_jeu.py <dossier des .wav mono 44,1 kHz> <dossier de sortie>
Un moteur enregistré monte et descend : on suit sa note, on la redresse pour qu'elle reste fixe, puis on en fait une boucle sans couture.
Le jeu change ensuite la vitesse de lecture selon le régime."""
import sys, subprocess, numpy as np, scipy.io.wavfile as wav, scipy.signal as sg
SRC, OUT = sys.argv[1:3]; R = 44100
lis = {}
def charge(n):
    if n not in lis: lis[n] = wav.read(f'{SRC}/{n}.wav')[1] / 32768.
    return lis[n]
def ecrit(nom, x, q='72k', pic=.95):
    x = x / abs(x).max() * pic; wav.write('/tmp/_s.wav', R, (x * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_s.wav', '-map_metadata', '-1', '-b:a', q, f'{OUT}/{nom}.mp3'], check=True)
# ---- moteurs : fichier, début, fin, note suivie au début et à la fin (Hz)
MOTEURS = dict(v10=('2d76', .7, 4.3, 525, 895), v8=('70f6', .95, 3.5, 312, 326), flat6=('70f6', 9.25, 13.3, 612, 735), v12=('70f6', 29.3, 31.4, 680, 780), lambo=('152e', 3.1, 5.95, 690, 830))
def suit(x, f0, f1):
    n, h = 4096, 256; X = np.pad(x, n // 2); T = range(0, len(x), h); w = np.hanning(n); f = f0; o = []; prev = None
    for k, t in enumerate(T):
        s = abs(np.fft.rfft(X[t:t + n] * w, n * 4)); att = f0 + (f1 - f0) * k / len(T); c = f if prev is not None else f0; d = 14 if prev is not None else 30
        a, b = int((c - d) * n * 4 / R), int((c + d) * n * 4 / R) + 1; q = a + s[a:b].argmax(); f = q * R / (n * 4); f += .02 * (att - f); prev = f; o.append(f)
    return np.array(list(T)), sg.savgol_filter(np.array(o), 21, 2)
for nom, (src, a, b, f0, f1) in MOTEURS.items():
    x = charge(src)[int(a * R):int(b * R)]; t, f = suit(x, f0, f1); F = np.interp(np.arange(len(x)), t, f); ref = np.median(f); ph = np.concatenate([[0], np.cumsum(F / ref)])[:-1]
    y = np.interp(np.arange(0, ph[-1]), ph, x); y = sg.sosfilt(sg.butter(2, 45, 'hp', fs=R, output='sos'), y)
    e = np.sqrt(sg.fftconvolve(y ** 2, np.ones(8820) / 8820, 'same') + 1e-6); y = y / e
    # longueur de boucle : là où la suite ressemble le plus au début
    X = int(.12 * R); best = (-1, 0, 0); deb = y[400:400 + X]
    lo, hi = int(max(.8 * R, len(y) * .55)), len(y) - X - 500; c = sg.correlate(y[400 + lo:400 + hi + X], deb, 'valid'); n2 = np.sqrt(sg.fftconvolve(y[400 + lo:400 + hi + X] ** 2, np.ones(X), 'valid') * (deb ** 2).sum()); r = c / n2; L = lo + int(r.argmax())
    seg = y[400:400 + L].copy(); q = np.linspace(0, np.pi / 2, X); seg[:X] = seg[:X] * np.sin(q) + y[400 + L:400 + L + X] * np.cos(q) if r.max() < .4 else seg[:X] * (q / q[-1]) + y[400 + L:400 + L + X] * (1 - q / q[-1])
    m = int(.1 * R); z = np.concatenate([seg[-m:], seg, seg[:m]]); ecrit('moteur_' + nom, np.tanh(z * .8), '80k', .85)
    print(nom, 'note', round(ref), f'suivi {f[0]:.0f}->{f[-1]:.0f}', 'boucle', L, 's', round(L / R, 2), 'ressemblance', round(float(r.max()), 2))
# ---- coups de feu : fichier, instant approché, durée, fondu
TIRS = dict(pistolet=[('3986', 56.15, .75), ('3986', 72.15, .32), ('3986', 74.1, .75)], gros=[('95b5', 8.78, 1.1)], fusil=[('c8a8', 3.845, .34), ('c8a8', 4.225, .36)], mitraillette=[('3986', 21.30, .55), ('3986', 43.66, .60)],
    lourd=[('3986', 32.72, .40), ('3986', 30.33, .40)], pompe=[('3986', 68.74, 1.0), ('3986', 76.9, 1.5)], sniper=[('3986', 63.6, 1.9), ('1eca', .44, 1.6)], canon=[('b888', 10.0, 2.0), ('b888', 43.6, 2.0), ('b888', 54.35, 2.0)], recharge=[('3986', 58.60, 1.15)], petarade=[('70f6', 33.64, .32), ('70f6', 34.98, .32), ('70f6', 36.2, .32), ('70f6', 36.69, .32)])
for k, l in TIRS.items():
    for i, (src, t, d) in enumerate(l):
        x = charge(src)[int(t * R):int((t + d + .15) * R)]; h = abs(x); j = int((h > h[:int(.2 * R)].max() * .25).argmax()); j = max(0, j - 90); x = x[j:j + int(d * R)].copy(); n = int(len(x) * .45); x[-n:] *= np.linspace(1, 0, n) ** 2; x[:60] *= np.linspace(0, 1, 60)
        if k == 'canon': x = x + sg.sosfilt(sg.butter(2, 90, 'lp', fs=R, output='sos'), x) * 1.4
        if k not in ('recharge', 'petarade'): n = int(.12 * R); x = x / np.sqrt((x[:n] ** 2).mean()) * .34; x = np.tanh(x)  # tous les coups à la même force
        ecrit(f'{k}{i + 1}', x, '64k' if d < 1 else '56k'); print(k, i + 1, 'attaque à', round(t + j / R, 3), 'durée', round(len(x) / R, 2))
