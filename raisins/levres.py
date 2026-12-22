# Lèvres : syllabes -> mimiques de bouche, calées sur les mots de l'audio et sur le volume de la voix.
import json, os, re, numpy as np; from scipy.io import wavfile
ICI = os.path.dirname(os.path.abspath(__file__)); MOTS = json.load(open(os.path.join(ICI, 'mots.json')))
_sr, _a = wavfile.read(os.path.join(ICI, 'voix.wav')); _a = _a / 32768.; _a = _a.mean(1) if _a.ndim > 1 else _a
_n = int(len(_a) / _sr * 100); _e = np.array([np.sqrt((_a[int(i * _sr / 100):int(i * _sr / 100) + int(_sr * .03)] ** 2).mean() + 1e-9) for i in range(_n)]); _e = np.clip(_e / np.percentile(_e, 92), 0, 1.15) ** .6
V = {'a': dict(ouvre=.62), 'e': dict(ouvre=.34, large=.25), 'i': dict(ouvre=.16, large=.6, sourire=.1), 'o': dict(ouvre=.34, rond=.5), 'u': dict(ouvre=.12, rond=.85), 'm': dict(serre=.45), 'f': dict(ouvre=.10, serre=.15), 'c': dict(ouvre=.18, large=.15)}
G = [('eau', 'o'), ('ou', 'u'), ('oi', 'ua'), ('ain', 'e'), ('in', 'e'), ('en', 'a'), ('an', 'a'), ('on', 'o'), ('ai', 'e'), ('au', 'o'), ('eu', 'o'), ('é', 'e'), ('è', 'e'), ('ê', 'e'), ('à', 'a'), ('â', 'a'), ('î', 'i'), ('ô', 'o'), ('y', 'i'), ('ch', 'u')]
def _vis(m):
    m = re.sub('[^a-zà-ÿ]', '', m.lower()); [m := m.replace(a, b.upper()) for a, b in G]; m = re.sub('(?<=.)(e|es|ent)$', '', m); o = []
    for c in m: c = c.lower(); k = c if c in 'aeiou' else 'm' if c in 'mbp' else 'f' if c in 'fv' else 'c'; o.append((k, 1.7 if k in 'aeiou' else .7))
    return o or [('e', 1)]
_T = []
for a, b, m in MOTS:
    q = _vis(m); t = a; s = sum(w for _, w in q)
    for k, w in q: d = (b - a) * w / s; _T.append((t + d / 2, d, k)); t += d
_t = np.array([x[0] for x in _T])
def bouche(t):
    """mimiques de bouche à l'instant t (en s)"""
    r = {}; W = 1e-6; w0 = np.exp(-((_t - t) / .055) ** 2)
    for i in np.nonzero(w0 > .02)[0]:
        W += w0[i]
        for k, v in V[_T[i][2]].items(): r[k] = r.get(k, 0) + v * w0[i]
    A = float(_e[min(_n - 1, max(0, int(t * 100)))]); return {k: v / max(W, .35) * (A if k != 'serre' else 1) for k, v in r.items()}
