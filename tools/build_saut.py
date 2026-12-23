"""Matériel de saut de « Gangster in Benin », modelé dans Blender : voile de parachute, sac, casque et dorsal spatiaux.
Voile : origine aux épaules. Sac et casque : repère de l'os (poitrine, tête). Usage : python tools/build_saut.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
OUT = sys.argv[1]; pk = Pack(); PO = dict(col='#1d1e20', rough=.82); G = dict(col='#8f949a', rough=.24, metal=1); BL = dict(col='#e6e8ea', rough=.42)
# ---- voile à neuf caissons, aux couleurs du Bénin
N = 9; H = 6.6; SPAN = 1.22; CH = 3.0; K = 6; Mz = 9
def pt(u, v, haut):  # u : -1..1 en envergure, v : 0 bord d'attaque .. 1 bord de fuite
    a = u * .62; c = abs(math.sin((u * .5 + .5) * N * math.pi)) ** .55; ep = (.36 * math.sqrt(max(v, 0) + .02) * (1 - v) + .012) * (1 - .35 * abs(u) ** 3); R = 6.9
    r = R + (ep * (.72 + .42 * c) if haut else -ep * (.12 + .18 * c)); ch = CH * (1 - .10 * u * u); return (r * math.sin(a), r * math.cos(a) - (R - H) - v * .35, .95 - v * ch)
COL = ['#17834a', '#17834a', '#17834a', '#f2c21a', '#f2c21a', '#f2c21a', '#cf2a27', '#cf2a27', '#cf2a27']; g = Geo()
for c in range(N):
    for haut in (1, 0):
        P = [pt(-1 + 2 * (c + i / K) / N, (j / Mz) ** 1.4, haut) for j in range(Mz + 1) for i in range(K + 1)]; F = []
        for j in range(Mz):
            for i in range(K): q = (j * (K + 1) + i, j * (K + 1) + i + 1, (j + 1) * (K + 1) + i + 1, (j + 1) * (K + 1) + i); F.append(q if haut else q[::-1])
        g.add(P, F, col=COL[c] if haut else ['#1fa35c', '#ffd23a', '#e8413a'][c // 3], rough=.72)
    u0, u1 = -1 + 2 * c / N, -1 + 2 * (c + 1) / N; b = [pt(u0 + (u1 - u0) * i / K, .004, 0) for i in range(K + 1)]; h = [pt(u0 + (u1 - u0) * i / K, .004, 1) for i in range(K + 1)]; n = K + 1
    g.add([(x, y, z - .05) for x, y, z in b + h], [(i, i + 1, n + i + 1, n + i) for i in range(K)], col='#1a1512', rough=1)
for u in np.linspace(-1, 1, N + 1): t = [pt(u, v, 1) for v in np.linspace(0, 1, 7) ** 1.4]; bo = [pt(u, v, 0) for v in np.linspace(0, 1, 7) ** 1.4]; g.add(t + bo, [(i, i + 1, 8 + i, 7 + i) for i in range(6)], col='#efeadd', rough=.8); g.add(t + bo, [(7 + i, 8 + i, i + 1, i) for i in range(6)], col='#efeadd', rough=.8)
for s in (1, -1):  # suspentes, coupelle, élévateurs, commandes
    for w, (vz, zz) in enumerate(((.04, .10), (.38, .02), (.74, -.06))):
        for i in range(5): u = s * (.11 + i * .222); q = pt(u, vz, 0); m = (s * .42, 1.75, zz * 1.6); g.tube([q, m], .006, 3, col='#e8e4d8', rough=.7)
        g.tube([(s * .42, 1.75, zz * 1.6), (s * .20, .10, zz)], .014, 4, **PO)
    for i in range(3): g.tube([pt(s * (.35 + i * .3), 1, 0), (s * .46, 1.9, -.16)], .006, 3, col='#f2c21a', rough=.7)
    g.tube([(s * .46, 1.9, -.16), (s * .30, .62, .05)], .006, 3, col='#f2c21a', rough=.7); g.tube([(s * .30, .62, .05), (s * .27, .50, .05), (s * .33, .50, .05)], .012, 6, closed=True, **PO)
g.box((0, 1.75, 0), (.86, .012, .42), .004, col='#f1efe8', rough=.8); pk.mesh('parachute', g)
# ---- sac dorsal
g = Geo(); g.box((0, .06, -.185), (.31, .46, .13), .045, 4, col='#1b1c20', rough=.7); g.box((0, .16, -.252), (.27, .20, .03), .012, 3, col='#17834a', rough=.7); g.box((0, -.05, -.252), (.27, .20, .03), .012, 3, col='#cf2a27', rough=.7); g.box((0, .055, -.258), (.27, .022, .03), .006, 2, col='#f2c21a', rough=.7); g.tube([(.04, -.12, -.27), (.09, -.14, -.275), (.10, -.19, -.26)], .010, 6, col='#f2c21a', rough=.5)
for s in (1, -1): g.box((s * .10, .05, .135), (.044, .30, .012), .004, **PO); g.tube([(s * .10, .20, .135), (s * .115, .285, .06), (s * .11, .27, -.10)], .020, 6, **PO); g.tube([(s * .10, -.10, .135), (s * .17, -.12, .02), (s * .13, -.12, -.13)], .018, 6, **PO); g.box((s * .10, .13, .145), (.036, .030, .012), .003, **G)
g.box((0, .08, .142), (.17, .024, .010), .003, **PO); g.box((0, .08, .150), (.034, .032, .010), .003, **G); g.tube([(-.10, .0, .15), (-.115, -.03, .155), (-.085, -.03, .155)], .006, 6, closed=True, col='#d8281e', rough=.4); pk.mesh('d_para', g, ao=14, dist=.12, ground=False)
# ---- casque et dorsal spatiaux (repère de la tête : entre les yeux)
g = Geo(); g.lathe([(-.150, .150), (-.120, .170), (-.05, .182), (.03, .184), (.10, .160), (.150, .110), (.175, .055), (.182, .001)], 32, 'y', at=(0, .0, -.085), **BL) if 0 else g.join(Geo().lathe([(-.170, .120), (-.145, .158), (-.07, .180), (.02, .184), (.10, .160), (.150, .110), (.175, .055), (.182, .001)], 32, 'y', **BL), None, (0, .02, -.085))
v = Geo(); A = np.linspace(-1.12, 1.12, 17); Bq = np.linspace(-.62, .62, 9); v.add([(math.sin(a) * math.cos(b) * .196, math.sin(b) * .186, math.cos(a) * math.cos(b) * .196) for b in Bq for a in A], [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(8) for i in range(16)], col='#c08a22', rough=.06, metal=1); g.join(v, None, (0, .02, -.085))
bord = [(math.sin(a) * math.cos(b) * .197, math.sin(b) * .187, math.cos(a) * math.cos(b) * .197) for a, b in [(x, -.62) for x in A] + [(1.12, y) for y in Bq[1:]] + [(x, .62) for x in A[::-1][1:]] + [(-1.12, y) for y in Bq[::-1][1:-1]]]; q = Geo(); q.tube(bord, .009, 6, closed=True, col='#17834a', rough=.4); g.join(q, None, (0, .02, -.085))
g.join(Geo().lathe([(-.200, .135), (-.175, .140), (-.160, .130)], 28, 'y', **G), None, (0, .02, -.085)); [g.cyl((s * .178, .02, -.085), (s * .205, .02, -.085), .036, n=16, **PO) for s in (1, -1)]; pk.mesh('d_casque', g, ao=12, dist=.1, ground=False)
g = Geo(); g.box((0, .06, -.21), (.40, .56, .18), .05, 4, **BL); g.box((0, .20, -.305), (.26, .14, .02), .01, 2, col='#c9ccd0', rough=.5); g.box((0, .02, -.305), (.30, .05, .02), .006, 2, col='#17834a', rough=.5); [g.tube([(s * .15, .24, -.13), (s * .15, .27, .02), (s * .11, .16, .14), (s * .09, .02, .15)], .020, 8, col='#c9ccd0', rough=.6) for s in (1, -1)]; g.box((0, .02, .165), (.22, .14, .06), .015, 3, **BL); [g.cyl((-.06 + i * .06, .05, .195), (-.06 + i * .06, .05, .203), .014, n=12, col=c, rough=.3) for i, c in enumerate(('#d8281e', '#f2c21a', '#1f63b5'))]; pk.mesh('d_dorsal', g, ao=12, dist=.12, ground=False)
pk.save(OUT + '/saut')
