"""Grand sapin de Noël de la place de l'Amazone. Modelé dans Blender, unités en mètres, face avant vers +z.
Usage : python tools/build_sapin.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
pi = math.pi; g = Geo(); H, R0 = 20.5, 5.1
OR = dict(col='#c98a3c', rough=.42, metal=.55); ORC = dict(col='#dba258', rough=.5, metal=.25); RG = dict(col='#8e1524', rough=.5); BLC = dict(col='#f6f1e4', rough=.4, em=10); LUM = dict(col='#fff0c8', rough=.4, em=1); CREUX = dict(col='#3a2410', rough=.8, em=10)
R = lambda y: R0 * (1 - y / H) ** .93 + .28
def surf(a, y, d=0):   # point du cône : angle depuis +z vers +x
    r = R(y) + d; return np.array([r * math.sin(a), y, r * math.cos(a)])
def base(a, y):   # repère tangent : droite, haut, dehors
    t = np.array([math.cos(a), 0, -math.sin(a)]); u = surf(a, y + .05) - surf(a, y - .05); u /= np.linalg.norm(u); n = np.cross(t, u); n /= np.linalg.norm(n)
    return t, u, (n if n @ np.array([math.sin(a), 0, math.cos(a)]) > 0 else -n)
AH, AW = 4.7, 2.15   # passage en ogive
def ogive(n, w=AW, h=AH):   # de (−w, 0) à (w, 0)
    return [((-w * (1 - (i / n) ** 2.3)), h * (1 - (1 - i / n) ** 1.45)) for i in range(n + 1)] + [((w * (1 - (i / n) ** 2.3)), h * (1 - (1 - i / n) ** 1.45)) for i in range(n - 1, -1, -1)]
def demi(y, w=AW, h=AH): return 0 if y >= h else w * (1 - (1 - (1 - y / h) ** (1 / 1.45)) ** 2.3)
trou = lambda x, y, z, m=0: abs(x) > 1.2 and abs(z) < demi(max(0, y - m), AW + m)
def bande(q, l, fn, closed=False, **k):   # ruban plat le long d'un tracé 2D, posé par fn(u, v)
    q = [np.array(p, float) for p in q]; n = len(q); L, D = [], []
    for i in range(n):
        t = (q[(i + 1) % n] - q[i - 1]) if closed or 0 < i < n - 1 else (q[1] - q[0] if i == 0 else q[-1] - q[-2]); t = t / (np.linalg.norm(t) + 1e-9); o = np.array([-t[1], t[0]]) * l / 2; L.append(fn(*(q[i] + o))); D.append(fn(*(q[i] - o)))
    g.add(L + D, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n if closed else n - 1)], **k)
def pose(a, y, d=.12, rot=0, s=1):
    t, u, n = base(a, y); c = surf(a, y) + n * d; ca, sa = math.cos(rot) * s, math.sin(rot) * s
    return lambda p, q: c + t * (p * ca - q * sa) + u * (p * sa + q * ca)
def petale(L, l, a, n=6): return [(r * math.cos(a) - o * math.sin(a), r * math.sin(a) + o * math.cos(a)) for r, o in [(L * (.16 + .84 * i / n), l * math.sin(pi * i / n) ** .9) for i in range(n + 1)] + [(L * (.16 + .84 * i / n), -l * math.sin(pi * i / n) ** .9) for i in range(n - 1, 0, -1)]]
def fleur(fn, s, np_=8, **k):   # fleur ajourée, pétales pleins
    for i in range(np_): q = petale(s, s * .17, i / np_ * 2 * pi + .2, 4); g.add([fn(*p) for p in q], [tuple(range(len(q)))[::-1]], **k)
    q = [(s * .11 * math.cos(b / 6 * 2 * pi), s * .11 * math.sin(b / 6 * 2 * pi)) for b in range(6)]; g.add([fn(*p) for p in q], [tuple(range(6))], **k)

# ------------------------------------------------------------ socle et passage
g.lathe([(0, 8.4), (.16, 8.3), (.17, 0.01)], 56, 'y', col='#b79c86', rough=.75)
for i in range(3): bande([((3 + i * 2.4) * math.cos(b / 48 * 2 * pi), (3 + i * 2.4) * math.sin(b / 48 * 2 * pi)) for b in range(48)], .05, lambda x, z: (x, .175, z), True, col='#96806c', rough=.9)
GZ = dict(col='#2f7a35', rough=.95)
for i in range(16):
    for j in range(5): x0, x1, z0, z1 = -8 + i, -7 + i, -2.1 + j * .84, -2.1 + (j + 1) * .84; g.add([(x0, .19, z0), (x0, .19, z1), (x1, .19, z1), (x1, .19, z0)], [(0, 1, 2, 3)], **(GZ if (i + j) % 2 else dict(col='#2a6e31', rough=.95)))
# ------------------------------------------------------------ cône de feuillage
na, ny = 72, 46; V = lambda i, j: (i % na / na * 2 * pi, .17 + (H - .3) * j / ny)
for j in range(ny):
    for i in range(na):
        q = [V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)]; c = np.mean([surf(*p) for p in q], 0)
        if trou(*c, .1): continue
        k = .85 + .3 * rnd.random(); g.add([surf(a, y, .06 * math.sin(a * 23 + y * 5)) for a, y in q], [(0, 1, 2, 3)], col=np.array([.045, .15, .095]) * k, rough=.95)
        if j < 22 and i % 2 == 0 and j % 2 == 0: q = [V(i, j), V(i + 2, j), V(i + 2, j + 2), V(i, j + 2)]; g.add([surf(a, y, -.35) for a, y in q][::-1], [(0, 1, 2, 3)], col='#0a130d', rough=1)
for i in range(3600):   # touffes
    y = .2 + (H - .9) * (1 - math.sqrt(rnd.random())); a = rnd.random() * 2 * pi; c = surf(a, y)
    if trou(*c, .15): continue
    t, u, n = base(a, y); s = .13 + .12 * rnd.random(); b = rnd.random() * 6.28; e = t * math.cos(b) + u * math.sin(b); f = np.cross(n, e); k = .7 + .8 * rnd.random(); p = c + n * .02
    g.add([p + e * s, p - e * s * .5 + f * s * .8, p - e * s * .5 - f * s * .8, p + n * (.16 + .1 * rnd.random()) - u * .06], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], col=np.array([.05, .19, .115]) * k, rough=.95, em=14)
def point(p, t, u, s, **k): g.add([p - t * s, p - u * s, p + t * s, p + u * s], [(0, 1, 2, 3)], **k)
for i in range(1900):   # petites lumières
    y = .5 + (H - 1.2) * (1 - math.sqrt(rnd.random())); a = rnd.random() * 2 * pi; c = surf(a, y)
    if trou(*c, .3): continue
    t, u, n = base(a, y); point(c + n * .24, t, u, .05, **LUM)
for i in range(420):   # lumières du passage
    y = .8 + 7.4 * rnd.random() ** .8; a = rnd.random() * 2 * pi; c = surf(a, y, -.42)
    if trou(*surf(a, y), .2): continue
    t, u, n = base(a, y); point(c - n * .02, t, -u, .035, **LUM)
# guirlande en spirale
for k, (a0, y0, tours, dy) in enumerate([(.4, 8.6, 1.02, 1.5), (2.6, 11.6, 1.05, 1.5), (.9, 14.4, 1.05, 1.3), (3.2, 16.6, 1.05, 1.0), (1.2, 18.3, 1.05, .7)]):
    N = 44; pts = [surf(a0 + i / N * tours * 2 * pi, y0 + dy * math.sin(i / N * pi) * .5 + dy * i / N * .5, .24) for i in range(N + 1)]; g.tube(pts, .055, 5, **BLC)
# motifs filaires : fleurs, étoiles, boules
sect = lambda a, y: (abs(((a + pi) % (2 * pi)) - pi) < .75 and 3 < y < 11.6) or abs(abs(((a + pi) % (2 * pi)) - pi) - pi / 2) < (.95 if y < 9.2 else 0)
faits = []; W = .045
for essai in range(2600):
    y = 1.4 + 15.6 * rnd.random(); a = rnd.random() * 2 * pi; s = (.85 - .028 * y) * (.75 + .4 * rnd.random()); c = surf(a, y)
    if sect(a, y) or any(np.linalg.norm(c - f) < (s + q) * 1.12 for f, q in faits): continue
    faits.append((c, s)); fn = pose(a, y, .25, (rnd.random() - .5) * .5); m = len(faits) % 5
    if m in (0, 3): [bande(petale(s, s * .2, i / 6 * 2 * pi + .3, 4), W, fn, True, **BLC) for i in range(6)]
    elif m in (1,): bande([((s if i % 2 == 0 else s * .42) * math.cos(i / 16 * 2 * pi), (s if i % 2 == 0 else s * .42) * math.sin(i / 16 * 2 * pi)) for i in range(16)], W, fn, True, **BLC)
    else:
        q = s * .85; bande([(q * math.cos(i / 22 * 2 * pi), q * math.sin(i / 22 * 2 * pi)) for i in range(22)], W, fn, True, **BLC); bande([(-.1, q), (-.1, q + .16), (.1, q + .16), (.1, q)], W, fn, **BLC)
        if m == 2: bande([(-.45 * q, -.4 * q), (-.12 * q, 0), (-.3 * q, 0), (0, .6 * q), (.3 * q, 0), (.12 * q, 0), (.45 * q, -.4 * q)], W, fn, True, **BLC)
        else:
            for cx, cy, r in ((-.35, .2, .3), (.35, .3, .24), (.05, -.4, .33)): bande([(q * (cx + (r if i % 2 == 0 else r * .42) * math.sin(i / 10 * 2 * pi)), q * (cy + (r if i % 2 == 0 else r * .42) * math.cos(i / 10 * 2 * pi))) for i in range(10)], W * .8, fn, True, **BLC)
# ------------------------------------------------------------ étoile
C = np.array([0, H + 1.0, 0]); D = [np.array(d, float) / np.linalg.norm(d) for d in [(math.cos(i / 8 * 2 * pi + pi / 2), math.sin(i / 8 * 2 * pi + pi / 2), 0) for i in range(8)] + [(0, 0, 1), (0, 0, -1), (.6, .5, .7), (-.6, .5, .7), (.6, -.5, .7), (-.6, -.5, .7), (.6, .5, -.7), (-.6, .5, -.7), (.6, -.5, -.7), (-.6, -.5, -.7)]]
g.cyl((0, H - .5, 0), (0, H + .6, 0), .16, .1, 8, **OR)
for i, d in enumerate(D):
    L = 1.55 if i in (0, 2, 4, 6) else 1.25 if i < 8 else .95; x = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); b = [C + d * .3 + (x * q + y * r) * .27 for q, r in ((1, 0), (0, 1), (-1, 0), (0, -1))]; p = C + d * L
    g.add(b + [p], [(j, (j + 1) % 4, 4) for j in range(4)], col='#d9a24a', rough=.35, metal=.6, em=8); [g.cyl(q, p, .022, n=3, caps=False, **BLC) for q in b]
# ------------------------------------------------------------ côté doré (−x) : panneau ajouré à fleurs
def panneau(sx, d0, lean): return lambda z, y, d=0: np.array([sx * (R(0) + d0 - lean * y + d), y + .17, z])
PO = panneau(-1, .75, .20); arc = ogive(12); haut = lambda z: .02 + 8.6 * max(0, (z + 6.1) / 9.9) ** 1.25   # bord supérieur qui monte vers l'avant
def plaque(P, zs, bas, sommet, ep, k, ext=1):
    for a, b in zip(zs[:-1], zs[1:]):
        for s, e in ((0, 1), (-ep, -1)):
            q = [P(a, bas(a), s), P(b, bas(b), s), P(b, sommet(b), s), P(a, sommet(a), s)]; g.add(q if e * ext > 0 else q[::-1], [(0, 1, 2, 3)], **k)
        q = [P(a, sommet(a), 0), P(b, sommet(b), 0), P(b, sommet(b), -ep), P(a, sommet(a), -ep)]; g.add(q if ext > 0 else q[::-1], [(0, 1, 2, 3)], **OR)
bas = lambda z: 0 if abs(z + .2) >= AW else np.interp(abs(z + .2), [p[0] for p in arc[12:]], [p[1] for p in arc[12:]])
zs = sorted(set([-6.1, -5.4, -4.6, -3.8, -3.1, -2.36] + [-.2 + p[0] for p in arc] + [1.96, 2.6, 3.2, 3.8])); plaque(PO, zs, bas, lambda z: max(haut(z), bas(z) + .02), .3, ORC)
q = [PO(3.8, 0, 0), PO(3.8, 0, -.3), PO(3.8, haut(3.8), -.3), PO(3.8, haut(3.8), 0)]; g.add(q[::-1], [(0, 1, 2, 3)], **OR)
lib = lambda z, y, r: 0 <= y - r and y + r < min(haut(z - r), haut(z)) and z + r < 3.75 and all(math.hypot(z - (-.2 + p[0]), y - p[1]) > r for p in ogive(20)) and not (abs(z + .2) < demi(y) and y < AH)
fl = []
for r, n in ((.78, 900), (.5, 1500), (.27, 2200), (.09, 2600)):
    for _ in range(n):
        z, y = -6 + 9.8 * rnd.random(), 8.6 * rnd.random()
        if lib(z, y, r + .05) and all(math.hypot(z - a, y - b) > r + c + .03 for a, b, c in fl):
            fl.append((z, y, r)); f = lambda p, q, z=z, y=y: PO(z - p, y + q, .02)
            if r > .1: fleur(lambda p, q: f(-p, q), r, **CREUX)
            else: g.add([f(-r * math.cos(b / 6 * 2 * pi), r * math.sin(b / 6 * 2 * pi)) for b in range(6)], [tuple(range(6))], **CREUX)
def tunnel(x0, x1, z0, k, w=AW, h=AH, ep=.0):   # voûte entre deux plans, visible de dedans
    o = ogive(12, w, h)
    for a, b in zip(o[:-1], o[1:]):
        P = [(x(a[1]), a[1] + .17, z0 + a[0]) for x in (x0, x1)] + [(x(b[1]), b[1] + .17, z0 + b[0]) for x in (x1, x0)]; g.add(P, [(0, 1, 2, 3)], **k)
        if ep: c = np.array([z0, h * .3]); f = lambda p: c + (np.array([z0 + p[0], p[1]]) - c) * (1 + ep); A, B = f(a), f(b); P = [(x(y), y + .17, z) for x, (z, y) in ((x0, A), (x1, A), (x1, B), (x0, B))]; g.add(P[::-1], [(0, 1, 2, 3)], **k)
tunnel(lambda y: -(R(y) - .5), lambda y: -(R0 + 1.03 - .2 * y), -.2, OR)
# ------------------------------------------------------------ côté rouge (+x) : voile bordé de lumière et portique à fleurs
rw, rh = 4.3, 9.4; pr = ogive(18, rw, rh)
def rsurf(z, y, d=.36): r = R(y) + d; z = max(-r * .97, min(r * .97, z)); return np.array([math.sqrt(max(.01, r * r - z * z)), y + .17, z])
for j in range(26):
    y0, y1 = rh * j / 26, rh * (j + 1) / 26
    for i in range(22):
        f = lambda t, y: (-1 + 2 * t / 22) * demi(y, rw, rh); q = [(f(i, y0), y0), (f(i + 1, y0), y0), (f(i + 1, y1), y1), (f(i, y1), y1)]; c = np.mean(q, 0)
        if abs(c[0]) < demi(c[1]): continue
        g.add([rsurf(*p) for p in q][::-1], [(0, 1, 2, 3)], **RG)
g.tube([rsurf(z, y, .42) for z, y in pr], .1, 6, **BLC); fr = []
for r, n in ((.55, 1200), (.33, 1800), (.17, 1800)):
    for _ in range(n):
        z, y = (rnd.random() * 2 - 1) * 4, rnd.random() * 8.8
        if abs(z) + r < demi(y + r * .7, rw, rh) - .15 and (y > AH + 1.3 + r or abs(z) > demi(max(0, y - .6), AW + .75) + r) and all(math.hypot(z - a, y - b) > r + c + .06 for a, b, c in fr): fr.append((z, y, r)); fleur(lambda p, q: rsurf(z - p, y + q, .385), r, col='#35060d', rough=.8)
X1 = R0 + 1.9; tunnel(lambda y: X1, lambda y: R(y) - .5, 0, OR, ep=.24); o = ogive(12); c = np.array([0, AH * .3]); ext = [c + (np.array(p) - c) * 1.24 for p in o]
for sx, x in ((1, X1), ):
    for i in range(24): g.add([(x, max(0, y) + .17, z) for z, y in (o[i], ext[i], ext[i + 1], o[i + 1])], [(0, 1, 2, 3)], **ORC)
for i in range(1, 24, 2): z, y = (np.array(o[i]) + ext[i]) / 2; fleur(lambda p, q: (X1 + .02, max(.05, y) + .17 + q, z - p), .30, col='#ffb257', rough=.5, em=10)
# ------------------------------------------------------------ carte du Bénin, inclinée sur le cône
PT = [(735, 300), (760, 275), (800, 262), (838, 266), (852, 247), (880, 247), (896, 262), (916, 275), (925, 292), (946, 315), (940, 342), (920, 366), (904, 376), (896, 384), (892, 420), (893, 480), (896, 522), (885, 541), (850, 536), (820, 536), (792, 527), (782, 511), (795, 490), (790, 430), (785, 380), (778, 350), (760, 335), (738, 318)]
PT = [((x - 838) * .0212, (541 - y) * .0229) for x, y in PT]; y0 = 3.9; lean = math.atan2(R(y0) - R(y0 + 6.7), 6.7); mm = rx(-lean); at = np.array([0, y0, R(y0) + .55]); M = lambda x, y, d=0: mm @ np.array([x, y, d]) + at
n = len(PT); T3 = [tuple(f) for f in __import__('mathutils').geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in PT]])]; ar = lambda f: (PT[f[1]][0] - PT[f[0]][0]) * (PT[f[2]][1] - PT[f[0]][1]) - (PT[f[2]][0] - PT[f[0]][0]) * (PT[f[1]][1] - PT[f[0]][1]); T3 = [f if ar(f) > 0 else f[::-1] for f in T3]
g.add([M(x, y, .5) for x, y in PT], T3, col='#a8683a', rough=.55, metal=.2); g.add([M(x, y, -.05) for x, y in PT], [f[::-1] for f in T3], **OR); g.add([M(x, y, d) for d in (.5, -.05) for x, y in PT], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], **OR)
def dedans(x, y):
    r = False
    for i in range(n):
        (a, b), (c, d) = PT[i], PT[i - 1]
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: r = not r
    return r
for i in range(40):
    for j in range(62):
        x, y = -2.3 + i * .12 + (j % 2) * .06, .1 + j * .108
        if all(dedans(x + q * .12, y + r * .12) for q, r in ((1, 0), (-1, 0), (0, 1), (0, -1))): point(M(x, y, .512), np.array([1., 0, 0]), mm @ np.array([0, 1., 0]), .034, col='#5a2f16', rough=.6, em=6 if (i * 7 + j * 5) % 3 == 0 else 0)
for x, y, s in ((-.7, 6.0, .1), (.2, 6.2, .12), (.95, 5.7, .1), (-.55, 3.4, .09), (.3, 1.7, .09)): point(M(x, y, .54), np.array([1., 0, 0]), mm @ np.array([0, 1., 0]), s, **LUM)
for lo, hi, c in ((20, 32, '#006e1e'), (3, 12, '#8f5600'), (12, 20, '#820012')): g.tube([M(*PT[i % n], .5) for i in range(lo, hi + 1 - (hi == 32))], .13, 7, col=c, rough=.35, em=9)
# ------------------------------------------------------------ BÉNIN 2027
g.box((0, .72, R0 + 2.0), (7.6, 1.1, 1.35), .04, **ORC); g.box((0, 1.29, R0 + 2.0), (7.8, .08, 1.5), .02, **OR)
g.text('BÉNIN', 2.35, .5, bold=.045, res=3, at=(0, 2.1, R0 + 2.0), col='#ffffff', rough=.35, em=10); g.text('2027', .82, .06, bold=.004, res=3, at=(-.4, .72, R0 + 2.70), col='#fffdf5', rough=.35, em=10)
print('avant cuisson', g.tris(), len(faits), len(fl), len(fr), flush=True)
pk = Pack(); pk.mesh('sapin', g, ao=8, dist=2.2, ground=False, floor=.5); # de loin, sans les touffes
h = pk.h['sapin']; A = lambda k, t: np.frombuffer(bytes(pk.b), getattr(np, t), h[k][1], h[k][0]); tri = A('idx', h['idx'][2]).reshape(-1, 3); e = A('prp', 'uint8').reshape(-1, 4)[:, 3]
h['lod'] = pk.put(tri[e[tri[:, 0]] != 14].reshape(-1).copy()); print('de loin', h['lod'][1] // 3); pk.save(sys.argv[1] + '/sapin')
