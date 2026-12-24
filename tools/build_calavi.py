"""Échangeur de Godomey et université d'Abomey-Calavi : portail, monument, facultés, résidence, école Le Faucon, cantine, mobilier de l'échangeur, ânes.
Unités en mètres, façade vers +z. Codes de lumière 20 à 31 : matière photographiée (voir tools/build_photo.py).
Usage : python tools/build_calavi.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_portonovo import *
from build_savalou import ell, feuillu, ram
import build_portonovo as bp
MARBRE, VERRE, ALU = '#d8cdb8', '#18242c', '#8b9194'

# ------------------------------------------------------------ petites pièces communes
def vitre(g, x, y, z, w, h, n=2, cadre=ALU, verre=VERRE, ep=.05, m=None, ry_=0):
    """Fenêtre coulissante : cadre, vitres sombres, appui. (x, y) = centre."""
    q = Geo(); q.box((0, 0, .01), (w, h, .02), 0, col=verre, rough=.12, metal=.1, em=5)
    for s in (1, -1): q.box((0, s * (h / 2 - .03), ep / 2 + .01), (w, .06, ep), 0, col=cadre, rough=.5, metal=.3); q.box((s * (w / 2 - .03), 0, ep / 2 + .01), (.06, h, ep), 0, col=cadre, rough=.5, metal=.3)
    for i in range(1, n): q.box((-w / 2 + w * i / n, 0, ep / 2 + .01), (.05, h, ep), 0, col=cadre, rough=.5, metal=.3)
    g.join(q, m=ry(ry_), at=(x, y, z))
def persienne(g, x, y, z, w, h, col='#8a4a2a', n=None):
    g.box((x, y, z + .02), (w, h, .04), 0, col='#2c1a12', rough=.8); n = n or int(h / .11)
    for i in range(n): g.box((x, y - h / 2 + (i + .5) * h / n, z + .06), (w - .06, h / n * .55, .05), 0, col=teinte(col, .08), rough=.7, em=BOIS + 20)
    for s in (1, -1): g.box((x + s * w / 2, y, z + .05), (.07, h + .06, .1), .01, col=col, rough=.7); g.box((x, y + s * h / 2, z + .05), (w + .1, .07, .1), .01, col=col, rough=.7)
def clim(g, x, y, z, r=0):
    q = Geo(); q.box((0, 0, .17), (.82, .56, .30), .02, col='#dcdad2', rough=.5); q.cyl((-.12, 0, .32), (-.12, 0, .335), .21, n=14, col='#33363a', rough=.6); q.cyl((-.12, 0, .335), (-.12, 0, .345), .06, n=8, col='#c9c8c2'); [q.box((s * .3, -.30, .17), (.04, .05, .36), 0, col='#777a7c') for s in (1, -1)]; g.join(q, m=ry(r), at=(x, y, z))
def rampe(g, x0, x1, y, z, h=.95, n=None, col='#5c6166', pas=.28, r=.016):
    """Garde-corps à barreaux le long de x."""
    for q, e in ((h, .028), (.12, .02)): g.cyl((x0, y + q, z), (x1, y + q, z), e, n=5, col=col, rough=.5, metal=.5)
    for i in range(int((x1 - x0) / pas) + 1): g.cyl((x0 + i * pas, y + .12, z), (x0 + i * pas, y + h, z), r, n=4, caps=False, col=col, rough=.5, metal=.5)
def porte(g, x, y, z, w=1.0, h=2.15, col='#6b3d22'):
    g.box((x, y + h / 2, z + .02), (w + .14, h + .08, .08), .01, col='#c9bca4', rough=.8); g.box((x, y + h / 2, z + .05), (w, h, .06), .01, col=col, rough=.6, em=BOIS)
    [g.box((x + s * w * .24, y + h * q, z + .085), (w * .36, h * .36, .02), .008, col=hexc(col) * .85, rough=.6) for s in (1, -1) for q in (.27, .72)]; g.box((x + w * .4, y + 1.02, z + .10), (.03, .12, .04), 0, col='#b9b4a6', metal=.7, rough=.3)
def trou(g, x0, x1, y0, y1, P, z, ep, **k):
    """Panneau rectangulaire percé d'une forme P (contour convexe, sens direct) ; l'épaisseur du bord est visible."""
    n = len(P); cx, cy = np.mean(P, 0); B = []
    for x, y in P:
        dx, dy = x - cx, y - cy; t = min(((x1 if dx > 0 else x0) - cx) / dx if abs(dx) > 1e-6 else 9e9, ((y1 if dy > 0 else y0) - cy) / dy if abs(dy) > 1e-6 else 9e9); B.append((cx + dx * t, cy + dy * t))
    V = [(x, y, z) for x, y in P] + [(x, y, z) for x, y in B] + [(x, y, z - ep) for x, y in P]; F = []
    for i in range(n): j = (i + 1) % n; F += [(i, n + i, n + j, j), (i, j, 2 * n + j, 2 * n + i)]
    g.add(V, F, **k)
    for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):   # coins
        a = math.atan2(q[1] - cy, q[0] - cx)
        for i in range(n):
            j = (i + 1) % n; b, c = B[i], B[j]
            if abs(b[0] - c[0]) > 1e-4 and abs(b[1] - c[1]) > 1e-4 and min(abs(b[0] - q[0]) + abs(c[1] - q[1]), abs(c[0] - q[0]) + abs(b[1] - q[1])) < 1e-3: g.add([(*b, z), (*q, z), (*c, z)], [(0, 1, 2)], **k)
def arche(x, y0, y1, w, n=9):   # contour d'une ouverture à plein cintre surbaissé, sens direct
    h = min(w * .32, (y1 - y0) * .5); return [(x - w / 2, y0), (x + w / 2, y0)] + [(x + w / 2 * math.cos(a), y1 - h + h * math.sin(a)) for a in np.linspace(0, pi, n)]
def marches(g, x, z0, w, y1, n, prof=.32, y0=0, **k):   # monte vers -z
    h = (y1 - y0) / n
    for i in range(n): g.box((x, y0 + (i + 1) * h / 2, z0 - (i + .5) * prof), (w, (i + 1) * h, prof), 0, **k)
def salete(g, x0, x1, y0, y1, z, n, cols=('#6b5a48', '#5d5146', '#7d6a55')): eclats(g, x0, x1, y0, y1, z, n, cols)

# ------------------------------------------------------------ université : portail d'entrée
SAUMON, SAUMON2 = '#f0a184', '#d98a6c'
def pylone(g, x):
    """Deux jambes reliées par des arcs, sur un socle, sous une grosse tête carrée."""
    K = dict(col=SAUMON, rough=.88, em=PLATRE); g.box((x, .5, 0), (2.7, 1.0, 1.35), .03, **K); g.box((x, 1.04, 0), (2.85, .1, 1.5), .02, col=SAUMON2, rough=.88)
    for s in (1, -1): g.box((x + s * .96, 3.55, 0), (.72, 5.1, 1.15), .03, **K)
    for z in (.575, -.575):
        for a, b in ((1.55, 3.05), (3.55, 5.55)): cadre(g, arc(x, a - .14, 1.42, b - a + .24), arc(x, a, 1.18, b - a), z * 1 - .04 if z > 0 else z - .04, z + .06, col=SAUMON2, rough=.88)
    g.box((x, 3.3, 0), (1.3, .5, 1.0), .02, **K); g.box((x, 6.0, 0), (2.7, .5, 1.2), .03, **K); g.box((x, 6.85, 0), (3.15, 1.2, 1.7), .04, **K); g.box((x, 7.5, 0), (3.3, .14, 1.85), .03, col=SAUMON2, rough=.88)
    salete(g, x - 1.3, x + 1.3, 0, .8, .68, 14)
def vantail(g, x, sg, W=2.9, tour=0):
    """Battant de tôle et barreaux, ouvert vers l'intérieur."""
    q = Geo(); C = dict(col='#a5322a', rough=.55, metal=.25)
    q.box((W / 2, .95, 0), (W, 1.5, .03), 0, **C); [q.box((W / 2, y, 0), (W, .07, .06), .005, **C) for y in (.2, 1.72, 2.5, 3.1)]; [q.box((a, 1.65, 0), (.07, 2.95, .07), .005, **C) for a in (.04, W / 2, W - .04)]
    [q.cyl((i * .19 + .12, 1.72, 0), (i * .19 + .12, 3.25, 0), .014, n=4, caps=False, **C) for i in range(int(W / .19) - 1)]; [q.box((W / 2 + s * W / 4, .95, .02), (W / 2 - .3, 1.1, .03), .01, col='#93281f', rough=.55, metal=.25) for s in (1, -1)]; g.join(q, m=ry(tour), at=(x, 0, 0))
def portail():
    g = Geo()
    for s in (1, -1):
        pylone(g, s * 4.7)
        for x in (6.45, 13.2): g.box((s * x, 1.75, 0), (.55, 3.5, .7), .03, col=SAUMON if x > 7 else '#a5322a', rough=.88, em=PLATRE); g.box((s * x, 3.56, 0), (.75, .16, .9), .02, col=SAUMON2, rough=.88)
        vantail(g, s * 6.75, s, 2.9, pi / 2 - s * .14); vantail(g, s * 12.9, s, 2.9, pi / 2 + s * .10)
    # enseigne : caisson blanc cerclé de gris, posé sur les deux pylônes
    g.box((0, 8.35, 0), (15.4, 1.9, 1.0), .04, col='#d9d6cc', rough=.6); g.box((0, 7.38, 0), (15.6, .1, 1.2), .02, col='#7b5a48', rough=.8); g.box((0, 9.34, 0), (15.6, .1, 1.2), .02, col='#c9c4b6', rough=.7)
    # guérite arrondie : crème en haut, brun en bas, casquette épaisse
    def mur(y0, y1, k, z0=1.2): return [((3.0 * k) * math.cos(a), z0 + 2.2 * k * math.sin(a)) for a in np.linspace(0, pi, 17)] + [(-3.0 * k, -2.6 * k), (3.0 * k, -2.6 * k)]
    def anneau(k, y0, y1, **q):
        P = mur(0, 0, k); n = len(P); g.add([(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [tuple(range(n, 2 * n))[::-1], tuple(range(n))], **q)
    anneau(1.0, 0, 1.5, col='#7a4322', rough=.9, em=ECAILLE); anneau(1.0, 1.5, 3.0, col='#ecdcae', rough=.9, em=PLATRE); anneau(1.17, 3.0, 3.75, col='#d9a47a', rough=.88, em=PLATRE); anneau(1.10, 3.75, 3.86, col='#8a7a6a', rough=.95, em=MOUSSE)
    for a in (.95, pi - .95): q = Geo(); persienne(q, 0, 1.95, 0, 1.5, 1.35, '#7d3a1f'); g.join(q, m=ry(pi / 2 - a), at=(3.02 * math.cos(a), 0, 1.2 + 2.24 * math.sin(a)))
    for s in (1, -1): q = Geo(); persienne(q, 0, 1.95, 0, 1.3, 1.3, '#7d3a1f'); g.join(q, m=ry(s * pi / 2), at=(s * 3.0, 0, 0))
    g.box((0, 2.2, 3.42), (.62, 1.0, .05), .01, col='#17181b', rough=.4); g.box((0, 2.42, 3.45), (.4, .16, .01), 0, col='#c93a2a'); [g.box((0, 2.22 - i * .11, 3.45), (.46, .03, .01), 0, col='#d9d6cc') for i in range(5)]
    porte(g, 0, 0, -2.62 * 0 - 2.62, .95, 2.2) if 0 else None; q = Geo(); porte(q, 0, 0, 0, .95, 2.2); g.join(q, m=ry(pi), at=(1.2, 0, -2.6)); g.box((.2, .15, 4.2), (.8, .3, .5), .04, col='#5d5148', rough=.95, em=BETON); return g
def muret():
    """Six mètres de clôture : soubassement, poteaux saumon, grille rouge."""
    g = Geo(); g.box((0, .45, 0), (6, .9, .22), .01, col='#dcc9a4', rough=.9, em=ECAILLE); g.box((0, .93, 0), (6, .08, .30), .01, col=SAUMON2, rough=.88); g.box((-3, 1.25, 0), (.42, 2.5, .42), .02, col=SAUMON, rough=.88, em=PLATRE); g.box((-3, 2.55, 0), (.55, .12, .55), .02, col=SAUMON2, rough=.88)
    C = dict(col='#a5322a', rough=.55, metal=.25); [g.box((0, y, 0), (5.6, .05, .05), 0, **C) for y in (1.05, 2.15)]; [g.box((-2.65 + i * .2, 1.65, 0), (.022, 1.25, .022), 0, **C) for i in range(27)]; salete(g, -2.8, 3, 0, .8, .115, 8); return g

# ------------------------------------------------------------ monument du cinquantenaire : trois visages de pierre sur un livre ouvert
def visage(g, h, larg, tour, x, z, y0, graine, pen=.10):
    """Masque allongé : crâne taillé en biais et strié, un œil creusé, long nez en lame, bouche ronde, menton étroit."""
    nu, nv = 44, 96; G_ = lambda a, m, s: math.exp(-((a - m) / s) ** 2); V = []
    lw = lambda v: larg * np.interp(v, [0, .04, .12, .3, .5, .62, .72, .86, .94, 1], [.30, .44, .60, .74, .82, .80, .96, .92, .70, .34])
    for j in range(nv + 1):
        v = j / nv; w = lw(v) / 2; der = pen * larg * (math.sin(v * 3.4 + graine) - math.sin(graine))
        for i in range(nu + 1):
            u = i / nu * 2 - 1; a = u * 1.5; X = w * math.sin(a); Z = .46 * larg * math.cos(a) ** .8 * (.80 + .20 * ss_(0, .5, v)) if abs(u) < 1 else 0; f = X / larg; m = 0
            m += .13 * max(0, 1 - abs(f) / .115) * ss_(.22, .25, v) * (1 - ss_(.60, .70, v)) * (1.25 - .7 * ss_(.25, .62, v))     # arête du nez, plus large en bas
            m -= .035 * G_(f, 0, .07) * G_(v, .215, .012)
            for sx in (1, -1):
                d = math.hypot((f - sx * .235) / .105, (v - .655) / .030); m -= .06 * max(0, 1 - (d - 1) ** 2 * 5) * (d < 1.45) * .6 if d >= 1 else 0; m += .012 * (1 - d * d) if d < 1 else 0
                k = v - (.70 + sx * f * .10); m += .055 * G_(k, 0, .012) * G_(f, sx * .24, .15)                                 # sourcil en arc
            d = math.hypot(f / .115, (v - .135) / .036); m += .055 * max(0, 1 - d * d) - .03 * G_(v, .137, .004) * (abs(f) < .10)     # bouche
            m += .03 * G_(f, 0, .12) * G_(v, .045, .03) - .04 * G_(abs(f), .30, .05) * ss_(.10, .2, v) * (1 - ss_(.42, .56, v))    # menton, joues
            if .78 < v < .93 and abs(f - .06 - (v - .85) * .4) < .075: m -= .028 * (math.sin(v * 330) > -.1)                       # stries du front
            m -= .02 * G_(f, -.22 + (v - .7) * .9, .018) * ss_(.70, .74, v)
            V.append((X + der, y0 + v * h - (.30 * larg * (f + .3) * ss_(.90, 1, v) if v > .9 else 0), Z + m * larg + .006 * nz((X * 6, v * h * 6, graine))))
    n = nu + 1; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(nu)]; k = len(V); V += [((V[j * n][0] + V[j * n + nu][0]) / 2, V[j * n][1], -.20 * larg) for j in range(nv + 1)]
    for j in range(nv): F += [(k + j, j * n, (j + 1) * n, k + j + 1), (j * n + nu, k + j, k + j + 1, (j + 1) * n + nu)]
    F += [(k + nv, nv * n + i, nv * n + i + 1) for i in range(nu)]; g.add(np.array(V) @ ry(tour).T + np.array([x, 0, z]), F, col='#ffffff', rough=.88, em=250)
def ss_(a, b, v): v = min(1, max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v)
def gris_pierre(p, n):
    t = .5 * nz(p, 1.4) + .3 * nz(p + 7, 6) + .16 * nz(p + 3, 28); coule = max(0, nz((p[0] * 3.2, p[1] * .35, p[2] * 3.2))); return hexc('#a9a7a2') * (1 + .34 * t) * (1 - .30 * coule) * (.82 + .18 * max(0, n[1] * .5 + .5))
gris_pierre.em = BETON
def monument():
    g = Geo(); M = dict(col=MARBRE, rough=.42, em=0)
    g.lathe([(0, 3.5), (.18, 3.5), (.22, 3.42), (.22, 0)], 40, 'y', col='#c9bda4', rough=.7, em=BETON)
    for i in range(420): a, r = R(0, 2 * pi), math.sqrt(R(1.9 ** 2, 3.3 ** 2)); ell(g, (r * math.cos(a), .225, r * math.sin(a)), (R(.05, .10), .035, R(.05, .09)), 6, 3, col=teinte('#e6e2d8' if R() < .8 else '#b9b2a4', .1), rough=.5)
    g.box((0, .35, 0), (2.7, .26, 2.1), .03, **M); g.box((0, 1.35, 0), (2.3, 1.9, 1.7), .02, **M); g.box((0, 2.36, 0), (2.6, .14, 2.0), .03, **M); g.box((0, 2.52, 0), (2.4, .18, 1.85), .04, col='#c4b9a6', rough=.7, em=BETON); g.box((0, 1.35, .86), (1.5, .95, .03), .008, col='#2a2422', rough=.18)
    for s in (1, -1): g.box((s * 1.155, 1.35, 0), (.02, 1.86, .02), 0, col='#a89d88'); [g.box((s * .77, .75 + i * .6, .855), (.02, .02, .02), 0, col='#a89d88') for i in range(3)]
    # livre ouvert : feuilles ondulées
    for s in (1, -1):
        for c in range(6):
            P, N_ = [], 18; y = lambda t: 2.64 + .30 * math.sin(min(1, t * 1.25) * pi * .86) ** .8 * (1 - .25 * t) + .05 * math.sin(t * 5.2) - .10 * t; L = 1.46 - c * .03; D = 1.02 - c * .02
            for i in range(N_ + 1): t = i / N_; P.append((s * t * L, y(t) + .055 * c * (.35 + .65 * min(1, t * 3)) + .0))
            V = [(x, h, z) for z in (D, -D) for x, h in P] + [(x, h - .040 if c else min(h - .04, 2.62), z) for z in (D, -D) for x, h in P]; n = N_ + 1; F = []
            for i in range(N_): F += [(i, i + 1, n + i + 1, n + i)[::s], (2 * n + i, 2 * n + i + 1, i + 1, i)[::s], (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)[::s]]
            F += [(N_, 2 * n + N_, 3 * n + N_, n + N_)[::s]]; g.add(V, F, col=teinte('#cfc8ba', .06), rough=.8, em=BETON)
        for i in range(8): 0
    visage(g, 3.75, 1.15, -.12, .0, .34, 2.86, 1.0); visage(g, 3.60, 1.05, 1.15, .46, .0, 2.9, 2.4); visage(g, 3.35, 1.05, -1.35, -.44, -.06, 2.9, 4.1); visage(g, 3.4, 1.0, pi, 0, -.30, 2.9, 5.6)
    return g

# ------------------------------------------------------------ faculté de droit : jaune, deux grands escaliers dehors
JAUNE, JAUNE2, BRUNP = '#d9b43c', '#c69f2e', '#5a4632'
def droit():
    g = Geo(); K = dict(col=JAUNE, rough=.9, em=PLATRE); K2 = dict(col=JAUNE2, rough=.9, em=ECAILLE); y1 = 4.3
    g.box((0, y1 / 2 - .1, -7.6), (33, y1 - .2, 9.2), 0, **K2); g.box((0, y1 - .02, -4.0), (34, .24, 8.0), 0, col='#a8905c', rough=.95, em=BETON)
    g.box((0, y1 - .15, .06), (33.4, 1.5, .28), .03, **K); g.box((0, y1 + .62, .06), (33.6, .1, .4), .02, **K2); g.box((0, y1 - .92, -.3), (33.4, .12, 1.0), .02, **K2); [g.box((x, 1.7, -.2), (.5, 3.4, .5), .03, col='#8c5a34', rough=.9, em=ECAILLE) for x in (-15.6, -8.2, 8.2, 15.6)]
    for x, w in ((-13.6, 2.6), (-6.4, 2.7)): vitre(g, x, 1.95, -3.0, w, 1.3, 4); [g.box((x - w / 2 + .1 + i * .16, 1.95, -2.9), (.02, 1.3, .02), 0, col='#4a4d50') for i in range(int(w / .16))]
    for x, c in ((-11.2, '#6b5a4a'), (-9.4, '#5c4433'), (-4.0, '#6b5a4a'), (12.4, '#5c4433')): porte(g, x, 0, -3.0, 1.05, 2.2, c)
    for x in (-10.3, -7.7, 2.0, 6.4): clim(g, x, 3.05, -3.0)
    g.box((4.2, 1.75, -2.8), (8.6, 1.75, .10), .02, col='#a9a69c', rough=.5, metal=.3); [(g.box((.6 + i * 1.44, 1.75, -2.73), (1.32, 1.5, .02), 0, col='#6d7472', rough=.15), [g.box((.6 + i * 1.44 + R(-.42, .42), 1.75 + R(-.5, .5), -2.71), (.22, .30, .006), 0, col=teinte('#e9e4d4', .06)) for _ in range(7)]) for i in range(6)]
    for i in range(14): g.box((R(-13, 11), R(1.2, 1.8), -2.985), (.21, .29, .01), 0, col=teinte('#e6dfcc', .08))
    # étage en retrait, puis gros volume à panneaux en relief
    H = 3.3; g.box((0, y1 + H / 2, -9.2), (33, H, 6.2), 0, **K2)
    for i, x in enumerate(np.linspace(-13.6, 13.6, 8)): vitre(g, x, y1 + 1.95, -6.08, 2.9, 1.45, 4, verre='#223036'); (clim(g, x + 1.95, y1 + 1.4, -6.1) if i in (1, 5, 7) else None)
    [porte(g, x, y1 + .1, -6.1, 1.0, 2.1) for x in (-11.65, 11.65)]
    y2 = y1 + H; g.box((0, y2 + 2.1, -7.4), (31.5, 4.2, 9.0), 0, **K)
    for i in range(13):
        for j in range(3): x, y = -15.1 + (i + .5) * 30.2 / 13, y2 + .1 + (j + .5) * 1.36; g.box((x, y, -2.88), (30.2 / 13 - .14, 1.24, .08), .03, col=teinte(JAUNE, .05), rough=.92, em=ECAILLE)
    for s in (1, -1): [g.box((s * 15.78, y2 + .1 + (j + .5) * 1.36, -7.4 + (i - 1.5) * 2.2), (.08, 1.24, 2.05), .03, col=teinte(JAUNE, .05), rough=.92, em=ECAILLE) for i in range(4) for j in range(3)]
    g.box((0, y2 + 4.45, -7.4), (33.4, .30, 10.8), .02, col='#4a3c30', rough=.8); g.box((0, y2 + 4.3, -7.4), (32.4, .1, 9.8), 0, col='#8a744a'); g.box((14.6, y2 + 1.9, -8.5), (6.0, 3.8, 6.0), 0, **K); clim(g, 14.4, y1 + 2.7, -6.0); clim(g, 15.5, y1 + 2.7, -6.0)
    # grands escaliers
    n = 22; p = .33; z0 = 6.4
    for s in (1, -1):
        x = s * 20.0; marches(g, x, z0, 5.6, y1 + .1, n, p, col='#a8703c', rough=.95, em=BETON); g.box((x, (y1 + .1) / 2, z0 - n * p - 1.4), (6.4, y1 + .1, 2.9), 0, **K2)
        for q, e in ((-3.0, .34), (3.0, .34)):
            P = [(z0 + .5, 0), (z0 + .5, .95), (z0 - n * p, y1 + 1.15), (z0 - n * p - 2.8, y1 + 1.15), (z0 - n * p - 2.8, 0)]; g.prof(P, e, .02, x + q, **K); a = math.atan2(y1 + .2, n * p + .5); L = math.hypot(n * p + .5, y1 + .2); g.box((x + q, (y1 + 2.1) / 2 + .02, z0 + .25 - n * p / 2), (e + .16, .10, L), .02, m=rx(a) if 0 else None, col=JAUNE2, rough=.9) if 0 else None
        g.box((x, y1 + .62, z0 - n * p - 2.75), (6.4, 1.1, .3), .02, **K)
    for s in (1, -1): g.box((s * 16.95, y1 + .6, -3.6), (.26, 1.1, 4.4), .02, **K) if 0 else None
    # tableau d'affichage sur pieds, piquets rouges et blancs
    q = Geo(); [q.box((a, 1.3, 0), (.06, 2.6, .06), 0, col='#d8d5cc') for a in (-1.4, 1.4)]; q.box((0, 1.75, 0), (2.8, 1.35, .08), .01, col='#c9c4b4', rough=.6); [q.box((R(-1.2, 1.2), 1.75 + R(-.45, .45), .045), (.22, .3, .004), 0, col=teinte('#efe9da', .06)) for _ in range(18)]; q.box((0, 2.72, 0), (3.2, .06, .9), .01, col='#7a7268', rough=.7, em=TOLE); g.join(q, at=(-13.4, 0, 7.2))
    for x in np.linspace(-9, 9, 6): [g.cyl((x, i * .28, 8.4), (x, i * .28 + .28, 8.4), .035, n=8, col='#c2331f' if i % 2 else '#e9e4d6', rough=.6) for i in range(4)]
    salete(g, -16, 16, y1 - .85, y1 + .5, .20, 26, ('#a8842a', '#8f6e24', '#c9a53a')); return g

# ------------------------------------------------------------ faculté des lettres : longue barre à lames verticales, hall à portique
def lettres():
    g = Geo(); n, p, H = 22, 2.7, 3.6; W = n * p; D = 12; VJ, OCR = '#c3cf4a', '#a8842e'
    g.box((0, 1.9, -1.4), (W, 3.8, D - 3), 0, col='#8d7428', rough=.92, em=ECAILLE); g.box((0, 4 + H * 1.5, -1.0), (W, H * 3, D - 2), 0, col='#8f7a3a', rough=.92, em=ECAILLE)
    zf = D / 2
    for i in range(n):   # rez-de-chaussée : piles blanches, vitrages sombres
        x = -W / 2 + (i + .5) * p; vitre(g, x, 2.15, 3.12, p - .7, 2.5, 2); g.box((x, .5, 3.14), (p - .5, .9, .10), 0, col='#e2ddc9', rough=.9, em=PLATRE)
        g.box((x - p / 2, 1.95, zf - .55), (.34, 3.9, .7), .02, col='#e4e0cf', rough=.88, em=PLATRE)
    g.box((W / 2, 1.95, zf - .55), (.34, 3.9, .7), .02, col='#e4e0cf', rough=.88)
    for k in range(4): g.box((0, 4 + k * H, zf - .9), (W + .4, .34, 2.0), .02, col=VJ if k in (0, 3) else '#d5d08e', rough=.88, em=PLATRE)
    for k in range(3):
        y = 4 + k * H
        for i in range(n):
            x = -W / 2 + (i + .5) * p; vitre(g, x, y + 2.35, 4.02, p - .3, 1.5, 3, verre='#1a2226')
            [g.box((x, y + .45 + j * .36, zf - .30), (p, .20, .14), .01, col=teinte(OCR, .06), rough=.9, em=ECAILLE) for j in range(3)]
            for dx in ((-.42, 0) if (i + k) % 3 else (-.5, -.18, .14)): g.box((x - p / 2 + .45 + dx, y + H / 2 + .1, zf - .12), (.15, H - .3, .62), .01, col='#ece9d8', rough=.86, em=PLATRE)
            if R() < .12: g.box((x + R(-.6, .6), y + 1.9, 4.2), (.5, .8, .04), 0, col=teinte('#7a8a96', .3))
        for s in (1, -1): g.box((s * (W / 2 + .1), y + H / 2, -.6), (.4, H, D - 1.2), 0, col='#b08d2c', rough=.92, em=ECAILLE); [persienne(g, 0, 0, 0, .1, .1) for _ in range(0)]
    for s in (1, -1):   # pignons : fentes vitrées
        q = Geo(); q.box((0, 1.95, 0), (D - 1, 3.9, .3), 0, col='#b08d2c', rough=.92, em=ECAILLE); [vitre(q, a, y, .16, .8, 2.7, 1) for a in (-3.6, 3.4) for y in (2.1, 5.9, 9.5, 13.1)]; g.join(q, m=ry(s * pi / 2), at=(s * (W / 2 + .15), 0, -.6))
    y = 4 + 3 * H; g.box((0, y + .55, -.8), (W + .8, .9, D + .4), .03, col=VJ, rough=.88, em=PLATRE); g.box((0, y + 1.03, -.8), (W + .2, .08, D - .2), 0, col='#9a9384', rough=.95, em=MOUSSE); [g.box((x, y + 1.7, -2), (3.4, 1.4, 3), .03, col='#b9b09a', rough=.92, em=BETON) for x in (-18, 14)]
    [clim(g, x, R(6, 13), 4.35) for x in ()]; salete(g, -W / 2, W / 2, y + .15, y + .95, D / 2 - .58, 40, ('#8f8a30', '#a8a83a', '#6d6a2a'))
    # hall d'entrée, relié par une galerie
    x0 = W / 2 + 13; K = dict(col='#b98f2c', rough=.9, em=PLATRE); g.box((x0, 2.9, -1), (13.5, 5.8, 9), 0, col='#a37d26', rough=.92, em=ECAILLE); g.box((x0, 5.7, 1.2), (15, 1.5, 9.4), .04, **K); g.box((x0, 6.5, 1.2), (15.3, .14, 9.7), .02, col='#d6cf6a', rough=.88)
    for s in (1, -1): g.box((x0 + s * 6.7, 2.6, 4.4), (1.4, 5.2, 2.8), .04, **K)
    for i in range(6): xx = x0 - 4.9 + i * 1.96; vitre(g, xx, 4.05, 3.52, 1.8, 1.4, 2); vitre(g, xx, 1.45, 3.52, 1.8, 2.8, 2) if i not in (2, 3) else None
    porte(g, x0 - .55, 0, 3.52, 1.05, 2.5, '#4a5a64'); porte(g, x0 + .55, 0, 3.52, 1.05, 2.5, '#4a5a64'); marches(g, x0, 7.2, 11, .45, 3, .45, col='#b9a988', rough=.92, em=BETON); g.box((x0, .22, 4.6), (12.2, .45, 2.6), 0, col='#b9a988', rough=.92, em=BETON)
    g.box((W / 2 + 3.4, 3.6, 0), (7.5, .35, 4), .02, **K); [g.box((W / 2 + 2 + i * 2.6, 1.75, s * 1.7), (.3, 3.5, .3), .02, col='#d9d2b4', rough=.9) for i in range(3) for s in (1, -1)]; return g

# ------------------------------------------------------------ maison de l'enseignant : ailes roses, cœur gris à balcons, poteaux rouges
PECHE, ROUGEP = '#f2c6a6', '#9c3f2c'
def enseignant():
    g = Geo(); H, W = 3.5, 46; T = 3 * H; P = dict(col=PECHE, rough=.9, em=PLATRE); Q = dict(col=ROUGEP, rough=.88, em=PLATRE)
    for s in (1, -1):
        x0 = s * 14.5; g.box((x0, T / 2 + .5, -1), (17, T + 1, 12), 0, **P); g.box((x0, T + 1.25, -1), (17.4, .55, 12.4), .03, **Q); g.box((s * 24.4, T / 2 + 1, -1.5), (3.4, T + 2, 9), 0, **P); g.box((s * 24.4, T + 2.2, -1.5), (3.7, .4, 9.3), .03, **Q)
        for i in range(5): g.box((s * (6.4 + i * 4.05), T / 2 + .5, 5.08), (.45, T + 1, .5), .03, **Q)
        for k in range(3):
            y = .5 + k * H; g.box((x0, y + .1, 5.05), (17, .22, .25), .02, **Q)
            for i in range(4): x = s * (8.4 + i * 4.05); vitre(g, x, y + 1.95, 5.02, 1.75, 1.45, 3, cadre='#d8d8d2', verre='#2a3b46'); g.box((x, y + 1.14, 5.12), (2.0, .1, .26), .01, col='#d9c4a4', rough=.88); (clim(g, x + 1.45, y + 1.5, 5.02) if R() < .4 else None)
        q = Geo(); [vitre(q, a, .5 + k * H + 1.95, 0, 1.6, 1.4, 2, cadre='#d8d8d2') for a in (-3, 0, 3) for k in range(3)]; g.join(q, m=ry(s * pi / 2), at=(s * 26.12, 0, -1.5))
    # cœur gris en retrait
    G_ = '#565b62'; g.box((0, T / 2 + .5, -3), (12.4, T + 1, 8), 0, col=G_, rough=.88, em=PLATRE); g.box((0, .25, 2.5), (12.4, .5, 6), .02, col='#a8a096', rough=.9, em=BETON); marches(g, 0, 7.0, 7, .5, 3, .45, col='#b0a89c', rough=.9, em=BETON)
    for k in range(3):
        y = .5 + k * H
        if k: g.box((0, y - .15, 2.9), (12, .42, 4.0), .02, col='#6d727a', rough=.88, em=PLATRE); rampe(g, -5.8, 5.8, y + .05, 4.75, 1.0, col='#9aa0a6', pas=.2)
        for x in (-4.2, 4.2): vitre(g, x, y + 1.9, 1.02, 1.8, 1.4, 2, cadre='#c9cacb')
        [porte(g, x, y, 1.02, 1.0, 2.2, '#7a4a2c') for x in ((-1.4, 1.4) if k else (-.55, .55))]
    for x in (-5.9, -1.95, 1.95, 5.9): g.box((x, T / 2 + .7, 4.95), (.42, T + 1.4, .45), .03, **Q)
    g.box((0, T + 1.05, 1.2), (12.6, 1.5, 8), .03, col=G_, rough=.88, em=PLATRE); deux(g, [(-13, T + 2.2, 6.0), (6.6, T + 2.2, 6.0), (6.6, T + 3.0, -4), (-13, T + 3.0, -4)], [(0, 1, 2, 3)], col='#6a5248', rough=.7, metal=.2, em=TOLE)
    return g

# ------------------------------------------------------------ chaire UNESCO : deux niveaux crème, poteaux et bandeau rouges
def unesco():
    g = Geo(); n, p = 9, 4.4; W = n * p; C = dict(col='#ead7b4', rough=.9, em=PLATRE); Q = dict(col='#a13e2c', rough=.88, em=PLATRE); g.box((0, 3.7, -4.6), (W, 7.4, 9.0), 0, **C); g.box((0, 7.7, -4.4), (W + .9, .85, 10.2), .04, **Q); g.box((0, 8.16, -4.4), (W, .08, 9.4), 0, col='#8f8578', rough=.95, em=MOUSSE); g.box((0, 3.75, .10), (W + .3, .5, .6), .03, col='#e6d2ae', rough=.9); g.box((0, 3.42, .16), (W + .3, .18, .7), .02, **Q); g.box((0, .35, .02), (W, .7, .2), .02, **Q)
    for i in range(n + 1): g.box((-W / 2 + i * p, 3.7, .2), (.42, 7.4, .65), .03, **Q)
    for i in range(n):
        x = -W / 2 + (i + .5) * p; vitre(g, x, 5.75, -.08, 2.9, 1.25, 4, verre='#33444e'); g.box((x, 5.05, .05), (3.1, .1, .28), .01, col='#d8c49e', rough=.88); (clim(g, x + R(-1, 1), 6.75, -.1) if R() < .5 else None)
        if i == 5: g.box((x, 1.7, -.05), (3.4, 2.9, .2), 0, col='#2a2522'); porte(g, x - .5, .1, .05, .95, 2.3, '#4a4f55'); porte(g, x + .5, .1, .05, .95, 2.3, '#4a4f55'); g.box((x, 3.15, 1.4), (4.0, .16, 2.8), .02, **Q); [g.box((x + s * 1.8, 1.55, 2.6), (.25, 3.1, .25), .02, **Q) for s in (1, -1)]
        elif i == 1: g.box((x, 1.75, .06), (1.0, 2.4, .5), .03, col='#2f6fae', rough=.5); g.box((x, 2.1, .32), (.7, .6, .02), 0, col='#dce6ec', rough=.2, em=8)
        else: vitre(g, x, 1.85, -.08, 2.9, 1.6, 4, verre='#2c3b42'); [g.box((x - 1.4 + j * .35, 1.85, .02), (.02, 1.6, .02), 0, col='#e2dfd4') for j in range(9)]; (clim(g, x, .75 if R() < .4 else 2.95, -.08) if R() < .7 else None)
    g.box((W / 2 - 5, 9.2, -5), (8, 2.4, 6), 0, **C); g.box((W / 2 - 5, 10.5, -5), (8.6, .3, 6.6), .03, col='#cbb48c', rough=.9); salete(g, -W / 2, W / 2, .1, .7, .13, 20); return g

# ------------------------------------------------------------ résidence universitaire : béton noirci, loggias ovales, acrotère en vagues
def residence():
    g = Geo(); n, p, H, k = 8, 5.6, 3.25, 4; W = n * p; Bt = lambda a=.05: dict(col=teinte('#a39a8a', a), rough=.95, em=MOUSSE); g.box((0, k * H / 2, -4.6), (W, k * H, 7.4), 0, col='#5f594f', rough=.95, em=BETON)
    ov = [(1.0 * math.cos(a), 1.0 * math.sin(a)) for a in np.linspace(0, 2 * pi, 30, endpoint=False)]
    for i in range(n):
        x = -W / 2 + (i + .5) * p; esc = i in (2, 6)
        for j in range(k):
            y = j * H
            if esc:
                for q in range(5): g.box((x, y + .3 + q * .65, .02), (p - .8, .34, .34), .01, **Bt(.1))
                g.box((x, y + H / 2, -.8), (p - .5, H, .1), 0, col='#2b2723'); continue
            trou(g, x - p / 2 + .22, x + p / 2 - .22, y, y + H, [(x + a * 2.28, y + 1.72 + b * 1.08) for a, b in ov], .12, .42, **Bt(.07)); g.box((x, y + .06, -.5), (p - .4, .14, 1.3), 0, **Bt())
            g.box((x, y + H / 2, -.86), (p - .4, H, .06), 0, col=teinte('#77706a', .1), rough=.95, em=ECAILLE); porte(g, x - 1.0, y + .1, -.84, .9, 2.1, ['#5a4a3a', '#4a5a5a', '#6b4a34'][rnd.integers(3)]); vitre(g, x + .8, y + 1.75, -.84, 1.3, 1.1, 3, cadre='#7a7468')
            cx = [a * 2.05 for a in (-1, 1)]; g.cyl((x - 2.0, y + 1.36, .0), (x + 2.0, y + 1.36, .0), .03, n=5, col='#4a4640', metal=.3); [g.cyl((x - 1.9 + q * .32, y + max(.72, 1.72 - 1.02 * math.sqrt(max(0, 1 - ((-1.9 + q * .32) / 2.28) ** 2))), 0), (x - 1.9 + q * .32, y + 1.36, 0), .014, n=4, caps=False, col='#4a4640') for q in range(13)]
            if R() < .5: a = R(-1.2, .4); [g.box((x + a + q * .42, y + 1.2 + R(-.05, .05), .06), (.34, .5, .012), 0, col=teinte(['#b9432f', '#3f6fa8', '#e2ddcf', '#d2a13a', '#5a8a5a'][rnd.integers(5)], .12), rough=.95) for q in range(rnd.integers(1, 4))]
        # vague de l'acrotère
        P = [(x - p / 2 + .22, k * H), (x + p / 2 - .22, k * H)] + [(x + (p / 2 - .22) * math.cos(a), k * H + 1.35 - .85 * math.sin(a)) for a in np.linspace(0, pi, 11)]; g.add([(a, b, .12) for a, b in P] + [(a, b, -.22) for a, b in P], [(0, 1, 2 + q, 3 + q) if 0 else (1, 2 + q, 3 + q) if q < 5 else (0, 2 + q, 3 + q) for q in range(10)] + [(0, 1, 7)] + [(13 + 1, 13 + 3 + q, 13 + 2 + q) if q < 5 else (13, 13 + 3 + q, 13 + 2 + q) for q in range(10)] + [(13, 13 + 7, 14)] + [(2 + q, 15 + q, 16 + q, 3 + q) for q in range(10)], **Bt())
    for i in range(n + 1):   # voiles entre les travées
        x = -W / 2 + i * p; g.prof([(-1, 0), (.95, 0), (.62, 1.2), (.85, k * H * .5), (.55, k * H - .6), (.95, k * H + 1.5), (-1, k * H + 1.5)], .42, .02, x, **Bt())
    for s in (1, -1):   # têtes rondes de l'escalier
        q = Geo()
        for j in range(k + 1): q.lathe([(j * H + .0, 2.4), (j * H + 1.25, 2.4), (j * H + 1.25, 2.1), (j * H + .0, 2.1)], 26, 'y', **Bt()); q.lathe([(j * H - .12, 0), (j * H - .12, 2.4), (j * H + .06, 2.4), (j * H + .06, 0)], 26, 'y', col='#7d756a', rough=.95, em=BETON)
        q.cyl((0, 0, 0), (0, k * H + 1, 0), .7, n=12, col='#6d665c', rough=.95, em=BETON); [q.cyl((2.2 * math.cos(a), 0, 2.2 * math.sin(a)), (2.2 * math.cos(a), k * H, 2.2 * math.sin(a)), .13, n=6, col='#8d8577') for a in np.linspace(0, 2 * pi, 8, endpoint=False)]; g.join(q, at=(s * (W / 2 + 2.0), 0, -2.6))
    g.box((0, k * H + .1, -4.6), (W, .2, 7.4), 0, **Bt()); salete(g, -W / 2, W / 2, 0, 1.2, .13, 20, ('#4d463c', '#5d5548')); q = Geo()
    for i in range(n): [vitre(q, -W / 2 + (i + .5) * p + a, j * H + 1.8, 0, 1.3, 1.1, 2, cadre='#7a7468') for a in (-1.3, 1.3) for j in range(k)]
    g.join(q, m=ry(pi), at=(0, 0, -8.32)); return g

# ------------------------------------------------------------ rectorat : moitié rouge brique, moitié jaune
def rectorat():
    g = Geo(); H = 3.5; A = dict(col='#8f3a28', rough=.6, em=0); B = dict(col='#e0bd72', rough=.88, em=PLATRE); g.box((-9, 2 * H + .4, -6), (20, 4 * H + .8, 12), 0, **A); g.box((8.5, 2 * H + .9, -6.6), (15, 4 * H + 1.8, 13), 0, **B); g.box((16.7, 2 * H - .6, -5), (1.6, 4 * H - 1, 9), 0, col='#5f7f9c', rough=.6)
    for k in range(4):
        y = .5 + k * H; g.box((-9, y + 1.9, .05), (19, 1.5, .2), 0, col='#2a1c18', rough=.7); [vitre(g, -17.1 + i * 2.7, y + 1.9, .10, 2.55, 1.4, 3, cadre='#c9bfae', verre='#22323c') for i in range(7)]; g.box((-9, y + 1.02, .22), (19.4, .16, .5), .02, col='#d9c49a', rough=.88); g.box((-9, y + 2.76, .22), (19.4, .12, .5), .02, col='#d9c49a', rough=.88)
        for i in range(5):
            x = 2.6 + i * 2.95
            if k == 0 and i in (1, 2): continue
            vitre(g, x, y + 1.9, -.08, 1.6, 1.7, 2, verre='#2a3a44'); g.box((x, y + 1.0, .02), (1.9, .1, .3), .01, col='#c79f55', rough=.88); (clim(g, x + 1.25, y + .8, -.08) if R() < .35 else None)
    g.box((7, 1.55, .1), (5.2, 3.0, .3), 0, col='#2a3942', rough=.12, metal=.2, em=5); [g.box((4.6 + i * 1.2, 1.55, .28), (.07, 3.0, .08), 0, col='#c9cacb', metal=.5, rough=.4) for i in range(5)]; g.box((7, 3.35, 1.8), (7.4, .32, 4.2), .04, col='#8f3a28', rough=.7); [g.cyl((7 + s * 3.3, 0, 3.5), (7 + s * 3.3, 3.2, 3.5), .2, n=14, col='#e6dcc4', rough=.8) for s in (1, -1)]; marches(g, 7, 4.6, 7, .4, 3, .4, col='#b5a890', rough=.9, em=BETON)
    g.box((-9, 4 * H + 1.0, -6), (20.5, .35, 12.5), .03, col='#6d2a1e', rough=.8); g.box((8.5, 4 * H + 2.0, -6.6), (15.5, .35, 13.5), .03, col='#b98f4a', rough=.88); [g.box((1.05 + s * 0, 2 * H + .9, .05), (.35, 4 * H + 1.6, .5), .03, col='#c79f55', rough=.88) for s in (1,)]; return g

# ------------------------------------------------------------ école supérieure Le Faucon : balcons à arcades, angle arrondi, tour carrelée
def faucon():
    g = Geo(); H, N = 3.35, 6; BR = ['#8f6038', '#8c5b38', '#7d4c38', '#7b4638', '#80483c', '#865044', '#865044']; CR = dict(col='#e6d8bc', rough=.88, em=PLATRE); POT = '#8f2c26'
    def poteau(q, x, y, h, z): q.cyl((x, y, z), (x, y + h, z), .17, n=10, caps=False, col=POT, rough=.6); [q.cyl((x, y + h * a, z), (x, y + h * a + .16, z), .185, n=10, caps=False, col='#d8cfc0', rough=.7) for a in (.34, .82)]
    def aile(L, n, fond, sauf=()):
        q = Geo(); p = L / n; q.box((L / 2, N * H / 2, -fond / 2 - 2.0), (L, N * H, fond), 0, **CR)
        for k in range(N + 1):
            y = k * H; q.box((L / 2, y - .12, -.95), (L, .26, 2.1), 0, col='#cdbfa4', rough=.9, em=PLATRE)
            if k: q.box((L / 2, y + .50, .04), (L, 1.15, .16), .02, col=BR[k], rough=.38, em=0); q.box((L / 2, y + 1.10, .04), (L, .10, .26), .02, col='#eadfc8', rough=.8); q.box((L / 2, y - .12, .05), (L, .2, .2), .02, col='#eadfc8', rough=.8)
            if k == N: continue
            for i in range(n + 1): poteau(q, i * p, y + (1.1 if k else 0), H - .3 - (1.1 if k else 0), -.05)
            for i in range(n):
                x = (i + .5) * p
                if k >= 3:   # arcades des trois derniers étages
                    P = arche(x, y + 1.15, y + H - .42, p - .42, 11)[2:]; T_ = y + H - .22; m = len(P); q.add([(a, b, .06) for a, b in P] + [(a, T_, .06) for a, b in P] + [(a, b, -.14) for a, b in P] + [(a, T_, -.14) for a, b in P], [(i_, m + i_, m + i_ + 1, i_ + 1)[::1] if 0 else (i_, i_ + 1, m + i_ + 1, m + i_) if P[0][0] < P[-1][0] else (i_ + 1, i_, m + i_, m + i_ + 1) for i_ in range(m - 1)] + [(2 * m + i_, 2 * m + i_ + 1, i_ + 1, i_) if P[0][0] < P[-1][0] else (2 * m + i_ + 1, 2 * m + i_, i_, i_ + 1) for i_ in range(m - 1)], **CR); [q.box((x + s * (p / 2 - .12), y + H - .55, -.04), (.26, .7, .2), 0, **CR) for s in (1, -1)]
                q.box((x, y + .55, -1.98), (p, 1.0, .04), 0, col='#8a6248', rough=.88)
                (porte(q, x, y, -1.98, 1.05, 2.2, '#5c2c1e') if i % 2 == 0 else vitre(q, x, y + 1.85, -1.98, 1.5, 1.2, 2, cadre='#2a2a2a', verre='#1f5a4a'))
        q.box((L / 2, N * H + .1, -fond / 2 - 1.0), (L, .2, fond + 2.2), 0, col='#a8a092', rough=.95, em=BETON); return q
    # aile gauche (le long de +z), angle rond, aile du fond, tour à droite
    R0 = 5.2; g.join(aile(12.5, 4, 7), at=(R0, 0, 0)); g.join(aile(31.5, 10, 7), m=ry(pi / 2), at=(0, 0, R0 + 31.5))
    # l'aile gauche regarde +x : tournée d'un quart de tour, son long est vers l'arrière
    g.box((1.6, N * H / 2, -5.5), (7.4, N * H, 7), 0, **CR); g.box((-5.5, N * H / 2, -1.9), (7, N * H, 14.2), 0, **CR); g.box((0, N * H + .1, 0), (11, .2, 11), 0, col='#a8a092', rough=.95, em=BETON); C_ = (R0, R0)
    A = np.linspace(pi, 1.5 * pi, 13)
    def bande(y0, y1, r, ep, **k):
        P = [(C_[0] + r * math.cos(a), C_[1] + r * math.sin(a)) for a in A]; n = len(P); q = [(C_[0] + (r + ep) * math.cos(a), C_[1] + (r + ep) * math.sin(a)) for a in A]; g.add([(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P] + [(x, y0, z) for x, z in q] + [(x, y1, z) for x, z in q], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)] + [(n + i, 3 * n + i, 3 * n + i + 1, n + i + 1) for i in range(n - 1)] + [(2 * n + i, i, i + 1, 2 * n + i + 1) for i in range(n - 1)] + [(2 * n + i + 1, 3 * n + i + 1, 3 * n + i, 2 * n + i) for i in range(n - 1)], **k)
    # le balcon d'angle avance vers la cour : quart de tour convexe
    B = np.linspace(0, .5 * pi, 13)
    for k in range(N + 1):
        y = k * H; rr = 5.45; P = [(rr * math.cos(a), rr * math.sin(a)) for a in B]; n = len(P); P = [(max(0, x), max(0, z)) for x, z in P]
        def bord(y0, y1, e, **kk): g.add([(x * (1 + e), y0, z * (1 + e)) for x, z in P] + [(x * (1 + e), y1, z * (1 + e)) for x, z in P] + [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)] + [(n + i, 3 * n + i, 3 * n + i + 1, n + i + 1) for i in range(n - 1)] + [(2 * n + i, i, i + 1, 2 * n + i + 1) for i in range(n - 1)] + [(2 * n + i + 1, 3 * n + i + 1, 3 * n + i, 2 * n + i) for i in range(n - 1)], **kk)
        g.add([(0, y, 0)] + [(x, y, z) for x, z in P] + [(0, y - .26, 0)] + [(x, y - .26, z) for x, z in P], [(0, i + 1, i)[::1] if 0 else (0, i + 1, i) for i in range(1, n)] + [(n + 1, n + 1 + i, n + 2 + i) for i in range(1, n)], col='#b9ab92', rough=.9, em=BETON)
        if k: bord(y - .05, y + 1.05, .03, col=BR[k], rough=.38, em=0); bord(y + 1.05, y + 1.16, .05, col='#eadfc8', rough=.8); bord(y - .26, y - .05, .04, col='#eadfc8', rough=.8)
        if k < N:
            for a in (0, .5 * pi / 3, pi / 3, .5 * pi): poteau(g, rr * .985 * math.cos(a), y + (1.1 if k else 0), H - .3 - (1.1 if k else 0), rr * .985 * math.sin(a))
            if k >= 3: bord(y + H - .75, y + H - .22, .02, **CR)
            q = Geo(); q.box((0, 1.4, 0), (5.2, 2.8, .1), 0, col='#5a463a', rough=.8); vitre(q, -.9, 1.7, .06, 1.5, 1.5, 2, cadre='#2a2a2a', verre='#1f5a4a'); porte(q, .9, 0, .06, 1.1, 2.2, '#5c2c1e'); g.join(q, m=ry(pi / 4), at=(-.6, y, -.6))
    for i in range(6): r = 7.6 - i * .36; P = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-.12, .5 * pi + .12, 14)]; m = len(P); y = .12 * (i + 1); g.add([(0, y, 0)] + [(x, y, z) for x, z in P] + [(x, y - .14, z) for x, z in P], [(0, j + 1, j) for j in range(1, m)] + [(m + j, j, j + 1, m + j + 1) for j in range(1, m)], col=['#8a5340', '#a8705a'][i % 2], rough=.55, em=0)
    # tour carrelée
    x0 = R0 + 12.5; W = 11.5; HT = 25.5; g.box((x0 + W / 2, HT / 2, -1.2), (W, HT, 9.5), 0, col='#ddd6c4', rough=.32, em=0); [g.box((x0 + a, HT / 2 - .6, 3.60), (.55, HT - 1.2, .16), .02, col='#8a6458', rough=.35, em=0) for a in (.35, W * .5 + .1, W - .35)]; g.box((x0 + W * .5 + .1, HT - 3.2, 3.62), (.7, 5.0, .22), 0, col='#ddd6c4', rough=.32, em=0); g.box((x0 + W / 2, HT + .35, -1.2), (W + 1.5, .8, 11), .04, col='#7d4c44', rough=.6, em=0)
    for i in range(1, 21): g.box((x0 + W / 2, i * 1.2, 3.556), (W - .1, .025, .02), 0, col='#b3ac9c', rough=.5)
    for i in range(1, 10): g.box((x0 + i * 1.15, HT / 2 - .6, 3.556), (.025, HT - 1.4, .02), 0, col='#b3ac9c', rough=.5)
    q = dict(col='#b3201c', rough=.45); g.text('ECOLE SUPERIEURE', 1.04, .07, bold=.03, at=(x0 + W * .56, HT - 1.75, 3.76), **q); g.text('LE FAUCON', 1.04, .07, bold=.03, at=(x0 + W * .56, HT - 3.15, 3.76), **q)
    c = (x0 + 1.55, HT - 2.5); T3 = [(c[0] + 1.0 * math.sin(a), c[1] - .12 + 1.05 * math.cos(a)) for a in (0, 2 * pi / 3, 4 * pi / 3)][::-1]; prisme(g, T3, 3.70, 3.75, col='#2c5a7a', rough=.5); prisme(g, [((x - c[0]) * .82 + c[0], (y - c[1] + .12) * .82 + c[1] - .12) for x, y in T3], 3.72, 3.77, col='#dfe6e6', rough=.5); ell(g, (c[0], c[1] - .12, 3.77), (.32, .32, .03), 14, 6, col='#2c5a7a', rough=.5); g.text('E S F', .30, .03, at=(c[0], c[1] - .90, 3.78), col='#2c5a7a', rough=.5)
    for k in range(N): y = k * H; g.box((x0 - .55, y + 1.9, .1), (1.3, 1.5, .3), 0, col='#2a221e', rough=.8); g.box((x0 - .55, y + .5, .16), (1.5, 1.0, .22), .02, col=BR[k], rough=.4, em=0)
    # auvent de tôle bleue, édicules du toit
    deux(g, [(x0 - .3, 4.2, 9.2), (x0 + W + .6, 4.0, 9.2), (x0 + W + .6, 5.3, 3.6), (x0 - .3, 5.3, 3.6)], [(0, 1, 2, 3)], col='#1f9fc4', rough=.45, metal=.15, em=TOLE); [g.cyl((x0 + a, 0, 8.9), (x0 + a, 4.1, 8.9), .06, n=6, col='#4a4d50', metal=.5) for a in (.2, W / 2, W)]; [g.box((x, N * H + 1.4, z), (4.2, 2.6, 3.6), .02, col='#c4b89e', rough=.92, em=BETON) for x, z in ((9, -4.5), (-3.4, 20))]; [g.box((x, N * H + 2.8, z), (5.2, .25, 4.6), .02, col='#b5a98f', rough=.92, em=BETON) for x, z in ((9, -4.5), (-3.4, 20))]
    for s, L, at, m in ((0, 31.5, (0, 0, R0), pi / 2),): pass
    # cour : massifs bordés
    def massif(P, h=.14, c='#4d8a30'): prisme_y(g, P, 0, h, col='#c9b99a', rough=.9); q = np.mean(P, 0); prisme_y(g, [((x - q[0]) * .95 + q[0], (z - q[1]) * .95 + q[1]) for x, z in P], h, h + .03, col=c, rough=.95)
    massif([(1.6, 9), (3.4, 9), (3.4, 35), (1.6, 35)]); massif([(7.6, 2.2), (16.4, 2.2), (16.4, 6), (11, 7.4), (7.6, 5.4)]); massif([(10 + 3.4 * math.cos(a), 17 + 3.0 * math.sin(a)) for a in np.linspace(0, 2 * pi, 18, endpoint=False)]); g.cyl((10, 0, 17), (10, 7.5, 17), .05, .03, n=8, col='#d8d5cc', rough=.5, metal=.4)
    return g
def prisme_y(g, P, y0, y1, **k):   # dalle de contour P (x, z)
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))); P = P if a < 0 else P[::-1]; n = len(P); g.add([(x, y1, z) for x, z in P] + [(x, y0, z) for x, z in P], [tuple(range(n)), *[(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]], **k)

# ------------------------------------------------------------ cantine : poteaux en éclats de carrelage, tôle, tables nappées
MOSA = ['#c9b79c', '#8a4a34', '#e6dfcf', '#6d5a4c', '#b98a5e', '#d8cdb8', '#a8603c', '#efe9dc', '#4d4038']
def mosaique(g, f, U, Vv, n, m):
    """Éclats de carrelage collés sur la surface f(u, v)."""
    for i in range(n):
        for j in range(m):
            q = [(i + R(.04, .2), j + R(.04, .2)), (i + R(.8, .96), j + R(.04, .2)), (i + R(.8, .96), j + R(.8, .96)), (i + R(.04, .2), j + R(.8, .96))]; g.add([f(a / n * U, b / m * Vv) for a, b in q], [(0, 1, 2, 3)], col=teinte(MOSA[rnd.integers(len(MOSA))], .1), rough=.28)
def fut(g, x, z, h, r=.27): g.cyl((x, 0, z), (x, h, z), r, n=14, caps=False, col='#5a4c40', rough=.9); mosaique(g, lambda u, v: (x + (r + .008) * math.sin(u), v, z + (r + .008) * math.cos(u)), 2 * pi, h, 10, int(h / .20))
def chaise(g, x, z, a):
    q = Geo(); K = dict(col='#8d9296', rough=.35, metal=.7); [q.tube([(s * .2, 0, .2), (s * .2, .45, .18), (s * .19, .46, -.18), (s * .17, .95, -.26)], .012, 5, **K) for s in (1, -1)]; [q.tube([(s * .2, 0, -.24), (s * .2, .45, .05)], .012, 5, **K) for s in (1, -1)]; q.box((0, .47, 0), (.42, .05, .40), .02, col='#4a5a58', rough=.7); q.lathe([(-.012, .02), (-.012, .19), (.012, .19), (.012, .02)], 12, 'z', at=(0, .80, -.235), col='#6f8a84', rough=.7); g.join(q, m=ry(a), at=(x, 0, z))
def nappe(g, x, z, r, c, h=.76):
    g.cyl((x, 0, z), (x, h - .02, z), .06, n=6, col='#5a5048'); n = 20; V = [(x, h, z)]; F = [(0, i + 1, i) if i < n else (0, 1, n) for i in range(1, n + 1)]
    for y, k, o in ((h, 1, 0), (h - .30, 1.05, .05), (h - .46, 1.08, .09)): V += [(x + (r * k + o * math.sin(i * 2.6)) * math.cos(i / n * 2 * pi), y, z + (r * k + o * math.sin(i * 2.6)) * math.sin(i / n * 2 * pi)) for i in range(n)]
    for j in range(2): F += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for i in range(n)]
    g.add(V, F, col=c, rough=.9); g.add(np.array(V) - [0, .01, 0], [f[::-1] for f in F[n:]], col=hexc(c) * .6, rough=.9)
def cantine():
    g = Geo(); W, D, h = 26, 15, 3.6; g.box((0, .10, 0), (W + 1, .2, D + 1), .02, col='#a8643e', rough=.6, em=0)
    for i in range(6):
        for z in (-6.8, 0, 6.8): fut(g, -W / 2 + .8 + i * (W - 1.6) / 5, z, h + (1.5 if z == 0 else 0))
    f = 1.55; tolee(g, -W / 2 - .9, W / 2 + .9, -D / 2 - 1.3, D / 2 + 1.3, h, f + .1, '#8d8f90')
    for z, y in ((-6.8, h - .1), (6.8, h - .1), (0, h + f - .15)): g.box((0, y, z), (W + 1.4, .22, .14), .01, col='#a8705c', rough=.7, em=BOIS)
    for i in range(12): x = -W / 2 - .3 + i * (W + .6) / 11; [g.cyl((x, h - .12, s * (D / 2 + 1.1)), (x, h + f - .1, 0), .06, n=4, caps=False, col='#a8705c', rough=.7) for s in (1, -1)]
    T_ = [(-9.6, 3.6, '#234a9c'), (-4.6, 3.9, '#234a9c'), (.4, 3.5, '#1f7a4a'), (5.6, 3.8, '#234a9c'), (10, 3.6, '#a02c24'), (-9.4, -3.2, '#234a9c'), (-4.4, -3.5, '#1f7a4a'), (5.4, -3.2, '#234a9c')]
    for x, z, c in T_: nappe(g, x, z, 1.05, c, .96); [chaise(g, x + 1.55 * math.sin(a), z + 1.55 * math.cos(a), a + pi) for a in np.arange(4) * pi / 2 + R(0, 1)]; [g.lathe([(0, .02), (.01, .11), (.03, .13), (.028, .10), (.02, .02)], 12, 'y', at=(x + R(-.5, .5), .97, z + R(-.5, .5)), col='#e9e4d8', rough=.3) for _ in range(3)]; g.cyl((x, .96, z), (x, 1.22, z), .035, .02, n=8, col='#9fc4d8', rough=.1)
    for y in (0,): [g.V.__setitem__(i, v) for i, v in ()]
    g.box((-W / 2 - 1.9, 1.5, 6.2), (3.2, 3.0, 3.6), .02, col='#1f4fa0', rough=.6, em=TOLE); g.box((-W / 2 - 1.9, 3.08, 6.2), (3.7, .12, 4.2), .02, col='#8a5a44', rough=.7, em=TOLE); g.box((-W / 2 - 1.9, 1.75, 8.02), (2.2, 1.1, .04), 0, col='#181c22'); g.box((-W / 2 - 1.9, 1.16, 8.2), (2.5, .06, .5), .01, col='#7a5a3a', rough=.7, em=BOIS)
    g.box((9.6, .75, -5.6), (6, 1.1, .7), .02, col='#e6dfcf', rough=.8); mosaique(g, lambda u, v: (6.6 + u, .22 + v, -5.24), 6, 1.05, 26, 5); [ell(g, (7.4 + i * 1.1, 1.45, -5.6), (.32, .18, .32), 14, 7, col='#b9bcbe', rough=.25, metal=.8) for i in range(5)]
    return g
def stand():
    """Vendeuse à emporter : comptoir en éclats de carrelage, bâche bleue sur piquets."""
    g = Geo(); g.box((0, .52, 0), (5.6, 1.04, .22), .01, col='#cfc6b4', rough=.85); mosaique(g, lambda u, v: (-2.8 + u, .04 + v, .118), 5.6, .92, 26, 5); g.box((0, 1.07, -.05), (5.9, .07, .55), .02, col='#d9d2c2', rough=.6); g.box((-2.75, .52, -1.2), (.2, 1.04, 2.4), .01, col='#cfc6b4', rough=.85)
    P = [(-3, 2.5, .5), (0, 2.65, .55), (3, 2.45, .5), (-3, 2.9, -2.6), (0, 3.0, -2.6), (3, 2.85, -2.6)]; deux(g, [(x, y + .05 * math.sin(i * 2.1), z) for i, (x, y, z) in enumerate(P)], [(0, 1, 4, 3), (1, 2, 5, 4)], col='#2f62a8', rough=.8); [g.tube([(x, 0, z), (x + R(-.04, .04), y * .5, z), (x, y, z)], .035, 6, col='#7a5c3e', rough=.95) for x, y, z in P]
    for i, (x, c) in enumerate(((-2.1, '#b9bcbe'), (-1.1, '#8a2c24'), (.1, '#b9bcbe'), (1.2, '#d8d5cc'), (2.2, '#b9bcbe'))): g.lathe([(0, .02), (0, .20), (.05, .24), (.24, .25), (.26, .27), (.27, .20), (.33, .05), (.36, .02)], 16, 'y', at=(x, 1.10, -.1), col=c, rough=.28, metal=.6 if i % 2 == 0 else 0)
    g.box((.6, .4, -1.9), (3, .06, .7), .01, col='#6b4a30', rough=.9, em=BOIS); [g.box((.6 + s * 1.3, .2, -1.9), (.06, .4, .6), 0, col='#5a3f28') for s in (1, -1)]; [g.lathe([(0, .02), (0, .22), (.25, .30), (.26, .27), (.05, .2)], 14, 'y', at=(-.4 + i * .8, .44, -1.9), col=['#c23a2a', '#2f7fc0', '#e0a030'][i], rough=.45) for i in range(3)]; return g
def colore():
    """Pavillon jaune : bandeau vert d'eau, doubles poteaux roses en U, plinthe carrelée."""
    g = Geo(); W, D, H = 20, 13, 4.3; J = dict(col='#e0a92a', rough=.9, em=ECAILLE); g.box((0, .3, 0), (W + 2, .6, D + 2), .02, col='#b9ac98', rough=.9, em=BETON); g.box((0, .6 + H / 2, -1), (W - 1, H, D - 3), 0, **J); g.box((0, 1.4, -1), (W - .9, 1.6, D - 2.9), 0, col='#d8cba8', rough=.35, em=0)
    g.box((0, .6 + H + .5, 0), (W + 1.6, 1.0, D + 1.6), .03, col='#4f9c84', rough=.88, em=PLATRE); g.box((0, .6 + H + 1.6, -.6), (W - 1, 1.4, D - 2), 0, **J); g.box((0, .6 + H + 2.35, -.6), (W, .16, D - 1), .02, col='#8a4a38', rough=.8)
    def paire(q, x):
        for s in (1, -1): q.cyl((x + s * .42, 0, 0), (x + s * .42, 6.9, 0), .24, n=14, col='#d0566a', rough=.7, em=PLATRE)
        P = [(x + .42 * math.cos(a), 2.6 + .42 * math.sin(a), 0) for a in np.linspace(pi, 2 * pi, 9)]; q.tube(P, .22, 10, col='#d0566a', rough=.7)
    for i in range(4): q = Geo(); paire(q, 0); g.join(q, at=(-9 + i * 6, 0, D / 2 + .3))
    for s in (1, -1): q = Geo(); paire(q, 0); g.join(q, m=ry(pi / 2), at=(s * (W / 2 + .3), 0, -3)); q = Geo(); [(q.box((a, 3.3, .02), (3.4, 1.1, .06), 0, col='#1a2420', rough=.4), [q.box((a - 1.6 + j * .4, 3.3, .08), (.05, 1.1, .05), 0, col='#23302a') for j in range(9)]) for a in (-2.6, 2.6)]; g.join(q, m=ry(s * pi / 2), at=(s * (W / 2 - .5), 0, -1))
    for x in (-6, 6): vitre(g, x, 3.2, D / 2 - 2.48, 3, 1.4, 4); [g.box((x - 1.4 + j * .35, 3.2, D / 2 - 2.38), (.03, 1.4, .03), 0, col='#e9e4d6') for j in range(9)]
    porte(g, -.6, .6, D / 2 - 2.5, 1.1, 2.4, '#7a4a2c'); porte(g, .6, .6, D / 2 - 2.5, 1.1, 2.4, '#7a4a2c'); marches(g, 0, D / 2 + 2.6, 6, .6, 4, .4, col='#a89c8a', rough=.9, em=BETON); g.box((4.6, .95, D / 2 + .6), (1.6, .7, .9), .02, col='#4f9c84', rough=.7); return g

# ------------------------------------------------------------ mobilier du campus
def banc():   # banc de béton du jardin
    g = Geo(); B = dict(col='#8d8478', rough=.95, em=MOUSSE); g.box((0, .46, 0), (2.2, .10, .55), .02, **B); [g.prof([(-.42, 0), (.34, 0), (.30, .42), (-.18, .46), (-.34, 1.05), (-.52, 1.02)], .14, .02, s * .95, **B) for s in (1, -1)]
    for y, z in ((.66, -.27), (.92, -.38)): g.box((0, y, z), (2.0, .16, .08), .02, m=None, **B)
    return g
def guerite():
    """Cabine blanche et barrière levante, le bras dressé."""
    g = Geo(); W = dict(col='#e4e2da', rough=.5); g.box((0, .08, 0), (2.3, .16, 2.3), .02, col='#9a9286', rough=.9, em=BETON); g.box((0, 1.35, 0), (1.9, 2.4, 1.9), .03, **W); g.box((0, 2.62, 0), (2.4, .14, 2.4), .03, **W)
    for a in range(4): q = Geo(); vitre(q, 0, 1.75, .96, 1.2, .8, 2, cadre='#c9cacb'); g.join(q, m=ry(a * pi / 2))
    g.box((2.2, .55, 0), (.36, 1.1, .36), .03, col='#d9a52a', rough=.5); q = Geo()
    for i in range(12): q.box((0, i * .5 + .25, 0), (.12, .5, .07), 0, col='#c2331f' if i % 2 else '#e9e4d6', rough=.5)
    g.join(q, m=rz(-.32), at=(2.2, 1.0, .22)); return g
def arche_jardin():
    g = Geo(); [g.cyl((s * 4.4, 0, 0), (s * 4.4, 4.6, 0), .09, n=8, col='#3f6a4a', rough=.5, metal=.4) for s in (1, -1)]; g.box((0, 4.0, 0), (9, 1.35, .10), .01, col='#e2dfd2', rough=.6); [g.box((0, y, 0), (9.1, .06, .14), 0, col='#3f6a4a') for y in (3.3, 4.7)]
    for s in (1, -1): g.box((s * 4.4, .3, 0), (.7, .6, .7), .03, col='#cfc8b8', rough=.9, em=BETON)
    return g
def ashoka():
    """Arbre à mât : colonne de longues feuilles tombantes."""
    g = Geo(); H = 11; g.tube([(0, -.3, 0), (.04, H * .5, 0), (0, H, .02)], [.16, .10, .02], 6, col='#5d4a37', rough=.95, em=30); g.lathe([(.5, .05), (1.2, .62), (H * .5, .42), (H * .97, .03)], 8, 'y', col='#22391a', rough=.95)
    for i in range(560):
        v = R(0, 1) ** .85; y = .7 + v * (H - .6); r = (1.15 * (1 - v) ** .72 + .10) * R(.55, 1.05); a = R(0, 2 * pi); u = np.array([math.cos(a), 0, math.sin(a)]); t = np.array([-u[2], 0, u[0]]); L = R(.55, 1.0); w = R(.10, .17); b = np.array([0, y, 0]) + u * r; m = b + u * .14 + [0, -L * .45, 0]; e = b + u * .10 + [0, -L, 0]; c = teinte('#3f6a26' if R() < .7 else '#5f8a34', .22) * (.6 + .4 * r)
        g.add([b, m - t * w, e, m + t * w + u * .03], [(0, 1, 2, 3)], col=c, rough=.7, em=7)
    return g

# ------------------------------------------------------------ échangeur
def mat():
    """Grand mât d'éclairage à couronne."""
    g = Geo(); K = dict(col='#a9adaf', rough=.4, metal=.6); g.cyl((0, 0, 0), (0, .6, 0), .55, .5, 14, col='#a39a8c', rough=.9, em=BETON); H = 26; g.cyl((0, .5, 0), (0, H, 0), .30, .13, 12, caps=False, **K); g.lathe([(H - .5, .3), (H - .5, .95), (H - .38, .95), (H - .38, .3)], 20, 'y', **K)
    for i in range(10): a = i * 2 * pi / 10; q = Geo(); q.box((0, 0, 0), (.42, .16, .34), .02, col='#4a4d50', rough=.5, metal=.4); q.box((0, -.09, .02), (.36, .02, .28), 0, col='#fff0d0', em=6); g.join(q, m=ry(pi / 2 - a) @ rx(-.35), at=(1.05 * math.cos(a), H - .55, 1.05 * math.sin(a)))
    return g
def cadre_vide():
    """Panneau publicitaire sans affiche : deux cadres rouillés sur un gros poteau, bras en V."""
    g = Geo(); K = dict(col='#8d8f8c', rough=.6, metal=.4); H = 9; g.cyl((0, 0, 0), (0, H, 0), .45, .40, 14, col='#a8a49a', rough=.7, metal=.2); W, h = 12, 4
    for s in (1, -1):
        z = s * 1.9; [g.box((0, H + y, z), (W, .14, .14), 0, **K) for y in (0, h / 2, h)]; [g.box((x, H + h / 2, z), (.11, h, .11), 0, **K) for x in np.linspace(-W / 2, W / 2, 7)]; [g.cyl((x, H + (0 if i % 2 else h), z), (x + 2, H + (h if i % 2 else 0), z), .035, n=4, caps=False, **K) for i, x in enumerate(np.linspace(-W / 2, W / 2 - 2, 6))]; [g.cyl((0, H - .8, 0), (x, H, z), .09, n=6, **K) for x in (-4, 4)]
    [g.cyl((x, H + y, -1.9), (x, H + y, 1.9), .05, n=4, caps=False, **K) for x in (-6, -2, 2, 6) for y in (0, h)]; return g
def cadre_haut():
    """Cadre vertical étroit, double, sur poteau court."""
    g = Geo(); K = dict(col='#9a9c98', rough=.6, metal=.4)
    for z in (-.5, .5): [g.box((x, 5.2, z), (.16, 8, .16), .01, **K) for x in (-1.6, 1.6)]; [g.box((0, y, z), (3.2, .12, .12), 0, **K) for y in (1.4, 3.3, 5.2, 7.1, 9.1)]; [g.cyl((-1.6, y, z), (1.6, y + 1.9, z), .04, n=4, caps=False, **K) for y in (1.4, 5.2)]
    [g.box((x, y, 0), (.10, .10, 1.0), 0, **K) for x in (-1.6, 1.6) for y in (1.4, 5.2, 9.1)]; g.box((0, .6, 0), (.7, 1.6, .7), .04, col='#a39a8c', rough=.9, em=BETON); return g
def gabarit(L=9.4):
    """Portique de hauteur limitée, rayé rouge et blanc."""
    g = Geo()
    for s in (1, -1): [g.cyl((s * L / 2, i * .5, 0), (s * L / 2, i * .5 + .5, 0), .09, n=8, caps=False, col='#c2331f' if i % 2 else '#e9e4d6', rough=.5) for i in range(10)]
    n = 14; [g.cyl((-L / 2 + i * L / n, 5.0, 0), (-L / 2 + (i + 1) * L / n, 5.0, 0), .10, n=8, col='#c2331f' if i % 2 else '#e9e4d6', rough=.5) for i in range(n)]; g.lathe([(-.02, .02), (-.02, .42), (.02, .42), (.02, .02)], 18, 'z', at=(0, 5.0, .14), col='#c2331f', rough=.5); g.lathe([(0, .0), (.03, .30), (.03, .0)], 18, 'z', at=(0, 5.0, .14), col='#f0ece0', rough=.5); return g
def potence():
    """Mât du panneau de direction Calavi / Ouidah."""
    g = Geo(); K = dict(col='#8d9296', rough=.45, metal=.5); g.cyl((0, 0, 0), (0, 7.2, 0), .16, .13, 12, **K); g.box((0, .15, 0), (.7, .3, .7), .03, col='#a39a8c', rough=.9, em=BETON); g.box((0, 6.7, 0), (6.6, .12, .12), .01, **K); g.box((0, 6.0, .1), (6.9, 1.7, .06), .01, col='#e4e2da', rough=.5); [g.box((s * 1.72, 6.0, .02), (3.3, 1.55, .04), 0, col='#8b9194', metal=.4) for s in (1, -1)]; return g
def fontaine():
    g = Geo(); g.lathe([(0, 2.6), (.55, 2.6), (.62, 2.7), (.62, 2.45), (.35, 2.35), (.35, 0)], 32, 'y', col='#e4e6e4', rough=.6, em=PLATRE); g.lathe([(.44, 0), (.44, 2.36)][::-1], 32, 'y', col='#4a93b0', rough=.06); g.lathe([(.3, .5), (1.0, .28), (1.5, .24), (1.6, 1.0), (1.72, 1.1), (1.68, .9), (1.6, .2), (2.2, .12), (2.35, .5), (2.42, .45), (2.38, .02)], 24, 'y', col='#dfe2e0', rough=.6, em=PLATRE); [g.box((2.63 * math.sin(a), .3, 2.63 * math.cos(a)), (.3, .3, .06), 0, m=None, col='#2f7fb0') for a in ()]; return g
def brut():
    """Grande bâtisse de béton inachevée, toit plat bordé de poutres."""
    g = Geo(); W, D, H = 34, 20, 5.2; B = dict(col='#8f8779', rough=.95, em=MOUSSE); g.box((0, H, 0), (W, .35, D), .02, col='#857b6c', rough=.97, em=BETON)
    for i in range(6): x = -W / 2 + i * W / 5; g.box((x, H + .32, 0), (.35, .5, D), .02, **B); [g.box((x, H / 2, z), (.45, H, .45), .02, **B) for z in (-D / 2 + .3, 0, D / 2 - .3)]
    for z in (-D / 2, 0, D / 2): g.box((0, H + .32, z), (W, .5, .35), .02, **B)
    g.box((-4, H / 2, -1.5), (W - 8, H, D - 6), 0, col='#8a8072', rough=.96, em=BETON); [g.box((x, 2.4, D / 2 - 4.42), (2.4, 1.7, .1), 0, col='#1f1b18') for x in (-14, -9, -4, 1, 6)]
    for s in (1, -1): q = Geo(); [q.box((a, 2.4, .02), (2.2, 1.6, .1), 0, col='#1f1b18') for a in (-4, 1)]; g.join(q, m=ry(s * pi / 2), at=(-4 + s * (W - 8) / 2, 0, -1.5))
    g.box((11, H + 2.0, 4), (6, 3.0, 5), 0, col='#958b7c', rough=.95, em=MOUSSE); g.box((11, H + 3.6, 4), (7, .25, 6), .02, **B); g.box((11, H + 1.9, 6.55), (1.3, 2.2, .1), 0, col='#211c19'); [g.cyl((x, H + .2, z), (x + R(-.1, .1), H + R(.9, 1.6), z), .02, n=4, col='#6b3d2a') for x in np.linspace(-16, 16, 9) for z in (-D / 2 + .2, D / 2 - .2)]; eclats(g, -14, 14, .3, 4.6, D / 2 - 4.48, 30, ('#6d6459', '#a39a8a', '#5d554a')); return g
def halles():
    """Longue rangée de commerces rouge et blanc sous un toit de tôle."""
    g = Geo(); n, p = 8, 4.4; W = n * p; g.box((0, 2.0, -4), (W, 4, 8), 0, col='#e0d8c8', rough=.9, em=PLATRE); g.box((0, 3.6, .15), (W + .4, 1.1, .4), .03, col='#b8332a', rough=.8, em=PLATRE)
    for i in range(n + 1): g.box((-W / 2 + i * p, 1.8, .1), (.4, 3.6, .5), .02, col='#b8332a' if i % 2 else '#e4dccc', rough=.85)
    for i in range(n):
        x = -W / 2 + (i + .5) * p; g.box((x, 1.45, .02), (p - .8, 2.7, .08), 0, col=['#7d8488', '#2f5f8a', '#8a8f92', '#3f6a4a'][i % 4], rough=.5, metal=.3, em=TOLE) if i % 3 else (g.box((x, 1.45, .02), (p - .8, 2.7, .06), 0, col='#1c1816'), [g.box((x - 1.2 + j * .6, .5 + R(0, .2), .35), (.5, R(.6, 1.1), .5), .02, col=teinte(['#c2331f', '#2f7fc0', '#e0a030', '#e9e4d6'][rnd.integers(4)], .1)) for j in range(5)])
        g.box((x, 3.6, .37), (p - 1.0, .6, .03), 0, col=['#e9c23a', '#f0ece0', '#2f7fb0', '#f0ece0'][i % 4], rough=.6)
    tolee(g, -W / 2 - .5, W / 2 + .5, -8.8, .6, 4.1, 1.5, '#a34a3a'); return g

# ------------------------------------------------------------ les ânes du campus
def anes(pk):
    sys.argv = [sys.argv[0], SORTIE, 'aucun']; import build_faune as fa; fa.pk = pk; fa.FL = fa.FR = fa.HL = fa.HR = fa.OR = fa.QU = 0; H_ = hexc
    def pelage(P, N, brun, blanc):
        k = fa.lisse(.70, .92, P[:, 1] + .10 * fa.bruit(P, 5)); c = fa.melange(P, H_(blanc), H_(brun), k); return c * (1 + .07 * fa.bruit(P, 22))[:, None]
    def tete(c, x, o, brun):   # tête lourde, museau clair, longues oreilles
        ox, oy, oz = o; c.tb([(ox, oy, oz, .125), (ox, oy - .12, oz + .20, .098), (ox, oy - .27, oz + .38, .066), (ox, oy - .31, oz + .44, .064)], 5, .8)
        return lambda x: (fa.oreille(x, ((.055, oy + .08, oz - .05), (.06, .0, .01), (.03, .27, -.05)), [(-.45, 0), (-.6, .45), (-.1, 1.1), (.5, .5), (.45, 0)], .007, brun, '#c9b8a4', .45), fa.yeux(x, (.092, oy - .02, oz + .10), .020))
    # debout
    c = fa.Corps(); c.el((0, .92, -.44), (.22, .245, .29)); c.el((0, .87, -.02), (.245, .27, .46)); c.el((0, .92, .38), (.205, .26, .27)); c.tb([(0, 1.0, .44, .19), (0, 1.18, .70, .125), (0, 1.32, .86, .105)], 6, .72); f = tete(c, None, (0, 1.36, .90), '#7a5a42')
    c.pattes([(.12, .84, .40, .11), (.12, .58, .41, .062), (.115, .36, .41, .046), (.115, .15, .40, .029), (.115, .06, .43, .038)], [(.12, .86, -.50, .15), (.13, .60, -.43, .08), (.12, .39, -.57, .046), (.115, .17, -.53, .030), (.115, .06, -.50, .038)]); P, F = c.maille(.014, 3600, 6); x = c.x; f(x); fa.queue(x, [(0, 1.02, -.70), (0, .84, -.80), (0, .62, -.80)], [.026, .018, .014], '#6b4c36', ((0, .62, -.80), .26, .035, '#2a1f18')); fa.sabots(x, [(.115, .435), (.115, -.495)], .042, .05)
    [x.box((0, 1.13 + t * .33, .44 + t * .40), (.028, .10, .07), .006, 1, col='#2c211a', rough=1) for t in np.linspace(0, 1, 14)]
    def p1(P, N): d = pelage(P, N, '#7d5c46', '#d9cbb6'); return fa.teinte(d, P, (0, 1.05, 1.36), (.10, .10, .12), '#e6dccb', .5)
    fa.sortie('uc_ane1', P, F, p1, x, .92)
    # couché, pattes repliées
    c = fa.Corps(); c.el((0, .30, -.46), (.27, .27, .33)); c.el((.02, .28, .0), (.29, .27, .50)); c.el((0, .33, .40), (.23, .27, .28)); c.tb([(0, .42, .46, .19), (0, .62, .68, .125), (0, .78, .82, .105)], 6, .74); f = tete(c, None, (0, .82, .86), '#8a5a40')
    for s in (1, -1): c.tb([(s * .15, .24, .42, .10), (s * .20, .13, .74, .062), (s * .19, .075, .98, .045), (s * .12, .05, .74, .034), (s * .10, .05, .58, .036)]); c.tb([(s * .20, .26, -.50, .16), (s * .34, .16, -.16, .085), (s * .36, .07, -.02, .05), (s * .38, .05, -.34, .034), (s * .38, .05, -.46, .038)])
    P, F = c.maille(.014, 3600, 6); P[:, 1] = np.maximum(P[:, 1], .004); x = c.x; f(x); fa.queue(x, [(0, .40, -.76), (.10, .16, -.90), (.24, .05, -.94)], [.026, .02, .014], '#8a5a40', ((.24, .07, -.94), .06, .04, '#2a1f18')); [x.box((0, .56 + t * .34, .48 + t * .32), (.028, .10, .07), .006, 1, col='#5a3a28', rough=1) for t in np.linspace(0, 1, 13)]
    def p2(P, N): k = fa.lisse(.20, .40, P[:, 1] + .10 * fa.bruit(P, 4)); d = fa.melange(P, H_('#e9ddca'), H_('#9a6448'), k) * (1 + .07 * fa.bruit(P, 22))[:, None]; return fa.teinte(d, P, (0, .51, 1.32), (.10, .10, .12), '#efe6d8', .5)
    fa.sortie('uc_ane0', P, F, p2, x, .92)

if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'uc_portail': (portail, 14, 1.4, 1.2), 'uc_muret': (muret, 8, .6, 0), 'uc_monument': (monument, 16, 1.2, 0), 'uc_droit': (droit, 14, 2.2, 1.6), 'uc_lettres': (lettres, 10, 1.6, 0), 'uc_enseignant': (enseignant, 12, 1.8, 2.2), 'uc_unesco': (unesco, 12, 1.6, 2.4), 'uc_residence': (residence, 12, 1.6, 0), 'uc_rectorat': (rectorat, 12, 1.6, 2.6), 'uc_faucon': (faucon, 12, 1.8, 2.6),
         'uc_cantine': (cantine, 10, 1.4, 3.), 'uc_stand': (stand, 12, .8, 0), 'uc_colore': (colore, 14, 1.6, 1.8), 'uc_banc': (banc, 12, .4, 0), 'uc_guerite': (guerite, 10, .8, 0), 'uc_arche': (arche_jardin, 0, 1, 0), 'uc_ashoka': (ashoka, 0, 1, 0), 'uc_arbre0': (lambda: feuillu(0), 8, 1.2, 0), 'uc_arbre1': (lambda: feuillu(1), 8, 1.2, 0),
         'uc_roseau': (roseau, 0, 1, 0), 'ec_mat': (mat, 0, 1, 0), 'ec_cadre': (cadre_vide, 0, 1, 0), 'ec_cadre2': (cadre_haut, 0, 1, 0), 'ec_gabarit': (gabarit, 0, 1, 0), 'ec_potence': (potence, 0, 1, 0), 'ec_fontaine': (fontaine, 14, .6, 0), 'ec_brut': (brut, 12, 2, 2.6), 'ec_halles': (halles, 12, 1.6, 2.4), 'ec_lampe': (lampe, 0, 1, 0)}
    PEINT = {'uc_monument': gris_pierre, 'uc_arbre0': ram(4.4), 'uc_arbre1': ram(5.6)}
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d or 1, floor=.42, coupe=c, peint=PEINT.get(k))
    if not SEUL or 'anes' in SEUL: anes(pk)
    pk.save(SORTIE + '/calavi')
