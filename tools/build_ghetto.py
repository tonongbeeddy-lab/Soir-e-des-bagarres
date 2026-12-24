"""Codomain, le ghetto au bord de la lagune : immeubles de brique, cour de danse, skatepark, baraques de tôle ; et les toits de tôle de Dantokpa.
Unités en mètres, est = +x, sud = +z.  Usage : python tools/build_ghetto.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_savalou import *
BRI = 11          # em 11 : briques dessinées par la carte graphique (js/pack.js)
ROUILLE = ('#8a4a2c', '#a35a34', '#94826e', '#8b8d8c', '#9c9a94', '#6d3a26', '#a8a49a'); BETON = '#8f8b84'
def grille(g, a, b, h, y0=.05, pas=.28, col='#8d9296'):
    """Grillage de terrain de basket entre deux points au sol."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; m = dict(col=col, rough=.45, metal=.6); f = lambda t, y: (a[0] + d[0] * t, y, a[1] + d[1] * t); N = np.array([-d[1], 0, d[0]])
    n = max(1, round(L / 3)); [g.cyl(f(L * i / n, 0), f(L * i / n, h + .05), .045, n=6, **m) for i in range(n + 1)]; [g.cyl(f(0, y), f(L, y), .03, n=5, **m) for y in (y0 + .05, h)]
    e = .010
    for s in (1, -1):
        t = -h
        while t < L:
            t0, t1 = max(0, t), min(L, t + h); y = lambda q: y0 + ((q - t) if s > 0 else h - (q - t)) * (h - y0) / h; p, q = np.array(f(t0, y(t0))), np.array(f(t1, y(t1)))
            if t1 - t0 > .05: g.add([p - [0, e, 0], q - [0, e, 0], q + [0, e, 0], p + [0, e, 0]], [(0, 1, 2, 3), (3, 2, 1, 0)], **m)
            t += pas
def immeuble(W, D, n, mur, brique=1, bout='', enseigne='#1f5f3c', echelle=1):
    """Immeuble de rapport à l'américaine : rez-de-chaussée à rideaux, étages, corniche, escalier de secours."""
    g = Geo(); E_ = 3.1; H = 3.6 + E_ * n; zf = D / 2; k = dict(col=mur, rough=.9, em=BRI if brique else 0); g.box((0, H / 2, 0), (W, H, D), 0, **k)
    g.box((0, .35, 0), (W + .12, .7, D + .12), .01, col='#5d564e', rough=.95); g.box((0, 3.55, zf + .06), (W + .2, .28, .3), .02, col='#b3a68e', rough=.85)
    g.box((0, H + .1, 0), (W + .5, .35, D + .5), .03, col='#6d5b48', rough=.85); g.box((0, H + .45, 0), (W + .15, .5, D + .15), 0, col='#7d6a55', rough=.9); g.box((0, H + .72, 0), (W - .5, .04, D - .5), 0, col='#2f2d2b', rough=.95)
    [g.box((-W / 2 + .5 + i * (W - 1) / 15, H - .22, zf + .16), (.16, .3, .24), .01, col='#6d5b48') for i in range(16)]
    q = int(W / 3); C = ['#7d8388', '#3d5a78', '#8a4030', '#6a7a4a', '#7d8388', '#50545a']
    for i in range(q):         # rez-de-chaussée
        x = -W / 2 + (i + .5) * W / q
        if i == q // 2:        # porte et perron
            g.box((x, 1.75, zf + .03), (1.5, 2.6, .16), .02, col='#3a2a20'); g.box((x, 1.7, zf + .13), (1.15, 2.3, .06), .01, col='#4a2018', rough=.5); [g.box((x + s_ * .27, 2.1, zf + .17), (.36, 1.1, .02), 0, col='#20282e', rough=.15, em=5) for s_ in (1, -1)]
            for j in range(4): g.box((x, .09 + j * .14, zf + 1.45 - j * .32), (2.3, .16 + j * .0, .34 + (3 - j) * .0), .01, col='#8c857a', rough=.9); g.box((x, .045 + j * .07, zf + 1.45 - j * .32), (2.3, .09 + j * .14, .32), 0, col='#8c857a', rough=.9)
            [g.box((x + s_ * 1.28, .55, zf + .75), (.26, 1.0, 1.6), .03, col='#857d70', rough=.9) for s_ in (1, -1)]
        else:
            c = C[(i * 2 + n) % 6]; g.box((x, 1.55, zf + .04), (W / q - .5, 2.7, .12), .01, col=hexc(c) * .55, rough=.6, metal=.3); [g.box((x, .32 + j * .19, zf + .12), (W / q - .62, .15, .05), .012, col=teinte(c, .06), rough=.5, metal=.45) for j in range(13)]
            g.box((x, 3.1, zf + .2), (W / q - .35, .5, .22), .02, col=[enseigne, '#a8321f', '#c78f1c', '#22496e'][i % 4], rough=.6)
    def fen(x, y, z, r=0, clim=0):
        f = Geo(); f.box((0, 0, .02), (1.25, 1.75, .10), .012, col='#d6ccb8', rough=.8); f.box((0, 0, .06), (1.02, 1.5, .06), 0, col='#1b242b', rough=.12, em=5); f.box((0, 0, .1), (1.04, .06, .04), 0, col='#cbbfa9'); f.box((0, .4, .1), (.05, .72, .03), 0, col='#cbbfa9'); f.box((0, -.95, .12), (1.45, .12, .28), .02, col='#b3a68e', rough=.85)
        if clim: f.box((.15, -.56, .28), (.66, .42, .5), .03, col='#c9c7be', rough=.5); [f.box((.15, -.72 + j * .07, .535), (.56, .025, .01), 0, col='#6d6f70') for j in range(5)]
        g.join(f, ry(r), (x, y, z))
    m = int(W / 2.6)
    for e in range(n):
        y = 3.6 + E_ * e + 1.6
        for i in range(m): fen(-W / 2 + (i + .5) * W / m, y, zf, 0, rnd.random() < .22)
        for i in range(int(D / 3.6)): z = -D / 2 + (i + .5) * D / int(D / 3.6); fen(W / 2, y, z, pi / 2); fen(-W / 2, y, z, -pi / 2)
        for i in range(m // 2): fen(-W / 2 + (i + .5) * W / (m // 2), y, -zf, pi)
    if echelle:                # escalier de secours
        a = dict(col='#26282b', rough=.6, metal=.5); x0 = -W / 2 + W / m; w = W / m * 2 - .5
        for e in range(n):
            y = 3.6 + E_ * e + .55; g.box((x0, y, zf + .75), (w, .05, 1.2), 0, **a)
            for zz, l in ((zf + 1.33, w), ): [g.box((x0, y + v, zz), (l, .04, .04), 0, **a) for v in (.5, 1.0)]; [g.box((x0 - l / 2 + t * l / 9, y + .5, zz), (.025, 1.0, .025), 0, **a) for t in range(10)]
            for s_ in (1, -1): [g.box((x0 + s_ * w / 2, y + v, zf + .75), (.04, .04, 1.2), 0, **a) for v in (.5, 1.0)]; g.tube([(x0 + s_ * w * .4, y, zf + 1.3), (x0 + s_ * w * .4, y - .9, zf + .1)], .03, 5, **a)
            if e < n - 1:
                s_ = 1 if e % 2 else -1; A, B = np.array((x0 - s_ * w * .32, y, zf + .95)), np.array((x0 + s_ * w * .32, y + E_, zf + .95))
                for o in (-.3, .3): g.tube([A + [0, 0, o], B + [0, 0, o]], .035, 5, **a); g.tube([A + [0, .8, o], B + [0, .8, o]], .02, 4, **a)
                [g.box(A + (B - A) * (t + .5) / 11, (.24, .03, .6), 0, **a) for t in range(11)]
        [g.box((x0 + w * .3 + s_ * .22, 3.0, zf + 1.25), (.04, 2.3, .04), 0, **a) for s_ in (1, -1)]; [g.box((x0 + w * .3, 2.0 + t * .3, zf + 1.25), (.44, .03, .03), 0, **a) for t in range(8)]
    g.cyl((W * .28, H + .7, -D * .15), (W * .28, H + 1.5, -D * .15), .9, n=8, col='#5a4634'); [g.cyl((W * .28 + s_ * .8, H + .5, -D * .15 + t * .8), (W * .28 + s_ * .8, H + 1.6, -D * .15 + t * .8), .06, n=5, col='#2a2c2f') for s_ in (1, -1) for t in (1, -1)]
    g.cyl((W * .28, H + 1.6, -D * .15), (W * .28, H + 3.6, -D * .15), 1.15, n=16, col='#6d4f36', rough=.9); g.cyl((W * .28, H + 3.6, -D * .15), (W * .28, H + 4.5, -D * .15), 1.28, .05, n=16, col='#4a3a2c', rough=.8); [g.cyl((W * .28, H + v, -D * .15), (W * .28, H + v + .06, -D * .15), 1.18, n=16, col='#2f2a26') for v in (1.9, 2.6, 3.3)]
    if bout: g.box((W / q, 3.1, zf + .34), (5.6, .62, .1), .02, col=enseigne, rough=.55); g.join(Geo().text(bout, .42, .05, bold=.008, col='#f6f2e4'), None, (W / q, 3.08, zf + .42))
    return g
def immeubles():
    g = Geo(); g.join(immeuble(20, 11, 3, '#cc7358'), None, (-28, 0, -22)); g.join(immeuble(17, 10, 2, '#f0d8a8', 0, 'CHEZ TONTON', '#1f5f3c'), None, (-8.5, 0, -22.5)); g.join(immeuble(19, 11, 3, '#b57c62', enseigne='#7d1f1f'), None, (10.5, 0, -22)); g.join(immeuble(16, 10, 2, '#d99470'), None, (29, 0, -22.5))
    for x0, y0, z0, x1 in ((-19.5, 9.0, -17.2, -16), (0, 8.6, -17.4, 1.2)): pass
    C = ['#e8e4da', '#b8452f', '#3d6a98', '#e0b030', '#4a7a52', '#d8d2c6', '#7a3f6a', '#2b2f38']
    for y, z in ((7.2, -16.1), (9.6, -16.0)):     # linge entre deux immeubles
        P = [(-19 + 9.5 * t / 16, y - .55 * math.sin(pi * t / 16), z) for t in range(17)]; g.tube(P, .012, 4, col='#1f1f1f')
        for t in range(1, 15): x, yy, _ = P[t]; h = R(.5, 1.0); w = R(.36, .52); c = teinte(C[rnd.integers(8)]); s = R(-.05, .05); g.add([(x - w / 2, yy, z), (x + w / 2, yy, z), (x + w * .46, yy - h, z + s), (x - w * .46, yy - h, z + s)], [(0, 1, 2, 3), (3, 2, 1, 0)], col=c, rough=.95)
    return g
def barre(g, x, z, L, y, ax=0):   # barre de slide
    d = lambda t: (x + t, y, z) if ax == 0 else (x, y, z + t); g.tube([d(-L / 2), d(L / 2)], .035, 8, col='#d2d5d8', rough=.2, metal=1); [g.cyl((d(t)[0], .04, d(t)[2]), d(t), .03, n=6, col='#8d9296', metal=.8, rough=.35) for t in (-L * .4, 0, L * .4)]
def quart(g, x, s, z, w, h=1.9, r=2.6):
    """Quart de tube : s = +1 si la courbe monte vers l'est."""
    n = 14; am = math.acos(1 - h / r); P = [(r * math.sin(am * i / n), r * (1 - math.cos(am * i / n))) for i in range(n + 1)]; X1 = P[-1][0]; pl = 1.6; m = dict(col='#a7a29a', rough=.7); f = lambda u, v, zz: (x + s * u, .04 + v, zz)
    for i in range(n): (u0, v0), (u1, v1) = P[i], P[i + 1]; q = [f(u0, v0, z + w / 2), f(u1, v1, z + w / 2), f(u1, v1, z - w / 2), f(u0, v0, z - w / 2)]; g.add(q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], col=teinte('#aaa59c', .03), rough=.6)
    for sg in (1, -1): pol = [f(u, v, z + sg * w / 2) for u, v in P] + [f(X1 + pl, h, z + sg * w / 2), f(X1 + pl, 0, z + sg * w / 2)]; g.add(pol, [tuple(range(len(pol)))[::1 if sg * s > 0 else -1]], col='#8a857d', rough=.85)
    g.box((x + s * (X1 + pl / 2), .02 + h, z), (pl, .05, w), .01, col='#9b968d', rough=.7); g.box((x + s * (X1 + pl), h / 2, z), (.05, h, w), 0, col='#847f77', rough=.85); g.cyl(f(X1, h + .01, z - w / 2), f(X1, h + .01, z + w / 2), .035, n=8, col='#d2d5d8', rough=.2, metal=1)
    for zz in np.linspace(z - w / 2, z + w / 2, 5): g.cyl(f(X1 + pl - .06, h, zz), f(X1 + pl - .06, h + 1.05, zz), .03, n=6, col='#3a3d40', metal=.6)
    [g.cyl(f(X1 + pl - .06, h + v, z - w / 2), f(X1 + pl - .06, h + v, z + w / 2), .025, n=6, col='#3a3d40', metal=.6) for v in (.55, 1.05)]
def table(g, x, z, w, h=.75, a=2.4, b=1.8):      # tremplin central : rampe, plateau, rampe
    P = [(-b - a, 0), (-b, h), (b, h), (b + a, 0)]
    for i in range(3): (u0, v0), (u1, v1) = P[i], P[i + 1]; g.add([(x + u0, .045 + v0, z + w / 2), (x + u1, .045 + v1, z + w / 2), (x + u1, .045 + v1, z - w / 2), (x + u0, .045 + v0, z - w / 2)], [(0, 1, 2, 3)], col='#a7a29a', rough=.6)
    for s in (1, -1): g.add([(x + u, .04 + v, z + s * w / 2) for u, v in P], [(0, 3, 2, 1) if s < 0 else (0, 1, 2, 3)][::1], col='#89847c', rough=.85); g.add([(x + u, .04 + v, z + s * w / 2) for u, v in P], [(0, 1, 2, 3)[::-1] if s > 0 else (0, 1, 2, 3)], col='#89847c', rough=.85)
def pneu(g, x, y, z, m=None): g.join(Geo().lathe([(-.11, .19), (-.12, .30), (-.08, .34), (.08, .34), (.12, .30), (.11, .19), (-.11, .19)], 16, 'y', col='#1b1b1c', rough=.92), m, (x, y, z))
def canape(col='#6d2f2a'):
    g = Geo(); k = dict(col=col, rough=.95); g.box((0, .24, 0), (2.1, .34, .85), .06, 2, **k); g.box((0, .62, -.38), (2.1, .72, .24), .08, 2, **k)
    for s in (1, -1): g.box((s * 1.02, .40, 0), (.22, .52, .9), .08, 2, **k); g.box((s * .46, .47, .05), (.88, .16, .72), .06, 2, col=teinte(col, .1), rough=.95)
    g.box((-.3, .56, .15), (.5, .02, .35), 0, col='#c9b48a', rough=.9); return g
def sono():
    """Gros poste de rue, sur des caisses de boisson."""
    g = Geo(); [g.box((x, .17 + y * .3, 0), (.42, .29, .32), .02, col=c, rough=.6) for x, y, c in ((-.24, 0, '#b3261e'), (.24, 0, '#1f5f9a'), (0, 1, '#c98a14'))]
    g.box((0, .93, 0), (1.05, .56, .27), .035, 2, col='#1b1c20', rough=.35, metal=.4)
    for s in (1, -1): g.cyl((s * .33, .89, .13), (s * .33, .89, .155), .205, n=24, col='#b9bdc2', rough=.25, metal=.9); g.cyl((s * .33, .89, .15), (s * .33, .89, .165), .18, n=24, col='#0f1012', rough=.8); g.cyl((s * .33, .89, .16), (s * .33, .89, .185), .07, n=16, col='#8d9196', rough=.3, metal=.8); g.cyl((s * .33, 1.13, .13), (s * .33, 1.13, .15), .05, n=12, col='#b9bdc2', metal=.9, rough=.3)
    g.box((0, .83, .14), (.24, .20, .02), .01, col='#8d9196', rough=.3, metal=.7); g.box((0, .83, .152), (.18, .12, .01), 0, col='#14171a', rough=.1); g.box((0, 1.03, .14), (.30, .10, .02), .005, col='#d9c27a', rough=.4); [g.box((-.1 + i * .05, 1.15, .14), (.035, .03, .03), .004, col='#c9ccd0') for i in range(5)]; [g.box((-.09 + i * .03, 1.03, .152), (.018, .02 + .05 * ((i * 7) % 5) / 5, .005), 0, col='#38d06a', em=9) for i in range(7)]
    g.tube([(-.42, 1.2, 0), (-.42, 1.33, 0), (.42, 1.33, 0), (.42, 1.2, 0)], .02, 6, col='#b9bdc2', metal=.9, rough=.3); g.tube([(.46, 1.2, -.08), (.62, 1.75, -.12)], .006, 4, col='#c9ccd0', metal=1); return g
def baril(feu=1):
    g = Geo(); g.lathe([(0, .29), (.02, .30), (.29, .30), (.31, .315), (.33, .30), (.58, .30), (.60, .315), (.62, .30), (.87, .30), (.88, .27), (.80, .26)], 20, 'y', col='#6d3a26', rough=.85, metal=.3); [g.cyl((.296 * math.cos(a), .2 + .28 * (i % 2), .296 * math.sin(a)), (.312 * math.cos(a), .2 + .28 * (i % 2), .312 * math.sin(a)), .035, n=8, col='#e07018', em=9) for i, a in enumerate(np.arange(9) * 2 * pi / 9)]
    g.cyl((0, .74, 0), (0, .76, 0), .27, n=14, col='#d8560f', em=9); [g.cyl((R(-.15, .15), .7, R(-.15, .15)), (R(-.24, .24), 1.02, R(-.24, .24)), .025, n=5, col='#2a1c14') for _ in range(6)]; return g
def baraque(var=0):
    """Échoppe de tôle comme à Dantokpa : tôles rouillées et claires, poteaux tordus, bâche, marchandises."""
    g = Geo(); W, D = (4.6, 3.6) if var == 0 else (3.8, 4.2); H = 2.25; T = ROUILLE if var == 0 else ('#a8a49a', '#8b8d8c', '#bdb9ae', '#8a5a3c', '#9c9a94')
    for x in (-W / 2 + .15, W / 2 - .15):
        for z, h in ((-D / 2 + .2, H + .42), (D / 2 - .1, H)): g.cyl((x, 0, z), (x + R(-.05, .05), h, z), .045, n=5, col='#5a4230')
    n = 5
    for i in range(n):        # tôles posées en écaille, chacune un peu de travers
        x0, x1 = -W / 2 - .25 + i * (W + .5) / n, -W / 2 - .2 + (i + 1) * (W + .5) / n + .06; e = R(0, .07) + (i % 2) * .03; dz = R(-.15, .2); c = [T[rnd.integers(len(T))]]; tole(g, (x0, H + e - .05, D / 2 + .35 + dz), (x1, H + e - .05, D / 2 + .35 + dz), (x1, H + e + .5, -D / 2 - .2), (x0, H + e + .5, -D / 2 - .2), c, .30)
    for i in range(3): x = R(-W / 2 + .4, W / 2 - .4); z = R(-D / 2 + .4, D / 2 - .3); g.box((x, H + .66 - (z + D / 2) / D * .5, z), (.36, .14, .22), .02, col=teinte('#8c857a'), rough=.95)
    g.box((0, 1.1, -D / 2 + .2), (W - .3, 2.1, .04), 0, col=teinte('#7d6a55'), rough=.9); s = 1 if var else -1; g.box((s * (W / 2 - .15), 1.05, -.3), (.04, 2.0, D - 1.0), 0, col=teinte('#8a5a3c'), rough=.9)
    g.box((0, .78, D / 2 - .45), (W - .7, .06, .95), .01, col='#8a6a4a'); [g.box((x, .38, D / 2 - .45), (.08, .76, .8), 0, col='#6d4a30') for x in (-W / 2 + .5, W / 2 - .5)]
    C = ['#c9302c', '#e0a01c', '#2f8f4a', '#e8e2d0', '#2c6fa5', '#d9701c', '#7a3f6a']
    for i in range(18): x = -W / 2 + .6 + (i % 9) * (W - 1.2) / 8; g.box((x, .90 + .02 * (i % 3), D / 2 - .68 + (i // 9) * .42), (.30, .18 + .05 * (i % 2), .30), .03, col=teinte(C[(i * 3 + var) % 7]), rough=.7)
    for i in range(7): g.box((-W / 2 + .5 + i * (W - 1) / 6, 1.75, -D / 2 + .26), (.34, .62, .03), 0, col=teinte(C[(i + var * 2) % 7]), rough=.95)
    return g
def parasol(c):
    """Grand parasol délavé, un peu penché, au-dessus d'une table basse."""
    g = Geo(); t = rz(.09); n = 8; r = 1.45
    for i in range(n):
        a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; k = hexc(c[i % len(c)]); q = [(0, 2.62, 0), (r * math.sin(a), 2.06, r * math.cos(a)), (r * 1.0 * math.sin((a + b) / 2), 2.10, r * math.cos((a + b) / 2)), (r * math.sin(b), 2.06, r * math.cos(b))]; Q = [t @ np.array(v) for v in q]; low = [v - np.array([0, .16, 0]) for v in Q[1:]]
        g.add(Q, [(0, 1, 2, 3), (3, 2, 1, 0)], col=k, rough=.85); g.add([Q[1], Q[2], Q[3], low[2], low[1], low[0]], [(0, 5, 4, 1), (1, 4, 3, 2), (1, 4, 5, 0), (2, 3, 4, 1)], col=k * .92, rough=.85)
    g.cyl((0, 0, 0), t @ np.array((0, 2.7, 0)), .025, n=6, col='#c9c4b8'); g.box((.5, .45, .3), (1.3, .05, .8), .01, col='#8a6a4a'); [g.box((.5 + x * .55, .22, .3 + z * .3), (.06, .44, .06), 0, col='#6d4a30') for x in (1, -1) for z in (1, -1)]; C = ['#d9341c', '#e8a01c', '#3f8f3a', '#f0d24a']
    for i in range(12): ell(g, (.0 + (i % 6) * .2, .56, .12 + (i // 6) * .3), (.11, .10, .11), 6, 4, col=teinte(C[i // 3]), rough=.5)
    return g
def muret():
    """Mur bas du bord de route à Dantokpa, couvert d'affiches."""
    g = Geo(); L = 12.; g.box((0, .8, 0), (L, 1.6, .22), 0, col='#9a948a', rough=.95); g.box((0, 1.64, 0), (L + .1, .1, .32), .01, col='#7d776d', rough=.95); C = ['#d8d2c6', '#3d6a98', '#c9b48a', '#b8452f', '#e8e4da', '#4a7a52', '#d9a62c']
    for s in (1, -1):
        for i in range(13): x = -L / 2 + .6 + i * .9; h = R(.5, .8); y = R(.7, 1.05); g.box((x, y, s * .115), (R(.45, .7), h, .01), 0, col=teinte(C[rnd.integers(7)], .15), rough=.9); g.box((x, y + h * .18, s * .121), (.3, h * .28, .01), 0, col=teinte('#3a2a24', .3), rough=.9)
    return g
def cour():
    g = Geo(); X0, X1, Z0, Z1 = -42, 42, -28, 28
    for i in range(14):      # dalles de béton usées, joints et reprises de bitume
        for j in range(9):
            x, z = X0 + (i + .5) * 6, Z0 + (j + .5) * 56 / 9; c = teinte('#77736c' if (i * 7 + j * 3) % 5 else '#5b5955', .07); g.box((x, -.02 + .001 * ((i + j) % 2), z), (5.95, .12, 56 / 9 - .05), 0, col=c, rough=.95)
    g.box((0, -.036, 0), (84, .14, 56), 0, col='#5a564f', rough=1); y = .042
    # piste de danse : carton et lino en damier
    for i in range(5):
        for j in range(5): g.box((-20 + (i - 2) * 1.1, y + .012, 2 + (j - 2) * 1.1), (1.09, .02, 1.09), 0, col='#e4dfd2' if (i + j) % 2 else '#1d1e22', rough=.35)
    for i in range(9): a = i * 2 * pi / 9 + .2; g.join(Geo().box((0, 0, 0), (1.5, .012, 1.0), 0, col=teinte('#b08a5a', .12), rough=.95), ry(R(0, 3)), (-20 + 3.5 * math.cos(a), y + .004 + .002 * i, 2 + 3.4 * math.sin(a)))
    g.join(sono(), None, (-20, y, -2.4)); g.join(canape(), ry(pi / 2), (-25.6, y, 1)); g.join(canape('#3d4a34'), ry(-pi / 2 + .25), (-13.6, y, .4)); g.join(baril(), None, (-13.2, y, 6.4)); g.join(baril(), None, (30, y, 13.5))
    for x, z, k in ((-24.8, 5.4, 3), (-24.1, 5.9, 2), (0, 11.5, 3), (1.0, 11.2, 1), (37, -13, 4), (36.2, -13.6, 2), (-39, -10, 3)): [pneu(g, x + R(-.05, .05), y + .12 + q * .235, z + R(-.05, .05)) for q in range(k)]
    # terrain de basket
    for a, b in (((-31, 13), (13.4, .08)), ((-37.7, 17), (.08, 8)), ((-24.3, 17), (.08, 8)), ((-31, 20.95), (13.4, .08)), ((-33, 18.6), (.08, 4.8)), ((-29, 18.6), (.08, 4.8)), ((-31, 16.2), (4, .08))): g.box((a[0], y + .004, a[1]), (b[0], .012, b[1]), 0, col='#d9d4c6', rough=.9)
    g.box((-31, 1.75, 21.9), (.16, 3.5, .16), .02, col='#5d6266', metal=.5); g.tube([(-31, 3.4, 21.9), (-31, 3.7, 21.3), (-31, 3.7, 20.7)], .06, 7, col='#5d6266', metal=.5); g.box((-31, 3.6, 20.62), (1.8, 1.1, .06), .01, col='#dfe2e4', rough=.4); [g.box((-31 + a, 3.45 + b, 20.58), c, 0, col='#c0392b') for a, b, c in ((0, .22, (.6, .05, .02)), (0, -.22, (.6, .05, .02)), (.28, 0, (.05, .45, .02)), (-.28, 0, (.05, .45, .02)))]
    ring = [(-31 + .23 * math.cos(a), 3.05, 20.3 + .23 * math.sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]]; g.tube(ring, .014, 5, closed=True, col='#d9541c', metal=.4)
    for i in range(12): a, b = i * pi / 6, (i + 1) * pi / 6; [g.cyl((-31 + .23 * math.cos(p), 3.05, 20.3 + .23 * math.sin(p)), (-31 + .13 * math.cos(q), 2.65, 20.3 + .13 * math.sin(q)), .006, n=3, caps=False, col='#e8e4da') for p, q in ((a, b), (b, a))]
    ell(g, (-29.6, y + .12, 18.2), (.12, .12, .12), 14, 10, col='#c4632a', rough=.7)
    grille(g, (-39.5, 24.5), (-22.5, 24.5), 3.4); grille(g, (-39.5, 11), (-39.5, 24.5), 3.4)
    # skatepark
    g.box((19.5, y - .012, -1), (33, .03, 21), .005, col='#989389', rough=.55); quart(g, 5.4, -1, -5.5, 9); quart(g, 33.6, 1, -5.5, 9); table(g, 19.5, -5.5, 6)
    barre(g, 14, 4.6, 5.5, .45); g.box((25, .24, 4.8), (5, .4, .7), .02, col='#8d8880', rough=.7); [g.box((25, .45, 4.8 + s * .35), (5, .05, .05), 0, col='#c9ccd0', rough=.25, metal=1) for s in (1, -1)]
    for i in range(3): g.box((19.5, .1 + i * .13, 8.2 + i * .34), (4, .14 + i * .26, .34), 0, col='#8d8880', rough=.8)
    # rangée de tôle au sud, comme à Dantokpa
    for i, x in enumerate((-14, -8.9, -4, 1, 6.2, 11.2, 16.2, 21.3, 26.4)): g.join(baraque(i % 2), ry(pi + R(-.05, .05)), (x, 0, 23.6 + R(-.3, .3)))
    P = [('#e8d9d2', '#c9584a'), ('#f0ece2', '#e3dfd6'), ('#1d1e22', '#e8e4da'), ('#d8b9a8', '#e8dcd0'), ('#c9b86a', '#5f9a7a', '#c9705a', '#8a9ac0')]
    for i, x in enumerate((-11.4, -6.2, -1.4, 3.8, 8.8, 13.9, 18.8, 24)): g.join(parasol(P[(i * 2) % 5]), ry(R(0, 6)), (x, 0, 20.0 + R(-.4, .5)))
    # murs de graffitis : à l'est, face à l'entrée ; conteneur
    g.box((41, 2.7, 1), (.35, 5.4, 34), 0, col='#a39c90', rough=.9); g.box((41, 5.45, 1), (.5, .14, 34.2), .01, col='#7d776d'); [g.box((41, 2.7, -16 + i * 8.5), (.6, 5.6, .5), .01, col='#8f887c', rough=.9) for i in range(5)]
    co = Geo(); co.box((0, 1.35, 0), (6.1, 2.6, 2.44), .02, col='#2f5f7a', rough=.6, metal=.3); [co.box((-2.9 + i * .29, 1.35, s * 1.235), (.14, 2.4, .05), 0, col='#2a5670', rough=.6, metal=.3) for i in range(21) for s in (1, -1)]; [co.box((s * 3.06, 1.35, q * .6), (.04, 2.4, 1.1), .01, col='#274f68', rough=.6, metal=.3) for s in (1, -1) for q in (1, -1)]; g.join(co, ry(.12), (34, y, 20))
    # entrée à l'ouest : grillage, portique, lettres découpées
    grille(g, (-41.6, -16), (-41.6, -5.2), 3.); grille(g, (-41.6, 5.2), (-41.6, 11), 3.); [g.box((-41.6, 2.7, s * 5), (.34, 5.4, .34), .02, col='#4a4c4f', metal=.6, rough=.5) for s in (1, -1)]; [g.box((-41.6, v, 0), (.16, .16, 10.2), .01, col='#4a4c4f', metal=.6, rough=.5) for v in (4.1, 5.35)]; g.box((-41.6, 4.72, 0), (.06, 1.1, 9.9), 0, col='#17181b', rough=.7)
    for s in (1, -1): g.join(Geo().text('CODOMAIN', 1.12, .1, bold=.03, col='#ffb12a', em=9), ry(-pi / 2 if s < 0 else pi / 2), (-41.6 + s * .09, 4.72, 0))
    # poteaux, fils, baskets pendues, guirlandes
    po = [(-34, -13.4), (-2, 13.8), (38, 13.8), (-2, -13.4), (38, -13.4)]
    for x, z in po: g.cyl((x, 0, z), (x, 7.6, z), .13, .10, n=8, col='#5a4634', rough=.95); g.box((x, 7.1, z), (1.6, .1, .1), 0, col='#4a3a2c')
    def fil(a, b, c, n=20, r=.012): P = [np.array(a) + (np.array(b) - np.array(a)) * t / n - np.array([0, c * math.sin(pi * t / n), 0]) for t in range(n + 1)]; g.tube(P, r, 3, col='#151515'); return P
    for a, b in ((0, 3), (3, 4), (1, 2), (3, 1), (4, 2)):
        for q in (-.6, .6): fil((po[a][0] + q * (a != b), 7.15, po[a][1]), (po[b][0] + q, 7.15, po[b][1]), 1.1)
    for a, b in (((-34, 6.6, -13.4), (-2, 6.6, 13.8)), ((-2, 6.6, 13.8), (-41.6, 5.3, 5)), ((-2, 6.6, -13.4), (38, 6.6, 13.8)), ((-2, 6.6, -13.4), (-41.6, 5.3, -5))):
        P = fil(a, b, 1.7, 26); [ell(g, p - [0, .1, 0], (.055, .075, .055), 6, 4, col='#ffd98a', em=10) for p in P[1:-1]]
    for x, z, c in ((-16, -13.4, '#e8e4da'), (-14.6, -13.4, '#c0392b'), (12, 13.8, '#2b6fc0')):      # baskets pendues au fil
        for s in (1, -1): yy = 5.1 + .16 * s; g.tube([(x, 6.12, z), (x + s * .07, yy + .1, z)], .006, 3, col='#e8e4da'); g.join(Geo().box((0, .03, .02), (.10, .05, .29), .02, col='#f0ece2').box((0, .085, 0), (.095, .09, .25), .03, 2, col=c).box((0, .14, -.07), (.09, .09, .11), .02, col=c), rx(1.2), (x + s * .07, yy, z))
    # bennes à ordures, caisses, cartons
    for x, z, r in ((-17.7, -14.6, .05), (20.6, -14.8, -.06)): b = Geo(); b.add([(sx * w, h, sz * d) for h, w, d in ((.25, .9, .5), (1.25, 1.1, .7)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], col='#2f5a3a', rough=.6, metal=.3); b.box((0, 1.3, -.1), (2.25, .06, 1.2), .02, col='#1c1d20', rough=.6); b.box((0, 1.0, .68), (2.1, .08, .06), .01, col='#254a30'); g.join(b, ry(r), (x, y, z))
    for i in range(16): x, z = [(-16, -14.4), (22.5, -14.6), (31.5, 13.2), (-38.5, -13.4)][i % 4]; g.join(Geo().box((0, 0, 0), (R(.4, .7), R(.3, .5), R(.35, .6)), .01, col=teinte(['#a57c4c', '#b08a5a', '#1d1e22', '#8a6a3f'][i % 4], .1), rough=.95), ry(R(0, 3)), (x + R(-.8, .9), .2 + (i // 4 % 2) * .3, z + R(-.4, .5)))
    return g
def planche():
    """Skateboard, dessus à y = 0,11 ; avant vers +z."""
    g = Geo(); n = 13; P = []; F = []
    for j in range(n):
        t = j / (n - 1) * 2 - 1; z = t * .40; k = max(0, abs(t) - .72) / .28; w = .10 * (1 - max(0, abs(t) - .82) ** 2 * 16); yy = .102 + .055 * k ** 1.4
        P += [(-w, yy, z), (w, yy, z), (-w, yy - .012, z), (w, yy - .012, z)]
    for j in range(n - 1): a, b = j * 4, j * 4 + 4; F += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    F += [(0, 1, 3, 2), ((n - 1) * 4, (n - 1) * 4 + 2, (n - 1) * 4 + 3, (n - 1) * 4 + 1)]
    for i, f in enumerate(F): g.add([P[q] for q in f], [(0, 1, 2, 3)], col='#1a1b1e' if i % 4 == 0 and i < 48 else '#d9541c', rough=.9 if i % 4 == 0 else .45)
    for z in (.24, -.24): g.box((0, .075, z), (.05, .035, .07), .008, col='#b9bdc2', metal=.9, rough=.3); g.cyl((-.10, .045, z), (.10, .045, z), .010, n=6, col='#b9bdc2', metal=.9, rough=.3); [g.cyl((s * .072, .03, z), (s * .108, .03, z), .030, n=12, col='#f0ece2', rough=.5) for s in (1, -1)]
    return g
def clope():
    g = Geo(); g.cyl((0, 0, 0), (0, 0, .052), .0042, n=7, col='#f4f1ea', rough=.9); g.cyl((0, 0, -.022), (0, 0, 0), .0043, n=7, col='#c98a4a', rough=.9); g.cyl((0, 0, .052), (0, 0, .058), .0042, n=7, col='#ff5a14', em=9); return g
if __name__ == '__main__':
    pk = Pack()
    for k, f, ao, d, c in (('gh_immeubles', immeubles, 10, 2, 1.6), ('gh_cour', cour, 12, 1.6, 0), ('gh_planche', planche, 0, 1, 0), ('gh_clope', clope, 0, 1, 0), ('gh_tole0', lambda: baraque(0), 8, 1.2, 0), ('gh_tole1', lambda: baraque(1), 8, 1.2, 0), ('gh_parasol0', lambda: parasol(('#e8d9d2', '#c9584a')), 8, 1, 0), ('gh_parasol1', lambda: parasol(('#1d1e22', '#e8e4da')), 8, 1, 0), ('gh_parasol2', lambda: parasol(('#f0ece2', '#ddd6c8')), 8, 1, 0), ('gh_muret', muret, 6, .6, 2)):
        if len(sys.argv) > 2 and k not in sys.argv[2:]: continue
        pk.mesh(k, f(), ao=ao, dist=d, floor=.5, coupe=c)
    pk.save(sys.argv[1] + '/ghetto')
