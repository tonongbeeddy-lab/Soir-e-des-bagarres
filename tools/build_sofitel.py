"""Sofitel de Cotonou : façade courbe par travées, rez-de-chaussée, hall, chambres, couloirs, terrasses, piscine et jardin.
Unités en mètres, façade vers +z (piscine). Une travée fait 5,6 m sur un cercle de 150 m : tous les modules se répètent en tournant autour du même centre.
Le même plan est écrit dans js/sofitel.js. Code de lumière 19 : pierre appareillée (travertin). Usage : python tools/build_sofitel.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_portonovo import *
from build_savalou import ell
PIERRE = 19; TRAV, TRAV2, SOMBRE = '#d4c4ab', '#c6b498', '#3a3835'
RAY, LB, HE = 150., 5.6, 3.3; DT = LB / RAY; hw = lambda z: (RAY - z) * math.tan(DT / 2)
Z_CH, Z_CO, Z_FO, Z_DO, Z_BA = 0., -8.2, -8.35, -10.45, -10.75   # façade, mur du couloir, couloir, mur du fond
st = dict(col=TRAV, rough=.86, em=PIERRE); st2 = dict(col=TRAV2, rough=.88, em=PIERRE); alu = dict(col='#4b4a48', rough=.45, metal=.5); bois = dict(col='#8a5a34', rough=.55, em=BOIS); boisf = dict(col='#5b3a22', rough=.5, em=BOIS)
def trap(g, z0, z1, y0, y1, r0=0., r1=0., **k):
    """Dalle de toute la largeur de la travée (retraits r0 à gauche, r1 à droite)."""
    P = [(-hw(z1) + r0, z1), (hw(z1) - r1, z1), (hw(z0) - r1, z0), (-hw(z0) + r0, z0)]; g.add([(x, y1, z) for x, z in P] + [(x, y0, z) for x, z in P], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], **k)
def cote(g, s, z0, z1, y0, y1, e, **k):
    """Mur le long de la limite de travée, côté s, épaisseur e vers l'intérieur."""
    a, b = s * hw(z0), s * hw(z1); P = [(a, z0), (b, z1), (b - s * e, z1), (a - s * e, z0)]; F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]; F = F if s > 0 else [f[::-1] for f in F]
    V = [(x, y1, z) for x, z in P] + [(x, y0, z) for x, z in P]; n = np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0]))[1]; g.add(V, F if n > 0 else [f[::-1] for f in F] if s > 0 else F, **k) if False else g.add(V, [f if (n > 0) else f[::-1] for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]], **k)
def B(g, x0, x1, y0, y1, z0, z1, bev=0, **k): g.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), bev, **k)
def mir(g): q = Geo(); q.join(g, m=np.diag([-1., 1, 1])); return q
def en(g, f, x, y, z, r=0., s=1.): q = Geo(); f(q); g.join(q, m=ry(r) * s, at=(x, y, z))

# ------------------------------------------------------------ façade côté piscine
LARG = 2.55   # demi-largeur de la baie vitrée
def dormant(g, y0, y1, z, xs, t=()):
    for x in xs: B(g, x - .035, x + .035, y0, y1, z - .05, z + .07, **alu)
    for y in (y0, *t, y1): B(g, xs[0], xs[-1], y - .035, y + .035, z - .05, z + .07, **alu)
def baie_etage(fin):
    g = Geo(); trap(g, Z_BA, 2.0, -.3, -.012, col='#ddccb2', rough=.9, em=BETON)
    trap(g, 1.98, 2.30, -.55, .38, **st); trap(g, 1.96, 2.33, .38, .43, col='#d8c8b0', rough=.8)
    trap(g, .06, 1.98, -.012, .012, col='#a89178', rough=.7, em=BETON)
    trap(g, .10, .22, -.335, -.30, .5, .5, col='#ffe2b0', rough=.6, em=8)          # ligne de lumière sous la dalle, pour le balcon d'en dessous
    if fin: q = Geo(); B(q, -.02, .80, -.55, 2.75, -.1, 2.46, .015, **st); g.join(q, at=(-hw(1.2) - .02, 0, 0))
    else: cote(g, -1, 0, 1.75, 0, 3.0, .10, col='#6a5c50', rough=.9, em=BETON)
    w = hw(0); B(g, -w, -LARG, 0, 3.0, -.14, .10, **st2); B(g, LARG, w, 0, 3.0, -.14, .10, **st2); B(g, -LARG, LARG, 2.62, 3.0, -.14, .10, **st2)
    dormant(g, .035, 2.6, 0, (-LARG, -.85, .85, LARG)); g.cyl((-hw(2.1) + (.8 if fin else .05), 1.06, 2.14), (hw(2.1), 1.06, 2.14), .022, n=6, col='#b9b6b0', metal=.8, rough=.3)
    return g
def vitre_etage():   # vitrage vu de dehors : verre bleu, voilages tirés sur les côtés
    g = Geo()
    for i, x in enumerate((-1.7, 0, 1.7)): g.box((x, 1.31, -.02), (1.66, 2.5, .012), 0, col='#5b87a2', rough=.10, metal=.35, em=18)
    for s, w in ((-1, .62), (1, .42)): g.box((s * (LARG - w / 2 - .06), 1.31, -.008), (w, 2.46, .008), 0, col='#b9ccd4', rough=.35, metal=.1, em=18)
    return g
def garde():   # garde-corps de verre, en matière transparente
    g = Geo(); g.add([(-hw(2.1), .42, 2.14), (hw(2.1), .42, 2.14), (hw(2.1), 1.05, 2.14), (-hw(2.1), 1.05, 2.14)], [(0, 1, 2, 3)], col='#a9c8d2', rough=.08); return g
def dos(fen):
    g = Geo()
    if fen:
        a = 1.05; w = hw(Z_BA)
        for s in (1, -1): x = sorted((s * a, s * w)); B(g, x[0], x[1], -.3, 3.0, Z_BA, Z_DO, **st)
        B(g, -a, a, -.3, .45, Z_BA, Z_DO, **st); B(g, -a, a, 2.5, 3.0, Z_BA, Z_DO, **st); B(g, -a - .06, a + .06, .38, .46, Z_BA - .08, Z_DO, **st2)
        dormant(g, .47, 2.48, -10.6, (-a + .04, 0, a - .04)); B(g, -w, w, 2.86, 3.0, Z_BA - .12, Z_BA, **st2)
    else: trap(g, Z_BA, Z_DO, -.3, 3.0, **st)
    return g
def vitre_dos(): g = Geo(); g.box((0, 1.47, -10.62), (2.0, 1.96, .012), 0, col='#4d7288', rough=.12, metal=.3, em=18); return g
def flanc(H=3.3, y0=-.55, porte_=False, e=.32):
    """Mur pignon, posé sur la limite de droite : x = 0 est la limite, le mur est vers +x."""
    g = Geo(); z0, z1 = Z_BA, 2.32
    if not porte_: B(g, 0, e, y0, y0 + H, z0, z1, .012, **st); return g
    a, b, h = -3.7, -1.3, 2.35; B(g, 0, e, y0, y0 + H, z0, a, 0, **st); B(g, 0, e, y0, y0 + H, b, z1, 0, **st); B(g, 0, e, h, y0 + H, a, b, 0, **st); B(g, 0, e, y0, .01, a, b, 0, **st2)
    for z in (a, (a + b) / 2, b): B(g, .10, .22, 0, h, z - .035, z + .035, **alu)
    B(g, .10, .22, h - .06, h, a, b, **alu); return g
def toit():
    g = Geo(); trap(g, Z_BA, 1.98, -.3, 0, col='#b5a993', rough=.95, em=BETON); trap(g, 1.7, 2.46, -.55, .62, **st); trap(g, 1.66, 2.5, .62, .69, col='#d8c8b0', rough=.8); trap(g, Z_BA, Z_BA + .3, -.3, .85, **st); trap(g, .10, .22, -.335, -.30, .5, .5, col='#ffe2b0', rough=.6, em=8)
    return g
def clim_toit():
    g = Geo()
    for i in range(3): B(g, -2 + i * 1.5, -.75 + i * 1.5, .15, 1.45, -6.6, -5.0, .03, col='#c9c7c0', rough=.6); g.cyl((-1.37 + i * 1.5, 1.45, -5.8), (-1.37 + i * 1.5, 1.5, -5.8), .46, n=14, col='#45484a', rough=.6)
    return g
def terrasse(perg):
    g = Geo(); trap(g, Z_BA, 2.0, -.3, -.01, col='#ddccb2', rough=.9, em=BETON); trap(g, 1.98, 2.30, -.55, .38, **st); trap(g, 1.96, 2.33, .38, .43, col='#d8c8b0', rough=.8); trap(g, Z_BA, Z_DO, -.3, 1.15, **st); trap(g, .10, .22, -.335, -.30, .5, .5, col='#ffe2b0', rough=.6, em=8)
    n = 34
    for i in range(n): z = Z_DO + (1.96 - Z_DO) * i / n; trap(g, z + .008, z + (1.96 - Z_DO) / n - .008, -.01, .022, col=teinte('#9a6b44', .10), rough=.7, em=BOIS)
    g.cyl((-hw(2.1), 1.06, 2.14), (hw(2.1), 1.06, 2.14), .022, n=6, col='#b9b6b0', metal=.8, rough=.3)
    if perg:   # cadre de pierre ouvert, comme à chaque recul de la vraie façade
        w = hw(1.9); B(g, w - .72, w, 0, 2.75, 1.5, 2.3, .015, **st); B(g, -hw(2) - .1, w, 2.75, 3.3, 1.62, 2.32, .015, **st); B(g, w - .5, w, 2.75, 3.3, -5.4, 1.7, .015, **st); B(g, w - .72, w, 0, 2.75, -5.6, -4.9, .015, **st); B(g, -hw(-5) - .1, w, 2.75, 3.3, -5.6, -5.1, .015, **st)
        for i in range(9): B(g, -w - .05, w - .4, 3.0, 3.14, -4.4 + i * .68, -4.3 + i * .68, **boisf)
    return g

# ------------------------------------------------------------ rez-de-chaussée (y = 0 : sol du hall, plafond à 6,3)
def verriere(g, y0, y1, z, xs, ys): dormant(g, y0, y1, z, xs, ys)
def rdc(k):
    g = Geo(); w = hw(0); trap(g, Z_BA, 1.5, -.95, -.012, **st2)
    if k == 0:      # salons bas, petit étage à balcon au-dessus
        q = Geo(); B(q, 0, 1.05, -.9, 6.05, -.5, 1.55, .015, **st); g.join(q, at=(-w - .02, 0, 0)); trap(g, -.35, 1.35, 2.98, 3.32, 1., 0, col='#ddccb2', rough=.9, em=BETON); trap(g, 1.3, 1.6, 2.86, 3.72, 1., 0, **st); trap(g, 1.0, 1.75, 5.7, 6.62, **st); trap(g, -.5, 1.05, 6.0, 6.3, col='#ddccb2', rough=.9, em=BETON); trap(g, -.1, .02, 5.96, 6.0, 1.2, .3, col='#ffe2b0', em=8); trap(g, -.1, .02, 2.94, 2.98, 1.2, .3, col='#ffe2b0', em=8)
        a = -w + 1.03; dormant(g, 0, 2.95, -.35, (a, a + 1.5, a + 3.0, w)); dormant(g, 3.35, 5.98, -.35, (a, a + 1.5, a + 3.0, w)); g.cyl((a, 4.32, 1.45), (w, 4.32, 1.45), .022, n=6, col='#b9b6b0', metal=.8, rough=.3)
        B(g, a, w, .02, 2.94, -.40, -.385, col='#54809a', rough=.10, metal=.35, em=18); B(g, a, w, 3.36, 5.98, -.40, -.385, col='#5b87a2', rough=.10, metal=.35, em=18)
    else:           # portail du hall : grands piliers et verrières de toute la hauteur
        q = Geo(); B(q, 0, 1.25, -.9, 5.35, -.6, 2.05, .02, **st); g.join(q, at=(-w - .02, 0, 0)); trap(g, 1.3, 2.35, 5.2, 7.0, **st); trap(g, 1.25, 2.4, 7.0, 7.08, col='#d8c8b0', rough=.8); trap(g, -.5, 1.4, 5.9, 6.3, col='#ddccb2', rough=.9, em=BETON); trap(g, .5, .64, 5.86, 5.9, 1.4, .3, col='#ffe2b0', em=8); trap(g, 1.3, 2.05, -.95, -.012, **st2)
        a = -w + 1.23; xs = [a, a + .95, -1.3 + .55, 1.3 + .55, w - .45, w] if k == 2 else list(np.linspace(a, w, 5)); ys = (2.72, 4.3) if k == 2 else (1.45, 2.9, 4.35)
        for x in xs: B(g, x - .04, x + .04, 0, 5.9, -.42, -.26, **alu) if not (k == 2 and -9 < x < -99) else None
        for y in (0, *ys, 5.88):
            if k == 2 and y == 0: B(g, xs[0], xs[2], -.02, .06, -.40, -.28, **alu); B(g, xs[3], xs[-1], -.02, .06, -.40, -.28, **alu); continue
            B(g, a, w, y - .035, y + .035, -.40, -.28, **alu)
        if k == 2: B(g, xs[2] - .07, xs[2] + .07, 0, 2.75, -.50, -.18, col='#b08a4a', rough=.35, metal=.8); B(g, xs[3] - .07, xs[3] + .07, 0, 2.75, -.50, -.18, col='#b08a4a', rough=.35, metal=.8); B(g, xs[2] - .07, xs[3] + .07, 2.68, 2.86, -.50, -.18, col='#b08a4a', rough=.35, metal=.8)
    return g
def vhall(k):    # vitrage du hall (matière transparente de près, opaque de loin)
    g = Geo(); w = hw(0); a = -w + 1.23; f = lambda x0, x1, y0, y1: g.add([(x0, y0, -.34), (x1, y0, -.34), (x1, y1, -.34), (x0, y1, -.34)], [(0, 1, 2, 3)], col='#5b87a2', rough=.08, metal=.3, em=18)
    if k == 1: f(a, w, 0, 5.9)
    else: f(a, -.75, 0, 2.7); f(1.85, w, 0, 2.7); f(a, w, 2.7, 5.9)
    return g
def rdos(k):     # arrière du rez-de-chaussée : 0 salons, 1 hall, 2 entrée
    g = Geo(); w = hw(Z_BA)
    def mur(x0, x1, y0, y1): B(g, x0, x1, y0, y1, Z_BA, Z_DO, **st)
    trap(g, Z_BA - .02, Z_BA + .3, -.95, 0, **st2)
    if k == 2: a, h0, h1 = 1.35, 0, 3.0
    else: a, h0, h1 = 1.5, 1.1, 5.2
    mur(-w, -a, 0, 6.3); mur(a, w, 0, 6.3); mur(-a, a, h1, 6.3)
    if h0: mur(-a, a, 0, h0)
    dormant(g, h0 + .03, h1 - .03, -10.6, (-a + .04, a - .04) if k == 2 else (-a + .04, 0, a - .04), () if k == 2 else (3.1,)); trap(g, Z_BA - .15, Z_BA, 5.9, 6.3, **st2)
    if k == 2: B(g, -a - .3, a + .3, 0, h1 + .3, Z_BA - .06, Z_BA, col='#b08a4a', rough=.35, metal=.7) if False else None; [B(g, s * a - .09, s * a + .09, 0, h1 + .09, Z_BA - .08, Z_DO + .05, col='#b08a4a', rough=.35, metal=.8) for s in (1, -1)]; B(g, -a - .09, a + .09, h1 - .09, h1 + .09, Z_BA - .08, Z_DO + .05, col='#b08a4a', rough=.35, metal=.8)
    else: B(g, -a, a, h0 + .02, h1 - .02, -10.63, -10.615, col='#4d7288', rough=.12, metal=.3, em=18)
    return g
def tour():      # cage d'ascenseur, du sol au-dessus du toit
    g = Geo(); H = .9 + 6.6 + 6 * HE + 2.6; B(g, -2.1, 2.1, -.9, H - .9, -13.4, Z_BA + .02, .02, **st); B(g, -.7, .7, 1.2, H - 2.6, -13.46, -13.38, col='#4d7288', rough=.12, metal=.3, em=18); [B(g, -.72, .72, 1.2 + i * 1.65, 1.26 + i * 1.65, -13.50, -13.4, **alu) for i in range(16)]; B(g, -2.25, 2.25, H - .9, H - .6, -13.55, Z_BA + .02, .02, **st2)
    return g
def marquise():  # auvent de l'entrée, côté rue
    g = Geo(); W, D = 5.6, 8.2
    for x in (-W + .7, W - .7): B(g, x - .55, x + .55, -.9, 4.3, -D + .5, -D + 1.6, .02, **st)
    B(g, -W, W, 4.3, 5.15, -D, 0, .02, **st); B(g, -W + .3, W - .3, 4.24, 4.3, -D + .3, 0, col='#9a6b44', rough=.6, em=BOIS)
    for i in range(3):
        for j in range(3): x, z = -3.4 + i * 3.4, -1.6 - j * 2.4; g.cyl((x, 4.2, z), (x, 4.245, z), .16, n=12, col='#fff0d0', em=9, rough=.5); g.cyl((x, 4.215, z), (x, 4.24, z), .21, n=12, col='#b08a4a', metal=.7, rough=.3)
    B(g, -4.2, 4.2, -.95, 0, -3.4, 0, .01, **st2)
    for i in range(4): B(g, -4.2 - (i + 1) * 0, 4.2, -.95, -.18 * (i + 1), -3.4 - .34 * (i + 1), -3.4 - .34 * i, **st2)
    for s in (1, -1): B(g, s * 4.2 - .3, s * 4.2 + .3, -.95, .35, -4.9, 0, .02, **st)
    return g
def sol_terrasse(k):   # devant le rez-de-chaussée : esplanade, banquettes de pierre, haies ; k = 1 : grand escalier
    g = Geo(); trap(g, 1.5, 8., -.95, -.004, col='#c4ab8c', rough=.8, em=BETON)
    if k == 0:
        trap(g, 7.6, 8.05, -.95, .42, **st); trap(g, 7.55, 8.1, .42, .47, col='#d8c8b0', rough=.8); trap(g, 13.6, 14., -.95, -.38, **st); trap(g, 13.55, 14.05, -.38, -.33, col='#d8c8b0', rough=.8)
        for i in range(26): x = R(-2.6, 2.6); ell(g, (x, .10 + R(-.05, .1), 7.0 + R(-.2, .2)), (R(.28, .42), R(.25, .4), R(.28, .4)), 8, 5, col=teinte('#4f7a2c', .2), rough=.95, em=0)
        trap(g, 6.5, 7.6, -.05, .10, .1, .1, col='#5a4a35', rough=.95)
    else:
        for i in range(5): trap(g, 8. + .5 * i, 8.5 + .5 * i, -.95, -.17 * (i + 1) + .012, **st2)
        trap(g, 10.5, 14.05, -.95, -.835, col='#c4ab8c', rough=.8, em=BETON)
    return g

# ------------------------------------------------------------ mobilier
drap, creme, cuir = dict(col='#f1ede4', rough=.95), dict(col='#d9cdb8', rough=.95), dict(col='#5a3d2a', rough=.5)
laiton = dict(col='#b8924e', rough=.32, metal=.85); marbre = dict(col='#e9e2d6', rough=.18)
def coussin(g, x, y, z, a, b, c, rot=None, **k):
    q = Geo(); q.loft([(-c / 2, 0, a * .40, b * .40, .55), (-c * .36, 0, a * .48, b * .47, .45), (0, 0, a * .5, b * .5, .4), (c * .36, 0, a * .48, b * .47, .45), (c / 2, 0, a * .40, b * .40, .55)], 16, **k); g.join(q, m=rot, at=(x, y, z))
def lampe_chevet(g, x, y, z, h=.42): g.cyl((x, y, z), (x, y + .02, z), .08, n=12, **laiton); g.cyl((x, y, z), (x, y + h * .6, z), .014, n=6, **laiton); q = Geo(); q.lathe([(0, .15), (h * .45, .11)], 16, 'y', col='#ffe9c4', rough=.9, em=9); q.lathe([(h * .45, .11), (0, .15)], 16, 'y', col='#ffe9c4', rough=.9, em=9); g.join(q, at=(x, y + h * .55, z))
def lit(g):      # tête vers -x, centré en z
    B(g, -1.02, 1.02, .08, .30, -.98, .98, .03, **boisf); B(g, -1.0, 1.0, .28, .52, -.96, .96, .07, seg=3, **drap); B(g, -.55, 1.04, .44, .60, -1.03, 1.03, .06, seg=3, **drap)
    for s in (1, -1): B(g, -.55, 1.03, .14, .52, s * 1.03 - .025, s * 1.03 + .025, .02, seg=2, **drap)
    B(g, 1.01, 1.06, .14, .54, -1.02, 1.02, .02, seg=2, **drap); B(g, .38, .98, .598, .622, -1.045, 1.045, .01, col='#ffffff', rough=.95, tint=1); [B(g, .38, .98, .20, .61, s * 1.055 - .012, s * 1.055 + .012, .008, col='#ffffff', rough=.95, tint=1) for s in (1, -1)]
    B(g, -.62, -.30, .585, .635, -1.02, 1.02, .02, seg=2, col='#e6e0d4', rough=.95)
    for s in (1, -1): coussin(g, -.74, .70, s * .48, .20, .52, .80, rz(.42), **drap); coussin(g, -.60, .69, s * .47, .16, .44, .62, rz(.55), col='#f7f4ee', rough=.95)
    coussin(g, -.44, .68, 0, .14, .32, .52, rz(.6), col='#ffffff', rough=.95, tint=1)
def fauteuil(g): 
    B(g, -.40, .40, .16, .42, -.38, .40, .07, seg=3, **creme); B(g, -.42, .42, .30, .86, -.46, -.26, .08, seg=3, **creme); [B(g, s * .42 - .08, s * .42 + .08, .16, .62, -.44, .38, .06, seg=3, **creme) for s in (1, -1)]; coussin(g, 0, .47, .06, .62, .14, .58, None, **creme); coussin(g, .02, .62, -.16, .42, .36, .13, rx(-.2), col='#ffffff', rough=.95, tint=1)
    [g.cyl((sx * .34, 0, sz), (sx * .34, .17, sz), .02, .028, n=6, **boisf) for sx in (1, -1) for sz in (.32, -.36)]
def gueridon(g, h=.5, r=.28): g.cyl((0, h - .03, 0), (0, h, 0), r, n=20, **marbre); g.cyl((0, .02, 0), (0, h - .03, 0), .022, n=8, **laiton); g.cyl((0, 0, 0), (0, .02, 0), r * .62, n=18, **laiton)
def chaise(g):
    B(g, -.23, .23, .42, .50, -.22, .24, .03, seg=2, col='#ffffff', rough=.95, tint=1); B(g, -.22, .22, .54, .92, -.27, -.22, .02, seg=2, col='#ffffff', rough=.95, tint=1); [g.cyl((sx * .20, 0, sz * 1.1), (sx * .19, .43 if sz > 0 else .92, sz), .018, n=6, **boisf) for sx in (1, -1) for sz in (.20, -.22)]
def plante(g, h=1.5):
    q = Geo(); q.lathe([(0, .20), (.04, .22), (.42, .29), (.46, .30), (.44, .26), (.40, .25)], 18, 'y', col='#3b3632', rough=.5); q.cyl((0, .38, 0), (0, .40, 0), .25, n=14, col='#4a3524', rough=.95); g.join(q)
    for i in range(15):
        a, e = i * 2.4, R(.35, .85); L = h * R(.7, 1.0); P = [(math.cos(a) * e * t * L * .6, .40 + L * (t - .32 * t * t * e * 1.6), math.sin(a) * e * t * L * .6) for t in np.linspace(0, 1, 7)]; d = np.array([-math.sin(a), 0, math.cos(a)]); V = []
        for j, p in enumerate(P): t = j / 6; w = .075 * math.sin(min(1, t * 1.25 + .12) * pi) ** .8 * (h / 1.5) + .004; V += [np.array(p) - d * w, np.array(p) + d * w + [0, .0, 0]]
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(6)]; c = teinte('#3f7030', .22); g.add(V, F, col=c, rough=.6); g.add(np.array(V) - [0, .004, 0], [f[::-1] for f in F], col=c * .8, rough=.6)
def rideau(g, x0, x1, y0, y1, z, n=7, **k):
    m = n * 4; X = np.linspace(x0, x1, m + 1); P = [(x, y, z + .05 * math.sin(i / 4 * 2 * pi) * (1 if y == y0 else .7)) for y in (y0, y1) for i, x in enumerate(X)]; F = [(i, i + 1, m + 2 + i, m + 1 + i) for i in range(m)]; g.add(P, F, **k); g.add(np.array(P) - [0, 0, .006], [f[::-1] for f in F], **k)
def tableau(g, x0, x1, y0, y1, z, cols):   # tissu appliqué : bandes et losanges
    B(g, x0 - .05, x1 + .05, y0 - .05, y1 + .05, z, z + .025, **boisf); B(g, x0, x1, y0, y1, z + .02, z + .032, col=cols[0], rough=.95); n = max(2, int((x1 - x0) / .32)); w = (x1 - x0) / n
    for i in range(n):
        x = x0 + (i + .5) * w; h = (y1 - y0)
        for j, (a, c) in enumerate(((.44, cols[1]), (.28, cols[2]), (.13, cols[3]))): g.add([(x - w * a, y0 + h / 2, z + .034 + j * .002), (x, y0 + h / 2 - h * a * .8, z + .034 + j * .002), (x + w * a, y0 + h / 2, z + .034 + j * .002), (x, y0 + h / 2 + h * a * .8, z + .034 + j * .002)], [(0, 1, 2, 3)], col=cols[(1 + (i + j) % 3)], rough=.95)
    for y in (y0 + .04, y1 - .08): B(g, x0, x1, y, y + .04, z + .03, z + .036, col=cols[2], rough=.95)
ART = ('#7a2a1e', '#d9a02b', '#1f2a33', '#e9e0cc')

# ------------------------------------------------------------ chambre (x : gauche tête de lit, droite télévision ; entrée au fond à droite)
XP, ZB = 1.55, -5.3   # axe de la porte ; cloison de la salle d'eau
def chambre(suite):
    g = Geo(); mur = dict(col='#e4dac8', rough=.92); mur2 = dict(col='#efe8da', rough=.92)
    n = 22
    for i in range(n): z0 = ZB + 5.2 * i / n; trap(g, z0 + .004, z0 + 5.2 / n - .002, -.012, .012, .08, .08, col=teinte('#a5764a', .07), rough=.42, em=BOIS)
    trap(g, Z_CO, ZB, -.012, .012, .08, .08, col='#cfc3ad', rough=.25); B(g, -.62, 2.05, .012, .026, -4.35, -.95, .006, col='#ffffff', rough=.98, tint=1)
    trap(g, Z_CO, -.1, 2.80, 2.84, col='#f4f0e6', rough=.95)
    for s in (1, -1): cote(g, s, -4.9, -.5, 2.70, 2.80, .34, col='#f4f0e6', rough=.95); cote(g, s, -4.9, -.5, 2.765, 2.785, .37, col='#ffe6bd', em=9, rough=.9)
    B(g, .3, hw(-6) - .1, 2.5, 2.8, Z_CO, ZB, col='#f4f0e6', rough=.95); [g.cyl((1.5, 2.485, z), (1.5, 2.50, z), .06, n=10, col='#fff0d0', em=9, rough=.5) for z in (-7.4, -6.1)]
    cote(g, -1, Z_CO, -.1, 0, 2.84, .10, **mur)
    if suite: cote(g, 1, Z_CO, -3.7, 0, 2.84, .10, **mur); cote(g, 1, -1.3, -.1, 0, 2.84, .10, **mur); cote(g, 1, -3.7, -1.3, 2.35, 2.84, .10, **mur)
    else: cote(g, 1, Z_CO, -.1, 0, 2.84, .10, **mur)
    w = hw(Z_CO); B(g, -w, XP - .5, 0, 2.84, Z_FO + .01, Z_CO, **mur2); B(g, XP + .5, w, 0, 2.84, Z_FO + .01, Z_CO, **mur2); B(g, XP - .5, XP + .5, 2.15, 2.84, Z_FO + .01, Z_CO, **mur2)
    for s in (1, -1): cote(g, s, ZB, -.12, 0, .10, .125, col='#f6f2ea', rough=.7)
    # côté intérieur de la façade
    B(g, -hw(0), -LARG, 0, 2.84, -.17, -.14, **mur2); B(g, LARG, hw(0), 0, 2.84, -.17, -.14, **mur2); B(g, -LARG, LARG, 2.60, 2.84, -.17, -.14, **mur2)
    rideau(g, -2.66, -1.75, .03, 2.74, -.32, 6, col='#ffffff', rough=.95, tint=1); rideau(g, 2.0, 2.62, .03, 2.74, -.32, 4, col='#ffffff', rough=.95, tint=1); rideau(g, -1.8, -1.2, .03, 2.74, -.26, 5, col='#f5f1e8', rough=.95); B(g, -2.7, 2.66, 2.74, 2.80, -.42, -.2, **mur2)
    # tête de lit
    x = -hw(-2.9) + .10; B(g, x, x + .05, .02, 2.45, -5.05, -.75, 0, **bois); [B(g, x + .05, x + .062, .02, 2.45, z - .008, z + .008, 0, col='#4a2e1a', rough=.6) for z in np.linspace(-5.05, -.75, 9)]; B(g, x + .05, x + .13, .35, 1.28, -4.0, -1.8, .04, seg=2, col='#b79f80', rough=.95); [B(g, x + .125, x + .137, .38, 1.25, z - .008, z + .008, 0, col='#8f7a5e', rough=.95) for z in np.linspace(-3.6, -2.2, 5)]
    q = Geo(); tableau(q, -.95, .95, 0, .62, 0, ART); g.join(q, m=ry(pi / 2), at=(x + .05, 1.52, -2.9)); en(g, lit, x + 1.18, 0, -2.9)
    for z in (-4.32, -1.48): B(g, x + .06, x + .52, .22, .50, z - .27, z + .27, .015, **boisf); B(g, x + .06, x + .53, .50, .53, z - .28, z + .28, .006, **marbre); B(g, x + .525, x + .54, .33, .39, z - .06, z + .06, **laiton); lampe_chevet(g, x + .28, .53, z)
    B(g, x + .20, x + .34, .53, .60, -4.18, -4.08, .01, col='#17181b', rough=.4)   # téléphone
    # mur de la télévision
    X = hw(-3) - .10; z0, z1 = (-5.2, -3.85) if suite else (-4.9, -1.5); B(g, X - .06, X, .02, 2.45, z0, z1, 0, **bois); B(g, X - .52, X - .06, .50, .76, z0 + .08, z1 - .08, .012, **boisf); B(g, X - .53, X - .06, .76, .785, z0 + .06, z1 - .06, .006, **marbre)
    B(g, X - .50, X - .08, .02, .52, z0 + .1, z0 + .68, .01, col='#2b2a2a', rough=.35); B(g, X - .515, X - .50, .30, .34, z0 + .16, z0 + .62, **laiton)   # réfrigérateur
    zt = (z0 + z1) / 2 + (0 if suite else .1); t = .58 if suite else .82; B(g, X - .11, X - .06, 1.12, 1.12 + t * 1.14, zt - t, zt + t, .012, col='#0c0d0f', rough=.25)
    [g.cyl((X - .28 + i * .07, .785, z0 + .28), (X - .28 + i * .07, .95, z0 + .28), .025, .018, n=8, col=c, rough=.15) for i, c in enumerate(('#2f5b3a', '#6a4a22'))]; B(g, X - .42, X - .22, .785, .80, z0 + .5, z0 + .8, .004, **laiton); [g.cyl((X - .30, .80, z0 + .58 + i * .1), (X - .30, .88, z0 + .58 + i * .1), .03, .035, n=10, col='#e8eef0', rough=.1) for i in (0, 1)]
    if not suite: B(g, X - .56, X - .06, .74, .785, z1 - 1.25, z1 - .06, .006, **boisf); en(g, chaise, X - .62, .012, z1 - .66, pi / 2); B(g, X - .40, X - .16, .785, .80, z1 - .9, z1 - .5, .002, col='#f6f3ea', rough=.9)
    en(g, fauteuil, -1.75, .012, -.98, pi * .62) if False else None
    en(g, fauteuil, 1.35, .012, -.92, pi + .75) if suite else en(g, fauteuil, .15, .012, -.95, pi); en(g, gueridon, .62 if suite else -.62, .012, -.72); q = Geo(); q.cyl((0, 0, 0), (0, .16, 0), .035, .045, n=10, col='#d8e2e4', rough=.1); [ell(q, (R(-.07, .07), .22 + R(0, .07), R(-.07, .07)), (.045, .04, .045), 7, 5, col=c, rough=.9) for c in ('#c9402e', '#e8b04a', '#e9e0cc', '#c9402e', '#d8748a')]; g.join(q, at=(.62 if suite else -.62, .51, -.72))
    # penderie de l'entrée
    X = hw(-7) - .10; B(g, X - .58, X, 0, 2.5, -7.9, -6.0, .008, **bois); [B(g, X - .59, X - .578, .06, 2.44, z - .006, z + .006, col='#3a2415', rough=.6) for z in (-7.27, -6.63)]; [B(g, X - .62, X - .59, .95, 1.35, z - .01, z + .01, **laiton) for z in (-7.20, -6.70)]
    # salle d'eau
    a, b = -hw(-7) + .10, .25; carre = dict(col='#d6ccb9', rough=.22); B(g, b, b + .10, 0, 2.5, Z_CO, -6.75, **mur2); B(g, b, b + .10, 2.12, 2.84, -6.75, -5.75, **mur2); B(g, b, b + .10, 0, 2.84, -5.75, ZB, **mur2); B(g, b, b + .1, 2.5, 2.84, Z_CO, -6.7, **mur2)
    B(g, a, b + .10, 0, .95, ZB - .10, ZB, **mur2); B(g, a, b + .1, 2.4, 2.84, ZB - .10, ZB, **mur2); [B(g, x - .02, x + .02, .95, 2.4, ZB - .07, ZB - .03, **alu) for x in (a + .02, (a + b) / 2, b)]
    B(g, a, a + .02, 0, 2.6, Z_CO, ZB - .1, **carre); B(g, a, b, 0, 2.6, Z_CO, Z_CO + .02, **carre); trap(g, Z_CO, ZB - .1, 2.6, 2.63, 0, 2.6, col='#f4f0e6', rough=.95); [g.cyl((x, 2.585, -6.7), (x, 2.60, -6.7), .06, n=10, col='#fff4dc', em=9, rough=.5) for x in (-1.9, -.6)]
    for i in range(1, 5): B(g, a, a + .024, .52 * i - .003, .52 * i + .003, Z_CO, ZB - .1, col='#a89c88', rough=.6); B(g, a, b, .52 * i - .003, .52 * i + .003, Z_CO, Z_CO + .024, col='#a89c88', rough=.6)
    # vasque et miroir (mur du fond), douche au coin, toilettes, serviettes
    B(g, -1.35, .12, .48, .84, Z_CO + .02, Z_CO + .56, .012, **boisf); B(g, -1.37, .14, .84, .88, Z_CO + .02, Z_CO + .58, .006, **marbre); [en(g, lambda q: q.lathe([(0, .10), (.03, .17), (.11, .20), (.115, .185), (.04, .13), (.03, .01)], 18, 'y', col='#fbfaf6', rough=.12), x, .88, Z_CO + .32) for x in (-.98, -.26)]; [g.tube([(x, .88, Z_CO + .08), (x, 1.10, Z_CO + .08), (x, 1.13, Z_CO + .14), (x, 1.10, Z_CO + .20)], .012, 6, col='#c9ccce', metal=.9, rough=.15) for x in (-.98, -.26)]
    B(g, -1.32, .09, 1.12, 2.02, Z_CO + .022, Z_CO + .04, .004, col='#8e9da3', rough=.16, metal=.25); B(g, -1.36, .13, 2.03, 2.07, Z_CO + .02, Z_CO + .06, col='#fff2d6', em=9, rough=.8)
    x1 = a + 1.12; B(g, a, x1, 0, .03, Z_CO, Z_CO + 1.25, .006, col='#8f857a', rough=.4); g.tube([(a + .06, 1.0, Z_CO + .55), (a + .06, 2.22, Z_CO + .55), (a + .40, 2.26, Z_CO + .55)], .012, 6, col='#c9ccce', metal=.9, rough=.15); g.cyl((a + .42, 2.21, Z_CO + .55), (a + .42, 2.235, Z_CO + .55), .13, n=18, col='#c9ccce', metal=.9, rough=.15); [B(g, x1 - .015, x1 + .015, 0, 2.1, z - .015, z + .015, **alu) for z in (Z_CO + .03, Z_CO + 1.24)]; B(g, x1 - .012, x1 + .012, 2.08, 2.11, Z_CO, Z_CO + 1.25, **alu)
    q = Geo(); B(q, -.18, .18, .0, .38, -.30, .02, .04, seg=2, col='#fbfaf6', rough=.12); q.loft([(-.02, .36, .19, .05, .8), (.10, .36, .20, .06, .8), (.32, .36, .17, .05, .9), (.40, .36, .08, .04, 1)], 16, col='#fbfaf6', rough=.12); B(q, -.20, .20, .40, .78, -.34, -.18, .02, seg=2, col='#fbfaf6', rough=.12); g.join(q, m=ry(pi / 2), at=(a + .36, .012, -6.05))
    B(g, -.9, -.2, 1.02, 1.05, ZB - .17, ZB - .14, col='#c9ccce', metal=.9, rough=.15); [B(g, x - .16, x + .16, .52, 1.06, ZB - .185, ZB - .125, .015, seg=2, **drap) for x in (-.74, -.36)]
    return g
def vchambre(suite):   # vitres vues de dedans (matière transparente) : baie, douche, cloison de la salle d'eau ; la porte de la baie est ouverte
    g = Geo(); f = lambda P: g.add(P, [(0, 1, 2, 3), (3, 2, 1, 0)], col='#9fb8c2', rough=.06); h = lambda x0, x1, y0, y1, z: f([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); h(-LARG, -.85, .05, 2.58, 0); h(-.85, .85, .05, 2.58, 0); a, b = -hw(-7) + .10, .25
    x1 = a + 1.12; f([(x1, .03, Z_CO), (x1, .03, Z_CO + 1.25), (x1, 2.08, Z_CO + 1.25), (x1, 2.08, Z_CO)]); h(a, b, .95, 2.4, ZB - .05)
    return g
def couloir(s):
    """Couloir d'étage, travée courante ; s : côté de la porte."""
    g = Geo(); trap(g, Z_DO, Z_FO, -.012, .014, col='#6b2f2a', rough=.98); [trap(g, z - .05, z + .05, .014, .017, col='#c79a4e', rough=.98) for z in (Z_DO + .28, Z_FO - .28)]
    for i in range(7): x = -2.4 + i * .8; g.add([(x - .22, .018, -9.4), (x, .018, -9.12), (x + .22, .018, -9.4), (x, .018, -9.68)], [(0, 1, 2, 3)], col='#a9783c', rough=.98); g.add([(x - .11, .02, -9.4), (x, .02, -9.26), (x + .11, .02, -9.4), (x, .02, -9.54)], [(0, 1, 2, 3)], col='#3b1a18', rough=.98)
    trap(g, Z_DO, Z_FO, 2.62, 2.66, col='#f4f0e6', rough=.95); [g.cyl((x, 2.60, -9.4), (x, 2.62, -9.4), .07, n=10, col='#fff0d0', em=9, rough=.5) for x in (-1.4, 1.4)]
    x = s * XP; w = hw(Z_FO); m = dict(col='#d9ccb4', rough=.92); z0, z1 = Z_FO - .0, Z_FO + .008; B(g, -w, x - .5, 0, 2.62, z0 - .01, z1, **m); B(g, x + .5, w, 0, 2.62, z0 - .01, z1, **m); B(g, x - .5, x + .5, 2.15, 2.62, z0 - .01, z1, **m)
    for e in (1, -1): B(g, x + e * .5 - .05, x + e * .5 + .05, 0, 2.20, Z_FO - .04, Z_CO + .03, .006, **boisf)
    B(g, x - .55, x + .55, 2.13, 2.23, Z_FO - .04, Z_CO + .03, .006, **boisf); B(g, x - s * .78 - .045, x - s * .78 + .045, 1.02, 1.16, Z_FO - .035, Z_FO - .005, .005, col='#1c1d20', rough=.3)
    w = hw(Z_DO); a = 1.05; m2 = dict(col='#e4dac8', rough=.92); B(g, -w, -a, 0, 2.62, Z_DO, Z_DO + .01, **m2); B(g, a, w, 0, 2.62, Z_DO, Z_DO + .01, **m2); B(g, -a, a, 0, .47, Z_DO, Z_DO + .01, **m2); B(g, -a, a, 2.48, 2.62, Z_DO, Z_DO + .01, **m2)
    trap(g, Z_DO, Z_DO + .03, 0, .10, col='#5b3a22', rough=.5)
    for x0, x1 in ((-hw(Z_FO), x - .56), (x + .56, hw(Z_FO))): B(g, x0, x1, 0, .10, Z_FO - .03, Z_FO, **boisf)
    X = -s * 1.35; q = Geo(); tableau(q, -.55, .55, 0, .8, 0, ART if s > 0 else ('#24404a', '#e9e0cc', '#c9402e', '#d9a02b')); g.join(q, m=ry(pi), at=(X, 1.05, Z_FO - .012))
    for e in (-1.65, 1.65): q = Geo(); q.lathe([(0, .05), (.03, .085), (.26, .085), (.29, .05)], 12, 'y', col='#ffe6bd', em=9, rough=.8); g.join(q, at=(e, 1.62, Z_DO + .10)); B(g, e - .05, e + .05, 1.64, 1.88, Z_DO + .01, Z_DO + .03, **laiton)
    return g
def fond_couloir():    # derrière l'ascenseur : mur plein
    g = Geo(); w = hw(Z_DO); B(g, -w, w, 0, 2.62, Z_DO + .01, Z_DO + .02, col='#8a5a34', rough=.55, em=BOIS); return g
def bout():            # mur au bout du couloir, posé sur la limite de travée
    g = Geo(); B(g, -.08, 0, 0, 2.66, Z_DO, Z_FO, col='#d9ccb4', rough=.92); q = Geo(); tableau(q, -.5, .5, 0, 1.3, 0, ('#24404a', '#e9e0cc', '#c9402e', '#d9a02b')); g.join(q, m=ry(-pi / 2), at=(-.085, .8, -9.4)); return g
def porte_ch():        # vantail : charnière à x = 0, largeur vers +x, face couloir vers -z
    g = Geo(); B(g, .01, .985, .012, 2.12, -.025, .025, .004, col='#7a4e2c', rough=.5, em=BOIS + 20)
    for z in (-.027, .027): [B(g, .14, .86, y0, y1, z - .004, z + .004, .003, col='#6a4226', rough=.5, em=BOIS + 20) for y0, y1 in ((.18, .95), (1.12, 1.98))]; B(g, .87, .93, .95, 1.14, z - .012, z + .012, .004, **laiton); s = 1 if z > 0 else -1; g.tube([(.90, 1.06, z), (.90, 1.06, z + s * .05), (.78, 1.06, z + s * .055)], .010, 6, **laiton)
    g.cyl((.5, 1.52, -.034), (.5, 1.52, .034), .012, n=8, **laiton); return g
def ascenseur():       # portes palières, face vers +z, posées contre le mur
    g = Geo(); ac = dict(col='#b9b4aa', rough=.28, metal=.9); [B(g, s * .37 - .345, s * .37 + .345, 0, 2.12, .02, .05, .004, **ac) for s in (1, -1)]; B(g, -.012, .012, 0, 2.12, .03, .055, col='#2a2a2c', rough=.6)
    [B(g, s * .80 - .09, s * .80 + .09, 0, 2.32, 0, .10, .008, **laiton) for s in (1, -1)]; B(g, -.89, .89, 2.12, 2.36, 0, .10, .008, **laiton); B(g, -.22, .22, 2.17, 2.31, .10, .108, col='#0c0d0f', rough=.3)
    B(g, 1.02, 1.14, 1.0, 1.34, 0, .02, .004, **laiton); [g.cyl((1.08, y, .02), (1.08, y, .03), .028, n=12, col='#ffe6bd', em=9, rough=.5) for y in (1.10, 1.24)]; return g

# ------------------------------------------------------------ hall
def hall():
    g = Geo(); trap(g, Z_DO, -.3, -.012, .0, col='#e2d8c6', rough=.10); [trap(g, z - .07, z + .07, 0, .002, col='#5b4632', rough=.12) for z in (-9.7, -1.1)]; B(g, -hw(-5) - .07, -hw(-5) + .07, 0, .002, -9.7, -1.1, col='#5b4632', rough=.12)
    trap(g, Z_DO, -.3, 6.20, 6.30, col='#efe8da', rough=.95); [trap(g, z - .13, z + .13, 5.92, 6.20, **boisf) for z in np.linspace(-9.7, -1.2, 9)]; [trap(g, z - .03, z + .03, 6.17, 6.20, .3, .3, col='#ffe6bd', em=9, rough=.8) for z in np.linspace(-9.2, -1.7, 8)]
    w = hw(Z_DO); a = 1.5
    for x0, x1, y0, y1 in ((-w, -a, 0, 6.2), (a, w, 0, 6.2), (-a, a, 0, 1.1), (-a, a, 5.2, 6.2)): B(g, x0, x1, y0, y1, Z_DO, Z_DO + .03, col='#d9c7a8', rough=.35)
    for x in np.arange(-w + .15, -a, .22): B(g, x - .04, x + .04, 0, 6.2, Z_DO + .03, Z_DO + .09, **bois)
    for x in np.arange(a + .1, w, .22): B(g, x - .04, x + .04, 0, 6.2, Z_DO + .03, Z_DO + .09, **bois)
    return g
def hallporte():       # dessus de l'entrée côté rue : même mur, percé d'une porte
    g = Geo(); trap(g, Z_DO, -.3, -.012, .0, col='#e2d8c6', rough=.10); [trap(g, z - .07, z + .07, 0, .002, col='#5b4632', rough=.12) for z in (-9.7, -1.1)]; B(g, -hw(-5) - .07, -hw(-5) + .07, 0, .002, -9.7, -1.1, col='#5b4632', rough=.12)
    trap(g, Z_DO, -.3, 6.20, 6.30, col='#efe8da', rough=.95); [trap(g, z - .13, z + .13, 5.92, 6.20, **boisf) for z in np.linspace(-9.7, -1.2, 9)]; [trap(g, z - .03, z + .03, 6.17, 6.20, .3, .3, col='#ffe6bd', em=9, rough=.8) for z in np.linspace(-9.2, -1.7, 8)]
    w = hw(Z_DO); a = 1.35
    for x0, x1, y0, y1 in ((-w, -a, 0, 6.2), (a, w, 0, 6.2), (-a, a, 3.0, 6.2)): B(g, x0, x1, y0, y1, Z_DO, Z_DO + .03, col='#d9c7a8', rough=.35); [B(g, x - .04, x + .04, y0, y1, Z_DO + .03, Z_DO + .09, **bois) for x in np.arange(x0 + .12, x1 - .04, .22)]
    return g
def bouthall():        # mur du bout du hall : bois, grande tenture ; limite à x = 0, le hall est vers -x
    g = Geo(); B(g, -.12, 0, 0, 6.2, Z_DO, -.3, **bois); [B(g, -.15, -.12, 0, 6.2, z - .03, z + .03, **boisf) for z in np.arange(-10.2, -.4, .8)]; q = Geo(); tableau(q, -2.4, 2.4, 0, 2.3, 0, ART); g.join(q, m=ry(-pi / 2), at=(-.16, 2.9, -5.2)); [B(g, -.19, -.12, 2.6, 2.7, z - .3, z + .3, col='#ffe6bd', em=9, rough=.8) for z in (-7, -3.4)]; return g
def poteau_hall(): g = Geo(); q = Geo(); q.lathe([(0, .46), (.10, .46), (.14, .36), (5.6, .36), (5.75, .46), (6.2, .5)], 24, 'y', col='#d9c7a8', rough=.25, em=BETON); g.join(q); q = Geo(); q.lathe([(1.0, .365), (1.03, .375), (1.06, .365)], 24, 'y', **laiton); g.join(q); return g
def accueil():         # comptoir de réception : face client vers +z, 6 m
    g = Geo(); L = 3.0; B(g, -L, L, 0, 1.02, -.32, .30, .02, col='#c9b190', rough=.4, em=PIERRE); B(g, -L - .06, L + .06, 1.02, 1.08, -.42, .38, .012, **marbre); B(g, -L + .1, L - .1, .06, .11, .30, .33, col='#ffe2b0', em=9, rough=.8)
    for i in range(29): x = -L + .2 + i * (2 * L - .4) / 28; B(g, x - .03, x + .03, .16, .96, .30, .335, **bois)
    for x in (-1.5, 1.2): B(g, x - .27, x + .27, 1.20, 1.52, -.27, -.245, .008, col='#17181b', rough=.3); g.cyl((x, 1.08, -.25), (x, 1.2, -.25), .02, n=6, col='#8b9194', metal=.8, rough=.3); B(g, x - .12, x + .12, 1.08, 1.09, -.33, -.18, col='#8b9194', metal=.8, rough=.3); B(g, x - .25, x + .25, 1.21, 1.51, -.279, -.271, col='#7fb6d8', em=9, rough=.4)
    q = Geo(); q.lathe([(0, .02), (.01, .055), (.03, .05), (.05, .01)], 12, 'y', **laiton); g.join(q, at=(.1, 1.08, .12)); B(g, 2.1, 2.5, 1.08, 1.10, -.05, .2, .004, **cuir)
    # mur du fond : panneau de pierre éclairé, casiers de clés
    B(g, -L - .4, L + .4, 0, 3.7, -2.15, -1.95, .02, col='#7a4e2c', rough=.5, em=BOIS); B(g, -1.7, 1.7, 1.5, 3.2, -1.95, -1.90, .01, col='#d6c5a8', rough=.5, em=PIERRE); B(g, -1.75, 1.75, 3.22, 3.26, -1.95, -1.86, col='#ffe2b0', em=9, rough=.8); B(g, -L, L, .0, .95, -1.95, -1.55, .01, **boisf); B(g, -L - .02, L + .02, .95, .98, -1.95, -1.53, .006, **marbre)
    for s in (1, -1): [B(g, s * 2.5 - .5 + i * .2, s * 2.5 - .5 + i * .2 + .17, 1.4 + j * .2, 1.4 + j * .2 + .17, -1.95, -1.91, col='#3a2415', rough=.6) for i in range(5) for j in range(8)]; lampe_chevet(g, s * 2.65, 1.08, .06, .5); en(g, lambda q: plante(q, .8), s * 2.75, .98, -1.75, 0, .55)
    return g
def canape(g, L=2.2):
    B(g, -L / 2, L / 2, .14, .42, -.40, .42, .07, seg=3, **creme); B(g, -L / 2, L / 2, .30, .82, -.50, -.26, .09, seg=3, **creme); [B(g, s * L / 2 - .10, s * L / 2 + .10, .14, .62, -.48, .40, .07, seg=3, **creme) for s in (1, -1)]; n = 2 if L < 2 else 3
    for i in range(n): x = -L / 2 + .1 + (i + .5) * (L - .2) / n; coussin(g, x, .47, .06, (L - .24) / n, .16, .66, None, **creme); coussin(g, x, .68, -.18, (L - .3) / n, .38, .16, rx(-.2), **creme)
    for s in (1, -1): coussin(g, s * (L / 2 - .32), .68, .0, .42, .40, .13, rx(-.35), col='#ffffff', rough=.95, tint=1)
    [g.cyl((s * (L / 2 - .1), 0, z), (s * (L / 2 - .1), .15, z), .022, n=6, **boisf) for s in (1, -1) for z in (.34, -.4)]
def salon():           # deux canapés, deux fauteuils, table basse, tapis
    g = Geo(); B(g, -2.3, 2.3, .0, .016, -1.75, 1.75, .006, col='#8a3a2a', rough=.98); B(g, -2.1, 2.1, .016, .019, -1.55, 1.55, col='#d8c6a4', rough=.98); B(g, -1.95, 1.95, .019, .021, -1.40, 1.40, col='#8a3a2a', rough=.98)
    en(g, canape, 0, .02, -1.35); en(g, canape, 0, .02, 1.35, pi); en(g, fauteuil, -1.95, .02, 0, pi / 2); en(g, fauteuil, 1.95, .02, 0, -pi / 2); B(g, -.62, .62, .36, .41, -.36, .36, .012, **marbre); [g.cyl((sx * .52, .02, sz * .28), (sx * .52, .36, sz * .28), .016, n=6, **laiton) for sx in (1, -1) for sz in (1, -1)]; B(g, -.42, -.08, .41, .43, -.18, .06, .004, col='#c9402e', rough=.7); B(g, -.40, -.1, .43, .445, -.16, .05, .004, col='#e9e0cc', rough=.7)
    q = Geo(); q.lathe([(0, .07), (.10, .11), (.16, .06), (.2, .075)], 14, 'y', col='#1f4f5a', rough=.2); [ell(q, (R(-.12, .12), .30 + R(-.04, .08), R(-.12, .12)), (.06, .05, .06), 8, 5, col=c, rough=.9) for c in ('#c9402e', '#e8b04a', '#e9e0cc', '#d8748a', '#5f8a3c', '#5f8a3c', '#c9402e')]; g.join(q, at=(.28, .41, .02)); return g
def lustre():          # anneaux de laiton et cristal, suspendu (y = 0 : plafond)
    g = Geo()
    for r, y in ((1.15, -1.7), (.78, -1.25), (.42, -.85)):
        n = int(r * 26); g.tube([(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 2 * pi, 28, endpoint=False)], .022, 6, closed=True, **laiton)
        for i in range(n): a = i / n * 2 * pi; x, z = r * math.cos(a), r * math.sin(a); g.cyl((x, y, z), (x, y - .30, z), .022, .010, n=5, col='#ffeccb', em=9, rough=.2)
        for i in range(3): a = i / 3 * 2 * pi; g.cyl((r * math.cos(a), y, r * math.sin(a)), (0, -.05, 0), .006, n=4, caps=False, **laiton)
    g.cyl((0, -.08, 0), (0, 0, 0), .16, .20, n=16, **laiton); return g
def table_fleurs():
    g = Geo(); g.cyl((0, .74, 0), (0, .80, 0), .75, n=32, **marbre); q = Geo(); q.lathe([(0, .42), (.05, .42), (.10, .14), (.60, .10), (.74, .3)], 20, 'y', **laiton); g.join(q); q = Geo(); q.lathe([(0, .13), (.12, .2), (.34, .16), (.42, .11), (.5, .15)], 18, 'y', col='#e9e2d4', rough=.15); g.join(q, at=(0, .8, 0))
    for i in range(70): a, b = R(0, 6.28), R(.1, 1.2); r = R(.42, .56); p = (math.sin(b) * math.cos(a) * r, 1.42 + math.cos(b) * r * .95, math.sin(b) * math.sin(a) * r); ell(g, p, (.075, .065, .075), 7, 5, col=teinte(('#c9402e', '#e9e0cc', '#e8b04a', '#4f7a34', '#4f7a34', '#d8748a')[i % 6], .1), rough=.9)
    return g
def bar_hall():        # bar du hall, face vers +z
    g = Geo(); B(g, -2.4, 2.4, 0, 1.06, -.3, .28, .02, col='#3a2a20', rough=.4, em=BOIS); B(g, -2.5, 2.5, 1.06, 1.12, -.36, .42, .01, **marbre); B(g, -2.3, 2.3, .08, .12, .28, .31, col='#ffc98a', em=9, rough=.8); B(g, -2.4, 2.4, 0, 3.0, -1.7, -1.5, .01, **boisf)
    for j in range(3):
        B(g, -2.2, 2.2, 1.2 + j * .55, 1.24 + j * .55, -1.5, -1.2, .004, **marbre); B(g, -2.2, 2.2, 1.17 + j * .55, 1.20 + j * .55, -1.48, -1.44, col='#ffc98a', em=9, rough=.8)
        for i in range(20): x = -2.05 + i * .216; h = R(.24, .34); q = Geo(); q.lathe([(0, .036), (h * .6, .036), (h * .75, .014), (h, .014)], 8, 'y', col=('#2f5b3a', '#8a5a22', '#c9d6da', '#5a1f1f', '#d9a02b')[int(R(0, 5))], rough=.12); g.join(q, at=(x, 1.24 + j * .55, -1.34 + R(-.05, .05)))
    for i in range(5): x = -1.9 + i * .95; g.cyl((x, .70, .85), (x, .78, .85), .18, n=16, **cuir); g.cyl((x, .02, .85), (x, .70, .85), .022, n=6, **laiton); g.cyl((x, 0, .85), (x, .02, .85), .19, n=16, **laiton)
    return g

# ------------------------------------------------------------ piscine et jardin
def parasol():
    g = Geo(); g.cyl((0, 0, 0), (0, .10, 0), .34, n=18, col='#8f8a82', rough=.8); g.cyl((0, .1, 0), (0, 2.75, 0), .030, n=8, col='#5a4a3c', rough=.6); a = 1.65; toile = dict(col='#f2efe8', rough=.95); P = [(-a, 2.28, -a), (0, 2.34, -a), (a, 2.28, -a), (a, 2.34, 0), (a, 2.28, a), (0, 2.34, a), (-a, 2.28, a), (-a, 2.34, 0), (0, 2.86, 0)]; deux(g, P, [(i, 8, (i + 1) % 8)[::1] for i in range(8)], **toile)
    for i in range(8): p, q = np.array(P[i]), np.array(P[(i + 1) % 8]); d = np.array([0, -.16, 0]); g.add([p, q, q + d, p + d], [(0, 1, 2, 3), (3, 2, 1, 0)], **toile); g.cyl(p, (0, 2.80, 0), .010, n=4, caps=False, col='#8a7a66')
    g.cyl((0, 2.84, 0), (0, 2.98, 0), .03, .01, n=8, col='#5a4a3c'); return g
def transat():
    g = Geo(); c = dict(col='#5e5a56', rough=.95); f = dict(col='#8b8680', rough=.5, metal=.4); [B(g, s * .32 - .02, s * .32 + .02, .26, .30, -.95, .95, **f) for s in (1, -1)]; [g.cyl((s * .32, 0, z), (s * .32, .28, z), .018, n=6, **f) for s in (1, -1) for z in (-.8, .75)]; B(g, -.33, .33, .30, .40, -.28, .96, .03, seg=2, **c); q = Geo(); B(q, -.33, .33, 0, .10, -.74, 0, .03, seg=2, **c); coussin(q, 0, .13, -.60, .44, .10, .20, None, **drap); g.join(q, m=rx(.62), at=(0, .30, -.26)); B(g, -.26, .26, .40, .415, .20, .92, .006, col='#7fb9b4', rough=.95); return g
def vague():           # chaise longue moulée, posée dans l'eau peu profonde
    g = Geo(); P = [(-.98, .02), (-.80, .05), (-.62, .20), (-.42, .27), (-.18, .22), (.06, .14), (.26, .16), (.46, .34), (.66, .62), (.82, .84)]; n = 26; T_ = np.linspace(0, len(P) - 1, n); Z = np.interp(T_, range(len(P)), [p[0] for p in P]); Y = np.interp(T_, range(len(P)), [p[1] for p in P])
    for _ in range(3): Y[1:-1] = (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4; Z[1:-1] = (Z[:-2] + 2 * Z[1:-1] + Z[2:]) / 4
    V = [];w = .33
    for z, y in zip(Z, Y): b = max(0, y - .10); V += [(-w, y, z), (w, y, z), (w, b, z), (-w, b, z)]
    F = []
    for i in range(n - 1): a, c = i * 4, i * 4 + 4; F += [(a + 1, a, c, c + 1), (a + 2, a + 1, c + 1, c + 2), (a + 3, a + 2, c + 2, c + 3), (a, a + 3, c + 3, c)]
    F += [(0, 1, 2, 3), (4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4)]; g.add(V, F, col='#f3f2ee', rough=.32); return g
def fer(s=0):          # table et deux chaises de fer forgé, coussins rayés
    g = Geo(); k = dict(col='#1b1a1a', rough=.42, metal=.6); B(g, -.42, .42, .72, .745, -.42, .42, .01, col='#141416', rough=.12)
    for a in range(4): t = a * pi / 2 + pi / 4; c, d = math.cos(t), math.sin(t); g.tube([(c * .42, .72, d * .42), (c * .20, .55, d * .20), (c * .13, .36, d * .13), (c * .30, .12, d * .30), (c * .40, .01, d * .40)], .013, 6, **k)
    def ch(q):
        for x in (-.23, .23):
            q.tube([(x, .02, .26), (x * .95, .20, .10), (x, .43, -.20)], .013, 6, **k); q.tube([(x, .02, -.28), (x * .95, .20, -.10), (x, .43, .24)], .013, 6, **k); q.tube([(x, .43, .24), (x, .43, -.20), (x, .75, -.26), (x * .9, 1.02, -.32)], .013, 6, **k); q.tube([(x, .43, .22), (x * 1.25, .60, .20), (x * 1.25, .66, .02), (x, .68, -.24)], .011, 6, **k)
        q.tube([(-.21, 1.02, -.32), (-.12, 1.04, -.325), (0, 1.12, -.34), (.12, 1.04, -.325), (.21, 1.02, -.32)], .014, 6, **k); q.cyl((-.23, .06, .23), (.23, .06, .23), .010, n=5, **k); q.cyl((-.23, .06, -.25), (.23, .06, -.25), .010, n=5, **k)
        for i in range(7): x = -.21 + i * .06; B(q, x, x + .06, .44, .52, -.20, .24, 0, col='#f1ede4' if i % 2 else '#c79a5a', rough=.95); z = Geo(); B(z, x, x + .06, 0, .54, -.03, .03, 0, col='#f1ede4' if i % 2 else '#c79a5a', rough=.95); q.join(z, m=rx(-.13), at=(0, .48, -.22))
    en(g, ch, -.78, 0, 0, pi / 2); en(g, ch, .78, 0, 0, -pi / 2); g.cyl((0, .745, 0), (0, .87, 0), .04, .045, n=10, col='#d8e2e4', rough=.1); return g
def haie(col, n, a, b, h):
    g = Geo()
    for i in range(n): ell(g, (R(-a, a), h * R(.25, .8), R(-b, b)), (R(.28, .44), R(.24, .36), R(.28, .44)), 9, 6, col=teinte(col, .16), rough=.95, em=7 if False else 0)
    return g
def feuillage(cols, n, a, b, h, y0=0):
    """Massif taillé : cœur sombre et petites feuilles posées sur sa surface."""
    g = Geo(); B(g, -a + .12, a - .12, y0, y0 + h - .08, -b + .12, b - .12, .10, seg=2, col=hexc(cols[1]) * .72, rough=.95)
    for i in range(n):
        u, v, w = R(-1, 1), R(-1, 1), R(); A = (a * 2 * b * 2, 2 * a * h * 2, 2 * b * h * 2); q = R(0, sum(A)); bos = .05 * math.sin(u * a * 5) + .05 * math.cos(v * b * 6)
        if q < A[0]: p, nn = (u * a, y0 + h + bos - .04, v * b), (0, 1, 0)
        elif q < A[0] + A[1]: s = 1 if R() < .5 else -1; p, nn = (u * a, y0 + w * h, s * (b + bos * .6 - .03)), (0, .35, s)
        else: s = 1 if R() < .5 else -1; p, nn = (s * (a + bos * .6 - .03), y0 + w * h, u * b), (s, .35, 0)
        nn = np.array(nn, float) + np.array([R(-.6, .6), R(-.2, .6), R(-.6, .6)]); nn /= np.linalg.norm(nn); t = np.cross(nn, [R(-1, 1), R(-1, 1), R(-1, 1)]); t /= np.linalg.norm(t) + 1e-6; bb = np.cross(nn, t); s = R(.05, .085); p = np.array(p); c = teinte(cols[int(R(0, len(cols)))], .14); V = [p - t * s, p - bb * s * .5, p + t * s, p + bb * s * .5]; g.add(V, [(0, 1, 2, 3)], col=c, rough=.75)
    return g
JAUNE = ('#a9b222', '#d2c524', '#e6d534', '#bcbd2a', '#efe04a'); VERT2 = ('#3f6a28', '#557f30', '#6b9438', '#4a7530')
def bac(cols, n=900):  # îlot planté au bord du bassin : margelle, terre, massif ; le palmier est posé à part
    g = Geo(); a = 2.0; [B(g, *q, .02, **st2) for q in ((-a, a, -.02, .42, -a, -a + .28), (-a, a, -.02, .42, a - .28, a), (-a, -a + .28, -.02, .42, -a + .28, a - .28), (a - .28, a, -.02, .42, -a + .28, a - .28))]; B(g, -a + .28, a - .28, 0, .34, -a + .28, a - .28, col='#4a3424', rough=.98)
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = feuillage(cols, n // 4, 1.55 if sz else .42, .42 if sz else .75, .55, .30); g.join(q, at=(sx * 1.12, 0, sz * 1.12))
    return g
def cabane():
    g = Geo(); a = 1.6
    for sx in (1, -1):
        for sz in (1, -1): B(g, sx * a - .07, sx * a + .07, 0, 2.45, sz * a - .07, sz * a + .07, .008, **boisf)
    for s in (1, -1): B(g, -a, a, 2.36, 2.48, s * a - .06, s * a + .06, 0, **boisf); B(g, s * a - .06, s * a + .06, 2.36, 2.48, -a, a, 0, **boisf)
    for i in range(17): y = .12 + i * .135; B(g, -a, a, y, y + .10, -a - .02, -a + .02, 0, col=teinte('#7a4a2a', .1), rough=.7, em=BOIS); [B(g, s * a - .02, s * a + .02, y, y + .10, -a, .1, 0, col=teinte('#7a4a2a', .1), rough=.7, em=BOIS) for s in (1, -1)]
    V = [(-a - .3, 2.46, -a - .3), (a + .3, 2.46, -a - .3), (a + .3, 2.46, a + .3), (-a - .3, 2.46, a + .3), (0, 3.25, 0)]; deux(g, V, [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], col='#b8a48a', rough=.95, em=PALME); B(g, -a, a, 0, .14, -a, a, .01, **bois); B(g, -1.25, 1.25, .14, .40, -1.35, .55, .05, seg=2, **boisf); B(g, -1.22, 1.22, .40, .58, -1.32, .52, .07, seg=3, **drap)
    for s in (1, -1): coussin(g, s * .6, .78, -1.12, .9, .42, .20, rx(-.25), **drap); coussin(g, s * .5, .72, -.86, .46, .36, .14, rx(-.4), col='#4fa8a0', rough=.95); rideau(g, *(sorted((s * a, s * (a - .45)))), .16, 2.36, a - .02, 4, **drap)
    return g
def paillote():        # bar-restaurant : murs de verre, deux grands toits de chaume
    g = Geo(); L, D = 9.5, 6.2; B(g, -L, L, -.05, .12, -D, D, .01, col='#b59c7c', rough=.7, em=BETON)
    def chaume(q, l, d, h, y):
        n, R0 = 9, []
        for j in range(n + 1):
            t = j / n; a, b = l * (1 - t) + (l - d + .6) * t, d * (1 - t) + .15 * t; yy = y + h * (t ** .92); ring = []
            for (x0, z0), (x1, z1), m in (((-a, b), (a, b), 22), ((a, b), (a, -b), 14), ((a, -b), (-a, -b), 22), ((-a, -b), (-a, b), 14)):
                for i in range(m): u = i / m; ring.append((x0 + (x1 - x0) * u, yy + R(-.05, .05) - (.10 * R() if j == 0 else 0), z0 + (z1 - z0) * u))
            R0.append(ring)
        m = len(R0[0]); V = [p for r in R0 for p in r]; F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n) for i in range(m)]
        for f in F: q.add([V[i] for i in f], [(0, 1, 2, 3)], col=teinte('#8f7a5c', .10), rough=.98, em=PALME)
        lo = [(x * .995, yy - .38, z * .995) for x, yy, z in R0[0]]; q.add(R0[0] + lo, [(m + i, m + (i + 1) % m, (i + 1) % m, i) for i in range(m)], col='#6f5c42', rough=.98, em=PALME); q.add(lo + [(x * .8, y + h * .35, z * .7) for x, _, z in R0[0]], [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], col='#5a4630', rough=.95, em=BOIS); q.add([(x * .8, y + h * .35, z * .7) for x, _, z in R0[0]], [tuple(range(m))[::-1]], col='#6a5238', rough=.95, em=BOIS)
    q = Geo(); chaume(q, 6.6, 6.9, 3.9, 3.05); g.join(q, at=(-3.6, 0, 0)); q = Geo(); chaume(q, 4.6, 5.0, 2.9, 2.85); g.join(q, at=(5.7, 0, 1.0))
    # salle vitrée (gauche), bar ouvert (droite)
    for x in (-9.0, -6.6, -4.2, -1.8, .6): [B(g, x - .09, x + .09, .12, 3.2, s * 5.4 - .09, s * 5.4 + .09, .01, **boisf) for s in (1, -1)]
    for s in (1, -1): B(g, -9, .6, 2.9, 3.05, s * 5.4 - .06, s * 5.4 + .06, **boisf)
    for z in (-3.6, -1.8, 0, 1.8, 3.6): B(g, -9.09, -8.91, .12, 3.2, z - .07, z + .07, **boisf)
    for x in (2.0, 5.6, 9.0): [B(g, x - .10, x + .10, .12, 3.0, z - .1, z + .1, .01, **boisf) for z in (-2.9, 4.9)]
    B(g, 3.0, 8.6, .12, 1.14, -.75, -.25, .02, **bois); B(g, 2.9, 8.7, 1.14, 1.20, -.85, -.10, .01, **marbre); B(g, 3.0, 8.6, .12, 2.7, -2.9, -2.75, .01, **boisf); [B(g, 3.2, 8.4, y, y + .04, -2.75, -2.45, **bois) for y in (1.3, 1.8, 2.3)]
    for j in range(3): [en(g, lambda q: q.lathe([(0, .036), (.17, .036), (.21, .014), (.28, .014)], 7, 'y', col=('#2f5b3a', '#8a5a22', '#c9d6da', '#5a1f1f', '#d9a02b')[int(R(0, 5))], rough=.12), 3.35 + i * .27, 1.34 + j * .5, -2.6) for i in range(19)]
    for i in range(6): x = 3.4 + i * .95; g.cyl((x, .86, .55), (x, .93, .55), .18, n=14, **cuir); g.cyl((x, .14, .55), (x, .86, .55), .02, n=6, **alu); g.cyl((x, .12, .55), (x, .14, .55), .2, n=14, **alu)
    for x, z in ((-7.2, -3), (-4.2, -3), (-7.2, 1.2), (-4.2, 1.2), (-1.6, 3), (-1.4, -2.4)): B(g, x - .45, x + .45, .84, .88, z - .45, z + .45, .01, **boisf); g.cyl((x, .12, z), (x, .84, z), .04, n=8, **alu); [en(g, chaise, x + dx, .12, z + dz, r) for dx, dz, r in ((.8, 0, -pi / 2), (-.8, 0, pi / 2))]
    for x, z in ((-5.7, -1), (-2, 0), (5.7, 1.4), (3.2, 2.6), (8, 2.6)): g.cyl((x, 2.5, z), (x, 3.3, z), .008, n=4, caps=False, col='#2a2a2a'); en(g, lambda q: q.lathe([(0, .26), (.12, .22), (.24, .05)], 14, 'y', col='#c9a060', rough=.95, em=8), x, 2.4, z)
    return g
def vpaillote():
    g = Geo(); f = lambda P: g.add(P, [(0, 1, 2, 3), (3, 2, 1, 0)], col='#7fb3bd', rough=.06)
    for i in range(4): x = -9 + i * 2.4; [f([(x, .14, s * 5.4), (x + 2.4, .14, s * 5.4), (x + 2.4, 2.9, s * 5.4), (x, 2.9, s * 5.4)]) for s in (1, -1)]
    f([(-9, .14, -5.4), (-9, .14, 5.4), (-9, 2.9, 5.4), (-9, 2.9, -5.4)]); return g
def pavillon():        # bâtisse basse de pierre au bout du bassin (vestiaires, spa)
    g = Geo(); L, D = 9.5, 3.6; B(g, -L, L, 0, 3.3, -D, D, .03, **st); B(g, -L - .25, L + .25, 3.3, 3.62, -D - .25, D + .25, .02, **st2); B(g, -L + .3, L - .3, 3.62, 3.66, -D + .3, D - .3, col='#a89c88', rough=.95)
    for x in (-6.4, -3.2, 3.2, 6.4): B(g, x - 1.0, x + 1.0, .02, 2.6, D - .02, D + .03, col='#54809a', rough=.10, metal=.35, em=18); dormant(g, .04, 2.6, D + .04, (x - 1.0, x, x + 1.0)); [B(g, x - 1.15 + i * .20, x - 1.09 + i * .20, .0, 2.75, D + .22, D + .30, 0, **bois) for i in range(12)]
    B(g, -1.1, 1.1, 0, 2.7, D - .02, D + .05, .01, **bois); B(g, -.012, .012, 0, 2.7, D + .04, D + .06, col='#2a1a10'); [B(g, s * .12 - .015, s * .12 + .015, .9, 1.4, D + .05, D + .09, **laiton) for s in (1, -1)]; return g
def filet():           # terrain de tennis : filet, poteaux, grillage
    g = Geo(); [g.cyl((0, 0, z), (0, 1.1, z), .045, n=10, col='#20382c', rough=.5) for z in (-5.9, 5.9)]; g.cyl((0, 1.05, -5.9), (0, 1.05, 5.9), .03, n=5, col='#f2f0ea', rough=.8)
    for i in range(48): z = -5.9 + i * .25; g.cyl((0, .06, z), (0, 1.04, z), .006, n=3, caps=False, col='#1c1d1c', rough=.9)
    for i in range(9): g.cyl((0, .08 + i * .12, -5.9), (0, .08 + i * .12, 5.9), .005, n=3, caps=False, col='#1c1d1c', rough=.9)
    return g
def grille():          # travée de grillage de 3 m
    g = Geo(); [g.cyl((x, 0, 0), (x, 3.1, 0), .03, n=6, col='#2c4a3a', rough=.6) for x in (-1.5,)]; [g.cyl((-1.5, y, 0), (1.5, y, 0), .016, n=5, col='#2c4a3a', rough=.6) for y in (.06, 1.5, 3.08)]
    for i in range(-10, 11): x0, x1 = i * .3, i * .3 + 3.0; [g.cyl((max(-1.5, a), 0 + (max(-1.5, a) - a) , 0), (min(1.5, b), 3.0 - (b - min(1.5, b)), 0), .006, n=3, caps=False, col='#4b6a58', rough=.7) for a, b in ((x0 - 1.5, x1 - 1.5),) if max(-1.5, a) < min(1.5, b)]; [g.cyl((max(-1.5, a), 3.0 - (max(-1.5, a) - a), 0), (min(1.5, b), b - min(1.5, b), 0), .006, n=3, caps=False, col='#4b6a58', rough=.7) for a, b in ((x0 - 1.5, x1 - 1.5),) if max(-1.5, a) < min(1.5, b)]
    return g
def lettres(t, h, ep, **k): g = Geo(); g.text(t, h, ep, bold=.004, res=2, **k); return g
def mur_nom():         # mur d'entrée au bord de la route, nom en lettres de laiton (face vers +z)
    g = Geo(); B(g, -5.6, 5.6, 0, 2.3, -.35, .35, .03, **st); B(g, -5.8, 5.8, 2.3, 2.42, -.45, .45, .02, **st2); B(g, -5.2, 5.2, .0, .5, .35, 1.1, .02, **st2); q = feuillage(JAUNE, 500, 5.0, .28, .28, .5); g.join(q, at=(0, 0, .74)); g.text('SOFITEL', 1.0, .10, m=np.eye(3), at=(0, 1.62, .40), bold=.006, col='#c79a4e', rough=.3, metal=.85); g.text('COTONOU  MARINA', .36, .06, at=(0, .94, .38), bold=.003, col='#c79a4e', rough=.3, metal=.85); B(g, -5.0, 5.0, 2.22, 2.27, .35, .42, col='#ffe2b0', em=8, rough=.8); return g
def borne(): g = Geo(); g.cyl((0, 0, 0), (0, .62, 0), .055, n=8, col='#3c3732', rough=.5, metal=.4); g.cyl((0, .62, 0), (0, .74, 0), .06, n=10, col='#ffe2b0', em=8, rough=.6); g.cyl((0, .74, 0), (0, .78, 0), .085, n=10, col='#3c3732', rough=.5, metal=.4); return g
def jacuzzi():
    g = Geo(); q = Geo(); q.lathe([(0, 1.12), (.62, 1.16), (.68, 1.14), (.68, .94), (.60, .90), (.30, .84), (.28, .02)], 32, 'y', col='#e9e4da', rough=.25); g.join(q); g.cyl((0, .0, 0), (0, .58, 0), 1.0, n=32, col='#5fc4c8', rough=.05, em=0); [B(g, math.cos(a) * 1.16 - .10, math.cos(a) * 1.16 + .10, .0, .60, math.sin(a) * 1.16 - .06, math.sin(a) * 1.16 + .06, 0, **bois) for a in np.linspace(0, 2 * pi, 26, endpoint=False)]; return g
def balcon():          # deux fauteuils tressés et une petite table
    g = Geo(); t = dict(col='#5a4636', rough=.9)
    for x, r in ((-1.1, .35), (.35, -.35)):
        q = Geo(); B(q, -.30, .30, .20, .40, -.28, .32, .05, seg=2, **t); B(q, -.32, .32, .34, .84, -.34, -.24, .04, seg=2, **t); [B(q, s * .32 - .04, s * .32 + .04, .20, .60, -.30, .30, .03, seg=2, **t) for s in (1, -1)]; B(q, -.26, .26, .40, .47, -.22, .29, .03, seg=2, **drap); [q.cyl((sx * .27, 0, sz * .25), (sx * .27, .21, sz * .25), .02, n=5, **t) for sx in (1, -1) for sz in (1, -1)]; g.join(q, m=ry(r), at=(x, .012, .95))
    en(g, lambda q: gueridon(q, .46, .24), -.36, .012, 1.05); return g

if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    # nom : (forme, rayons d'ombre cuite, portée de l'ombre, découpe des grandes faces, plancher de l'ombre)
    E = 'occ'; L = {'so_baie0': (lambda: baie_etage(1), 24, 1.6, 1.6), 'so_baie1': (lambda: baie_etage(0), 24, 1.6, 1.6), 'so_vitre': (vitre_etage, 0, 1, 0), 'so_garde': (garde, 0, 1, 0), 'so_dos': (lambda: dos(1), 12, .8, 1.6), 'so_dosp': (lambda: dos(0), 0, 1, 0), 'so_vdos': (vitre_dos, 0, 1, 0), 'so_flanc': (flanc, 0, 1, 2.), 'so_flancp': (lambda: flanc(porte_=True), 12, .6, 0), 'so_muretb': (lambda: flanc(1.48, -.55), 0, 1, 2.), 'so_flanc0': (lambda: flanc(6.95, -.95), 0, 1, 2.),
         'so_toit': (toit, 12, 1.2, 1.8), 'so_climt': (clim_toit, 12, .8, 0), 'so_terr': (lambda: terrasse(0), 12, 1.2, 0), 'so_terrp': (lambda: terrasse(1), 12, 1.2, 0), 'so_rdc0': (lambda: rdc(0), 20, 1.8, 1.6), 'so_rdc1': (lambda: rdc(1), 20, 1.8, 1.8), 'so_rdc2': (lambda: rdc(2), 20, 1.8, 1.8), 'so_vhall1': (lambda: vhall(1), 0, 1, 0), 'so_vhall2': (lambda: vhall(2), 0, 1, 0), 'so_rdos0': (lambda: rdos(0), 10, 1, 1.8), 'so_rdos2': (lambda: rdos(2), 10, 1, 1.8), 'so_tour': (tour, 0, 1, 2.5), 'so_marquise': (marquise, 16, 2., 1.4), 'so_sol0': (lambda: sol_terrasse(0), 12, .8, 0), 'so_sol1': (lambda: sol_terrasse(1), 12, .8, 0),
         'so_ch0': (lambda: chambre(0), 40, 1.6, .55), 'so_ch1': (lambda: chambre(1), 40, 1.6, .55), 'so_vch': (lambda: vchambre(0), 0, 1, 0), 'so_coul0': (lambda: couloir(1), 28, 1.3, .6), 'so_coul1': (lambda: couloir(-1), 28, 1.3, .6), 'so_fond': (fond_couloir, 0, 1, 0), 'so_bout': (bout, 0, 1, 0), 'so_porte': (porte_ch, 0, 1, 0), 'so_asc': (ascenseur, 16, .4, 0),
         'so_hall': (hall, 24, 1.8, 1.), 'so_hallp': (hallporte, 24, 1.8, 1.), 'so_bouth': (bouthall, 16, .8, 1.), 'so_poteau': (poteau_hall, 0, 1, 0), 'so_accueil': (accueil, 24, 1.2, .8), 'so_salon': (salon, 24, .8, 0), 'so_lustre': (lustre, 0, 1, 0), 'so_fleurs': (table_fleurs, 16, .5, 0), 'so_bar': (bar_hall, 24, 1., .8), 'so_plante': (lambda: (lambda g: (plante(g, 1.9), g)[1])(Geo()), 16, .5, 0),
         'so_parasol': (parasol, 0, 1, 0), 'so_transat': (transat, 16, .5, 0), 'so_vague': (vague, 16, .5, 0), 'so_fer': (fer, 12, .4, 0), 'so_bacj': (lambda: bac(JAUNE, 1500), 14, .5, 0), 'so_bacv': (lambda: bac(VERT2, 1500), 14, .5, 0), 'so_haie': (lambda: feuillage(VERT2, 700, 1.5, .42, .9), 14, .5, 0), 'so_haiej': (lambda: feuillage(JAUNE, 520, 1.5, .42, .55), 14, .5, 0), 'so_cabane': (cabane, 20, 1.2, 0), 'so_paillote': (paillote, 20, 2.2, 0), 'so_vpaillote': (vpaillote, 0, 1, 0), 'so_pavillon': (pavillon, 14, 1.2, 1.5),
         'so_filet': (filet, 0, 1, 0), 'so_grille': (grille, 0, 1, 0), 'so_nom': (mur_nom, 14, .8, 1.5), 'so_enseigne': (lambda: lettres('SOFITEL', 1.05, .12, col='#ffe9c4', rough=.4, metal=.2, em=8), 0, 1, 0), 'so_borne': (borne, 0, 1, 0), 'so_jacuzzi': (jacuzzi, 12, .5, 0), 'so_balcon': (balcon, 12, .4, 0)}
    SANS = ('so_vitre', 'so_garde', 'so_parasol', 'so_lustre', 'so_vch')   # pas de sol sous l'objet pour l'ombre
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d or 1, floor=.45, coupe=c, ground=not k.startswith(('so_baie', 'so_toit', 'so_terr', 'so_ch', 'so_coul', 'so_rdc', 'so_dos')) and k not in SANS)
    pk.save(SORTIE + '/sofitel')
