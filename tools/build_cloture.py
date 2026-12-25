"""Clôture de l'université d'Abomey-Calavi, côté boulevard : panneaux de béton blanc, murs à emblème, bordure à cubes, poteaux, amphithéâtre et bâtiment blanc.
Unités en mètres, façade vers +z. Les modèles rejoignent assets/calavi (tools/fusion.py).
Usage : python tools/build_cloture.py <sortie> [noms...]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_calavi import *
BLA, BLA2, OMB = '#f6e7cb', '#e4d4b8', '#857c6c'
FACE = np.array([[0, 0, 1.], [0, 1, 0], [-1., 0, 0]])     # silhouette dessinée de face (x, y), épaisseur sur z
def plaque(g, P, ep, z, bev=.012, **k): g.prof(P, ep, bev, m=FACE, at=(0, 0, z), **k)
def arc(cx, cy, r, a, b, n=10, e=1): return [(cx + r * math.cos(t), cy + r * e * math.sin(t)) for t in np.linspace(a, b, n)]
def trait(g, a, b, z, w=.022, col=OMB):      # joint creux, sali par la pluie
    (x0, y0), (x1, y1) = a, b; l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * w / 2, (x1 - x0) / l * w / 2
    g.add([(x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z), (x0 + nx, y0 + ny, z)], [(0, 1, 2, 3)], col=col, rough=.98)
def traits(g, P, z, w=.022, col=OMB): [trait(g, P[i], P[i + 1], z, w, col) for i in range(len(P) - 1)]
def cadre(g, x0, y0, x1, y1, z, w=.02): traits(g, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], z, w)

# ------------------------------------------------------------ panneaux
K = dict(col=BLA, rough=.93, em=PLATRE)
L_, R_, F_ = 1.85, 1.15, 1.15
def panneau_arc(g, cx, s):
    """Panneau avancé : bord haut creusé en quart de rond, un demi-disque qui pend, un demi-disque posé au sol. s = côté du bec."""
    w = L_ / 2; bas, haut = 2.12, 2.74; c = [(s * (w - .05 - (L_ * .80) * (1 - math.cos(t))) , haut - (haut - bas) * math.sin(t)) for t in np.linspace(0, pi / 2, 9)]
    P = [(-s * w, -.12), (s * w, -.12), (s * w, haut)] + c + [(-s * w, bas)]; P = [(cx + x, y) for x, y in P]; plaque(g, P if s > 0 else P[::-1], .24, .06, **K); z = .18
    r = .62; plaque(g, [(cx - r, 1.78)] + arc(cx, 1.78, r, pi, 2 * pi, 13, .72)[1:-1] + [(cx + r, 1.78)], .07, z, .01, col=BLA, rough=.93, em=PLATRE); traits(g, arc(cx, 1.775, r + .012, pi, 2 * pi, 13, .735), z + .003, .035); trait(g, (cx - w + .07, 1.80), (cx + w - .07, 1.80), z + .037, .025)
    plaque(g, [(cx + r + .02, .34)] + arc(cx, .34, r + .02, 0, pi, 13, .80)[1:-1] + [(cx - r - .02, .34)], .07, z, .01, col='#b3aa99', rough=.96, em=MOUSSE); traits(g, arc(cx, .345, r + .035, 0, pi, 13, .81), z + .003, .035); trait(g, (cx - w + .07, .325), (cx + w - .07, .325), z + .037, .03, '#6f675a')
    g.box((cx, .10, z + .015), (L_ - .10, .40, .05), .01, col=BLA2, rough=.95, em=MOUSSE); [trait(g, (cx + q * (w - .09), .36), (cx + q * (w - .09), 1.76), z + .002, .018, '#a89f8f') for q in (1, -1)]
def dalle_ronde(g, cx):
    w = R_ / 2; plaque(g, [(cx - w, -.12), (cx + w, -.12), (cx + w, 2.16)] + arc(cx, 2.16, w, 0, pi, 13)[1:-1] + [(cx - w, 2.16)], .15, -.03, **K); cadre(g, cx - w + .12, .30, cx + w - .12, 1.98, .047); trait(g, (cx - w, 2.08), (cx + w, 2.08), .047, .02, '#a89f8f'); g.box((cx, .06, .06), (R_, .34, .06), 0, col='#b8a98d', rough=.97, em=MOUSSE)
def dalle_plate(g, cx):
    g.box((cx, .98, -.03), (F_, 2.2, .15), .012, **K); g.box((cx, 2.05, -.02), (F_, .12, .20), .012, col=BLA2, rough=.93, em=MOUSSE); cadre(g, cx - F_ / 2 + .11, .30, cx + F_ / 2 - .11, 1.78, .047); g.box((cx, .06, .06), (F_, .34, .06), 0, col='#b8a98d', rough=.97, em=MOUSSE)
def groupe(plat):
    """Travée : [dalle basse] panneau, dalle à tête ronde, panneau. Six mètres avec la dalle basse, 4,85 m sans."""
    g = Geo(); W_ = 2 * L_ + R_ + (F_ if plat else 0); x = -W_ / 2
    if plat: dalle_plate(g, x + F_ / 2); x += F_
    panneau_arc(g, x + L_ / 2, -1); dalle_ronde(g, x + L_ + R_ / 2); panneau_arc(g, x + L_ + R_ + L_ / 2, 1); return g
def grand_mur():
    """Neuf mètres de mur plein : deux ailes à assises, partie centrale plus haute pour l'emblème."""
    g = Geo()
    for s in (1, -1):
        g.box((s * 3.15, 1.17, 0), (2.7, 2.58, .20), .012, **K); trait(g, (s * 1.82, 2.04), (s * 4.46, 2.04), .103, .03); [trait(g, (s * (1.82 + i * .44), 2.05), (s * (1.82 + i * .44), 2.44), .103, .024) for i in range(1, 6)]
        traits(g, [(s * 4.46, .42), (s * 3.6, 1.02), (s * 1.82, 1.02)], .103, .022, '#a29987'); g.box((s * 3.15, 2.47, 0), (2.72, .05, .25), 0, col='#a79e8d', rough=.97, em=MOUSSE); g.box((s * 3.15, .10, .03), (2.7, .44, .20), .01, col='#cbbda2', rough=.96, em=MOUSSE); trait(g, (s * 4.485, -.1), (s * 4.485, 2.45), .104, .03, '#5f574b')
    g.box((0, 1.38, .02), (3.6, 3.0, .26), .015, **K); g.box((0, 2.89, .02), (3.64, .05, .31), 0, col='#a79e8d', rough=.97, em=MOUSSE); g.box((0, .10, .04), (3.62, .44, .26), .01, col='#cbbda2', rough=.96, em=MOUSSE); return g

# ------------------------------------------------------------ bord de la route
def bordure():
    """Six mètres de séparateur : bordure de béton, cubes tous les 1,20 m, caniveau sombre, seconde bordure côté sable."""
    g = Geo(); T_ = '#b7a283'; C = dict(col=T_, rough=.95, em=BETON); g.box((0, .06, .32), (6, .28, .78), .02, **C); g.box((0, .02, -.52), (6, .06, .92), 0, col='#4b443b', rough=.95); g.box((0, .10, -1.06), (6, .30, .20), .015, col='#8b7d69', rough=.95, em=BETON); [trait(g, (x, -.05), (x, .19), .712, .02, '#6b5f50') for x in (-3, -1, 1)]
    for i in range(5): g.box((-2.4 + i * 1.2, .36, .25), (.46, .38, .40), .035, col=['#c4ae8c', '#b9a27f', '#c8b392', '#b39b78', '#c0aa88'][i], rough=.94, em=BETON)
    return g
def debris():
    """Gros morceau de buse cassée posé sur la bordure, avec son petit panneau."""
    rnd = np.random.default_rng(5); g = Geo(); n = 13; pr = []
    for j, (y, k) in enumerate(((-.05, 1.0), (.28, 1.04), (.58, .86), (.80, .48))): pr += [((.86 + .16 * math.sin(i * 1.9) + .05 * rnd.random()) * k * math.cos(i / n * 2 * pi) + y * .16, y + .05 * math.sin(i * 2.3) * (j > 1), .50 * k * math.sin(i / n * 2 * pi) * (1 + .12 * math.cos(i * 1.3))) for i in range(n)]
    g.add(pr, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(3) for i in range(n)], col='#b4a287', rough=.95, em=BETON); g.add(pr[-n:], [tuple(range(n))[::-1]], col='#c0af95', rough=.95, em=BETON)
    for x, y, z, d in ((1.0, .12, .2, .3), (1.15, .06, -.15, .2), (-1.0, .08, .25, .22)): g.box((x, y, z), (d, d * .7, d * .8), .03, m=ry(x * 2), col='#a08d72', rough=.96, em=BETON)
    return g
def poteau():
    """Poteau électrique de béton à échelons, neuf mètres, deux isolateurs."""
    g = Geo(); C = dict(col='#a99c86', rough=.94, em=BETON); q = lambda y: .17 - y * .008
    for s in (1, -1): g.add([(s * q(0) + a, 0, b) for a, b in ((-.05, -.09), (.05, -.09), (.05, .09), (-.05, .09))] + [(s * q(9.2) + a, 9.2, b) for a, b in ((-.045, -.07), (.045, -.07), (.045, .07), (-.045, .07))], [(3, 2, 6, 7), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (7, 6, 5, 4)], **C)
    for i in range(13): y = .45 + i * .70; g.box((0, y, 0), (2 * q(y), .17, .12), 0, **C)
    g.box((0, .5, 0), (.44, 1.1, .20), .015, **C); g.box((0, 8.75, .12), (1.5, .09, .09), 0, col='#5b5d5e', rough=.6, metal=.5); [g.cyl((x, 8.79, .12), (x, 8.98, .12), .045, .03, n=6, col='#7a3d28', rough=.3) for x in (-.65, 0, .65)]; return g
def racines():
    rnd = random.Random(6); g = Geo()
    for i in range(11):
        a = i / 11 * 2 * pi + rnd.uniform(-.2, .2); l = rnd.uniform(.7, 1.5); c, s = math.cos(a), math.sin(a); k = rnd.uniform(-.3, .3)
        g.tube([(c * .10, .55, s * .10), (c * .26, .22, s * .26), (c * l * .6 - s * k * .4, .06, s * l * .6 + c * k * .4), (c * l - s * k, -.03, s * l + c * k)], [.09, .075, .05, .02], 5, col=['#8a7257', '#9a8063', '#7a644c'][i % 3], rough=.95, em=30)
    return g
def panonceau(): g = Geo(); g.box((0, .75, 0), (.05, 1.6, .05), 0, col='#cfc9bd', rough=.7); g.box((0, 1.72, .03), (.62, .60, .03), .005, col='#ece8df', rough=.6); [g.box((0, 1.90 - i * .09, .047), (.50 - .08 * (i % 3), .035, .004), 0, col='#4a4848' if i else '#a33a36') for i in range(5)]; return g
def tente():
    """Tente blanche pointue de quatre mètres."""
    g = Geo(); T_ = dict(col='#e6e3da', rough=.75); n = 6; R0 = 2.1; P = []
    for j in range(n + 1): t = j / n; r = R0 * (1 - t) ** 1.55; y = 2.5 + 2.2 * t; P += [(a * r, y, b * r) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    g.add(P, [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(n) for i in range(4)], **T_); [g.box((s * (R0 if k else 0), 2.36, s * (0 if k else R0)), (.03 if k else 2 * R0, .3, 2 * R0 if k else .03), 0, **T_) for s in (1, -1) for k in (0, 1)]
    [g.cyl((a * R0, 0, b * R0), (a * R0, 2.5, b * R0), .035, n=6, col='#c9c9c6', rough=.4, metal=.5) for a in (1, -1) for b in (1, -1)]; return g

# ------------------------------------------------------------ bâtiments derrière la clôture
ROSE, ROU, VIT = '#f6cbb0', '#a5443c', '#2a2e30'
def fen(g, x, y, z, w, h, n=2):
    g.box((x, y, z), (w, h, .05), 0, col=VIT, rough=.18, metal=.1); [g.box((x - w / 2 + w * i / n, y, z + .035), (.05, h, .04), 0, col='#8f8a80', rough=.5) for i in range(n + 1)]; g.box((x, y - h / 2 - .05, z + .04), (w + .1, .07, .12), 0, col='#d9c3ad', rough=.9)
def cote_amphi(g):
    """Long côté : grandes baies verticales par paires entre pilastres rouges."""
    for i in range(5):
        x = -6.0 + i * 3.0
        for y, h in ((10.6, 3.0), (4.4, 2.6)):
            for q in (.62, -.62): fen(g, x + q, y, .06, .98, h, 2); g.box((x + q, y, .11), (1.0, .16, .05), 0, col='#ead9c6', rough=.8)
            g.box((x, y + h / 2 + .12, .10), (2.5, .14, .18), 0, col=ROU, rough=.85)
        g.box((x, 7.0, .08), (.20, 13.2, .14), 0, col=ROU, rough=.86, em=PLATRE)
    for i in range(6): g.box((-7.5 + i * 3.0, 6.9, .16), (.55, 13.8, .34), 0, col=ROU, rough=.86, em=PLATRE)
    g.box((9.0, 11.0, .35), (1.9, 3.4, .8), 0, col=ROU, rough=.86, em=PLATRE); fen(g, 9.0, 11.2, .77, 1.3, 2.2); g.box((9.0, 5.0, .35), (1.9, 6.6, .8), 0, col=ROSE, rough=.9, em=PLATRE); fen(g, 9.0, 5.6, .77, 1.3, 2.2); g.box((8.0, 6.0, .4), (.3, 12, .9), 0, col=ROU, rough=.86)
def amphi():
    """Amphithéâtre rose à pilastres rouges, toit débordant ; le pignon à enseigne regarde le boulevard."""
    g = Geo(); K_ = dict(col=ROSE, rough=.9, em=PLATRE); W_, D_ = 17.0, 24.0; g.box((0, 7.0, 0), (W_, 14.0, D_), 0, **K_); g.box((0, 7.3, D_ / 2 - .9), (W_ + .02, 14.6, 1.9), 0, **K_)
    for s in (1, -1): q = Geo(); cote_amphi(q); g.join(q, m=ry(s * pi / 2), at=(s * W_ / 2, 0, -1.0 if s > 0 else -1.0))
    z = D_ / 2 + .06
    for x, w, h in ((-8.1, .8, 14.9), (-4.2, .7, 14.9), (4.2, .7, 14.9), (8.1, .8, 14.9)): g.box((x, h / 2, z + .14), (w, h, .42), 0, col=ROU, rough=.86, em=PLATRE)
    for x in (-1.7, 1.5): g.box((x, 5.8, z + .06), (.36, 11.6, .24), 0, col=ROU, rough=.86, em=PLATRE)
    for y in (11.9, 5.2): g.box((0, y, z + .12), (8, .2, .36), 0, col=ROU, rough=.86)
    for s in (1, -1):
        for y in (11.9, 9.1, 5.2, 2.4): g.box((s * 6.15, y + .06, z + .10), (3.3, .16, .34), 0, col=ROU, rough=.86)
        for y in (10.7, 7.9, 4.0): fen(g, s * 6.15, y, z, 1.9, 1.6, 3)
    for y in (10.7, 4.0): fen(g, -3.0, y, z, 1.0, 1.7); fen(g, -.8, y + .35, z, .7, .9, 1); fen(g, .4, y, z, 1.0, 1.7); fen(g, 2.8, y, z, 1.7, 1.7, 3)
    g.box((0, 13.45, z + .16), (7.6, 1.7, .16), 0, col='#dfe5e0', rough=.7)
    a, b, y0, y1 = W_ / 2 + 1.0, D_ / 2 - 1.6, 14.0, 16.4; g.add([(-a, y0, -b - 1.4), (a, y0, -b - 1.4), (a, y0, b), (-a, y0, b), (0, y1, -b + 6), (0, y1, b - 6)], [(3, 2, 5), (2, 1, 4, 5), (1, 0, 4), (0, 3, 5, 4)], col='#b7a37c', rough=.8); g.box((0, y0 - .06, -.7), (2 * a, .14, 2 * b + 1.4), 0, col='#5d544a', rough=.9); return g
def blanc():
    """Bâtiment blanc taché de pluie : deux pignons pleins, coursives bleu pâle, volets bleus, climatiseurs, balcons au bout."""
    g = Geo(); B_ = dict(col='#eef1f2', rough=.92, em=PLATRE); W_, D_ = 32.0, 11.0; g.box((0, 5.2, -1.0), (W_, 10.4, D_ - 2), 0, **B_)
    for s in (1, -1): g.box((s * (W_ / 2 - 1.6), 5.7, 0), (3.4, 11.4, D_ + .6), 0, col='#e6eaec', rough=.94, em=PLATRE)
    g.box((0, 10.4, .3), (W_ - 6, .9, D_ - .4), 0, col='#d9dcdb', rough=.94, em=PLATRE)
    for f, y in enumerate((3.55, 7.0)):
        g.box((0, y, 4.4), (W_ - 6, .32, 2.2), 0, **B_); g.box((0, y + .62, 5.42), (W_ - 6, .95, .12), 0, col='#d7dee6', rough=.9, em=PLATRE)
        for i in range(8): x = -11.2 + i * 3.2; g.box((x, y + .60, 5.47), (.22, 1.15, .22), 0, **B_); g.box((x, y - .28, 4.6), (.22, .34, 1.9), 0, **B_); i < 7 and g.box((x + 1.6, y + .85, 5.49), (2.6, .22, .03), 0, col='#7f9fc4', rough=.8)
    for i in range(8): x = -11.2 + i * 3.2; g.box((x, 10.0, 4.7), (.22, .4, 1.8), 0, **B_)
    for f, y in enumerate((1.9, 5.2, 8.6)):
        for i in range(8):
            x = -11.4 + i * 3.25; fb = f == 1 and i in (0, 1, 2, 5); g.box((x, y, 3.54), (2.3, 1.45, .06), 0, col='#2f58c0' if fb else VIT, rough=.5 if fb else .2); [g.box((x + (q - 1) * .76, y, 3.58), (.06, 1.45, .04), 0, col='#e2e5e6', rough=.6) for q in range(3 if not fb else 2)]
            if (i + f) % 3 == 1: g.box((x + 1.3, y + 1.05, 3.75), (.85, .55, .36), .02, col='#d5d3cb', rough=.6); g.cyl((x + 1.2, y + 1.05, 3.93), (x + 1.2, y + 1.05, 3.95), .2, n=10, col='#34383a', rough=.7)
    for s in (1, -1):
        for y in (3.6, 7.05): g.box((s * (W_ / 2 + .9), y, 0), (1.7, .24, 5.4), 0, **B_); g.box((s * (W_ / 2 + 1.7), y + .72, 0), (.10, .55, 5.4), 0, **B_); [g.box((s * (W_ / 2 + 1.7), y + .3, z), (.10, .5, .12), 0, **B_) for z in (-2.6, -.9, .9, 2.6)]; q = Geo(); fen(q, 0, 0, 0, 3.0, 1.7, 4); g.join(q, m=ry(s * pi / 2), at=(s * (W_ / 2 + .13), y + 1.35, 0))
    return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'uf_a': (lambda: groupe(1), 10, .7, 0), 'uf_c': (lambda: groupe(0), 10, .7, 0), 'uf_mur': (grand_mur, 10, .7, 0), 'uf_bordure': (bordure, 10, .5, 0), 'uf_debris': (debris, 8, .5, 0), 'uf_poteau': (poteau, 8, .5, 0), 'uf_racines': (racines, 0, 1, 0), 'uf_panonceau': (panonceau, 0, 1, 0), 'uf_tente': (tente, 0, 1, 0), 'uf_amphi': (amphi, 8, 1.4, 0), 'uf_blanc': (blanc, 8, 1.4, 0)}
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        random.seed(len(k) * 7 + ord(k[-1])); g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d or 1, floor=.86 if k in ('uf_a', 'uf_c', 'uf_mur', 'uf_amphi', 'uf_blanc') else .5, coupe=c)
    pk.save(SORTIE + '/clot')
