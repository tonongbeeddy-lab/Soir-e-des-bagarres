"""Engins de « Gangster in Benin », modelés dans Blender : voitures de luxe, moto marine, hélicoptère, jets, char, fusée.
Dessins inventés, sans marque réelle. Usage : python tools/build_engins.py <sortie> [noms]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_vehicles as bv
from build_vehicles import *
P2 = dict(PAINT); BLK = dict(col='#0d0e10', rough=.35, metal=.3); MAT = dict(col='#17181b', rough=.85); CH = dict(col='#dfe2e5', rough=.12, metal=1); GLS = dict(col='#0c1418', rough=.05, metal=.25)
LED = dict(col='#f4f8ff', rough=.1, em=1); RED = dict(col='#b80d10', rough=.15, em=2); CARB = dict(col='#141518', rough=.3, metal=.55)
want = lambda n: not only or n in only

# ---------------------------------------------------------------- voitures de luxe
def flanc(S, B, W_, y, z):
    """Demi-largeur de la caisse à la hauteur y (portes puis vitrage)."""
    b, w = B(z), W_(z); lo = S['sill']; fl = max([0] + [max(0, 1 - abs(z - a) / ((S['wheel'] + .055) * 1.35)) * S['flare'] for a in S['axles']])
    if y <= b - .03: hh = max(0, min(1, (y - lo) / (b - lo))); return w * (.955 + .05 * math.sin(min(hh * 1.5, 1) * math.pi / 2) - .035 * max(0, hh - .62) / .38) + fl * (1 - hh) ** .7 + (.012 if .55 < hh < .75 else 0)
    k = min(1, max(0, y - b) / max(.05, S['gh']['h'] - b)); return w * .945 + (S['gh']['wt'] - w * .93) * k ** 1.25
def ligne(P, n=26):
    """Courbe lissée passant par des points."""
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.array([[lerpk(list(zip(t, P[:, k])), q) for k in range(P.shape[1])] for q in np.linspace(0, t[-1], n)])
def phare(g, S, B, W_, sg, co, leds):
    """Optique plaquée sur l'aile : verre sombre et traits de lumière. co : quatre coins (u, z), leds : lignes (u, z)."""
    cr = S['crown']; H = lambda u, z, o: (sg * W_(z) * u, B(z) + cr * (1 - u * u) + o - max(0, u - .86) * .15, z); A, B_, C_, D_ = map(np.array, co); n, m = 8, 5; P = []
    for i in range(n):
        for j in range(m): s, t = i / (n - 1), j / (m - 1); q = (A * (1 - s) + B_ * s) * (1 - t) + (D_ * (1 - s) + C_ * s) * t; P.append(H(q[0], q[1], .006))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; nn = np.cross(np.array(P[1]) - P[0], np.array(P[m]) - P[0])[1]; g.add(P, F if nn > 0 else [f[::-1] for f in F], col='#0b0d10', rough=.08, metal=.3)
    for l, r in leds: g.tube([H(u, z, .012) for u, z in ligne(l, 12)], r, 5, **LED)
def aero(g, S, B, W_, wing=0, scoop=1, tubes=2, strip=1, louv=1, prise=1):
    """Lame avant, bas de caisse, prises d'air, diffuseur, feux en ligne, sorties, aileron."""
    zr, zf = S['z']; w = S['W']; sl = S['sill']; X = np.linspace(-1, 1, 15); tour = [(x * w * .97, zf + .11 - .42 * abs(x) ** 3.2) for x in X]
    P = [(x, y, z) for y in (sl - .045, sl - .02) for x, z in tour] + [(x * .96, y, z - .34) for y in (sl - .045, sl - .02) for x, z in tour]; F = []
    for i in range(14): F += [(i, i + 1, 16 + i, 15 + i), (15 + i, 16 + i, 46 + i, 45 + i), (i + 1, i, 30 + i, 31 + i)]
    g.add(P, F, **CARB)
    for sg in (1, -1):
        g.prof([(-.95, sl - .05), (.95, sl - .05), (.95, sl + .05), (-.95, sl + .09)], .10, .012, x=sg * (w * .955), **CARB)
        if prise:
            zp = S['axles'][1] + .66; co = [(zp - .16, .48), (zp + .10, .42), (zp + .20, .54), (zp + .02, .72), (zp - .16, .74)]; pt = [(sg * (flanc(S, B, W_, y, z) + .008), y, z) for z, y in co]; g.add(pt, [tuple(range(5))[::-1 if sg > 0 else 1]], **BLK)
            for i in range(3): y = .50 + i * .07; g.tube([(sg * (flanc(S, B, W_, y, z) + .012), y, z) for z in (zp - .15, zp + .08)], .006, 4, **CARB)
        g.box((sg * w * .60, sl + .13, zf + .035), (.46, .17, .07), .02, **BLK); g.box((sg * w * .60, sl + .13, zf + .066), (.42, .012, .03), .003, **CARB); g.box((sg * w * .60, sl + .17, zf + .066), (.42, .012, .03), .003, **CARB)
        for i in range(4): g.box((sg * (.14 + i * .17), sl + .05, zr + .06), (.014, .13, .26), .003, **CARB)
    g.box((0, sl + .12, zr - .012), (w * 1.55, .20, .06), .02, **BLK); yr = S['rear']['y']; g.box((0, yr - .10, zr + .005), (w * 1.36, .12, .05), .015, **BLK)
    for i in range(3): g.box((0, yr - .135 + i * .035, zr - .024), (w * 1.32, .006, .02), 0, **CARB)
    if strip: g.box((0, yr, zr - .035), (w * 1.5, .022, .03), .006, **RED)
    for i in range(tubes):
        x = (i - (tubes - 1) / 2) * (.13 if tubes > 2 else .22); g.join(Geo().lathe([(-.09, .052), (.05, .056), (.05, .044), (-.05, .04), (-.05, .001)], 18, 'z', **CH), rx(math.pi), (x, sl + .14, zr - .045))
    if scoop:
        for i in range(5): z = S['gh']['z'][2] - .30 - i * .17; k = (z - S['gh']['z'][3]) / (S['gh']['z'][2] - S['gh']['z'][3]); g.join(Geo().box((0, 0, 0), (.60 - i * .03, .014, .10), .004, **BLK), rx(.15), (0, B(z) + (S['gh']['h'] - B(z)) * max(0, k if k < .85 else .85 + .15 * math.sin((k - .85) / .15 * math.pi / 2)) + .042, z))
    if louv:
        for sg in (1, -1):
            for i in range(3): g.join(Geo().box((0, 0, 0), (.24, .012, .05), .003, **BLK), None, (sg * w * .36, B(S['axles'][0] + .1) + S.get('crown', 0) + .012, S['axles'][0] + .18 - i * .08))
    if wing:
        h = B(zr + .2) + wing; g.prof([(zr - .06, h), (zr + .30, h + .03), (zr + .30, h + .05), (zr - .06, h + .04)], w * 1.62, .006, **CARB)
        for sg in (1, -1): g.prof([(zr + .02, B(zr + .1) - .03), (zr + .26, B(zr + .1)), (zr + .22, h + .03), (zr + .06, h + .02)], .022, .003, x=sg * .46, **CARB); g.prof([(zr - .08, h - .03), (zr + .32, h - .01), (zr + .32, h + .07), (zr - .08, h + .08)], .014, .004, x=sg * w * .81, **CARB)
def drl(g, S, sg, pts, r=.012): g.tube([(sg * x, y, z) for x, y, z in pts], r, 5, **LED)
L = {}
SUP = dict(W=1.0, wheel=.355, ww=.32, sill=.15, crown=-.018, crease=1, flare=.05, nose=.10, round=.45, door=(-.42, .82), seams=[.82, -.42], handles=[-.28], seats=[.02], rim='noir', seat='#6b2d1c', bump='peint', trim='#1a1b1e', puits=2.35, sh=.78)
def x_hyper(g, S, B, W_):
    aero(g, S, B, W_, wing=.17, tubes=4); zf = S['z'][1]
    for sg in (1, -1): phare(g, S, B, W_, sg, [(.94, zf - .62), (.80, zf - .22), (.52, zf - .15), (.72, zf - .52)], [([(.92, zf - .56), (.80, zf - .28), (.58, zf - .18)], .012), ([(.80, zf - .50), (.72, zf - .34), (.60, zf - .24)], .008)]); g.tube([(sg * (flanc(S, B, W_, y, z) + .012), y, z) for y, z in ligne([(1.0, .05), (.90, -.48), (.62, -.66), (.36, -.52), (.24, -.05)])], .016, 6, **CH)
    g.prof([(-1.9, .93), (-.5, 1.16), (-.5, 1.19), (-2.0, 1.12), (-2.1, .95)], .03, .008, **CARB)
L['meteore'] = dict(SUP, z=(-2.3, 2.38), axles=[1.42, -1.36], belt=[(-2.3, .84), (-1.9, .93), (-1.36, .95), (-.5, .84), (.7, .78), (1.42, .83), (1.95, .70), (2.38, .50)], gh=dict(z=(1.22, .18, -.55, -1.95), h=1.17, wt=.50, black=0), pillars=[-.46], extra=x_hyper,
    front=dict(lamp='fin', ly=.62, lx=.72, size=(.34, .055), grille=(.40, .08), bars=2, bc='#2b2d30', gy=-.22), rear=dict(size=(.42, .06), y=.74, x=.62), bumper=.33, ply=.10)
def x_roadster(g, S, B, W_):
    aero(g, S, B, W_, wing=0, scoop=0, tubes=4); zf = S['z'][1]; zb = -.62
    for sg in (1, -1):
        phare(g, S, B, W_, sg, [(.94, zf - .60), (.88, zf - .22), (.58, zf - .16), (.70, zf - .40)], [([(.92, zf - .54), (.86, zf - .28), (.64, zf - .20)], .013)]); g.loft([(zb - 1.0, .92, .10, .03, .9, sg * .36), (zb - .5, .97, .17, .08, .9, sg * .36), (zb - .02, 1.02, .19, .13, .9, sg * .36)], 14, **P2)
        g.tube([(sg * .22, .88, zb + .02), (sg * .22, 1.10, zb), (sg * .50, 1.10, zb), (sg * .50, .88, zb + .02)], .022, 8, **CH)
    g.box((0, .80, zb), (1.7, .16, .08), .02, **MAT)
    for sg in (1, -1): g.box((sg * .84, .74, .1), (.10, .16, 1.2), .03, col='#6b2d1c', rough=.7)
    g.box((0, .52, .1), (.22, .30, 1.1), .04, col='#3a2018', rough=.7)
L['soleil'] = dict(SUP, open=1, z=(-2.25, 2.3), axles=[1.38, -1.32], belt=[(-2.25, .86), (-1.32, .95), (-.6, .90), (.7, .83), (1.38, .84), (1.9, .72), (2.3, .56)], gh=dict(z=(1.12, .36, -.60, -.75), h=1.18, wt=.60, crown=.0), pillars=[], seams=[.82, -.42], rim='dix', extra=x_roadster,
    front=dict(lamp='fin', ly=.66, lx=.72, size=(.30, .08), grille=(.62, .15), bars=3, bc='#2b2d30', gy=-.20), rear=dict(size=(.36, .07), y=.76, x=.62), bumper=.34, ply=.12)
def x_rosso(g, S, B, W_):
    aero(g, S, B, W_, wing=0, tubes=3); zf = S['z'][1]
    for sg in (1, -1): phare(g, S, B, W_, sg, [(.95, zf - .78), (.86, zf - .28), (.66, zf - .18), (.78, zf - .62)], [([(.93, zf - .72), (.84, zf - .36), (.70, zf - .24)], .013)]); [g.cyl((sg * x, .76, S['z'][0] - .0), (sg * x, .76, S['z'][0] - .05), .082, n=20, **RED) for x in (.52, .74)]
    g.box((0, .92, S['z'][0] + .06), (1.5, .03, .16), .01, **P2)
L['scarlatta'] = dict(SUP, z=(-2.28, 2.32), axles=[1.36, -1.34], belt=[(-2.28, .88), (-1.34, .96), (-.5, .87), (.7, .80), (1.36, .85), (1.9, .73), (2.32, .56)], gh=dict(z=(1.10, .16, -.50, -1.85), h=1.20, wt=.54), pillars=[-.44], rim='cinq', seat='#b08a5a', extra=x_rosso,
    front=dict(lamp='fin', ly=.67, lx=.73, size=(.20, .10), grille=(.90, .17), bars=2, bc='#3a3c3f', gy=-.24), rear=dict(size=(.10, .03), y=.62, x=.86), bumper=.36, ply=.10)
def x_buffle(g, S, B, W_):
    aero(g, S, B, W_, wing=.10, tubes=2); zf, zr = S['z'][1], S['z'][0]
    for sg in (1, -1):
        phare(g, S, B, W_, sg, [(.92, zf - .58), (.86, zf - .20), (.50, zf - .13), (.62, zf - .30)], [([(.88, zf - .50), (.80, zf - .26), (.56, zf - .18)], .012), ([(.80, zf - .26), (.74, zf - .40)], .012)]); g.join(Geo().prof([(-.16, 0), (.16, 0), (0, .10)], .04, .004, **RED), rz(0) @ ry(math.pi / 2), (sg * .66, .72, zr - .03))
L['buffle'] = dict(SUP, z=(-2.32, 2.42), W=1.03, axles=[1.40, -1.38], round=.25, nose=.12, belt=[(-2.32, .90), (-1.38, .96), (0, .84), (1.40, .82), (2.42, .47)], crown=.0, gh=dict(z=(1.45, .16, -.42, -2.05), h=1.14, wt=.52, crown=.0), pillars=[-.46], rim='noir', extra=x_buffle,
    front=dict(lamp='fin', ly=.58, lx=.74, size=(.30, .05), grille=(.30, .06), bars=1, bc='#2b2d30', gy=-.24), rear=dict(size=(.40, .035), y=.70, x=.62), bumper=.30, ply=.12)
def x_titan(g, S, B, W_):
    aero(g, S, B, W_, wing=.06, tubes=6, louv=0); zf = S['z'][1]
    a = [(.24 * math.sin(t) * (1 if math.cos(t) > -.3 else 1.05), .50 + .21 * -math.cos(t) * -1, zf + .055) for t in np.linspace(-2.6, 2.6, 21)]; g.tube(a, .022, 8, **CH); g.add([(x * .94, y, zf + .04) for x, y, z in a], [tuple(range(21))[::-1]], **BLK)
    for i in range(9): g.box(((i - 4) * .046, .50, zf + .045), (.008, .34, .012), 0, **CH)
    for sg in (1, -1):
        g.tube([(sg * (flanc(S, B, W_, y, z) + .014), y, z) for y, z in ligne([(1.20, .15), (1.12, -.30), (.85, -.60), (.52, -.58), (.30, -.25), (.24, .35)], 34)], .022, 8, **CH)
        phare(g, S, B, W_, sg, [(.93, zf - .40), (.90, zf - .12), (.55, zf - .09), (.60, zf - .26)], [([(u, zf - .14 - max(0, u - .7) * .4), (u, zf - .24 - max(0, u - .7) * .3)], .016) for u in (.64, .72, .80, .87)])
L['titan'] = dict(SUP, z=(-2.30, 2.25), W=1.03, axles=[1.38, -1.34], two='#101a33', belt=[(-2.3, .88), (-1.34, .97), (-.5, .90), (.7, .86), (1.38, .88), (1.9, .80), (2.25, .66)], crown=.03, gh=dict(z=(1.05, .22, -.55, -1.75), h=1.22, wt=.56), pillars=[-.46], rim='dix', seat='#c9a06a', extra=x_titan,
    front=dict(lamp='fin', ly=.66, lx=.76, size=(.10, .03), grille=(.30, .06), bars=1, bc='#2b2d30', gy=-.34), rear=dict(size=(.50, .03), y=.78, x=.5), bumper=.34, ply=.10)
def x_limo(g, S, B, W_):
    zr, zf = S['z']; w = S['W']
    for i in range(15): g.box(((i - 7) * .052, .66, zf + .055), (.017, .52, .03), .005, **CH)
    g.box((0, .94, zf + .02), (.88, .05, .10), .015, **CH); g.box((0, .37, zf + .02), (.88, .05, .10), .015, **CH); g.box((.42, .66, zf + .02), (.045, .58, .10), .012, **CH); g.box((-.42, .66, zf + .02), (.045, .58, .10), .012, **CH)
    g.prof([(zf - 2.4, B(zf - 2.4) + .055), (zf - .05, B(zf - .05) + .02), (zf - .05, B(zf - .05) + .05), (zf - 2.4, B(zf - 2.4) + .075)], .035, .006, **CH); g.prof([(zf - .10, .98), (zf + .02, .97), (zf - .05, 1.10)], .02, .004, **CH)
    for sg in (1, -1):
        for y, r in ((.44, .013), (.86, .010)): g.tube([(sg * (W_(z) * (.985 if y < .6 else 1.004) + .006), y, z) for z in np.linspace(zr + .25, zf - .35, 26) if y > .6 or min(abs(z - a) for a in S['axles']) > .5], r, 5, **CH) if y > .6 else g.box((sg * w * .985, .37, -.02), (.03, .05, 2.9), .012, **CH)
        drl(g, S, sg, [(.62, .86, zf + .02), (.78, .84, zf - .03), (.92, .78, zf - .22), (.96, .70, zf - .42)], .014)
        # jupes d'ailes : roues arrière presque cachées
        a = S['axles'][1]; g.prof([(a + .478 * math.cos(t), .42 + .478 * math.sin(t)) for t in np.linspace(0, math.pi, 21)], .02, .004, x=sg * (w * .985 + .022), **P2); g.tube([(sg * (w * .985 + .034), .42 + .47 * math.sin(t), a + .47 * math.cos(t)) for t in np.linspace(.05, math.pi - .05, 21)], .006, 4, **BLK)
    g.box((0, S['rear']['y'], zr - .03), (w * 1.6, .02, .03), .006, **RED); g.box((0, .40, zr - .06), (w * 1.7, .05, .08), .02, **CH)
L['souveraine'] = dict(z=(-3.1, 3.05), W=1.04, wheel=.42, ww=.26, axles=[2.05, -1.95], sill=.27, round=.55, nose=.12, belt=[(-3.1, .86), (-2.2, 1.0), (-.5, 1.03), (.8, 1.03), (2.0, 1.02), (3.05, .95)], crown=.05, crease=1, flare=.025, gh=dict(z=(.80, .05, -1.45, -2.55), h=1.46, wt=.62), pillars=[-.58], door=(-.54, .62), seams=[.62, -.56, -1.55], handles=[-.40, -.70], seats=[-.20, -1.25], seat='#d9c7a4', rim='plein', trim='#e2e4e6', bump='peint', extra=x_limo,
    front=dict(lamp='rect', ang=.3, ly=.76, lx=.74, size=(.26, .07), grille=(.82, .54), gy=-.10, bars=1, bc='#0b0c0d'), rear=dict(size=(.30, .06), y=.78, x=.66), bumper=.40, ply=.16)
for n, S in L.items():
    if want(n): car(n, S)

# ---------------------------------------------------------------- moto marine
def jetski():
    g = Geo(); W1 = dict(col='#f1f2f3', rough=.25)
    g.loft([(-1.55, .02, .46, .16, .5), (-1.2, 0, .52, .20, .55), (-.2, 0, .56, .23, .6), (.7, .03, .48, .22, .7), (1.25, .12, .30, .17, .8), (1.62, .21, .06, .06, 1)], 20, **W1)
    g.loft([(-1.50, .19, .48, .05, .5), (-1.0, .20, .55, .06, .5), (-.2, .20, .57, .06, .5), (.6, .22, .52, .07, .6), (1.2, .27, .34, .07, .8), (1.60, .27, .08, .04, 1)], 20, **P2)
    g.loft([(-.35, .28, .20, .12, .7), (.05, .36, .24, .22, .7), (.45, .42, .30, .27, .7), (.85, .40, .29, .22, .75), (1.25, .33, .20, .12, .85), (1.52, .28, .07, .04, 1)], 18, **P2)
    g.loft([(-1.32, .46, .14, .05, .7), (-1.15, .50, .20, .09, .7), (-.75, .51, .20, .09, .7), (-.60, .47, .18, .08, .7), (-.25, .48, .18, .09, .7), (.10, .55, .13, .08, .7), (.22, .58, .07, .05, .8)], 16, col='#1a1b1e', rough=.75)
    g.loft([(-1.30, .33, .20, .14, .6), (-.7, .34, .22, .16, .6), (0, .36, .22, .18, .6)], 14, **dict(P2))
    for sg in (1, -1):
        g.prof([(-1.45, .16), (-.0, .16), (.35, .34), (.30, .40), (-.05, .26), (-1.45, .26)], .07, .02, x=sg * .50, **BLK); g.box((sg * .36, .245, -.55), (.18, .02, 1.5), .006, **MAT); g.prof([(.55, .36), (1.15, .30), (1.0, .42), (.62, .50)], .015, .004, x=sg * .285, **BLK)
        g.box((sg * .30, .34, 1.02), (.03, .05, .3), .01, **LED) if False else None
    st = Geo(); st.tube([(.40, .86, .20), (.24, .87, .32), (0, .83, .36), (-.24, .87, .32), (-.40, .86, .20)], .018, 8, **MAT); g.join(st)
    for sg in (1, -1): g.cyl((sg * .28, .872, .29), (sg * .42, .86, .19), .024, n=8, **MAT); g.join(Geo().box((0, 0, 0), (.13, .07, .02), .012, col='#9fb0bb', rough=.06, metal=1), ry(sg * -.2), (sg * .33, .70, .72))
    g.loft([(.30, .70, .10, .10, .8), (.45, .74, .13, .11, .8), (.62, .70, .15, .09, .8)], 12, **BLK); g.prof([(.55, .66), (.80, .62), (.60, .92), (.57, .92)], .34, .01, col='#20262b', rough=.08, metal=.2)
    g.cyl((0, .03, -1.50), (0, .03, -1.68), .085, .07, n=14, col='#33363a', rough=.4, metal=.8); g.box((0, .30, -1.44), (.7, .03, .28), .01, **MAT); g.text('SB', .20, .012, m=ry(math.pi / 2), at=(.575, .10, -.7), **BLK); g.text('SB', .20, .012, m=ry(-math.pi / 2), at=(-.575, .10, -.7), **BLK)
    pk.mesh('jetski', g, ao=30, dist=.7, ground=False, meta={'len': [-1.6, 1.62], 'w': .55, 'h': .9, 'seat': [0, .57, -.42], 'seat2': [0, .60, -.95], 'boat': 1, 'pose': 'moto', 'tire': [0, .1, -1.7]})

# ---------------------------------------------------------------- hélicoptère : cabine vitrée, rotor à cinq pales, rotor de queue caréné
def heli():
    g = Geo(); gl = Geo(); y0 = 1.55; YL = dict(P2); BK = dict(BLK, rough=.25)
    secs = [(3.10, 1.12, .05, .05, 1), (3.02, 1.14, .30, .22, .95), (2.80, 1.20, .52, .40, .9), (2.40, 1.33, .72, .60, .85), (1.9, 1.48, .83, .78, .8), (1.3, 1.58, .88, .90, .75), (.75, 1.62, .90, .95, .72), (.70, 1.62, .90, .95, .72), (.2, 1.62, .90, .95, .72), (-.40, 1.62, .90, .95, .72), (-.46, 1.62, .90, .95, .72), (-1.1, 1.64, .88, .92, .72), (-1.6, 1.72, .76, .80, .75), (-2.1, 1.88, .50, .56, .85), (-2.6, 2.00, .32, .36, .95)]
    def pick(z, a):
        up = 12 < a < 168; mont = abs(z - .72) < .04 or abs(z + .43) < .04; low = a > 200 and a < 340
        if z > 1.05: return (gl, GLS) if (up and not 86 < a < 94) or (z > 2.2 and (a < 24 or a > 336 or 156 < a < 204)) else BK if not low else YL
        if z > -1.35 and not mont and (12 < a < 58 or 122 < a < 168): return (gl, GLS)
        if up and z > -1.2: return BK
        return BK if (z < -1.2 and (a < 36 or 144 < a < 192 or a > 340)) else YL
    g.loft(secs[::-1], 32, pick=lambda z, a: pick(z, a), **YL)
    # capot moteur, poutre de queue, dérive et carénage
    g.loft([(-2.5, 2.42, .30, .20, .8), (-1.9, 2.58, .46, .30, .7), (-1.0, 2.70, .52, .34, .65), (.1, 2.72, .46, .32, .65), (.6, 2.62, .28, .18, .8)], 18, **BK); g.cyl((0, 2.95, -.35), (0, 3.28, -.35), .13, .09, n=14, **MAT)
    for sg in (1, -1): g.join(Geo().lathe([(-.25, .13), (.15, .15), (.15, .11), (-.1, .10), (-.1, .001)], 16, 'z', col='#4a4744', rough=.5, metal=.8), ry(math.pi + sg * .35), (sg * .34, 2.62, -2.0)); g.box((sg * .50, 2.66, -.55), (.06, .22, .5), .02, col='#050506', rough=.9)
    def tb(z, a): return YL if z > -4.9 or z < -5.6 else BK
    g.loft([(-6.6, 2.32, .10, .13, .9), (-5.4, 2.24, .15, .19, .95), (-4.0, 2.12, .21, .26, .95), (-2.5, 2.02, .32, .36, .95)], 16, pick=tb, **YL)
    c = np.array((0, 2.45, -7.05)); R = .62; ring = Geo().lathe([(-.14, R), (-.17, R + .06), (-.12, R + .17), (.12, R + .17), (.17, R + .06), (.14, R), (-.14, R)], 36, 'x', **YL); g.join(ring, None, c)
    g.prof([(-7.55, 3.0), (-6.70, 2.95), (-7.55, 4.05), (-8.05, 4.05), (-7.85, 3.1)], .13, .04, **YL); g.prof([(-7.55, 1.95), (-6.85, 1.85), (-7.45, 1.45), (-7.75, 1.45)], .10, .03, **YL)
    for i in range(5): a = i / 5 * 6.283 + .3; g.cyl(c + [-.05, 0, 0], c + [-.05, math.cos(a) * R, math.sin(a) * R], .022, n=5, caps=False, **MAT)
    for sg in (1, -1): g.prof([(-5.55, 2.22), (-5.05, 2.22), (-5.05, 2.27), (-5.55, 2.27)], .95, .01, x=sg * .55, **YL); g.prof([(-5.75, 2.05), (-5.0, 2.15), (-5.15, 2.62), (-5.70, 2.62)], .04, .01, x=sg * 1.03, **BK)
    # patins, marches, projecteur, gyrophares
    for sg in (1, -1):
        g.tube([(sg * 1.05, .30, 2.35), (sg * 1.05, .12, 2.15), (sg * 1.05, .06, 1.9), (sg * 1.05, .06, -1.55)], .045, 10, **MAT); g.tube([(sg * 1.02, .24, .3), (sg * 1.12, .24, .3), (sg * 1.12, .24, -.6), (sg * 1.02, .24, -.6)], .02, 6, **MAT)
        for z in (1.25, -1.0): g.tube([(sg * 1.05, .06, z), (sg * .92, .42, z), (sg * .55, .74, z), (0, .80, z)], .04, 8, **MAT)
        for z in (.72, -.43): g.box((sg * .915, 1.25, z - .1), (.03, .04, .16), .01, **CH)
    g.join(Geo().lathe([(0, .13), (.06, .10), (.08, .001)], 16, 'z', **LED), rx(.5), (0, .78, 2.55)); g.cyl((0, .66, -.8), (0, .60, -.8), .05, n=10, **RED)
    # intérieur
    for x in (.40, -.40):
        for z in (1.25, .1): g.box((x, .95, z), (.50, .16, .5), .05, 2, col='#4a4037', rough=.85); g.join(Geo().box((0, .34, 0), (.48, .72, .13), .05, 2, col='#4a4037', rough=.85), rx(-.15), (x, .97, z - .26))
    g.box((0, .86, .5), (1.5, .06, 3.0), .01, **MAT); g.prof([(2.05, .95), (2.35, 1.0), (2.20, 1.42), (1.98, 1.38)], 1.1, .03, **MAT); g.cyl((.40, .95, 1.62), (.40, 1.30, 1.55), .02, n=6, **MAT)
    for sg in (1, -1): g.text('BENIN AIR', .34, .012, m=ry(sg * math.pi / 2), at=(sg * .885, 1.02, .15) if False else (sg * .895, 1.10, -.55), **BK)
    seat = [.40, 1.02, 1.20]; mt = {'len': [-3.2, 3.0], 'w': 1.05, 'h': 3.1, 'seat': seat, 'seat2': [-.40, 1.02, 1.2], 'fly': 'heli', 'rotor': [0, 3.24, -.35], 'fan': c.tolist(), 'queue': -7.4}
    pk.mesh('heli', g, ao=22, dist=1.6, occ=gl, meta=mt); pk.mesh('heli_vitre', gl)
    r = Geo(); r.lathe([(-.06, .001), (-.06, .20), (.05, .16), (.10, .001)], 18, 'y', col='#33363a', rough=.4, metal=.7)
    for i in range(5):
        b = Geo(); b.cyl((0, 0, .1), (0, 0, .75), .045, n=8, **MAT); b.prof([(.7, -.012), (4.9, -.05), (5.1, -.05), (5.1, -.035), (4.9, -.03), (.7, .012)], .26, .004, **MAT); b.box((0, -.041, 4.95), (.262, .022, .30), .004, col='#e8c21a', rough=.5); r.join(b, ry(i / 5 * 2 * math.pi))
    pk.mesh('heli_rotor', r); f = Geo(); f.lathe([(-.09, .001), (-.09, .10), (.06, .13), (.12, .001)], 14, 'x', **MAT)
    for i in range(9): b = Geo(); b.join(Geo().box((0, .34, 0), (.02, .48, .11), .004, col='#8c9196', rough=.4, metal=.7), ry(.6)); f.join(b, rx(i / 9 * 2 * math.pi))
    pk.mesh('heli_fan', f)

# ---------------------------------------------------------------- avions
def avion(name, L_, R, wing, sweep, tint, eng, txt, deck):
    """Fuselage lissé, voilure en flèche, moteurs, train, hublots, marquage."""
    g = Geo(); gl = Geo(); y = deck; W1 = dict(col='#f4f5f6', rough=.22, metal=.15); T1 = dict(P2) if tint else dict(col='#0f7a4a', rough=.25); GR = dict(col='#c9cdd1', rough=.35, metal=.5); h = L_ / 2
    S = [(h, -.22, .03, .03), (h - .006 * L_, -.21, .17, .16), (h - .022 * L_, -.17, .38, .35), (h - .05 * L_, -.09, .63, .59), (h - .085 * L_, -.02, .82, .82), (h - .125 * L_, .02, .95, .95), (h - .17 * L_, .02, 1, 1), (h - .20 * L_, .02, 1, 1), (.1 * L_, .02, 1, 1), (-.1 * L_, .02, 1, 1), (-.22 * L_, .02, 1, 1), (-.32 * L_, .10, .90, .88), (-.42 * L_, .32, .52, .52), (-.485 * L_, .52, .16, .16)]
    zs = []; K = lambda i: [(s[0], s[i]) for s in S[::-1]]
    for z in sorted({s[0] for s in S} | set(np.linspace(-.485 * L_, h, 34))): zs.append((z, y + lerpk(K(1), z) * R, lerpk(K(2), z) * R, lerpk(K(3), z) * R, 1))
    zc = h - .085 * L_
    def pick(z, a):
        if abs(z - zc) < (.024 if L_ < 20 else .017) * L_ and (34 < a < 84 or 96 < a < 146): return (gl, GLS)
        if a > 200 and a < 340: return dict(GR)
        return T1 if (z < -.30 * L_ or 190 < a <= 200 or 340 <= a < 350) else W1
    g.loft(zs, 36, pick=pick, **W1)
    def ail(zr, c0, c1, span, sw, yy, dih, th, k, tip=None, x0=0):
        for sg in (1, -1):
            P = []; n = 8
            for i in range(n):
                t = i / (n - 1); c = c0 + (c1 - c0) * t; z = zr - sw * t; x = x0 + (span - x0) * t; yv = yy + dih * t; q = th * c
                P += [(sg * x, yv - q * .1, z + c * .5), (sg * x, yv + q * .5, z + c * .25), (sg * x, yv + q * .35, z - c * .2), (sg * x, yv, z - c * .5), (sg * x, yv - q * .4, z - c * .1), (sg * x, yv - q * .45, z + c * .3)]
            F = []
            for i in range(n - 1):
                for j in range(6): f = (i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j); F.append(f if sg > 0 else f[::-1])
            F.append(tuple(range((n - 1) * 6, n * 6))[::-1 if sg > 0 else 1]); g.add(P, F, **k)
            if tip: q = np.array(P[-6:]).mean(0); g.prof([(-c1 * .5, 0), (c1 * .4, 0), (-c1 * .15, tip), (-c1 * .55, tip)], .05, .012, m=rz(-sg * .25), at=q, **T1)
    ail(.02 * L_, .24 * L_, .07 * L_, wing, sweep, y - R * .62, wing * .09, .11, dict(GR, metal=.35), tip=.09 * L_)
    ty = y + R * (2.55 if eng == 'queue' else .75); fz = -.40 * L_
    g.prof([(fz + .10 * L_, y + R * .7), (fz - .075 * L_, y + R * .75), (fz - .125 * L_, y + R * 2.65), (fz - .045 * L_, y + R * 2.65)], R * .16, .05, **T1)
    ail(fz - .07 * L_ if eng == 'queue' else fz - .02 * L_, .10 * L_, .05 * L_, wing * .38, .05 * L_, ty, .1, .09, W1 if eng != 'queue' else T1, x0=0)
    def moteur(x, yy, z, r, l):
        g.join(Geo().lathe([(-l * .5, r * .45), (-l * .5, r * .60), (-l * .25, r * .85), (l * .2, r), (l * .45, r * .95), (l * .5, r * .84), (l * .4, r * .78), (l * .25, r * .74)], 26, 'z', **W1).lathe([(l * .455, r * .955), (l * .505, r * .84), (l * .44, r * .79)], 26, 'z', **CH).lathe([(l * .3, r * .74), (l * .3, r * .2), (l * .42, .001)], 24, 'z', col='#2a2c30', rough=.4, metal=.7).lathe([(-l * .49, r * .44), (-l * .66, .001)], 16, 'z', col='#4a4744', rough=.4, metal=.8), None, (x, yy, z))
    for sg in (1, -1):
        if eng == 'queue': moteur(sg * R * 1.62, y + R * .42, -.25 * L_, R * .46, .17 * L_); g.box((sg * R * 1.1, y + R * .42, -.25 * L_), (R * .5, R * .10, .09 * L_), .02, **W1)
        else: moteur(sg * wing * .36, y - R * .98, .09 * L_, R * .52, .13 * L_); g.box((sg * wing * .36, y - R * .52, .04 * L_), (.12, R * .36, .10 * L_), .02, **W1)
        n = 9 if eng == 'queue' else 34; z0, z1 = (-.12 * L_, .20 * L_) if eng == 'queue' else (-.27 * L_, .34 * L_)
        for i in range(n): z = z0 + (z1 - z0) * i / (n - 1); w = .34 if eng == 'queue' else .26; g.join(Geo().box((0, 0, 0), (.02, w * 1.3, w), .009, 1, col='#11181d', rough=.08, em=5 if eng != 'queue' else 0), rz(sg * .22), (sg * (R * .975 + .006), y + R * .24, z))
        # train
        r = R * .30; zx = -.03 * L_; xx = sg * R * (1.1 if eng == 'queue' else 1.5); g.cyl((xx, r, zx), (xx, y - R * .6, zx), .055 + R * .02, n=8, **GR)
        for o in (-.13, .13): g.join(wheel(r, .16, 'acier'), None, (xx + o * (1 + R * .3), r, zx))
        g.box((sg * (wing - .05), y - R * .62 + wing * .09, .02 * L_ - sweep + .035 * L_), (.10, .05, .12), .02, col=['#c01515', '#15a04a'][sg > 0], rough=.2, em=6)
        g.text(txt, R * .42, .012, m=ry(sg * math.pi / 2), at=(sg * (R * .93), y + R * .60, .10 * L_), **dict(col='#0f2f57', rough=.4)) if eng != 'queue' else g.text(txt, R * .3, .012, m=ry(sg * math.pi / 2), at=(sg * R * 1.0, y - R * .12, .22 * L_), **dict(col='#22252a', rough=.4))
    r = R * .24; zn = .36 * L_; g.cyl((0, r, zn), (0, y - R * .7, zn), .05 + R * .015, n=8, **GR); [g.join(wheel(r, .12, 'acier'), None, (o, r, zn)) for o in (-.10, .10)]
    # porte et contour
    zd = .265 * L_ if eng == 'queue' else .36 * L_; g.tube([(R * math.cos(t) * 1.004, y + .02 * R + R * math.sin(t) * 1.004, zd + d) for t, d in [(-.35, -.4), (.75, -.4), (.75, .4), (-.35, .4)]], .014, 4, closed=True, **BLK)
    mt = {'len': [-.42 * L_, .48 * L_], 'w': R * 1.2 if eng == 'queue' else R, 'h': y + R * 2.6, 'seat': [R * .38, y - R * .52, zc - .9], 'fly': 'jet', 'aile': wing, 'sol': 0, 'bout': [wing, y - R * .62 + wing * .09, .02 * L_ - sweep]}
    pk.mesh(name, g, ao=16, dist=2.4 if eng == 'queue' else 5, meta=mt); pk.mesh(name + '_vitre', gl)

# ---------------------------------------------------------------- char léger
def char():
    OL = dict(col='#ffffff', rough=.72, metal=.15, tint=1); DK = dict(col='#23251f', rough=.85, metal=.3); g = Geo()
    g.prof([(-2.75, .62), (-2.45, .42), (2.05, .42), (2.72, .92), (1.75, 1.34), (.2, 1.42), (-2.6, 1.42), (-2.85, 1.2)], 1.90, .02, **OL)
    g.prof([(-2.85, 1.02), (2.35, 1.02), (2.62, 1.12), (1.75, 1.30), (-2.7, 1.30)], 3.0, .02, **OL)
    for sg in (1, -1):
        x = sg * 1.24; Rw = .31; zs = np.linspace(-1.75, 1.55, 6)
        for z in zs: g.join(Geo().lathe([(-.13, .10), (-.13, Rw * .8), (-.15, Rw), (.15, Rw), (.13, Rw * .8), (.10, Rw * .72), (.05, Rw * .4), (.12, Rw * .3), (.12, .001)], 20, 'x', **OL) if sg > 0 else Geo().lathe([(.13, .10), (.13, Rw * .8), (.15, Rw), (-.15, Rw), (-.13, Rw * .8), (-.10, Rw * .72), (-.05, Rw * .4), (-.12, Rw * .3), (-.12, .001)][::1], 20, 'x', **OL), None, (x, .37, z))
        for z, y, r in ((2.28, .68, .26), (-2.42, .66, .28)): g.cyl((x - .14, y, z), (x + .14, y, z), r, n=16, **DK); g.cyl((x + sg * .13, y, z), (x + sg * .17, y, z), r * .45, n=10, **OL)
        # chenille : maillons le long du contour
        ct = [(-2.72, .70), (-2.62, .90), (-2.42, .96), (0, .90), (2.28, .96), (2.48, .86), (2.55, .68), (2.42, .48), (1.75, .06), (1.4, .03), (-1.8, .03), (-2.1, .06), (-2.62, .50)]
        pts = []; 
        for i in range(len(ct)):
            a, b = np.array(ct[i]), np.array(ct[(i + 1) % len(ct)]); n = max(1, round(np.linalg.norm(b - a) / .155)); pts += [a + (b - a) * j / n for j in range(n)]
        for i, q in enumerate(pts): d = pts[(i + 1) % len(pts)] - pts[i - 1]; ang = math.atan2(d[1], d[0]); g.join(Geo().box((0, 0, 0), (.36, .045, .135), .008, **DK).box((0, .03 * 1, 0), (.36, .03, .04), 0, **DK), rx(-ang), (x, q[1], q[0]))
        g.prof([(-2.75, .70), (2.3, .70), (2.55, 1.05), (-2.85, 1.05)], .05, .012, x=sg * 1.47, **OL)
        for z in (-1.9, -.7, .5, 1.6): g.box((sg * 1.50, .87, z), (.015, .32, .02), 0, **DK)
        g.box((sg * 1.18, 1.38, -1.2), (.5, .16, 1.5), .03, **OL); g.box((sg * 1.0, 1.10, 2.42), (.22, .14, .12), .03, **DK); g.join(Geo().lathe([(0, .055), (.03, .001)], 12, 'z', **LED), None, (sg * 1.0, 1.10, 2.485)); g.box((sg * 1.05, 1.12, -2.86), (.14, .08, .04), .01, **RED)
        for i in range(4): g.box((sg * .55, 1.435, -2.45 + i * .2), (.7, .02, .10), .004, **DK)
    g.cyl((0, 1.36, -.1), (0, 1.48, -.1), 1.0, n=36, **OL); g.box((.45, 1.36, 1.2), (.55, .06, .5), .02, **OL); [g.box((.30 + i * .15, 1.42, 1.38), (.10, .07, .06), .01, **GLS) for i in range(3)]
    for a, b in ((-.9, -.5), (.4, .9)): g.tube([(a, .70, 2.60), ((a + b) / 2, .66, 2.76), (b, .70, 2.60)], .035, 6, **DK)
    # support de route du canon, comme sur la photo
    for sg in (1, -1): g.cyl((sg * .32, 1.05, 2.36), (sg * .10, 1.62, 2.52), .035, n=6, **OL)
    pk.mesh('char', g, ao=20, dist=1.4, meta={'len': [-2.85, 2.7], 'w': 1.5, 'h': 2.3, 'axles': [1.6, -1.7], 'r': .35, 'track': 1.24, 'seat': [0, 1.0, .2], 'char': 1, 'tourelle': [0, 1.48, -.1], 'canon': [0, .36, 1.05], 'bouche': 4.35})
    t = Geo(); prof = [(1.05, .30), (.80, .78), (.45, 1.02), (-.2, 1.10), (-.9, 1.06), (-1.45, .80), (-1.55, .55)]; lo = []; hi = []
    P = []; n = len(prof); F = []
    for z, w in prof: P += [(w, 0.02, z), (w * .98, .30, z - .03), (w * .72, .64, z * .80 - .08)]
    P += [(-x, y, z) for x, y, z in P]; m = n * 3
    for i in range(n - 1):
        for j in (0, 1): f = (i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3); F += [f[::-1], tuple(q + m for q in f)]
        F.append((i * 3 + 2, i * 3 + 2 + m, i * 3 + 5 + m, i * 3 + 5)[::-1])
    F += [(0, m, m + 1, 1), (1, m + 1, m + 2, 2)]; e = (n - 1) * 3; F += [(e, e + 1, e + m + 1, e + m), (e + 1, e + 2, e + m + 2, e + m + 1)]; F = [f for f in F]
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]; [bm.faces.new([vs[i] for i in f]) for f in F]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.025, segments=2, affect='EDGES', profile=.5); bm.verts.index_update(); t.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], **OL); bm.free()
    t.cyl((.42, .60, -.25), (.42, .80, -.25), .30, n=20, **OL); t.cyl((.42, .80, -.25), (.42, .84, -.25), .26, n=20, **OL); [t.box((.42 + .27 * math.cos(a), .74, -.25 + .27 * math.sin(a)), (.07, .07, .07), .01, **GLS) for a in np.arange(8) * .785]; t.cyl((-.40, .60, -.15), (-.40, .70, -.15), .25, n=20, **OL)
    t.box((0, .33, -1.62), (1.3, .34, .30), .04, **OL); t.cyl((-.62, .55, -1.2), (-.66, 2.4, -1.35), .012, .005, n=5, **DK); t.box((-.40, .84, -.02), (.07, .09, .34), .01, **DK); t.cyl((-.40, .86, .1), (-.40, .86, .75), .016, n=8, **DK)
    for sg in (1, -1):
        for i in range(3): t.cyl((sg * (.86 + i * .02), .34, .55 - i * .13), (sg * (1.06 + i * .02), .44, .70 - i * .13), .045, n=10, **DK)
    pk.mesh('char_tourelle', t, ao=20, dist=.8, ground=False); c = Geo()
    c.loft([(-.35, 0, .34, .24, .5), (.10, 0, .30, .20, .5), (.22, 0, .17, .15, .7)], 16, **OL); c.cyl((0, 0, .1), (0, 0, 2.9), .085, .075, n=18, **OL); c.cyl((0, 0, 1.55), (0, 0, 2.1), .115, n=18, **OL); c.cyl((0, 0, 2.9), (0, 0, 3.12), .105, n=18, **OL); c.cyl((0, 0, 3.12), (0, 0, 3.125), .06, n=14, col='#050505'); [c.box((sg * .09, 0, 3.0), (.05, .06, .10), .008, **DK) for sg in (1, -1)]
    pk.mesh('char_canon', c); r = Geo(); r.lathe([(-.16, .05), (.10, .05), (.22, .02), (.26, .001)], 12, 'z', col='#b98d3a', rough=.3, metal=1); pk.mesh('obus', r)

# ---------------------------------------------------------------- fusée Space B et sa tour
def fusee():
    WH = dict(col='#eef0f0', rough=.38, metal=.1); GY = dict(col='#9aa0a4', rough=.4, metal=.6); OR = dict(col='#d8892b', rough=.5); NV = dict(col='#10264f', rough=.4); g = Geo(); D = 1.35; b = 2.2
    g.lathe([(b, .001), (b, D * .80), (b + 1.0, D * .80), (b + 1.2, D), (b + 17, D), (b + 17.6, D * 1.12), (b + 19.5, D * 1.12), (b + 19.7, D * .98), (b + 20.0, D * .98)], 44, 'y', **WH)
    for y in (b + 6, b + 11.5, b + 16.8): g.lathe([(y - .06, D + .012), (y, D + .035), (y + .06, D + .012)], 44, 'y', **GY)
    g.lathe([(b + 17.62, D * 1.135), (b + 18.0, D * 1.135)], 44, 'y', **OR); g.lathe([(b + 1.2, D * 1.015), (b + 2.2, D * 1.015)], 44, 'y', **OR)
    y1 = b + 20.0; [g.cyl((math.cos(a) * D * .95, y1, math.sin(a) * D * .95), (math.cos(a + s * .39) * D * .95, y1 + 1.1, math.sin(a + s * .39) * D * .95), .045, n=5, **GY) for a in np.arange(8) * .7854 for s in (1, -1)]
    g.lathe([(y1 + 1.1, D * .4), (y1 + 1.1, D), (y1 + 1.3, D * 1.02), (y1 + 5.2, D * 1.02), (y1 + 5.6, D * 1.16), (y1 + 8.0, D * 1.16), (y1 + 9.6, D * .92), (y1 + 10.8, D * .52), (y1 + 11.4, D * .18), (y1 + 11.6, .001)], 44, 'y', **WH); g.lathe([(y1 + 5.64, D * 1.175), (y1 + 5.95, D * 1.175)], 44, 'y', **NV); g.cyl((0, y1 + 11.5, 0), (0, y1 + 12.6, 0), .05, .02, n=6, **GY)
    for sg in (1, -1): g.join(Geo().prof([(-.24, -.40), (.24, -.40), (.24, .35), (.14, .5), (-.14, .5), (-.24, .35)], .03, .008, **BLK), ry(math.pi / 2 * 0), (sg * D * 1.16, y1 + 6.9, 0))
    # quatre propulseurs coniques
    for i in range(4):
        q = Geo(); L_ = 14.2; q.lathe([(0, .001), (0, 1.12), (.9, 1.18), (1.1, 1.20), (3.2, 1.12), (9, .74), (12.6, .40), (13.8, .16), (L_, .001)], 32, 'y', **WH); q.lathe([(1.12, 1.212), (1.75, 1.187)], 32, 'y', **OR); q.lathe([(3.2, 1.125), (3.3, 1.12)], 32, 'y', **GY); q.lathe([(8.9, .755), (9.05, .745)], 32, 'y', **GY)
        for k in range(4): a = k * 1.571 + .785; q.join(Geo().lathe([(-.95, .36), (-.7, .32), (-.2, .17), (0, .14)], 16, 'y', col='#5d5a57', rough=.35, metal=.9), None, (math.cos(a) * .52, 0, math.sin(a) * .52))
        q.prof([(-.02, .3), (.9, .1), (.9, .4), (0, 2.2)], .06, .01, at=(0, 0, 1.1), **GY); a = i * math.pi / 2 + math.pi / 4; tl = math.atan2(D + 1.12 - D - .10, L_); g.join(q, ry(a) @ rx(-tl), (math.sin(a) * (D + 1.10), b - .2, math.cos(a) * (D + 1.10)))
    for k in range(4): a = k * 1.571; g.join(Geo().lathe([(-1.1, .40), (-.8, .36), (-.2, .19), (0, .15)], 16, 'y', col='#5d5a57', rough=.35, metal=.9), None, (math.cos(a) * .52, b, math.sin(a) * .52))
    # SPACE B : lettres galbées sur le corps, empilées de haut en bas, sur deux faces
    def face(a0, r):
        def f(q): a = a0 + q[0] / r; return (math.sin(a) * (r + .02 + q[2]), q[1], math.cos(a) * (r + .02 + q[2]))
        return f
    for a0 in (0, math.pi):
        for i, ch in enumerate('SPACE B'):
            if ch != ' ': yy = b + 16.2 - i * .0 - i * 1.62; g.text(ch, 1.95, .03, fn=lambda q, yy=yy, a0=a0: np.array(face(a0, D)(q)) + [0, yy, 0], bold=.018, cut=.4, **NV)
        g.text('SPACE B', .62, .03, fn=lambda q, a0=a0: np.array(face(a0, D * 1.02)(q)) + [0, y1 + 3.3, 0], cut=.4, **NV)
    for a0 in (math.pi / 2, -math.pi / 2):
        for w, c in enumerate(('#0f8a4d', '#f0c419', '#c8202a')): g.add([face(a0, D)((x, y, .012)) for x, y in ((-.75 + w * .5, b + 14.4), (-.25 + w * .5, b + 14.4), (-.25 + w * .5, b + 15.4), (-.75 + w * .5, b + 15.4))], [(0, 1, 2, 3)], col=c, rough=.45)
    pk.mesh('fusee', g, ao=16, dist=3, ground=False, meta={'bas': b})
    # pas de tir
    s = Geo(); CO = dict(col='#b9b4a8', rough=.9); ST = dict(col='#c9553a', rough=.6, metal=.3); SG = dict(col='#8d9499', rough=.5, metal=.5)
    s.prof([(-13, 0), (13, 0), (11.5, 1.2), (-11.5, 1.2)], 26, .05, **CO); s.box((0, 1.22, 0), (7.5, .06, 7.5), 0, col='#2a2826', rough=.95); s.box((0, 1.23, 9), (6, .05, 9), 0, col='#3a3632', rough=.95)
    for i in range(4): a = i * math.pi / 2; c, q = math.cos(a), math.sin(a); s.cyl((c * 4.4, 1.2, q * 4.4), (c * 3.4, 2.9, q * 3.4), .22, n=8, **SG); s.box((c * 3.6, 3.0, q * 3.6), (.8 + abs(c) * .8, .3, .8 + abs(q) * .8), .04, **SG)
    s.lathe([(2.7, 3.9), (2.7, 4.5), (3.1, 4.5), (3.1, 3.9), (2.7, 3.9)], 32, 'y', **SG)
    T = np.array((-6.6, 0, 0)); s.treillis(T + [0, 1.2, 0], T + [0, 35, 0], 3.4, 2.6, 13, .11, **ST)
    for y in (8, 14.5, 21, 28.2): s.box(T + [2.4, y, 0], (3.6, .14, 1.3), .02, **SG); s.box(T + [0, y, 0], (3.6, .12, 3.6), .02, **SG); [s.cyl(T + [1.4 + i * .9, y, z], T + [1.4 + i * .9, y + 1, z], .025, n=4, **ST) for i in range(4) for z in (.62, -.62)]; [s.cyl(T + [.6, y + 1, z], T + [4.1, y + 1, z], .025, n=4, **ST) for z in (.62, -.62)]
    for i in range(26): t = (i % 13) / 13; s.box(T + [-.9 + (t * 1.8 if i // 13 % 2 == 0 else 1.8 - t * 1.8), 1.3 + i * 1.28, 1.1], (.5, .05, .7), 0, **SG)
    s.box(T + [0, 35.3, 0], (3.2, .3, 3.2), .05, **ST); s.cyl(T + [0, 35.4, 0], T + [0, 41, 0], .07, .02, n=6, **SG)
    for x, z in ((11, 11), (-11, 11), (11, -11), (-11, -11)): s.treillis((x, 0, z), (x, 30, z), 1.3, .5, 9, .05, **SG); s.box((x * .985, 29.6, z * .985), (1.0, .7, 1.0), .05, col='#fff3d0', rough=.2, em=6); s.cyl((x, 30, z), (x, 35, z), .04, .01, n=5, **SG)
    s.box((9.5, 1.9, -6), (3.2, 1.6, 4.6), .06, **CO); s.box((7.86, 2.1, -6), (.06, .6, 3.4), .01, **GLS); [s.cyl((x, 1.2, z), (x, 2.2, z), .05, n=5, **ST) for x, z in ((3.6, 11.8), (-3.6, 11.8), (12, 3.6), (12, -2.6))]
    pk.mesh('pas_tir', s, ao=12, dist=5)
JOB = {'jetski': jetski, 'heli': heli, 'jet': lambda: avion('jet', 14.5, .98, 7.4, 3.2, 1, 'queue', 'SB-229', 1.62), 'ligne': lambda: avion('ligne', 36, 1.95, 16.5, 7.5, 0, 'aile', 'AIR COTONOU', 3.55), 'char': char, 'fusee': fusee}
for n, f in JOB.items():
    if want(n): f()
if __name__ == '__main__': pk.save(OUT + '/engins')
