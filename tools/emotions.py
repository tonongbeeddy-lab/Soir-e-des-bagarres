"""Refait les expressions du visage (table EMO de build_humans.py) dans assets/humains.bin, sans refabriquer les vêtements.

Usage : python tools/emotions.py <dossier makehuman-data/package>, puis python3 tools/serre.py humains humains2
"""
import sys, os
_d = os.path.dirname(os.path.abspath(__file__)); s_ = open(_d + '/build_humans.py').read(); A = _d + '/../assets/'; sys.argv = [sys.argv[0], sys.argv[1], '/tmp']
exec(compile(s_[:s_.index('# ---------------------------------------------------------------- pièces')], 'build_humans.py', 'exec')); exec(s_[s_.index('def quads_to_tris'):s_.index("for b in ('F1', 'F2'): BODY[b]")]); exec(s_[s_.index("for b in ('F1', 'F2'): BODY[b]"):s_.index('PARTS = {}')])
H = json.load(open(A + 'humains.json')); B = bytearray(open(A + 'humains.bin', 'rb').read()); lit = lambda t: np.frombuffer(B, t[2], t[1], t[0]).copy(); src = np.load(_d + '/tetes.npz')['src']
P = {'corps': [d[src] for d in EMO.values()]}
for n, k, m in (('sourcils', 'eyebrows', 'eyebrow001'), ('cils', 'eyelashes', 'Eyelashes01')): p = proxy(k, m, n, emo=True); P[n] = [d[p.src] for d in p.emo]
for n, L in P.items():
    e = H['parts'][n]; ev = lit(e['ev']); v = np.round(np.stack(L)[:, ev] * .1 * 100000).clip(-32767, 32767).astype(np.int16); a = lit(e['ed']).reshape(v.shape); print(n, len(ev), 'écart par expression', [f'{x}:{int(np.abs(v[i].astype(int) - a[i]).max())}' for i, x in enumerate(EMO)]); o = e['ed'][0]; B[o:o + v.nbytes] = v.tobytes()
open(A + 'humains.bin', 'wb').write(bytes(B))
