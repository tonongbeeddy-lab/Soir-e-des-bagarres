"""assets/*.bin -> *.txt serrés, lus par js/pack.js.  python3 tools/serre.py [retour] [noms...]
Chaque tableau est réordonné (écart au sommet précédent, écart au prochain sommet neuf pour les indices, octets rangés par poids), puis tout est
compressé en zlib et écrit en base64 : tous les hébergeurs servent du texte, alors que certains bloquent les .bin.
Les tenues citées dans TARD (js/humains.js) vont dans humains2.txt, téléchargé après l'accueil.
Début du flux : nombre de tableaux, taille du .bin, puis 6 entiers par tableau : début, nombre, octets par valeur, colonnes, méthode, début du tableau de référence.
« retour » refait les .bin."""
import base64, json, re, sys, zlib
import numpy as np
NOMS = ['humains', 'filles', 'tetes', 'boite', 'baron', 'heros', 'herost', 'vehicules', 'ville', 'engins', 'armes', 'lieux', 'saut', 'faune', 'rail', 'extra', 'sapin', 'pain', 'savalou', 'gbegamey', 'ghetto', 'portonovo', 'calavi', 'soiree', 'vip', 'abysse', 'marina', 'esplanade', 'ganhi', 'concert', 'rue']
TARD = set(re.findall(r"'(\w+)'", re.search(r'TARD = \[(.*?)\]', open('js/humains.js').read())[1]))
W = {'uint16': 2, 'uint32': 4, 'int16': 2, 'uint8': 1, 'int8': 1}; U = {1: 'u1', 2: '<u2', 4: '<u4'}; I = {1: 'i1', 2: '<i2', 4: '<i4'}
BRUT, ECART, NEUF, REF = 0, 1, 2, 3

def tableaux(o, ch=()):
    if isinstance(o, list):
        if len(o) == 3 and isinstance(o[2], str) and o[2] in W: yield ch, o; return
        for i, v in enumerate(o): yield from tableaux(v, ch + (i,))
    elif isinstance(o, dict):
        for k, v in o.items(): yield from tableaux(v, ch + (k,))
def zig(d, w): s = d.astype(I[w]); return ((s << 1) ^ (s >> (8 * w - 1))).astype(U[w])
def zag(u, w): return ((u >> 1) ^ (0 - (u & 1)).astype(U[w])).astype(U[w])
def poids(a, c):  # octets de même rang ensemble
    n = len(a) // c * c; return a[:n].reshape(-1, c).view('u1').reshape(n // c, c * a.itemsize).T.tobytes() + a[n:].tobytes()
def range_(b, n, w, c):
    m = n // c; q = np.frombuffer(b, 'u1', m * c * w).reshape(c * w, m).T.copy().view(U[w]).reshape(-1); return np.concatenate([q, np.frombuffer(b, U[w], n - m * c, m * c * w)])
def ecart(a, c, w):
    n = len(a) // c * c; m = a[:n].reshape(-1, c); d = m.copy(); d[1:] = m[1:] - m[:-1]; return np.concatenate([zig(d, w).reshape(-1), a[n:]])
def neuf(a): h = np.maximum.accumulate(np.concatenate([[-1], a.astype('i8')]))[:-1] + 1; return (h - a.astype('i8')).astype(a.dtype)
def essais(a, r):
    w = a.itemsize
    for c in (1, 2, 3, 4):
        if len(a) < c * 2 and c > 1: continue
        yield BRUT, c, poids(a, c); yield ECART, c, poids(ecart(a, c, w), c)
        if r is not None: yield REF, c, poids(ecart(a - r, c, w), c)
    if w > 1: x = neuf(a); yield NEUF, 1, poids(x, 1); yield NEUF, 3, poids(x, 3)
def comprime(b):
    try: import zopfli.zlib as z; return z.compress(b, numiterations=5)
    except ImportError: return zlib.compress(b, 9)

def tardive(ch):  # tableau d'une tenue qui n'est pas nécessaire à l'accueil
    n = ch[1] if ch[0] == 'parts' else re.sub('_(baskets|cuir|sandales)$', '', str(ch[1])) if len(ch) > 1 and 'asks' in ch[0] else ''
    return re.sub('^[MF]_', '', n) in TARD if n[:2] in ('M_', 'F_') else False
def serre(nom):
    lot = nom[-1] == '2'; nom = nom.rstrip('2'); j = json.load(open(f'assets/{nom}.json')); b = open(f'assets/{nom}.bin', 'rb').read(); T, D, vus, L = [], [], set(), {ch: v for ch, v in tableaux(j)}
    for ch, (o, n, t) in sorted(L.items(), key=lambda e: tardive(e[0])) if nom == 'humains' else L.items():
        if (o, n) in vus or not n: continue
        vus.add((o, n))
        if nom == 'humains' and tardive(ch) != lot: continue
        w = W[t]; a = np.frombuffer(b, U[w], n, o); r, ro = None, 0
        if ch[-1] in ('F2', 'M2'):  # la deuxième silhouette se déduit de la première
            v = L.get(ch[:-1] + (ch[-1][0] + '1',))
            if v and v[1:] == [n, t]: ro = v[0]; r = np.frombuffer(b, U[w], n, ro)
        m, c, d = min(essais(a, r), key=lambda e: len(zlib.compress(e[2], 6))); T.append([o, n, w, c, m, ro]); D.append(d)
    brut = np.array([len(T), len(b)] + sum(T, []), '<u4').tobytes() + b''.join(D); z = comprime(brut); open(f'assets/{nom}{'2' if lot else ''}.txt', 'w').write(base64.b64encode(z).decode())
    if lot: nom += '2'
    d = defait(nom); assert len(d) == len(b)
    for o, n, w, *_ in T: assert d[o:o + n * w] == b[o:o + n * w], (nom, o)
    return nom, len(b), len(z)
def defait(nom, out=None):
    s = zlib.decompress(base64.b64decode(open(f'assets/{nom}.txt').read())); k, N = np.frombuffer(s, '<u4', 2); T = np.frombuffer(s, '<u4', k * 6, 8).reshape(-1, 6); out = out or bytearray(int(N)); p = 8 + int(k) * 24
    for o, n, w, c, m, ro in T.tolist():
        a = range_(s[p:p + n * w], n, w, c); p += n * w
        if m in (ECART, REF):
            q = n // c * c; x = np.cumsum(zag(a[:q], w).reshape(-1, c), axis=0, dtype=U[w]).reshape(-1); a = np.concatenate([x, a[q:]])
            if m == REF: a = a + np.frombuffer(bytes(out[ro:ro + n * w]), U[w])
        elif m == NEUF:
            r = np.empty(n, U[w]); h = 0; M = 256 ** w - 1
            for i, v in enumerate(a.tolist()):
                x = (h - v) & M; r[i] = x
                if x >= h: h = x + 1
            a = r
        out[o:o + n * w] = a.astype(U[w]).tobytes()
    return bytes(out)
def entier(nom): return defait('humains2', bytearray(defait(nom))) if nom == 'humains' else defait(nom)
if __name__ == '__main__':
    A = sys.argv[1:]; retour = 'retour' in A; L = [a for a in A if a != 'retour'] or NOMS
    if 'humains' in L and not retour: L = ['humains2'] + L
    from concurrent.futures import ProcessPoolExecutor
    if retour:
        for n in L: open(f'assets/{n}.bin', 'wb').write(entier(n))
    else:
        s = 0
        with ProcessPoolExecutor(4) as E:
            for n, a, z in E.map(serre, L): s += z; print(f'{n} {a / 1e6:.2f} -> {z / 1e6:.2f} Mo')
        print(f'total {s / 1e6:.2f} Mo')
