# Lèvres par personnage : syllabes calées sur les mots de l'audio et sur le volume de la voix isolée.
import json, os, re, numpy as np; from scipy.io import wavfile
ICI = os.path.dirname(os.path.abspath(__file__)); MOTS = json.load(open(os.path.join(ICI, 'mots.json')))
QUI = [(0, 'heros'), (16, 'dixmille'), (19.6, 'heros'), (23.6, 'dixmille'), (24.6, 'heros'), (25.45, 'dixmille'), (26.6, 'heros'), (34, 'dixmille'), (39.45, 'heros'), (40.3, 'dixmille'), (41.7, 'heros'), (43.7, 'dixmille'), (60, 'heros'), (102.6, 'barreau'), (104.9, 'heros'), (109, 'barreau'), (114.76, 'heros'), (115.95, 'barreau'), (118.45, 'heros'), (119.75, 'barreau'), (127.38, 'heros'), (128.9, 'barreau'), (134.98, 'heros'), (136.4, 'barreau'), (146.3, 'heros'), (149.4, 'barreau'), (157.4, 'heros'), (171.0, 'barreau'), (173.7, 'heros'), (182.0, 'huissier'), (185.85, 'barreau')]
def qui(t): return [n for a, n in QUI if a <= t][-1] if t >= 0 else None
E_ = os.path.join(ICI, 'enveloppe.npy')
if os.path.exists(os.path.join(ICI, 'voix.wav')) and not os.path.exists(E_):
    _sr, _a = wavfile.read(os.path.join(ICI, 'voix.wav')); _a = _a / 32768.; _a = _a.mean(1) if _a.ndim > 1 else _a; _n = int(len(_a) / _sr * 100); _e = np.array([np.sqrt((_a[int(i * _sr / 100):int(i * _sr / 100) + int(_sr * .03)] ** 2).mean() + 1e-9) for i in range(_n)]); L = np.array([np.percentile(_e[max(0, i - 300):i + 300], 90) for i in range(_n)]); np.save(E_, (np.clip(_e / np.maximum(L, .25 * np.percentile(_e, 90)), 0, 1.15) ** .6).astype(np.float32))
_e = np.load(E_); _n = len(_e)
V = {'a': dict(ouvre=.62), 'e': dict(ouvre=.34, large=.25), 'i': dict(ouvre=.16, large=.6, sourire=.1), 'o': dict(ouvre=.34, rond=.5), 'u': dict(ouvre=.12, rond=.85), 'm': dict(serre=.45), 'f': dict(ouvre=.10, serre=.15), 'c': dict(ouvre=.18, large=.15)}
G = [('eau', 'o'), ('ou', 'u'), ('oi', 'ua'), ('ain', 'e'), ('in', 'e'), ('en', 'a'), ('an', 'a'), ('on', 'o'), ('ai', 'e'), ('au', 'o'), ('eu', 'o'), ('é', 'e'), ('è', 'e'), ('ê', 'e'), ('à', 'a'), ('â', 'a'), ('î', 'i'), ('ô', 'o'), ('y', 'i'), ('ch', 'u')]
def _vis(m):
    m = re.sub('[^a-zà-ÿ]', '', m.lower()); [m := m.replace(a, b.upper()) for a, b in G]; m = re.sub('(?<=.)(e|es|ent)$', '', m); o = []
    for c in m: c = c.lower(); k = c if c in 'aeiou' else 'm' if c in 'mbp' else 'f' if c in 'fv' else 'c'; o.append((k, 1.7 if k in 'aeiou' else .7))
    return o or [('e', 1)]
_T = []
for a, b, m in MOTS:
    q = _vis(m); t = a; s = sum(w for _, w in q); b = min(b, a + .9)
    for k, w in q: d = (b - a) * w / s; _T.append((t + d / 2, d, k)); t += d
_t = np.array([x[0] for x in _T])
def bouche(t, n=None):
    if n and qui(t) != n: return {}
    r = {}; W = 1e-6; w0 = np.exp(-((_t - t) / .055) ** 2)
    for i in np.nonzero(w0 > .02)[0]:
        W += w0[i]
        for k, v in V[_T[i][2]].items(): r[k] = r.get(k, 0) + v * w0[i]
    A = float(_e[min(_n - 1, max(0, int(t * 100)))]); return {k: v / max(W, .35) * (A if k != 'serre' else 1) for k, v in r.items()}
def voix(t, n): return float(_e[min(_n - 1, max(0, int(t * 100)))]) if qui(t) == n else 0.
