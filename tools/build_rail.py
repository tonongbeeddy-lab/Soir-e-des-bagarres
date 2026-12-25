"""TGV, gares, caténaires et dirigeable, modelés dans Blender. Usage : python tools/build_rail.py <sortie> [noms]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
OUT = sys.argv[1]; ONLY = sys.argv[2:]; pk = Pack(); JOBS = []
def job(**k): return lambda f: JOBS.append((f, k)) or f
BL = dict(col='#eceff1', rough=.18, metal=.12); NO = dict(col='#0e1013', rough=.12, metal=.35); GR = dict(col='#8e969d', rough=.45, metal=.6); FO = dict(col='#24272b', rough=.7, metal=.4); VI = dict(col='#0b1014', rough=.05, metal=.55)
VERT, JAUNE, ROUGE = '#0a7a43', '#f2c417', '#c9202b'
def quad(g, a, b, c, d, **k): g.add([a, b, c, d], [(0, 1, 2, 3)], **k)
def bogie(g, z):
    g.box((0, .52, z), (1.9, .22, 2.7), .05, **FO)
    for s in (1, -1):
        g.box((s * 1.02, .62, z), (.18, .26, 2.9), .05, **FO)
        for q in (-1.05, 1.05): g.lathe([(-.06, .01), (-.05, .40), (-.06, .46), (.05, .46), (.07, .49), (.09, .46), (.07, .38), (.05, .01)], 20, 'x', at=(s * .76, .46, z + q), col='#6f757b', metal=.9, rough=.35); g.cyl((s * 1.0, .46, z + q), (s * 1.16, .46, z + q), .15, n=10, **GR)
        g.cyl((s * 1.05, .75, z), (s * 1.05, 1.02, z), .17, n=10, **FO)
# section de caisse : (demi-largeur, hauteur)
SEC = [(0, 1.0), (1.18, 1.0), (1.40, 1.12), (1.46, 1.45), (1.47, 2.05), (1.47, 2.95), (1.42, 3.35), (1.24, 3.72), (.86, 3.93), (0, 4.0)]
def caisse(g, z0, z1, peint, n=1):
    zs = np.linspace(z0, z1, n + 1)
    for a, b in zip(zs[:-1], zs[1:]):
        for i in range(len(SEC) - 1):
            (x0, y0), (x1, y1) = SEC[i], SEC[i + 1]
            for s in (1, -1):
                q = [(s * x0, y0, a), (s * x1, y1, a), (s * x1, y1, b), (s * x0, y0, b)]; quad(g, *(q if s > 0 else q[::-1]), **peint(i, (a + b) / 2))
def bouts(g, z, s): P = [(x, y, z) for x, y in SEC[1:-1]]; P = P + [(-x, y, z) for x, y, z in P[::-1]]; g.add(P, [tuple(range(len(P)))[::(1 if s > 0 else -1)]], **FO)
def soufflet(g, z): g.box((0, 2.35, z), (2.3, 2.6, .5), .1, col='#1b1c1f', rough=.95)

@job(ao=26, dist=2.4, ground=True)
def tgv_voiture():
    g = Geo(); L = 9.0
    def p(i, z): return dict(BL) if i in (3, 4, 5, 6) else FO if i < 1 else dict(col='#c9ced2', rough=.3, metal=.3) if i > 6 else dict(col='#9aa2a9', rough=.3, metal=.4)
    caisse(g, -L, L, p, 10); [bouts(g, s * L, s) for s in (1, -1)]; [soufflet(g, s * (L + .2)) for s in (1, -1)]
    for s in (1, -1):
        X = s * 1.476
        def q(y0, y1, a, b, dx=0, **k): P = [(X + s * dx, y0, a), (X + s * dx, y1, a), (X + s * dx, y1, b), (X + s * dx, y0, b)]; quad(g, *(P if s > 0 else P[::-1]), **k)
        q(2.08, 2.92, -7.0, 7.0, .002, **VI)
        for i in range(10): z = -6.3 + i * 1.4; g.box((X + s * .004, 2.5, z), (.012, .70, 1.12), .004, col='#6f665a', rough=.06, metal=.2, em=8); g.box((X + s * .008, 2.5, z - .70), (.012, .84, .07), 0, **NO)
        for k, (y, c) in enumerate(((1.86, VERT), (1.76, JAUNE), (1.66, ROUGE))): q(y - .045, y + .045, -L, L, .003, col=c, rough=.25)
        for z in (-8.05, 8.05): g.box((X + s * .004, 2.22, z), (.03, 2.1, .92), .02, col='#d7dbde', rough=.25, metal=.2); g.box((X + s * .02, 2.62, z), (.02, .85, .46), .02, **VI); g.box((X + s * .022, 2.0, z + .32), (.03, .26, .05), .01, **GR); g.box((X + s * .06, 1.08, z), (.22, .05, .9), .01, **FO)
        g.text('TGV BÉNIN', .34, .02, bold=.006, m=ry(s * math.pi / 2), at=(X + s * .012, 3.14, 0), col='#0c4f8c', rough=.3)
        g.text('1', .5, .02, bold=.01, m=ry(s * math.pi / 2), at=(X + s * .014, 1.38, 6.9), col=JAUNE, rough=.3)
    for z in (-5, 0, 5): g.box((0, 4.02, z), (1.6, .20, 2.3), .06, 2, col='#aeb5ba', rough=.5, metal=.4); [g.box((0, 4.13, z - .8 + j * .4), (1.3, .02, .26), 0, **FO) for j in range(5)]
    g.cyl((.9, 4.04, -L), (.9, 4.04, L), .05, n=6, **FO); [g.box((0, .85, z), (2.3, .5, 2.6), .06, **FO) for z in (-2.4, 0.9)]; bogie(g, -7.0); bogie(g, 7.0); return g

@job(ao=26, dist=2.4, ground=True)
def tgv_motrice():  # nez vers +z
    g = Geo(); z0, z1 = -11.0, 5.0
    def p(i, z): return FO if i < 1 else (dict(BL) if i in (3, 4, 5, 6) else dict(col='#c9ced2', rough=.3, metal=.3) if i > 6 else dict(col='#9aa2a9', rough=.3, metal=.4))
    caisse(g, z0, z1, p, 8); bouts(g, z0, -1); soufflet(g, z0 - .2)
    # nez : sections qui s'abaissent vers l'avant
    T_ = np.linspace(0, 1, 22); R = []
    for t in T_:
        z = z1 + 6.4 * t; top = 4.0 - 2.35 * t ** 1.75; bas = 1.0 - .42 * min(1, t * 2.2) + .30 * max(0, t - .88) / .12; w = 1 - .42 * t ** 3.2 - .25 * max(0, t - .9) / .1; R.append([(x * w * (1 - .16 * t * (y > 2.4)), bas + (y - 1.0) / 3.0 * (top - bas), z) for x, y in SEC])
    for a, b, t in zip(R[:-1], R[1:], (T_[:-1] + T_[1:]) / 2):
        for i in range(len(SEC) - 1):
            if i < 1: k = FO
            elif .16 < t < .50 and i in (6, 7, 8): k = VI
            elif i >= 6 and t > .08: k = NO
            elif i >= 4 and t > .30: k = NO
            elif t > .70 and i > 1: k = NO
            else: k = BL if i > 2 else dict(col='#9aa2a9', rough=.3, metal=.4)
            for s in (1, -1): q = [(s * a[i][0], *a[i][1:]), (s * a[i + 1][0], *a[i + 1][1:]), (s * b[i + 1][0], *b[i + 1][1:]), (s * b[i][0], *b[i][1:])]; quad(g, *(q if s > 0 else q[::-1]), **k)
    P = R[-1][1:-1]; P = P + [(-x, y, z) for x, y, z in P[::-1]]; g.add(P, [tuple(range(len(P)))], **NO)
    for s in (1, -1):
        X = s * 1.476
        for k, (y, c) in enumerate(((1.86, VERT), (1.76, JAUNE), (1.66, ROUGE))): g.box((X + s * .002, y, (z0 + z1) / 2), (.008, .09, z1 - z0), 0, col=c, rough=.25)
        for i in range(4): g.box((X, 2.75, -9.2 + i * 2.6), (.03, 1.0, 1.7), .02, **FO); [g.box((X + s * .02, 2.38 + j * .15, -9.2 + i * 2.6), (.03, .05, 1.6), 0, **GR) for j in range(6)]
        g.box((X + s * .004, 2.3, 3.6), (.03, 2.1, .8), .02, col='#d7dbde', rough=.25, metal=.2); g.box((X + s * .02, 2.75, 3.6), (.02, .7, .5), .02, **VI); g.text('TGV BÉNIN', .62, .02, bold=.012, m=ry(s * math.pi / 2), at=(X + s * .012, 2.58, 1.15 if s > 0 else 1.15), col='#0c4f8c', rough=.3); g.text('1960', .42, .02, bold=.008, m=ry(s * math.pi / 2), at=(X + s * .012, 1.33, -9.6), col='#fff', rough=.3)
        # phares
        g.box((s * .74, 1.50, z1 + 5.72), (.42, .16, .5), .06, 2, m=None, col='#fff4dc', rough=.05, em=1); g.box((s * .74, 1.70, z1 + 5.45), (.40, .08, .5), .03, 2, col='#ff2a1c', rough=.1, em=2)
    g.box((0, .55, z1 + 5.2), (1.9, .34, 1.8), .12, 2, **FO)
    for z in (-7.5, -1): g.box((0, 4.02, z), (1.7, .22, 3.6), .06, 2, col='#aeb5ba', rough=.5, metal=.4); [g.lathe([(0, .5), (.03, .5)], 18, 'y', at=(0, 4.12, z + q), **FO) for q in (-1.1, 0, 1.1)]
    # pantographe
    for s in (1, -1): g.cyl((s * .45, 4.15, -4.6), (s * .3, 4.75, -3.6), .035, n=6, **GR); g.cyl((s * .3, 4.75, -3.6), (s * .5, 5.42, -4.7), .03, n=6, **GR)
    g.box((0, 5.45, -4.7), (1.7, .05, .12), .01, col='#3a3d40', metal=.6); g.box((0, 5.45, -4.35), (1.5, .04, .06), .01, col='#3a3d40', metal=.6); g.cyl((-.5, 4.13, -4.6), (.5, 4.13, -4.6), .06, n=6, **GR); bogie(g, -8.6); bogie(g, 2.6); g.box((0, .8, -3), (2.3, .5, 6.5), .06, **FO); return g

@job(ao=16, dist=3)
def catenaire():
    g = Geo(); g.treillis((2.9, 0, 0), (2.9, 7.2, 0), .34, .22, 9, .03, .014, col='#7d858b', metal=.7, rough=.5); g.box((2.9, .12, 0), (.9, .3, .9), .04, col='#8f8a80', rough=.95); g.cyl((2.9, 6.6, 0), (-.5, 6.1, 0), .035, n=6, **GR); g.cyl((2.9, 7.1, 0), (.4, 6.25, 0), .02, n=5, **GR); g.cyl((2.75, 5.7, 0), (.0, 5.62, 0), .025, n=5, **GR); [g.lathe([(0, .05), (.03, .09), (.06, .05), (.09, .09), (.12, .05), (.15, .09), (.18, .05)], 8, 'x', at=(2.45, y, 0), col='#5a3a2a', rough=.2) for y in (5.68, 6.5)]; return g

@job(ao=30, dist=5, ground=True)
def gare():  # quai le long de x ; voie côté -z (bord z=-3), parvis côté +z
    g = Geo(); L = 74; PI_ = dict(col='#cfc8bb', rough=.9)
    g.box((0, .42, 1.6), (2 * L, .84, 9.2), 0, col='#a39c90', rough=.95); g.box((0, .88, 1.6), (2 * L, .08, 9.2), 0, **PI_); g.box((0, .925, -2.55), (2 * L, .012, .34), 0, col='#f0c419', rough=.8)
    for i in range(37): g.box((-72 + i * 4, .928, 1.9), (.05, .006, 8.2), 0, col='#a9a296', rough=.9)
    # marches vers le parvis
    for j in range(4): g.box((0, .92 - (j + 1) * .115, 6.2 + .2 + j * .4), (26, .92 - j * .23, .42), 0, **PI_)
    # auvent courbe
    for i in range(13):
        x = -66 + i * 11
        for z, h in ((.2, 5.0), (4.6, 5.0)): g.cyl((x, .9, z), (x, h, z), .14, .10, n=10, col='#f3f4f4', rough=.35, metal=.3)
        g.tube([(x, 5.35, -2.4), (x, 5.25, .2), (x, 5.05, 2.4), (x, 5.4, 4.6), (x, 6.0, 6.4)], .09, 6, col='#f3f4f4', rough=.35, metal=.3); g.box((x, 5.0, 2.4), (.9, .06, .22), .01, col='#fff6e4', em=6)
    zz = np.linspace(-2.7, 6.7, 12); yy = np.interp(zz, [-2.7, .2, 2.4, 4.6, 6.7], [5.45, 5.38, 5.18, 5.52, 6.2])
    for a, b, c, d in zip(zz[:-1], zz[1:], yy[:-1], yy[1:]): quad(g, (-L, c, a), (-L, d, b), (L, d, b), (L, c, a), col='#e4e7e8', rough=.4, metal=.35); quad(g, (-L, c - .07, a), (L, c - .07, a), (L, d - .07, b), (-L, d - .07, b), col='#c8a06a', rough=.7)
    [g.box((0, y, z), (2 * L, .16, .06), 0, col=c, rough=.4) for y, z, c in ((5.42, -2.72, VERT), (6.16, 6.72, VERT))]
    # bâtiment voyageurs
    for x in (-24, 24):
        g.box((x, 2.6, 4.0), (16, 3.4, 3.6), .05, col='#f1ece0', rough=.85); g.box((x, 2.3, 2.17), (14.6, 2.3, .06), 0, col='#16242c', rough=.06, metal=.4, em=8); [g.box((x - 7.3 + i * 1.46, 2.3, 2.12), (.07, 2.3, .06), 0, **GR) for i in range(11)]; g.box((x, 4.02, 2.12), (15.4, .42, .10), .02, col='#0c4f8c', rough=.3); g.text('BUFFET DE LA GARE' if x > 0 else 'BILLETS · TICKETS', .30, .03, m=ry(math.pi), at=(x, 4.02, 2.05), col='#ffffff', em=6)
        g.box((x, 2.3, 5.83), (14.6, 2.3, .06), 0, col='#16242c', rough=.06, metal=.4, em=8); g.box((x, 4.02, 5.88), (15.4, .42, .10), .02, col='#0c4f8c', rough=.3)
    for i in range(12): # bancs
        x = -66 + i * 12 + 5; 
        if abs(abs(x) - 24) < 10 or abs(x) < 9: continue
        g.box((x, 1.36, 2.4), (2.4, .06, .5), .02, col='#8a5a34', rough=.7); g.box((x, 1.72, 2.64), (2.4, .42, .05), .02, col='#8a5a34', rough=.7); [g.box((x + s, 1.12, 2.4), (.06, .44, .44), 0, **FO) for s in (-.9, .9)]
    for x in (-48, 48): g.lathe([(-.06, .5), (.06, .5)], 24, 'z', at=(x, 4.35, 2.4), col='#fbfbf5', rough=.3, em=6); [g.box((x, 4.42, 2.4 + s * .07), (.05, .34, .02), 0, col='#111') or g.box((x + .1, 4.35, 2.4 + s * .07), (.26, .05, .02), 0, col='#111') for s in (1, -1)]; g.cyl((x, 4.85, 2.4), (x, 5.2, 2.4), .03, n=6, **GR)
    g.box((0, 7.0, 6.5), (22, 1.5, .24), .04, col='#0c4f8c', rough=.3); return g

@job(ao=20, dist=8, ground=False)
def dirigeable():  # nez vers +z, 62 m
    g = Geo(); L = 31.0; R = 8.2
    def rr(z): t = np.clip((z + L) / (2 * L), 0, 1); return R * 1.0 * (np.maximum(1e-9, 1 - np.abs((t - .58) / np.where(t > .58, .42, .58)) ** np.where(t > .58, 2.3, 2.05))) ** np.where(t > .58, .60, .78)
    Z = -L + 2 * L * (1 - np.cos(np.linspace(0, math.pi, 45))) / 2; N = 48
    for a, b in zip(Z[:-1], Z[1:]):
        ra, rb = float(rr(a)), float(rr(b)); zc = (a + b) / 2
        for i in range(N):
            t0, t1 = i / N * 2 * math.pi, (i + 1) / N * 2 * math.pi; y = math.sin((t0 + t1) / 2)
            ond = .30
            c = '#0d2a63' if y > ond or zc > 25.2 else '#f2c21a' if y > ond - .16 else '#dfe4e8' if y > -.62 else '#0d2a63'
            f = lambda t, r: (math.cos(t) * r * (1 - .012 * (i % 4 == 0 and 0)), math.sin(t) * r, 0); p, q = f(t0, ra), f(t1, ra); u, v = f(t0, rb), f(t1, rb)
            quad(g, (p[0], p[1], a), (q[0], q[1], a), (v[0], v[1], b), (u[0], u[1], b), col=c, rough=.32, metal=.25 if c == '#dfe4e8' else .1)
    # coutures
    for z in np.linspace(-26, 24, 11): g.tube([(math.cos(a) * (float(rr(z)) + .01), math.sin(a) * (float(rr(z)) + .01), z) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .035, 3, closed=True, col='#9aa4ad', rough=.5)
    g.lathe([(L - 1.1, 1.5), (L - .4, 1.1), (L + .1, .5), (L + .25, .001)], 20, 'z', col='#b7bec4', rough=.3, metal=.7)
    # ton nom, posé sur la toile des deux côtés
    for s in (1, -1):
        def pose(q, dy=0, cz=1.5):
            z = cz - s * q[0]; y = q[1] - 1.05; r = float(rr(z)) + .05 + q[2]; y = np.clip(y, -r * .98, r * .98); return np.array([s * math.sqrt(max(0, r * r - y * y)), y, z])
        g.text('By Tonongbe Egidio', 5.0, .03, fn=pose, bold=.09, res=3, cut=.55, col='#12336f', rough=.35, em=10)
    # dérives
    for a in (0, math.pi / 2, math.pi, -math.pi / 2):
        P = Geo().prof([(-29.5, 1.2), (-30.8, 7.6), (-26.6, 8.0), (-18.5, 5.0), (-19.5, 3.2)], .34, .1, col='#f2c21a', rough=.4); P.prof([(-31.1, 2.2), (-32.4, 7.4), (-30.9, 7.5), (-29.8, 2.0)], .22, .06, col='#0d2a63', rough=.4); g.join(P, rz(a))
    # nacelle
    y0 = -R - .75; g.loft([(-5.2, y0 + .2, .5, .5, .7), (-4.4, y0, 1.25, 1.0, .5), (0, y0, 1.4, 1.1, .45), (4.2, y0, 1.35, 1.05, .5), (5.6, y0 - .1, .9, .7, .7), (6.2, y0 - .15, .3, .3, .9)], 20, col='#e9edf0', rough=.3, metal=.2)
    for s in (1, -1): [g.box((s * 1.40, y0 + .22, -3.4 + i * 1.25), (.06, .62, .95), .02, **{**VI, 'em': 8}) for i in range(7)]; g.lathe([(-1.5, .1), (-1.1, .5), (.8, .55), (1.3, .25), (1.35, .001)], 14, 'z', at=(s * 3.6, -R + .4, -1.0), col='#c8ced3', rough=.3, metal=.5); g.cyl((s * 1.2, y0 + .7, -1), (s * 3.3, -R + .4, -1), .14, n=8, **GR)
    g.box((0, y0 + .15, 5.35), (1.5, .6, .5), .1, 2, **VI); g.cyl((0, y0 - 1.0, -1), (0, y0 - 1.6, -1), .08, n=8, **GR); g.lathe([(-.14, .001), (-.14, .3), (.14, .3), (.14, .001)], 16, 'x', at=(0, y0 - 1.75, -1), **FO)
    for z, y, k in ((-30.5, 8.0, 2), (6.0, y0 - .4, 2)): g.lathe([(-.18, .001), (0, .18), (.18, .001)], 8, 'y', at=(0, y, z), col='#ff3322', em=k)
    return g
@job()
def helice():
    g = Geo(); [g.box((math.cos(a) * .95, math.sin(a) * .95, 0), (1.7, .22, .05), .02, m=None, col='#33383d', rough=.4) if False else g.join(Geo().box((.95, 0, 0), (1.7, .22, .05), .02, col='#33383d', rough=.4), rz(a)) for a in (0, 2.094, 4.189)]; g.lathe([(-.1, .16), (.2, .12), (.3, .001)], 10, 'z', col='#e0b81c', rough=.3); return g

for f, k in JOBS:
    if ONLY and f.__name__ not in ONLY: continue
    pk.mesh(f.__name__, f(), **k)
pk.save(OUT + ('/rail' if not ONLY else '/rail_' + ONLY[0]))
