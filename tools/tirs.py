"""Découpe les coups de feu d'un enregistrement et les écrit dans sons/ :  python3 tools/tirs.py VIDEO
Un coup = l'attaque du premier tir d'une rafale (nette, elle sort du silence) + la queue du dernier (l'écho complet)."""
import subprocess, sys, numpy as np
SR = 44100
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4')
# nom : (début de recherche de l'attaque, départ du dernier tir de la rafale ou None si le coup est isolé, durée)
COUPS = {'pistolet1': (30.1, None, .48), 'pistolet2': (31.1, None, .48), 'pistolet3': (32.2, None, .48),
         'mitraillette1': (17.2, 19.057, .3), 'mitraillette2': (24.9, 26.869, .3),
         'fusil1': (3.55, 3.845, .7), 'fusil2': (5.6, 8.385, .7)}
def attaque(t):
    i = int(t * SR); s = abs(a[i:i + SR // 2]); return i + int(np.argmax(s > .12 * s.max())) - 40
for nom, (t, fin, d) in COUPS.items():
    i = attaque(t); n = int(d * SR); s = a[i:i + n].copy()
    if fin:
        j = int(fin * SR); q, f = int(.085 * SR), int(.012 * SR); w = np.linspace(0, 1, f); s = a[j:j + n].copy(); h = a[i:i + q + f]; s[:q] = h[:q]; s[q:q + f] = h[q:] * (1 - w) + s[q:q + f] * w
    q = int(.2 * SR); s[q:] = np.clip(s[q:], -.3 * abs(s).max(), .3 * abs(s).max())  # un claquement parasite dans l'écho
    f = int(.4 * n); s[-f:] *= np.linspace(1, 0, f) ** 2; s[:20] *= np.linspace(0, 1, 20); s *= .92 / abs(s).max()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '96k', f'sons/{nom}.mp3'], input=s.astype('<f4').tobytes(), check=True)
    print(f'{nom:14} attaque à {i / SR:.3f} s')
