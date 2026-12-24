"""Porto-Novo : Grande Mosquée, musée international du vodun, pontons de la lagune, pont, marché, maisons afro-brésiliennes, masques du festival.
Unités en mètres, façade vers +z. Codes de lumière 20 à 31 (+20 : fil tourné) : matière photographiée (voir tools/build_photo.py).
Usage : python tools/build_portonovo.py <sortie> [noms...]"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], sys.argv[1], *sys.argv[2:]]
from build_savalou import *
PLATRE, ECAILLE, BETON, BOIS, TUILE, TOLE, BRIQUE, ROCHE, MOTIF, PALME, ECORCE, MOUSSE = range(20, 32)
ROUGE, CREME, OCRE, ROSE, VERT, BLANC = '#a3462a', '#e6d5ac', '#d69c28', '#b8694c', '#6e9080', '#e9e2d2'
def deux(g, V, F, **k): g.add(V, F, **k); g.add(np.asarray(V, float) - [0, .012, 0], [f[::-1] for f in F], **k)   # nappe visible dessus et dessous
def maille(P, L):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in P])
    for _ in range(5):
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); e = [e for e in bm.edges if e.calc_length() > L]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); bm.normal_update(); r = [v.co[:2] for v in bm.verts], [[v.index for v in (f.verts if f.normal.z > 0 else list(f.verts)[::-1])] for f in bm.faces]; bm.free(); return r
def prisme(g, P, z0, z1, L=0, **k):
    n = len(P)
    if L: V, F = maille(P, L); g.add([(x, y, z1) for x, y in V], F, **k); g.add([(x, y, z1) for x, y in P] + [(x, y, z0) for x, y in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], **k); return
    g.add([(x, y, z1) for x, y in P] + [(x, y, z0) for x, y in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], **k)
def arc(x, y, w, h, n=9): r = w / 2; return [(x - r, y), (x + r, y)] + [(x + r * math.cos(a), y + h - r + r * math.sin(a)) for a in np.linspace(0, pi, n)]
def cadre(g, A, B, z0, z1, **k):   # anneau entre deux contours
    n = len(A); V = [(x, y, z1) for x, y in A] + [(x, y, z1) for x, y in B] + [(x, y, z0) for x, y in A] + [(x, y, z0) for x, y in B]; F = []
    for i in range(1, n): j = (i + 1) % n; F += [(i, j, n + j, n + i), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    g.add(V, F, **k)
def baie(g, x, y, w, h, z, c=CREME, f='#2a211b', bois=None, ep=.2, r=.16, k=0):
    """Porte ou fenêtre en arc : encadrement en relief, fond, volets."""
    A, B = arc(x, y, w + 2 * r, h + r), arc(x, y, w, h); cadre(g, A, B, z - .02, z + ep, col=c, rough=.85, em=PLATRE); prisme(g, B, z - .02, z + .03, col=f, rough=.8)
    if bois:
        for s in (1, -1): prisme(g, [(x + s * .03, y + .04), (x + s * (w / 2 - .04), y + .04), (x + s * (w / 2 - .04), y + h - w / 2), (x + s * .03, y + h - w / 2)][::s], z + .03, z + .075, col=bois, rough=.8, em=BOIS)
        for s in (1, -1): [g.box((x + s * w / 4, y + .25 + i * .27, z + .085), (w * .32, .17, .02), 0, col=teinte(bois, .1) * .85, rough=.8) for i in range(int((h - w / 2 - .4) / .27))]
    g.box((x, y - .05, z + ep * .6), (w + 2 * r + .1, .10, ep * 1.5), .02, col=c, rough=.85)
def corniche(g, x0, x1, y, z, L, c=CREME, d=None, e=0):
    """Moulure en gradins : L = [(hauteur, saillie)]."""
    for i, (h, s) in enumerate(L): g.box(((x0 + x1) / 2, y + h / 2, z - (d or .6) / 2 + s / 2), (x1 - x0 + (s * 2 if e else 0), h, (d or .6) + s), .025, col=c if isinstance(c, str) else c[i % len(c)], rough=.85, em=PLATRE); y += h
    return y
def colonne(g, x, y0, y1, z, r=.36, cols=(ROSE, VERT, CREME), f=14, n=7):
    g.box((x, y0 + .45, z), (r * 2.9, .9, r * 2.9), .04, col=ROSE, rough=.85, em=ECAILLE); g.box((x, y0 + .98, z), (r * 3.1, .16, r * 3.1), .03, col=CREME, rough=.85)
    H = y1 - y0 - 1.75
    for i in range(n): a = y0 + 1.06 + H * i / n; b = a + H / n; g.lathe([(a, r), (b - .07, r * (.99 - .02 * i / n)), (b - .05, r * 1.14), (b, r * 1.14)], f, 'y', col=cols[(i * 2 + i // 3) % len(cols)], rough=.85, em=PLATRE)
    g.lathe([(y1 - .70, r), (y1 - .5, r * 1.25), (y1 - .4, r * 1.1), (y1 - .2, r * 1.5)], f, 'y', col=CREME, rough=.85); g.box((x * 0, 0, 0), (0, 0, 0)) if 0 else None
def colonne_en(g, x, y0, y1, z, **k):   # les tours de potier sont centrées à l'origine
    q = Geo(); colonne(q, 0, y0, y1, 0, **k); g.join(q, at=(x, 0, z)); g.box((x, y1 - .1, z), (1.25, .2, 1.25), .03, col=CREME, rough=.85)
def urne(g, x, y, z, s=1., c=BLANC): q = Geo(); q.lathe([(0, .26), (.10, .26), (.14, .12), (.26, .10), (.40, .28), (.58, .32), (.70, .20), (.76, .26), (.82, .12), (.95, .10), (1.06, .16), (1.18, .02)], 12, 'y', col=c, rough=.85, em=PLATRE); g.join(q, m=np.eye(3) * s, at=(x, y, z))
def volute(g, x, y, z, s, sens=1, c=CREME):
    P = [((.06 + .5 * (1 - t)) * math.cos(t * 7.5) * sens * s + x, (.06 + .5 * (1 - t)) * math.sin(t * 7.5) * s + y, z) for t in np.linspace(0, 1, 22)]; g.tube(P, [.11 * s * (1.2 - .5 * i / 21) for i in range(22)], 7, col=c, rough=.85)
def eclats(g, x0, x1, y0, y1, z, n, cols=('#c9b08c', '#b89a76', '#a07a5a', '#d2bf9c')):
    """Peinture partie par plaques, qui laisse voir l'enduit clair."""
    for _ in range(n):
        cx, cy = R(x0, x1), R(y0, y1); s = .05 + .5 * R() ** 2.6; m = 13; e, o = R(.6, 1.5), R(0, 3); P = [(cx + math.cos(a) * s * e * (R(.55, 1) + .25 * math.sin(a * 3 + o)), cy + math.sin(a) * s / e * (R(.55, 1) + .25 * math.sin(a * 3 + o))) for a in np.linspace(0, 2 * pi, m, endpoint=False)]
        P = [(min(max(x, x0), x1), min(max(y, y0), y1)) for x, y in P]; q = .006 + R(0, .004); g.add([(x, y, z + q) for x, y in P], [tuple(range(m))], col=teinte(cols[rnd.integers(len(cols))], .08), rough=.95, em=ECAILLE)
def quatre(g, f, w, c=(0, 0)):   # même dessin sur les quatre faces d'une tour carrée
    for i in range(4): q = Geo(); f(q, i); g.join(q, m=ry(i * pi / 2), at=(c[0], 0, c[1]))
def tour(g, x, z, y0, H):
    w, n = 6.4, 3; h0 = 6.2; et = (H - h0) / n; g.box((x, y0 + H / 2, z), (w - .3, H, w - .3), 0, col=ROUGE, rough=.92, em=ECAILLE)
    def face(q, i):
        a = w / 2 - .15
        for s in (1, -1): q.box((s * (a - .36), y0 + H / 2, a - .1), (.78, H, .36), .03, col=CREME, rough=.88, em=ECAILLE)
        for k in range(n + 1):
            y = y0 + h0 + k * et; corniche(q, -a - .1, a + .1, y - .30, a + .05, [(.16, .1), (.14, .22), (.12, .32)], c=(CREME, '#c9b68c', CREME), e=0)
            if k < n: baie(q, 0, y + 1.15, 1.15, 2.2, a, c='#6d5b46', f='#1b1614', bois='#c9c4b4' if R() < .7 else None, r=.13); eclats(q, -a + .8, a - .8, y + .3, y + et - .5, a, 40); q.box((0, y + 3.72, a + .06), (1.6, .10, .16), .02, col='#7d3a26', rough=.9)
        eclats(q, -a + .8, a - .8, y0 + .3, y0 + h0 - .5, a, 16)
        if i != 2: q.box((0, y0 + .4, a), (w - 1.6, .8, .14), .02, col='#8a6a50', rough=.95, em=ROCHE)
    quatre(g, face, w, (x, z)); y = y0 + H + .1
    for sx in (1, -1):
        for sz in (1, -1): g.box((x + sx * 2.85, y + .35, z + sz * 2.85), (.8, .7, .8), .04, col=CREME, rough=.88, em=ECAILLE); urne(g, x + sx * 2.85, y + .7, z + sz * 2.85, .8)
    g.box((x, y + .25, z), (5.4, .5, 5.4), .05, col='#b9a784', rough=.9, em=MOUSSE); P = []
    q = Geo(); q.lathe([(0, 1.5), (.5, 1.45), (1.0, 1.15), (1.35, .6), (1.5, .15), (2.0, .08), (2.2, .16), (2.35, .03)], 18, 'y', col='#8f8a78', rough=.8, em=MOUSSE); g.join(q, at=(x, y + .5, z))
    for i in range(12): a = .7 + i / 11 * (2 * pi - 1.4); P.append((x + .32 * math.sin(a), y + 3.1 - .32 * math.cos(a), z))
    g.tube(P, [.03 + .05 * math.sin(i / 11 * pi) for i in range(12)], 7, col='#a8a48e', rough=.5, metal=.3)

def mosquee():
    g = Geo(); b = 1.0; F = 9.0
    # soubassement de pierres et marches
    g.box((0, b / 2, -14), (39, b, 54), 0, col='#8f7a60', rough=.95, em=BETON); 
    for q, L, a in ((Geo(), 39, (0, 0, 13)), (Geo(), 54, (19.5, 0, -14)), (Geo(), 54, (-19.5, 0, -14)), (Geo(), 39, (0, 0, -41))):
        q.box((0, b / 2 - .05, .05), (L + .2, b, .24), .04, col='#a8683a', rough=.95, em=ROCHE); q.box((0, b, .06), (L + .3, .14, .5), .04, col='#b9a68a', rough=.9, em=BETON); g.join(q, m=ry({13: 0, -41: pi}.get(a[2], pi / 2 if a[0] > 0 else -pi / 2)), at=a)
    for i in range(5): g.box((0, .1 + i * .2, 14.6 - i * .32), (7.4 + .0 * i, .2, 1.3), .02, col='#c3b294', rough=.92, em=BETON)
    for s in (1, -1): g.box((s * 3.95, .62, 14), (.5, 1.25, 2.4), .05, col='#a8683a', rough=.95, em=ROCHE)
    # corps de façade
    g.box((0, b + 4.6, F - 1.2), (19, 9.2, 2.4), 0, col=CREME, rough=.9, em=PLATRE)
    for s in (1, -1):
        g.box((s * 6.35, b + 4.3, F + .03), (4.6, 7.4, .1), 0, col=OCRE, rough=.92, em=ECAILLE); eclats(g, *sorted((s * 4.2, s * 8.5)), b + 1, b + 7.6, F + .08, 30); baie(g, s * 6.35, b + .2, 1.7, 4.2, F + .08, bois='#a9b0a4', r=.24)
        for q in (0, 1): p = [(s * 6.35 + .42 * math.cos(a), b + 6.35 + .42 * math.sin(a)) for a in np.linspace(0, 2 * pi, 18, endpoint=False)]
        prisme(g, p, F, F + .20, col=BLANC, rough=.85); prisme(g, [((x - s * 6.35) * .68 + s * 6.35, (y - b - 6.35) * .68 + b + 6.35) for x, y in p], F, F + .22, col='#3c4a46', rough=.5)
        for i in range(3): g.box((s * 6.35, b + 4.95 + i * .22, F + .1), (3.3 - i * .7, .10, .16), .02, col=(ROSE, CREME, VERT)[i], rough=.88)
    for i in (-1, 0, 1): baie(g, i * 1.72, b + 1.0, 1.15, 3.3, F, c='#cdb98d', f='#e2d3ab', r=.14, ep=.26); [g.box((i * 1.72 + j * .3, b + 2.2, F + .06), (.05, 2.2, .06), 0, col='#cbb98f', rough=.9) for j in (-1, 0, 1)]
    g.box((0, b + .5, F + .08), (5.4, .9, .16), .02, col='#cbb48a', rough=.9, em=ECAILLE)
    for x, y, r in ((0, b + 6.5, .62), (1.75, b + 5.35, .3), (-1.75, b + 5.35, .3)):   # horloge et petites roses
        c = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * pi, 24, endpoint=False)]; prisme(g, c, F, F + .18, col='#8b7a5c', rough=.8); prisme(g, [((u - x) * .8 + x, (v - y) * .8 + y) for u, v in c], F, F + .21, col='#f0ead8' if r > .5 else '#4a5a54', rough=.5)
    for i in range(12): a = i * pi / 6; g.box((.40 * math.sin(a), b + 6.5 + .40 * math.cos(a), F + .22), (.05, .05, .02), 0, col='#241d18')
    g.box((.07, b + 6.62, F + .225), (.05, .32, .02), 0, col='#241d18'); g.box((.12, b + 6.46, F + .225), (.26, .05, .02), 0, col='#241d18')
    for x in (-9.0, -3.7, 3.7, 9.0): colonne_en(g, x, b, b + 8.35, F + .52)
    y = corniche(g, -9.7, 9.7, b + 8.2, F + .15, [(.22, .1), (.55, .02), (.16, .28), (.14, .42), (.14, .58)], c=(CREME, '#e3d5b0', ROSE, CREME, CREME), d=1.4)
    for x in (-9.0, -3.7, 3.7, 9.0): corniche(g, x - .6, x + .6, b + 8.2, F + .75, [(.22, .1), (.55, .02), (.16, .2), (.14, .32), (.14, .44)], c=(CREME, VERT, ROSE, CREME, CREME), d=1.2)
    # fronton baroque en gradins, blanc strié
    top = lambda x: y + 5.6 - abs(x) * .52; pas = [(-9.3, 1.5), (-7.4, 2.5), (-5.6, 3.5), (-3.9, 4.5), (-2.3, 5.5)]
    P = [(-9.3, y)]
    for i, (x, h) in enumerate(pas): P += [(x, y + h), (pas[i + 1][0] if i < 4 else -1.0, y + h)]
    P = P + [(-1.0, y + 6.1), (1.0, y + 6.1)] + [(-x, v) for x, v in P[::-1]]; prisme(g, P[::-1] if 0 else [(x, v) for x, v in P][::-1], F - 1.1, F - .1, L=1.1, col=BLANC, rough=.88, em=PLATRE)
    for i in range(17):
        h = .28 + i * .33; w = max([-x for x, q in pas if q >= h] + [1.0]) if h < 5.5 else 1.0; g.box((0, y + h, F - .08), (2 * w - .15, .16, .12), .02, col='#d9d0bb', rough=.9)
    for i, (x, h) in enumerate(pas):
        for s in (1, -1): g.box((s * (abs(x) - .45), y + h + .06, F - .6), (1.15, .16, 1.25), .03, col=CREME, rough=.88); (urne if i % 2 == 0 else lambda g, *a: volute(g, a[0], a[1] + .35, a[2] + .3, .8, s))(g, s * (abs(x) - .42), y + h + .14, F - .6)
    prisme(g, [(-6.6, y + .1), (6.6, y + .1), (0, y + 4.5)], F - .12, F + .10, L=1.1, col='#efe5cc', rough=.9, em=PLATRE)
    for s in (1, -1):
        L = math.hypot(6.9, 4.7); q = Geo(); q.box((0, 0, 0), (L + .2, .22, .34), .03, col=ROSE, rough=.88); q.box((0, .17, .02), (L + .3, .14, .5), .03, col=CREME, rough=.88); g.join(q, m=rz(-s * math.atan2(4.7, 6.9)), at=(s * 3.4, y + 2.45, F + .12))
    for s in (1, -1): baie(g, s * .82, y + .75, 1.0, 1.9, F + .1, c=ROSE, f='#3a2c24', bois='#a4482e', r=.17)
    c = [(.45 * math.cos(a), y + 3.35 + .45 * math.sin(a)) for a in np.linspace(0, 2 * pi, 16, endpoint=False)]; prisme(g, c, F, F + .2, col=VERT, rough=.8); prisme(g, [(u * .6, (v - y - 3.35) * .6 + y + 3.35) for u, v in c], F, F + .24, col=CREME, rough=.8)
    g.box((0, y + 6.2, F - .6), (2.5, .22, 1.3), .04, col=CREME, rough=.88); urne(g, 0, y + 6.3, F - .6, 1.35); [volute(g, s * .75, y + 6.75, F - .4, .85, s) for s in (1, -1)]
    # tours et ailes des portes
    for s in (1, -1):
        tour(g, s * 13.0, F - 3.5, b, 19.2)
        q = Geo(); a = F + .1; g.box((s * 12.6, b + 3.0, F - .4), (6.8, 6.0, 1.0), 0, col=ROUGE, rough=.92, em=ECAILLE); eclats(g, *sorted((s * 9.9, s * 15.8)), b + .4, b + 5.8, a, 60); baie(g, s * 12.6, b + .1, 1.6, 3.7, a, c='#5e6b52', f='#6d3d2a', bois='#8c8d7e', r=.22)
        c = [(s * 12.6 + .5 * math.cos(t), b + 4.95 + .5 * math.sin(t)) for t in np.linspace(0, 2 * pi, 16, endpoint=False)]; prisme(g, c, F, a + .16, col='#b9a88a', rough=.85); prisme(g, [((u - s * 12.6) * .66 + s * 12.6, (v - b - 4.95) * .66 + b + 4.95) for u, v in c], F, a + .19, col='#39413c', rough=.5)
        corniche(g, *sorted((s * 9.7, s * 16.3)), b + 6.0, a, [(.16, .12), (.14, .26)], d=1.2); g.box((s * 16.0, b + 3, a), (.7, 6, .5), .03, col=ROSE, rough=.9, em=ECAILLE)
    # nef : arcades jaunes et rouges, auvent, grand toit de tôle sombre
    Lz0, Lz1, W, H = -39.0, 5.0, 25.0, 7.0; g.box((0, b + H / 2, (Lz0 + Lz1) / 2), (W, H, Lz1 - Lz0), 0, col='#a89472', rough=.92, em=ECAILLE)
    def cote(q, n, p):
        for i in range(n):
            x = (i - (n - 1) / 2) * p; r = i % 2; q.box((x, b + 2.9, .02), (p - .7, 5.0, .10), 0, col=OCRE if r else ROUGE, rough=.92, em=ECAILLE); baie(q, x, b + 1.1, 1.3, 2.9, .08, bois='#8f9a90' if R() < .8 else None, r=.18, c=CREME if r else OCRE)
            q.box((x, b + .45, .08), (p - .7, .8, .16), .02, col='#a08a68', rough=.95, em=ROCHE); q.box((x, b + 4.65, .1), (p - 1.0, .18, .18), .02, col=CREME, rough=.88); eclats(q, x - 1.5, x + 1.5, b + .9, b + 5.3, .08, 9)
        for i in range(n + 1): colonne_en(q, (i - n / 2) * p, b, b + 5.7, .16, r=.2, f=8, n=5)
        corniche(q, -n * p / 2, n * p / 2, b + 5.7, .1, [(.2, .1), (.2, .3)], d=.5)
    for s in (1, -1): q = Geo(); cote(q, 11, 3.9); g.join(q, m=ry(s * pi / 2), at=(s * W / 2, 0, (Lz0 + Lz1) / 2 - .5))
    q = Geo(); cote(q, 6, 3.9); g.join(q, m=ry(pi), at=(0, 0, Lz0))
    zc, D = (Lz0 + Lz1) / 2, Lz1 - Lz0; T = dict(col='#4a3a33', rough=.8, metal=.15, em=TOLE + 20)
    for s in (1, -1):
        deux(g, [(s * 12.2, b + 7.1, zc - D / 2 - .4), (s * 12.2, b + 7.1, zc + D / 2), (s * 15.2, b + 5.9, zc + D / 2), (s * 15.2, b + 5.9, zc - D / 2 - .4)], [(3, 2, 1, 0)[::s]], **T); [g.box((s * 14.9, b + 5.95, zc - D / 2 + i * 3.9), (.7, .12, .1), 0, col='#5b4636') for i in range(12)]
        n = 6; g.add([(s * (13.0 - 13.0 * k / n), b + 7.4 + 6.4 * k / n, z) for z in (Lz0 - .8, Lz1 + 1) for k in range(n + 1)], [(k, k + 1, n + 2 + k, n + 1 + k)[::-s] for k in range(n)], **T)
        g.box((s * 13.0, b + 7.35, zc), (.3, .3, D + 1.6), .03, col='#6a5647', rough=.8)
    prisme(g, [(-12.8, b + 6.9), (12.8, b + 6.9), (0, b + 13.4)], Lz0 - .1, Lz0 + .3, L=2, col='#9a8a6c', rough=.92, em=ECAILLE); g.box((0, b + 13.8, zc), (.6, .16, D + 1.9), .03, col='#3a2e29', rough=.8, metal=.2)
    for i in range(5): g.box((0, b + 13.9, Lz0 + 6 + i * 8), (1.4, .6, 1.8), .05, col='#8b8272', rough=.8, em=MOUSSE)
    return g

# ------------------------------------------------------------ musée du vodun : grandes jarres de terre rouge gravée
TERRES_R = ['#b3634a', '#a7563f', '#bb6d52', '#9c4e3a']
def jarre(g, Rh, H, n, pente=.10, dome=3, ouverture=0, graine=0):
    """Paroi évasée faite de panneaux gravés, fentes sombres en bas, bandeau continu en haut, bord incliné."""
    hy = lambda a: H * (1 + pente * math.sin(a + graine)); ray = lambda y: Rh * (.80 + .20 * min(1, y / H) ** .85); Hb = H * .60
    pt = lambda a, r, y: (r * math.sin(a), y, r * math.cos(a))
    P = [pt(i / 72 * 2 * pi, ray(y * H) - .55, y * H * .98) for y in (0, .33, .66, .9) for i in range(72)]; g.add(P, [(j * 72 + i, j * 72 + (i + 1) % 72, (j + 1) * 72 + (i + 1) % 72, (j + 1) * 72 + i) for j in range(3) for i in range(72)], col='#17120f', rough=.5)
    da = 2 * pi / n
    for i in range(n):
        a0 = i * da; f = (i * 7 + graine * 3) % 5; larg = (.60, .92, .78, .92, .70)[f] if i % 2 else .94; c = teinte(TERRES_R[(i * 5 + graine) % 4], .05); ouv = ouverture and min(abs((a0 + da / 2 + pi) % (2 * pi) - pi), 9) < ouverture
        if not ouv:   # panneau bas
            K, a1 = 2, a0 + da * larg; V = []
            for y in np.linspace(0, 1, 6): yy = y * (Hb + .15); V += [pt(a0 + (a1 - a0) * k / K, ray(yy), yy) for k in range(K + 1)]
            m = K + 1; g.add(V, [(j * m + k, j * m + k + 1, (j + 1) * m + k + 1, (j + 1) * m + k) for j in range(5) for k in range(K)], col=c, rough=.88, em=MOTIF if f != 2 else PLATRE)
            for a in (a0, a1): V = [pt(a, ray(y) - d, y) for y in np.linspace(0, Hb, 4) for d in (0, .55)]; g.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2)[::1 if a == a1 else -1] for j in range(3)], col=c * .7, rough=.9)
        for k in range(2):   # bandeau haut, en surplomb
            u, v = a0 + da * k / 2, a0 + da * (k + 1) / 2; V = []
            for y in (0, .33, .66, 1): V += [pt(a, ray(Hb + (hy(a) - Hb) * y) + .22, Hb + (hy(a) - Hb) * y) for a in (u, v)]
            g.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)], col=c * R(.95, 1.03), rough=.88, em=MOTIF); g.add([pt(u, ray(Hb) + .22, Hb), pt(v, ray(Hb) + .22, Hb), pt(v, ray(Hb) - .5, Hb), pt(u, ray(Hb) - .5, Hb)], [(3, 2, 1, 0)], col=c * .5, rough=.9)
            e = .75; V = [pt(a, ray(hy(a)) + d, hy(a) + q) for a in (u, v) for d, q in ((.22, 0), (.22, .12), (-e, .12), (-e, 0))]; g.add(V, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], col='#b9ab98', rough=.9, em=BETON); g.add([pt(a, ray(hy(a)) - e, y) for a in (u, v) for y in (H * .74, hy(a))], [(0, 1, 3, 2)], col='#a89c8c', rough=.92, em=BETON)
    yt = H * .76; g.add([pt(i / 48 * 2 * pi, ray(yt) - .5, yt) for i in range(48)], [tuple(range(48))], col='#a79d90', rough=.95, em=BETON)
    rd = Rh * (.30 if dome > 1 else .5)
    for i in range(dome): a = i / max(1, dome) * 2 * pi + .5; o = Rh * .40 * (dome > 1); q = Geo(); q.lathe([(rd * .98 * math.sin(t) * .82, rd * math.cos(t)) for t in np.linspace(0, pi / 2, 9)], 28, 'y', col='#e2ddd2', rough=.9, em=BETON); q.lathe([(-.1, rd * 1.12), (.35, rd * 1.10), (.45, rd)], 28, 'y', col='#c9c2b4', rough=.9, em=BETON); g.join(q, at=(o * math.sin(a), yt, o * math.cos(a)))
    g.lathe([(0, Rh * .80 + 1.2), (.12, Rh * .80 + 1.2), (.14, Rh * .78)], 60, 'y', col='#8f8375', rough=.9, em=BETON)
    if ouverture:   # entrée vitrée, porte-à-faux
        for i in range(7): a = (i / 6 - .5) * 2 * ouverture; g.cyl(pt(a, ray(0) - .36, 0), pt(a, ray(Hb) - .36, Hb), .08, n=6, col='#6a6660', rough=.4, metal=.6)
        V = [pt(a, ray(y) - .42, y) for y in (0, Hb) for a in np.linspace(-ouverture, ouverture, 7)]; g.add(V, [(i, i + 1, 8 + i, 7 + i) for i in range(6)], col='#5a4a36', rough=.12, metal=.4, em=8)
    return g
def musee0(): return jarre(Geo(), 21, 17, 30, .10, 4, .34, 0)
def musee1(): return jarre(Geo(), 14, 12.5, 22, .08, 3, 0, 1)
def musee2(): return jarre(Geo(), 9.5, 9.5, 16, .07, 1, 0, 2)
def claire_voie():   # long mur de lames claires entre les jarres : 12 m
    g = Geo(); g.box((0, 2.6, -.3), (12, 5.2, .3), 0, col='#8d8778', rough=.9, em=BETON); [g.box((-5.9 + i * .3, 2.7, 0), (.12, 5.4, .36), 0, col=teinte('#b9b19c', .06), rough=.85, em=BOIS) for i in range(40)]; g.box((0, 5.5, -.1), (12, .22, .9), .03, col='#a59d8b', rough=.9, em=BETON); return g

# ------------------------------------------------------------ lagune : pontons de bois gris, potagers, pont
GRISB = ['#98918a', '#8b847c', '#a59d93', '#7d766f', '#aaa199']
def ponton(pieux=0):
    """4 m de passerelle ; tablier à y = 0."""
    g = Geo(); n = 21; x = -2.0
    for i in range(n): w = 4.0 / n; L = R(1.62, 1.86); g.box((x + w * i + w / 2, R(-.030, -.012), R(-.05, .05)), (w - R(.012, .03), .05, L), .008, m=rx(R(-.012, .012)) @ rz(R(-.02, .02)) if 0 else None, col=teinte(GRISB[rnd.integers(5)], .10), rough=.92, em=BOIS + 20 if 0 else BOIS)
    for s in (1, -1): g.box((0, -.13, s * .62), (4.1, .15, .11), .01, col='#6f675f', rough=.95, em=BOIS + 20)
    for px in (-1.35, .65):
        g.box((px, -.27, 0), (.13, .13, 1.75), .01, col='#6a625a', rough=.95, em=BOIS)
        for s in (1, -1): h = R(.02, .12) if not pieux or s < 0 else .0; g.cyl((px + R(-.05, .05), -2.6, s * .84), (px, h, s * .84), .085, .075, 9, col=teinte('#6e655c', .12), rough=.95, em=BOIS)
    if pieux:
        for i in range(15): x = -1.9 + i * .268 + R(-.03, .03); r = R(.035, .06); h = R(.75, 1.15); a = R(-.06, .06); g.cyl((x, -1.4, .93), (x + a, h, .93 + R(-.05, .05)), r, r * .85, 7, col=teinte(GRISB[rnd.integers(5)], .16), rough=.95, em=BOIS)
        g.cyl((-2.05, .52, .99), (2.05, .55, .99), .032, n=6, col='#867d74', rough=.95, em=BOIS + 20)
    return g
def potager():
    g = Geo(); P, F = [], []; nx, nz_ = 25, 7
    for j in range(nz_):
        for i in range(nx): u, v = i / (nx - 1) * 2 - 1, j / (nz_ - 1) * 2 - 1; P.append((u * 3 + .05 * nz((i, j, 1.5)), max(0, .24 * min(1, 4 * (1 - abs(v))) * min(1, 12 * (1 - abs(u)))) + .05 * nz((i * .7, j * .7, 3.1)), v * .62))
    g.add(P, [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz_ - 1) for i in range(nx - 1)], col='#4a3424', rough=.98, em=ECAILLE)
    for i in range(16):
        for s in (-1, 0, 1):
            x, z = -2.75 + i * .366 + R(-.05, .05), s * .36 + R(-.04, .04); c = '#6fa032' if (i // 5) % 2 == 0 else '#4f8a34'; r = R(.13, .19)
            for a in np.linspace(0, 2 * pi, 6, endpoint=False) + R(0, 1): u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]); o = np.array([x, .23, z]); q = [o, o + u * r * .55 + v * r * .42 + [0, .10, 0], o + u * r + [0, .13, 0], o + u * r * .55 - v * r * .42 + [0, .10, 0]]; g.add(q, [(0, 1, 2, 3)], col=teinte(c, .16), rough=.7, em=7)
    return g
def arrosoir():
    g = Geo(); C = dict(col='#1f8a4a', rough=.35); g.lathe([(0, .02), (0, .15), (.02, .155), (.28, .145), (.30, .12), (.31, .02)], 20, 'y', **C); g.tube([(.13, .06, 0), (.24, .14, 0), (.36, .34, 0)], [.028, .022, .018], 9, **C); g.cyl((.35, .33, 0), (.40, .38, 0), .02, .055, 12, **C); g.tube([(-.13, .06, 0), (-.25, .16, 0), (-.20, .33, 0), (-.02, .42, 0), (.10, .33, 0)], .014, 7, **C); return g
def caisse():
    g = Geo(); C = dict(col='#d86a1c', rough=.45); g.box((0, .02, 0), (.6, .03, .4), .005, **C)
    for a, d, L in ((0, .19, .6), (pi, .19, .6), (pi / 2, .29, .4), (-pi / 2, .29, .4)): q = Geo(); [q.box((0, y, d), (L, .055, .018), .004, **C) for y in (.06, .15, .24, .31)]; [q.box((x, .17, d), (.03, .32, .022), .003, **C) for x in np.linspace(-L / 2 + .02, L / 2 - .02, 6)]; g.join(q, m=ry(a))
    for _ in range(26): ell(g, (R(-.24, .24), R(.2, .33), R(-.15, .15)), (.045, .045, .045), 8, 5, col=teinte(['#c93a22', '#d9562a', '#7fa03a'][rnd.integers(3)], .1), rough=.4)
    return g
def pont():
    """Travée de 20 m, tablier à y = 0, chaussée large de 9 m, trottoirs."""
    g = Geo(); B = dict(col='#a39c90', rough=.9, em=BETON); g.box((0, -.55, 0), (11.6, .5, 20), .03, **B); [g.box((x, -1.2, 0), (.6, 1.0, 20), .02, col='#8f887d', rough=.9, em=BETON) for x in (-4.2, -1.4, 1.4, 4.2)]
    for s in (1, -1):
        g.box((s * 5.15, -.14, 0), (1.3, .34, 20), .02, col='#b0a99c', rough=.9, em=BETON); g.box((s * 5.72, .32, 0), (.16, .16, 20), .02, **B); g.box((s * 5.72, .95, 0), (.22, .16, 20), .03, col='#c2bbac', rough=.88, em=BETON)
        for i in range(20): g.box((s * 5.72, .62, -9.5 + i), (.14, .6, .16), .015, col='#bdb6a7', rough=.9)
        g.box((s * 4.44, .04, 0), (.12, .10, 20), 0, col='#d9d3c4', rough=.8)
    g.box((0, -1.95, 0), (11.2, .6, 1.3), .05, **B); [g.lathe([(-6, .55), (-1.6, .55)], 14, 'y', col='#8f887d', rough=.92, em=MOUSSE, at=(x, 0, 0)) for x in (-3.6, 0, 3.6)] if 0 else [g.cyl((x, -7, 0), (x, -1.7, 0), .55, n=14, col='#8f887d', rough=.92, em=MOUSSE) for x in (-3.6, 0, 3.6)]
    return g
def lampe():
    """Lampadaire solaire des boulevards, crosse vers +z."""
    g = Geo(); N = dict(col='#23262a', rough=.45, metal=.6); g.box((0, .06, 0), (.42, .12, .42), .02, **N); g.cyl((0, .1, 0), (0, 1.1, 0), .10, .095, 12, **N); g.cyl((0, 1.1, 0), (0, 7.4, 0), .075, .05, 12, **N); g.tube([(0, 6.5, 0), (0, 6.95, .5), (0, 7.1, 1.3)], .035, 8, **N); g.box((0, 7.1, 1.55), (.26, .08, .7), .03, **N); g.box((0, 7.055, 1.6), (.20, .01, .5), 0, col='#fff2d8', em=6)
    q = Geo(); q.box((0, 0, 0), (1.5, .05, .95), .01, col='#10182c', rough=.12, metal=.5); [q.box((x, .028, 0), (.012, .004, .93), 0, col='#8f9bb0', rough=.3, metal=.6) for x in np.linspace(-.6, .6, 7)]; [q.box((0, .028, z), (1.48, .004, .012), 0, col='#8f9bb0', rough=.3, metal=.6) for z in (-.24, 0, .24)]; g.join(q, m=rx(.32), at=(0, 7.62, 0)); g.box((0, 6.0, -.12), (.26, .5, .16), .02, **N); return g
def grue():
    g = Geo(); K = dict(col='#b03a2a', rough=.55, metal=.3); g.treillis((0, 0, 0), (0, 34, 0), 1.6, 1.6, 17, .07, **K); g.box((0, .4, 0), (5, .8, 5), .05, col='#a39c90', rough=.9, em=BETON); g.box((1.4, 33, 0), (1.3, 1.9, 1.5), .08, col='#e8e4da', rough=.5); g.box((1.75, 33.2, .3), (.7, 1.1, 1.2), .03, col='#20262b', rough=.15, metal=.4); q = Geo(); q.treillis((0, -11, 0), (0, 34, 0), 1.0, .7, 22, .055, **K); g.join(q, m=rx(pi / 2), at=(0, 35.2, 0)); g.box((0, 34.2, -9.6), (1.5, 2.2, 2.4), .05, col='#8a857a', rough=.9, em=BETON); g.cyl((0, 34, 0), (0, 41, 0), .16, .08, 8, **K)
    for z in (-9.5, 12, 26): g.cyl((0, 40.8, 0), (0, 35.6, z), .03, n=4, col='#3a3a3c')
    g.cyl((0, 34.9, 22), (0, 19, 22), .025, n=4, col='#3a3a3c'); g.box((0, 18.7, 22), (.4, .6, .3), .03, col='#e3b32a'); return g
def toffa():
    """Socle étagé en pierre et trône sculpté du roi ; assise à y = 4.28, face +z."""
    g = Geo(); PI_, BR = '#b7a88e', '#6b5230'
    for r, a, b in ((2.8, 0, .28), (2.35, .28, .55), (1.95, .55, .80)): g.lathe([(a, r), (b - .05, r), (b, r - .05), (b, 0)], 32, 'y', col=teinte(PI_, .05), rough=.9, em=BETON)
    g.box((0, 1.0, 0), (2.7, .4, 2.7), .05, col='#8f8470', rough=.9, em=ROCHE); g.box((0, 2.1, 0), (2.2, 1.9, 2.2), .04, col='#9a4d36', rough=.9, em=PLATRE); g.box((0, 3.12, 0), (2.62, .18, 2.62), .05, col=PI_, rough=.85, em=BETON); g.box((0, 3.3, 0), (2.4, .2, 2.4), .04, col=PI_, rough=.85, em=BETON)
    for x in (-1.06, 1.06):
        for z in (-1.06, 1.06): g.box((x, 2.1, z), (.24, 1.9, .24), .03, col=PI_, rough=.9, em=BETON)
    K = dict(col=BR, rough=.42, metal=.7)
    g.box((0, 3.46, -.2), (1.5, .14, 1.3), .03, **K); g.box((0, 4.2, -.2), (1.45, .16, 1.25), .04, **K)
    for x in (-.6, .6):
        for z in (-.7, .3): g.lathe([(3.5, .13), (3.62, .15), (3.7, .08), (3.85, .13), (4.0, .08), (4.14, .12)], 12, 'y', at=(x, 0, z), **K)
        g.cyl((x * 1.13, 4.85, -.75), (x * 1.13, 4.8, .42), .075, .085, 10, **K); g.cyl((x * 1.13, 4.25, .34), (x * 1.13, 4.8, .36), .06, .06, 8, **K); g.cyl((x * 1.2, 4.2, -.82), (x * 1.2, 6.0, -.9), .085, .07, 10, **K); g.lathe([(0, .07), (.07, .13), (.16, .11), (.24, .02)], 10, 'y', at=(x * 1.2, 6.0, -.9), **K)
    g.box((0, 5.1, -.86), (1.4, 1.6, .1), .02, col=BR, rough=.42, metal=.7, em=MOTIF); g.box((0, 5.95, -.88), (1.5, .16, .16), .04, **K); g.cyl((0, 6.18, -.94), (0, 6.18, -.82), .24, .24, 18, **K)
    return g
def borne(): g = Geo(); g.lathe([(0, .24), (.04, .25), (.5, .20), (.62, .17), (.68, .10), (.70, .01)], 14, 'y', col='#d6d0c2', rough=.9, em=BETON); return g

# ------------------------------------------------------------ maisons
def tolee(g, x0, x1, z0, z1, y, f, c):   # toit à deux pentes, faîtage en x
    zm = (z0 + z1) / 2
    for s, z in ((1, z1), (-1, z0)): deux(g, [(x0, y, z), (x1, y, z), (x1, y + f, zm), (x0, y + f, zm)], [(0, 1, 2, 3)[::s]], col=c, rough=.75, metal=.15, em=TOLE)
    g.box(((x0 + x1) / 2, y + f, zm), (x1 - x0, .08, .3), .02, col=hexc(c) * .7, rough=.7, metal=.2)
def sobrado():
    """Maison afro-brésilienne à étage : arcades, balcon, corniches peintes."""
    g = Geo(); W, D, h = 13, 9, 3.9; g.box((0, h, -.6), (W, 2 * h, D - 1.2), 0, col=CREME, rough=.92, tint=1, em=ECAILLE); q = Geo()
    for i in range(5):
        x = (i - 2) * 2.5; baie(g, x, .15, 1.2, 2.75, D / 2 - 1.2, bois='#5a7a6a' if i != 2 else '#7a4a2a', c=BLANC); baie(g, x, h + .35, 1.1, 2.5, D / 2 - 1.2, bois='#5a7a6a', c=BLANC)
    for i in range(6): x = -6.25 + i * 2.5; colonne_en(g, x, .1, h - .1, D / 2 + .4, r=.17, f=9, n=4, cols=(BLANC, CREME)); 
    for i in range(5): x = (i - 2) * 2.5; A = [(x - 1.25, h - .1), (x - 1.25, h - 1.1)] + [(x - 1.05 * math.cos(a), h - 1.1 + .9 * math.sin(a)) for a in np.linspace(0, pi, 9)] + [(x + 1.25, h - 1.1), (x + 1.25, h - .1)]; prisme(g, A, D / 2 + .28, D / 2 + .52, col=CREME, rough=.9, tint=1, em=PLATRE)
    g.box((0, h, D / 2 - .3), (W + .3, .24, 2.0), .03, col=BLANC, rough=.9, em=BETON); g.box((0, .06, D / 2 - .2), (W + .4, .14, 2.2), .03, col='#b9a68a', rough=.9, em=BETON)
    for i in range(44): g.lathe([(0, .05), (.2, .08), (.45, .04), (.7, .06)], 6, 'y', col=BLANC, rough=.85) if 0 else g.cyl((-6.35 + i * .295, h + .12, D / 2 + .6), (-6.35 + i * .295, h + .85, D / 2 + .6), .045, n=6, col=BLANC, rough=.85)
    g.box((0, h + .92, D / 2 + .6), (W + .1, .13, .2), .03, col=BLANC, rough=.85); y = corniche(g, -W / 2, W / 2, 2 * h - .1, D / 2 - 1.2, [(.2, .1), (.35, .02), (.18, .3)], c=(BLANC, ROSE, BLANC), d=.5, e=1)
    prisme(g, [(-2.4, y), (2.4, y), (1.7, y + .5), (.9, y + .95), (0, y + 1.15), (-.9, y + .95), (-1.7, y + .5)], D / 2 - 1.6, D / 2 - 1.2, col=CREME, rough=.9, tint=1, em=PLATRE); [urne(g, x, y, D / 2 - 1.4, .7) for x in (-6.2, 6.2, -2.7, 2.7)]
    tolee(g, -W / 2 - .3, W / 2 + .3, -D / 2 - .4, D / 2 - 1.5, 2 * h + .3, 1.9, '#8a5a44'); [prisme(g, [(-2.4, 0), (2.4, 0), (0, 0)], 0, 0) for _ in range(0)]
    for s in (1, -1): q = Geo(); prisme(q, [(-(D - 1.4) / 2, 2 * h), ((D - 1.4) / 2, 2 * h), (0, 2 * h + 2.0)], -.1, 0, col=CREME, rough=.92, tint=1, em=ECAILLE); [baie(q, z, k, 1.0, 2.2, 0, bois='#5a7a6a', c=BLANC) for z in (-1.9, 1.9) for k in (.6, h + .5)]; g.join(q, m=ry(s * pi / 2), at=(s * W / 2, 0, -.7))
    return g
def case(v):
    """Maison basse sous tôle, murs d'enduit écaillé ou de briques."""
    W, D, h = ((9.5, 7.5, 3.0), (12.5, 8, 3.1), (8, 7, 3.0))[v]; g = Geo(); m = (ECAILLE, ECAILLE, BRIQUE)[v]; c = CREME if v < 2 else '#b0866a'; g.box((0, h / 2, 0), (W, h, D), 0, col=c, rough=.93, tint=1, em=m)
    for s in (1, -1): q = Geo(); prisme(q, [(-D / 2, h), (D / 2, h), (0, h + 1.45)], -.1, 0, col=c, rough=.93, tint=1, em=m); q.box((R(-1, 1), 1.6, .02), (1.0, 1.1, .06), .01, col='#4a6a78', rough=.7, em=BOIS); g.join(q, m=ry(s * pi / 2), at=(s * W / 2, 0, 0))
    tolee(g, -W / 2 - .5, W / 2 + .5, -D / 2 - .6, D / 2 + (1.7 if v == 1 else .7), h + .02, 1.7, ('#9a6248', '#8f9290', '#7a4a38')[v]); g.box((0, .25, 0), (W + .1, .5, D + .1), .02, col='#7d6350', rough=.95, em=ROCHE if v == 1 else BETON)
    def porte(x, c): g.box((x, 1.15, D / 2 + .02), (1.15, 2.3, .10), .02, col='#cfc4ae', rough=.9); g.box((x, 1.1, D / 2 + .05), (.92, 2.1, .08), .01, col=c, rough=.75, em=BOIS)
    def fen(x): g.box((x, 1.65, D / 2 + .02), (1.35, 1.25, .10), .02, col='#cfc4ae', rough=.9); g.box((x, 1.65, D / 2 + .05), (1.12, 1.02, .08), 0, col='#1d1a18', rough=.3); [g.box((x, 1.22 + i * .14, D / 2 + .10), (1.1, .06, .02), 0, col='#7f98a0', rough=.6) for i in range(7)]
    L = [-3, 0, 3] if v == 0 else [-4.6, -1.6, 1.6, 4.6] if v == 1 else [-2.2, 1.6]
    for i, x in enumerate(L): (porte(x, ['#3f6a78', '#7a3a24', '#4a6a3a'][i % 3]) if i % 2 else fen(x))
    if v == 1:
        for i in range(5): x = -5.9 + i * 2.95; g.box((x, 1.3, D / 2 + 1.45), (.22, 2.6, .22), .02, col=BLANC, rough=.9, em=PLATRE)
        g.box((0, 2.62, D / 2 + 1.45), (12.2, .16, .18), .02, col='#8a7a66', rough=.9, em=BOIS); g.box((0, .12, D / 2 + .9), (12.6, .24, 1.8), .03, col='#a89880', rough=.93, em=BETON)
    return g
def tribune():
    """Gradins du festival, public tourné vers +z, sous bâches."""
    g = Geo(); W = 24
    for i in range(5): g.box((0, .22 + i * .42, -i * .85), (W, .10, .8), .01, col='#8d949c', rough=.6, metal=.4); g.box((0, .11 + i * .42 - .05 + 0, -.38 - i * .85), (W, .3, .04), 0, col='#2d4f8a', rough=.7); [g.cyl((x, 0, -i * .85), (x, .2 + i * .42, -i * .85), .03, n=6, col='#a9afb5', rough=.5, metal=.6) for x in np.linspace(-W / 2 + .2, W / 2 - .2, 7)]
    for x in np.linspace(-W / 2, W / 2, 5): g.cyl((x, 0, -4.3), (x, 5.0, -4.3), .05, n=8, col='#c9cdd0', rough=.5, metal=.6); g.cyl((x, 0, 1.0), (x, 4.2, 1.0), .05, n=8, col='#c9cdd0', rough=.5, metal=.6)
    n, m = 25, 6; P = [(-W / 2 - .4 + (W + .8) * i / (n - 1), 4.25 + .85 * (1 - j / (m - 1)) - .22 * abs(math.sin(i / (n - 1) * 4 * pi)) ** .5 * 0 + .28 * (1 - abs(math.cos(i / (n - 1) * 4 * pi))) * math.sin(j / (m - 1) * pi), 1.3 - 5.9 * (1 - j / (m - 1))) for j in range(m) for i in range(n)]
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)]; deux(g, P, F, col='#eeeae0', rough=.85); [g.add([(-W / 2 - .4 + (W + .8) * i / 24, 4.25, 1.3), (-W / 2 - .4 + (W + .8) * (i + 1) / 24, 4.25, 1.3), (-W / 2 - .4 + (W + .8) * (i + .5) / 24, 3.85, 1.32)], [(0, 2, 1), (0, 1, 2)], col=('#d9402c', '#e3b32a', '#1f8a4a')[i % 3], rough=.8) for i in range(24)]; return g
def barriere():
    g = Geo(); K = dict(col='#b9bec2', rough=.4, metal=.7); g.tube([(-1.15, .15, 0), (-1.15, 1.05, 0), (1.15, 1.05, 0), (1.15, .15, 0)], .022, 7, closed=True, **K); [g.cyl((-1.0 + i * .167, .15, 0), (-1.0 + i * .167, 1.05, 0), .009, n=5, **K) for i in range(13)]; [g.box((s * .85, .06, 0), (.05, .04, .6), .01, **K) for s in (1, -1)]; return g

# ------------------------------------------------------------ masques
def zangbeto(col, bout, h=2.5):
    """Meule de raphia : nappes de brins, sommet pointu à houppe."""
    g = Geo(); n = 0; ray = lambda t: .16 + 1.02 * (1 - t) ** .72; g.lathe([(h * t, max(.02, ray(t) - .16)) for t in np.linspace(.02, .96, 9)], 22, 'y', col=hexc(col) * .6, rough=.98)
    for lv in range(11):
        t1 = 1 - lv / 11.5; t0 = max(.0, t1 - .20); m = int(22 + 46 * (1 - t1))
        for i in range(m):
            a = (i + R(-.4, .4)) / m * 2 * pi; r1, r0 = ray(t1) * .92, ray(t0) * R(1.0, 1.10); w = R(.035, .07); tn = np.array([-math.sin(a), 0, math.cos(a)]); u = np.array([math.cos(a), 0, math.sin(a)]); A = u * r1 + [0, h * t1, 0]; M = u * (r1 + r0) * .53 + [0, h * (t0 + (t1 - t0) * .45), 0]; B = u * r0 + tn * R(-.05, .05) + [0, max(.015, h * t0 - R(0, .05)), 0]; c = teinte(col if R() < .86 else bout, .22)
            g.add([A - tn * w * .4, A + tn * w * .4, M + tn * w, M - tn * w, B + tn * w * .35, B - tn * w * .35], [(0, 1, 2, 3), (3, 2, 4, 5)], col=c, rough=.95)
    for i in range(26): a = R(0, 2 * pi); g.tube([(0, h * .93, 0), (.05 * math.cos(a), h * 1.0, .05 * math.sin(a)), (.20 * math.cos(a), h * R(.98, 1.08), .20 * math.sin(a))], [.02, .016, .006], 4, col=teinte(bout, .15), rough=.95)
    g.lathe([(h * .90, .17), (h * .915, .175), (h * .93, .165)], 14, 'y', col='#c22f22', rough=.8); return g
def egungun(c1, c2, c3):
    """Revenant : panneaux de tissu brodés de sequins et de cauris, visage voilé d'une résille, franges."""
    g = Geo(); cols = [c1, c2, c3, '#c9962a', '#1c3278', '#94231c', '#1a5c3c']; g.lathe([(.12, .34), (.7, .36), (1.25, .30), (1.55, .24), (1.72, .16)], 16, 'y', col='#241c3a', rough=.9)
    for lay, (y1, y0, r1, r0, n) in enumerate(((1.02, .10, .33, .82, 14), (1.30, .52, .31, .66, 12), (1.52, .92, .28, .50, 10))):
        for i in range(n):
            a = (i + lay * .5) / n * 2 * pi; w1, w0 = 2 * pi * r1 / n * .62, 2 * pi * r0 / n * .56; u = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]); c = cols[(i * 3 + lay * 2) % 7]; K = 6; pt = lambda k, s: u * (r1 + (r0 - r1) * (k / K) ** 1.35) + t * s * (w1 + (w0 - w1) * k / K) + [0, y1 + (y0 - y1) * k / K, 0]
            V = [pt(k, s) for k in range(K + 1) for s in (-1, 1)]; g.add(V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(K)] + [(2 * k + 1, 2 * k + 3, 2 * k + 2, 2 * k) for k in range(K)], col=teinte(c, .1), rough=.55, metal=.1)
            for k in range(1, K):   # galons et sequins
                for s in (-1, 1): p = pt(k, s * .88) + u * .012; g.add([p + t * .02 + [0, .05, 0], p - t * .02 + [0, .05, 0], p - t * .02 - [0, .05, 0], p + t * .02 - [0, .05, 0]], [(0, 1, 2, 3)], col='#f2e6b8', rough=.2, metal=.75)
            o = pt(3, 0) + u * .014; mot = [(.0, .11), (.05, .03), (.12, 0), (.05, -.04), (0, -.12), (-.05, -.04), (-.12, 0), (-.05, .03)]; g.add([o + t * x * w0 * 6 + np.array([0, y, 0]) for x, y in mot], [tuple(range(8))[::-1]], col=cols[(i * 5 + 3) % 7], rough=.25, metal=.55); g.add([o + u * .004 + t * x * w0 * 2.6 + np.array([0, y * .45, 0]) for x, y in mot], [tuple(range(8))[::-1]], col='#f6f0dc', rough=.2, metal=.5)
            for f in range(7): s = f / 3 - 1; p = pt(K, s * .92); g.add([p + t * .012, p - t * .012, p - t * .006 + u * .02 - [0, .10, 0], p + t * .006 + u * .02 - [0, .10, 0]], [(0, 1, 2, 3), (3, 2, 1, 0)], col=('#ef7a1c', '#2b6fd0')[lay % 2], rough=.8)
    # tête : coiffe plate, résille de cauris
    g.lathe([(1.60, .20), (1.66, .235), (1.95, .225), (2.02, .24), (2.05, .16), (2.06, .01)], 20, 'y', col=c2, rough=.6); g.lathe([(1.93, .245), (1.99, .25), (2.03, .245)], 20, 'y', col='#e8c33a', rough=.3, metal=.6)
    for i in range(15):
        a = (i / 14 - .5) * 1.9
        for k in range(9): ell(g, (.245 * math.sin(a), 1.90 - k * .040, .245 * math.cos(a)), (.014, .018, .010), 6, 4, col='#f0e6cc', rough=.35)
    for i in range(30): a = i / 30 * 2 * pi; g.add([(.24 * math.sin(a + d) * k, y, .24 * math.cos(a + d) * k) for d, y, k in ((-.09, 1.64, 1), (.09, 1.64, 1), (.06, 1.44, 1.25), (-.06, 1.44, 1.25))], [(0, 1, 2, 3), (3, 2, 1, 0)], col=('#ef7a1c', '#2b6fd0', '#e8c33a')[i % 3], rough=.8)
    for s in (1, -1): g.tube([(s * .30, 1.42, 0), (s * .52, 1.22, .10), (s * .64, 1.02, .24)], [.10, .11, .12], 9, col=c3, rough=.7); [g.tube([(s * .64, 1.02, .24), (s * .70 + R(-.05, .05), .9, .32 + R(-.04, .05)), (s * .74 + R(-.09, .09), .66, .36 + R(-.09, .09))], [.010, .008, .003], 3, col='#efe9da', rough=.9) for _ in range(16)]
    return g
def gelede():
    """Masque guèlèdè en bois peint, porté sur la tête : origine au sommet du crâne, visage vers +z."""
    g = Geo(); P, F = [], []; n, m = 28, 18; sk = '#8a4a24'
    for j in range(m + 1):
        t = j / m; y = -.20 + .36 * t; r = .155 * (math.sin(pi * (.16 + .80 * t)) ** .55)
        for i in range(n):
            a = i / n * 2 * pi; x, z = r * math.sin(a), r * 1.15 * math.cos(a); f = max(0, math.cos(a)) ** 6 if j not in (0, m) else 0
            z += .045 * f * math.exp(-((y + .02) / .045) ** 2) * (abs(x) < .05) + .03 * max(0, math.cos(a)) ** 3 * math.exp(-((y + .10) / .025) ** 2); P.append((x, y, z))
    g.add(P, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], col=sk, rough=.5)
    for s in (1, -1):
        ell(g, (s * .062, .035, .150), (.034, .020, .018), 12, 7, col='#f4efe2', rough=.35); ell(g, (s * .062, .033, .166), (.013, .015, .006), 8, 6, col='#120d0a', rough=.25); g.tube([(s * .025, .070, .165), (s * .06, .086, .158), (s * .105, .062, .130)], .007, 6, col='#160f0b'); ell(g, (s * .155, -.01, .01), (.018, .045, .030), 10, 6, col=hexc(sk) * .9, rough=.5); [g.box((s * (.085 + k * .016), -.05, .140 - k * .012), (.006, .05, .012), 0, m=ry(s * .7) if 0 else None, col='#2b140a') for k in range(3)]
    ell(g, (0, -.10, .160), (.050, .013, .018), 12, 6, col='#a02a1c', rough=.4); ell(g, (0, -.121, .157), (.046, .013, .018), 12, 6, col='#a02a1c', rough=.4); g.tube([(math.cos(a) * .165, .115, math.sin(a) * .185) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .022, 8, closed=True, col='#e3b32a', rough=.45); g.tube([(math.cos(a) * .150, .150, math.sin(a) * .168) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .020, 8, closed=True, col='#1f4fa8', rough=.45)
    # superstructure : plateau, serpent, deux oiseaux et une calebasse
    g.lathe([(.16, .15), (.18, .25), (.20, .255), (.215, .10)], 28, 'y', col='#c2331f', rough=.45); [ell(g, (.225 * math.cos(a), .212, .225 * math.sin(a)), (.018, .010, .018), 6, 4, col=('#f4efe2', '#e3b32a')[i % 2], rough=.4) for i, a in enumerate(np.linspace(0, 2 * pi, 20, endpoint=False))]
    g.lathe([(.21, .06), (.25, .10), (.33, .115), (.40, .08), (.43, .035), (.50, .028), (.52, .04), (.53, .01)], 18, 'y', col='#e8c98a', rough=.5); [g.tube([(.118 * math.cos(a + k * .06) * math.sin(.6 + k * .32), .27 + k * .028, .118 * math.sin(a + k * .06) * math.sin(.6 + k * .32)) for k in range(5)], .006, 5, col='#1f7a3a') for a in np.linspace(0, 2 * pi, 8, endpoint=False)]
    g.tube([(.19 * math.cos(t), .245 + .05 * t / 6 + .02 * math.sin(t * 5), .19 * math.sin(t)) for t in np.linspace(.3, 6.0, 30)], [.022 * min(1, .3 + i / 6, (32 - i) / 6) for i in range(30)], 8, col='#2a8a44', rough=.4)
    for s in (1, -1): ell(g, (s * .20, .30, .06), (.032, .036, .070), 12, 8, col='#f2ecdc', rough=.45); ell(g, (s * .20, .345, .125), (.022, .024, .026), 10, 7, col='#f2ecdc', rough=.45); g.cyl((s * .20, .342, .145), (s * .20, .330, .195), .009, .002, 7, col='#e08a1c'); g.box((s * .20, .31, -.03), (.035, .010, .09), .003, col='#1f4fa8')
    return g
def tambour(): g = Geo(); g.lathe([(0, .16), (.04, .17), (.55, .22), (.86, .25), (.90, .25)], 20, 'y', col='#7a4426', rough=.7, em=BOIS); g.lathe([(.90, .255), (.915, .24), (.918, .01)], 20, 'y', col='#e6d6b4', rough=.7); [g.cyl((.245 * math.cos(a), .84, .245 * math.sin(a)), (.30 * math.cos(a), .74, .30 * math.sin(a)), .016, n=6, col='#c9b08a') for a in np.linspace(0, 2 * pi, 8, endpoint=False)]; [g.lathe([(y, r + .006), (y + .05, r + .008)], 20, 'y', col=c, rough=.6) for y, r, c in ((.18, .182, '#c2281f'), (.38, .202, '#e8c33a'), (.58, .224, '#1c7a4a'))]; return g

# ------------------------------------------------------------ plantes
def bananier():
    g = Geo(); g.cyl((0, 0, 0), (.05, 2.0, 0), .17, .10, 10, col='#7d8a4a', rough=.8, em=PALME)
    for i in range(10):
        a = i * 2.4 + R(-.2, .2); L = R(1.7, 2.6); up = R(.7, 1.25); u = np.array([math.cos(a), 0, math.sin(a)]); t = np.array([-u[2], 0, u[0]]); K = 7; V = []; b = np.array([.05, 1.85, 0])
        for k in range(K + 1): q = k / K; c = b + u * L * (q * math.cos(up) + .25 * q * q) + [0, L * (q * math.sin(up) - .78 * q * q), 0]; w = .34 * math.sin(pi * min(1, .06 + q * .97)) ** .6 * (.6 + .4 * min(1, q * 4)); V += [c - t * w + [0, .10 * w, 0], c - [0, .03, 0], c + t * w + [0, .10 * w, 0]]
        for k in range(K): c = teinte('#5f8f2c' if R() < .8 else '#8f9a3a', .14); g.add([V[3 * k + d] for d in (0, 1, 2, 3, 4, 5)], [(0, 1, 4, 3), (1, 2, 5, 4)], col=c, rough=.55, em=7)
    return g
def roseau():   # touffe de plantes d'eau
    g = Geo()
    for i in range(46):
        a = R(0, 2 * pi); r = R(0, .75) ** .8; h = R(.7, 1.7); w = R(.014, .03); p = np.array([r * math.cos(a), -.25, r * math.sin(a)]); u = np.array([math.cos(a + R(-1, 1)), 0, math.sin(a + R(-1, 1))]); t = np.array([-u[2], 0, u[0]]); m = p + [0, h * .6, 0] + u * .08 * h; e = p + [0, h, 0] + u * .34 * h; g.add([p - t * w, p + t * w, m + t * w, m - t * w, e], [(0, 1, 2, 3), (3, 2, 4)], col=teinte('#6a8a34' if R() < .75 else '#a39a50', .2), rough=.7, em=7)
    return g
def nenuphar():
    g = Geo()
    for i in range(13): a, r = R(0, 2 * pi), R(.1, 1.3); s = R(.14, .27); x, z = r * math.cos(a), r * math.sin(a); g.add([(x, .012, z)] + [(x + s * math.cos(q), .014 + R(0, .012), z + s * math.sin(q)) for q in np.linspace(.2, 2 * pi - .2, 11) + a], [(0, i + 1, i) for i in range(1, 11)], col=teinte('#4f8a3a', .16), rough=.4, em=7)
    return g

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); only = sys.argv[2:]; pk = Pack()
    L = {'pn_mosquee': (mosquee, 22, 2.4), 'pn_musee0': (musee0, 14, 3.), 'pn_musee1': (musee1, 14, 3.), 'pn_musee2': (musee2, 14, 3.), 'pn_claire': (claire_voie, 10, 1.), 'pn_ponton0': (ponton, 16, .5), 'pn_ponton1': (lambda: ponton(1), 16, .5), 'pn_potager': (potager, 12, .4), 'pn_arrosoir': (arrosoir, 16, .3), 'pn_caisse': (caisse, 12, .3), 'pn_pont': (pont, 14, 1.5), 'pn_lampe': (lampe, 0, 1), 'pn_borne': (borne, 12, .5), 'pn_toffa': (toffa, 14, 1.), 'pn_grue': (grue, 0, 1),
         'pn_sobrado': (sobrado, 16, 1.6), 'pn_case0': (lambda: case(0), 16, 1.4), 'pn_case1': (lambda: case(1), 16, 1.4), 'pn_case2': (lambda: case(2), 16, 1.4), 'pn_tribune': (tribune, 12, 1.5), 'pn_barriere': (barriere, 0, 1), 'pn_zangbeto0': (lambda: zangbeto('#d9c79a', '#efe6cc'), 10, .4), 'pn_zangbeto1': (lambda: zangbeto('#2a2320', '#b8863a'), 10, .4), 'pn_zangbeto2': (lambda: zangbeto('#b0562c', '#e3b32a'), 10, .4),
         'pn_egungun0': (lambda: egungun('#7a1f5a', '#1f3f9a', '#c2281f'), 12, .4), 'pn_egungun1': (lambda: egungun('#0f6a5a', '#c2281f', '#1f3f9a'), 12, .4), 'pn_gelede': (gelede, 16, .15), 'pn_tambour': (tambour, 12, .4), 'pn_bananier': (bananier, 8, 1.), 'pn_roseau': (roseau, 0, 1), 'pn_nenuphar': (nenuphar, 0, 1)}
    coupe = {'pn_mosquee': 1.9, 'pn_claire': 2., 'pn_sobrado': 1.6, 'pn_case0': 1.1, 'pn_case1': 1.1, 'pn_case2': 1.1, 'pn_pont': 2.5, 'pn_tribune': 3}
    for k, (f, ao, d) in L.items():
        if only and k not in only: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d or 1, floor=.42, coupe=coupe.get(k, 0), ground=not re.search('ponton|pont$|gelede', k))
    pk.save(sys.argv[1] + '/portonovo')
