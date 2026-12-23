"""Étal de la vendeuse de pain, place de l'Amazone. Modelé dans Blender, unités en mètres.
La vendeuse se tient en (0, 0, 0), tournée vers +x ; le devant de l'étal regarde +z.
Usage : python tools/build_pain.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
pi = math.pi; g = Geo(); JA, JF, RO, NO = '#ffc60a', '#f6b205', '#c8371c', '#3a2c1e'
def tache(c, u, v, s, n=7, col=NO, k=1.):   # éclat de peinture : petit polygone irrégulier posé à plat
    c, u, v = map(lambda q: np.array(q, float), (c, u, v)); r = s * (.45 + .8 * rnd.random(n)); a = np.arange(n) / n * 2 * pi; g.add([c + u * math.cos(b) * q * k + v * math.sin(b) * q for b, q in zip(a, r)], [tuple(range(n))], col=col, rough=.9)
# ------------------------------------------------------------ bureau jaune usé
X, Z, L, P, H = .74, .14, .60, .52, .80; x0, x1, z0, z1 = X - L / 2, X + L / 2, Z - P / 2, Z + P / 2
g.box((X, H - .015, Z), (L + .03, .03, P + .03), .006, col=JA, rough=.45); g.box((X, .39, z1 - .012), (L, .77, .024), .003, col=JA, rough=.5); g.box((X, .39, z0 + .012), (L, .77, .024), .003, col=JF, rough=.55); g.box((x1 - .012, .39, Z), (.024, .77, P - .04), .003, col=JF, rough=.5)
g.box((x0 + .03, .39, z1 - .05), (.05, .77, .06), .004, col=JF, rough=.5); g.box((x0 + .03, .39, z0 + .05), (.05, .77, .06), .004, col=JF, rough=.5)     # côté ouvert : montants
g.box((x0 + .22, .685, Z), (.42, .17, P - .05), .006, col=JA, rough=.45); g.box((x0 - .004, .685, Z), (.016, .175, P - .06), .005, col=JF, rough=.45); g.cyl((x0 - .012, .72, Z), (x0 - .022, .72, Z), .016, n=14, col='#8f8a7c', metal=.8, rough=.4); g.box((X - .02, .10, Z), (L - .08, .02, P - .06), .003, col=JF, rough=.6)
Zf = z1 + .0015
g.text('EJ', .125, .003, bold=.004, res=3, at=(X - .02, .455, Zf), col='#fbf6e8', rough=.6); g.text('MONEY', .098, .003, bold=.003, res=3, at=(X - .02, .355, Zf), col='#fbf6e8', rough=.6)
n = 26; q = [(X + .055 + .195 * math.cos(a), .40 + .195 * math.sin(a)) for a in np.linspace(-2.75, 1.15, n)]; r = [(X + .035 + .155 * math.cos(a), .425 + .165 * math.sin(a)) for a in np.linspace(-2.62, 1.02, n)]; g.add([(a, b, Zf) for a, b in q] + [(a, b, Zf) for a, b in r], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col=RO, rough=.6)
for i in range(30): x = x0 + rnd.random() * L; tache((x, H - .034 - .02 * rnd.random() ** 2, Zf + .0008), (1, 0, 0), (0, 1, 0), .008 + .012 * rnd.random(), k=1.8)
for i in range(16): tache((x0 + rnd.random() * L, .03 + .72 * rnd.random(), Zf + .0008), (1, 0, 0), (0, 1, 0), .004 + .007 * rnd.random(), col=['#f3dc8a', NO, '#a87a12'][i % 3])
for i in range(26): s_ = rnd.random(); x, z = [(x0 + s_ * L, z1 + .008), (x0 - .006, z0 + s_ * P), (x0 + s_ * L, z0 - .006)][i % 3]; tache((x, H + .0008, z), (1, 0, 0), (0, 0, -1), .010 + .014 * rnd.random(), k=1.3)
for i in range(18): tache((x0 - .0135, .60 + .17 * rnd.random(), z0 + .03 + (P - .06) * rnd.random()), (0, 0, 1), (0, 1, 0), .006 + .010 * rnd.random())
for i in range(9): tache((X - .16 + i * .036, H - .055 + .008 * math.sin(i * 2.1), Zf + .001), (1, 0, 0), (0, 1, 0), .007, n=5, col=RO)
g.cyl((X - .10, .16, z1), (X - .10, .16, z1 + .003), .018, n=14, col=NO, rough=.9); g.cyl((X - .10, .16, z1 + .002), (X - .10, .16, z1 + .005), .010, n=12, col='#8f8a7c', metal=.7, rough=.4)
# trousseau de clés accroché au tiroir
a = np.arange(14) / 14 * 2 * pi; g.tube([(x0 - .02, .665 + .022 * math.sin(t), z1 - .07 + .022 * math.cos(t)) for t in a], .0025, 5, True, col='#c9ccd2', metal=.9, rough=.25)
for i, c in enumerate(('#c9ccd2', '#d8b45a')): g.box((x0 - .021 - i * .004, .618, z1 - .078 + i * .016), (.003, .052, .012), .001, col=c, metal=.9, rough=.3)
[g.lathe([(-.018, .001), (-.012, .013), (0, .018), (.012, .013), (.018, .001)], 10, 'y', at=(x0 - .024, .575 - k * .034, z1 - .070), col=c, rough=.25) for k, c in enumerate(('#e07fa8', '#62b7c9', '#f0e3c0'))]
# ------------------------------------------------------------ sur le bureau : journal, sac noir, bac à couvercle bleu
def feuille(x, z, l, p, r, y, col):
    c, s_ = math.cos(r), math.sin(r); g.add([(x + u * l * c - v * p * s_, y + .004 * (u * v > 0), z + u * l * s_ + v * p * c) for u, v in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))], [(0, 1, 2, 3)], col=col, rough=.8); return lambda u, v: (x + u * l * c - v * p * s_, y + .0055, z + u * l * s_ + v * p * c)
f = feuille(X + .10, Z + .15, .34, .21, .12, H + .002, '#e9e6dc'); feuille(X + .04, Z + .12, .30, .20, -.15, H + .001, '#d9d6cc')
for i in range(9): u0 = -.44 + (i % 3) * .30; v0 = .36 - (i // 3) * .26; g.add([f(u0, v0), f(u0 + .26, v0), f(u0 + .26, v0 - .16), f(u0, v0 - .16)], [(0, 3, 2, 1)] if False else [(0, 1, 2, 3)], col=['#7d8790', '#a3aab0', '#b8431f'][(i * 2) % 3], rough=.8)
def froisse(c, d, col, rough, n=15, m=9, amp=.16, e=.75, ec=None):   # sachet froissé
    c, d = np.array(c), np.array(d); W = rnd.normal(size=(7, 3)) * 5; fa = rnd.random(7) * 6; Q = []
    for j in range(m):
        v = -pi / 2 + pi * j / (m - 1)
        for i in range(n): u = i / n * 2 * pi; sg = lambda t: math.copysign(abs(t) ** e, t); q = np.array([sg(math.cos(v)) * sg(math.cos(u)), sg(math.sin(v)), sg(math.cos(v)) * sg(math.sin(u))]); k = 1 + amp * sum(math.sin(q @ w + f_) for w, f_ in zip(W, fa)) / 3; Q.append(c + q * d * k)
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)]; [g.add([Q[t] for t in f_], [(0, 1, 2, 3)], col=(col if ec is None else ec(np.mean([Q[t] for t in f_], 0))), rough=rough) for f_ in F]
froisse((X - .17, H + .035, Z + .10), (.125, .038, .10), '#141417', .22, 18, 10, .30); froisse((X - .08, H + .025, Z + .12), (.07, .022, .06), '#17171a', .22, 12, 7, .35)
BX, BZ = X + .12, Z - .06; g.box((BX, H + .275, BZ), (.31, .022, .24), .008, 2, col='#1746c9', rough=.28); g.box((BX, H + .292, BZ), (.24, .018, .17), .008, 2, col='#1a4fdd', rough=.28); [g.box((BX + s * .158, H + .262, BZ), (.012, .045, .085), .004, col='#1746c9', rough=.3) for s in (1, -1)]; g.box((BX, H + .245, BZ + .122), (.085, .030, .008), .003, col='#e8ecf2', rough=.35)
for i in range(7): froisse((BX - .08 + .055 * (i % 4), H + .05 + .055 * (i // 4), BZ - .04 + .07 * (i % 2)), (.045, .035, .035), ['#2f62d8', '#7fa2ea', '#e4e9f2'][i % 3], .3, 9, 6, .3)
g.box((X - .035, H + .305, BZ - .02), (.115, .014, .035), .005, 2, col='#101013', rough=.3)      # poignée noire tenue par la vendeuse
# ------------------------------------------------------------ bassine de pains sur son fût gris, pagne autour
CX, CZ, YB = .58, -.46, 1.12; g.lathe([(0, .19), (.02, .20), (.55, .185), (.56, .20), (.58, .20), (.59, .185), (1.02, .20), (1.04, .19)], 20, 'y', at=(CX, 0, CZ), col='#8d9196', rough=.5, metal=.35); g.lathe([(YB - .10, .17), (YB - .06, .26), (YB + .08, .335), (YB + .095, .345), (YB + .095, .32), (YB + .02, .28), (YB + .02, .001)], 30, 'y', at=(CX, 0, CZ), col='#c2c6ca', rough=.3, metal=.6)
PG = ['#1f7a3d', '#d8341f', '#f4ead0', '#e98a1c', '#14532d']; na, nh = 140, 22
def pagne(a, t): r = .350 + .012 * math.sin(a * 9) - .02 * t + .045 * t * t * (1 + .6 * math.sin(a * 7 + 1)); y = YB + .10 - t * (.20 + .05 * math.sin(a * 2 + 1) + .035 * math.sin(a * 5)); return (CX + r * math.cos(a), y, CZ + r * math.sin(a))
for i in range(na):
    for j in range(nh):
        u, v = (i + .5) / na * 16, (j + .5) / nh * 3; fu, fv = u % 1 - .5, (v + (int(u) % 2) * .5) % 1 - .5; d, an = math.hypot(fu, fv), math.atan2(fv, fu); c = PG[3] if d < .13 else PG[1] if d < .24 + .17 * abs(math.cos(an * 2.5)) else PG[2] if d < .30 + .16 * abs(math.cos(an * 2.5)) else PG[(i + j) % 2 * 4]
        q = [pagne((i + a_) / na * 2 * pi, (j + b_) / nh) for a_, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]; g.add(q, [(0, 1, 2, 3)], col=c, rough=.9)
SA = [('#e9b04a', '#d98a26'), ('#f0c263', '#c97a22'), ('#eac07a', '#d79a3c')]; ET = ['#f3efe4', '#c9241c', '#e2601a', '#2f8a3f', '#f0b41a']
def pain(c, l, h, p, ry_, rz_=0, et=0, nom=0):
    """Pain de mie dans son sachet : mie dorée, croûte, bande imprimée, bouts torsadés."""
    b = Geo(); s1, s2 = SA[rnd.integers(3)]; k = 11; N = 14; sec = []
    for i in range(k):
        t = i / (k - 1); e = min(1, (min(t, 1 - t) * 11 + .30)); bout = t < .02 or t > .98; r_ = (.25 if bout else e ** .4) * (1 + .03 * math.sin(i * 2.6)); sec.append([(l * (t - .5) * (1.16 if bout else 1), h / 2 * r_ * math.copysign(abs(math.sin(a_)) ** .55, math.sin(a_)) * (1 + .03 * math.sin(a_ * 5 + i)), p / 2 * r_ * math.copysign(abs(math.cos(a_)) ** .55, math.cos(a_))) for a_ in np.arange(N) / N * 2 * pi])
    for i in range(k - 1):
        for j in range(N): a_ = (j + .5) / N * 2 * pi; bande = et and 3 <= i <= 6; col = ET[(et - 1 + (i in (3, 6)) * 1) % 5] if bande else (s2 if math.sin(a_) > .55 or i in (0, k - 2) else s1); b.add([sec[i][j], sec[i + 1][j], sec[i + 1][(j + 1) % N], sec[i][(j + 1) % N]], [(0, 1, 2, 3)], col=np.clip(hexc(col) * (.94 + .12 * rnd.random()), 0, 1), rough=.24)
    for s in (0, -1): b.add(sec[s], [tuple(range(N))[::(1 if s == 0 else -1)]], col=s2, rough=.3)
    if nom: b.text('BON PAIN', min(.05, l * .19), .002, bold=.0015, res=2, at=(0, 0, p / 2 + .004), col='#1f3f9a', rough=.4)
    g.join(b, ry(ry_) @ rz(rz_), c)
# premier rang debout autour de la bassine, puis des rangs couchés qui montent
for i in range(15): a = i / 15 * 2 * pi + .1; pain((CX + .235 * math.cos(a), YB + .175, CZ + .235 * math.sin(a)), .22, .105, .085, pi / 2 - a, pi / 2, 1 + i % 5 if i % 3 else 0)
for x, r_ in ((-.115, .12), (.0, -.05), (.115, .06)): pain((CX + x, YB + .185, CZ + .285 + .02 * abs(x)), .25, .11, .075, r_, pi / 2, 1, 1)
for j, (n_, r_, y_) in enumerate(((9, .205, .325), (6, .125, .405), (3, .06, .475))):
    for i in range(n_): a = i / n_ * 2 * pi + j * .4; pain((CX + r_ * math.cos(a), YB + y_ + .012 * rnd.random(), CZ + r_ * math.sin(a)), .19, .085, .10, -a + pi / 2 + .5 * rnd.random(), .12 * rnd.normal(), 1 + (i + j) % 5 if (i + j) % 2 else 0)
pain((CX, YB + .30, CZ), .2, .1, .11, .4)
# ------------------------------------------------------------ deux bancs jaunes, pagne et sacs posés
def banc(x, z, r, h=.50):
    b = Geo(); b.box((0, h, 0), (.46, .055, .34), .02, 3, col='#ffcc14', rough=.42); b.box((0, h - .038, 0), (.44, .03, .32), .004, col=JF, rough=.5)
    for sx in (1, -1):
        for sz in (1, -1): b.box((sx * .20, (h - .05) / 2, sz * .14), (.035, h - .05, .035), .004, col=JA, rough=.5)
        b.box((sx * .20, .17, 0), (.025, .03, .25), .003, col=JF, rough=.5)
    for sz in (1, -1): b.box((0, h - .085, sz * .14), (.38, .06, .02), .003, col=JA, rough=.5); b.box((0, .17, sz * .14), (.38, .03, .02), .003, col=JF, rough=.5)
    g.join(b, ry(r), (x, 0, z))
B1, B2 = (-.92, .28), (-1.02, -.36); banc(*B1, .10); banc(*B2, -.06, .56)
VI = ['#5a1030', '#f0e6df', '#7a1a44']
nu, nv = 50, 76      # pagne prune à arabesques, jeté sur le banc
def jete(u, v): s_ = v * .98; h = .533; x = B1[0] + .02 + (u - .5) * (.36 + .05 * math.sin(v * 5)) + .05 * math.sin(v * 3); pl = .016 * math.sin(u * 19 + 3 * math.sin(v * 4)) + .010 * math.sin(u * 33 + v * 9); z_ = B1[1] - .15 + s_; bz = B1[1] + .185; return (x, h + .010 + abs(pl) * 1.3 + .03 * math.exp(-((v - .16) / .08) ** 2), z_) if z_ < bz else (x + pl * .5, h - (z_ - bz) * .96 + .004, bz + .012 + abs(pl) * 1.4 + .03 * (z_ - bz))
for i in range(nu):
    for j in range(nv):
        u, v = (i + .5) / nu * 3.4, (j + .5) / nv * 6; fu, fv = (u + (int(v) % 2) * .5) % 1 - .5, v % 1 - .5; d = math.hypot(fu * 1.1, fv); w = math.hypot(fu - .12, fv + .10); c = VI[1] if .30 < d < .37 or .10 < w < .16 or abs(d - .47) < .02 else VI[2] if d < .30 else VI[0]; q = [jete((i + a_) / nu, (j + b_) / nv) for a_, b_ in ((0, 0), (0, 1), (1, 1), (1, 0))]; g.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)] if j > nv * .34 else [(0, 1, 2, 3)], col=c, rough=.92)
froisse((B2[0] + .02, .675, B2[1] + .02), (.17, .085, .13), '#17171a', .25, 22, 13, .22); vj = lambda q: ['#e3c21c', '#1f5a2c', '#e8dc9a'][int(q[0] * 31 + 9 * math.sin(q[2] * 23)) % 3]; froisse((B2[0] - .02, .77, B2[1] - .01), (.21, .042, .15), '#e3c21c', .85, 24, 10, .14, ec=vj); froisse((B2[0] - .03, .855, B2[1] - .03), (.13, .062, .105), '#1b1b1f', .3, 20, 11, .16)
def main():
    pk = Pack(); pk.mesh('etal_pain', g, ao=20, dist=.45, floor=.62)
    v = Geo(); [v.box((BX + dx, H + .135, BZ + dz), d, .0, col='#dfe8ee', rough=.08) for dx, dz, d in ((0, .108, (.27, .26, .004)), (0, -.108, (.27, .26, .004)), (.135, 0, (.004, .26, .212)), (-.135, 0, (.004, .26, .212)))]; pk.mesh('etal_pain_v', v); pk.save(sys.argv[1] + '/pain')
main()
