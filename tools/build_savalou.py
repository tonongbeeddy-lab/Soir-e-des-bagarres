"""Savalou : palais royal, monuments, maisons, stade, cascade ; et le marché de Gbégamey (Cotonou). Unités en mètres, façade vers +z.
Usage : python tools/build_savalou.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
from mathutils import noise
import gbt
_bake = gbt.bake
def decoupe(g, L):
    """Les grandes faces à quatre côtés sont découpées : l'ombre cuite reste dans les coins au lieu de noircir tout le mur."""
    o = Geo(); V = np.concatenate(g.V)
    for f, m in zip(g.F, g.M):
        k = dict(col=m[:3], rough=m[3], metal=m[4], tint=m[5], em=m[6]); P = V[list(f)]
        if len(f) != 4: o.add(P, [tuple(range(len(f)))], **k); continue
        a, b, c, d = P; n = max(1, int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) / L - .2))); q = max(1, int(np.ceil(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) / L - .2)))
        if min(max(np.linalg.norm(b - a), np.linalg.norm(c - d)), max(np.linalg.norm(d - a), np.linalg.norm(c - b))) < .35: n = q = 1
        W = [(a + (b - a) * i / n) * (1 - j / q) + (d + (c - d) * i / n) * j / q for j in range(q + 1) for i in range(n + 1)]; o.add(W, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(q) for i in range(n)], **k)
    return o
def bake(g, coupe=0, peint=None, **k):
    """peint(p, n) : couleur par sommet, sans facettes, pour les faces marquées em=250."""
    P, N, C, R, I = _bake(decoupe(g, coupe) if coupe else g, **k)
    if peint is not None:
        for i in np.nonzero(R[:, 3] == 250)[0]: C[i] = C[i] * np.clip(peint(P[i], N[i]), 0, 1); R[i, 3] = getattr(peint, 'em', 0)
        if hasattr(peint, 'centre'):   # les feuilles prennent la lumière comme la couronne qui les porte
            i = R[:, 3] == 7; d = (P[i] - np.array([0, peint.centre, 0])) * np.array([1, 1.1, 1]); d /= np.linalg.norm(d, axis=1, keepdims=True); N[i] = np.where((R[i, 0] < 225)[:, None], d, N[i] * .32 + d * .68); N[i] /= np.linalg.norm(N[i], axis=1, keepdims=True)
    return P, N, C, R, I
gbt.bake = bake
pi = math.pi; R = lambda a=0., b=1.: a + (b - a) * rnd.random()
TERRE, OR, NOIR, BLEU = '#c1502c', '#d9b04a', '#17171a', '#6f9fc4'
def nz(p, f=1.): return noise.noise(Vector((p[0] * f, p[1] * f, p[2] * f)))
def teinte(c, a=.12): return np.clip(hexc(c) * (1 + R(-a, a)), 0, 1)
def ell(g, c, r, n=12, m=8, rot=None, **k):
    P = [(math.cos(-pi / 2 + pi * j / m) * math.cos(i / n * 2 * pi), math.sin(-pi / 2 + pi * j / m), math.cos(-pi / 2 + pi * j / m) * math.sin(i / n * 2 * pi)) for j in range(m + 1) for i in range(n)]
    P = np.array(P) * np.array(r); P = P if rot is None else P @ rot.T; g.add(P + np.array(c), [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)], **k)

# ------------------------------------------------------------ appareillage de pierres : cellules de Voronoï en relief
def coupe(P, a, b, c):   # garde a.x + b.y <= c
    o = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0: o.append(p)
        if dp * dq < 0: t = dp / (dp - dq); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return o
def cellules(x0, y0, x1, y1, pas, forme=None, enroule=False):
    nx, ny = max(1, round((x1 - x0) / pas)), max(1, round((y1 - y0) / pas)); S = {}
    for j in range(-1, ny + 1):
        for i in range(nx): S[i, j] = (x0 + (i + .5 + R(-.36, .36)) * (x1 - x0) / nx, y0 + (j + .5 + R(-.36, .36)) * (y1 - y0) / ny)
    for (i, j), s in list(S.items()):
        if j < 0 or j >= ny: continue
        P = list(forme) if forme else [(x0 - (pas if enroule else 0), y0), (x1 + (pas if enroule else 0), y0), (x1 + (pas if enroule else 0), y1), (x0 - (pas if enroule else 0), y1)]
        for a in range(-2, 3):
            for b in range(-2, 3):
                if (a, b) == (0, 0): continue
                k = i + a; d = 0
                if enroule: d = (k // nx) * (x1 - x0); k %= nx
                q = S.get((k, j + b))
                if q is None: continue
                q = (q[0] + d, q[1]); A, B = q[0] - s[0], q[1] - s[1]; P = coupe(P, A, B, (q[0] ** 2 + q[1] ** 2 - s[0] ** 2 - s[1] ** 2) / 2)
                if len(P) < 3: break
            if len(P) < 3: break
        if len(P) < 3: continue
        c = np.mean(P, 0); Q = np.array(P); r = np.linalg.norm(Q - c, axis=1).mean()
        if r < pas * .12: continue
        yield c, c + (Q - c) * (1 - .022 / max(r, .05) - .05)
def pierres(g, cel, f, cols, ep=.05, joint='#25221f', rough=.85):
    """f(x, y, h) place un point du mur ; chaque pierre est une petite dalle bombée."""
    for c, Q in cel:
        n = len(Q); h = ep * R(.7, 1.25); B = [f(x, y, 0) for x, y in Q]; H = [f(*(c + (np.array(q) - c) * .93), h) for q in Q]; co = teinte(cols[rnd.integers(len(cols))], .16)
        g.add(B + H, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col=co * .72, rough=rough); g.add(H + [f(*c, h * 1.12)], [(i, (i + 1) % n, n) for i in range(n)], col=co, rough=rough)
GRIS = ['#8f8a80', '#7d786f', '#a39c8e', '#8a7a66', '#9c8a72']; BRUN = ['#a08468', '#8a6e54', '#b59a7c', '#7d6e60', '#9a7a5c']

# ------------------------------------------------------------ reliefs du royaume (dans le plan xy, taille environ 1)
def icone(k, col=OR, c2=None, metal=.45, rough=.42):
    g = Geo(); m = dict(col=col, metal=metal, rough=rough); n = dict(m, col=c2 or col)
    if k == 0: g.lathe([(-.32, .10), (-.28, .22), (-.05, .32), (.12, .26), (.2, .16), (.3, .2), (.34, .21)], 14, 'y', **m); g.tube([(.25, -.3, .05), (.42, -.34, .05), (.5, -.2, .05), (.4, -.1, .05)], .045, 6, **m)
    if k == 1:
        for i in range(9): a = -.75 + i * .19; h = .5 + .28 * math.sin(i * 2.3) ** 2; g.cyl((a * .6, -.3, .02), (a * .95, h - .1, .04), .10, .01, 6, **m)
        g.lathe([(-.38, .1), (-.36, .34), (-.2, .42), (-.18, .36)], 14, 'y', **n)
    if k == 2:
        for i in (-1, 0, 1): x = i * .24; g.cyl((x, -.1, .06), (x, .5, .06), .03, n=8, **m); g.box((x, -.28, .06), (.10, .4, .07), .02, **n); g.box((x + .05, -.06, .06), (.05, .1, .05), .01, **m)
    if k == 3:
        ell(g, (0, .02, .02), (.42, .26, .16), **m); ell(g, (.42, .10, .06), (.17, .17, .13), **m); ell(g, (.34, .10, .13), (.12, .15, .03), **n); g.tube([(.55, .06, .08), (.64, -.12, .08), (.62, -.32, .08), (.70, -.36, .08)], [.06, .05, .04, .03], 7, **m)
        for x in (-.28, -.12, .16, .3): g.cyl((x, -.05, .05), (x, -.42, .05), .075, n=8, **m)
        g.tube([(.5, 0, .14), (.62, -.03, .18), (.7, .08, .18)], [.025, .02, .006], 6, col='#efe6d0', rough=.4)
    if k == 4: g.box((0, .28, .06), (.55, .13, .10), .02, **m); g.cyl((0, .22, .06), (0, .02, .06), .035, n=8, **n); g.box((0, -.18, .06), (.62, .22, .12), .03, **n); g.box((0, -.36, .06), (.34, .12, .10), .02, **m)
    if k == 5:
        for s in (1, -1): M = rz(s * .75); g.box((0, .12, .05 + .02 * s), (.09, .62, .03), .012, m=M, **m) if False else g.join(Geo().box((0, .14, .05), (.10, .6, .03), .012, **m).box((0, -.28, .05), (.06, .24, .05), .012, **n), M, (0, 0, .02 * s))
    if k == 6:
        ell(g, (0, 0, .03), (.44, .19, .10), 16, 8, **m); g.add([(-.4, 0, .06), (-.66, .2, .06), (-.6, 0, .06), (-.66, -.2, .06)], [(0, 1, 2), (0, 2, 3)], **n); g.add([(-.1, .16, .06), (.12, .34, .06), (.2, .14, .06)], [(0, 2, 1)], **n)
        for i in range(4): g.tube([(-.2 + i * .13, .13, .11), (-.15 + i * .13, 0, .135), (-.2 + i * .13, -.13, .11)], .012, 4, **n)
        ell(g, (.32, .05, .1), (.03, .03, .03), 6, 4, col=NOIR)
    if k == 7: a = np.linspace(0, 1, 26); g.tube([(-.55 + 1.05 * t, .24 * math.sin(t * 12), .06) for t in a], [.03 + .05 * math.sin(pi * min(1, t * 1.15)) for t in a], 7, **m); ell(g, (.55, -.12, .07), (.10, .07, .05), **n)
    if k == 8: g.lathe([(-.4, .16), (-.38, .2), (.2, .3), (.24, .3), (.26, .02)], 14, 'y', **m); [g.cyl((.27 * math.sin(t), .16, .27 * math.cos(t)), (.2 * math.sin(t), -.3, .2 * math.cos(t)), .012, n=4, **n) for t in np.linspace(-1.4, 1.4, 7)]
    if k == 9: g.tube([(-.36, -.44, .05), (-.05, .05, .05), (.1, .42, .05)], .04, 7, **n); g.prof([(.05, .1), (.05, .42), (-.02, .42), (-.02, .12)], .4, .01, m=ry(0), at=(.28, .02, .02), **m)
    if k == 10: g.tube([(-.5, -.2, .06), (0, 0, .06), (.3, .1, .06)], [.09, .07, .05], 7, **m); [g.tube([(.2, .06, .06), (.45, .1 + s * .14, .07), (.62, .12 + s * .3, .05)], [.04, .03, .012], 6, **m) for s in (-1, -.35, .3, 1)]
    if k == 11: ell(g, (0, 0, .02), (.24, .36, .12), 14, 10, **m); [ell(g, (s * .09, .07, .12), (.05, .022, .02), 8, 4, col=NOIR) for s in (1, -1)]; g.box((0, -.02, .13), (.05, .16, .05), .015, **n); ell(g, (0, -.17, .1), (.08, .03, .03), 8, 4, **n); [g.tube([(s * .16, .28, .03), (s * .36, .42, .03), (s * .28, .56, .03)], [.05, .035, .01], 6, **n) for s in (1, -1)]
    if k == 12: g.lathe([(0, .38), (.05, .38), (.09, .26), (.14, .10), (.17, .01)], 18, 'z', **m); [ell(g, (.3 * math.cos(t), .3 * math.sin(t), .07), (.03, .03, .03), 6, 4, **n) for t in np.arange(8) * pi / 4]
    if k == 13: ell(g, (0, 0, .04), (.32, .17, .10), 14, 8, rz(.3), **m); g.tube([(.24, .1, .05), (.34, .26, .05), (.3, .4, .05)], [.09, .06, .05], 8, **m); g.cyl((.32, .4, .06), (.48, .38, .06), .035, .004, 6, **n); g.add([(-.2, .02, .07), (-.62, .16, .05), (-.6, -.06, .05), (-.52, -.2, .05)], [(0, 1, 2), (0, 2, 3)], **n); [g.cyl((s, -.14, .04), (s, -.38, .04), .018, n=5, **n) for s in (-.03, .09)]
    return g
def colonne(g, x, z, r, h, y0=.0):
    """Colonne noire couverte de reliefs dorés entrelacés."""
    g.cyl((x, y0, z), (x, y0 + .55, z), r * 1.35, r * 1.3, 18, col=TERRE); g.cyl((x, y0 + .55, z), (x, y0 + h - .55, z), r, n=18, caps=False, col=NOIR, rough=.6); g.lathe([(y0 + h - .55, r), (y0 + h - .4, r * 1.35), (y0 + h - .12, r * 1.75), (y0 + h, r * 1.8)], 18, 'y', at=(x, 0, z), col=TERRE)
    H = h - 1.1
    for q in range(5):
        a0 = q * 2 * pi / 5; t = np.linspace(.02, .98, 34); g.tube([(x + r * 1.02 * math.cos(a0 + 1.0 * math.sin(v * 9 + q)), y0 + .55 + H * v, z + r * 1.02 * math.sin(a0 + 1.0 * math.sin(v * 9 + q))) for v in t], [r * (.13 + .06 * math.sin(v * 31 + q * 2)) for v in t], 5, col=teinte('#cdb27a', .1), metal=.35, rough=.45)
    for q in range(11): a = q * 2.4; y = y0 + .8 + (H - .5) * q / 11; ell(g, (x + r * math.cos(a), y, z + r * math.sin(a)), (r * .3, r * .42, r * .3), 8, 6, col='#d8c08a', metal=.35, rough=.45)

def portail():
    g = Geo(); W, H = 6.4, 5.0          # deux arches de 6,4 m, fronton cintré
    for x in (-W, 0, W): colonne(g, x, 0, .42, H)
    y0, yb = H, H + 1.05
    for s in (-1, 1):       # voûtes surbaissées
        n = 20; q = [(s * W / 2 + (W / 2 - .3) * -math.cos(a), y0 - .05 + 1.02 * math.sin(a)) for a in np.linspace(0, pi, n)]
        for z in (.38, -.38):
            P = [(a, b, z) for a, b in q] + [(a, yb + .05, z) for a, b in q]; g.add(P, [((i, i + 1, n + i + 1, n + i) if z > 0 else (i + 1, i, n + i, n + i + 1)) for i in range(n - 1)], col=TERRE, rough=.75)
        g.add([(a, b, z) for z in (.38, -.38) for a, b in q], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], col='#a8431f', rough=.8)
    for x in (-W, 0, W): g.box((x, y0 + .5, 0), (.72, 1.15, .76), 0, col=TERRE, rough=.75)
    L = W * 2 + 1.5; g.box((0, yb + .56, 0), (L, 1.12, .7), .01, col=TERRE, rough=.75); g.box((0, yb + .56, 0), (L - .3, .86, .80), .01, col=NOIR, rough=.6); g.box((0, yb + 1.2, 0), (L + .5, .18, 1.0), .03, col='#b3472a', rough=.7)
    n = 14; pw = (L - .5) / n; NM = ['VODOUN', 'DANXOMÈ', 'DOKPO', 'LE FEU', 'TASSINON', 'LE TOGUI', 'ADJINAKOU', 'GOMITAGBÉ', 'GOUHOUNDÉ', 'KLAN', 'LA HOUE', 'LE POISSON', 'LE MASQUE', 'LE TAM-TAM']; IC = [7, 0, 0, 1, 9, 2, 3, 4, 12, 5, 10, 6, 11, 8]
    for s in (1, -1):
        for i in range(n + 1): g.box((-L / 2 + .25 + i * pw, yb + .56, s * .41), (.03, .86, .03), 0, col=OR, metal=.4, rough=.4)
        for i in range(n): g.join(icone(IC[i]), (rz(0) * .62) @ (np.eye(3) if s > 0 else ry(pi)), (s * (-L / 2 + .25 + (i + .5) * pw), yb + .62, s * .41))
    yf = yb + 1.29; n = 40; X = np.linspace(-L / 2 - .1, L / 2 + .1, n); f = lambda x: yf + .55 + 1.95 * math.cos(x / (L / 2 + .1) * pi / 2) ** .8
    for z, o in ((.32, 1), (-.32, -1)): P = [(x, yf, z) for x in X] + [(x, f(x), z) for x in X]; g.add(P, [((i, i + 1, n + i + 1, n + i) if o > 0 else (i + 1, i, n + i, n + i + 1)) for i in range(n - 1)], col=TERRE, rough=.75)
    P = [(x, f(x) + d, z) for d, z in ((0, .45), (.14, .45), (.14, -.45), (0, -.45)) for x in X]; g.add(P, [(k * n + i, k * n + i + 1, (k + 1) % 4 * n + i + 1, (k + 1) % 4 * n + i) for k in range(4) for i in range(n - 1)], col='#cf5c36', rough=.7)
    for x in (-L / 2 - .1, L / 2 + .1): g.box((x, yf + .33, 0), (.1, .8, .9), 0, col='#cf5c36', rough=.7)
    for s in (1, -1):
        M = np.eye(3) if s > 0 else ry(pi); b = Geo(); arc = lambda x: .30 * math.cos(x / 3.2 * pi / 2)
        n = 24; X2 = np.linspace(-2.9, 2.9, n); b.add([(x, 1.55 + arc(x) + d, .05) for d in (-.30, .30) for x in X2], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col=BLEU, rough=.6)
        for q in (1, -1): b.add([(q * 2.9, 1.27 + .0, .04), (q * 3.75, 1.02, .02), (q * 3.5, 1.28, .02), (q * 3.8, 1.55, .02), (q * 2.9, 1.86, .04)], [(0, 1, 2) if q > 0 else (0, 2, 1), (0, 2, 4) if q > 0 else (0, 4, 2), (2, 3, 4) if q > 0 else (2, 4, 3)], col='#5b8ab0', rough=.6); b.join(icone(11), np.eye(3) * .42, (q * 2.62, 1.62, .06))
        b.text('ROYAUME', .56, .07, bold=.012, res=3, fn=lambda p: (p[0], p[1] + arc(p[0]) + 1.55, p[2] + .08), col='#8e2f1c', rough=.5); b.text('DE', .26, .05, bold=.006, at=(0, 1.13, .06), col=OR, metal=.4, rough=.4)
        b.box((0, .74, .03), (3.7, .52, .06), .02, col=NOIR); b.text('SAVALOU', .50, .06, bold=.01, res=3, at=(0, .74, .09), col=OR, metal=.45, rough=.4); b.box((0, .22, .05), (5.1, .44, .08), .015, col=BLEU, rough=.6); b.text('PALAIS ROYAL', .40, .06, bold=.01, res=3, at=(0, .22, .12), col='#8e2f1c', rough=.5); [b.join(icone(9), np.eye(3) * .4 @ rz(q * .9), (q * 2.2, .22, .1)) for q in (1, -1)]
        g.join(b, M, (0, yf + .12, s * .32))
        t = Geo().text('MONUMENT CULTUREL', .27, .05, bold=.008, res=2, col=OR, metal=.45, rough=.4); g.join(t, M, (0, y0 + .78, s * .41))
    return g

def mur(var=0):
    """Mur de pierres de 6 m avec reliefs et plaque bleue."""
    g = Geo(); L, H = 6., 1.9; g.box((0, H / 2, 0), (L, H, .42), 0, col='#2b2724', rough=.9); g.box((0, H + .05, 0), (L, .1, .56), .02, col='#8d857a', rough=.85)
    for s in (1, -1): pierres(g, cellules(-L / 2, 0, L / 2, H, .42), (lambda x, y, h, s=s: (x * s, y, s * (.21 + h))), GRIS if var < 2 else BRUN, .05)
    if var:
        for i, (k, x) in enumerate({1: [(3, -1.9), (2, 0), (5, 1.9)], 2: [(10, -1.9), (7, 0), (8, 1.9)], 3: [(13, -1.9), (12, 0), (0, 1.9)]}[var]): g.join(icone(k, *[('#2f4a5c', '#8fb0c0'), ('#3a3d42', '#c9a24a'), ('#5c5650', '#b8a98a')][(i + var) % 3], .3, .5), np.eye(3) * 1.25, (x, 1.08, .27)); g.box((x + .1, .28, .27), (.7, .24, .05), .01, col='#1f63b8', rough=.45); [g.box((x + .1, .33 - j * .07, .30), (.5 - j * .14, .025, .006), 0, col='#e8eef6') for j in range(3)]
    return g

def tole(g, a, b, c, d, col=('#9c3524', '#8a2c1e', '#a8432e'), pas=.32, ep=.03):
    """Pan de tôle ondulée : a, b en bas (gauche, droite vu de dehors), c, d en haut (droite, gauche)."""
    a, b, c, d = map(lambda q: np.array(q, float), (a, b, c, d)); n = max(2, int(np.linalg.norm(b - a) / pas)); N = np.cross(b - a, d - a); N /= np.linalg.norm(N)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; tm = (t0 + t1) / 2; f = lambda t, u: (a + (b - a) * t) * (1 - u) + (d + (c - d) * t) * u; co = teinte(col[rnd.integers(len(col))], .10); u_ = R(.3, .7); co2 = co * R(.78, 1.05)
        for u0, u1, k in ((0, u_, co2), (u_, 1, co)): g.add([f(t0, u0), f(tm, u0) + N * ep * 1.6, f(t1, u0), f(t1, u1), f(tm, u1) + N * ep * 1.6, f(t0, u1)], [(0, 1, 4, 5), (1, 2, 3, 4)], col=k, rough=.62, metal=.15)
    g.add([a - N * .04, b - N * .04, c - N * .04, d - N * .04], [(3, 2, 1, 0)], col='#3b2a20', rough=.9)
def croupe(g, w, d, y, h, deb=.7, **k):   # toit à quatre pans
    X, Z = w / 2 + deb, d / 2 + deb; r = max(.05, X - Z); y1 = y - .12; A = [(-X, y1, Z), (X, y1, Z), (X, y1, -Z), (-X, y1, -Z)]; T = [(-r, y + h, 0), (r, y + h, 0)]
    tole(g, A[0], A[1], T[1], T[0], **k); tole(g, A[2], A[3], T[0], T[1], **k); tole(g, A[1], A[2], (r, y + h, -.02), (r, y + h, .02), **k); tole(g, A[3], A[0], (-r, y + h, .02), (-r, y + h, -.02), **k); g.cyl((-r, y + h + .02, 0), (r, y + h + .02, 0), .09, n=6, col='#7a2718', rough=.6)
def porte(g, x, z, w=1., h=2.1, col='#5a3a24', s=1): g.box((x, h / 2, z), (w + .16, h + .1, .06), .01, col='#8a7c6a'); g.box((x, h / 2, z + s * .03), (w, h, .06), .01, col=col, rough=.6); [g.box((x + q * w * .24, h * .5, z + s * .065), (w * .34, h * .8, .02), .008, col=teinte(col)) for q in (1, -1)]
def fenetre(g, x, y, z, w=1., h=1., col='#4a6f86', s=1): g.box((x, y, z), (w + .14, h + .14, .05), .01, col='#cfc4b0'); g.box((x, y, z + s * .02), (w, h, .04), 0, col='#1a1714', rough=.3); [g.box((x + q * w * .26, y, z + s * .05), (w * .46, h * .96, .03), .006, col=teinte(col), rough=.6) for q in (1, -1)]

def palais():
    """Corps de logis rouge du palais : galerie sur poteaux, grand toit de tôle rouge."""
    g = Geo(); W, D, H = 19., 8., 3.3; RG = '#b8391f'; g.box((0, .15, .9), (W + 1.2, .3, D + 2.6), .03, col='#8d7a66', rough=.9); g.box((0, H / 2 + .3, -.6), (W, H, D - 1.8), .02, col=RG, rough=.8); g.box((0, .55, -.6), (W + .05, .5, D - 1.75), 0, col='#7d2413', rough=.85); zf = D / 2 - 1.5 + .02
    for x in (-7.2, -2.4, 2.4, 7.2): porte(g, x, zf, 1.1, 2.5, '#4a2a18')
    for x in (-4.8, 4.8): fenetre(g, x, 1.9, zf, 1.1, 1.2, '#6d2818')
    for i in range(8): x = -W / 2 + .5 + i * (W - 1) / 7; g.box((x, 1.9, D / 2 + 1.0), (.36, 3.2, .36), .03, col=RG, rough=.8); g.box((x, .55, D / 2 + 1.0), (.46, .5, .46), .03, col='#7d2413')
    g.box((0, H + .15, D / 2 + 1.0), (W, .34, .4), .02, col=RG); [g.join(icone(k), np.eye(3) * .8, (x, 2.0, zf + .03)) for k, x in ((3, -9.0), (9, 0), (6, 9.0))]; g.box((0, H - .12, D / 2 + 1.26), (3.0, .7, .08), .01, col=NOIR); g.text('MUSÉE', .5, .05, bold=.008, at=(0, H - .14, D / 2 + 1.32), col=OR, metal=.4, rough=.4)
    croupe(g, W, D + 2.0, H + .35, 2.5, .6) if False else None; t = Geo(); croupe(t, W, D + 2.0, H + .35, 2.5, .65); g.join(t, None, (0, 0, .3)); return g

def arbre_rois():
    """Arbre généalogique des rois : tronc turquoise, une plaque par règne."""
    g = Geo(); T = ['#12706e', '#0f5f60', '#1a8480']; m = dict(rough=.42); g.lathe([(0, 1.55), (.34, 1.55), (.4, 1.45), (.42, .2)], 22, 'y', col='#6d4a38', rough=.85); pierres(g, cellules(0, .03, 2 * pi * 1.55, .33, .32, enroule=True), lambda x, y, h: ((1.55 + h) * math.cos(-x / 1.55), y, (1.55 + h) * math.sin(-x / 1.55)), BRUN, .04)
    def br(P, r, n=10): g.tube(P, r, n, col=T[rnd.integers(3)], **m)
    P = []; n, k = 22, 26       # tronc noueux
    for j in range(k):
        v = j / (k - 1); y = .4 + 4.1 * v; r = .30 + .62 * math.exp(-v * 9) + .40 * math.exp(-((v - .28) / .26) ** 2) * .55
        for i in range(n): a = i / n * 2 * pi; q = r * (1 + .10 * math.sin(a * 5 + v * 5) + .06 * nz((math.cos(a) * 2, y * 2, math.sin(a) * 2), 1.5)); P.append((q * math.cos(a), y, q * math.sin(a)))
    for j in range(k - 1):
        for i in range(n): f = (j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n); g.add([P[t] for t in f], [(0, 1, 2, 3)], col=np.clip(hexc('#17807c') * (.72 + .5 * abs(math.sin(i * 1.3 + j * .4))), 0, 1), **m)
    br([(0, 4.3, 0), (0, 5.2, 0), (.03, 6.4, 0), (-.02, 7.9, 0)], [.30, .22, .17, .12]); br([(0, 4.4, 0), (-.7, 4.75, .02), (-1.35, 5.35, 0), (-1.75, 5.7, 0), (-1.85, 6.2, 0)], [.26, .2, .16, .14, .17]); br([(0, 4.4, 0), (.6, 4.8, 0), (1.15, 5.5, .03), (1.3, 6.3, 0), (1.45, 8.3, 0)], [.26, .2, .17, .14, .12]); br([(.45, 4.75, 0), (.68, 5.7, -.05), (.62, 7.2, 0)], [.15, .12, .11]); br([(0, 2.7, 0), (.7, 2.95, .1), (1.15, 3.1, .1)], [.2, .15, .1]); br([(0, 1.9, 0), (-.7, 2.1, .2), (-1.2, 2.3, .2)], [.24, .17, .1]); br([(0, 1.9, 0), (.8, 2.0, -.1), (1.2, 2.3, -.15)], [.22, .13, .05])
    PL = [('SOHA', '1557 - 1642', 0, 1.02, .82, 0), ('ADIGBLI', 'RÉGENT 1615 - 1657', -1.15, 1.82, .5, .06), ('AVA', '', -1.12, 2.42, .42, -.04), ('PRINCE', 'AKPATA', 0, 2.25, .66, 0), ('TCHAOU', '1722 - 1769', 1.22, 3.06, .32, .03), ('BAGLO', '', 0, 3.12, .52, -.02), ('DJEÏZO', '', .02, 3.88, .42, .02), ('GBADEBOU', '', 0, 4.52, .42, -.03), ('GOUGNISSO', '', 0, 5.28, .30, .02), ('PRINCE', '', -.98, 5.05, .24, .16), ('GANDIGBÉ', '', -1.72, 5.78, .24, .12), ('ZOUNDÉGLA', '', 1.02, 5.2, .26, -.12), ('LINTONON', '', .62, 5.75, .22, -.08), ('', '', 0, 6.05, .24, .03), ('', '', .02, 6.65, .22, -.03), ('AWOYO', '', 0, 7.35, .20, .03), ('', '', .62, 7.15, .19, -.04), ('TOSSOH', '2006 - 2014', 1.42, 7.05, .22, -.06)]
    for a, b, x, y, z, t in PL:
        q = Geo(); q.box((0, 0, 0), (.92, .56, .09), .025, col=teinte('#8a4a2c', .1), rough=.7)
        if not a: [q.box((0, .12 - i * .12, .05), (.6 - .12 * i, .03, .01), 0, col='#d9cfbc') for i in range(3)]
        else: q.text(a, min(.2, 1.12 / len(a)), .02, bold=.004, at=(0, .12 if b else 0, .055), col='#f4efe2', rough=.6)
        if b: q.text(b, min(.15, 1.45 / len(b)), .02, bold=.002, at=(0, -.13, .055), col='#f4efe2', rough=.6)
        g.join(q, rz(t), (x, y, z)); g.join(q, ry(pi) @ rz(-t), (x, y, -z * .9))
    return g

def monument():
    """Rond-point d'entrée : grand C orangé, plateforme, tam-tam."""
    g = Geo(); O = '#d2551c'; g.cyl((0, 0, 0), (0, .55, 0), 5.2, n=40, col='#cdb592', rough=.8); g.cyl((0, .55, 0), (0, .72, 0), 5.35, n=40, col='#e2d2b4', rough=.7); w = 1.5; n = 34; Rx, r0, c = 5.0, 3.95, (1.6, 5.7); A = np.linspace(-1.95, -4.65, n)
    f = lambda a, r, z: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z); P = []
    for a in A: e = .5 + .5 * abs(math.sin((a + 3.3) * .9)) if False else 1; P += [f(a, Rx, w / 2), f(a, Rx, -w / 2), f(a, r0 + .25, -w / 2), f(a, r0 + .25, w / 2)]
    for i in range(n - 1):
        for k in range(4): q = (i * 4 + k, i * 4 + 4 + k, i * 4 + 4 + (k + 1) % 4, i * 4 + (k + 1) % 4); g.add([P[t] for t in q], [(0, 1, 2, 3)], col=teinte(O if k % 2 == 0 else '#b84714', .03), rough=.55)
    g.add(P[:4], [(0, 1, 2, 3)], col=O); g.add(P[-4:], [(3, 2, 1, 0)], col=O); q = np.mean(P[-4:], 0); g.box(q + np.array([.35, .12, 0]), (1.7, .26, w + .25), .03, col='#e06a2a', rough=.5); g.box(q + np.array([.35, .32, 0]), (1.3, .16, w), .03, col=O, rough=.5)
    g.box((0, 1.5, 0), (1.9, 1.7, w + .3), .05, col=O, rough=.55); g.box((.6, 2.55, 0), (7.0, .42, 2.3), .05, col=O, rough=.55); g.box((.6, 2.8, 0), (7.2, .12, 2.5), .03, col='#e06a2a', rough=.5)
    x = 1.35; g.cyl((x, 2.86, 0), (x, 3.75, 0), .55, .5, 22, col='#c14a1c', rough=.55); g.lathe([(3.75, .5), (3.8, .78), (3.98, .82), (4.02, .8), (4.03, .02)], 24, 'y', at=(x, 0, 0), col='#4a3526', rough=.6); g.cyl((x, 4.035, 0), (x, 4.05, 0), .7, n=24, col='#d9c39a', rough=.7); D = Geo(); D.lathe([(-.16, .02), (-.16, .72), (-.12, .8), (.12, .8), (.16, .72), (.16, .02)], 26, 'z', col='#e6d6a8', rough=.6); D.lathe([(-.09, .815), (.09, .815)], 26, 'z', col='#b08a3a', metal=.4); g.join(D, ry(.35), (x + .95, 3.75, .35)); g.box((-.95, 3.1, 0), (.9, .5, .9), .05, col='#5a3a24'); return g

AFR = [(-.18, .98), (.02, 1.0), (.12, .9), (.3, .9), (.42, .86), (.52, .62), (.62, .40), (.72, .33), (.88, .37), (.78, .12), (.56, -.12), (.55, -.40), (.44, -.55), (.42, -.72), (.26, -.96), (.08, -1.0), (0, -.78), (-.06, -.52), (0, -.28), (-.10, -.06), (-.12, .10), (-.3, .13), (-.5, .08), (-.66, .24), (-.76, .44), (-.7, .62), (-.52, .82), (-.38, .95)]
def pantheon():
    """Panthéon de la résistance panafricaine : l'Afrique en pierre, soutenue par des corps de bronze."""
    g = Geo(); BR = ['#5a4a30', '#4a3c28', '#6b5836']; g.box((0, .95, 0), (11, 1.9, 1.5), 0, col='#2a2622'); g.box((0, 1.95, 0), (11.1, .12, 1.7), .03, col='#8d857a', rough=.85)
    for s in (1, -1): pierres(g, cellules(-5.5, 0, 5.5, 1.9, .5), (lambda x, y, h, s=s: (x * s, y, s * (.75 + h))), GRIS, .06)
    for s in (1, -1): pierres(g, cellules(-.75, 0, .75, 1.9, .5), (lambda x, y, h, s=s: (s * (5.5 + h), y, -x * s)), GRIS, .06)
    S = 2.9; cy = 1.95 + S * 1.0; F = [(x * S, y * S + cy) for x, y in AFR[::-1]]; n = len(F)
    g.add([(x, y, z) for z in (.24, -.24) for x, y in F], [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)], col='#7d766a', rough=.9); g.add([(x, y, .24) for x, y in F], [tuple(range(n))], col='#25221f'); g.add([(x, y, -.24) for x, y in F], [tuple(range(n))[::-1]], col='#25221f')
    ys = [y for _, y in F]
    for s in (1, -1): pierres(g, cellules(-S, min(ys), S, max(ys), .46, F), (lambda x, y, h, s=s: (x, y, s * (.24 + h)) ) if s > 0 else (lambda x, y, h: (x, y, -.24 - h)), GRIS, .05) if s > 0 else None
    for t, y, z, c, x in (('KANNUMONO SOJI', cy + 2.05, .40, '#1f6b4a', -.3), ('PANTHÉON DE LA', cy + 1.42, .46, '#2c2c30', -.12), ('RÉSISTANCE PANAFRICAINE', cy + .86, .36, '#2c2c30', 0), ('PANAFRICAN', cy + .1, .36, '#b3a22a', .55), ('RESISTANCE', cy - .32, .36, '#b3a22a', .55), ('PANTHEON', cy - .74, .36, '#b3a22a', .55)): g.text(t, z, .09, bold=.008, res=2, at=(x, y, .34), col=c, rough=.5)
    for s in (1, -1):       # drapés rayonnants au pied du continent
        for i in range(10): a = i / 9; x0, x1 = s * (.5 + .45 * a), s * (1.0 + 4.0 * a ** 1.1); y1 = 2.0; y0 = 2.6 + 1.9 * (1 - a * .35); g.tube([(x0, y0, .22), (x0 + (x1 - x0) * .45, y0 - (y0 - y1) * .55, .34), (x1, y1 + .06, .42)], [.07, .15, .2], 7, col=teinte(BR[i % 3], .1), metal=.55, rough=.42)
        for i in range(6): a = i / 5; g.tube([(s * (.6 + .3 * a), 4.0 - a * .8, -.2), (s * (1.8 + 2.2 * a), 2.05, -.4)], [.1, .2], 6, col=teinte(BR[i % 3], .1), metal=.55, rough=.42)
    return g

def socle():
    """Socle rond du roi au buffle, têtes sur bornes jaunes, cygnes blancs."""
    g = Geo(); r = 1.75; H = 3.1; g.cyl((0, 0, 0), (0, H, 0), r, n=36, col='#3a3626', rough=.9); pierres(g, cellules(0, 0, 2 * pi * r, H, .44, enroule=True), lambda x, y, h: ((r + h) * math.cos(-x / r), y, (r + h) * math.sin(-x / r)), ['#b98a34', '#6f8a3a', '#a86a2c', '#8f9a44', '#c79a4a', '#5f7a34'], .05); g.cyl((0, H, 0), (0, H + .1, 0), r + .1, n=36, col='#a08e70')
    g.box((0, 1.7, r + .05), (.9, .55, .08), .015, col='#cfae6a', metal=.3, rough=.4); [g.box((0, 1.85 - i * .11, r + .1), (.6 - .1 * (i % 2), .03, .01), 0, col='#4a3a20') for i in range(4)]
    for s in (1, -1):
        g.box((s * 1.9, .55, 3.2), (.75, 1.1, .75), .02, col='#e0a01c', rough=.6); ell(g, (s * 1.9, 1.42, 3.2), (.22, .3, .25), 14, 10, col='#3a2a22', rough=.4); g.cyl((s * 1.9, 1.08, 3.2), (s * 1.9, 1.25, 3.2), .13, n=10, col='#3a2a22', rough=.4); g.lathe([(1.5, .24), (1.6, .27), (1.72, .2), (1.76, .02)], 14, 'y', at=(s * 1.9, 0, 3.2), col='#8a3a22'); [ell(g, (s * 1.9 + q * .08, 1.45, 3.43), (.035, .02, .02), 6, 4, col='#f0ead8') for q in (1, -1)]
        x, z = s * 2.6, 5.4; ell(g, (x, .32, z), (.34, .32, .55), 16, 10, col='#e9e8e2', rough=.45); g.tube([(x, .4, z + .4), (x, .85, z + .62), (x, 1.2, z + .45), (x, 1.35, z + .62)], [.12, .08, .07, .08], 9, col='#f0efe9', rough=.45); ell(g, (x, 1.36, z + .68), (.09, .09, .13), 10, 8, col='#f0efe9', rough=.45); g.cyl((x, 1.34, z + .78), (x, 1.30, z + .98), .045, .01, 7, col='#d9731c'); [ell(g, (x + q * .3, .42, z - .1), (.08, .22, .45), 10, 8, rx(-.25), col='#dedcd4', rough=.5) for q in (1, -1)]
    g.cyl((0, 0, 2.9), (0, .55, 2.9), .22, .26, 14, col='#e0a01c'); return g

def robe(p, n):
    if ((p[0] / 2.02) ** 2 + ((p[1] - 2.15) / 2.42) ** 2 + ((p[2] - 2.0) / 3.27) ** 2 < 1.03) or ((p[0] / 2.07) ** 2 + ((p[1] - 1.9) / 2.17) ** 2 + ((p[2] + 2.) / 3.67) ** 2 < 1.03): return hexc('#d08a72') * (.6 if p[2] < -1 else 1 - .3 * max(0, (1 - p[2]) / 2))
    k = min(1, max(0, (p[2] + .6) / 1.6)) * min(1, max(0, (p[1] - 2.6) / 1.2)); c = hexc('#4a443c') * (1 - k) + hexc('#9a7a3c') * k; c = c * (1 + .5 * nz(p, 1.1) + .25 * nz(p, 4)); e = abs(math.sin(p[1] * 3.6 + abs(p[0]) * .9 + p[2] * .5 + .35 * nz(p, .7)))
    if p[1] > 4.3 and p[2] > .3 and abs(p[0]) > .45 and e < .13: c = c * .22
    if p[1] < 4.3 and p[2] < 2.4 and abs(math.sin(math.atan2(p[1] - 1.5, p[2] + 1) * 11 + nz(p, .8))) < .3: c = c * .5
    if p[1] > 6.75 and abs(p[0]) < .6 and p[2] > 2.6: c = hexc('#3a2c24')
    return c
def gueule():
    """Entrée en forme de tête de panthère, gueule grande ouverte (volume fondu par voxels dans Blender)."""
    import bpy
    sc = bpy.context.scene.collection
    def obj(l):
        b = Geo(); [ell(b, c, r, 24, 16, q) for c, r, q in l]; P = np.concatenate(b.V); me = bpy.data.meshes.new('a'); me.from_pydata([tuple(p) for p in P], [], b.F); o = bpy.data.objects.new('a', me); sc.objects.link(o); return o
    def mod(o, t, **k):
        m = o.modifiers.new('m', t); [setattr(m, a, v) for a, v in k.items()]; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    B = obj([((0, 5.3, .2), (2.75, 1.75, 2.5), None), ((0, 5.6, 2.2), (2.0, 1.15, 1.5), None), ((1.0, 5.05, 2.75), (1.15, .85, .95), None), ((-1.0, 5.05, 2.75), (1.15, .85, .95), None), ((0, 5.7, 2.6), (2.0, 1.35, 1.5), None), ((0, 6.95, 3.0), (.5, .5, .42), None), ((0, 6.6, 2.0), (.5, .5, 1.4), None), ((0, 3.2, -2.6), (3.3, 3.4, 3.6), None), ((0, 2.2, -5.5), (3.0, 3.0, 3.2), None), ((2.45, 2.2, .3), (.75, 2.8, 1.5), None), ((-2.45, 2.2, .3), (.75, 2.8, 1.5), None), ((0, .0, 1.6), (2.9, .75, 2.4), None), ((2.1, 6.9, -.9), (.65, .85, .45), rz(-.3)), ((-2.1, 6.9, -.9), (.65, .85, .45), rz(.3)), ((1.35, 6.35, 1.6), (.55, .4, .5), None), ((-1.35, 6.35, 1.6), (.55, .4, .5), None)]); mod(B, 'REMESH', mode='VOXEL', voxel_size=.17); mod(B, 'SMOOTH', factor=.6, iterations=6)
    C = obj([((0, 2.15, 2.0), (1.95, 2.35, 3.2), None), ((0, 1.9, -2.0), (2.0, 2.1, 3.6), None)]); mod(B, 'BOOLEAN', object=C, operation='DIFFERENCE'); me = B.data; g = Geo(); V = np.array([v.co[:] for v in me.vertices]); inside = lambda p: ((p[0] / 2.02) ** 2 + ((p[1] - 2.15) / 2.42) ** 2 + ((p[2] - 2.0) / 3.27) ** 2 < 1.03) or ((p[0] / 2.07) ** 2 + ((p[1] - 1.9) / 2.17) ** 2 + ((p[2] + 2.) / 3.67) ** 2 < 1.03)
    for f in me.polygons:
        q = V[list(f.vertices)]; c = q.mean(0)
        if q[:, 1].max() < .0: continue
        g.add(q, [tuple(range(len(q)))], col='#ffffff', rough=.6, em=250)
    IV = '#efe8d6'
    for s in (1, -1): g.cyl((s * 1.22, 4.6, 3.35), (s * 1.15, 3.05, 3.7), .24, .03, 12, col=IV, rough=.35); g.cyl((s * 1.35, .55, 3.75), (s * 1.28, 1.75, 3.7), .2, .03, 12, col=IV, rough=.35); ell(g, (s * 1.42, 6.42, 2.02), (.27, .2, .16), 12, 8, col='#d9b52a', rough=.2); ell(g, (s * 1.44, 6.42, 2.15), (.08, .17, .06), 8, 6, col=NOIR, rough=.2); ell(g, (s * .22, 6.95, 3.40), (.13, .12, .06), 8, 6, col='#140f0d')
    for i in range(7): x = -.84 + i * .28; g.cyl((x, 4.45, 3.45), (x, 4.05, 3.55), .12, .06, 8, col=IV, rough=.35)
    for i in range(7): x = -.9 + i * .3; g.cyl((x, .4, 3.95), (x, .72, 3.9), .11, .06, 8, col=IV, rough=.35)
    P = [(x * (1 - .12 * v ** 3), .10 + .28 * math.sin(min(1, v * 1.15) * pi * .75) - .05 * abs(x) + (.10 if abs(x) < .1 else 0) * -1, -1 + 6.2 * v) for v in np.linspace(0, 1, 16) for x in np.linspace(-1.05, 1.05, 9)]; g.add(P, [(j * 9 + i, (j + 1) * 9 + i, (j + 1) * 9 + i + 1, j * 9 + i + 1) for j in range(15) for i in range(8)], col='#c26a58', rough=.5); return g

def maison(var):
    """Maisons basses de la grand-rue : murs teintés, soubassement sale, toit de tôle rouillée."""
    g = Geo(); W, D, H = [(9.5, 7.5, 3.1), (12., 8., 3.2), (7.5, 6.5, 2.9)][var]; RO = [('#8a4a2c', '#a35a34', '#6d3a26', '#94826e'), ('#94826e', '#8a7a68', '#9c6844', '#7d6c5a'), ('#7a3a22', '#9c4a2a', '#8a5a3c')][var]; m = dict(tint=1, col='#e8e2d6', rough=.88); g.box((0, H / 2, 0), (W, H, D), 0, **m); g.box((0, .28, 0), (W + .06, .56, D + .06), 0, col='#7a4a32', rough=.95)
    zf = D / 2 + .01
    if var == 0: porte(g, -1.2, zf, 1., 2.1, '#3f6a4a'); fenetre(g, -3.4, 1.6, zf, 1., 1., '#3f6a4a'); fenetre(g, 1.4, 1.6, zf, 1., 1., '#3f6a4a'); fenetre(g, 3.4, 1.6, zf, 1., 1., '#3f6a4a')
    if var == 1:       # trois boutiques à rideaux
        for x, c in ((-4, '#2f6f86'), (0, '#a8442c'), (4, '#c79a2c')): g.box((x, 1.25, zf), (2.7, 2.4, .08), .01, col=c, rough=.55, metal=.2); [g.box((x, .25 + i * .2, zf + .05), (2.6, .03, .02), 0, col=hexc(c) * .7) for i in range(11)]; g.box((x, 2.75, zf + .03), (3.2, .5, .08), .01, col=teinte(c), rough=.6)
        for i in range(5): g.cyl((-5.7 + i * 2.85, 0, zf + 2.0), (-5.7 + i * 2.85, 2.6, zf + 2.0), .07, n=7, col='#6d5a44')
        tole(g, (-6.2, 2.5, zf + 2.4), (6.2, 2.5, zf + 2.4), (6.2, 3.0, zf - .05), (-6.2, 3.0, zf - .05), RO)
    if var == 2: porte(g, 1.2, zf, .95, 2., '#4a6f9a'); fenetre(g, -1.2, 1.55, zf, 1., .9, '#4a6f9a'); g.box((-1.2, 2.45, zf + .3), (1.6, .05, .6), .01, col='#94826e')
    for s in (1, -1): fenetre(g, s * W * .28, 1.6, -zf, .9, .9, '#6d5a44', -1)
    if var < 2:         # deux pans, pignons
        h = 1.35; X, Z = W / 2 + .5, D / 2 + .55; tole(g, (-X, H - .15, Z), (X, H - .15, Z), (X, H + h, 0), (-X, H + h, 0), RO); tole(g, (X, H - .15, -Z), (-X, H - .15, -Z), (-X, H + h, 0), (X, H + h, 0), RO); [g.add([(s * W / 2, H, D / 2), (s * W / 2, H, -D / 2), (s * W / 2, H + h * .92, 0)], [(0, 1, 2) if s > 0 else (0, 2, 1)], **m) for s in (1, -1)]
    else: tole(g, (-W / 2 - .5, H - .02, D / 2 + .6), (W / 2 + .5, H - .02, D / 2 + .6), (W / 2 + .5, H + .75, -D / 2 - .4), (-W / 2 - .5, H + .75, -D / 2 - .4), RO); g.box((0, H + .3, -D / 2 + .1), (W, .7, .2), 0, **m); [g.add([(s * W / 2, H, D / 2), (s * W / 2, H, -D / 2), (s * W / 2, H + .72, -D / 2)], [(0, 1, 2) if s > 0 else (0, 2, 1)], **m) for s in (1, -1)]
    return g
def cabane():
    """Échoppe de bois et de tôle au bord de la route."""
    g = Geo(); BO = ['#6d4a30', '#7d5a3c', '#5a3c28', '#8a6a4a']; W, D, H = 3.4, 2.4, 2.4
    for x in (-W / 2, 0, W / 2):
        for z in (-D / 2, D / 2 + .9): g.cyl((x, 0, z), (x, H + (.35 if z > 0 else 0) * 0, z), .06, n=6, col=BO[1])
    for i in range(12): x = -W / 2 + .14 + i * .284; g.box((x, 1.0 + R(-.03, .03), -D / 2), (.27, 2.0, .04), 0, col=teinte(BO[i % 4])); g.box((x, .5, D / 2), (.27, 1.0, .04), 0, col=teinte(BO[(i + 1) % 4]))
    for s in (1, -1): [g.box((s * W / 2, 1.0, -D / 2 + .15 + j * .3), (.04, 2.0, .28), 0, col=teinte(BO[j % 4])) for j in range(8)]
    g.box((0, 1.05, D / 2 + .1), (W + .1, .06, .6), .01, col='#8a6a4a'); C = ['#c9302c', '#e0a01c', '#2f8f4a', '#e8e2d0', '#2c6fa5', '#d9701c']
    for i in range(16): x = -1.5 + i * .2; g.cyl((x, 1.08, D / 2 + .1 + .12 * (i % 3 - 1)), (x, 1.24 + .1 * (i % 2), D / 2 + .1 + .12 * (i % 3 - 1)), .06, n=8, col=C[i % 6], rough=.4)
    for j in (1.4, 1.75): g.box((0, j, -D / 2 + .2), (W - .3, .03, .3), 0, col='#7d5a3c'); [g.box((-1.4 + i * .22, j + .11, -D / 2 + .2), (.15, .2, .15), 0, col=C[(i * 3 + int(j * 5)) % 6], rough=.5) for i in range(13)]
    tole(g, (-W / 2 - .3, H - .1, D / 2 + 1.3), (W / 2 + .3, H - .1, D / 2 + 1.3), (W / 2 + .3, H + .35, -D / 2 - .3), (-W / 2 - .3, H + .35, -D / 2 - .3), ('#8a7a68', '#9c6844', '#7a4a30')); return g
def apatam():
    """Paillote ronde : poteaux de bois, chaume."""
    g = Geo(); [g.cyl((2.3 * math.cos(a), 0, 2.3 * math.sin(a)), (2.3 * math.cos(a), 2.35, 2.3 * math.sin(a)), .08, n=7, col='#5a3f28') for a in np.arange(8) * pi / 4]; n = 40
    for j, (r0, y0, r1, y1) in enumerate(((3.1, 2.0, 2.1, 2.85), (2.25, 2.72, 1.2, 3.6), (1.35, 3.45, .05, 4.5))):
        for i in range(n): a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; h = R(-.10, .06); q = [(r0 * math.cos(a), y0 + h, r0 * math.sin(a)), (r1 * math.cos(a), y1, r1 * math.sin(a)), (r1 * math.cos(b), y1, r1 * math.sin(b)), (r0 * math.cos(b), y0 + h, r0 * math.sin(b))]; g.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], col=teinte('#a5854c', .22), rough=.98)
    g.lathe([(2.05, 2.95), (4.35, .05)], 24, 'y', col='#7a6034', rough=.98); g.lathe([(4.33, .05), (2.03, 2.93)], 24, 'y', col='#5f4a28', rough=.98)
    for i in range(3): a = i * 2.1; g.box((1.1 * math.cos(a), .42, 1.1 * math.sin(a)), (.5, .06, .5), .02, col='#e0a01c'); [g.cyl((1.1 * math.cos(a) + p * .2, 0, 1.1 * math.sin(a) + q * .2), (1.1 * math.cos(a) + p * .2, .42, 1.1 * math.sin(a) + q * .2), .025, n=5, col='#c98a14') for p in (1, -1) for q in (1, -1)]
    g.cyl((0, 0, 0), (0, .7, 0), .06, n=8, col='#5a3f28'); g.cyl((0, .7, 0), (0, .76, 0), .55, n=18, col='#8a6a4a'); return g
def trone():
    g = Geo(); B = '#4a2a18'; g.box((0, .45, 0), (.72, .09, .62), .02, col=B, rough=.45); g.box((0, .52, 0), (.62, .08, .54), .03, 2, col='#c9b07a', rough=.8); g.box((0, 1.02, -.28), (.70, 1.05, .08), .02, col=B, rough=.45); g.box((0, .98, -.23), (.5, .72, .05), .03, col='#c9b07a', rough=.8); ell(g, (0, 1.56, -.28), (.3, .14, .05), 14, 8, col=B, rough=.4); [ell(g, (R(-.22, .22), R(.68, 1.3), -.2), (.05, .06, .01), 6, 4, col='#7a3a20') for i in range(10)]
    for s in (1, -1): g.box((s * .36, .74, .02), (.08, .07, .6), .02, col=B, rough=.45); [g.box((s * .33, .30 + .1 * (z > 0), z), (.08, .6 + .2 * (z > 0), .08), .015, col=B) for z in (.27, -.27)]
    return g
def pylone():
    g = Geo(); n = 7; H = 46.
    for i in range(n): g.treillis((0, H * i / n, 0), (0, H * (i + 1) / n, 0), 2.6 - 1.9 * i / n, 2.6 - 1.9 * (i + 1) / n, 4, .06, .03, col=['#b8372a', '#e6e3dc'][i % 2], rough=.6, metal=.2)
    for y in (34, 38, 41): [g.cyl((.9 * math.cos(a), y, .9 * math.sin(a)), (1.2 * math.cos(a), y, 1.2 * math.sin(a)), .55, n=14, col='#e6e3dc', rough=.4) for a in (0, 2.1, 4.2)]
    ell(g, (0, H + .3, 0), (.16, .22, .16), 8, 6, col='#ff3a20', em=2); return g

def tribune():
    """Tribune du stade omnisports : gradins, murs jaunes, toit vert, spectateurs à venir. Regarde vers +z."""
    g = Geo(); W = 46.; n = 9
    for i in range(n): g.box((0, .35 + .42 * i / 2 + .0, -i * .85), (W, .7 + .42 * i, .86), 0, col='#cdbfa4' if i % 2 else '#c2b498', rough=.9)
    for i in range(1, n, 1): [g.box((x, .75 + .42 * i, -i * .85 + .1), (6.6, .05, .4), 0, col=['#d9a21c', '#e6e0d0'][(i + k) % 2], rough=.6) for k, x in enumerate((-19, -11.4, -3.8, 3.8, 11.4, 19))]
    zb = -n * .85 - .1; g.box((0, 2.6, zb), (W, 5.2, .35), 0, col='#e3b32a', rough=.8); [g.box((s * W / 2, 1.9, zb / 2 + .2), (.35, 3.8, 8.2), 0, col='#e3b32a', rough=.8) for s in (1, -1)]; [g.box((-23 + i * 1.92, 1.05, .55), (.06, 1.0, .06), 0, col='#d9d4c6') for i in range(25)]; g.box((0, 1.5, .55), (W, .06, .06), 0, col='#d9d4c6')
    for i in range(7): x = -21 + i * 7; g.cyl((x, 5, zb), (x, 8.2, zb), .16, n=8, col='#e6e3dc'); g.cyl((x, 7.9, zb), (x, 8.6, 1.0), .11, n=6, col='#e6e3dc'); g.cyl((x, 5.6, zb), (x, 8.2, -3.5), .08, n=6, col='#e6e3dc')
    tole(g, (-W / 2, 8.75, 1.6), (W / 2, 8.75, 1.6), (W / 2, 8.1, zb - .8), (-W / 2, 8.1, zb - .8), ('#1f7a52', '#1a6b48', '#25865c'), .5) ; g.text('STADE OMNISPORTS DE SAVALOU', 1.0, .08, bold=.01, at=(0, 3.4, zb - .22), m=ry(pi) @ np.eye(3), col='#1a6b48') if False else g.join(Geo().text('STADE OMNISPORTS DE SAVALOU', 1.3, .08, bold=.015, col='#1a6b48'), ry(pi), (0, 3.2, zb - .22)); return g
def plat(g, P, y, col, rough=.85): g.add([(x, y, z) for x, z in P], [tuple(range(len(P)))[::-1]], col=col, rough=rough)
def piste():
    """Pelouse, piste d'athlétisme rouge à huit couloirs, terrain de basket : tout est plat. Longueur selon z."""
    g = Geo(); L, r0, w = 36., 29., .98
    def ov(r, n=20): return [(r * math.cos(a), L + r * math.sin(a)) for a in np.linspace(0, pi, n)] + [(r * math.cos(a), -L + r * math.sin(a)) for a in np.linspace(pi, 2 * pi, n)]
    def an(a, b, y, c): A, B = ov(a), ov(b); n = len(A); g.add([(x, y, z) for x, z in A + B], [(i, n + i, n + (i + 1) % n, (i + 1) % n)[::-1] for i in range(n)], col=c, rough=.85)
    an(0.02, r0, .03, '#a8261f'); an(r0, r0 + 8 * w, .035, '#a51f1a'); [an(r0 + i * w - .035, r0 + i * w + .035, .045, '#f0e9e0') for i in range(9)]; an(r0 + 8 * w, r0 + 8 * w + 1.6, .02, '#d8c49c')
    W2, L2 = 25., 39.
    for i in range(12): z0, z1 = -L2 + i * L2 / 6, -L2 + (i + 1) * L2 / 6; plat(g, [(-W2, z0), (W2, z0), (W2, z1), (-W2, z1)], .05, '#3a7a2c' if i % 2 else '#458a34', .95)
    b = lambda x0, z0, x1, z1: plat(g, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .06, '#f2f2ec'); l = .12; X, Z = 23., 37.
    b(-X, -Z, X, -Z + l); b(-X, Z - l, X, Z); b(-X, -Z, -X + l, Z); b(X - l, -Z, X, Z); b(-X, -l / 2, X, l / 2); g.add([(r * math.cos(a), .06, r * math.sin(a)) for r in (7.4, 7.55) for a in np.arange(36) * pi / 18], [(i, (i + 1) % 36, 36 + (i + 1) % 36, 36 + i) for i in range(36)], col='#f2f2ec')
    for s in (1, -1):
        for hx, hz in ((13., 11.), (6., 4.)): q = s * (Z - hz); b(-hx, min(q, q + l), hx, max(q, q + l)); [b(min(t * hx, t * hx + l), min(q, s * Z), max(t * hx, t * hx + l), max(q, s * Z)) for t in (1, -1)]
        [g.cyl((t * 3.66, 0, s * Z), (t * 3.66, 2.44, s * Z), .06, n=8, col='#f4f4f0') for t in (1, -1)]; g.cyl((-3.66, 2.44, s * Z), (3.66, 2.44, s * Z), .06, n=8, col='#f4f4f0')
        for i in range(19): x = -3.66 + i * .4067; g.cyl((x, 2.44, s * Z), (x, 0, s * (Z + 1.6)), .012, n=3, caps=False, col='#dcdcd6')
        for i in range(8): y = 2.44 - i * .3; g.cyl((-3.66, y, s * (Z + 1.6 * i / 8)), (3.66, y, s * (Z + 1.6 * i / 8)), .012, n=3, caps=False, col='#dcdcd6')
    return g
def basket():
    g = Geo(); W, L = 7.5, 14.; plat(g, [(-W - 2, -L - 2), (W + 2, -L - 2), (W + 2, L + 2), (-W - 2, L + 2)], .03, '#9a9690'); plat(g, [(-W, -L), (W, -L), (W, L), (-W, L)], .04, '#a02a34', .7); l = .06; b = lambda x0, z0, x1, z1, c='#f2f2ec', y=.055: plat(g, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, c, .7)
    [b(*q) for q in ((-W, -L, W, -L + l), (-W, L - l, W, L), (-W, -L, -W + l, L), (W - l, -L, W, L), (-W, -l / 2, W, l / 2))]; cer = lambda cz, r, a0, a1, n=28: g.add([(q * math.cos(a), .055, cz + q * math.sin(a)) for q in (r - l, r) for a in np.linspace(a0, a1, n)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col='#f2f2ec', rough=.7); cer(0, 1.8, 0, 2 * pi)
    for s in (1, -1):
        z0, z1 = sorted((s * L, s * (L - 5.8))); b(-2.45, z0, 2.45, z1, '#a8a49e', .05); [b(*q) for q in ((-2.45, z0, -2.45 + l, z1), (2.45 - l, z0, 2.45, z1), (-2.45, s * (L - 5.8) - l / 2, 2.45, s * (L - 5.8) + l / 2))]; cer(s * (L - 1.6), 6.75, *((pi + .1, 2 * pi - .1) if s > 0 else (.1, pi - .1))); cer(s * (L - 5.8), 1.8, *((pi, 2 * pi) if s > 0 else (0, pi)))
        g.box((0, 1.6, s * (L + 1.4)), (.24, 3.2, .24), .02, col='#5d6670', metal=.4); g.cyl((0, 3.1, s * (L + 1.4)), (0, 3.45, s * (L - 1.1)), .08, n=8, col='#5d6670', metal=.4); g.box((0, 3.45, s * (L - 1.15)), (1.8, 1.05, .05), .01, col='#f0f0ec', rough=.3); [g.box((x, y, s * (L - 1.19)), d, 0, col='#c0392b') for x, y, d in ((0, 3.62, (.6, .04, .02)), (0, 3.2, (.6, .04, .02)), (.29, 3.41, (.04, .45, .02)), (-.29, 3.41, (.04, .45, .02)))]
        t = np.arange(18) / 18 * 2 * pi; g.tube([(.23 * math.cos(a), 3.05, s * (L - 1.6) + .23 * math.sin(a)) for a in t], .012, 5, True, col='#d9531c', metal=.4); [g.cyl((.23 * math.cos(a), 3.05, s * (L - 1.6) + .23 * math.sin(a)), (.13 * math.cos(a + .5), 2.62, s * (L - 1.6) + .13 * math.sin(a + .5)), .006, n=3, caps=False, col='#efefe9') for a in t[::2]]
    return g

def roche(p, f=.35): return .9 * nz(p, f) + .45 * nz(p, f * 2.3) + .22 * nz(p, f * 5)
def paroi(c, n):
    m = min(1, math.exp(-((c[0] + 3.2) / 4.6) ** 2) + .9 * math.exp(-((c[0] - 7.2) / 3.6) ** 2)); co = hexc('#96754c') * (.86 + .55 * nz((c[0] * .9, c[1] * .16, 2), 1) + .3 * nz((c[0] * 2.6, c[1] * .4, 5), 1)); co = co * (1 - .72 * m) + hexc('#24201d') * .72 * m; v = max(0, min(1, (nz(c, .45) - .12 + .35 * max(0, n[1])) * 5)) * (m < .6); return co * (1 - v) + hexc('#48642a') * (.8 + .5 * abs(nz(c, 2))) * v
def granite(p, n): t = .5 * nz(p + 5, 1.6) + .35 * nz(p, 6); return hexc('#9a8875') * (1 + .5 * t) * (1 if p[1] > -.2 else .8) * (1 - .4 * (nz(p * [1, .3, 1], 2.2) > .32))
def cascade():
    """Falaise de la cascade : parois brunes striées, vasque ouverte vers +z."""
    g = Geo(); nu, nv = 76, 34; P = []
    for j in range(nv):
        v = j / (nv - 1); y = -1.8 + 20.8 * v
        for i in range(nu):
            u = i / (nu - 1) * 2 - 1; x = 27 * u; z = -13 + 17 * abs(u) ** 2.1 - 3.2 * v ** 1.6; st_ = nz((x * .55, y * .06, 3), 1) * 2.0 + abs(nz((x * 1.1, y * .1, 7), 1)) * 1.3; b = roche((x, y, z), .16) * 1.9; m = math.exp(-((x + 3.2) / 3.4) ** 2) + .8 * math.exp(-((x - 7.2) / 2.6) ** 2); z += st_ + b + m * (.9 - 1.6 * v); y2 = y + roche((x, z, 1), .2) * .8 * (v > .05) - 2.6 * m * max(0, v - .72); z -= max(0, v - .9) * 26; P.append((x + .5 * nz((x, y, 9), .6), y2, z))
    for j in range(nv - 1):
        for i in range(nu - 1):
            g.add([P[t] for t in (j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)], [(0, 1, 2), (0, 2, 3)], col='#ffffff', rough=.8, em=250)
    return g
def bloc(k):
    """Rocher de granite arrondi."""
    import bpy; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); g = Geo(); d = [(1.25, .8, 1.), (1., 1.05, .85), (1.5, .55, 1.1)][k]
    for v in bm.verts: q = np.array(v.co[:]); w = 1 + .30 * nz(q + k * 7, .9) + .10 * nz(q + k * 3, 2.6); v.co = Vector(np.sign(q) * np.abs(q) ** .82 * w * np.array(d))
    for f in bm.faces: g.add([v.co[:] for v in f.verts], [(0, 1, 2)], col='#ffffff', rough=.92, em=250)
    bm.free(); return g
def objets():
    h = Geo(); h.cyl((0, -.35, 0), (0, .55, 0), .045, n=9, col='#6d4a28'); [h.prof([(.05, .28), (.38, .05), (.46, .30), (.38, .56), (.05, .40)], .06, .008, m=ry(0 if s > 0 else pi), col='#d9b04a', metal=.5, rough=.35) for s in (1, -1)]
    b = Geo(); b.lathe([(-.16, .10), (-.14, .24), (.05, .34), (.12, .33), (.12, .28), (.0, .22)], 18, 'y', col='#cdc8bc', rough=.7); [b.cyl((.16 * math.cos(a) * r, .05, .16 * math.sin(a) * r), (.10 * math.cos(a + .5) * r, .28 + .22 * (1.2 - r), .10 * math.sin(a + .5) * r), .06, .008, 6, col=['#d9341c', '#e8861c', '#f0b41a'][i % 3], em=9) for i, (a, r) in enumerate((i * .9, 1.2 - i % 3 * .5) for i in range(12))]
    t = Geo(); t.lathe([(-.45, .2), (-.43, .24), (.0, .30), (.42, .36), (.45, .36), (.46, .02)], 20, 'y', col='#8a5a34', rough=.6); t.cyl((0, .46, 0), (0, .475, 0), .34, n=20, col='#e0cfa4'); [t.cyl((.35 * math.cos(a), .38, .35 * math.sin(a)), (.24 * math.cos(a + .25), -.35, .24 * math.sin(a + .25)), .012, n=4, col='#d9c9a0') for a in np.arange(12) * pi / 6]; return h, b, t

def gbegamey():
    """Marché urbain de Gbégamey : trois toits blancs étagés, poteaux gris bleu, briques, rideaux."""
    g = Geo(); W, D = 56., 36.; PO, BR = '#5d7284', '#a8512f'; g.box((0, .1, 0), (W + 2, .2, D + 2), .02, col='#9a968e', rough=.9)
    for k, (w, d, y0, y1, e) in enumerate(((W + 5, D + 5, 5.3, 7.4, 12.5), (W * .74, D * .70, 8.0, 9.7, 9.5), (W * .46, D * .42, 10.3, 12.4, 0))):
        X, Z = w / 2, d / 2; n = 14; A = lambda t: t ** 1.25; S = [(X - A(i / n) * (X - (w / 2 * .60 if k < 2 else w / 2 - d / 2 + .3)), y0 + (y1 - y0) * (i / n) ** .82, Z - A(i / n) * (Z - (d / 2 * .55 if k < 2 else .15))) for i in range(n + 1)]
        for i in range(n):
            (x0, a, z0), (x1, b, z1) = S[i], S[i + 1]; c = np.clip(hexc('#e9e8e4') * (.97 + .03 * (i % 2)), 0, 1)
            for f in ([(-x0, a, z0), (x0, a, z0), (x1, b, z1), (-x1, b, z1)], [(x0, a, -z0), (-x0, a, -z0), (-x1, b, -z1), (x1, b, -z1)], [(x0, a, z0), (x0, a, -z0), (x1, b, -z1), (x1, b, z1)], [(-x0, a, -z0), (-x0, a, z0), (-x1, b, z1), (-x1, b, -z1)]): g.add(f, [(0, 1, 2, 3)], col=c, rough=.5, metal=.1); g.add([(p[0], p[1] - .14, p[2]) for p in f], [(3, 2, 1, 0)], col='#a9a8a4', rough=.8)
        x, a, z = S[0]; [g.box(c_, d_, .02, col='#d6d5d0', rough=.5) for c_, d_ in (((0, a - .05, z), (2 * x, .28, .12)), ((0, a - .05, -z), (2 * x, .28, .12)), ((x, a - .05, 0), (.12, .28, 2 * z)), ((-x, a - .05, 0), (.12, .28, 2 * z)))]
        if k < 2: x, b, z = S[-1]; h = (8.0, 10.3)[k] - b + .5; [g.box(c_, d_, 0, col='#3d4348', rough=.7) for c_, d_ in (((0, b + h / 2, z - .1), (2 * x, h, .08)), ((0, b + h / 2, -z + .1), (2 * x, h, .08)), ((x - .1, b + h / 2, 0), (.08, h, 2 * z)), ((-x + .1, b + h / 2, 0), (.08, h, 2 * z)))]
    for s in (1, -1):
        for i in range(10): x = -W / 2 + .3 + i * (W - .6) / 9; g.box((x, 2.75, s * (D / 2 + 1.5)), (.32, 5.4, .32), .02, col=PO, rough=.45, metal=.3)
        for i in range(6): z = -D / 2 + .3 + i * (D - .6) / 5; g.box((s * (W / 2 + 1.5), 2.75, z), (.32, 5.4, .32), .02, col=PO, rough=.45, metal=.3)
    C = ['#8f979d', '#8f979d', '#2f6f9a', '#8f979d', '#b84a2c', '#8f979d', '#8f979d']
    def rang(M, at, L, trous):       # rang de boutiques sur un côté
        b = Geo(); n = int(L / 4)
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n; w = L / n
            if i in trous: b.box((x, 4.4, 0), (w, 1.4, .3), 0, col='#8a929a', rough=.5, metal=.3); continue
            q = i % 3 == 1; b.box((x, 2.55, 0), (w, 5.1, .3), 0, col=BR if q else '#c9c6be', rough=.85)
            if q: [b.box((x, .35 + j * .32, .155), (w, .025, .01), 0, col='#8a3f24') for j in range(14)]
            else: b.box((x, 1.5, .17), (w - .7, 2.7, .08), .01, col=C[i % 7], rough=.45, metal=.35); [b.box((x, .35 + j * .24, .22), (w - .75, .03, .02), 0, col=hexc(C[i % 7]) * .75) for j in range(11)]; b.box((x, 3.25, .22), (w - .5, .55, .1), .01, col=['#d9a21c', '#1f7a52', '#c0392b', '#1f5f9a'][i % 4], rough=.5)
            b.box((x, 4.4, .16), (w, 1.35, .05), 0, col='#8a929a', rough=.5, metal=.3)
        g.join(b, M, at)
    rang(np.eye(3), (0, 0, D / 2), W, (6, 7)); rang(ry(pi), (0, 0, -D / 2), W, (6, 7)); rang(ry(pi / 2), (W / 2, 0, 0), D, (4,)); rang(ry(-pi / 2), (-W / 2, 0, 0), D, (4,))
    for s in (1, -1): g.box((0, 5.9, s * (D / 2 + 2.55)), (13.5, 1.0, .12), .02, col='#1f5f3c', rough=.5); g.join(Geo().text('MARCHÉ DE GBÉGAMEY', .82, .06, bold=.012, col='#f6f2e4'), np.eye(3) if s > 0 else ry(pi), (0, 5.9, s * (D / 2 + 2.64)))
    for i in range(6):        # étals sous la halle
        for j in range(4):
            x, z = -21 + i * 8.4, -11 + j * 7.3; g.box((x, .9, z), (4.4, .08, 1.3), .01, col='#b9b4a8'); [g.box((x + q * 2, .5, z), (.1, .8, 1.1), 0, col='#8d8a82') for q in (1, -1)]
            for t in range(16): cc = ['#d9341c', '#e8a01c', '#3f8f3a', '#f0d24a', '#a8441c'][(i + j + t // 4) % 5]; ell(g, (x - 1.9 + t * .25, 1.02 + .05 * (t % 3), z + .28 * (t % 3 - 1)), (.13, .10, .13), 7, 5, col=cc, rough=.5)
    return g

# ------------------------------------------------------------ arbres touffus : une couronne pleine, qui garde sa forme de loin
def feuillu(k):
    rnd = np.random.default_rng(40 + k); A = lambda a, b: a + (b - a) * rnd.random(); g = Geo(); rx, ry_, cy, h = [(3.3, 2.5, 5.2, 3.6), (2.5, 3.9, 6.6, 3.4), (1.7, 1.25, 1.1, .4)][k]
    if k < 2:
        g.tube([(0, -.4, 0), (.08, h * .5, .05), (-.05, h, 0), (0, cy, .1)], [.34, .24, .2, .1], 7, col='#5d4a37', rough=.95); [g.tube([(0, h * .72, 0), (math.cos(a) * rx * .32, h * 1.05, math.sin(a) * rx * .32), (math.cos(a) * rx * .6, cy, math.sin(a) * rx * .6)], [.15, .1, .05], 5, col='#5d4a37', rough=.95) for a in (.4, 2.5, 4.5)]
    lob = [(np.zeros(3), .74)]; n = 12
    for i in range(n): u = 1 - 2 * (i + .5) / n; a = i * 2.39996 + k; q = math.sqrt(1 - u * u); lob.append((np.array([q * math.cos(a), u * .92, q * math.sin(a)]) * A(.50, .62), A(.36, .48)))
    for i in range(46): u = 1 - 2 * (i + .5) / 46; a = i * 2.39996 + k * 2; q = math.sqrt(1 - u * u); d = np.array([q * math.cos(a), u, q * math.sin(a)]); m = max((c @ d + math.sqrt(max(0, r * r - (c @ c - (c @ d) ** 2))) if r * r > c @ c - (c @ d) ** 2 else 0) for c, r in lob[:n + 1]); lob.append((d * (m - .08), A(.15, .24)))
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4 if k < 2 else 3, radius=1); bm.verts.ensure_lookup_table(); V = []
    def ray(d): return max((c @ d + math.sqrt(max(0, r * r - (c @ c - (c @ d) ** 2))) if r * r > c @ c - (c @ d) ** 2 else 0) for c, r in lob)
    for v in bm.verts: d = np.array(v.co); V.append(d * (ray(d) + .035 * nz(d, 7.)))
    V = np.array(V); M = np.array([rx, ry_, rx]); g.add(V * M + np.array([0, cy, 0]), [tuple(x.index for x in f.verts) for f in bm.faces], col='#ffffff', rough=.9, em=250); bm.free()
    for i in range(430 if k < 2 else 150):       # feuilles sur la couronne : le contour n'est jamais lisse
        d = rnd.normal(size=3); d /= np.linalg.norm(d)
        if d[1] < -.55: continue
        c = d * ray(d) * M * A(.98, 1.06) + np.array([0, cy, 0]); e = np.cross(d, rnd.normal(size=3)); e /= np.linalg.norm(e); f = np.cross(d, e) * .8 + d * A(-.3, .7); s = A(.20, .40) * (1 if k < 2 else .6); co = hexc('#5f8f30') * A(.62, 1.3) * (.74 + .26 * d[1])
        g.add([c - e * s, c - f * s * .5, c + e * s, c + f * s * .6], [(0, 1, 2, 3)], col=np.clip(co, 0, 1), rough=.85, em=7)
    return g
def ramure(p, n):
    a = .5 + .5 * nz(p, .9); b = .5 + .5 * nz(p, 3.1); return (hexc('#3f6a22') * (1 - a) + hexc('#7aa83a') * a) * (.62 + .38 * b) * (.70 + .30 * max(0, n[1] * .6 + .4))
ramure.em = 7
def ram(c): f = lambda p, n: ramure(p, n); f.em = 7; f.centre = c; return f

def main():
    pk = Pack(); seul = set(sys.argv[2:]); H, B, T = objets()
    L = {'sv_feuillu0': (lambda: feuillu(0), 8, 1.2), 'sv_feuillu1': (lambda: feuillu(1), 8, 1.2), 'sv_feuillu2': (lambda: feuillu(2), 8, .7), 'sv_portail': (portail, 14, 2), 'sv_mur0': (lambda: mur(0), 8, .5), 'sv_mur1': (lambda: mur(1), 8, .5), 'sv_mur2': (lambda: mur(2), 8, .5), 'sv_mur3': (lambda: mur(3), 8, .5), 'sv_palais': (palais, 14, 2), 'sv_arbre': (arbre_rois, 10, 1), 'sv_monument': (monument, 14, 2.5), 'sv_pantheon': (pantheon, 10, 1.5), 'sv_socle': (socle, 10, 1), 'sv_gueule': (gueule, 18, 3), 'sv_maison0': (lambda: maison(0), 12, 2), 'sv_maison1': (lambda: maison(1), 12, 2), 'sv_maison2': (lambda: maison(2), 12, 2), 'sv_cabane': (cabane, 12, 1.2), 'sv_apatam': (apatam, 10, 1.5), 'sv_trone': (trone, 8, .5), 'sv_pylone': (pylone, 0, 0), 'sv_tribune': (tribune, 12, 3), 'sv_piste': (piste, 0, 0), 'sv_basket': (basket, 0, 0), 'sv_cascade': (cascade, 14, 5), 'sv_bloc0': (lambda: bloc(0), 0, 0), 'sv_bloc1': (lambda: bloc(1), 0, 0), 'sv_bloc2': (lambda: bloc(2), 0, 0), 'sv_hache': (lambda: H, 0, 0), 'sv_feu': (lambda: B, 0, 0), 'sv_tamtam': (lambda: T, 0, 0)}
    for k, (f, ao, d) in L.items():
        if seul and k not in seul: continue
        pk.mesh(k, f(), ao=ao, dist=d or 1, floor=.5, coupe={'sv_portail': .9, 'sv_palais': 1., 'sv_monument': 1., 'sv_maison0': 1.05, 'sv_maison1': 1.05, 'sv_maison2': 1.05, 'sv_tribune': 2.4}.get(k, 0), peint={'sv_feuillu0': ram(4.4), 'sv_feuillu1': ram(5.6), 'sv_feuillu2': ram(.6), 'sv_gueule': robe, 'sv_cascade': paroi, 'sv_bloc0': granite, 'sv_bloc1': granite, 'sv_bloc2': granite}.get(k), **({'sharp': 1.3} if k in ('sv_gueule', 'sv_cascade', 'sv_bloc0', 'sv_bloc1', 'sv_bloc2') else {}))
    if L and (not seul or seul & set(L)): pk.save(sys.argv[1] + '/savalou')
    if not seul or 'gbegamey' in seul: q = Pack(); q.mesh('gbegamey', gbegamey(), ao=12, dist=3, floor=.5, coupe=2.); q.save(sys.argv[1] + '/gbegamey')
if __name__ == '__main__': main()
