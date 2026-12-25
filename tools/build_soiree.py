"""Salle de soirée de l'Egidio Club : plafond à caissons et néons, scène, bar, coin cuisine, tables et canapés.
Mètres ; entrée en z = +6, scène vers -z, bar à gauche (-x), cuisine à droite (+x). La lumière des lampes est cuite dans les couleurs.
Le plan (tables, places assises, lampes, lueurs, collisions) part avec le modèle : js/club.js le lit. Usage : python tools/build_soiree.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_sofitel import *
import build_savalou, gbt
HX, Z0, Z1, HP, HC = 11., -17.5, 6., 4.55, 4.95     # demi-largeur, fond, entrée, plafond, fond des caissons
OR, ROU, BLE = '#8d742b', '#8a1622', '#14298c'
nr = dict(col='#0d0e11', rough=.45, metal=.35); inox = dict(col='#b9bfc4', rough=.28, metal=.85); taupe = dict(col='#b9a48e', rough=.55, em=BOIS); dore = dict(col='#c99a3a', rough=.25, metal=.9)
neo = lambda c: dict(col=c, rough=.4, em=9); VERT_N, BLEU_N, ROSE_N, CHAUD = '#06b52c', '#1c3fe0', '#e01458', '#ffe2ab'
def B(g, x0, x1, y0, y1, z0, z1, bev=0, seg=1, **k): g.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), bev, seg, **k)
LAMPES, HALOS, SPOTS, BOX = [], [], [], []           # lumières cuites, lueurs, ampoules étoilées, collisions
def lampe(x, y, z, c, k, r=1.): LAMPES.append((x, y, z, *[v * k for v in c], r))
VE, BL, RO, CH, RS = (.10, 1., .28), (.12, .30, 1.), (1., .06, .08), (1., .80, .56), (1., .16, .55)
def halo(c, a, b, d, w, k): HALOS.append([c, [round(float(v), 2) for v in (*a, *b, *d)], w, k])   # segment a-b, la lueur s'étale vers d sur w mètres
def q4(g, a, b, c, d, **k): g.add([a, b, c, d], [(0, 1, 2, 3)], **k)
def plaf(g, x0, x1, z0, z1, y, **k): q4(g, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), **k)
def caisson(g, x0, x1, z0, z1, rayures):
    """Caisson creusé dans le plafond, ruban vert sur le bord, rayures de couleur au fond."""
    for a, b, n in (((x0, z0), (x1, z0), 0), ((x1, z0), (x1, z1), 1), ((x1, z1), (x0, z1), 2), ((x0, z1), (x0, z0), 3)):
        q4(g, (a[0], HP, a[1]), (b[0], HP, b[1]), (b[0], HC, b[1]), (a[0], HC, a[1]), col='#a08a4a', rough=.7)
        dx, dz = [(0, 1), (-1, 0), (0, -1), (1, 0)][n]; P = [(a[0] + b[0]) / 2 + dx * .05, HP + .055, (a[1] + b[1]) / 2 + dz * .05]; L = abs(a[0] - b[0]) + abs(a[1] - b[1]); g.box(P, (L if n % 2 == 0 else .09, .09, L if n % 2 else .09), 0, **neo(VERT_N))
        halo('v', (a[0] + dx * .1, HC - .02, a[1] + dz * .1), (b[0] + dx * .1, HC - .02, b[1] + dz * .1), (dx, 0, dz), 1.5, .5); halo('v', (a[0], HP - .012, a[1]), (b[0], HP - .012, b[1]), (-dx, 0, -dz), .55, .38)
        for t in np.linspace(0, 1, max(2, int(L / 1.3))): lampe(a[0] + (b[0] - a[0]) * t + dx * .3, HP - .12, a[1] + (b[1] - a[1]) * t + dz * .3, VE, .50, .5)
    x = x0; som = sum(w for w, _ in rayures)
    for w, c in rayures:
        e = x + (x1 - x0) * w / som; plaf(g, x, e, z0, z1, HC, col=c, rough=.55)
        if c == BLE:
            for z in (z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .72): g.box(((x + e) / 2, HC - .03, z), ((e - x) * .72, .05, .08), 0, **neo(BLEU_N)); halo('b', (x + .1, HC - .06, z), (e - .1, HC - .06, z), (0, 0, 1), 1.3, .75); halo('b', (x + .1, HC - .06, z), (e - .1, HC - .06, z), (0, 0, -1), 1.3, .75); lampe((x + e) / 2, HC - .4, z, BL, .55, .5)
        if c == ROU: B(g, x, e, HC - .10, HC, z0 + .5, z1 - .5, .01, col=c, rough=.5)
        x = e
def ampoule(g, x, z, y=HP, c=CHAUD, s=1): g.cyl((x, y, z), (x, y - .05, z), .075, n=10, **inox); g.cyl((x, y - .05, z), (x, y - .10, z), .05, .03, n=8, **neo(c)); SPOTS.append([x, y - .13, z, s]); lampe(x, y - .15, z, CH, 1.5)
def fentes(g, x, z):    # bouche lumineuse à trois fentes
    for i, w in enumerate((1.25, 1.05, .85)):
        zz = z + i * .46; B(g, x - w / 2 - .07, x + w / 2 + .07, HP - .035, HP - .005, zz - .20, zz + .20, 0, **neo('#0fb060')); B(g, x - w / 2, x + w / 2, HP - .05, HP - .03, zz - .12, zz + .12, 0, col='#07120c', rough=.6)
    halo('v', (x - .7, HP - .015, z - .2), (x + .7, HP - .015, z - .2), (0, 0, -1), .8, .6); halo('v', (x - .5, HP - .015, z + 1.1), (x + .5, HP - .015, z + 1.1), (0, 0, 1), .8, .6); lampe(x, HP - .4, z + .45, VE, .9, .6)
def echelle(g, x, z0, z1, y=4.30):   # pont noir en échelle avec ampoules jaunes
    for s in (1, -1): B(g, x + s * .16 - .02, x + s * .16 + .02, y, y + .05, z0, z1, 0, **nr); B(g, x + s * .16 - .015, x + s * .16 + .015, y + .16, y + .19, z0, z1, 0, **nr)
    n = int((z1 - z0) / .42)
    for i in range(n + 1): z = z0 + (z1 - z0) * i / n; B(g, x - .16, x + .16, y + .005, y + .04, z - .015, z + .015, 0, **nr); [B(g, x + s * .16 - .012, x + s * .16 + .012, y, y + .19, z - .012, z + .012, 0, **nr) for s in (1, -1)]
    for i in range(2, n, 5): z = z0 + (z1 - z0) * (i + .5) / n; g.cyl((x, y + .03, z), (x, y - .05, z), .045, .03, n=8, **neo('#ffc24a')); SPOTS.append([x, y - .06, z, .8]); lampe(x, y - .15, z, (1., .70, .34), .9)
def pilier(g, x, z):
    g.box((x, HP / 2, z), (.50, HP, .50), 0, **taupe); [g.box((x + sx * .24, HP / 2, z + sz * .24), (.05, HP, .05), .008, col='#5d5148', rough=.4, metal=.3) for sx in (1, -1) for sz in (1, -1)]; g.box((x, .09, z), (.58, .18, .58), .01, **nr); g.box((x, HP - .1, z), (.62, .2, .62), .01, col=OR, rough=.6); BOX.append([x, z, .27, .27])
def ampli(g, x, y, z, r=0, w=.62, h=1.05, d=.55):
    q = Geo(); q.box((0, h / 2, 0), (w, h, d), .02, col='#141417', rough=.75); q.box((0, h / 2, d / 2 + .004), (w - .06, h - .06, .01), 0, col='#1d1e22', rough=.6)
    for yy, rr in ((h * .32, w * .40), (h * .78, w * .22)): q.lathe([(0, rr), (.02, rr), (.012, rr * .82), (-.03, rr * .3), (-.02, 0.01)], 18, 'z', at=(0, yy, d / 2 + .012), col='#2a2b31', rough=.5)
    g.join(q, m=ry(r), at=(x, y, z))
def bouteille(g, x, y, z, c='#1f5a2c', h=.27, r=.032, et='#e8dcb0'): g.cyl((x, y, z), (x, y + h * .62, z), r, n=7, col=c, rough=.08, tint=1); g.cyl((x, y + h * .62, z), (x, y + h * .80, z), r, .013, n=7, caps=False, col=c, rough=.08, tint=1); g.cyl((x, y + h * .80, z), (x, y + h, z), .013, n=6, col='#c9a640', rough=.3, metal=.6, tint=1); g.cyl((x, y + h * .22, z), (x, y + h * .48, z), r * 1.03, n=7, caps=False, col=et, rough=.6, tint=1)
def verre_(g, x, y, z, c='#d9a92e'): g.cyl((x, y, z), (x, y + .11, z), .024, .031, n=8, col=c, rough=.06, tint=1); g.cyl((x, y + .11, z), (x, y + .125, z), .031, .032, n=8, col='#f4efe2', rough=.5, tint=1)

# ------------------------------------------------------------ meubles répétés : tout est teintable (la teinte porte la lumière de l'endroit)
BT = ['#1f5a2c', '#5a2f12', '#1f5a2c', '#e6e8e2', '#6b1518', '#1f5a2c']
def dessus(g, y, n, r, k):
    for i in range(n): a = i * 2.399 + k; e = r * (.35 + .65 * ((i * 7 + k * 3) % 5) / 5); x, z = math.cos(a) * e, math.sin(a) * e; bouteille(g, x, y, z, BT[(i + k) % 6], .24 + .05 * (i % 2)) if i % 5 < 3 else verre_(g, x, y, z, ['#d9a92e', '#8a2a1a', '#e8c25a'][(i + k) % 3])
def salon(k):
    g = Geo(); gris = dict(col='#5f6166' if k == 0 else '#4b4f57', rough=.95, tint=1); fon = dict(col='#3e4046', rough=.95, tint=1)
    for s in (1, -1):
        q = Geo(); B(q, -.85, .85, .12, .34, -.36, .36, .03, 2, **fon); [B(q, x - .40, x + .40, .32, .45, -.30, .36, .04, 2, **gris) for x in (-.41, .41)]; B(q, -.85, .85, .30, .88, -.42, -.22, .05, 2, **gris); [B(q, x - .39, x + .39, .46, .82, -.27, -.14, .05, 2, **gris) for x in (-.41, .41)]; [B(q, t * .80 - .10, t * .80 + .10, .14, .62, -.38, .34, .04, 2, **fon) for t in (1, -1)]; [q.cyl((sx * .75, 0, sz * .28), (sx * .75, .13, sz * .28), .02, n=5, col='#15151a', tint=1) for sx in (1, -1) for sz in (1, -1)]
        g.join(q, m=ry(0 if s < 0 else pi), at=(0, 0, s * .92))
    B(g, -.52, .52, .44, .48, -.30, .30, .008, 1, col='#7a4a28', rough=.3, tint=1); B(g, -.50, .50, .40, .44, -.28, .28, 0, 1, col='#1d1a18', rough=.5, tint=1); [B(g, sx * .46 - .02, sx * .46 + .02, 0, .42, sz * .24 - .02, sz * .24 + .02, 0, 1, col='#15151a', rough=.4, tint=1) for sx in (1, -1) for sz in (1, -1)]
    q = Geo(); dessus(q, .48, 9, .26, k); g.join(q, m=np.diag([1.6, 1, .9])); return g
def chaise(g, x, z, r):   # chaise blanche en plastique, dossier ajouré
    q = Geo(); bl = dict(col='#e9e6dd', rough=.4, tint=1); B(q, -.21, .21, .42, .455, -.20, .21, .012, 1, **bl)
    for s in (1, -1): q.tube([(s * .20, 0, .22), (s * .19, .42, .19)], .017, 5, **bl); q.tube([(s * .21, 0, -.25), (s * .20, .42, -.20), (s * .20, .70, -.25), (s * .15, .87, -.28)], .018, 5, **bl); q.tube([(s * .195, .64, -.235), (s * .23, .66, -.05), (s * .22, .64, .14), (s * .195, .43, .17)], .015, 5, **bl)
    q.tube([(-.15, .87, -.28), (0, .90, -.29), (.15, .87, -.28)], .019, 5, **bl); [q.box((i * .062, .67, -.245), (.028, .42, .012), 0, m=None, **bl) for i in (-2, -1, 0, 1, 2)]; g.join(q, m=ry(r), at=(x, 0, z))
PLACES_T = [(0, .74), (.74, 0), (0, -.74), (-.74, 0)]; PLACES_S = [(-.41, .86), (.41, .86), (.41, -.86), (-.41, -.86)]
def table_(k):
    g = Geo(); B(g, -.40, .40, .71, .75, -.40, .40, .008, 1, col='#8a5a30', rough=.35, tint=1); B(g, -.36, .36, .65, .71, -.36, .36, 0, 1, col='#4f3420', rough=.6, tint=1); [B(g, sx * .33 - .025, sx * .33 + .025, 0, .66, sz * .33 - .025, sz * .33 + .025, 0, 1, col='#4f3420', rough=.6, tint=1) for sx in (1, -1) for sz in (1, -1)]
    for x, z in PLACES_T: chaise(g, x, z, math.atan2(-x, -z))
    dessus(g, .75, 10, .27, k + 2); return g
TABLES = []
def plan():
    for i, x in enumerate((3.3, 5.8, 8.3)):
        for j, z in enumerate((2.9, .2, -2.5, -5.2)): TABLES.append(['s' if (i + j) % 2 else 't', x, z, 0])
    for i, x in enumerate((-3.1, -5.5)):
        for j, z in enumerate((2.9, .2, -2.5, -5.2)): TABLES.append(['t' if (i + j) % 2 else 's', x, z, 0])
    for i, x in enumerate((5.3, 7.8, -5.3, -7.9)):
        for j, z in enumerate((-8.8, -11.4)): TABLES.append(['s' if (i + j) % 2 else 't', x, z, 0])
    P = []
    for t, x, z, r in TABLES:
        for a, b in (PLACES_S if t == 's' else PLACES_T): P.append([round(x + a, 2), .49 if t == 's' else .50, round(z + b, 2), round(math.atan2(-a, -b) if t == 't' else (pi if b > 0 else 0), 2)])
        BOX.append([x, z, .84, 1.12] if t == 's' else [x, z, .74, .74])
    for i in range(6): P.append([10.42, .50, -12.1 + i * .86, round(-pi / 2, 2)])
    return P

# ------------------------------------------------------------ la salle
def mur(g, w, m, at, trous=()):
    """Mur vu de l'intérieur : soubassement noir, lambris, bandeau de verre sombre, corniche dorée. x de 0 à w, face vers +z."""
    q = Geo(); n = int(round(w / 1.0))
    for i in range(n):
        x0, x1 = w * i / n, w * (i + 1) / n
        if any(a < (x0 + x1) / 2 < b for a, b in trous): B(q, x0, x1, 2.75, 3.05, -.05, 0, **taupe); B(q, x0, x1, 0, 1.05, -.05, 0, **taupe)
        else: B(q, x0, x1, 0, .16, -.05, .03, **nr); [B(q, x0 + j * (x1 - x0) / 3 + .008, x0 + (j + 1) * (x1 - x0) / 3 - .008, .16, 2.95, -.05, .012 * (j % 2), col=['#b9a48e', '#a8937d', '#c4b09a'][(i + j) % 3], rough=.55, em=BOIS) for j in range(3)]
        q4(q, (x0, 2.95, 0), (x1, 2.95, 0), (x1, HP, 0), (x0, HP, 0), col='#12161d', rough=.08, metal=.55)
        if i % 3 == 0: B(q, x0 - .04, x0 + .04, .16, HP, 0, .07, .008, **inox)
    B(q, 0, w, 2.93, 3.0, 0, .06, .008, **dore); B(q, 0, w, HP - .22, HP, 0, .12, .01, col=OR, rough=.6); B(q, 0, w, HP - .26, HP - .22, .02, .09, 0, **neo('#ff8a2a')); g.join(q, m, at)
def salle():
    g = Geo()
    for i in range(22):
        for j in range(24):
            x, z = -11 + i, -17.5 + j * (Z1 - Z0) / 24; w = (Z1 - Z0) / 24
            if -3.5 <= x + .5 <= 3.5 and -13.0 < z + w / 2 < -8.0: continue
            q4(g, (x, 0, z), (x, 0, z + w), (x + 1, 0, z + w), (x + 1, 0, z), col='#4a4440' if (i + j) % 2 else '#544d47', rough=.24, metal=.05)
    q4(g, (-3.55, -.02, -13.1), (-3.55, -.02, -7.9), (3.55, -.02, -7.9), (3.55, -.02, -13.1), col='#0a0a0c', rough=.3); [B(g, *b, 0, **inox) for b in ((-3.58, 3.58, -.01, .02, -13.12, -13.04), (-3.58, 3.58, -.01, .02, -7.96, -7.88), (-3.58, -3.5, -.01, .02, -13.1, -7.9), (3.5, 3.58, -.01, .02, -13.1, -7.9))]
    # plafond
    o = dict(col=OR, rough=.62)
    def nappe(x0, x1, z0, z1):
        nx, nz = max(1, round((x1 - x0) / 1.1)), max(1, round((z1 - z0) / 1.1)); [plaf(g, x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, HP, **o) for i in range(nx) for j in range(nz)]
    nappe(-HX, HX, 4.6, Z1); nappe(-HX, HX, -8., -7.2); nappe(-HX, HX, Z0, -13.2); nappe(-HX, -10, -7.2, 4.6); nappe(-1.9, 1.9, -7.2, 4.6); nappe(10, HX, -7.2, 4.6); nappe(-HX, -7.5, -13.2, -8.); nappe(7.5, HX, -13.2, -8.)
    caisson(g, 1.9, 10, -7.2, 4.6, [(1.4, OR), (.7, ROU), (1.5, OR), (1.6, BLE), (1.2, OR), (.7, ROU), (1., OR)]); caisson(g, -10, -1.9, -7.2, 4.6, [(1., OR), (.7, ROU), (1.2, OR), (1.6, BLE), (1.5, OR), (.7, ROU), (1.4, OR)]); caisson(g, -7.5, 7.5, -13.2, -8., [(1.6, OR), (1.3, BLE), (1.2, OR), (.8, ROU), (3.4, '#241c2a'), (.8, ROU), (1.2, OR), (1.3, BLE), (1.6, OR)])
    for z in (2.6, -1.6, -5.9): fentes(g, 0, z)
    for z in (4.7, .9, -3.3): g.cyl((0, HP, z), (0, HP - .04, z), .42, n=24, col='#5a0f1a', rough=.6)
    for x in (-1.72, 1.72): echelle(g, x, -13.0, 4.8)
    for x in (3.1, 5.6, 8.2, -3.1, -5.6, -8.2):
        for z in (3.4, .4, -2.6, -5.9): ampoule(g, x, z, HC if abs(x) != 5.6 or z != .4 else HC)
    for x in (-10.5, 10.5):
        for z in (4, 0, -4, -8, -12): ampoule(g, x, z, HP)
    for x in (-6.4, -4.4, 4.4, 6.4): ampoule(g, x, -9.4, HC); ampoule(g, x, -12.2, HC)
    for x in (-8.6, -5.6, -2.8, 0, 2.8, 5.6, 8.6): ampoule(g, x, -13.6, HP, '#ffc7d6', 1.15)
    for x, z in ((4.55, 1.55), (4.55, -3.85), (-4.3, 1.55), (-4.3, -3.85), (4.1, -7.35), (-4.1, -7.35)): pilier(g, x, z)
    for x, z in VENTILOS: g.cyl((x, HC, z), (x, 4.2, z), .025, n=6, **nr); g.lathe([(0, .02), (.02, .12), (.10, .14), (.16, .08), (.17, .02)], 14, 'y', at=(x, 4.08, z), col='#26272b', rough=.4, metal=.5)
    # murs
    mur(g, 22, np.eye(3), (-HX, 0, Z0)); mur(g, 22, ry(pi), (HX, 0, Z1)); mur(g, 23.5, ry(pi / 2), (-HX, 0, Z1)); mur(g, 23.5, ry(-pi / 2), (HX, 0, Z0), [(11.4, 15.2)])
    for x, z, r in ((-10.86, -9.8, pi / 2), (10.86, .8, -pi / 2), (-10.86, 4.2, pi / 2), (6.5, 5.86, pi)):   # climatiseurs
        q = Geo(); B(q, -.48, .48, 3.72, 4.04, -.02, .20, .04, 2, col='#eceff0', rough=.35); B(q, -.42, .42, 3.735, 3.78, .17, .215, 0, col='#9aa0a4', rough=.5); B(q, .30, .36, 3.86, 3.875, .20, .206, 0, **neo('#30ff70')); g.join(q, m=ry(r), at=(x, 0, z))
    # petites enseignes bleues et roses dans le bandeau de verre
    for x, z, r, t, c in ((-10.9, -7.2, pi / 2, 'OPEN', '#2a7bff'), (10.9, 1.6, -pi / 2, 'GRILLADES', '#2a7bff'), (10.9, 4.4, -pi / 2, 'FRAIS', '#e0307a'), (-10.9, -12.2, pi / 2, 'LIVE', '#e0307a'), (-7.4, 5.9, pi, 'COCKTAILS', '#2a7bff'), (7.4, 5.9, pi, 'WASSA WASSA', '#e0307a'), (-8.7, Z0 + .1, 0, 'COTONOU', '#2a7bff'), (8.7, Z0 + .1, 0, 'BY NIGHT', '#e0307a')):
        q = Geo(); w = .19 * len(t) + .3; B(q, -w / 2, w / 2, 3.38, 3.98, .0, .05, .02, 1, **nr); q.text(t, .34, .02, at=(0, 3.68, .06), col=c, em=9); [B(q, -w / 2 + .05, w / 2 - .05, y, y + .02, .05, .065, 0, 1, col=c, em=9) for y in (3.43, 3.91)]; g.join(q, m=ry(r), at=(x, 0, z)); lampe(x * .93, 3.6, z * (.93 if abs(z) > 5.8 else 1), BL if c == '#2a7bff' else RS, .7)
    # entrée
    g.box((0, 1.15, 5.95), (1.8, 2.3, .08), .02, col='#4a1420', rough=.5); [g.cyl((s * .12, .9, 5.86), (s * .12, 1.4, 5.86), .02, n=6, **dore) for s in (1, -1)]; g.text('SORTIE', .2, .02, m=ry(pi), at=(0, 2.48, 5.86), col='#35e08a', em=9); lampe(0, 3.4, 4.9, CH, 1.4)
    for s in (1, -1): p = Geo(); plante(p, 1.7); g.join(p, at=(s * 1.55, 0, 5.45)); BOX.append([s * 1.55, 5.45, .25, .25])
    for x, z in ((10.5, -6.75), (-10.45, -7.2), (10.45, 5.4), (-10.4, 5.4)): p = Geo(); plante(p, 2.0); g.join(p, at=(x, 0, z)); BOX.append([x, z, .3, .3])
    for s in (1, -1): B(g, s * 4.2 - .8, s * 4.2 + .8, .9, 2.6, 5.88, 5.93, .02, 1, **nr); B(g, s * 4.2 - .74, s * 4.2 + .74, .96, 2.54, 5.86, 5.89, 0, 1, col=['#0a4e6e', '#5a1238'][s > 0], em=9); g.text('SOIRÉE' if s > 0 else 'AMBIANCE', .30, .01, m=ry(pi), at=(s * 4.2, 1.95, 5.85), col='#ffffff', em=9); g.text('TOUS LES SOIRS', .13, .01, m=ry(pi), at=(s * 4.2, 1.5, 5.85), col='#ffd34a', em=9)
    # scène
    B(g, -6.2, 6.2, 0, .5, Z0, -13.8, .02, 1, col='#1c181d', rough=.5); B(g, -6.2, 6.2, .44, .48, -13.82, -13.78, 0, **neo(ROSE_N)); [B(g, -5.9 + i * .82, -5.2 + i * .82, .06, .40, -13.80, -13.77, .01, 1, col='#5a4030', rough=.5, em=BOIS) for i in range(15)]; BOX.append([0, -15.7, 6.2, 1.9]); halo('r', (-6.2, .012, -13.76), (6.2, .012, -13.76), (0, 0, 1), 1.1, .55)
    B(g, -6.2, 6.2, .5, HP, Z0 + .02, Z0 + .10, 0, col='#0b0b10', rough=.8)
    for i in range(26): x = -6 + i * .48; B(g, x - .10, x + .10, .5, 2.6, Z0 + .10, Z0 + .17, .02, 1, col='#4b3a2e', rough=.5, em=BOIS)
    B(g, -4.55, 4.55, 2.66, 3.94, -17.36, -17.22, .02, 1, **nr); halo('v', (-4.6, 3.3, -17.18), (-.4, 3.3, -17.18), (0, 1, 0), 1.2, .5); halo('v', (-4.6, 3.3, -17.18), (-.4, 3.3, -17.18), (0, -1, 0), 2.4, .55); halo('r', (.4, 3.3, -17.18), (4.6, 3.3, -17.18), (0, 1, 0), 1.2, .5); halo('r', (.4, 3.3, -17.18), (4.6, 3.3, -17.18), (0, -1, 0), 2.4, .55)
    for i in range(5): lampe(-4.4 + i * .9, 3.0, -16.4, VE, 1.7); lampe(4.4 - i * .9, 3.0, -16.4, RS, 1.9)
    for i in range(4): lampe(-9 + i * 1.8, 3.4, -14.2, (.1, .9, .75), 1.0); lampe(9 - i * 1.8, 3.4, -14.2, RS, 1.2)
    tr = Geo(); tr.treillis((0, -6.4, 0), (0, 6.4, 0), .34, .34, 26, .026, .014, **nr); g.join(tr, m=rz(pi / 2), at=(0, 4.12, -13.95))
    for s in (1, -1): tr = Geo(); tr.treillis((0, 0, 0), (0, 4.2, 0), .30, .30, 10, .026, .014, **nr); g.join(tr, at=(s * 6.5, 0, -13.95)); BOX.append([s * 6.5, -13.95, .2, .2]); ampli(g, s * 5.2, 3.05, -14.0, s * -.35); [ampli(g, s * 7.45, k * 1.05, -14.3, s * -.3, .8) for k in range(2)]; BOX.append([s * 7.45, -14.3, .45, .4]); [ampli(g, s * (8.6 + .0), k * .62, -14.6, s * -.3, .8, .62, .7) for k in range(1)]; BOX.append([s * 8.6, -14.6, .45, .45])
    for i, x in enumerate((-3.9, -2.7, -1.4, 1.4, 2.7, 3.9)): c = [VERT_N, '#20c8ff', BLEU_N, '#b02cff', ROSE_N, '#ff3c4a'][i]; g.cyl((x, 3.95, -13.95), (x, 3.80, -13.95), .02, n=5, **nr); q = Geo(); q.cyl((0, .14, 0), (0, -.14, 0), .10, .13, n=12, **nr); q.cyl((0, -.14, 0), (0, -.15, 0), .11, n=12, **neo(c)); g.join(q, m=rx(-.7 if i % 2 else .6), at=(x, 3.68, -13.95))
    n = 7
    for bx, by, r in ((-.55, 3.55, .20), (0, 3.38, .27), (.60, 3.58, .18)):   # boules à facettes
        g.cyl((bx, 4.0, -13.95), (bx, by + r, -13.95), .008, n=4, **inox)
        for i in range(n):
            for k in range(14): a0, a1 = pi * i / n, pi * (i + 1) / n; b0, b1 = k / 14 * 2 * pi, (k + .94) / 14 * 2 * pi; f = lambda a, b: (bx + math.sin(a) * math.cos(b) * r, by + math.cos(a) * r, -13.95 + math.sin(a) * math.sin(b) * r); q4(g, f(a0, b1), f(a1, b1), f(a1, b0), f(a0, b0), col=['#e6ecf2', '#7f8ea6', '#c9d4e4'][(i + k) % 3], rough=.04, metal=1, em=9 if (i * 5 + k * 3) % 7 == 0 else 0)
    q = Geo(); q.box((0, .55, 0), (2.9, 1.1, .7), .05, 2, col='#101015', rough=.25, metal=.3); [q.box((x, .55, .365), (.62, .8, .02), .01, **neo(c)) for x, c in ((-1.02, VERT_N), (-.34, BLEU_N), (.34, '#b02cff'), (1.02, ROSE_N))]; [q.lathe([(0, .30), (.02, .30)], 22, 'y', at=(s * .78, 1.10, 0), col='#0a0a0c', rough=.15) for s in (1, -1)]; [q.lathe([(0, .10), (.03, .10)], 12, 'y', at=(s * .78, 1.11, 0), **dore) for s in (1, -1)]; q.box((0, 1.13, 0), (.5, .06, .4), .01, col='#2a2a30', metal=.5); g.join(q, at=(0, .5, -15.2))
    for x in (-3.4, 3.2): g.cyl((x, .5, -14.5), (x, .53, -14.5), .16, n=14, **nr); g.cyl((x, .5, -14.5), (x, 1.95, -14.5), .014, n=5, **nr); g.cyl((x, 1.95, -14.5), (x, 2.08, -14.42), .02, .034, n=8, col='#3a3b40', rough=.3, metal=.6)   # micros
    # bar à gauche
    b = Geo(); BO = dict(col='#3a2015', rough=.35); b.box((-5.6, .55, -1.2), (.75, 1.1, 7.0), .03, **BO); b.box((-5.55, 1.13, -1.2), (1.0, .07, 7.2), .02, col='#17110f', rough=.08, metal=.2); b.box((-5.2, .95, -1.2), (.03, .06, 6.9), 0, **neo('#ff7a1c')); [b.box((-5.21, .5, -4.4 + i * .8), (.03, .75, .66), .01, col='#5a321d', rough=.35) for i in range(9)]; b.cyl((-5.0, .2, -4.6), (-5.0, .2, 2.2), .025, n=6, **dore); BU = ['#2f5a2a', '#6b3a18', '#c8a24a', '#7a1d1d', '#d8e4e4', '#1c4d7a', '#b5651d']
    b.box((-7.96, 2.1, -1.2), (.06, 2.3, 6.8), 0, col='#2a3038', rough=.05, metal=.8)
    for j in range(4):
        y = 1.15 + j * .52; b.box((-7.75, y, -1.2), (.42, .05, 6.6), 0, col='#1a1012', rough=.3); b.box((-7.56, y - .04, -1.2), (.03, .03, 6.5), 0, **neo('#ffb050'))
        for i in range(32): r = .040 + (i * 7 % 3) * .005; h = .22 + (i * 5 + j) % 4 * .03; z = -4.35 + i * .203; c = BU[(i * 3 + j * 2) % 7]; b.cyl((-7.72, y + .025, z), (-7.72, y + h * .68, z), r, n=6, col=c, rough=.08); b.cyl((-7.72, y + h * .68, z), (-7.72, y + h, z), r * .75, .014, n=6, col=c, rough=.08)
    for i in range(8):
        z = -4.2 + i * .86; b.cyl((-4.55, .02, z), (-4.55, .05, z), .22, n=14, **dore); b.cyl((-4.55, .04, z), (-4.55, .72, z), .03, n=8, **dore); b.cyl((-4.55, .72, z), (-4.55, .80, z), .20, .21, n=16, col='#7a1230', rough=.95)
        if i % 2: b.cyl((-5.3, 1.165, z), (-5.3, 1.24, z), .006, n=5, col='#cfe3ea', rough=.05); b.cyl((-5.3, 1.24, z), (-5.3, 1.34, z), .012, .05, n=10, col=['#ff8a3c', '#e23d6b', '#58c7a0', '#f2d13c'][i // 2], rough=.05, em=9)
    g.join(b, at=(-3., 0, .4)); g.text('BAR', .62, .05, bold=.012, m=ry(pi / 2), at=(-10.90, 3.62, -.8), **neo('#ffb01c')); BOX.extend([[-8.6, -.8, .45, 3.55], [-10.75, -.8, .4, 3.6]]); halo('o', (-10.9, 3.62, -1.5), (-10.9, 3.62, -.1), (0, 1, 0), .8, .5); halo('o', (-10.9, 3.62, -1.5), (-10.9, 3.62, -.1), (0, -1, 0), .8, .5)
    for i in range(6): lampe(-10.2, 1.9, -4 + i * 1.3, (1., .62, .28), .8); lampe(-7.9, .9, -4 + i * 1.3, (1., .45, .12), .22)
    # panneau rouge capitonné, banquette
    X = 10.95
    for i in range(10):
        for j in range(4): B(g, X - .07, X + .05, .98 + j * .48, 1.42 + j * .48, -12.45 + i * .51, -11.98 + i * .51, .05, 2, col='#560209', rough=.6, em=9)
    for i, (j, k) in enumerate(((1, 2), (4, 2), (5, 2), (7, 2), (8, 2), (2, 1), (5, 1), (8, 1), (3, 3), (6, 3))): B(g, X - .10, X - .06, 1.08 + k * .48, 1.34 + k * .48, -12.24 + j * .51, -12.19 + j * .51, 0, **neo('#ffc4bc'))
    for z0, z1, y0, y1 in ((-12.58, -7.28, 2.90, 2.94), (-12.58, -12.54, .94, 2.94), (-7.32, -7.28, .94, 2.94)): B(g, X - .08, X, y0, y1, z0, z1, 0, **neo('#6fa0ff'))
    halo('o2', (10.85, 1.95, -12.6), (10.85, 1.95, -7.3), (0, 1, 0), 1.7, .35); halo('o2', (10.3, .012, -12.6), (10.3, .012, -7.3), (-1, 0, 0), 2.2, .30)
    for i in range(6): lampe(10.2, 1.9, -12.2 + i * .9, RO, 1.5)
    B(g, 10.1, 10.95, .10, .32, -12.6, -7.35, .03, 1, col='#232429', rough=.9); [B(g, 10.12, 10.80, .32, .45, -12.55 + i * .86, -11.74 + i * .86, .04, 2, col='#5b1a22', rough=.9) for i in range(6)]; [B(g, 10.72, 10.9, .45, .92, -12.55 + i * .86, -11.74 + i * .86, .05, 2, col='#5b1a22', rough=.9) for i in range(6)]; BOX.append([10.6, -9.95, .45, 2.65])
    # coin cuisine derrière son passe-plat
    c0, c1 = -6.1, -2.3; B(g, 10.75, 11.35, 1.0, 1.06, c0, c1, .01, 1, **inox)
    for a, b_, c, d in (((13.2, 0, c1), (13.2, 0, c0), (13.2, 3.1, c0), (13.2, 3.1, c1)), ((11, 0, c1), (13.2, 0, c1), (13.2, 3.1, c1), (11, 3.1, c1)), ((13.2, 0, c0), (11, 0, c0), (11, 3.1, c0), (13.2, 3.1, c0))): q4(g, a, d, c, b_, col='#e6e4dc', rough=.3); q4(g, a, b_, c, d, col='#e6e4dc', rough=.3)
    q4(g, (11, .0, c0), (11, .0, c1), (13.2, .0, c1), (13.2, .0, c0), col='#9a948a', rough=.4); plaf(g, 11, 13.2, c0, c1, 3.05, col='#e6e4dc', rough=.5)
    for y in np.arange(.3, 3, .3): B(g, 13.17, 13.195, y - .006, y + .006, c0, c1, 0, col='#b9b5aa')
    B(g, 12.5, 13.2, 0, .9, c0 + .1, c1 - .1, .01, 1, **inox); B(g, 12.35, 13.2, 2.2, 2.7, c0 + .5, c1 - .5, .05, 1, **inox); B(g, 12.42, 12.8, 2.19, 2.2, c0 + .8, c1 - .8, 0, **neo('#fff2d6'))
    for i, (r, h, c) in enumerate(((.20, .26, '#b9bfc4'), (.16, .20, '#c9402e'), (.23, .16, '#2a2b30'), (.15, .24, '#b9bfc4'))): z = c0 + .6 + i * .85; g.lathe([(0, .01), (0, r), (h, r), (h, r - .015), (h - .05, r - .02), (h - .05, .01)], 14, 'y', at=(12.85, .9, z), col=c, rough=.3, metal=.6 if c[1] != 'c' else 0)
    for i in range(5): g.lathe([(0, .02), (.01, .09), (.025, .13), (.02, .02)], 14, 'y', at=(11.05, 1.06, c0 + .5 + i * .7), col='#f2f0ea', rough=.2); g.lathe([(0, .08), (.05, .05), (.07, .01)], 9, 'y', at=(11.05, 1.075, c0 + .5 + i * .7), col=['#b5651d', '#c98a2a', '#7a3a1a', '#d9b04a', '#5a7a2a'][i], rough=.7)
    B(g, 10.86, 11.05, 1.0, 2.75, c0 - .10, c0, .01, 1, **inox); B(g, 10.86, 11.05, 1.0, 2.75, c1, c1 + .10, .01, 1, **inox); B(g, 10.86, 11.05, 2.68, 2.78, c0 - .1, c1 + .1, .01, 1, **inox)
    B(g, 10.86, 10.92, 3.12, 3.92, c0 + .3, c1 - .3, .02, 1, **nr); g.text('CUISINE', .56, .04, bold=.012, m=ry(-pi / 2), at=(10.84, 3.52, (c0 + c1) / 2), **neo('#ff2430')); halo('o2', (10.82, 3.5, c0 + .3), (10.82, 3.5, c1 - .3), (0, 1, 0), .9, .55); halo('o2', (10.82, 3.5, c0 + .3), (10.82, 3.5, c1 - .3), (0, -1, 0), .9, .55)
    for i in range(3): lampe(12.0, 2.5, c0 + .6 + i * 1.3, (1., .95, .85), 3.6); lampe(10.4, 3.4, c0 + .6 + i * 1.3, RO, .8)
    BOX.append([11.2, -4.2, .5, 2.])
    return g
VENTILOS = [(5.6, 1.2), (5.6, -4.4), (-5.6, 1.2), (-5.6, -4.4)]
def pales(): g = Geo(); [g.join((lambda q: (q.add([(.10, 0, -.05), (.72, .02, -.09), (.74, -.02, .08), (.10, -.03, .05)], [(0, 3, 2, 1), (0, 1, 2, 3)], col='#4a3222', rough=.5), q)[1])(Geo()), m=ry(k * 2 * pi / 5)) for k in range(5)]; g.lathe([(0, .02), (.0, .11), (.05, .11), (.06, .02)], 12, 'y', at=(0, -.03, 0), col='#c99a3a', metal=.8, rough=.3); return g
def casier():
    g = Geo(); r = dict(col='#b3261e', rough=.5); [B(g, a, b, .0, .24, c, d, .006, 1, **r) for a, b, c, d in ((-.21, .21, -.15, -.135), (-.21, .21, .135, .15), (-.21, -.195, -.15, .15), (.195, .21, -.15, .15))]; B(g, -.2, .2, 0, .012, -.14, .14, 0, **r); [bouteille(g, -.15 + i * .1, .012, -.09 + j * .09, BT[(i + j) % 3], .29, .034) for i in range(4) for j in range(3)]; return g
def plateau(): g = Geo(); g.lathe([(0, .01), (0, .19), (.018, .205), (.02, .195), (.006, .185), (.006, .01)], 22, 'y', col='#c9ced2', rough=.2, metal=.9); bouteille(g, -.05, .006, .06); bouteille(g, .07, .006, .04, '#5a2f12'); [verre_(g, *p) for p in ((-.08, .006, -.06), (.02, .006, -.09), (.10, .006, -.06))]; return g
def toque(): g = Geo(); g.lathe([(0, .098), (.075, .104), (.09, .125), (.15, .145), (.20, .125), (.225, .06), (.23, .005)], 18, 'y', col='#f4f2ec', rough=.85); return g

# ------------------------------------------------------------ lumière cuite
def eclairage(P, N, fond=.30):
    L = np.array(LAMPES); E = np.full((len(P), 3), 1.) * np.array([.30, .26, .30]) * fond / .30
    for l in L:
        d = l[:3] - P; r2 = (d * d).sum(1); u = d / np.sqrt(r2 + 1e-6)[:, None]; c = np.clip((u * N).sum(1) * .85 + .15, 0, None); E += (c * np.exp(-r2 / 70) / (.55 * l[6] + r2 * .55))[:, None] * l[3:6]
    return E
def lin(E): return np.clip(1.55 * E / (1 + E * .45), 0, 2.2) ** (1 / 2.2)
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack(); PL = plan(); g0 = salle(); _b = gbt.bake
    def bake(g, eclaire=0, **k):
        P, N, C, R, I = _b(g, **k)
        if eclaire: m = R[:, 3] != 9; C[m] = np.clip(C[m] * lin(eclairage(P[m], N[m])), 0, 1)
        return P, N, C, R, I
    gbt.bake = bake
    lum = lambda x, z, y=.7: [round(float(v), 3) for v in (lin(eclairage(np.array([[x, y, z]]), np.array([[0, 1., 0]]))) ** 2.2)[0]]
    meta = dict(tables=[[t, x, z, lum(x, z)] for t, x, z, r in TABLES], places=PL, spots=[[round(v, 2) for v in s] for s in SPOTS], halos=HALOS, box=[[round(v, 2) for v in b] for b in BOX], fans=VENTILOS)
    L = {'sr_salle': (lambda: g0, 20, 1.3, 1.2, 1, meta), 'sr_salon0': (lambda: salon(0), 20, .5, 0, 0, None), 'sr_salon1': (lambda: salon(1), 20, .5, 0, 0, None), 'sr_table0': (lambda: table_(0), 20, .5, 0, 0, None), 'sr_table1': (lambda: table_(1), 20, .5, 0, 0, None), 'sr_pales': (pales, 0, 1, 0, 0, None), 'sr_casier': (casier, 12, .3, 0, 0, None), 'sr_plateau': (plateau, 0, 1, 0, 0, None), 'sr_toque': (toque, 0, 1, 0, 0, None)}
    for k, (f, ao, d, c, e, m) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d, floor=.5, coupe=c, eclaire=e, ground=k[:8] in ('sr_salon', 'sr_table'), meta=m)
    print('tables', len(TABLES), 'places', len(PL), 'lampes', len(LAMPES), 'spots', len(SPOTS), 'lueurs', len(HALOS)); pk.save(SORTIE + '/soiree')
