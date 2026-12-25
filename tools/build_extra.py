"""Banque, salle de sport, salle de jeux, prison militaire, halle Dantokpa, sous-marin, module lunaire, combinaison, grands panneaux et faune du récif.
Modelés dans Blender, unités en mètres. Usage : python tools/build_extra.py <sortie> [noms]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
OUT = sys.argv[1]; ONLY = sys.argv[2:]; pk = Pack(); JOBS = []; pi = math.pi
def job(**k): return lambda f: JOBS.append((f, k)) or f
BL = dict(col='#eceae4', rough=.6); BET = dict(col='#b9b3a6', rough=.92); GR = dict(col='#8e969d', rough=.45, metal=.6); ALU = dict(col='#c3c8cc', rough=.3, metal=.8); NO = dict(col='#15171a', rough=.45); FO = dict(col='#24272b', rough=.7, metal=.3); OR = dict(col='#c99a3a', rough=.25, metal=.9); BOI = dict(col='#7a4c2a', rough=.5); VI = dict(col='#1d3540', rough=.06, metal=.45, em=5); LU = dict(col='#fff2d8', rough=.4, em=8)
NEO = lambda c: dict(col=c, rough=.4, em=9)
def quad(g, a, b, c, d, **k): g.add([a, b, c, d], [(0, 1, 2, 3)], **k)
def piece(W, D, H, sol, sol2, mur, bas, plaf, pas=1.0, plinthe=None):
    """Pièce carrelée : sol, plafond et quatre murs, découpés pour que l'ombre ambiante se pose bien."""
    g = Geo(); nx, nz = int(round(W / pas)), int(round(D / pas))
    for i in range(nx):
        for j in range(nz): x, z = -W / 2 + i * pas, -D / 2 + j * pas; quad(g, (x, 0, z), (x, 0, z + pas), (x + pas, 0, z + pas), (x + pas, 0, z), **(sol if (i + j) % 2 else sol2))
    quad(g, (-W / 2, H, -D / 2), (W / 2, H, -D / 2), (W / 2, H, D / 2), (-W / 2, H, D / 2), **plaf)
    for m, at, w in ((None, (0, 0, -D / 2), W), (ry(pi), (0, 0, D / 2), W), (ry(pi / 2), (-W / 2, 0, 0), D), (ry(-pi / 2), (W / 2, 0, 0), D)):
        b = Geo()
        for i in range(int(w)):
            for y0, y1, k in ((0, 1.1, bas), (1.1, H, mur)): quad(b, (-w / 2 + i, y0, 0), (-w / 2 + i + 1, y0, 0), (-w / 2 + i + 1, y1, 0), (-w / 2 + i, y1, 0), **k)
        b.box((0, .06, .02), (w, .12, .05), 0, **(plinthe or dict(col='#2a2622', rough=.6))); g.join(b, m, at)
    return g
def sortie(g, z, col='#4a3222'):
    g.box((0, 1.15, z - .05), (1.9, 2.3, .08), .02, col=col, rough=.5); [g.box((s * .47, 1.3, z - .11), (.7, 1.6, .02), .01, col='#8fb5c2', rough=.06, metal=.3) for s in (1, -1)]; [g.cyl((s * .1, .9, z - .14), (s * .1, 1.4, z - .14), .02, n=6, **OR) for s in (1, -1)]; g.text('SORTIE', .2, .02, m=ry(pi), at=(0, 2.5, z - .1), **NEO('#35e08a'))
def rampe(g, pts, H, L=1.6): [g.box((x, H - .05, z), (L, .08, .3), .02, **LU) for x, z in pts]

# ------------------------------------------------------------------ façades
@job(ao=20, dist=4, ground=True, floor=.45)
def im_banque():
    g = Geo(); W, D, H = 24, 14, 9.5; P = dict(col='#e3dccb', rough=.7)
    g.box((0, H / 2, -.6), (W, H, D - 1.2), .06, **P); g.box((0, .25, D / 2 - .4), (W, .5, 2.4), .03, col='#a89f8e', rough=.8)
    for i in range(3): g.box((0, .5 - (i + .5) * .165, D / 2 + .95 + i * .3), (8, .5 - i * .165, .32), 0, col='#b9b09f', rough=.8)
    for i in range(6):
        x = -9.5 + i * 3.8; g.lathe([(.5, .62), (.75, .62), (.85, .50), (6.9, .42), (7.05, .56), (7.4, .60)], 18, 'y', at=(x, 0, D / 2 + .1), **P)
        for k in range(10): a = k / 10 * 2 * pi; g.box((x + .475 * math.cos(a), 3.8, D / 2 + .1 + .475 * math.sin(a)), (.05, 5.9, .05), 0, col='#c9c0ac', rough=.8)
    g.box((0, 7.8, D / 2 - .2), (W + .6, .8, 2.2), .05, **P); g.box((0, 8.35, D / 2 - .2), (W + 1.2, .3, 2.8), .05, **P); g.prof([(-.3, 8.5), (.3, 8.5), (.3, 8.6), (.3, 8.6)], .1, 0, **P)
    g.add([(-W / 2 - .4, 8.5, D / 2 + 1), (W / 2 + .4, 8.5, D / 2 + 1), (0, 11.2, D / 2 + 1), (-W / 2 - .4, 8.5, D / 2 - 1.2), (W / 2 + .4, 8.5, D / 2 - 1.2), (0, 11.2, D / 2 - 1.2)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (0, 2, 5, 3)], **P)
    g.text('BANQUE DU GOLFE', 1.0, .14, bold=.02, at=(0, 7.8, D / 2 + .96), col='#8a6420', metal=.8, rough=.3, em=10); g.lathe([(0, .9), (.12, .9), (.14, .75), (.14, .01)], 28, 'z', at=(0, 9.55, D / 2 + 1), **OR); g.text('G', 1.0, .06, bold=.04, at=(0, 9.5, D / 2 + 1.2), col='#5a3a10')
    for i in (0, 1, 3, 4):
        x = -7.6 + i * 3.8; g.box((x, 3.4, D / 2 - 1.18), (2.2, 4.4, .12), .03, **NO); g.box((x, 3.4, D / 2 - 1.12), (2.0, 4.2, .05), 0, **VI); [g.cyl((x - .8 + k * .4, 1.3, D / 2 - .98), (x - .8 + k * .4, 5.5, D / 2 - .98), .03, n=5, **FO) for k in range(5)]
    g.box((0, 2.4, D / 2 - 1.18), (2.8, 3.9, .16), .03, **OR); [g.box((s * .66, 2.3, D / 2 - 1.08), (1.2, 3.5, .06), .01, col='#2a4a58', rough=.06, metal=.4, em=8) for s in (1, -1)]
    for s in (1, -1):
        for j in range(3): g.box((s * (W / 2 + .02), 4.6, -4 + j * 4), (.1, 4.0, 1.8), .02, **VI)
    g.box((0, H + .4, -.6), (W, .8, D - 1.2), .04, **P); [g.box((x, H + 1.2, -3), (2, 1.2, 2), .05, **GR) for x in (-6, 5)]
    return g
def vitrine(titre, sous, c1, c2, mur, W=20, D=12, H=7.6):
    g = Geo(); M = dict(col=mur, rough=.8); g.box((0, H / 2, -.3), (W, H, D - .6), .05, **M); g.box((0, .1, D / 2), (W, .2, 1.2), .02, **BET)
    for i in range(8):
        x = -W / 2 + 1.7 + i * (W - 3.4) / 7
        if i in (3, 4): continue
        g.box((x, 1.95, D / 2 - .26), (2.15, 3.1, .12), .02, **NO); g.box((x, 1.95, D / 2 - .20), (2.0, 2.95, .05), 0, col='#3a5562', rough=.05, metal=.35, em=8)
    [g.box((s * .75, 1.7, D / 2 - .22), (1.4, 2.8, .1), .02, col='#4a6a78', rough=.05, metal=.3, em=8) for s in (1, -1)]; g.box((0, 3.25, D / 2 - .2), (3.3, .2, .2), .02, **ALU)
    g.box((0, 5.0, D / 2 - .1), (W - .6, 2.0, .3), .04, col='#101216', rough=.35); g.text(titre, 1.25, .12, bold=.025, at=(0, 5.15, D / 2 + .1), **NEO(c1)); g.text(sous, .38, .06, at=(0, 4.32, D / 2 + .1), **NEO(c2))
    for y, c in ((6.12, c1), (3.88, c2)): g.box((0, y, D / 2 + .08), (W - .5, .06, .06), 0, **NEO(c))
    for s in (1, -1): g.box((s * (W / 2 - .28), 3.7, D / 2 + .02), (.12, 7.0, .1), 0, **NEO(c2)); [g.box((s * (W / 2 + .02), 5.4, -3.5 + j * 3.5), (.08, 1.4, 2), .02, **VI) for j in range(3)]
    g.box((0, H + .25, -.3), (W + .2, .5, D - .4), .04, **M); [g.box((x, H + .9, -2), (1.8, .9, 1.6), .05, **GR) for x in (-5, 0, 6)]; return g
@job(ao=18, dist=4, ground=True, floor=.45)
def im_gym(): return vitrine('IRON COTONOU', 'SALLE DE SPORT  ·  24 H / 24', '#ff7a1c', '#ffd23c', '#5d6167')
@job(ao=18, dist=4, ground=True, floor=.45)
def im_jeux(): return vitrine('LE JOYSTICK', 'ARCADE  ·  BILLARD  ·  MACHINES', '#c03cff', '#27d6ff', '#40315e')

# ------------------------------------------------------------------ intérieurs
@job(ao=22, dist=2.6, ground=False, floor=.4)
def int_banque():
    W, D, H = 16, 12, 4.4; MA = dict(col='#e6dfd0', rough=.12); g = piece(W, D, H, MA, dict(col='#cdbf9f', rough=.12), dict(col='#efe8da', rough=.8), dict(col='#7a5a38', rough=.45), dict(col='#f4f1ea', rough=.9), plinthe=OR)
    # guichets
    g.box((1.6, .58, -1.6), (9.6, 1.16, .7), .04, col='#5a3a20', rough=.35); g.box((1.6, 1.19, -1.6), (9.8, .06, .95), .02, col='#2c2a2a', rough=.08); [g.box((-2.4 + i * 2, .6, -1.23), (1.6, .8, .03), .02, col='#6e4a2a', rough=.35) for i in range(5)]
    for i in range(5):
        x = -2.4 + i * 2; g.box((x, 2.02, -1.6), (.06, 1.6, .08), .01, **OR); g.box((x + .9, 1.42, -1.75), (.42, .30, .04), .01, **NO); g.box((x + .9, 1.42, -1.775), (.38, .26, .01), 0, col='#8fc7ff', em=9); g.text(str(i + 1), .24, .02, at=(x + 1 if i < 4 else x - .2, 2.95, -1.53), **NEO('#35e08a')) if i < 4 else None
    g.box((1.6, 2.85, -1.6), (9.8, .1, .12), .02, **OR); g.box((1.6, 2.98, -1.62), (9.6, .3, .06), .01, col='#1c2a3a', rough=.4)
    # chambre forte au fond : mur d'acier, porte ronde
    AC = dict(col='#9aa3ab', rough=.28, metal=.9); g.box((-5.2, 1.9, -5.82), (4.6, 3.8, .3), .03, col='#6c747b', rough=.4, metal=.8); [g.cyl((-7.2 + i * 1.0, .2 + j * 3.5, -5.67), (-7.2 + i * 1.0, .2 + j * 3.5, -5.62), .07, n=10, **ALU) for i in range(5) for j in range(2)]
    g.lathe([(0, .01), (0, 1.55), (.12, 1.55), (.14, 1.45), (.30, 1.45), (.34, 1.35), (.34, .01)], 40, 'z', at=(-5.2, 1.85, -5.68), **AC); [g.cyl((-5.2 + 1.25 * math.cos(a), 1.85 + 1.25 * math.sin(a), -5.36), (-5.2 + 1.25 * math.cos(a), 1.85 + 1.25 * math.sin(a), -5.28), .08, n=10, **OR) for a in np.arange(12) * pi / 6]
    g.lathe([(0, .52), (.05, .56), (.05, .46), (0, .50)], 30, 'z', at=(-5.2, 1.85, -5.14), **OR); [g.cyl((-5.2, 1.85, -5.12), (-5.2 + .52 * math.cos(a), 1.85 + .52 * math.sin(a), -5.12), .035, n=7, **OR) for a in np.arange(5) * 2 * pi / 5]; g.cyl((-5.2, 1.85, -5.34), (-5.2, 1.85, -5.05), .12, n=14, **OR); g.box((-3.35, 1.9, -5.55), (.3, .5, .12), .02, **NO); g.box((-3.35, 2.0, -5.48), (.22, .14, .02), 0, **NEO('#ff3a2a')); [g.box((-3.42 + (i % 3) * .07, 1.86 - (i // 3) * .07, -5.48), (.05, .05, .02), 0, col='#d8dadc') for i in range(9)]
    # palettes de billets et lingots devant le coffre
    for i in range(3):
        for j in range(2):
            for k in range(3): g.box((-7.2 + i * .42, .12 + k * .16, -4.6 + j * .26), (.38, .14, .22), .01, col=['#4f7f58', '#5d8f62'][k % 2], rough=.9); g.box((-7.2 + i * .42, .12 + k * .16, -4.6 + j * .26), (.08, .146, .225), 0, col='#e9e2c8')
    [g.box((-3.4 + (i % 4) * .16, .1 + (i // 4) * .1, -4.7), (.13, .08, .34), .015, **OR) for i in range(8)]
    # cordons, banquettes, plantes, horloge, distributeur
    for z in (1.2, 2.6):
        for i in range(4): x = -1.4 + i * 1.9; g.lathe([(0, .17), (.03, .17), (.05, .03), (.92, .025), (.95, .05), (1.0, .01)], 14, 'y', at=(x, 0, z), **OR); g.tube([(x + t * 1.9, .86 - .22 * math.sin(pi * t), z) for t in np.linspace(0, 1, 9)], .022, 6, col='#8a1420', rough=.9) if i < 3 else None
    for x, z in ((-7.3, 1.5), (-7.3, 4)): g.box((x, .28, z), (.8, .34, 1.9), .06, 2, col='#3a4d5e', rough=.9); g.box((x - .33, .66, z), (.18, .7, 1.9), .06, 2, col='#3a4d5e', rough=.9)
    for x, z in ((7.2, 5.2), (-7.3, 5.4), (7.3, -5.3)): g.lathe([(0, .24), (.5, .32), (.52, .28), (.48, .01)], 16, 'y', at=(x, 0, z), col='#e9e4d8', rough=.4); [g.tube([(x, .5, z), (x + .25 * math.cos(a), 1.2, z + .25 * math.sin(a)), (x + .6 * math.cos(a), 1.35, z + .6 * math.sin(a))], [.015, .06, .005], 5, col='#2f6b35', rough=.7) for a in np.arange(9) * .7]
    for i in range(2): z = -.2 + i * 1.6; g.box((7.6, 1.0, z), (.7, 2.0, 1.0), .05, col='#1c3a5e', rough=.35); g.box((7.24, 1.35, z), (.02, .4, .55), 0, **NEO('#7fd0ff')); g.box((7.22, .95, z), (.12, .06, .6), .01, **ALU); g.box((7.24, 1.82, z), (.02, .2, .8), 0, **NEO('#ffd23c'))
    g.text('BANQUE DU GOLFE', .5, .05, bold=.01, at=(1.6, 3.6, -5.94), **OR); g.lathe([(0, .36), (.05, .36), (.05, .01)], 28, 'z', at=(6.6, 3.5, -5.96), col='#f6f2e8'); g.box((6.6, 3.62, -5.89), (.03, .24, .02), 0, **NO); g.box((6.7, 3.5, -5.89), (.2, .03, .02), 0, **NO)
    g.box((4.4, .4, -4.6), (1.8, .8, .8), .04, **BOI); g.box((4.4, 1.0, -4.6), (.5, .34, .05), .01, **NO); rampe(g, [(x, z) for x in (-5, 0, 5) for z in (-3.6, 1, 4)], H); sortie(g, D / 2); return g
def barre(g, x, y, z, L=2.2, disques=(.22, .22, .17)):
    g.cyl((x - L / 2, y, z), (x + L / 2, y, z), .016, n=8, **ALU)
    for s in (1, -1):
        for i, r in enumerate(disques): q = x + s * (L / 2 - .12 - i * .06); g.cyl((q - .022, y, z), (q + .022, y, z), r, n=22, col=['#b3201a', '#1d4fa0', '#1a1b1e'][i % 3], rough=.6)
@job(ao=22, dist=2.4, ground=False, floor=.4)
def int_gym():
    W, D, H = 18, 12, 4.2; g = piece(W, D, H, dict(col='#26282c', rough=.95), dict(col='#2d3035', rough=.95), dict(col='#c9ccce', rough=.85), dict(col='#33373d', rough=.8), dict(col='#1c1e22', rough=.95), plinthe=dict(col='#ff7a1c', rough=.5)); SK = dict(col='#17181b', rough=.55); AC = dict(col='#d8452a', rough=.35, metal=.3)
    # miroirs au fond, enseigne
    [g.box((-6 + i * 3, 1.75, -5.95), (2.9, 2.5, .04), .01, col='#a8bac2', rough=.03, metal=.95) for i in range(5)]; g.text('PAS D’EXCUSES', .62, .05, bold=.02, at=(0, 3.55, -5.94), **NEO('#ff7a1c')); g.box((0, 3.02, -5.93), (15, .05, .05), 0, **NEO('#ffd23c'))
    # 1. développé couché (x -6)
    for x in (-6.6, -3.6): g.box((x, .44, -3.0), (.34, .09, 1.35), .035, 2, **SK); g.box((x, .2, -2.5), (.08, .4, .08), .01, **AC); g.box((x, .2, -3.5), (.08, .4, .08), .01, **AC); [g.box((x + s * .55, .62, -3.72), (.08, 1.24, .1), .01, **AC) for s in (1, -1)]; g.box((x, .06, -3.72), (1.3, .08, .1), .01, **AC); [g.box((x + s * .55, 1.2, -3.64), (.08, .05, .12), .01, **ALU) for s in (1, -1)]; barre(g, x, 1.27, -3.64) if x < -4 else None
    # 2. cage à squat
    x = 0; [g.box((x + a * .62, 1.2, -4.6 + b * .9), (.09, 2.4, .09), .01, **AC) for a in (1, -1) for b in (0, 1)]; [g.box((x, 2.36, -4.6 + b * .9), (1.32, .09, .09), .01, **AC) for b in (0, 1)]; [g.box((x + a * .62, 2.36, -4.15), (.09, .09, .9), .01, **AC) for a in (1, -1)]; [g.box((x + a * .62, 1.42, -3.62), (.07, .06, .12), 0, **ALU) for a in (1, -1)]; g.box((x, .02, -3.0), (2.4, .04, 2.2), .01, col='#6b4a2c', rough=.8)
    # 3. tapis de course (x 4.4 et 6.6)
    for x in (4.4, 6.7): g.box((x, .12, -3.4), (.85, .2, 1.9), .05, **SK); g.box((x, .225, -3.35), (.56, .02, 1.7), 0, col='#0b0c0d', rough=.9); [g.box((x + s * .36, .235, -3.35), (.12, .03, 1.7), .01, **GR) for s in (1, -1)]; [g.tube([(x + s * .40, .2, -4.15), (x + s * .40, 1.15, -4.3), (x + s * .40, 1.12, -3.7)], .03, 6, **ALU) for s in (1, -1)]; g.box((x, 1.28, -4.32), (.85, .36, .08), .03, **SK); g.box((x, 1.30, -4.27), (.5, .24, .01), 0, **NEO('#45c8ff'))
    # 4. sacs de frappe
    for x, z in ((-7.2, 1.0), (-7.2, 3.2)): g.cyl((x, H, z), (x, 2.35, z), .012, n=5, **ALU); g.lathe([(.75, .02), (.78, .20), (1.5, .215), (2.25, .20), (2.32, .02)], 20, 'y', at=(x, 0, z), col='#8d1a18', rough=.45); g.lathe([(1.4, .222), (1.62, .222)], 20, 'y', at=(x, 0, z), col='#f0ece2', rough=.6)
    # 5. haltères : râtelier
    for j in range(3):
        g.box((8.5, .35 + j * .42, 1.6), (.5, .04, 3.2), .01, **GR)
        for i in range(9): [g.cyl((8.30, .45 + j * .42, .2 + i * .35), (8.62, .45 + j * .42, .2 + i * .35), .016, n=6, **ALU)] + [g.cyl((8.46 + s * .08, .45 + j * .42, .2 + i * .35), (8.46 + s * .16, .45 + j * .42, .2 + i * .35), .06 + j * .012, n=8, col=['#1a1b1e', '#b3201a', '#1d4fa0'][j], rough=.6) for s in (1, -1)]
    [g.box((8.5, .62, z), (.5, 1.24, .05), .01, **GR) for z in (0, 3.2)]
    # 6. vélos
    for z in (3.6, 5.0): x = 2.6; g.box((x, .08, z), (1.3, .08, .12), .02, **SK); g.cyl((x - .42, .42, z - .05), (x - .42, .42, z + .05), .30, n=24, **AC); g.tube([(x - .42, .42, z), (x + .1, .35, z), (x + .32, .98, z)], .04, 7, **SK); g.box((x + .34, 1.0, z), (.32, .08, .22), .035, 2, **SK); g.tube([(x - .2, .4, z), (x - .5, 1.12, z)], .035, 7, **SK); g.box((x - .54, 1.18, z), (.08, .06, .5), .02, **SK); g.box((x - .66, 1.30, z), (.04, .2, .3), .01, **NEO('#7dff9a'))
    # accueil, bancs, bouteilles, ballons
    g.box((-4.2, .55, 4.9), (2.4, 1.1, .7), .05, col='#ff7a1c', rough=.45); g.box((-4.2, 1.13, 4.9), (2.6, .06, .9), .02, **NO); [g.cyl((-5 + i * .18, 1.16, 4.9), (-5 + i * .18, 1.4, 4.9), .035, n=8, col=['#2c9ad6', '#e2402b', '#35c06a'][i % 3], rough=.15) for i in range(5)]
    for i, c in enumerate(('#2c7dd6', '#e2402b', '#d9a02b')): g.lathe([(-.32 * math.cos(a), max(.001, .32 * math.sin(a))) for a in np.linspace(0, pi, 11)], 18, 'y', at=(6.2 + i * .75, .33, 5.4), col=c, rough=.5)
    g.box((0, .24, 1.4), (1.6, .1, .4), .03, **BOI); [g.box((s * .65, .1, 1.4), (.08, .2, .36), 0, **FO) for s in (1, -1)]; rampe(g, [(x, z) for x in (-6, 0, 6) for z in (-3, .5, 4)], H, 2.2); sortie(g, D / 2, '#22252a'); return g
@job(ao=0)
def barre_m():
    g = Geo(); barre(g, 0, 0, 0); return g
@job(ao=0)
def haltere_m():
    g = Geo(); g.cyl((-.1, 0, 0), (.1, 0, 0), .018, n=7, **ALU); [g.cyl((s * .09, 0, 0), (s * .19, 0, 0), .075, n=10, col='#b3201a', rough=.6) for s in (1, -1)]; return g
@job(ao=20, dist=2.4, ground=False, floor=.4)
def int_jeux():
    W, D, H = 18, 12, 4.2; g = piece(W, D, H, dict(col='#1d1a3c', rough=.9), dict(col='#281f4d', rough=.9), dict(col='#2b2050', rough=.85), dict(col='#17122e', rough=.6), dict(col='#0d0b18', rough=.95), plinthe=NEO('#c03cff'))
    def borne(x, z, r, c1, c2, nom):
        b = Geo(); b.prof([(-.42, 0), (.40, 0), (.40, .86), (.52, .92), (.52, 1.0), (.18, 1.10), (.02, 1.62), (.30, 1.72), (.30, 1.98), (-.42, 1.98)], .76, .015, col=c1, rough=.4); b.join(Geo().box((0, 0, .012), (.60, .46, .02), .01, **NEO(c2)).box((0, 0, 0), (.68, .54, .02), .01, **NO), rx(-.30), (0, 1.37, .125)); b.box((0, 1.85, .31), (.72, .22, .02), 0, **NEO('#ffe08a')); b.text(nom, .13, .02, bold=.004, at=(0, 1.85, .33), col='#3a0d50'); b.cyl((-.18, 1.02, .38), (-.18, 1.13, .39), .012, n=6, **ALU); b.lathe([(-.03, .001), (0, .032), (.03, .001)], 10, 'y', at=(-.18, 1.15, .39), col='#e2261c', rough=.2); [b.cyl((.05 + i * .09, 1.03, .36 + (i % 2) * .05), (.05 + i * .09, 1.06, .36 + (i % 2) * .05), .025, n=10, **NEO(['#ff4a3a', '#ffd23c', '#35e08a'][i])) for i in range(3)]; b.box((0, .5, .405), (.3, .34, .02), .01, **FO); [b.box((s2 * .39, 1.0, -.05), (.012, 1.6, .5), 0, **NEO(c2)) for s2 in (1, -1)]; g.join(b, ry(r), (x, 0, z))
    C = [('#d6271c', '#ffb23c', 'ZÉM RACER'), ('#1d4fa0', '#4ad0ff', 'ORBITE'), ('#1f8f4a', '#8dff6a', 'PENALTY'), ('#6a1fa0', '#ff5ad0', 'CAÏMAN'), ('#d08a1e', '#ffe45a', 'SAVANE'), ('#1a1b1e', '#ff4a3a', 'TANK 90')]
    for i, c in enumerate(C): borne(-6.6 + i * 1.25, -5.2, 0, *c)
    for i in range(4): borne(-8.4, -2.6 + i * 1.3, pi / 2, *C[(i + 2) % 6])
    # machines à sous à droite
    for i in range(4):
        z = -4.4 + i * 1.15; b = Geo(); b.box((0, .42, 0), (.7, .84, .6), .04, col='#7a1420', rough=.35); b.box((0, 1.25, -.05), (.7, .86, .5), .06, 2, col='#c99a3a', rough=.25, metal=.8); b.box((0, 1.28, .21), (.54, .36, .02), .01, col='#fdf7e6', em=9); [b.box((-.18 + k * .18, 1.28, .225), (.01, .36, .01), 0, **NO) for k in range(1, 3)]; [b.text(t, .20, .01, bold=.01, at=(-.18 + k * .18, 1.27, .226), col=c) for k, (t, c) in enumerate((('7', '#d6271c'), ('7', '#d6271c'), ('7', '#d6271c')))]; b.lathe([(0, .30), (.24, .22), (.30, .01)], 16, 'y', at=(0, 1.68, -.05), **NEO('#ff3a6a')); b.cyl((.40, .95, 0), (.44, 1.35, .05), .015, n=6, **ALU); b.lathe([(-.04, .001), (0, .045), (.04, .001)], 10, 'y', at=(.44, 1.38, .05), col='#e2261c', rough=.2); b.box((0, .86, .26), (.6, .06, .2), .02, **NO); b.cyl((0, .05, .75), (0, .55, .75), .03, n=7, **ALU); b.cyl((0, .55, .75), (0, .63, .75), .19, n=16, col='#7a1230', rough=.9); g.join(b, ry(-pi / 2), (8.55, 0, z))
    # billards
    for x in (-1.6, 3.4):
        z = .9; TA = dict(col='#4a2412', rough=.25); g.box((x, .74, z), (2.7, .16, 1.5), .04, 2, **TA); g.box((x, .83, z), (2.4, .03, 1.2), 0, col='#15703c', rough=.95); [g.box((x + s * 1.2, .38, z + t * .6), (.16, .72, .16), .03, **TA) for s in (1, -1) for t in (1, -1)]; [g.cyl((x + a * 1.19, .835, z + b * .6), (x + a * 1.19, .855, z + b * .6), .06, n=12, col='#08080a') for a in (-1, 0, 1) for b in (-1, 1)]
        for i in range(5):
            for j in range(i + 1): g.lathe([(-.03 * math.cos(a), max(.0005, .03 * math.sin(a))) for a in np.linspace(0, pi, 6)], 9, 'y', at=(x + .4 + i * .053, .876, z - i * .031 + j * .062), col=['#e8b81f', '#1d4fa0', '#c8281f', '#5a2a86', '#e07a1c', '#1f7a4a', '#111214'][(i * 2 + j) % 7], rough=.08)
        g.lathe([(-.03 * math.cos(a), max(.0005, .03 * math.sin(a))) for a in np.linspace(0, pi, 6)], 9, 'y', at=(x - .7, .876, z), col='#fbf8ee', rough=.08); g.cyl((x - 1.5, 1.0, z + .1), (x - .78, .885, z + .01), .012, .006, n=6, col='#c8a05a', rough=.3); g.box((x, 2.55, z), (1.8, .12, .5), .04, col='#1f5a3a', rough=.4); g.box((x, 2.48, z), (1.7, .02, .42), 0, **NEO('#fff0c8')); [g.cyl((x + s * .8, 2.6, z), (x + s * .8, H, z), .008, n=4, **ALU) for s in (1, -1)]
    g.box((-6.4, .55, 4.4), (3.0, 1.1, .7), .05, col='#17122e', rough=.3); g.box((-6.4, 1.13, 4.4), (3.2, .06, .95), .02, col='#c03cff', rough=.2); g.box((-6.4, .9, 4.03), (2.9, .05, .03), 0, **NEO('#27d6ff')); g.text('JETONS', .3, .03, bold=.01, m=ry(pi), at=(-6.4, .55, 4.03), **NEO('#ffd23c'))
    g.text('LE JOYSTICK', .8, .06, bold=.02, at=(-1.5, 3.1, -5.9), **NEO('#ff3cc0')); g.text('LE JOYSTICK', .5, .05, bold=.012, m=ry(-pi / 2), at=(8.92, 2.9, 2.5), **NEO('#27d6ff'))
    for y, c in ((H - .15, '#c03cff'), (2.5, '#27d6ff')): [g.box((0, y, s * 5.94), (17.8, .05, .05), 0, **NEO(c)) for s in ((1, -1) if y > 3 else (1,))]; [g.box((s * 8.94, y, 0), (.05, .05, 11.8), 0, **NEO(c)) for s in (1, -1)]
    sortie(g, D / 2, '#22183c'); return g

# ------------------------------------------------------------------ prison militaire
@job(ao=18, dist=3, ground=True, floor=.45)
def mur_prison():
    g = Geo(); L = 10; g.box((0, 2.6, 0), (L, 5.2, .45), .03, **BET); [g.box((x, 2.7, 0), (.5, 5.4, .75), .04, col='#a39c8f', rough=.9) for x in (-L / 2,)]; g.box((0, 5.28, 0), (L, .16, .65), .03, col='#a39c8f', rough=.9); g.box((0, .4, 0), (L, .8, .55), .02, col='#4a5a3a', rough=.8)
    for x in (-3.3, 0, 3.3): g.cyl((x, 5.3, 0), (x, 6.1, 0), .03, n=5, **GR)
    P = [(-L / 2 + L * i / 72, 5.85 + .28 * math.sin(i / 72 * 2 * pi * 12), .28 * math.cos(i / 72 * 2 * pi * 12)) for i in range(73)]; g.tube(P, .014, 3, col='#b9c0c5', metal=.8, rough=.3); return g
@job(ao=18, dist=3, ground=True, floor=.45)
def mirador():
    g = Geo(); T_ = dict(col='#4a5638', rough=.7); [g.cyl((a * 1.5, 0, b * 1.5), (a * 1.3, 7.2, b * 1.3), .14, n=8, **T_) for a in (1, -1) for b in (1, -1)]
    for y in (1.6, 3.6, 5.6):
        for s in (1, -1): g.cyl((-1.45, y - .8, s * 1.42), (1.4, y + .9, s * 1.38), .05, n=5, **T_); g.cyl((s * 1.42, y - .8, -1.45), (s * 1.38, y + .9, 1.4), .05, n=5, **T_)
    g.box((0, 7.25, 0), (3.6, .16, 3.6), .03, **T_); [g.box((s * 1.72, 7.85, 0), (.1, 1.1, 3.5), .02, **T_) for s in (1, -1)]; [g.box((0, 7.85, s * 1.72), (3.5, 1.1, .1), .02, **T_) for s in (1, -1)]; [g.cyl((a * 1.6, 7.3, b * 1.6), (a * 1.6, 9.8, b * 1.6), .06, n=6, **T_) for a in (1, -1) for b in (1, -1)]
    g.add([(-2.2, 9.75, -2.2), (2.2, 9.75, -2.2), (2.2, 9.75, 2.2), (-2.2, 9.75, 2.2), (0, 10.9, 0)], [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4), (0, 1, 2, 3)], col='#5b4a36', rough=.8); g.lathe([(0, .05), (.05, .28), (.35, .32), (.36, .01)], 16, 'z', at=(1.2, 8.9, 1.7), **FO); g.lathe([(0, .27), (.01, .01)], 16, 'z', at=(1.2, 8.9, 2.07), col='#fff2cc', em=1)
    for i in range(18): g.box((0, .35 + i * .39, -1.62), (.5, .04, .05), 0, **GR)
    return g
@job(ao=22, dist=4, ground=True, floor=.45)
def prison():   # bloc de cellules, façade sur +z
    g = Geo(); W, D, H = 40, 12, 8.4; P = dict(col='#c5bda9', rough=.88); g.box((0, H / 2, 0), (W, H, D), .05, **P); g.box((0, .5, 0), (W + .1, 1.0, D + .1), .02, col='#4a5a3a', rough=.8); g.box((0, H + .3, 0), (W + .5, .6, D + .5), .04, col='#a39c8f', rough=.9)
    for f in range(2):
        for i in range(12):
            x = -18 + i * 3.27; y = 2.0 + f * 3.7
            if f == 0 and 5 <= i <= 6: continue
            for s in (1, -1): g.box((x, y, s * (D / 2 + .01)), (1.5, 1.3, .12), .02, col='#6f6a5e', rough=.8); g.box((x, y, s * (D / 2 + .05)), (1.3, 1.1, .06), 0, col='#101317', rough=.4, em=5); [g.cyl((x - .52 + k * .26, y - .55, s * (D / 2 + .13)), (x - .52 + k * .26, y + .55, s * (D / 2 + .13)), .025, n=5, **FO) for k in range(5)]
    g.box((0, 1.6, D / 2 + .1), (4.4, 3.2, .3), .03, col='#5a6148', rough=.6, metal=.3); [g.box((s * 1.02, 1.5, D / 2 + .28), (1.9, 2.8, .08), .02, col='#3a4230', rough=.5, metal=.5) for s in (1, -1)]; [g.box((s * 1.02, 2.3, D / 2 + .33), (.7, .4, .03), 0, col='#0e1114', em=5) for s in (1, -1)]; g.text('BASE MILITAIRE · PRISON', .95, .1, bold=.015, at=(0, 7.35, D / 2 + .06), col='#3a4230'); g.box((0, 3.55, D / 2 + .7), (5.4, .2, 1.6), .03, **BET); [g.box((x, H + 1.1, 0), (2, 1.2, 2), .05, **GR) for x in (-12, 4)]; g.cyl((14, H + .6, 0), (14, H + 6, 0), .06, n=6, **GR); return g
@job(ao=14, dist=2.5, ground=True, floor=.5)
def portail():   # deux battants fermés, largeur 9
    g = Geo(); T_ = dict(col='#4a5638', rough=.5, metal=.5); [g.box((s * 4.9, 2.9, 0), (.8, 5.8, .9), .05, **BET) for s in (1, -1)]
    for s in (1, -1): g.box((s * 2.25, 2.1, 0), (4.3, 4.0, .12), .02, **T_); [g.box((s * 2.25, y, .1), (4.3, .16, .12), .01, col='#39432b', rough=.5, metal=.5) for y in (.3, 2.1, 3.9)]; [g.box((s * (.3 + k * 1.3), 2.1, .1), (.12, 3.8, .1), .01, col='#39432b', rough=.5, metal=.5) for k in range(4)]
    [g.box((s * 2.25, 1.2, .14), (4.2, .3, .02), 0, col='#e8b81f', rough=.6) for s in (1, -1)]; return g
@job(ao=14, dist=2.5, ground=True, floor=.5)
def tente():
    g = Geo(); T_ = dict(col='#5a6440', rough=.95); W, L = 3, 5; S = [(-W, 0), (-W, 1.5), (0, 3.2), (W, 1.5), (W, 0)]
    for a, b in zip(S[:-1], S[1:]):
        for e, f in ((0, 1), (-.04, -1)): q = [(a[0], a[1] + e, -L), (a[0], a[1] + e, L), (b[0], b[1] + e, L), (b[0], b[1] + e, -L)]; quad(g, *(q[::f]), **T_)
    for z, s in ((-L, -1), (L, 1)): g.add([(-W, 0, z), (-W, 1.5, z), (0, 3.2, z), (W, 1.5, z), (W, 0, z)], [(0, 1, 2, 3, 4)[::-s]], **T_); g.add([(-.9, 0, z + s * .03), (0, 2.6, z + s * .03), (.9, 0, z + s * .03)], [(0, 2, 1)[::s]], col='#1c1f16', rough=1)
    [g.cyl((s * W, 1.5, z), (s * (W + 1.4), 0, z), .015, n=4, col='#d8cfb8') for s in (1, -1) for z in (-4.5, 0, 4.5)]; return g
@job(ao=14, dist=1.5, ground=True, floor=.5)
def musculation():   # coin de la cour : barres, banc, haltères de béton
    g = Geo(); [g.cyl((x, 0, 0), (x, 2.5, 0), .05, n=8, **GR) for x in (-2, 0, 2)]; g.cyl((-2, 2.45, 0), (2, 2.45, 0), .035, n=8, **GR); g.box((0, .45, 2.4), (.4, .1, 1.5), .02, **BOI); [g.box((0, .2, 2.4 + s * .6), (.34, .4, .1), 0, **BET) for s in (1, -1)]; g.cyl((1.5, .24, 2.2), (3.0, .24, 2.2), .02, n=6, **GR); [g.cyl((x - .06, .24, 2.2), (x + .06, .24, 2.2), .24, n=14, **BET) for x in (1.6, 2.9)]; g.box((-3.2, .4, 2.6), (1.8, .08, .8), .02, **BOI); [g.box((-3.2 + s * .7, .2, 2.6), (.1, .4, .6), 0, **BET) for s in (1, -1)]; return g

# ------------------------------------------------------------------ marché Dantokpa
@job(ao=26, dist=6, ground=True, floor=.45)
def halle():   # grand bâtiment de béton à étages et arcades
    g = Geo(); W, D = 56, 26; P = dict(col='#cfc4ab', rough=.9); J = dict(col='#d9a441', rough=.8)
    for f in range(3):
        y = f * 4.2; g.box((0, y + .15, 0), (W, .3, D), .03, **P)
        if f < 2:
            for i in range(12):
                x = -W / 2 + .5 + i * (W - 1) / 11
                for s in (1, -1): g.box((x, y + 2.1, s * (D / 2 - .4)), (.6, 4.2, .6), .04, **P)
                for z in (-4.5, 4.5): g.box((x, y + 2.1, z), (.5, 4.2, .5), .03, **P)
            for s in (1, -1): g.box((0, y + 4.55, s * (D / 2 - .2)), (W + .4, .9, .3), .03, **(J if f == 0 else P)); g.box((s * (W / 2 - .2), y + 4.55, 0), (.3, .9, D), .03, **(J if f == 0 else P))
            if f: [g.box((0, y + .8, s * (D / 2 - .15)), (W, 1.0, .16), .02, **P) for s in (1, -1)]; [g.box((-W / 2 + 2 + i * 2, y + .85, s * (D / 2 - .06)), (1.1, .5, .05), 0, col='#8f8672', rough=.9) for i in range(27) for s in (1, -1)]
            # boutiques de tissus et bassines dans les travées
            for i in range(11):
                x = -W / 2 + 3 + i * (W - 1) / 11
                for s in (1, -1):
                    z = s * (D / 2 - 5.2); g.box((x, y + 1.5, z), (4.2, 2.4, .2), .02, col='#6f5a40', rough=.9)
                    for k in range(6): g.box((x - 1.6 + k * .64, y + 1.6, z + s * .2), (.52, 1.9, .10), .03, col=['#d23b2c', '#2c6fa5', '#e0a030', '#2f8f4a', '#c95a8a', '#6a3a9a', '#e8dcc0', '#17807a'][(i * 3 + k + f) % 8], rough=.95)
                    g.box((x, y + .75, z + s * 1.3), (3.8, .1, .9), .02, **BOI); [g.lathe([(0, .02), (.02, .20), (.12, .28), (.13, .26)], 10, 'y', at=(x - 1.4 + k * .7, y + .80, z + s * 1.3), col=['#e2402b', '#f2b632', '#3d9a4b', '#e07a1c', '#f0e6c8'][(i + k) % 5], rough=.8) for k in range(5)]
    g.box((0, 9.05, 0), (W + 1.2, .3, D + 1.2), .05, **P); g.box((0, 9.5, D / 2 + .45), (30, 1.7, .25), .05, col='#1f5a3a', rough=.6); g.text('MARCHÉ DANTOKPA', 1.35, .14, bold=.03, at=(0, 9.5, D / 2 + .62), col='#ffe9a8', rough=.6, em=10); g.text('MARCHÉ DANTOKPA', 1.35, .14, bold=.03, m=ry(pi), at=(0, 9.5, -D / 2 - .62), col='#ffe9a8', em=10); g.box((0, 9.5, -D / 2 - .45), (30, 1.7, .25), .05, col='#1f5a3a', rough=.6)
    # escalier et réservoirs
    for s in (1, -1): [g.box((s * (W / 2 + 1.0), .11 + i * .21, -6 + i * .42), (1.8, .22, .44), 0, **P) for i in range(20)]; g.box((s * (W / 2 + 1.9), 2.6, -1.8), (.12, .9, 9.6), .02, **P)
    [g.cyl((x, 9.2, 0), (x, 11, 0), 1.0, n=18, col='#17181a', rough=.6) for x in (-20, -17, 16)]; return g
def parasol(g, x, z, c, h=2.5, r=1.6):
    g.cyl((x, 0, z), (x, h, z), .03, n=6, col='#cfc6b4', rough=.6); n = 8
    for i in range(n): a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; k = dict(col=c if i % 2 else '#f4eddc', rough=.95); A = (x + r * math.cos(a), h - .45, z + r * math.sin(a)); B = (x + r * math.cos(b), h - .45, z + r * math.sin(b)); T_ = (x, h + .05, z); g.add([A, B, T_], [(0, 2, 1)], **k); g.add([A, B, T_], [(0, 1, 2)], **k); g.add([A, B, (B[0], B[1] - .2, B[2]), (A[0], A[1] - .2, A[2])], [(0, 1, 2, 3), (3, 2, 1, 0)], **k)
def pile(g, x, y, z, c, n=2, r=.115):
    for l in range(n):
        for i in range(n - l):
            for j in range(n - l): q = r * 1.9; g.lathe([(-r, .001), (-r * .5, r * .85), (r * .5, r * .85), (r, .001)], 5, 'y', at=(x + (i - (n - l - 1) / 2) * q, y + r + l * r * 1.5, z + (j - (n - l - 1) / 2) * q), col=c, rough=.55)
@job(ao=14, dist=1.8, ground=True, floor=.45)
def etal_fruits():
    g = Geo(); g.box((0, .72, 0), (2.4, .08, 1.3), .02, **BOI); [g.box((a * 1.1, .36, b * .55), (.08, .72, .08), 0, **BOI) for a in (1, -1) for b in (1, -1)]; [pile(g, -.9 + i * .6, .76, z, c) for z, C in ((.3, ('#e2402b', '#f2912a', '#7fae2a', '#e2402b')), (-.32, ('#f2c22e', '#c8301f', '#f2912a', '#5c9a34'))) for i, c in enumerate(C)]; [g.join(Geo().loft([(-.22, 0, .02, .02, 1), (-.1, .0, .11, .11, 1), (.1, 0, .11, .11, 1), (.22, 0, .02, .02, 1)], 8, col='#c9a227', rough=.7), rz(.3 * i), (-1.5 + i * .1, .12, .5 + i * .3)) for i in range(3)]; parasol(g, 0, -.1, '#d23b2c', 2.6, 1.7); g.lathe([(0, .2), (.3, .38), (.32, .35), (.05, .18)], 12, 'y', at=(1.6, 0, .4), col='#2f7fc0', rough=.4); pile(g, 1.6, .24, .4, '#e07a1c', 2, .13); return g
@job(ao=14, dist=1.8, ground=True, floor=.45)
def etal_poisson():
    g = Geo(); g.box((0, .68, 0), (2.2, .1, 1.2), .02, col='#bfc7cb', rough=.35, metal=.4); [g.box((a, .34, b * .5), (.08, .68, .08), 0, **GR) for a in (1, -1) for b in (1, -1)]
    for i in range(10):
        for j in range(3): f = Geo().loft([(-.17, 0, .004, .03, 1), (-.08, 0, .03, .05, 1), (.06, 0, .035, .055, 1), (.17, 0, .008, .012, 1)], 7, col=['#9fb2bd', '#c0785a', '#8a97a0'][j], rough=.2, metal=.4); g.join(f, rz(pi / 2) @ rx(0), (-.95 + i * .21, .77, -.38 + j * .38))
    parasol(g, 0, 0, '#2c6fa5', 2.5, 1.6); g.lathe([(0, .3), (.4, .42), (.42, .4), (.1, .28)], 14, 'y', at=(-1.5, 0, .3), col='#d8dadb', rough=.3, metal=.5); return g
@job(ao=14, dist=1.8, ground=True, floor=.45)
def etal_epices():
    g = Geo(); g.box((0, .5, 0), (2.6, .08, 1.5), .02, **BOI); [g.box((a * 1.2, .25, b * .6), (.08, .5, .08), 0, **BOI) for a in (1, -1) for b in (1, -1)]
    for i in range(5):
        for j in range(3): x, z = -1.0 + i * .5, -.48 + j * .48; g.lathe([(0, .14), (.12, .2), (.13, .18)], 10, 'y', at=(x, .54, z), col='#a9793f', rough=.95); g.lathe([(.10, .18), (.30, .01)], 10, 'y', at=(x, .54, z), col=['#c8301f', '#d99a1c', '#6b3a18', '#e8d9b0', '#4f7a2c', '#a8451c', '#2a1c14'][(i * 2 + j * 3) % 7], rough=1)
    parasol(g, 0, 0, '#e0a030', 2.4, 1.7); [g.box((1.7, .3 + k * .28, -.3), (.6, .28, .45), .08, 2, col='#d8cba8', rough=1) for k in range(3)]; return g

# ------------------------------------------------------------------ mer
def ellips(z0, z1, R, n=18, e=2.4): return [(z, max(.01, R * (1 - abs(2 * (z - z0) / (z1 - z0) - 1) ** e) ** (1 / e))) for z in (z0 + (z1 - z0) * (1 - math.cos(pi * i / n)) / 2 for i in range(n + 1))]
MSUB = dict(sub=1, boat=1, w=1.35, h=3.0, len=[-6.2, 5.8], seat=[0, -.86, 2.62], pose='volant', helice=[0, .0, -5.75], axles=[3, -3], oeil=[0, .30, 2.5], phares=[[.62, 1.72, 2.7], [-.62, 1.72, 2.7], [1.28, -.92, 3.75], [-1.28, -.92, 3.75]])
ZB, YB, RB = 3.05, .06, 1.42      # bulle de verre : centre et rayon
@job(ao=20, dist=1.2, ground=False, floor=.4, meta=MSUB)
def sousmarin():
    """Sous-marin d'exploration : grande bulle de verre à l'avant, cabine complète, bras, projecteurs, ballasts."""
    g = Geo(); C = dict(col='#ffffff', rough=.24, metal=.12, tint=1); B = dict(col='#14181d', rough=.5, metal=.3); T = dict(col='#b9c0c5', rough=.25, metal=.85); L_ = dict(col='#b8a888', rough=.05, em=9); RG = dict(col='#c81f26', rough=.3); NR = dict(col='#1b1f24', rough=.75)
    # coque
    g.loft([(z, 0, r, r * .98, 1) for z, r in ((-5.6, .30), (-5.3, .46), (-4.6, .72), (-3.6, .98), (-2.4, 1.18), (-1.0, 1.28), (.6, 1.31), (1.5, 1.29), (1.95, 1.22))], 36, pick=lambda z, a: dict(B) if 212 < a < 328 else (RG if -4.45 < z < -3.7 else C))
    for z in (-2.9, -.4, 1.2): r = np.interp(z, [-3.6, -2.4, -1, .6, 1.5], [.98, 1.18, 1.28, 1.31, 1.29]); g.lathe([(-.03, r + .004), (-.02, r + .022), (.02, r + .022), (.03, r + .004)], 40, 'z', at=(0, 0, z), col='#dfe2e2', rough=.3, metal=.3)
    # collier de la bulle, boulonné
    rc = math.sqrt(RB ** 2 - (ZB - 1.98) ** 2); g.lathe([(1.80, rc + .02), (1.84, rc + .16), (2.02, rc + .19), (2.12, rc + .12), (2.12, rc - .03), (1.90, rc - .06)], 44, 'z', at=(0, YB, 0), **T); [g.cyl((math.cos(a) * (rc + .13), YB + math.sin(a) * (rc + .13), 2.0), (math.cos(a) * (rc + .13), YB + math.sin(a) * (rc + .13), 2.12), .028, n=6, **B) for a in np.arange(24) / 24 * 2 * pi]
    # cabine : cloison du fond, plancher, sièges, tableau de bord
    g.lathe([(1.93, .001), (1.94, rc - .05)], 40, 'z', at=(0, YB, 0), **NR); g.box((0, .12, 1.98), (.72, 1.15, .06), .06, 2, col='#3a4148', rough=.5, metal=.4); g.cyl((.22, .1, 2.0), (.22, .1, 2.07), .09, .07, n=16, **T)
    for s in (1, -1):
        g.box((s * .66, .18, 2.0), (.42, .62, .08), .02, col='#2a3037', rough=.5)
        for i in range(4):
            for j in range(5): g.box((s * (.54 + i * .08), -.05 + j * .115, 2.045), (.045, .05, .015), 0, col=['#0c7a48', '#a03008', '#0a5a9a', '#8a7408'][(i * 3 + j * 5 + (s > 0)) % 4] if (i + j * 2) % 3 else '#5c646b', rough=.4, em=9 if (i + j * 2) % 3 else 0)
        g.box((s * .30, .72, 2.02), (.36, .09, .07), .02, **L_)
    y0 = -.92; ry_ = math.sqrt(RB ** 2 - (y0 - YB) ** 2) - .04; g.lathe([(y0 - .05, .001), (y0 - .05, ry_), (y0, ry_), (y0, .001)], 40, 'y', at=(0, 0, ZB), **NR); [g.box((x, y0 + .006, ZB), (.03, .012, ry_ * 1.7 * math.sqrt(max(0, 1 - (x / ry_) ** 2))), 0, col='#4a5259', rough=.4, metal=.6) for x in (-.6, -.3, .3, .6)]
    for x, z in ((0, 2.62), (.68, 2.55), (-.68, 2.55)):
        k = 1 if x == 0 else .86; g.box((x, y0 + .30, z - .05), (.50 * k, .13, .50 * k), .05, 3, col='#7a3a18', rough=.6); g.box((x, y0 + .66 * k + .02, z - .30), (.48 * k, .66 * k, .12), .05, 3, m=None, col='#7a3a18', rough=.6); g.box((x, y0 + 1.06 * k, z - .33), (.28 * k, .16, .10), .04, 3, col='#8a4520', rough=.6); g.cyl((x, y0, z - .05), (x, y0 + .25, z - .05), .06, n=10, **T)
    g.loft([(3.62, -.62, .54, .16, .45), (3.78, -.56, .56, .20, .45), (3.96, -.62, .46, .16, .45)], 20, **NR); g.cyl((0, y0, 3.8), (0, -.6, 3.8), .09, n=12, **T)
    for x, w, c in ((-.33, .27, '#05302c'), (0, .33, '#052844'), (.33, .27, '#05302c')):   # écrans : sonar, profondeur, cap
        m = rx(.62); o = np.array([x, -.375, 3.70]); g.box((0, 0, 0), (w + .03, .23, .03), .01, m=m, at=o, **B) if False else g.join(Geo().box((0, 0, 0), (w + .03, .23, .03), .01, **B).box((0, 0, -.018), (w, .20, .004), 0, col=c, rough=.2, em=9), m=m, at=o)
        e = Geo(); [e.box((0, -.07 + .035 * i, -.022), (w * (.8 - .13 * ((i * 3) % 4)), .008, .003), 0, col='#127065', em=9) for i in range(5)]; g.join(e, m=m, at=o)
    for s in (1, -1): g.cyl((s * .20, -.50, 3.50), (s * .22, -.36, 3.42), .016, n=8, **T); g.lathe([(-.035, .005), (0, .032), (.035, .005)], 12, 'y', at=(s * .22, -.34, 3.415), **B)
    # membrures de la bulle : anneau équatorial fin et panneau d'accès
    g.lathe([(-.02, .30), (.0, .34), (.04, .34), (.05, .28), (.05, .001)], 28, 'y', at=(0, YB + RB - .03, ZB), **T); [g.cyl((math.cos(a) * .26, YB + RB, ZB + math.sin(a) * .26), (math.cos(a) * .26, YB + RB + .045, ZB + math.sin(a) * .26), .02, n=6, **B) for a in np.arange(8) / 8 * 2 * pi]
    # kiosque bas, dérives, propulseur
    g.loft([(z, 1.32, w, h, 1) for z, w, h in ((-2.3, .03, .05), (-1.9, .34, .36), (-.9, .50, .50), (.2, .50, .52), (1.0, .34, .40), (1.35, .05, .08))], 24, **C); g.cyl((0, 1.7, -.6), (0, 2.75, -.6), .035, n=8, **T); g.lathe([(2.72, .01), (2.74, .09), (2.86, .09), (2.90, .01)], 14, 'y', at=(0, 0, -.6), col='#a01808', em=9); g.cyl((.18, 1.7, -.95), (.18, 2.35, -.95), .02, n=6, **T); g.box((0, 2.42, -.6), (.5, .06, .10), .02, **T)
    for s in (1, -1): g.text('MAMI WATA', .36, .02, bold=.012, m=ry(s * pi / 2), at=(s * 1.285, .30, -.25), col='#14181d', rough=.4); g.box((s * 1.19, .38, -2.02), (.03, .30, .16), 0, col='#0a7a40', rough=.5); g.box((s * 1.22, .455, -1.76), (.03, .15, .36), 0, col='#e8c012', rough=.5); g.box((s * 1.22, .305, -1.76), (.03, .15, .36), 0, col='#c8141c', rough=.5)
    [g.prof([(-3.9, .55), (-4.9, 1.75), (-5.45, 1.75), (-5.35, .2)] if s > 0 else [(-4.1, -.6), (-4.9, -1.35), (-5.4, -1.35), (-5.35, -.2)], .09, .03, **C) for s in (1, -1)]
    for s in (1, -1): g.join(Geo().prof([(-4.0, .55), (-4.8, 1.75), (-5.35, 1.75), (-5.3, .25)], .08, .03, **C), m=rz(-s * pi / 2)); g.join(Geo().prof([(-4.86, 1.50), (-4.8, 1.75), (-5.35, 1.75), (-5.34, 1.50)], .09, .03, **RG), m=rz(-s * pi / 2))
    g.lathe([(0, .66), (.08, .78), (.55, .80), (.62, .70), (.55, .71), (.1, .70), (0, .66)], 32, 'z', at=(0, 0, -5.98), **B); [g.box((.55 * math.cos(a), .55 * math.sin(a), -5.62), (.40 if i % 2 == 0 else .05, .05 if i % 2 == 0 else .40, .12), .01, **B) for i, a in enumerate((0, pi / 2, pi, 3 * pi / 2))]
    # ballasts, patins, propulseurs latéraux, bras, projecteurs
    for s in (1, -1):
        X = s * 1.22; g.loft([(z, -1.02, r, r * .92, 1, X) for z, r in ((-3.9, .02), (-3.75, .20), (-3.2, .34), (-1.5, .38), (1.6, .38), (3.0, .33), (3.62, .20), (3.78, .02))], 22, pick=lambda z, a: C if 20 < a < 160 else dict(B)); [g.cyl((X, -.85, z), (s * .85, -.45, z), .07, n=10, **B) for z in (-2.6, -.2, 1.9)]; g.tube([(X, -1.42, -3.2), (X, -1.50, -2.8), (X, -1.50, 2.8), (X, -1.38, 3.35)], .045, 8, **T); [g.cyl((X, -1.48, z), (X, -1.25, z), .04, n=8, **T) for z in (-2.4, 0, 2.4)]
        g.lathe([(0, .19), (.05, .26), (.34, .26), (.38, .20), (.33, .215), (.05, .215), (0, .19)], 22, 'z', at=(s * 1.52, .0, -3.35), **B); g.cyl((s * .9, .0, -3.17), (s * 1.52, .0, -3.17), .05, n=8, **T); [g.box((s * 1.52 + math.cos(a) * .11, math.sin(a) * .11, -3.17), (.05 + .15 * abs(math.cos(a)), .05 + .15 * abs(math.sin(a)), .02), .005, **T) for a in (0, pi / 2, pi, 3 * pi / 2)]
        # bras articulé
        A = [(s * .98, -1.02, 3.55), (s * 1.02, -.92, 4.15), (s * .82, -1.18, 4.75), (s * .66, -1.12, 5.15)]; [g.cyl(a, b, .055 - .008 * i, .05 - .008 * i, n=10, **T) for i, (a, b) in enumerate(zip(A, A[1:]))]; [g.lathe([(-.07, .02), (-.05, .085), (.05, .085), (.07, .02)], 14, 'x', at=q, **B) for q in A[:3]]; [g.tube([A[3], (A[3][0] + o * .07, A[3][1], 5.25), (A[3][0] + o * .02, A[3][1], 5.40)], [.022, .020, .008], 6, **B) for o in (1, -1)]
        g.lathe([(0, .10), (.05, .16), (.20, .17), (.21, .15), (.16, .13), (.16, .001)], 18, 'z', at=(s * 1.28, -.68, 3.55), **B); g.lathe([(0, .125), (.01, .001)], 18, 'z', at=(s * 1.28, -.68, 3.72), **L_)
    g.tube([(-.95, 1.05, 1.95), (-.80, 1.60, 2.45), (0, 1.80, 2.60), (.80, 1.60, 2.45), (.95, 1.05, 1.95)], .045, 8, **T)
    for x in (-.70, -.35, 0, .35, .70): y = 1.80 - .26 * (x / .75) ** 2; g.lathe([(0, .06), (.04, .105), (.15, .11), (.16, .095), (.12, .085), (.12, .001)], 16, 'z', at=(x, y + .10, 2.55), **B); g.lathe([(0, .082), (.008, .001)], 16, 'z', at=(x, y + .10, 2.675), **L_)
    return g
@job(ao=0)
def sousmarin_vitre():
    g = Geo(); g.lathe([(math.cos(t) * -RB, math.sin(t) * RB) for t in np.linspace(math.acos((ZB - 2.02) / RB), pi - .002, 26)], 44, 'z', at=(0, YB, ZB), col='#bfe6ee', rough=.03, metal=.1); return g
@job(ao=0)
def sousmarin_helice():
    g = Geo(); g.lathe([(-.18, .01), (-.12, .1), (.14, .13), (.16, .01)], 14, 'z', **OR)
    for i in range(5): b = Geo().loft([(0, 0, .04, .02, 1), (.2, .02, .16, .018, 1), (.45, .04, .2, .014, 1), (.60, .05, .05, .01, 1)], 8, **OR); g.join(b, rz(i * 2 * pi / 5) @ ry(.0) @ rx(-pi / 2) @ rz(.55))
    return g
@job(ao=10, dist=.8, ground=True, floor=.55)
def gorgone():
    g = Geo(); C = dict(col='#ffffff', rough=.9, tint=1)
    def br(p, a, L, r, n):
        q = (p[0] + L * math.sin(a), p[1] + L * math.cos(a), p[2] + (rnd.random() - .5) * .04); g.cyl(p, q, r, r * .75, n=4, caps=False, **C)
        if n: br(q, a - .28 - rnd.random() * .2, L * .84, r * .75, n - 1); br(q, a + .28 + rnd.random() * .2, L * .84, r * .75, n - 1)
    br((0, 0, 0), 0, .28, .035, 6); return g
@job(ao=12, dist=.6, ground=True, floor=.5)
def eponge():
    g = Geo(); C = dict(col='#ffffff', rough=.95, tint=1); [g.join(Geo().lathe([(0, .12 * k), (.3 * k, .2 * k), (.8 * k, .26 * k), (.82 * k, .2 * k), (.4 * k, .13 * k), (.35 * k, .01)], 12, 'y', **C), rz(a) @ rx(b), (x, 0, z)) for k, a, b, x, z in ((1, .1, 0, 0, 0), (.7, -.3, .2, .35, .1), (.8, .3, -.2, -.35, .05), (.5, 0, .4, .1, .35))]; return g
@job(ao=0)
def raie():
    g = Geo(); H_ = dict(col='#28323c', rough=.4); B = dict(col='#e6e4da', rough=.5); n = 14; R = []
    for i in range(n + 1): x = -1 + 2 * i / n; c = 1 - abs(x) ** 1.6; R.append([(x * 1.5, .16 * c + .0, .52 * c - .35 * abs(x)), (x * 1.5, .11 * c + .05 * abs(x), 0 - .30 * abs(x)), (x * 1.5, 0, -.62 * c - .32 * abs(x)), (x * 1.5, -.08 * c, 0 - .30 * abs(x))])
    for a, b in zip(R[:-1], R[1:]):
        for j, k in ((0, H_), (1, H_), (2, B), (3, B)): j2 = (j + 1) % 4; quad(g, a[j], b[j], b[j2], a[j2], **k)
    g.tube([(0, .02, -.55), (0, .03, -1.4), (0, .0, -2.2)], [.04, .02, .006], 5, **H_); [g.tube([(s * .16, 0, .5), (s * .2, -.03, .72), (s * .14, -.02, .86)], [.05, .035, .012], 5, **H_) for s in (1, -1)]; return g
@job(ao=0)
def meduse():
    g = Geo(); C = dict(col='#ffffff', rough=.2, tint=1, em=0); g.lathe([(.22, .001), (.20, .12), (.12, .24), (0, .30), (-.03, .28), (.03, .2), (.08, .001)], 18, 'y', **C); [g.tube([(.2 * math.cos(a), 0, .2 * math.sin(a)), (.24 * math.cos(a + .2), -.3, .24 * math.sin(a + .2)), (.16 * math.cos(a), -.65, .16 * math.sin(a)), (.2 * math.cos(a - .2), -1.0, .2 * math.sin(a - .2))], [.012, .010, .008, .003], 4, **C) for a in np.arange(9) * .698]; return g

# ------------------------------------------------------------------ espace
@job(ao=20, dist=2, ground=True, floor=.45)
def module():
    g = Geo(); O_ = dict(col='#d9a23a', rough=.3, metal=.85); S_ = dict(col='#d5d8da', rough=.35, metal=.6); oc = [(math.cos(a) * r, math.sin(a) * r) for r in (2.1,) for a in np.arange(8) * pi / 4 + pi / 8]
    def pr(P, y0, y1, k, kk=1): n = len(P); g.add([(x, y0, z) for x, z in P] + [(x * kk, y1, z * kk) for x, z in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], **k)
    pr(oc, 1.5, 3.0, O_); pr([(x * .8, z * .8) for x, z in oc], 3.0, 3.25, FO); pr([(x * .78, z * .78) for x, z in oc], 3.25, 4.9, S_, .86); pr([(x * .5, z * .5) for x, z in oc], 4.9, 5.4, S_, .7)
    for i in range(4):
        a = i * pi / 2 + pi / 4; c, s = math.cos(a), math.sin(a); g.cyl((c * 1.9, 2.7, s * 1.9), (c * 3.5, .2, s * 3.5), .09, n=8, **O_); g.cyl((c * 1.9, 1.6, s * 1.9), (c * 3.2, .7, s * 3.2), .05, n=6, **O_); [g.cyl((c * 1.7 - s * q, 2.7, s * 1.7 + c * q), (c * 3.0, 1.0, s * 3.0), .05, n=6, **O_) for q in (.7, -.7)]; g.lathe([(0, .5), (.06, .52), (.16, .1)], 18, 'y', at=(c * 3.5, .02, s * 3.5), **O_)
    g.lathe([(.55, .75), (1.5, .35), (1.5, .30), (.6, .70)], 20, 'y', **FO); [g.box((0, .35 + i * .3, 2.25 + (8 - i) * .07), (.5, .05, .07), 0, **S_) for i in range(9)]; [g.cyl((q * .26, .25, 2.85), (q * .26, 3.0, 2.15), .025, n=5, **S_) for q in (1, -1)]
    g.box((0, 3.9, 1.52), (.9, 1.0, .1), .03, **FO); [g.add([(q * .35, 4.25, 1.46), (q * 1.0, 4.35, 1.25), (q * .55, 4.75, 1.3)], [(0, 1, 2)[::q]], col='#0d1a22', rough=.04, metal=.4) for q in (1, -1)]; g.lathe([(0, .05), (.1, .4), (.3, .6)], 18, 'y', at=(1.0, 5.4, -.4), **S_); g.cyl((-.8, 5.2, 0), (-.8, 6.6, 0), .02, n=5, **S_)
    [g.box((q * 1.75, 4.1, 0), (.4, .4, .4), .04, **FO) for q in (1, -1)]; g.text('SPACE B', .42, .02, bold=.012, at=(0, 2.35, 1.97), col='#17834a', rough=.5); g.box((.0, 1.9, 1.97), (.9, .3, .03), 0, col='#17834a'); g.box((.17, 1.975, 1.99), (.6, .15, .02), 0, col='#f2c417'); g.box((.17, 1.825, 1.99), (.6, .15, .02), 0, col='#c9202b'); return g
@job(ao=0)
def drapeau():
    g = Geo(); g.cyl((0, 0, 0), (0, 2.6, 0), .022, n=7, **ALU); n = 8; f = lambda u, v: (u * 1.35, 1.7 + v * .85, .07 * math.sin(u * 7) * u)
    for i in range(n):
        for j in range(4): u0, u1, v0, v1 = i / n, (i + 1) / n, j / 4, (j + 1) / 4; k = dict(col='#17834a' if u1 <= .3751 else '#f2c417' if j >= 2 else '#c9202b', rough=.9); q = [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]; quad(g, *q, **k); quad(g, *q[::-1], **k)
    return g
@job(ao=0)
def d_casque():   # centré entre les yeux
    g = Geo(); B = dict(col='#eef0f2', rough=.35); g.lathe([(-.17 * math.cos(a) * 1.05, max(.001, .17 * math.sin(a))) for a in np.linspace(0, pi, 15)], 24, 'y', at=(0, .01, -.09), **B); g.loft([(-.02, 0, .125, .105, .8), (.045, 0, .118, .095, .85), (.082, 0, .08, .062, .9), (.092, 0, .03, .02, 1)], 24, at=None, col='#d8952a', rough=.04, metal=.95); g.lathe([(-.215, .12), (-.19, .145), (-.16, .13)], 24, 'y', at=(0, .01, -.09), **GR); [g.box((s * .172, 0, -.09), (.03, .09, .09), .012, **FO) for s in (1, -1)]; return g
@job(ao=0)
def d_sacdos():   # centré sur le torse
    g = Geo(); B = dict(col='#eceff1', rough=.5); g.box((0, .06, -.24), (.40, .56, .20), .04, 2, **B); g.box((0, .37, -.23), (.34, .1, .16), .03, **GR); g.box((0, .10, -.345), (.28, .3, .02), .01, col='#cfd4d8', rough=.5); g.box((-.06, .16, -.358), (.08, .1, .01), 0, col='#17834a'); g.box((.03, .185, -.358), (.10, .05, .01), 0, col='#f2c417'); g.box((.03, .135, -.358), (.10, .05, .01), 0, col='#c9202b'); [g.box((s * .12, .06, .115), (.05, .30, .03), .01, **GR) for s in (1, -1)]; g.box((0, .0, .14), (.20, .13, .06), .015, **FO); [g.box((-.05 + i * .05, .01, .175), (.025, .025, .01), 0, **NEO(c)) for i, c in enumerate(('#ff3a2a', '#35e08a', '#45c8ff'))]; return g

# ------------------------------------------------------------------ rue
@job(ao=10, dist=2, ground=True, floor=.5)
def grand_panneau():   # écran de 12 x 6,2 m, bas à 5 m
    g = Geo(); [g.cyl((s * 3.6, 0, -.5), (s * 3.6, 11.2, -.5), .24, .2, n=12, **GR) for s in (1, -1)]; g.box((0, 8.1, -.15), (12.5, 6.7, .3), .05, **FO); g.box((0, 4.72, .5), (12.5, .08, 1.0), .02, **GR); [g.cyl((-5 + i * 2.5, 4.72, .9), (-5 + i * 2.5, 5.15, 1.5), .03, n=5, **GR) for i in range(5)]; [g.box((-5 + i * 2.5, 5.15, 1.5), (.7, .14, .2), .03, col='#fff2cc', em=6) for i in range(5)]; [g.cyl((-3.6, y, -.5), (3.6, y + 2, -.5), .06, n=5, **GR) for y in (1, 3)]; return g
@job(ao=10, dist=2, ground=True, floor=.5)
def arche_course():   # portique de départ, 17 m de large
    g = Geo(); [g.treillis((s * 8.6, 0, 0), (s * 8.6, 6.4, 0), .7, .7, 9, .05, .025, **GR) for s in (1, -1)]; g.box((0, 6.9, 0), (18, 1.5, .5), .04, **FO)
    for i in range(36):
        for j in range(2): g.box((-8.75 + i * .5, 6.4 - j * .0 + (.0 if j else .25) - .12, .27), (.5, .25, .02), 0, col='#f4f4f0' if (i + j) % 2 else '#111', rough=.6)
    for s in (1, -1): g.text('GRAND PRIX DE COTONOU', .8, .06, bold=.015, m=None if s > 0 else ry(pi), at=(0, 7.15, s * .3), **NEO('#ffd23c'))
    [g.box((s * 8.6, .2, 0), (1.4, .4, 1.4), .05, **BET) for s in (1, -1)]; return g

for f, k in JOBS:
    if ONLY and f.__name__ not in ONLY: continue
    pk.mesh(f.__name__, f(), **k)
pk.save(OUT + ('/extra' if not ONLY else '/extra_' + ONLY[0]))
