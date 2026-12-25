"""Scène de concert de l'esplanade des Amazones et mur peint du port, d'après les photos : portique à ailes et masque doré, totems à cornes, arbre, écrans, enceintes, barrières.
Unités en mètres, façade vers +z. Usage : python tools/build_concert.py <sortie> [noms...]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_calavi import *
LUM = 10                                                   # couleur qui s'allume la nuit
VERT, VERTC, NOIRV, ORA, ORAC, JAU, OR = '#17492f', '#3f9a5c', '#0c241b', '#a8480f', '#d9731c', '#e0a83c', '#c08a35'
NOIR = dict(col='#17181b', rough=.7, metal=.2); ACI = dict(col='#8f9499', rough=.45, metal=.6); ACN = dict(col='#2a2c30', rough=.5, metal=.5)
FACE = np.array([[0, 0, 1.], [0, 1, 0], [-1., 0, 0]])
def B(g, x0, x1, y0, y1, z0, z1, **k): g.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0, **k)
def plat(g, P, z, col, em=LUM, rough=.7): g.add([(x, y, z) for x, y in P], [tuple(range(len(P)))], col=col, rough=rough, em=em)
def plaque(g, P, ep, z, bev=.02, **k): g.prof(P, ep, bev, m=FACE, at=(0, 0, z), **k)
def trait(g, a, b, z, w, col, em=LUM):
    (x0, y0), (x1, y1) = a, b; l = math.hypot(x1 - x0, y1 - y0)
    if l < 1e-3: return
    nx, ny = -(y1 - y0) / l * w / 2, (x1 - x0) / l * w / 2; ux, uy = (x1 - x0) / l * w / 2, (y1 - y0) / l * w / 2
    g.add([(x0 - nx - ux, y0 - ny - uy, z), (x1 - nx + ux, y1 - ny + uy, z), (x1 + nx + ux, y1 + ny + uy, z), (x0 + nx - ux, y0 + ny - uy, z)], [(0, 1, 2, 3)], col=col, em=em)
def ligne(g, P, z, w, col): [trait(g, P[i], P[i + 1], z, w, col) for i in range(len(P) - 1)]
def treil(g, a, b, w=.42, n=None, r=.035, **k):            # poutre de scène en aluminium
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); n = n or max(2, round(l / 1.1)); K = ACI | k
    C = [(u * i + v * j) * w / 2 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for c in C: g.cyl(a + c, b + c, r, n=5, caps=False, **K)
    for i in range(n):
        p, q = a + d * l * i / n, a + d * l * (i + 1) / n
        for j in range(4): g.cyl(p + C[j], q + C[(j + 1) % 4], r * .55, n=3, caps=False, **K)
def circuit(g, x0, y0, x1, y1, z, graine, larg=.12, n=9):   # motif de circuit imprimé : lignes à 45°, pastilles
    r = random.Random(graine); W, H = x1 - x0, y1 - y0
    for k in range(n):
        x, y = x0 + W * r.random(), y0 if r.random() < .5 else y1; s = 1 if y == y0 else -1; P = [(x, y)]
        for _ in range(3):
            y2 = y + s * H * r.uniform(.10, .28); P.append((x, y2)); dx = r.choice([-1, 1]) * min(W * .3, H * .16) * r.uniform(.5, 1); xx = min(x1 - .1, max(x0 + .1, x + dx)); y3 = y2 + s * abs(xx - x)
            if not y0 + .1 < y3 < y1 - .1: break
            P.append((xx, y3)); x, y = xx, y3
        c = r.choice([ORAC, ORA, VERTC, JAU]); ligne(g, P, z + .012 * (k % 3 + 1), larg * r.uniform(.6, 1.3), c); a, b = P[-1]; t = larg * 1.1; plat(g, [(a - t, b - t), (a + t, b - t), (a + t, b + t), (a - t, b + t)], z + .05, JAU)
def panneau(g, x0, x1, y0, y1, z, graine, ep=.35, n=9, fond=VERT, larg=.12):
    B(g, x0, x1, y0, y1, z - ep, z, col=NOIRV, rough=.8); m = .10; plat(g, [(x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), (x0 + m, y1 - m)], z + .006, fond)
    circuit(g, x0 + .15, y0 + .15, x1 - .15, y1 - .15, z + .012, graine, larg, n); ligne(g, [(x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), (x0 + m, y1 - m), (x0 + m, y0 + m)], z + .06, .07, VERTC)
# ------------------------------------------------------------ masque doré et ailes
def masque(g, x, y, z, w, h):                              # visage stylisé : grille déformée
    n, m = 34, 46; G = lambda u, v, a, b, s, t: math.exp(-((u - a) / s) ** 2 - ((v - b) / t) ** 2); P, F = [], []
    for j in range(m + 1):
        v = j / m * 2 - 1; half = (1 - max(0, -v) ** 2.2 * .86) * (1 - max(0, v) ** 3.2 * .55)
        for i in range(n + 1):
            u = i / n * 2 - 1; q = u * half; d = math.sqrt(max(0, 1 - u * u)) * (.62 + .1 * (1 - abs(v))); a = abs(q)
            d += .30 * G(a, v, 0, -.06, .13, .24) + .15 * G(a, v, .13, -.17, .09, .08) + .16 * G(a, v, 0, .16, .10, .30)    # nez, narines, arête
            d -= .20 * G(a, v, .40, .12, .20, .11); d += .15 * G(a, v, .39, .11, .15, .055) + .13 * G(a, v, .36, .30, .28, .06)   # orbites, paupières closes, sourcils
            d += .17 * G(a, v, 0, -.42, .24, .050) + .19 * G(a, v, 0, -.54, .20, .055) - .10 * G(a, v, 0, -.48, .30, .02)          # lèvres
            d += .08 * G(a, v, .46, -.18, .16, .16) + .12 * G(a, v, 0, -.80, .16, .10)
            P.append((x + q * w / 2, y + v * h / 2, z + d * w * .42))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    g.add(P, F, col=OR, rough=.30, metal=.55, em=0)
    f = lambda u, v: P[min(m, max(0, round((v + 1) / 2 * m))) * (n + 1) + min(n, max(0, round((u + 1) / 2 * n)))]
    for k in (-1, 0, 1): a, b = f(k * .16, .56), f(k * .16, .84); g.cyl(a, b, .05, .03, n=6, col=JAU, rough=.3, metal=.4, em=LUM)
    for s in (1, -1): g.cyl((x + s * w * .49, y + h * .06, z + .1), (x + s * w * .49, y - h * .16, z + .1), .10, .05, n=8, col=OR, rough=.3, metal=.5)
def aile(g, s, x, y, z):                                   # plumes en feuilles, vert clair veiné, bordées de lumière
    for k, (a, L, w) in enumerate(((8, 9.2, 1.9), (17, 8.6, 1.9), (27, 7.6, 1.8), (38, 6.2, 1.7), (50, 4.6, 1.5))):
        a = math.radians(a); c, q = math.cos(a), math.sin(a); R = lambda t, o: (x + s * (c * t - q * o), y + q * t + c * o); zz = z + .16 * k
        P = [R(0, -.35), R(L * .55, -w * .5), R(L * .86, -w * .34), R(L, w * .28), R(L * .70, w * .52), R(L * .18, w * .42)]; P = P if s > 0 else P[::-1]
        plaque(g, P, .14, zz, .03, col=VERT, rough=.6, em=LUM); C = [R(.2, 0), R(L * .9, 0)]; trait(g, *C, zz + .085, .09, VERTC)
        for i in range(5): t = L * (.18 + i * .14); trait(g, R(t, 0), R(t + .75, w * .40), zz + .082, .05, VERTC); trait(g, R(t, 0), R(t + .75, -w * .36), zz + .082, .05, VERTC)
        Q = [R(L * .55, -w * .5), R(L * .86, -w * .34), R(L, w * .28), R(L * .70, w * .52), R(L * .18, w * .42)]; ligne(g, Q, zz + .09, .075, ORAC if k % 2 else JAU)
# ------------------------------------------------------------ scène principale
W, D, Y = 24., 11., 1.55
def scene():
    g = Geo(); r = random.Random(4); B(g, -W / 2, W / 2, Y - .16, Y, -D, 0, **NOIR); [B(g, x - .06, x + .06, 0, Y - .16, z - .06, z + .06, **ACN) for x in np.linspace(-W / 2 + .3, W / 2 - .3, 13) for z in (-D + .2, -D / 2)]
    B(g, -W / 2, W / 2, 0, Y - .16, -D, -D + .08, **NOIR); [B(g, s * W / 2 - .05, s * W / 2 + .05, 0, Y - .16, -D, 0, **NOIR) for s in (1, -1)]
    # avancée dans le public, bordée de violet
    B(g, -1.9, 1.9, Y - .14, Y, 0, 9.5, **NOIR); B(g, -3.6, 3.6, Y - .14, Y, 9.5, 13, **NOIR); B(g, -1.8, 1.8, 0, Y - .14, 0, 9.5, **NOIR); B(g, -3.5, 3.5, 0, Y - .14, 9.6, 12.9, **NOIR)
    def bande(a, b, n, k=2):                                # panneaux lumineux du bord de scène
        a, b = np.array(a), np.array(b); u = (b - a) / n; o = np.array([u[2], 0, -u[0]]); o = o / np.linalg.norm(o) * -.03
        for i in range(n):
            p, q = a + u * (i + .04), a + u * (i + .96); c = ('#5a1fb0', '#8a2bd6', '#3a2bc8')[(i + k) % 3]; g.add([p + o + [0, .16, 0], q + o + [0, .16, 0], q + o + [0, 1.32, 0], p + o + [0, 1.32, 0]], [(0, 1, 2, 3)], col=c, rough=.4, em=LUM)
            g.add([p + o * 1.4 + [0, .70, 0], q + o * 1.4 + [0, .70, 0], q + o * 1.4 + [0, .78, 0], p + o * 1.4 + [0, .78, 0]], [(0, 1, 2, 3)], col='#e07ae0', rough=.4, em=LUM)
    bande((-W / 2, 0, 0), (-1.9, 0, 0), 7); bande((1.9, 0, 0), (W / 2, 0, 0), 7); bande((-3.5, 0, 12.92), (3.5, 0, 12.92), 5); bande((-1.82, 0, .1), (-1.82, 0, 9.5), 6); bande((1.82, 0, 9.5), (1.82, 0, .1), 6); bande((-3.52, 0, 9.6), (-3.52, 0, 12.9), 2); bande((3.52, 0, 12.9), (3.52, 0, 9.6), 2)
    # portique : montants, grande poutre peinte, ailes, masque
    for s in (1, -1):
        panneau(g, *sorted((s * 11.2, s * 14.2)), 0, 9.4, .5, 11 + s, .8, 12, larg=.16); plaque(g, [(s * x, y) for x, y in ((14.2, 9.2), (17.6, 11.2), (17.6, 12.4), (0, 12.0), (0, 9.8), (10.4, 9.8), (11.2, 9.2))][::s], .5, .55, .04, col=NOIRV, rough=.7)
        plat(g, [(s * x, y) for x, y in ((14.0, 9.5), (17.4, 11.3), (17.4, 12.2), (.2, 11.85), (.2, 10.0), (10.6, 10.0), (11.4, 9.5))][::s], .84, VERT)
        for k in range(5): a = 1.6 + k * 3.; ligne(g, [(s * a, 10.15), (s * (a + 1.4), 10.15), (s * (a + 2.6), 11.2), (s * (a + 3.4), 11.2)], .87, .30, ORAC if k % 2 else ORA); ligne(g, [(s * a, 10.6), (s * (a + 1.1), 10.6), (s * (a + 2.2), 11.6), (s * (a + 3.2), 11.6)], .875, .10, JAU)
        ligne(g, [(s * .3, 9.92), (s * 10.6, 9.92), (s * 11.4, 9.35), (s * 14.1, 9.35), (s * 17.5, 11.2)], .88, .10, VERTC); aile(g, s, s * .9, 10.0, 1.1)
        # tour d'échafaudage et enceintes suspendues
        for x in (14.6, 17.2):
            for z in (-3.4, -.6): g.cyl((s * x, 0, z), (s * x, 11, z), .045, n=6, caps=False, **ACI)
        for y in np.arange(.4, 11, 1.35):
            for z in (-3.4, -.6): g.cyl((s * 14.6, y, z), (s * 17.2, y, z), .03, n=4, caps=False, **ACI); g.cyl((s * 14.6, y, z), (s * 17.2, min(11, y + 1.35), z), .022, n=3, caps=False, **ACI)
            for x in (14.6, 17.2): g.cyl((s * x, y, -3.4), (s * x, y, -.6), .03, n=4, caps=False, **ACI)
        for k in range(9): q = Geo().box((0, 0, 0), (1.5, .42, .7), .03, col='#101114', rough=.8); q.box((0, 0, .36), (1.36, .34, .02), 0, col='#26282c', rough=.6, metal=.3); g.join(q, rx(.05 * k), (s * 9.9, 9.1 - k * .45, .9 - k * k * .012))
        g.cyl((s * 9.9, 9.3, .8), (s * 9.9, 10.2, .8), .03, n=5, **ACN)
        for k in range(3): B(g, s * 5.4 + k * 1.25 - 1.8, s * 5.4 + k * 1.25 - .66, 0, 1.05, .25, 1.15, col='#121316', rough=.85); B(g, s * 5.4 + k * 1.25 - 1.7, s * 5.4 + k * 1.25 - .76, .1, .95, 1.15, 1.17, col='#2a2c30', rough=.6, metal=.4)
        for k in range(8): B(g, *sorted((s * (W / 2), s * (W / 2 + 1.3))), 0, Y - k * .2, -5 + k * .3, -4.7 + k * .3, **ACN)
    masque(g, 0, 10.75, 1.75, 3.3, 4.9)
    # toit : poutres et rangées de projecteurs
    for z in (-1.2, -5.2, -9.6): treil(g, (-13.4, 9.2, z), (13.4, 9.2, z), .5, 26)
    for x in (-13.4, 13.4): treil(g, (x, 9.2, -9.6), (x, 9.2, -1.2), .5, 8); treil(g, (x, 0, -9.6), (x, 9.2, -9.6), .5, 9); treil(g, (x * .985, 0, -1.2), (x * .985, 9.2, -1.2), .5, 9)
    B(g, -13.6, 13.6, 9.5, 9.56, -9.8, -.2, **NOIR)
    for z in (-1.0, -5.0):
        for i, x in enumerate(np.linspace(-11, 11, 12)): g.cyl((x, 8.9, z), (x, 8.55, z), .09, n=6, **ACN); q = Geo().cyl((0, 0, -.22), (0, 0, .22), .17, .20, n=10, col='#1b1c20', rough=.5, metal=.3); q.add([(.17 * math.cos(t), .17 * math.sin(t), .225) for t in np.linspace(0, 2 * pi, 9)[:-1]], [tuple(range(8))], col=('#c060ff', '#40a0ff', '#ff5040', '#50ff80')[i % 4], em=LUM); g.join(q, rx(.85), (x, 8.4, z))
    # musique : batterie sur son estrade, retours, claviers, pupitre du DJ, pieds de micro
    B(g, -2.2, 2.2, Y, Y + .5, -8.6, -5.2, **NOIR); d = Geo()
    def fut(x, y, z, a, h, rot=None, c='#8a1a1a'): q = Geo().lathe([(0, .02), (0, a), (h, a), (h, .02)], 16, 'y', col=c, rough=.3, metal=.1); q.lathe([(h, a + .015), (h + .02, a + .015), (h + .02, .01)], 16, 'y', col='#e8e4da', rough=.5); d.join(q, rot, (x, y, z))
    fut(0, .29, .45, .29, .42, rx(pi / 2)); fut(-.30, .62, .30, .16, .2, rx(.35)); fut(.12, .62, .32, .17, .2, rx(.35)); fut(.62, .20, -.05, .2, .42); fut(-.55, .48, -.05, .18, .14, None, '#c9ccd0')
    for x, y, z, a in ((-.85, .92, .1, .20), (-.62, 1.2, .45, .24), (.72, 1.18, .42, .27)): d.cyl((x, 0, z), (x, y, z), .012, n=4, **ACI); d.lathe([(y, .01), (y + .02, a * .3), (y - .01, a)], 14, 'y', at=(x, 0, z), col='#c9a040', rough=.25, metal=.8)
    d.cyl((0, 0, -.45), (0, .5, -.45), .03, n=5, **ACI); d.lathe([(.5, .01), (.5, .17), (.56, .17), (.56, .01)], 10, 'y', at=(0, 0, -.45), **NOIR); g.join(d, None, (0, Y + .5, -7.0))
    for x in (-6.4, 6.4): B(g, x - .8, x + .8, Y + .84, Y + .94, -5.6, -5.15, **NOIR); B(g, x - .74, x + .74, Y + .94, Y + .955, -5.3, -5.17, col='#ece8de', rough=.4); [g.cyl((x - s * .6, Y, -5.4 + e * .3), (x + s * .5, Y + .84, -5.4), .02, n=4, **ACN) for s in (1, -1) for e in (1, -1)]
    for x in (-8, -4.6, 4.6, 8): q = Geo().prof([(0, 0), (.62, 0), (.52, .40), (.10, .34)], .7, .02, col='#121316', rough=.85); g.join(q, ry(-pi / 2), (x, Y, -.95))
    for x, z in ((-6.0, -2.4), (6.2, -2.6)): g.lathe([(Y, .17), (Y + .03, .15), (Y + .04, .01)], 12, 'y', at=(x, 0, z), **NOIR); g.cyl((x, Y, z), (x, Y + 1.5, z), .012, n=5, **ACI); g.cyl((x, Y + 1.5, z), (x, Y + 1.58, z + .14), .025, n=6, **NOIR)
    return g
# ------------------------------------------------------------ côtés : totem à cornes, écran, arbre, statue peinte
def totem(g, x):
    panneau(g, x - 1.7, x + 1.7, 0, 9.4, .3, 31, .9, 8, larg=.15); z = .42
    for w, h, c in ((1.0, 5.2, ORA), (.72, 4.6, JAU), (.46, 4.0, ORAC)): plat(g, [(x + w * .5 * math.sin(t), 1.0 + h * .5 - h * .5 * math.cos(t)) for t in np.linspace(0, 2 * pi, 21)[:-1]], z, c); z += .015
    g.lathe([(0, .02), (.05, .34), (.9, .20), (1.2, .26), (1.5, .24), (1.75, .02)], 12, 'y', at=(x, 1.6, .62), col=OR, rough=.35, metal=.5)
    A = [(x + 2.35 * math.cos(t), 11.5 + 2.1 * math.sin(t)) for t in np.linspace(pi * .98, 2.02 * pi, 25)]; I = [(x + 1.72 * math.cos(t), 11.9 + 1.55 * math.sin(t)) for t in np.linspace(2.0 * pi, pi, 25)]
    plaque(g, A + I, .8, -.1, .04, col=ORA, rough=.5, em=LUM); [g.lathe([(0, .02), (.05, .30), (.2, .32), (.32, .02)], 12, 'y', at=(x + s * 2.05, 11.45, -.1), col=ORAC, rough=.5, em=LUM) for s in (1, -1)]
def arbre(g, x, y, z):                                     # arbre en éventails superposés
    for dx in (-.5, 0, .5): g.tube([(x + dx * .4, y - 4, z), (x + dx * .6, y - 1, z), (x + dx * 1.3, y + 2.2, z), (x + dx * 2.2, y + 4.4, z)], .16, 6, col=ORA, rough=.6, em=LUM)
    for cx, cy, r in ((-3.0, .3, 2.0), (-1.9, 1.7, 2.1), (-2.6, 3.0, 1.7), (.5, 5.0, 2.5), (2.4, 2.6, 1.7), (.1, 3.2, 1.9)):
        n = 12; T = np.linspace(0, 2 * pi, n + 1)[:-1]; P = [(x + cx, y + cy - .55, z)] + [(x + cx + r * math.cos(t), y + cy + .10 * math.cos(t * 3), z + r * .55 * math.sin(t)) for t in T]
        for i in range(n): a, b = 1 + i, 1 + (i + 1) % n; g.add([P[0], P[a], P[b]], [(0, 1, 2), (0, 2, 1)], col=(ORA, '#8a5a1c')[i % 2], rough=.6, em=LUM); g.cyl(P[0], P[a], .035, n=3, caps=False, col=JAU, em=LUM); g.cyl(P[a], P[b], .05, n=4, caps=False, col=ORAC, em=LUM)
        g.cyl((x + cx, y + cy - .5, z), (x + cx * .3, y + cy - 2.2, z), .08, n=5, caps=False, col=ORA, em=LUM)
EC = (-1.2, 8.8, 2.3, 6.9)                                  # écran latéral : x0, x1, y0, y1
def cote(avec=1):
    g = Geo(); totem(g, -5.2); x0, x1, y0, y1 = EC; panneau(g, -3.1, x0, 0, 7.6, .2, 41, .4, 7); panneau(g, x1, 10.4, 0, 7.6, .2, 42, .4, 6); panneau(g, x0, x1, 0, y0, .2, 43, .4, 12); panneau(g, x0, x1, y1, 7.6, .2, 44, .4, 7, larg=.07); B(g, x0, x1, y0, y1, -.25, -.05, **NOIR)
    ligne(g, [(-3, .8), (1.2, .8), (3.2, 2.1), (6.4, 2.1), (8.4, .7), (10.3, .7)], .30, .26, ORAC)
    if avec: ligne(g, [(4.4, 7.7), (6.0, 7.7), (7.6, 9.3), (9.2, 9.3), (10.4, 10.4)], .1, .5, ORA); arbre(g, 3.6, 8.4, -.8)
    if avec: panneau(g, 10.6, 15.2, 0, 11.2, .1, 51, .4, 5, '#3c5a24'); plat(g, [(12.4, .2), (15.0, .2), (15.0, 11), (13.4, 11)], .125, ORA); circuit(g, 13.4, .5, 14.9, 10.8, .13, 52, .08, 5)
    for x in np.arange(-3, 10.5, 2.2): g.cyl((x, 0, -2.4), (x, 7.4, -.4), .04, n=4, caps=False, **ACI); g.cyl((x, 0, -.4), (x, 7.6, -.4), .04, n=4, caps=False, **ACI)
    return g
def barriere():
    g = Geo(); K = ACI; P = [(-1.12, .14, 0), (-1.12, 1.06, 0), (1.12, 1.06, 0), (1.12, .14, 0)]; g.tube(P, .021, 5, closed=True, **K); [g.cyl((x, .14, 0), (x, 1.06, 0), .009, n=3, caps=False, **K) for x in np.linspace(-1, 1, 15)[1:-1]]
    for s in (1, -1): g.cyl((s * .85, .14, 0), (s * .85, .02, .32), .017, n=4, **K); g.cyl((s * .85, .14, 0), (s * .85, .02, -.32), .017, n=4, **K)
    return g
def regie():                                               # tente de la régie
    g = Geo(); B(g, -2.4, 2.4, 0, .3, -2, 2, **NOIR); [g.cyl((x, .3, z), (x, 3.0, z), .04, n=6, **ACI) for x in (-2.3, 2.3) for z in (-1.9, 1.9)]
    for a, b in (((-2.5, -2.1), (2.5, -2.1)), ((2.5, -2.1), (2.5, 2.1)), ((2.5, 2.1), (-2.5, 2.1)), ((-2.5, 2.1), (-2.5, -2.1))): g.add([(a[0], 2.9, a[1]), (b[0], 2.9, b[1]), (0, 4.2, 0)], [(0, 1, 2), (0, 2, 1)], col='#1d1f24', rough=.9); g.add([(a[0], 2.6, a[1]), (b[0], 2.6, b[1]), (b[0], 2.9, b[1]), (a[0], 2.9, a[1])], [(0, 1, 2, 3), (3, 2, 1, 0)], col='#24262c', rough=.9)
    B(g, -1.9, 1.9, .3, 1.15, 1.0, 1.6, **NOIR); q = Geo().box((0, 0, 0), (3.4, .1, .8), .02, col='#26282d', rough=.5); [q.box((-1.6 + i * .16, .055, -.3 + j * .14), (.05, .02, .05), 0, col=('#ff6040', '#50ff80', '#40a0ff', '#ffd040')[(i + j) % 4], em=LUM) for i in range(21) for j in range(4)]; g.join(q, rx(-.18), (0, 1.22, 1.15)); [B(g, x - .4, x + .4, 1.35, 1.85, 1.5, 1.54, col='#3a6ad0', em=LUM, rough=.3) for x in (-1.1, 0, 1.1)]; return g
# ------------------------------------------------------------ mur peint du port
MUR = dict(col='#efe8da', rough=.95, em=PLATRE)
def mur():                                                 # élément de 6 m : dos enduit, chaperon clair, soubassement
    g = Geo(); B(g, -3, 3, 0, 4.24, -.14, .14, **MUR); g.box((0, 4.31, 0), (6, .15, .46), .02, col='#cfc8ba', rough=.9, em=BETON); B(g, -3, 3, 0, .10, .14, .20, col='#8b857a', rough=.95); return g
def pile(): g = Geo(); g.box((0, 2.14, 0), (.5, 4.28, .52), .02, **MUR); g.box((0, 4.40, 0), (.64, .20, .66), .03, col='#cfc8ba', rough=.9, em=BETON); return g
def carre(): g = Geo(); B(g, -2.56, 2.56, 4.0, 6.72, -.16, .15, **MUR); g.box((0, 6.78, 0), (5.3, .14, .5), .02, col='#cfc8ba', rough=.9); [B(g, x - .15, x + .15, 0, 6.6, -.4, -.14, **MUR) for x in (-2.2, 2.2)]; return g
def portail():                                             # entrée du port : deux piles, grille coulissante ouverte, guérite, barrière levante
    g = Geo()
    for s in (1, -1): g.box((s * 5.4, 2.7, 0), (1.1, 5.4, 1.1), .03, **MUR); g.box((s * 5.4, 5.5, 0), (1.35, .22, 1.35), .03, col='#cfc8ba', rough=.9)
    B(g, -5.9, 5.9, 5.6, 7.0, -.35, .35, col='#1d4d7a', rough=.6); [B(g, -5.8, 5.8, y, y + .06, .35, .38, col='#e8e4da') for y in (5.7, 6.84)]
    for x in np.arange(-10.6, -5.2, .22): g.cyl((x, .15, -.8), (x, 2.6, -.8), .018, n=4, caps=False, col='#2a4a6a', rough=.5, metal=.4)
    for y in (.15, 1.4, 2.6): B(g, -10.7, -5.0, y - .03, y + .03, -.83, -.77, col='#2a4a6a', rough=.5, metal=.4)
    B(g, 6.6, 9.0, 0, 2.7, -4.4, -2.0, **MUR); B(g, 6.4, 9.2, 2.7, 2.85, -4.7, -1.6, col='#8f8a80', rough=.9); B(g, 6.9, 8.7, 1.1, 2.1, -2.0, -1.97, col='#1c2a33', rough=.15, metal=.2); B(g, 6.57, 6.6, 1.1, 2.1, -4.0, -2.4, col='#1c2a33', rough=.15, metal=.2)
    B(g, 4.3, 4.6, 0, 1.05, -2.3, -2.0, col='#d8a01c', rough=.5); q = Geo(); [B(q, .5 * i, .5 * i + .5, -.05, .05, -.03, .03, col='#c0281c' if i % 2 else '#ece8de', rough=.5) for i in range(14)]; g.join(q, rz(pi - 1.15), (4.45, 1.0, -1.95)); return g
def grue():                                                # grue mobile blanche à flèche en treillis (photo 8)
    g = Geo(); K = dict(col='#e6e7e4', rough=.5, metal=.2)
    B(g, -3.4, 3.4, .9, 2.3, -5.2, 5.2, col='#d8d9d5', rough=.6); [g.cyl((s * 3.5, .85, z), (s * 2.6, .85, z), .85, n=14, col='#1c1d1f', rough=.95) for s in (1, -1) for z in np.linspace(-4.2, 4.2, 5)]
    for s in (1, -1):
        for z in (-5.6, 5.6): B(g, s * 5.4 - .4, s * 5.4 + .4, 0, 1.0, z - .4, z + .4, **K); B(g, min(0, s * 5.4), max(0, s * 5.4), 1.0, 1.7, z - .35, z + .35, **K)
    g.lathe([(2.3, 2.2), (3.2, 2.2), (3.2, .02)], 20, 'y', **K); B(g, -2.6, 2.6, 3.2, 6.4, -6.2, 1.6, col='#e9eae6', rough=.6); B(g, -2.61, 2.61, 4.0, 4.7, -6.0, 1.4, col='#2a6aa0', rough=.6); B(g, -1.4, 1.4, 6.4, 16, -1.6, 1.0, **K); B(g, 1.5, 3.4, 12.6, 15.0, -.6, 2.0, col='#24485e', rough=.2, metal=.3)
    treil(g, (0, 7.5, 1.4), (0, 38, 24), 1.7, 18, .13, col='#eceded'); treil(g, (0, 16, -.6), (0, 22, -2.2), 1.2, 4, .10, col='#eceded'); [g.cyl((x, 22, -2.2), (x, 38, 24), .05, n=4, caps=False, col='#4a4c50') for x in (-.4, .4)]; [g.cyl((x, 38, 24), (x, 12, 24), .04, n=3, caps=False, col='#4a4c50') for x in (-.3, .3)]; B(g, -.5, .5, 10.8, 12, 23.5, 24.5, col='#d8a01c'); return g
def boite():                                               # conteneur léger, pour les piles du port : bandes claires et sombres au lieu de vraies nervures
    g = Geo(); K = dict(rough=.7, metal=.1, tint=1); w, h, l = 1.17, 2.44, 2.95; n = 22
    for s in (1, -1):
        for i in range(n): a, b = -l + 2 * l * i / n, -l + 2 * l * (i + 1) / n; P = [(s * w, .12, a), (s * w, .12, b), (s * w, h - .1, b), (s * w, h - .1, a)]; g.add(P if s < 0 else P[::-1], [(0, 1, 2, 3)], col=('#ffffff', '#b4b4b4')[i % 2], **K)
        for i in range(8): a, b = -w + 2 * w * i / 8, -w + 2 * w * (i + 1) / 8; P = [(a, .12, s * l), (b, .12, s * l), (b, h - .1, s * l), (a, h - .1, s * l)]; g.add(P if s > 0 else P[::-1], [(0, 1, 2, 3)], col=('#f0f0f0', '#b8b8b8')[i % 2], **K)
        for y in (0, h - .12): B(g, s * w - .05, s * w + .05, y, y + .12, -l, l, col='#9a9a9a', **K)
    g.add([(-w, h, -l), (-w, h, l), (w, h, l), (w, h, -l)], [(0, 1, 2, 3)], col='#dcdcdc', **K); return g
# ------------------------------------------------------------ accessoires
def micro(): g = Geo(); g.cyl((0, 0, 0), (0, .17, 0), .013, .018, n=8, **NOIR); g.lathe([(.17, .02), (.19, .030), (.22, .030), (.245, .016), (.25, .001)], 10, 'y', col='#a9adb2', rough=.35, metal=.8); return g
def tel(): g = Geo(); g.box((0, 0, 0), (.078, .158, .010), .002, col='#141518', rough=.3); plat(g, [(-.034, -.072), (.034, -.072), (.034, .072), (-.034, .072)], .0056, '#5a78b8'); return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'co_scene': (scene, 0, 1, .7), 'co_cote': (cote, 0, 1, .7), 'co_cote2': (lambda: cote(0), 0, 1, .7), 'co_barriere': (barriere, 0, 1, .7), 'co_regie': (regie, 12, 1.5, .5), 'co_mur': (mur, 14, 1., .82), 'co_pile': (pile, 14, 1., .82), 'co_carre': (carre, 10, 1., .85), 'co_portail': (portail, 14, 1.5, .8), 'co_grue': (grue, 0, 1, .6), 'co_boite': (boite, 0, 1, .85), 'co_micro': (micro, 0, 1, .7), 'co_tel': (tel, 0, 1, .7)}
    for k, (f, ao, d, fl) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d, floor=fl)
    pk.save(SORTIE + '/concert')
