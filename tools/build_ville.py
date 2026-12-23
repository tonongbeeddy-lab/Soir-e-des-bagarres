"""Cotonou : monuments, immeubles, marché, végétation et intérieurs, modelés dans Blender.
Repère : x droite, y haut, façade vers +z. Usage : python tools/build_ville.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gbt import *
OUT = sys.argv[1]; only = sys.argv[2:]; pk = Pack(); JOBS = []
def job(ao=0, dist=2.5, **k):
    def d(f): JOBS.append((f, dict(ao=ao, dist=dist, **k))); return f
    return d
WALL = dict(col='#f4efe4', rough=.93, tint=1); CONC = dict(col='#a9a39a', rough=.95); GL = dict(col='#1b2a30', rough=.12, metal=.3, em=5); FR = dict(col='#e9e6df', rough=.6); WOOD = dict(col='#6b4327', rough=.75); TOLE = dict(col='#8d8f90', rough=.5, metal=.6); LEAF = 7

# ------------------------------------------------------------------ façades avec profondeur réelle
def quad(g, a, b, c, d, **k): g.add([a, b, c, d], [(0, 1, 2, 3)], **k)
def bay(g, x0, x1, y0, y1, win, z=0, dep=.22, glass=GL, frame=1, wall=WALL, bars=0, shutters=None, awn=None):
    """Travée de mur percée : tableau, vitre en retrait, menuiserie, volets, grille."""
    if not win: return quad(g, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), **wall)
    a, b, c, d = win
    for p in (((x0, y0), (x1, y0), (x1, c), (x0, c)), ((x0, d), (x1, d), (x1, y1), (x0, y1)), ((x0, c), (a, c), (a, d), (x0, d)), ((b, c), (x1, c), (x1, d), (b, d))):
        if abs(p[0][0] - p[1][0]) > .01 and abs(p[1][1] - p[2][1]) > .01: quad(g, *[(q[0], q[1], z) for q in p], **wall)
    e = z - dep
    quad(g, (a, c, z), (b, c, z), (b, c, e), (a, c, e), **CONC); quad(g, (a, d, e), (b, d, e), (b, d, z), (a, d, z), **wall); quad(g, (a, c, e), (a, d, e), (a, d, z), (a, c, z), **wall); quad(g, (b, c, z), (b, d, z), (b, d, e), (b, c, e), **wall)
    quad(g, (a, c, e), (b, c, e), (b, d, e), (a, d, e), **glass)
    if frame:
        f = .05; quad(g, (a, c, e + .03), (a + f, c, e + .03), (a + f, d, e + .03), (a, d, e + .03), **FR); quad(g, (b - f, c, e + .03), (b, c, e + .03), (b, d, e + .03), (b - f, d, e + .03), **FR); m = (a + b) / 2; quad(g, (m - f / 2, c, e + .03), (m + f / 2, c, e + .03), (m + f / 2, d, e + .03), (m - f / 2, d, e + .03), **FR); quad(g, (a, d - f, e + .03), (b, d - f, e + .03), (b, d, e + .03), (a, d, e + .03), **FR)
    if c - y0 > .3: g.box(((a + b) / 2, c - .04, z + .04), (b - a + .2, .08, .16), 0, col='#d9d2c4', rough=.9)
    for i in range(bars): x = a + (i + 1) / (bars + 1) * (b - a); g.box((x, (c + d) / 2, z - .04), (.02, d - c, .02), 0, col='#2a2a2c', metal=.5)
    if shutters:
        for sx, t in ((a, 1), (b, -1)): g.join(Geo().box((-t * .24, 0, 0), (.46, d - c, .04), 0, col=shutters, rough=.8), ry(t * .25), (sx, (c + d) / 2, z + .03))
    if awn: g.add([(a - .2, d + .25, z), (b + .2, d + .25, z), (b + .25, d - .1, z + .9), (a - .25, d - .1, z + .9)], [(0, 1, 2, 3)[::-1], (0, 1, 2, 3)], col=awn, rough=.8)
def rail(g, x0, x1, y, z, h=1.0, style=0):
    if style == 0:
        g.box(((x0 + x1) / 2, y + h, z), (x1 - x0, .07, .10), 0, **CONC); n = int((x1 - x0) / .28)
        for i in range(n): g.box((x0 + (i + .5) * (x1 - x0) / n, y + h / 2, z), (.07, h, .07), 0, **dict(WALL, col='#ffffff'))
    else: g.box(((x0 + x1) / 2, y + h / 2, z), (x1 - x0, h, .12), 0, **WALL)
def clim(g, x, y, z): g.box((x, y, z + .18), (.82, .56, .32), 0, col='#dcdad4', rough=.6); g.cyl((x + .12, y, z + .33), (x + .12, y, z + .35), .2, n=10, col='#3a3b3d')
def roofstuff(g, w, d, h, seed=0, cuve=1):
    r = np.random.default_rng(seed); t = .55
    for a, b, c, e in ((0, d / 2 - .08, w, .16), (0, -d / 2 + .08, w, .16), (w / 2 - .08, 0, .16, d), (-w / 2 + .08, 0, .16, d)): g.box((a, h + t / 2, b), (c, t, e), 0, **WALL)
    quad(g, (-w / 2, h, d / 2), (w / 2, h, d / 2), (w / 2, h, -d / 2), (-w / 2, h, -d / 2), col='#8b8378', rough=.97)
    if cuve:
        x, z = w * .28, -d * .25; g.box((x, h + 1.1, z), (2.6, 2.2, 2.6), 0, **WALL); g.cyl((x, h + 2.2, z), (x, h + 3.7, z), .75, .72, n=14, col='#1d1f22', rough=.6); g.cyl((x, h + 3.7, z), (x, h + 3.9, z), .72, .3, n=14, col='#1d1f22', rough=.6)
        ax = -w * .3; g.cyl((ax, h, z), (ax, h + 3, z), .025, n=4, col='#777', metal=.6)
        for i in range(4): g.box((ax, h + 2.3 + i * .18, z), (.9 - i * .15, .02, .02), 0, col='#888', metal=.6)
        g.lathe([(0, .02), (.06, .25), (.16, .42)], 12, 'z', col='#d9d9d6', rough=.5, m=None) if False else g.join(Geo().lathe([(0, .02), (.06, .25), (.16, .42)], 12, 'z', col='#d9d9d6', rough=.5), rx(-.7), (0, h + .8, -d * .1))
    for i in range(int(w)): g.cyl((-w / 2 + i + .4, h + .5, -d / 2 + .2), (-w / 2 + i + .4, h + .95 + r.random() * .3, -d / 2 + .2), .012, n=3, caps=False, col='#5b3f30')
def shell(w, d, h, n, side=1, back=1, wins=(1.3, 1.35), fh=3.1, y0=0, seed=0, shut=None):
    """Côtés et arrière d'un immeuble."""
    g = Geo(); r = np.random.default_rng(seed); fl = round(h / fh)
    def face(W, m, at, nb):
        f = Geo(); bw = W / nb
        for j in range(fl):
            for i in range(nb):
                x0 = -W / 2 + i * bw; y = j * fh; win = (x0 + bw / 2 - wins[0] / 2, x0 + bw / 2 + wins[0] / 2, y + .95, y + .95 + wins[1]) if r.random() < .78 and (j or r.random() < .3) else None
                bay(f, x0, x0 + bw, y, y + fh, win, shutters=shut if r.random() < .5 else None, bars=5 if j == 0 else 0)
                if win and r.random() < .3: clim(f, x0 + bw / 2, y + .5, 0)
        g.join(f, m, at)
    ns = max(1, int(d / 3.6)); nw = max(1, int(w / 3.6))
    face(d, ry(math.pi / 2), (w / 2, y0, 0), ns); face(d, ry(-math.pi / 2), (-w / 2, y0, 0), ns); face(w, ry(math.pi), (0, y0, -d / 2), nw); return g
SHOP = ['#1f5f8b', '#b03a2e', '#2f7d4f', '#8a6d1f', '#3c3f45', '#d9d6cd']
def boutique(g, x0, x1, z, h=3.2, k=0, open_=True):
    w = x1 - x0
    if open_:
        quad(g, (x0 + .15, 0, z - 2.4), (x1 - .15, 0, z - 2.4), (x1 - .15, h - .5, z - 2.4), (x0 + .15, h - .5, z - 2.4), col='#5a4c3c', rough=.95); quad(g, (x0 + .15, .06, z), (x1 - .15, .06, z), (x1 - .15, .06, z - 2.4), (x0 + .15, .06, z - 2.4), col='#8b8176', rough=.9)
        quad(g, (x0 + .15, h - .5, z - 2.4), (x1 - .15, h - .5, z - 2.4), (x1 - .15, h - .5, z), (x0 + .15, h - .5, z), col='#cfc8ba', em=0)
        for sx, t in ((x0 + .15, 1), (x1 - .15, -1)): quad(g, *[(sx, y, zz) for y, zz in ([(0, z), (0, z - 2.4), (h - .5, z - 2.4), (h - .5, z)][::t])], col='#a89a84', rough=.95)
        r = np.random.default_rng(k)
        for j in range(3):
            g.box(((x0 + x1) / 2, .6 + j * .65, z - 2.15), (w - .7, .05, .4), 0, **WOOD)
            for i in range(int((w - .8) / .28)): hh = r.uniform(.15, .45); g.box((x0 + .5 + i * .28, .63 + j * .65 + hh / 2, z - 2.12), (.2, hh, .25), 0, col=r.choice(['#c0392b', '#e0b13a', '#2c6fa5', '#e8e4d6', '#3d8b57', '#5b2c6f', '#d9772b']), rough=.6)
        g.box(((x0 + x1) / 2, .5, z - 1.1), (w * .55, 1.0, .5), .02, col=SHOP[k % 6], rough=.7); g.box(((x0 + x1) / 2, h - .56, z - 1.2), (w * .4, .04, .12), 0, col='#ffffff', em=6)
    else:
        for i in range(14): g.box(((x0 + x1) / 2, .1 + i * (h - .6) / 14 + .09, z - .10), (w - .3, (h - .6) / 14 * .82, .06), 0, col=SHOP[k % 6], rough=.55, metal=.4)
        quad(g, (x0 + .15, 0, z - .12), (x1 - .15, 0, z - .12), (x1 - .15, h - .5, z - .12), (x0 + .15, h - .5, z - .12), col='#222')
    for sx in (x0 + .075, x1 - .075): g.box((sx, h / 2, z - .1), (.15, h, .24), 0, **WALL)
    g.box(((x0 + x1) / 2, h - .25, z - .08), (w, .5, .26), 0, **WALL)

@job(ao=20)
def im_arcades():
    g = Geo(); w, d, n = 30, 13, 8; bw = w / n; H = 3.3; fl = 4
    g.join(shell(w, d, H * fl, 0, fh=H, seed=1))
    for i in range(n): boutique(g, -w / 2 + i * bw, -w / 2 + (i + 1) * bw, d / 2, H, i, i % 3 != 1)
    for j in range(1, fl):
        y = j * H; g.box((0, y - .02, d / 2 + 1.2), (w, .22, 2.4), 0, **WALL)
        for i in range(n): x0 = -w / 2 + i * bw; bay(g, x0, x0 + bw, y, y + H, (x0 + .5, x0 + bw - .5, y + .15, y + 2.4) if (i + j) % 2 else (x0 + .9, x0 + bw - .9, y + .9, y + 2.4), d / 2, shutters='#6b3a24' if (i + j) % 2 == 0 else None)
        rail(g, -w / 2, w / 2, y + .08, d / 2 + 2.32, .95, 1); g.box((0, y + .30, d / 2 + 2.4), (w, .35, .06), 0, col='#8a3f2a', rough=.9)
    g.box((0, H * fl, d / 2 + 1.2), (w + .3, .28, 2.6), 0, **WALL)
    for i in range(n + 1): x = -w / 2 + i * bw; g.box((min(max(x, -w / 2 + .2), w / 2 - .2), H * fl / 2, d / 2 + 2.25), (.42, H * fl, .42), 0, col='#8a3f2a', rough=.9)
    roofstuff(g, w, d, H * fl, 1); return g
@job(ao=20)
def im_balcons():
    g = Geo(); w, d, H, fl = 15, 13, 3.1, 4; g.join(shell(w, d, H * fl, 0, fh=H, seed=2, shut='#3f6f8f'))
    for i in range(3): boutique(g, -w / 2 + i * 5, -w / 2 + i * 5 + 5, d / 2, H, i + 2, i != 2)
    for j in range(1, fl):
        y = j * H
        for i in range(5):
            x0 = -w / 2 + i * 3; balc = i in (1, 3); bay(g, x0, x0 + 3, y, y + H, (x0 + .7, x0 + 2.3, y + (.12 if balc else .95), y + 2.35), d / 2, shutters='#3f6f8f' if not balc else None)
            if balc: g.box((x0 + 1.5, y, d / 2 + .65), (3, .18, 1.3), 0, **WALL); rail(g, x0, x0 + 3, y + .08, d / 2 + 1.22, .95, 0); [g.box((sx, y + .55, d / 2 + .62), (.08, .95, 1.2), 0, **WALL) for sx in (x0 + .05, x0 + 2.95)]
            elif j == 2: clim(g, x0 + 1.5, y + .5, d / 2)
            if balc and j % 2:
                for q in range(4): g.box((x0 + .5 + q * .6, y + 1.45, d / 2 + 1.0), (.42, .75, .02), 0, col=['#c0392b', '#f0e9d8', '#2c6fa5', '#e0a030'][(q + j + i) % 4], rough=.95)
                g.cyl((x0, y + 1.84, d / 2 + 1), (x0 + 3, y + 1.84, d / 2 + 1), .008, n=3, col='#ddd')
    roofstuff(g, w, d, H * fl, 3); return g
@job(ao=20)
def im_villa():
    g = Geo(); w, d, H, fl = 13, 11, 3.1, 2; g.join(shell(w, d, H * fl, 0, fh=H, seed=4, shut='#7a4a2a'))
    for j in range(2):
        for i in range(4): x0 = -w / 2 + i * w / 4; y = j * H; bay(g, x0, x0 + w / 4, y, y + H, (x0 + .9, x0 + w / 4 - .9, y + (.05 if (i == 1 and j == 0) or i == 2 else .95), y + 2.3), d / 2, bars=6 if j == 0 and i != 1 else 0, glass=dict(WOOD) if i == 1 and j == 0 else GL)
    g.box((1.6, H, d / 2 + 1.1), (6.6, .2, 2.2), 0, **WALL); rail(g, -1.7, 4.9, H + .1, d / 2 + 2.1, .95, 0)
    for x in (-1.5, 1.6, 4.7): g.cyl((x, 0, d / 2 + 2), (x, H, d / 2 + 2), .16, n=10, **WALL)
    roofstuff(g, w, d, H * fl, 5); return g
@job(ao=20)
def im_boutiques():
    g = Geo(); w, d, H = 16, 8, 3.3; g.join(shell(w, d, H, 0, fh=H, seed=6))
    for i in range(4): boutique(g, -w / 2 + i * 4, -w / 2 + i * 4 + 4, d / 2, H, i * 2 + 1, i != 2)
    P = []; n = 64
    for i in range(n + 1): x = -w / 2 - .3 + i * (w + .6) / n; y = .04 * (i % 2); P += [(x, H - .25 + y, d / 2 + 2.1), (x, H + .35 + y, d / 2 - .1)]
    g.add(P, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)] + [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], col='#96603f', rough=.7, metal=.3)
    for i in range(5): x = -w / 2 + .1 + i * (w - .2) / 4; g.cyl((x, 0, d / 2 + 2), (x, H - .25, d / 2 + 2), .05, n=6, **WOOD)
    roofstuff(g, w, d, H, 7, 0); return g
@job(ao=20)
def im_case():
    """Concession : mur d'enceinte, portail, petite maison au toit de tôle."""
    g = Geo(); w, d, H = 14, 12, 3
    for i in range(3): x0 = -4.5 + i * 3; bay(g, x0, x0 + 3, 0, H, (x0 + .9, x0 + 2.1, .02 if i == 1 else .9, 2.2), 0, bars=0 if i == 1 else 5, glass=dict(WOOD) if i == 1 else GL)
    b = shell(9, 5.5, H, 0, fh=H, seed=8); g.join(b, None, (0, 0, -2.75))
    P = []; n = 44
    for i in range(n + 1): x = -5.2 + i * 10.4 / n; y = .035 * (i % 2); P += [(x, H - .15 + y, 1.1), (x, H + 1.25 + y, -2.75), (x, H - .15 + y, -6.4)]
    for i in range(n): a = 3 * i; 
    F = [(3 * i + q, 3 * i + 3 + q, 3 * i + 4 + q, 3 * i + 1 + q) for i in range(n) for q in (0, 1)]; g.add(P, F + [f[::-1] for f in F], col='#8a5a40', rough=.65, metal=.35)
    for sx in (-4.5, 4.5): g.add([(sx, H, 0), (sx, H + 1.15, -2.75), (sx, H, -5.5)], [(0, 1, 2), (2, 1, 0)], **WALL)
    for a, b2, c, e in ((-4.6, 6, 4.8, .18), (4.6, 6, 4.8, .18), (-7, 0, .18, 12), (7, 0, .18, 12), (0, -6, 14, .18)): g.box((a, 1.05, b2), (c, 2.1, e), 0, **WALL); g.box((a, 2.13, b2), (c + .08, .08, e + .08), 0, **CONC)
    for sx in (-1.1, 1.1): g.box((sx, 1.05, 6), (2.1, 2.1, .06), 0, col='#2f5d8a', rough=.5, metal=.4); g.box((sx, 1.05, 6.04), (1.6, .06, .04), 0, col='#d8c27a', metal=.6)
    for sx in (-2.25, 2.25): g.box((sx, 1.25, 6), (.34, 2.5, .34), .02, **WALL)
    return g
@job(ao=16, dist=4)
def im_tour():
    """Tour de bureaux en verre bleu."""
    g = Geo(); w, H, fl = 19, 3.6, 14; B = dict(col='#1d4f7d', rough=.08, metal=.75, em=5); n = 8
    for q in range(4):
        f = Geo(); f.add([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 5, 0), (-w / 2, 5, 0)], [(0, 1, 2, 3)], col='#243640', rough=.15, metal=.4, em=5)
        for j in range(fl):
            for i in range(n): x0 = -w / 2 + i * w / n; quad(f, (x0, 5 + j * H, 0), (x0 + w / n, 5 + j * H, 0), (x0 + w / n, 5 + j * H + H, 0), (x0, 5 + j * H + H, 0), **dict(B, col=np.array([.10, .29, .47]) * rnd.uniform(.75, 1.2)))
            f.box((0, 5 + j * H, .05), (w, .35, .1), 0, col='#30536e', rough=.3, metal=.6)
        for i in range(n + 1): f.box((-w / 2 + i * w / n, 5 + fl * H / 2, .06), (.12, fl * H, .16), 0, col='#8fa3b1', rough=.35, metal=.8)
        g.join(f, ry(q * math.pi / 2), np.array([[0, 0, w / 2], [w / 2, 0, 0], [0, 0, -w / 2], [-w / 2, 0, 0]])[q])
    h = 5 + fl * H; g.box((0, h + .7, 0), (w + .4, 1.4, w + .4), 0, col='#c4c8c9', rough=.6); g.box((3, h + 3, -2), (7, 4, 6), 0, col='#d5d3cc'); g.cyl((3, h + 5, -2), (3, h + 17, -2), .1, .03, n=5, col='#c0392b'); g.box((0, 4.7, w / 2 + 1.6), (9, .3, 3.4), 0, col='#d5d3cc')
    for x in (-4, 4): g.cyl((x, 0, w / 2 + 3), (x, 4.6, w / 2 + 3), .22, n=12, col='#d5d3cc')
    return g
@job(ao=20)
def im_bureaux():
    g = Geo(); w, d, H, fl = 19, 14, 3.3, 6; g.join(shell(w, d, H * fl, 0, fh=H, seed=9))
    for i in range(4): boutique(g, -w / 2 + i * w / 4, -w / 2 + (i + 1) * w / 4, d / 2, H, i + 4, i % 2 == 0)
    for j in range(1, fl):
        y = j * H; bay(g, -w / 2, w / 2, y, y + H, (-w / 2 + .6, w / 2 - .6, y + 1.0, y + 2.6), d / 2, frame=0)
        for i in range(12): g.box((-w / 2 + .6 + i * (w - 1.2) / 11, y + 1.8, d / 2 + .12), (.12, 1.9, .5), 0, **WALL)
        g.box((0, y + 2.75, d / 2 + .3), (w, .12, .7), 0, **CONC)
        if j % 2: clim(g, -5 + j * 2, y + .45, d / 2)
    roofstuff(g, w, d, H * fl, 9); return g

# ------------------------------------------------------------------ monuments
BRZ = dict(col='#8a6a45', rough=.42, metal=.85)
@job(ao=30, dist=9, ground=False, sharp=1.2)
def amazone():
    """Guerrière agoodjié : sculpture originale (pose, armes, drapé inventés), bronze d'une seule pièce."""
    D = np.load(os.path.dirname(os.path.abspath(__file__)) + '/.statue.npz'); V, W, F, J, C, PAR, B = [D[k] for k in ('V', 'W', 'F', 'J', 'C', 'PAR', 'B')]; ix = {b: i for i, b in enumerate(B)}; r = math.radians
    ps = {'hips': (0, -8, 2), 'spine': (-3, 8, -3), 'chest': (-5, 12, -3), 'neck': (-4, -6, 0), 'head': (-6, -14, 4), 'uarmR': (-158, 0, -16), 'farmR': (-26, 0, 0), 'handR': (8, 0, 0), 'uarmL': (-34, 0, 34), 'farmL': (-62, 0, 0), 'thighR': (-52, 0, -8), 'shinR': (56, 0, 0), 'footR': (-4, 0, 0), 'thighL': (9, 0, 5), 'shinL': (4, 0, 0), 'footL': (-13, 0, 0),
          'fing1R': (0, 0, 74), 'fing2R': (0, 0, 92), 'thumbR': (34, -50, 0), 'fing1L': (0, 0, -74), 'fing2L': (0, 0, -92), 'thumbL': (34, 50, 0), 'clavR': (0, 0, -14)}
    M = []; 
    for i, b in enumerate(B):
        a = [r(x) for x in ps.get(str(b), (0, 0, 0))]; R = rx(a[0]) @ ry(a[1]) @ rz(a[2]); p = PAR[i]; loc = J[i] if p < 0 else C[p] @ (J[i] - J[p])
        M.append((R, loc) if p < 0 else (M[p][0] @ R, M[p][0] @ loc + M[p][1]))
    P = np.zeros_like(V)
    for i in range(len(B)): P += W[:, [i]] * ((V - J[i]) @ (M[i][0] @ C[i]).T + M[i][1])
    # drapé : on écarte et on lisse la surface du corps pour former la tunique et le pagne court plissé
    N = np.zeros_like(P); T3 = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); fn = np.cross(P[T3[:, 1]] - P[T3[:, 0]], P[T3[:, 2]] - P[T3[:, 0]]); [np.add.at(N, T3[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    w = lambda *n: W[:, [ix[k] for k in n]].sum(1)
    tors = np.clip(w('chest', 'spine', 'hips', 'clavL', 'clavR') * 1.25, 0, 1) * (V[:, 1] < 5.4); leg = w('thighL', 'thighR'); h = V[:, 1]; kn = J[ix['shinL']][1]
    skirt = np.clip((h - (kn + .6)) / .4, 0, 1) * np.clip(leg * 1.6 + w('hips'), 0, 1); an = np.arctan2(V[:, 0] % 4 - 2, V[:, 2])
    Q = P.copy(); adj = [[] for _ in range(len(P))]
    for f in F:
        for k in range(4): adj[f[k]].append(f[(k + 1) % 4]); adj[f[(k + 1) % 4]].append(f[k])
    idx = np.where(tors + skirt > .05)[0]
    for _ in range(60):
        A = Q.copy()
        for i in idx:
            if adj[i]: A[i] = Q[i] + (np.mean(Q[adj[i]], 0) - Q[i]) * .6 * min(1, tors[i] + skirt[i])
        Q = A
    wrap = .10 * np.sin(V[:, 1] * 7 + V[:, 0] * 5) ** 2; pleat = .16 * np.sin(np.arctan2(N[:, 0], N[:, 2]) * 11) ** 2; fl = np.clip((3.0 - (h - kn)) / 3, 0, 1)
    fold = .13 * np.abs(np.sin(V[:, 1] * 4.2 - V[:, 0] * 2.6 + .5 * np.sin(V[:, 0] * 3)))
    Q += N * (tors * (.20 + fold) + skirt * .10)[:, None]
    g = Geo(); g.add(Q, F); a = lambda b: M[ix[b]][1]
    # pagne court plissé, fendu par la jambe avant ; ceinture nouée ; écharpe en travers du buste
    Rh, ph = M[ix['hips']]; SK = []; ns, nl = 120, 12
    for j in range(nl + 1):
        t = j / nl
        for i in range(ns):
            q = i / ns * 6.283; amp = .03 + .20 * t; ro = 1.42 + 1.05 * t ** .8 + amp * math.sin(q * 15 + math.sin(q * 3) * 1.4) + .10 * math.sin(q * 4 + 1); yy = .75 - 4.4 * t * (1 - .16 * max(0, math.sin(q))) ; SK.append(Rh @ np.array([ro * math.cos(q) * 1.02, yy, ro * math.sin(q) * .88 + .15 + .5 * t * max(0, math.sin(q))]) + ph)
    SF = [(j * ns + i, (j + 1) * ns + i, (j + 1) * ns + (i + 1) % ns, j * ns + (i + 1) % ns) for j in range(nl) for i in range(ns)]; inn = [tuple(np.array(p) - 0) for p in SK]
    cen = [Rh @ np.array([0, .75 - 4.4 * (k // ns) / nl, .15]) + ph for k in range(len(SK))]; IN = [np.array(p) + (c - np.array(p)) / np.linalg.norm(c - np.array(p)) * .22 for p, c in zip(SK, cen)]; o_ = len(SK)
    g.add(SK + IN, [f[::-1] for f in SF] + [tuple(i + o_ for i in f) for f in SF] + [(nl * ns + i, nl * ns + (i + 1) % ns, o_ + nl * ns + (i + 1) % ns, o_ + nl * ns + i)[::-1] for i in range(ns)] + [(i, (i + 1) % ns, o_ + (i + 1) % ns, o_ + i) for i in range(ns)])
    Rc, pc = M[ix['chest']]; bv = BVHTree.FromPolygons([tuple(p) for p in Q], [tuple(int(i) for i in f) for f in F])
    for off in (0, .34, .66):
        pth = []
        for q in np.linspace(0, 6.283, 44)[:-1]:
            d0 = np.array([math.cos(q) * math.cos(.85), math.cos(q) * math.sin(.85), math.sin(q)]); c = pc + Rc @ np.array([0, -.35 - off * .5, .1]); h_ = bv.ray_cast(Vector(c + Rc @ d0 * 4), Vector(-(Rc @ d0)), 4); pth.append(np.array(h_[0]) + Rc @ d0 * .07 if h_[0] else c + Rc @ d0 * 1.4)
        pth = np.array(pth); [pth.__setitem__(slice(None), (np.roll(pth, 1, 0) + pth * 2 + np.roll(pth, -1, 0)) / 4) for _ in range(2)]; g.tube(pth, .17, 8, closed=True)
    # ceinture, bandeau, bracelets, armes
    hp = a('spine'); g.tube([hp + np.array([1.36 * math.cos(t), .12 * math.sin(3 * t) - .5, 1.05 * math.sin(t) + .1]) for t in np.linspace(0, 6.283, 30)[:-1]], .17, 8, closed=True)
    for s in 'LR':
        e, h2 = a('farm' + s), a('hand' + s); d = h2 - e
        for k in np.linspace(.62, .92, 6): c = e + d * k; g.cyl(c - d * .012, c + d * .012, .40, n=14)
    hd = M[ix['head']]; 
    for k in range(9): a1 = (k - 4) * .30; c = hd[0] @ np.array([math.sin(a1) * .78, 1.45 + .12 * math.cos(a1 * 2), math.cos(a1) * .72 - .1]) + hd[1]; g.cyl(c, c + hd[0] @ np.array([math.sin(a1) * .15, .55 - abs(k - 4) * .06, .02]), .10, .02, n=6)
    g.tube([hd[0] @ np.array([.86 * math.sin(t), 1.22 - .22 * math.cos(t) * -1, .92 * math.cos(t) - .05]) + hd[1] for t in np.linspace(0, 6.283, 26)[:-1]], .075, 6, closed=True)
    fR = M[ix['fing1R']]; pR = fR[1] + fR[0] @ np.array([.25, -.25, 0]); ax = fR[0] @ np.array([0, .25, 1.]); ax /= np.linalg.norm(ax); up = fR[0] @ np.array([0, -1., .25]); sd = np.cross(ax, up)
    pr = [(.5, -.16), (2.6, -.25), (4.2, -.42), (5.2, -.1), (4.6, .45), (2.6, .22), (.5, .16)]; g.add([pR + ax * u + up * v + sd * t for t in (-.05, .05) for u, v in pr], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)]); g.cyl(pR - ax * .7, pR + ax * .6, .16, n=8)
    fL = M[ix['fing1L']]; pL = fL[1] + fL[0] @ np.array([-.25, -.2, 0]); low = Q[:, 1].min(); g.cyl((pL[0], low, pL[2]), (pL[0], pL[1] + 7.6, pL[2]), .13, n=8); tp = np.array([pL[0], pL[1] + 7.5, pL[2]])
    g.add([tp + np.array(q) for q in ((0, 0, 0), (.38, .6, 0), (0, 2.1, 0), (-.38, .6, 0), (0, .6, .12), (0, .6, -.12))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); g.cyl(tp + [0, -.5, 0], tp + [0, .1, 0], .22, n=8)
    # fonte en une seule peau (remaillage voxel Blender) puis allègement
    me = bpy.data.meshes.new('a'); VV = np.concatenate(g.V); me.from_pydata([tuple(p) for p in VV], [], g.F); o = bpy.data.objects.new('a', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .075; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .35; m.iterations = 2; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .13
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); PP = np.array([v.co[:] for v in e.vertices]); FF = [tuple(p.vertices) for p in e.polygons]
    print('statue', len(FF)); k = 30 / 17.0; low = PP[:, 1].min(); G2 = Geo().add((PP - [0, low, 0]) * k + [0, 4.6, 0], FF, **BRZ)
    toe = (M[ix['toeR']][1] - [0, low, 0]) * k + [0, 4.6, 0]; r2 = np.random.default_rng(3)
    for c, s in (((toe[0], 0, toe[2] - 1), (7.5, (toe[1] - .1) * 2, 9)), ((0, 0, 0), (14, 10.4, 14)), ((-4, 0, -4), (10, 13, 9)), ((4.5, 0, -3), (8, 8, 8)), ((-6, 0, 4), (6, 5.4, 6))):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5); P3 = np.array([v.co[:] for v in bm.verts]); bm.faces.ensure_lookup_table(); f3 = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        P3 = np.sign(P3) * np.abs(P3 * 2) ** .62 / 2; K = r2.normal(size=(9, 3)); P3 = P3 * (1 + .07 * np.round(np.sin(P3 @ K.T * 5 + np.arange(9)).sum(1, keepdims=True)) / 2); P3[:, 1] = np.minimum(P3[:, 1], .5); G2.add(P3 * s, f3, at=c, col='#6f5a44', rough=.75, metal=.35)
    for hh, s in ((.5, 26), (1.4, 21)): G2.box((0, hh / 2 + (0 if hh < 1 else 0), 0), (s, hh, s), .08, col='#b9b1a4', rough=.85)
    G2.box((0, 2.0, 9.6), (7, 2.2, .5), .05, col='#2a2320', rough=.3, metal=.6); return G2

@job(ao=24, dist=6)
def avion():
    """Vieil avion de ligne échoué sur la plage (modèle inventé)."""
    g = Geo(); r = np.random.default_rng(5); n = 30; ST = [(21.5, .02, -.55), (21.2, .55, -.5), (20.5, 1.15, -.38), (19.2, 1.75, -.18), (17.5, 2.2, -.05), (15.5, 2.42, 0), (12, 2.5, 0), (8, 2.5, 0), (4, 2.5, 0), (0, 2.5, 0), (-4, 2.5, 0), (-8, 2.45, .02), (-11, 2.2, .22), (-14, 1.75, .6), (-17, 1.15, 1.05), (-20, .5, 1.5), (-21, .06, 1.6)]
    zz = np.linspace(21.5, -21, 74); Z = np.array([s[0] for s in ST])[::-1]; RR = np.interp(zz, Z, [s[1] for s in ST][::-1]); YY = np.interp(zz, Z, [s[2] for s in ST][::-1]); P = []; cy = 4.0
    for z, q, y in zip(zz, RR, YY):
        for i in range(n): a = i / n * 6.283; P.append((q * math.sin(a), cy + y + q * math.cos(a), z))
    for j in range(73):
        for i in range(n):
            zm = (zz[j] + zz[j + 1]) / 2; a = (i + .5) / n * 6.283; up = math.cos(a); st = r.random()
            if 13.2 < zm < 14.7 and 5 <= i <= 8: continue
            c = np.array([.80, .79, .74]) * (1 - .10 * st); 
            if up > .35: c = c * .82 + np.array([.10, .12, .06]) * (.5 + st) * .6
            if up < -.45: c = c * np.array([.86, .78, .66])
            if .12 < up < .34 and -9 < zm < 12.8 and j % 2 == 0: g.add([P[k] for k in (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)], [(0, 1, 2, 3)], col='#14181b', rough=.2, metal=.3); continue
            if .30 < up < .72 and 18.0 < zm < 19.6: c = np.array([.07, .08, .09])
            g.add([P[k] for k in (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)], [(0, 1, 2, 3)], col=c, rough=.55, metal=.25)
    WG = dict(col='#b9b5aa', rough=.55, metal=.3)
    def aile(root, tip, cr, ct, y0, y1, th):
        for s in (1, -1):
            pr = [(0, 0), (.08, .55), (.3, 1), (.6, .7), (1, .03), (.6, -.35), (.25, -.55), (.06, -.35)]; A = []
            for q in np.linspace(0, 1, 7): c = cr + (ct - cr) * q; z = root[1] + (tip[1] - root[1]) * q; A += [(s * (root[0] + (tip[0] - root[0]) * q), y0 + (y1 - y0) * q + v * th * c * .5, z - u * c) for u, v in pr]
            F = [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(6) for i in range(8)] + [tuple(range(48, 56))]; g.add(A, F if s < 0 else [f[::-1] for f in F], **WG)
    aile((2.0, 5.5), (19, -6), 8, 2.2, 2.6, 4.2, .13); aile((.8, -14), (6.8, -18.5), 4, 1.7, 5.1, 5.7, .1)
    pr = [(0, 0), (.12, .5), (.4, .6), (1, .02), (.4, -.6), (.12, -.5)]; A = [(v * .32 * (1 - q * .5), 5.4 + q * 6.4, -12.5 - q * 5.5 - u * (6 - 3.4 * q)) for q in (0, 1) for u, v in pr]; g.add(A, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6, 12))], col='#a9483a', rough=.6); g.add(A, [(6 + i, 6 + (i + 1) % 6, (i + 1) % 6, i) for i in range(6)], col='#a9483a', rough=.6)
    for s in (1, -1):
        g.join(Geo().lathe([(2.6, .95), (2.75, 1.08), (2.3, 1.2), (0, 1.15), (-1.8, .75), (-2.2, .5)][::-1], 20, 'z', **WG).lathe([(2.6, .95), (1.6, .9), (1.6, .01)], 20, 'z', col='#111', rough=.8), None, (s * 7.4, 2.0, 3.2)); g.box((s * 7.4, 3.0, 1.8), (.25, 1.2, 3), .05, **WG)
        for z in (2,): g.cyl((s * 2.6, 2.4, z), (s * 2.6, .5, z), .16, n=8, col='#777'); [g.join(Geo().lathe([(-.2, .3), (-.2, .55), (.2, .55), (.2, .3)], 16, 'x', col='#1a1a1a', rough=.95), None, (s * 2.6 + o, .35, z)) for o in (-.3, .3)]
    g.cyl((0, 1.9, 15.5), (0, .4, 15.5), .13, n=8, col='#777'); g.join(Geo().lathe([(-.15, .2), (-.15, .42), (.15, .42), (.15, .2)], 14, 'x', col='#1a1a1a'), None, (0, .3, 15.5))
    # escalier en bois vers la porte + plancher et sièges visibles à l'intérieur
    for k in range(11): g.box((2.6 + (10 - k) * .34, .3 + k * .3, 13.95), (.36, .06, 1.5), 0, col='#7b5c3d', rough=.95)
    for z in (13.2, 14.7): g.tube([(6.2, .1, z), (2.5, 3.35, z)], .07, 5, col='#6a4d32', rough=.95); g.tube([(6.2, 1.1, z), (2.6, 4.35, z)], .05, 5, col='#6a4d32', rough=.95); [g.cyl((2.7 + q * .9, .1 + max(0, 3.2 - q * .8), z), (2.7 + q * .9, 4.2 - q * .8, z), .05, n=5, col='#6a4d32') for q in range(4)]
    g.box((0, 3.1, 2), (4.0, .1, 27), 0, col='#5b4a3a', rough=.95); 
    for k in range(14): [g.box((s * 1.1, 3.7, 11 - k * 1.5), (1.3, 1.1, .2), .05, col='#3b5568', rough=.9) for s in (1, -1)]
    return g

@job(ao=28, dist=5)
def arche():
    """Porte face à la mer : arc blanc, bas-relief doré de silhouettes en marche (relief dessiné pour le jeu)."""
    g = Geo(); W0 = dict(col='#ece7dc', rough=.9); R0 = dict(col='#5e211b', rough=.85); OR = dict(col='#c9973a', rough=.4, metal=.6)
    g.box((0, .35, 0), (26, .7, 9), .06, col='#b7a791', rough=.95); g.box((0, .85, 0), (24, .4, 7.4), .06, col='#cbbda6', rough=.95)
    for x in (-10.2, -5.7, 5.7, 10.2):
        g.box((x, 5.4, 0), (1.9, 9, 3), .05, **W0)
        for s in (1, -1): g.box((x, 5.4, s * 1.52), (1.15, 8.2, .08), 0, **R0); [g.join(fig(k), None, (x, 1.7 + k * 1.15, s * 1.6)) for k in range(7)]
    n = 22; a = np.linspace(0, math.pi, n + 1)
    for s in (1, -1):
        for i in range(n):
            p = [(-4.75 * math.cos(t), 6.6 + 2.6 * math.sin(t)) for t in (a[i], a[i + 1])]; f = [(p[0][0], p[0][1], s * 1.5), (p[1][0], p[1][1], s * 1.5), (p[1][0], 9.95, s * 1.5), (p[0][0], 9.95, s * 1.5)]; quad(g, *(f if s > 0 else f[::-1]), **R0)
    for i in range(n): p = [(-4.75 * math.cos(t), 6.6 + 2.6 * math.sin(t)) for t in (a[i], a[i + 1])]; quad(g, (p[0][0], p[0][1], 1.5), (p[0][0], p[0][1], -1.5), (p[1][0], p[1][1], -1.5), (p[1][0], p[1][1], 1.5), **W0)
    for s in (1, -1): g.tube([(-4.75 * math.cos(t), 6.6 + 2.6 * math.sin(t), s * 1.5) for t in a], .16, 6, **W0)
    g.box((0, 12.2, 0), (24.4, 4.6, 3.6), .08, **W0); g.box((0, 14.6, 0), (25, .35, 4.1), .05, **W0); g.box((0, 9.95, 0), (25, .3, 4.0), .05, **W0)
    for s in (1, -1):
        g.box((0, 12.2, s * 1.82), (23, 3.7, .08), 0, **R0)
        for side in (1, -1):
            for k in range(15): q = 1.45 - k * .072; f = Geo().join(fig(k, 1), np.diag([side * q * 1.25, q * 1.35, 1])); g.join(f, None, (side * (10.6 - 8.8 * (1 - (1 - k / 15) ** 1.45)), 10.75 + k * .045, s * 1.9))
        g.add([(-1.0, 12.5, s * 1.95), (1.0, 12.5, s * 1.95), (.7, 12.0, s * 1.95), (-.7, 12.0, s * 1.95), (0, 13.7, s * 1.95), (.8, 12.65, s * 1.95), (0, 12.65, s * 1.95)], [(0, 3, 2, 1), (4, 6, 5), (0, 1, 2, 3), (4, 5, 6)], **OR)
    return g
def fig(k, walk=0):
    """Petite silhouette en relief."""
    g = Geo(); O = dict(col='#c9973a', rough=.45, metal=.55); s = .10 + .05 * (k % 2); g.cyl((0, .86, -.03), (0, .86, .05), .095, n=8, **O); g.box((.02, .56, .02), (.20, .42, .08), .02, **O)
    for x, y in ((-s, 0), (s, 0)): g.tube([(0, .38, .02), (x * .6 + .04, .20, .02), (x, .0, .02)], .045, 5, **O)
    g.tube([(-.08, .72, .04), (-.18, .5, .05), (-.02 if walk else -.12, .36, .06)], .032, 5, **O); g.tube([(.10, .72, .04), (.20, .54, .05), (.32 if walk else .1, .50, .06)], .032, 5, **O); return g

@job(ao=28, dist=6)
def etoile():
    """Place de l'Étoile Rouge : étoile de béton rouge à cinq branches, colonne et figure."""
    g = Geo(); RO = dict(col='#b3201c', rough=.7); 
    for i in range(24): a, b = i / 24 * 6.283, (i + 1) / 24 * 6.283; [quad(g, (r0 * math.cos(b), y, r0 * math.sin(b)), (r0 * math.cos(a), y, r0 * math.sin(a)), (r1 * math.cos(a), y - .001, r1 * math.sin(a)), (r1 * math.cos(b), y - .001, r1 * math.sin(b)), col='#bfb19a', rough=.95) for r0, r1, y in ((0, 6, .7), (6, 13, .36))]; [quad(g, (q * math.cos(a), y0, q * math.sin(a)), (q * math.cos(b), y0, q * math.sin(b)), (q * math.cos(b), y1, q * math.sin(b)), (q * math.cos(a), y1, q * math.sin(a)), col='#a79a86', rough=.95) for q, y0, y1 in ((6, .7, .36), (13, .36, 0))]
    P = [(0, 5.2, 0)] + [((15 if i % 2 == 0 else 5.6) * math.sin(i * math.pi / 5), 2.2 if i % 2 == 0 else 3.4, (15 if i % 2 == 0 else 5.6) * math.cos(i * math.pi / 5)) for i in range(10)]; Q = [(x, y - .9, z) for x, y, z in P[1:]]
    g.add(P + Q, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(1 + i, 11 + i, 11 + (i + 1) % 10, 1 + (i + 1) % 10) for i in range(10)] + [tuple(range(11, 21))[::-1]], **RO)
    for i in range(5): a = i * 2 * math.pi / 5; g.box((11 * math.sin(a), .9, 11 * math.cos(a)), (1.0, 1.9, 1.0), .05, **RO)
    n = 8
    for y0, y1, r0, r1 in ((4.4, 24, 1.7, .95),):
        A = [(q * math.cos(i / n * 6.283 + .39), y, q * math.sin(i / n * 6.283 + .39)) for y, q in ((y0, r0), (y1, r1)) for i in range(n)]; g.add(A, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], col='#d8d1c0', rough=.9)
    g.box((0, 24.3, 0), (2.6, .6, 2.6), .08, col='#d8d1c0'); k = 3.1; F = dict(col='#33382f', rough=.5, metal=.7); b = Geo(); b.box((0, 1.25, 0), (.42, .62, .26), .1, 2, **F); b.cyl((0, 1.55, 0), (0, 1.68, 0), .07, n=8, **F); b.join(Geo().lathe([(-.15, .02), (-.1, .09), (0, .125), (.1, .1), (.15, .02)], 10, 'y', **F), None, (0, 1.80, .01))
    for s in (1, -1): b.tube([(s * .10, 1.0, 0), (s * .13, .55, .08 * s), (s * .13, .05, .02 * -s)], [.12, .09, .06], 8, **F); b.box((s * .13, .04, .06), (.10, .08, .26), .02, **F)
    b.tube([(.22, 1.48, 0), (.34, 1.85, .02), (.30, 2.25, .05)], [.08, .065, .05], 8, **F); b.tube([(-.22, 1.48, 0), (-.36, 1.2, .06), (-.22, 1.0, .24)], [.08, .065, .05], 8, **F); b.cyl((.30, 2.1, .05), (.30, 2.62, .05), .03, .08, n=8, **F); g.join(b, np.eye(3) * k, (0, 24.6, 0)); return g

@job(ao=20, dist=7)
def palais():
    g = Geo(); BE = dict(col='#d8c3a0', rough=.85); BR = dict(col='#9a5f3c', rough=.85); VG = dict(col='#1d4a44', rough=.10, metal=.55, em=5)
    def aile(w, h, d, y0, nx, ny, m, at):
        a = Geo(); a.box((0, y0 + h / 2, 0), (w, h, d), .05, **BE)
        for s in (1, -1):
            a.box((0, y0 + h / 2 - .1, s * d / 2), (w - 1.6, h - 1.7, .16), 0, **VG)
            for i in range(nx + 1): a.box((-(w - 1.6) / 2 + i * (w - 1.6) / nx, y0 + h / 2 - .1, s * (d / 2 + .08)), (.09, h - 1.7, .12), 0, col='#e9e4d6')
            for j in range(ny + 1): a.box((0, y0 + .75 + j * (h - 1.7) / ny, s * (d / 2 + .08)), (w - 1.6, .09, .12), 0, col='#e9e4d6')
        for i in range(int(w / 5) + 1):
            for s in (1, -1): a.box((-w / 2 + 1 + i * (w - 2) / int(w / 5), y0 / 2, s * (d / 2 - 1)), (.9, y0, .9), 0, **BR)
        g.join(a, m, at)
    aile(24, 6.5, 11, 4.2, 20, 7, ry(.22), (-23, 0, 1.5)); aile(24, 6.5, 11, 4.2, 20, 7, ry(-.22), (23, 0, 1.5)); aile(20, 6.5, 12, 4.2, 18, 7, None, (-44, 0, 5.5)); aile(20, 6.5, 12, 4.2, 18, 7, None, (44, 0, 5.5))
    g.box((0, 8, -4), (24, 16, 12), .05, **BE)
    for j in range(4):
        for x, ww in ((-9, 4), (-5.4, 2), (0, 4.4), (5.4, 2), (9, 4)):
            if j == 0 and x == 0: continue
            g.box((x, 2.4 + j * 3.9, 2.05), (ww, 2.4, .12), 0, **VG); [g.box((x - ww / 2 + (i + .5) * ww / int(ww * 1.5), 2.4 + j * 3.9, 2.14), (.06, 2.4, .1), 0, col='#e9e4d6') for i in range(int(ww * 1.5))]; g.box((x, 2.4 + j * 3.9, 2.14), (ww, .06, .1), 0, col='#e9e4d6')
    for x in (-13.6, 13.6): g.box((x, 9.6, -3), (3.6, 19.2, 5), .06, **BR)
    for x in (-33.8, 33.8): g.box((x, 6.6, 2), (3.4, 13.2, 6), .06, **BR)
    for x in (-54.6, 54.6): g.box((x, 6.6, 5), (3, 13.2, 9), .06, **BR)
    g.box((0, 4.6, 5.5), (15, .5, 7), .06, **BE); [g.box((x, 2.2, 8.2), (.8, 4.4, .8), .03, **BE) for x in (-6.6, -2.4, 2.4, 6.6)]; g.box((0, 2, 2.1), (3.6, 3.6, .1), 0, col='#3a2216', rough=.4); g.box((0, .1, 6), (18, .2, 9), 0, col='#b89878')
    g.cyl((0, 16, -4), (0, 25, -4), .09, .05, n=6, col='#ddd', metal=.5); [g.box((c[0], 23.4 + c[1], -4), (c[2], c[3], .04), 0, col=c[4], rough=.8) for c in ((.55, .6, 1.0, 2.4, '#0f7a3e'), (1.85, 1.2, 1.6, 1.2, '#f2c318'), (1.85, 0, 1.6, 1.2, '#c8202b'))]; return g

# ------------------------------------------------------------------ rue
@job(ao=20, dist=1.5)
def etal():
    g = Geo(); r = np.random.default_rng(3)
    for x in (-1.1, 1.1): [g.cyl((x, 0, z), (x, .85, z), .035, n=5, **WOOD) for z in (-.5, .5)]
    g.box((0, .87, 0), (2.5, .05, 1.25), 0, **WOOD)
    for i, c in enumerate(['#d9441e', '#f1b323', '#4f8f2f', '#c62a2a', '#e8dcc0', '#7a2f5c']):
        x, z = -1 + (i % 3) * 1, -.3 + (i // 3) * .6; g.join(Geo().lathe([(0, .16), (.12, .24), (.14, .24)], 10, 'y', col='#b7b2a6', rough=.5), None, (x, .9, z))
        for q in range(9): a = q / 6 * 6.283; ra = .12 if q < 6 else .05; g.join(Geo().lathe([(-.055, .01), (-.03, .05), (.03, .05), (.055, .01)], 6, 'y', col=c, rough=.55), None, (x + ra * math.cos(a), 1.03 + (.07 if q >= 6 else 0), z + ra * math.sin(a)))
    g.cyl((.0, 0, -.75), (.0, 2.35, -.75), .025, n=6, col='#ddd'); n = 16; P = [(0, 2.62, -.75)]; 
    for i in range(n): a = i / n * 6.283; P.append((1.65 * math.cos(a), 2.05, -.75 + 1.65 * math.sin(a)))
    for i in range(n): f = (0, 1 + (i + 1) % n, 1 + i); g.add([P[q] for q in f], [(0, 1, 2), (2, 1, 0)], col='#ffffff' if i // 2 % 2 else '#f3ead6', rough=.85, tint=1 if i // 2 % 2 else 0)
    return g
@job(ao=20, dist=1.5)
def etal_pagne():
    g = Geo()
    for x in (-1.4, 1.4): [g.cyl((x, 0, z), (x, 2.3, z), .04, n=5, **WOOD) for z in (-.8, .8)]
    P = [(-1.7, 2.35, -1.1), (1.7, 2.35, -1.1), (1.7, 2.1, 1.3), (-1.7, 2.1, 1.3)]; g.add(P, [(3, 2, 1, 0), (0, 1, 2, 3)], col='#ffffff', rough=.9, tint=1); g.box((0, .7, -.1), (2.7, .06, 1.2), 0, **WOOD); C = ['#0d2f6e', '#f2a516', '#a51f1b', '#14532d', '#e9582b', '#5f8fd0', '#e8d9b0', '#6b1f5a']
    for i in range(9): [g.box((-1.15 + i * .29, .77 + j * .07, -.1), (.26, .065, .8), .01, col=C[(i * 3 + j) % 8], rough=.95) for j in range(3 + i % 3)]
    for i in range(6): g.box((-1.2 + i * .48, 1.55, -.8), (.42, 1.3, .03), 0, col=C[(i * 5 + 1) % 8], rough=.95)
    return g
@job(ao=12, dist=1)
def lampadaire():
    g = Geo(); G0 = dict(col='#8f979c', rough=.45, metal=.6); g.cyl((0, 0, 0), (0, .8, 0), .13, .11, n=8, **G0); g.cyl((0, .8, 0), (0, 8.2, 0), .08, .05, n=8, **G0); g.tube([(0, 8.1, 0), (0, 8.6, .3), (0, 8.75, 1.0), (0, 8.75, 1.6)], .04, 6, **G0); g.box((0, 8.74, 1.9), (.26, .10, .75), .03, col='#555b5f', rough=.5); g.box((0, 8.68, 1.95), (.2, .03, .55), 0, col='#fff3da', em=6); return g
@job()
def poteau():
    g = Geo(); g.cyl((0, 0, 0), (0, 8.5, 0), .13, .09, n=7, col='#6d5a46', rough=.95); g.box((0, 7.9, 0), (1.8, .1, .1), 0, col='#5b4a39'); [g.cyl((x, 7.95, 0), (x, 8.12, 0), .04, n=5, col='#d9dee0') for x in (-.8, -.4, .4, .8)]; g.box((.24, 6.6, 0), (.35, .5, .3), .03, col='#878c8e', metal=.4); return g
@job(ao=12, dist=1)
def panneau():
    g = Geo(); [g.cyl((x, 0, 0), (x, 6.4, 0), .12, n=8, col='#6b7074', metal=.5) for x in (-2, 2)]; g.box((0, 5.2, -.05), (7.2, 3.4, .14), 0, col='#3a3d40'); g.box((0, 7.02, .3), (6, .06, .1), 0, col='#fff', em=6); return g
@job(ao=14, dist=1)
def banc(): g = Geo(); [g.box((x, .22, 0), (.12, .44, .45), .02, **CONC) for x in (-.75, .75)]; [g.box((0, .46, z), (1.9, .05, .12), .01, **WOOD) for z in (-.15, 0, .15)]; return g
@job(ao=14, dist=1)
def chaises():
    g = Geo(); 
    for x, z, a, c in ((-.75, .1, .4, '#2f8f4a'), (.75, 0, -.5, '#c5281f'), (.1, .85, 3.0, '#d9d8d0')):
        b = Geo(); b.box((0, .43, 0), (.46, .04, .44), .01, col=c, rough=.45); b.join(Geo().box((0, .22, 0), (.44, .44, .035), .01, col=c, rough=.45), rx(-.14), (0, .43, -.21)); [b.box((sx * .2, .21, sz * .19), (.045, .43, .045), 0, col=c, rough=.45) for sx in (1, -1) for sz in (1, -1)]; [b.box((sx * .23, .62, 0), (.04, .03, .42), 0, col=c, rough=.45) for sx in (1, -1)]; g.join(b, ry(a), (x, 0, z))
    g.cyl((0, 0, 0), (0, .7, 0), .04, n=6, col='#ccc'); g.cyl((0, .7, 0), (0, .73, 0), .45, n=16, col='#e9e6dc', rough=.4); [g.cyl((x, .73, z), (x, .95, z), .035, .015, n=7, col='#3d5f2a', rough=.15) for x, z in ((.1, .1), (-.12, -.05))]; return g
@job(ao=16, dist=3, ground=False)
def pilotis():
    g = Geo(); r = np.random.default_rng(1)
    for x in (-3, 0, 3): [g.cyl((x, -3, z), (x + r.uniform(-.1, .1), 1.6, z), .09, n=6, **WOOD) for z in (-2.6, 0, 2.6)]
    g.box((0, 1.65, .5), (7.4, .12, 7.4), 0, col='#7a5a3a', rough=.95)
    for m, at in ((None, (0, 1.7, 2.6)), (ry(math.pi), (0, 1.7, -2.6)), (ry(math.pi / 2), (3, 1.7, 0)), (ry(-math.pi / 2), (-3, 1.7, 0))):
        w = 6 if at[0] == 0 else 5.2; b = Geo(); n = int(w / .16)
        for i in range(n): x = -w / 2 + (i + .5) * w / n; (0 if at[2] > 0 and abs(x) < .5 else b.box((x, 1.15, 0), (.15, 2.3, .05), 0, col=np.array([.52, .39, .24]) * r.uniform(.7, 1.15), rough=.95))
        g.join(b, m, at)
    for s in (1, -1):
        for k in range(5): A = [(-4, 6.6 - k * .55, s * (.05 + k * .75)), (4, 6.6 - k * .55, s * (.05 + k * .75)), (4, 5.85 - k * .55, s * (.98 + k * .75)), (-4, 5.85 - k * .55, s * (.98 + k * .75))]; g.add(A, [(0, 1, 2, 3)[::-s], (0, 1, 2, 3)[::s]], col=np.array([.55, .43, .26]) * (1 - k * .05), rough=1)
    return g
@job(ao=14, dist=1.2)
def barils(): g = Geo(); [g.join(Geo().lathe([(0, .001), (0, .29), (.3, .29), (.31, .305), (.33, .29), (.6, .29), (.61, .305), (.63, .29), (.88, .29), (.88, .001)], 16, 'y', col=c, rough=.55, metal=.4), None, (x, 0, z)) for x, z, c in ((0, 0, '#2a5b8c'), (.65, .1, '#8d3b22'), (.3, .6, '#3d6b45'))]; return g
@job(ao=14, dist=2)
def conteneur():
    g = Geo(); g.box((0, 1.3, 0), (2.3, 2.45, 5.9), 0, col='#ffffff', rough=.6, metal=.3, tint=1)
    for s in (1, -1): [g.box((s * 1.17, 1.3, -2.8 + i * .28), (.06, 2.3, .14), 0, col='#ffffff', rough=.6, metal=.3, tint=1) for i in range(21)]
    [g.box((sx * 1.16, 1.3, sz * 2.94), (.14, 2.6, .14), 0, col='#ffffff', tint=1, rough=.6) for sx in (1, -1) for sz in (1, -1)]; [g.cyl((x, .2, 2.99), (x, 2.4, 2.99), .02, n=5, col='#ccc', metal=.6) for x in (-.7, -.3, .3, .7)]; return g

# ------------------------------------------------------------------ végétation : vraies feuilles, sans découpe alpha
def fronde(g, o, az, L, droop, w, n=15, col=(.16, .30, .08), r=None):
    d = np.array([math.sin(az), 0, math.cos(az)]); sd = np.array([d[2], 0, -d[0]]); pts = []
    for i in range(n + 1): t = i / n; pts.append(o + d * L * t * (1 - .22 * t * t) + np.array([0, L * (.42 * t - droop * t * t), 0]))
    for i in range(n):
        a, b = pts[i], pts[i + 1]; t = (i + .5) / n; ww = w * math.sin(min(1, t * 1.25 + .12) * math.pi * .78) + .08
        for s in (1, -1):
            c = np.array(col) * (.75 + .5 * r.random()); tip = (a + b) / 2 + sd * s * ww + d * ww * .55 + np.array([0, -ww * .55, 0]); g.add([a, b, tip], [(0, 1, 2), (2, 1, 0)], col=c, rough=.88, em=LEAF)
    g.add([pts[0] - sd * .05, pts[0] + sd * .05, pts[n // 2] + sd * .03, pts[n // 2] - sd * .03], [(0, 1, 2, 3), (3, 2, 1, 0)], col=(.36, .36, .16), em=LEAF)
def palm(h, lean, nf, L, w, tr, col, royal=0):
    g = Geo(); r = np.random.default_rng(int(h * 10)); path = [(lean * (i / 9) ** 1.7, h * i / 9, 0) for i in range(10)]; g.tube(path, [tr * (1.35 if i == 0 else 1.05 - .35 * i / 9 + (.12 if royal and 3 < i < 7 else 0)) for i in range(10)], 8, col='#8b7b66' if royal else '#77664f', rough=.98)
    o = np.array(path[-1]); 
    if royal: g.cyl(o, o + [0, 1.5, 0], tr * .62, tr * .4, n=8, col='#5d8a35', rough=.5); o = o + [0, 1.5, 0]
    else:
        for i in range(6): a = i * 1.05; g.join(Geo().lathe([(-.16, .02), (-.08, .12), (.08, .12), (.15, .02)], 7, 'y', col='#6f7a2c', rough=.6), None, o + [.26 * math.cos(a), -.22, .26 * math.sin(a)])
    for i in range(nf): k = i / nf; fronde(g, o, i * 2.4, L * r.uniform(.85, 1.08), .28 + .72 * k, w, 13, col, r)
    return g
@job(sharp=.3)
def cocotier(): return palm(8.2, 1.9, 17, 3.7, .85, .17, (.19, .31, .07))
@job(sharp=.3)
def palmier(): return palm(9.0, .15, 15, 3.4, .95, .26, (.13, .30, .08), 1)
@job(sharp=.3)
def raphia():
    g = Geo(); r = np.random.default_rng(8)
    for i in range(18): fronde(g, np.array([r.uniform(-.4, .4), .1, r.uniform(-.4, .4)]), i * 2.4, r.uniform(4.2, 6.2), .30 + .35 * (i / 18), 1.0, 13, (.15, .29, .06), r)
    return g
def feuillage(g, blobs, n, size, col, r):
    for c, s in blobs:
        m = int(n * s[0] * s[2] / 6 * (1 if s[0] > 1.35 else 3.2))
        for _ in range(m):
            d = r.normal(size=3); d /= np.linalg.norm(d); 
            if d[1] < -.35: d[1] *= -.5
            q = r.uniform(.72, 1.05); p = np.array(c) + d * np.array(s) * q; nn = d * .7 + r.normal(size=3) * .5 + [0, .5, 0]; nn /= np.linalg.norm(nn); t = np.cross(nn, r.normal(size=3)); t /= np.linalg.norm(t); b = np.cross(nn, t); z = size * r.uniform(.7, 1.3)
            sh = (.45 + .55 * np.clip((d[1] + .4) / 1.2, 0, 1)) * (.6 + .4 * (q - .72) / .33) * r.uniform(.8, 1.2); g.add([p - t * z, p - b * z * .55 , p + t * z, p + b * z * .55], [(0, 1, 2, 3)], col=np.array(col) * sh, rough=.92, em=LEAF)
@job(sharp=.05)
def arbre():
    """Badamier : couronne étagée en parasol."""
    g = Geo(); r = np.random.default_rng(2); T0 = dict(col='#5e4e3e', rough=.98); g.tube([(0, 0, 0), (.1, 1.2, 0), (0, 2.6, .1), (.05, 4.2, 0)], [.34, .24, .20, .13], 8, **T0); B = []
    for i in range(7): a = i * .9; L = 2.6 + .5 * (i % 2); y = 2.5 + (i % 3) * .55; g.tube([(0, y, 0), (L * .5 * math.cos(a), y + .75, L * .5 * math.sin(a)), (L * math.cos(a), y + 1.2, L * math.sin(a))], [.11, .07, .03], 5, **T0); B.append(((L * .85 * math.cos(a), y + 1.45, L * .85 * math.sin(a)), (1.75, .62, 1.75)))
    B += [((0, 4.9, 0), (2.1, .8, 2.1)), ((0, 4.0, 0), (2.6, .6, 2.6))]; feuillage(g, B, 105, .30, (.20, .37, .09), r); return g
@job(sharp=.05)
def manguier():
    g = Geo(); r = np.random.default_rng(6); T0 = dict(col='#4f4438', rough=.98); g.tube([(0, 0, 0), (0, 1.6, .1), (.2, 3.2, 0)], [.45, .33, .2], 9, **T0); [g.tube([(0, 2, 0), (1.6 * math.cos(a), 3.6, 1.6 * math.sin(a))], [.2, .08], 6, **T0) for a in (0, 1.6, 3.1, 4.6)]
    feuillage(g, [((0, 5.2, 0), (2.6, 2.1, 2.6)), ((1.7, 4.4, .6), (2, 1.6, 2)), ((-1.6, 4.5, .9), (2, 1.6, 2)), ((.2, 4.3, -1.8), (2, 1.6, 2))], 170, .30, (.11, .24, .06), r); return g
@job(sharp=.05)
def buisson(): g = Geo(); r = np.random.default_rng(4); feuillage(g, [((0, .5, 0), (.9, .65, .9)), ((.6, .4, .3), (.6, .5, .6))], 260, .15, (.17, .31, .08), r); return g
@job(sharp=.05)
def massif():
    g = Geo(); r = np.random.default_rng(4); feuillage(g, [((0, .25, 0), (1.3, .38, .5))], 420, .11, (.16, .30, .08), r)
    for _ in range(46): p = (r.uniform(-1.2, 1.2), r.uniform(.42, .66), r.uniform(-.42, .42)); a = r.uniform(0, 3); g.add([(p[0] - .06, p[1], p[2]), (p[0], p[1] + .02, p[2] + .06), (p[0] + .06, p[1], p[2]), (p[0], p[1] + .02, p[2] - .06)], [(0, 1, 2, 3)], col=['#c0392b', '#e0b13a', '#8a1c3c'][int(r.integers(3))], em=LEAF)
    return g
@job(sharp=.3)
def herbe():
    g = Geo(); r = np.random.default_rng(9)
    for _ in range(30): a = r.uniform(0, 6.28); q = r.uniform(0, .5); h = r.uniform(.25, .7); x, z = q * math.cos(a), q * math.sin(a); l = r.uniform(-.25, .25, 2); w = .03; g.add([(x - w, 0, z), (x + w, 0, z), (x + l[0], h, z + l[1])], [(0, 1, 2), (2, 1, 0)], col=np.array([.30, .36, .12]) * r.uniform(.7, 1.2), em=LEAF)
    return g

# ------------------------------------------------------------------ intérieurs (9 x 7 m, porte en z = +3.5)
def piece(murs, sol, plinthe='#5a4030'):
    g = Geo(); w, d, h = 9, 7, 3.1; k = dict(rough=.92)
    for i in range(9):
        for j in range(7): x, z = -4.5 + i, 3.5 - j; quad(g, (x, 0, z), (x + 1, 0, z), (x + 1, 0, z - 1), (x, 0, z - 1), col=np.array(hexc(sol)) * (1 if (i + j) % 2 else .86), rough=.45); quad(g, (x, h, z - 1), (x + 1, h, z - 1), (x + 1, h, z), (x, h, z), col='#e6e0d2', **k)
    for W, m, at, dr in ((9, None, (0, 0, -3.5), 0), (9, ry(math.pi), (0, 0, 3.5), 1), (7, ry(math.pi / 2), (-4.5, 0, 0), 0), (7, ry(-math.pi / 2), (4.5, 0, 0), 0)):
        b = Geo(); 
        for i in range(W):
            x = -W / 2 + i
            for y0, y1 in ((0, .12), (.12, 1.1), (1.1, 2.1), (2.1, h)):
                if dr and abs(x + .5) < .6 and y0 < 2.1: continue
                quad(b, (x, y0, 0), (x + 1, y0, 0), (x + 1, y1, 0), (x, y1, 0), col=plinthe if y0 == 0 else murs, **k)
        if dr: b.box((0, 1.05, -.05), (1.0, 2.1, .06), 0, col='#4a2f1d', rough=.6); b.box((.36, 1.0, .02), (.04, .14, .06), 0, col=CHR2, metal=1, rough=.3); [b.box((x, 1.08, .02), (.08, 2.16, .1), 0, col='#38241a') for x in (-.54, .54)]; b.box((0, 2.14, .02), (1.16, .08, .1), 0, col='#38241a')
        g.join(b, m, at)
    for x in (-2.2, 2.2): g.box((x, 3.05, 0), (.16, .05, 2.2), 0, col='#fff6e4', em=6)
    return g
CHR2 = '#c9ccd0'
def comptoir(g, z=-1.3, w=5, c='#5b3a22'): g.box((0, .5, z), (w, 1.0, .7), .02, col=c, rough=.6); g.box((0, 1.03, z), (w + .2, .07, .86), .015, col='#241a14', rough=.3)
def arme(g, k, x, y, z, m=None):
    B = dict(col='#1c1d20', rough=.4, metal=.75); W_ = dict(col='#6d4323', rough=.6); a = Geo()
    if k == 0: a.box((.02, .05, 0), (.20, .04, .03), .005, **B); a.box((-.05, -.01, 0), (.05, .11, .03), .005, col='#26262a')
    elif k == 1: a.cyl((.05, .05, 0), (.62, .05, 0), .014, n=8, **B); a.box((0, .04, 0), (.2, .07, .04), .008, **B); a.box((.25, .02, 0), (.16, .04, .04), .01, **W_); a.box((-.22, .0, 0), (.28, .09, .035), .02, **W_)
    elif k == 2: a.box((.05, .05, 0), (.32, .07, .045), .008, **B); a.box((.08, -.08, 0), (.045, .2, .03), .005, **B); a.box((-.05, -.03, 0), (.045, .11, .03), .005, col='#26262a')
    else: a.box((-.08, 0, 0), (.13, .035, .025), .008, **W_); a.box((.2, .01, 0), (.42, .06, .006), 0, col='#aeb4ba', metal=1, rough=.25)
    g.join(a, m, (x, y, z))
@job(ao=36, dist=3, ground=False)
def int_armes():
    g = piece('#6f7568', '#7d776b', '#33352f'); comptoir(g, -1.5, 5.6, '#3d4038')
    for x in (-2.7, 0, 2.7):
        g.box((x, 1.75, -3.43), (2.4, 1.7, .06), 0, col='#4a3524', rough=.85)
        for i in range(5): arme(g, 1 if i % 2 == 0 else 2, x - .25, 1.12 + i * .33, -3.36)
    for i in range(7): arme(g, 0 if i % 2 else 3, -2.2 + i * .7, 1.085, -1.5, rx(-math.pi / 2))
    for s in (1, -1):
        for j in range(3): g.box((s * 4.2, .55 + j * .7, -.6), (.55, .05, 3.6), 0, col='#51555a', metal=.5, rough=.5); [g.box((s * 4.2, .70 + j * .7, -2.1 + i * .5), (.34, .24, .38), .01, col=['#5b5a32', '#7a3b22', '#36506b'][(i + j) % 3], rough=.85) for i in range(7)]
    g.box((-3.3, .35, 2.4), (1.0, .7, .7), .03, col='#5a4a2f'); g.box((-3.2, .95, 2.4), (.8, .5, .6), .03, col='#6b5a38'); return g
@job(ao=36, dist=3, ground=False)
def int_habits():
    g = piece('#e3d3bb', '#a88f73', '#7c5638'); comptoir(g, -2.2, 3, '#7a4a2a'); C = ['#0d2f6e', '#f2a516', '#a51f1b', '#14532d', '#e9582b', '#5f8fd0', '#efe6cf', '#6b1f5a', '#23232a', '#d9a02b']
    for s in (1, -1):
        for y in (1.75,): g.cyl((s * 3.9, y, -2.6), (s * 3.9, y, 2.2), .02, n=6, col=CHR2, metal=1, rough=.25); [g.box((s * 3.9, y - .42, -2.4 + i * .21), (.46, .72, .07), .02, col=C[(i * 7 + (s > 0) * 3) % 10], rough=.95) for i in range(22)]
        for j in range(5): [g.box((s * (2.1 + i * .42) , .25 + j * .42, -3.25), (.38, .16, .36), .03, col=C[(i * 3 + j * 5) % 10], rough=.95) for i in range(4)]
    for j in range(6): g.box((0, .10 + j * .42, -3.25), (8.4, .04, .42), 0, col='#8a6236', rough=.7) if j else None
    for x in (-1.9, 1.9): g.box((x, .4, .7), (1.3, .06, .8), .01, col='#8a6236'); [g.box((x - .4 + i * .27, .5, .7), (.22, .12, .3), .03, col=C[(i * 4 + 2) % 10], rough=.8) for i in range(4)]; g.box((x, .2, .7), (1.1, .4, .6), 0, col='#6d4a2b')
    g.box((3.4, 1.15, 3.42), (1.2, 2.0, .04), .01, col='#dfe9ee', rough=.03, metal=1); return g
@job(ao=36, dist=3, ground=False)
def int_maquis():
    g = piece('#c98a3c', '#8d5a3c', '#5a2a1c'); comptoir(g, -2.3, 6, '#7a2f1c'); B = ['#2f5a2a', '#6b3a18', '#c8a24a', '#7a1d1d', '#e4e4da']
    for j in range(3): g.box((0, 1.25 + j * .55, -3.3), (6, .04, .3), 0, **WOOD); [g.cyl((-2.8 + i * .23, 1.27 + j * .55, -3.3), (-2.8 + i * .23, 1.52 + j * .55, -3.3), .042, .02, n=7, col=B[(i + j * 2) % 5], rough=.12) for i in range(25)]
    for x, z in ((-2.6, .7), (2.6, .7), (-2.6, 2.4), (2.6, 2.4)):
        g.cyl((x, 0, z), (x, .72, z), .05, n=6, col='#aaa'); g.cyl((x, .72, z), (x, .76, z), .5, n=18, col='#b8322a', rough=.5); g.cyl((x + .1, .76, z), (x + .1, 1.0, z), .035, .015, n=7, col='#2f5a2a', rough=.1); g.cyl((x - .15, .76, z + .1), (x - .15, .79, z + .1), .15, n=14, col='#f0ece0'); g.cyl((x - .15, .79, z + .1), (x - .15, .84, z + .1), .11, .04, n=10, col='#f3e3b8')
        for sx in (-.75, .75): g.box((x + sx, .42, z), (.4, .05, .4), .01, col='#2c6fa5', rough=.5); g.box((x + sx * 1.24, .65, z), (.04, .45, .4), .01, col='#2c6fa5', rough=.5); g.box((x + sx, .2, z), (.34, .4, .34), 0, col='#22557f', rough=.6)
    g.box((-3.9, 1.0, -2.9), (.9, 2.0, .8), .03, col='#c5281f', rough=.35); g.box((-3.9, 1.1, -2.48), (.7, 1.5, .03), 0, col='#dff1f5', rough=.1, em=6); return g
@job(ao=36, dist=3, ground=False)
def int_maison():
    g = piece('#8fb0a8', '#a68a6c', '#4a3324'); g.box((-3.2, .28, -2.2), (2.2, .36, 2.2), .04, **WOOD); g.box((-3.2, .56, -2.2), (2.1, .24, 2.1), .08, 2, col='#e9e4d8', rough=.95); g.box((-3.2, .66, -1.8), (2.14, .10, 1.4), .04, col='#1d4f8f', rough=.95); [g.box((-3.7 + i, .76, -3.0), (.7, .16, .4), .07, 2, col='#f4efe2', rough=.95) for i in (0, 1)]; g.box((-3.2, .9, -3.42), (2.3, 1.1, .08), .02, **WOOD)
    g.box((2.9, .28, .4), (.95, .36, 2.4), .08, 2, col='#7a2f24', rough=.9); g.box((3.3, .62, .4), (.28, .7, 2.4), .1, 2, col='#7a2f24', rough=.9); [g.box((2.9, .48, .4 + s * 1.2), (.95, .5, .24), .08, 2, col='#7a2f24', rough=.9) for s in (1, -1)]
    g.box((.4, .25, -3.1), (2.0, .5, .5), .02, col='#33241a', rough=.6); g.box((.4, 1.05, -3.15), (1.7, .98, .06), .01, col='#0c0d10', rough=.1, metal=.4); g.box((1.2, .22, .4), (1.0, .05, .6), .01, **WOOD); [g.box((1.2 + sx * .42, .1, .4 + sz * .24), (.06, .2, .06), 0, **WOOD) for sx in (1, -1) for sz in (1, -1)]; g.box((.9, .012, .4), (3.2, .02, 2.6), 0, col='#a5452f', rough=1); g.box((.9, .02, .4), (2.8, .02, 2.2), 0, col='#e0a63c', rough=1); g.box((.9, .028, .4), (2.4, .02, 1.8), 0, col='#22305c', rough=1)
    g.box((3.9, 1.0, -2.7), (1.1, 2.0, .9), .02, **WOOD); g.box((3.32, 1.0, -2.7), (.03, 1.9, .03), 0, col='#222'); [g.box((x, 1.9, -3.45), (.7, .5, .04), .01, col=c, rough=.8) for x, c in ((-1.5, '#c7702f'), (2.2, '#2f6b52'))]; return g

import time
for f, k in JOBS:
    if only and f.__name__ not in only: continue
    t = time.time(); g = f(); pk.mesh(f.__name__, g, **k); print('   ', f.__name__, round(time.time() - t, 1), 's', flush=True)
pk.save(OUT + ('/ville' if not only else '/essai'))
