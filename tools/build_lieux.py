"""Grands lieux de « Gangster in Benin » : aéroport, tour de contrôle, hangar, stade, concession, base nautique, récif et poissons.
Unités en mètres, façade vers +z. Usage : python tools/build_lieux.py <sortie> [noms]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
OUT = sys.argv[1]; only = sys.argv[2:]; pk = Pack(); want = lambda n: not only or n in only
BET = dict(col='#c9c4b8', rough=.85); BL = dict(col='#eceae4', rough=.6); GRIS = dict(col='#8d9196', rough=.5, metal=.4); ALU = dict(col='#c3c8cc', rough=.32, metal=.8); SOL = dict(col='#d9d3c6', rough=.22); NO = dict(col='#1b1d20', rough=.5); BLEU = dict(col='#1c4f8c', rough=.4); VB = dict(col='#3f7fae', rough=.05, metal=.3); LU = dict(col='#fff6e0', rough=.4, em=6); BOI = dict(col='#8a5f38', rough=.7); VERT = dict(col='#2f6b2c', rough=.8, em=7)
V_, J_, R_ = '#1f8a4c', '#e8b81f', '#c8281f'

if want('aeroport'):
    g = Geo(); v = Geo(); X = 54; Z0, Z1 = -15, 13; H = 7.6
    g.box((0, -.2, 2), (2 * X + 6, .44, 46), .05, **BET); g.box((0, .03, -1), (2 * X, .02, Z1 - Z0), 0, **SOL)
    for i in range(18): g.box((-X + 3 + i * 6, .045, -1), (.05, .01, Z1 - Z0), 0, col='#a9a294', rough=.3)
    for z in (-9, -3, 3, 9): g.box((0, .045, z), (2 * X, .01, .05), 0, col='#a9a294', rough=.3)
    portes = (-30, 0, 30)
    for zf, s in ((Z1, 1), (Z0, -1)):   # façades vitrées bleues, montants en aluminium
        xs = np.arange(-X, X + .1, 3.0)
        for a, b in zip(xs, xs[1:]):
            m = (a + b) / 2; po = any(abs(m - p) < 3.1 for p in portes) if s > 0 else abs(m) < 3.1
            for y0, y1 in ((.35, 3.1), (3.1, 5.4), (5.4, H)):
                if po and y0 < 1: continue
                v.box((m, (y0 + y1) / 2, zf), (2.92, y1 - y0 - .08, .05), 0, **VB)
            g.box((a, H / 2, zf), (.10, H, .22), .02, **ALU)
            if not po: g.box((m, .19, zf), (3, .36, .30), .02, **BL)
        g.box((X, H / 2, zf), (.10, H, .22), .02, **ALU)
        for y in (3.1, 5.4): g.box((0, y, zf), (2 * X, .09, .18), .02, **ALU)
    for s in (1, -1):
        g.box((s * (X + .2), H / 2, -1), (.4, H, Z1 - Z0 + .4), .04, **BL)
        for i in range(5): g.box((s * (X + .42), 4.2, -12 + i * 5.5), (.06, 2.2, 3.2), .02, col='#2f5f86', rough=.1, metal=.4, em=5)
    g.box((0, H + .15, -1), (2 * X + 1.4, .3, Z1 - Z0 + 1.4), .06, **BL); g.box((0, H + .75, Z1 + .5), (2 * X + 1.6, 1.0, .3), .05, **BLEU); g.box((0, H + .75, Z0 - .5), (2 * X + 1.6, 1.0, .3), .05, **BLEU); [g.box((s * (X + .65), H + .75, -1), (.3, 1.0, 29.2), .05, **BLEU) for s in (1, -1)]
    # toits en pyramides à base triangulaire, bardage blanc nervuré
    def pyr(cx, cz, r, h, a0, col='#e9ecee'):
        b = [np.array([cx + r * math.cos(a0 + k * 2.0944), H + .3, cz + r * math.sin(a0 + k * 2.0944)]) for k in range(3)]; t = np.array([cx, H + .3 + h, cz])
        for k in range(3):
            p, q = b[k], b[(k + 1) % 3]; g.add([p, q, t], [(0, 2, 1)], col=col, rough=.35, metal=.25)
            for i in range(1, 9):
                u = i / 9; e = p + (q - p) * u; f = t + (e - t) * 0; k2 = min(u, 1 - u) * 2; g.cyl(e + [0, .03, 0], e + (t - e) * (.98 if i in (4, 5) else .97 * k2 ** .9 * .98), .035, n=3, caps=False, **ALU)
            g.cyl(p, t, .12, n=6, caps=False, **BLEU); g.cyl(p, q, .12, n=6, caps=False, **BLEU)
    pyr(0, 0, 15.5, 9.5, math.pi / 2)
    for s in (1, -1):
        for i in range(3): pyr(s * (21 + i * 13), -1.5 + (1.5 if i % 2 else 0), 9.8, 5.4, math.pi / 2 if i % 2 else -math.pi / 2)
    # long auvent sur colonnes, jardinières
    g.box((0, 5.75, 20), (2 * X + 4, .28, 12), .05, **BL); g.box((0, 5.75, 26.1), (2 * X + 4.4, .8, .22), .04, **BLEU); g.box((0, 5.58, 20), (2 * X, .06, 1.0), 0, **ALU)
    for i in range(12):
        x = -X + 3 + i * (2 * X - 6) / 11; g.cyl((x, 0, 24.6), (x, 5.6, 24.6), .26, n=14, **BL); g.cyl((x, 0, 24.6), (x, .5, 24.6), .34, n=14, **BLEU); [g.cyl((x, 4.4, 24.6), (x + d, 5.6, 24.6 + e), .09, n=6, **ALU) for d, e in ((1.6, 0), (-1.6, 0), (0, -2.2))]; g.box((x + 4.4, 5.56, 20), (1.6, .06, 1.6), 0, **LU)
        if i < 11 and abs(x + 4.6) % 30 > 5: g.box((x + 4.6, .42, 24.6), (4.2, .8, 1.3), .08, **BL); g.box((x + 4.6, .82, 24.6), (3.9, .04, 1.05), 0, col='#4a3322', rough=1); [g.join(Geo().lathe([(0, .02), (.25, .36), (.55, .30), (.72, .02)], 7, 'y', **VERT), ry(j), (x + 3.0 + j * .8, .80, 24.6)) for j in range(5)]
    g.text("AÉROPORT DE COTONOU", 2.3, .25, at=(0, H + 2.6, 13.6), bold=.02, **BLEU); [g.cyl((x, H + .3, 13.4), (x, H + 3.4, 13.4), .05, n=5, **ALU) for x in np.linspace(-15, 15, 9)]; g.box((0, H + 1.45, 13.4), (31, .08, .1), 0, **ALU); g.text("DÉPARTS", .55, .06, at=(-30, 5.75, 26.24), **BL); g.text("ARRIVÉES", .55, .06, at=(30, 5.75, 26.24), **BL); g.text("BIENVENUE AU BÉNIN", .55, .06, at=(0, 5.75, 26.24), **BL)
    # intérieur : comptoirs, tableaux, bancs, poteaux, portique
    for i in range(10):
        x = -34 + i * 5.2 + (16 if i > 4 else 0); g.box((x, .58, -8), (2.6, 1.1, .7), .05, col='#2d5f98', rough=.35); g.box((x, 1.15, -8), (2.8, .07, .9), .02, **BL); g.box((x + .5, 1.40, -8.1), (.46, .32, .04), .01, **NO); g.box((x + .5, 1.40, -8.13), (.42, .28, .01), 0, col='#8fc7ff', rough=.3, em=5); g.box((x + 1.9, .25, -8), (.8, .45, 1.6), .03, **GRIS); g.box((x, 3.0, -8.6), (2.8, .7, .12), .03, **BLEU); g.text(str(i + 1), .5, .04, at=(x, 3.0, -8.52), **BL); g.cyl((x - 1.2, 3.3, -8.6), (x - 1.2, H, -8.6), .03, n=5, **ALU); g.cyl((x + 1.2, 3.3, -8.6), (x + 1.2, H, -8.6), .03, n=5, **ALU)
    g.box((0, 1.9, -11), (2 * X - 20, 3.8, .25), .03, col='#e4dfd3', rough=.7); [g.box((s * (X - 8.5), 3.5, -11), (3, .6, .25), .03, **BLEU) for s in (1, -1)]
    for s in (1, -1):
        for j in range(3):
            for r in range(2): x = s * (14 + j * 7); z = 2 + r * 4; g.box((x, .42, z), (4.6, .07, .5), .02, col='#23272c', rough=.4); g.join(Geo().box((0, 0, 0), (4.6, .5, .05), .02, col='#23272c', rough=.4), rx(-.2), (x, .72, z - .27)); [g.box((x + d, .2, z), (.06, .4, .45), .01, **ALU) for d in (-1.9, 0, 1.9)]
        for z in (-3, 7): [g.cyl((s * x, 0, z), (s * x, H, z), .30, n=16, **BL) for x in (10, 28, 46)]
    g.box((0, 5.0, 2), (9, 1.8, .2), .04, **NO); [g.box((-2.6 + c * 2.1, 5.55 - r * .28, 2.11), (1.7, .13, .01), 0, col='#ffb52e' if c < 3 else '#5fe08a', rough=.5, em=5) for r in range(5) for c in range(4)]; [g.cyl((x, 5.9, 2), (x, H, 2), .04, n=5, **ALU) for x in (-4, 4)]
    [g.box((x, H - .06, z), (6, .06, .5), 0, **LU) for x in range(-45, 46, 15) for z in (-5, 5)]
    pk.mesh('aeroport', g, ao=12, dist=5, floor=.42); pk.mesh('aeroport_v', v)
if want('tour'):
    g = Geo(); v = Geo(); g.lathe([(0, 3.4), (.4, 3.3), (3, 2.5), (24, 2.1), (26, 2.3), (27.5, 4.6), (28.2, 4.8), (28.2, .01)], 16, 'y', **BL); [g.lathe([(y, 2.62 - y * .02), (y + .5, 2.61 - y * .02)], 16, 'y', **BLEU) for y in (6, 12, 18)]; v.lathe([(28.9, 4.5), (31.8, 5.2)], 12, 'y', **VB); g.lathe([(28.2, 4.7), (28.9, 4.7)], 12, 'y', **BLEU); g.lathe([(31.8, .01), (31.8, 5.5), (32.3, 5.6), (32.9, 4.6), (33.0, .01)], 12, 'y', **BL); [g.cyl((4.5 * math.cos(a), 28.9, 4.5 * math.sin(a)), (5.2 * math.cos(a), 31.8, 5.2 * math.sin(a)), .07, n=5, **ALU) for a in np.arange(12) * .5236]
    [g.box((2.6 * math.cos(a), 29.0, 2.6 * math.sin(a)), (1.2, .9, 1.2), .05, **NO) for a in np.arange(6) * 1.047]; g.cyl((0, 33, 0), (0, 39, 0), .07, n=6, col=R_, rough=.5); g.cyl((1.5, 33, 0), (1.5, 36, 0), .04, n=5, **ALU); g.join(Geo().lathe([(0, .02), (.12, .5), (.35, .9)], 14, 'z', **BL), rx(-.4), (-1.8, 34, 0)); g.box((0, 39, 0), (.3, .3, .3), 0, col='#ff3b2a', em=6); g.box((0, 1.2, 3.0), (1.3, 2.3, .5), .03, **BLEU); g.box((6, 1.8, -1), (8, 3.6, 7), .06, **BL); [g.box((6 + i * 2.2 - 2.2, 2.0, 2.52), (1.4, 1.2, .06), .02, col='#2f5f86', rough=.1, em=5) for i in range(3)]
    pk.mesh('tour', g, ao=12, dist=4, floor=.5); pk.mesh('tour_v', v)
if want('hangar'):
    g = Geo(); W, D = 21, 17; n = 14; A = [(W * math.cos(a), 5 + 7.5 * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]; T = dict(col='#b9c2c8', rough=.4, metal=.5)
    for i in range(n):
        (a, b), (c, d) = A[i], A[i + 1]
        for s, o in ((1, .12), (-1, 0)): P = [(a, b + o, -D), (c, d + o, -D), (c, d + o, D), (a, b + o, D)]; g.add(P, [(0, 1, 2, 3)[::-s]], **T)
    for z in np.linspace(-D, D, 7): g.tube([(x * .985, y - .15, z) for x, y in A], .14, 6, **GRIS); [g.box((s * W * .985, 2.5, z), (.3, 5, .35), .03, **GRIS) for s in (1, -1)]
    [g.box((s * W, 2.5, 0), (.25, 5, 2 * D), .02, **T) for s in (1, -1)]; g.box((0, 2.5, -D), (2 * W, 5, .25), .02, **T); g.add([(x, y, -D) for x, y in A], [tuple(range(n + 1))], **T); g.add([(x, y, -D - .05) for x, y in A], [tuple(range(n + 1))[::-1]], **T)
    g.add([(x, y, D) for x, y in A] + [(-W, 8.2, D), (W, 8.2, D)], [], **T); up = [p for p in A if p[1] >= 8.2]; g.add([(x, y, D) for x, y in up], [tuple(range(len(up)))], **BLEU); g.add([(x, y, D - .1) for x, y in up], [tuple(range(len(up)))[::-1]], **T); g.text("JETS & HÉLICOS", 1.6, .12, at=(0, 9.6, D + .08), **BL)
    g.box((0, .02, 0), (2 * W, .06, 2 * D), 0, col='#aeb2b3', rough=.35); [g.box((x, 11.2 if x == 0 else 9.6, z), (1.6, .1, .5), 0, **LU) for x in (-10, 0, 10) for z in (-8, 4)]; g.box((-14, .6, -14), (6, 1.2, 1), .05, **BLEU); g.box((-14, 1.23, -14), (6.3, .08, 1.3), .02, **BL); [g.box((13 + i * 1.6, .9, -15.5), (1.4, 1.8, .8), .04, col=['#c8281f', '#2f3a44'][i % 2], rough=.4, metal=.3) for i in range(4)]
    pk.mesh('hangar', g, ao=12, dist=5, floor=.42)
if want('stade'):
    g = Geo(); A0, B0, A1, B1 = 74, 51, 97, 74; N = 132; R = 15; E = .86; trou = 6.5
    def pt(u, a): c, s = math.cos(a), math.sin(a); return ((A0 + (A1 - A0) * u) * np.sign(c) * abs(c) ** E, (B0 + (B1 - B0) * u) * np.sign(s) * abs(s) ** E)
    da = lambda u: math.asin(min(1, (trou / (B0 + (B1 - B0) * u)) ** (1 / E)))
    ang = [[da(u) + (math.pi - 2 * da(u)) * i / (N // 2) + k * math.pi for k in (0, 1) for i in range(N // 2 + 1)] for u in np.linspace(0, 1, R + 1)]
    hy = lambda i: 1.3 + 8.6 * (i / R) ** 1.12; q = N // 2 + 1
    def seat_col(j, k): f = (j % q) / (N // 2) * 3; f = 2.999 if f >= 3 else f; return [V_, J_, R_][int(f)] if not k else [R_, J_, V_][int(f)]
    for r in range(R):
        u0, u1 = r / R, (r + 1) / R; y0, y1 = hy(r), hy(r + 1)
        for j in range(2 * q):
            if j % q == N // 2: continue
            a, b = ang[r][j], ang[r][j + 1]; c, d = ang[r + 1][j], ang[r + 1][j + 1]; p0, p1, p2, p3 = pt(u0, a), pt(u0, b), pt(u1, d), pt(u1, c); al = (j % q) % 11 == 5
            g.add([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p2[0], y0, p2[1]), (p3[0], y0, p3[1])], [(0, 1, 2, 3)[::-1]], **BET) if False else g.add([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p2[0], y0, p2[1]), (p3[0], y0, p3[1])], [(0, 3, 2, 1)], **BET); g.add([(p3[0], y0, p3[1]), (p2[0], y0, p2[1]), (p2[0], y1, p2[1]), (p3[0], y1, p3[1])], [(0, 3, 2, 1)], col='#a9a599', rough=.9)
            if not al:
                f = lambda P, Q, t, y: ((P[0] + (Q[0] - P[0]) * t), y, (P[1] + (Q[1] - P[1]) * t)); cc = seat_col(j, j // q); k = .86 + .14 * ((j * 7 + r * 5) % 3) / 2; cc = tuple(hexc(cc) * k); e = .06
                L0, L1 = [(P[0] + (Q[0] - P[0]) * e, P[1] + (Q[1] - P[1]) * e) for P, Q in ((p0, p1), (p3, p2))]; M0, M1 = [(P[0] + (Q[0] - P[0]) * (1 - e), P[1] + (Q[1] - P[1]) * (1 - e)) for P, Q in ((p0, p1), (p3, p2))]
                S0, S1, B_0, B_1 = f(L0, L1, .42, y0 + .42), f(M0, M1, .42, y0 + .42), f(L0, L1, .80, y0 + .42), f(M0, M1, .80, y0 + .42); T0, T1 = f(L0, L1, .90, y0 + .80), f(M0, M1, .90, y0 + .80); D0, D1 = f(L0, L1, .42, y0 + .28), f(M0, M1, .42, y0 + .28)
                g.add([S0, S1, B_0, B_1, T0, T1, D0, D1], [(0, 2, 3, 1), (2, 4, 5, 3), (6, 0, 1, 7), (2, 3, 5, 4)], col=cc, rough=.45)
    yt = hy(R)
    for j in range(2 * q):   # mur du premier rang, promenade haute, garde-corps, voile extérieur ajouré
        if j % q == N // 2: continue
        a, b = ang[0][j], ang[0][j + 1]; p, r_ = pt(0, a), pt(0, b); g.add([(p[0], 0, p[1]), (r_[0], 0, r_[1]), (r_[0], 2.2, r_[1]), (p[0], 2.2, p[1])], [(0, 1, 2, 3), (0, 3, 2, 1)], **[BL, dict(col=V_, rough=.6), dict(col=J_, rough=.6), dict(col=R_, rough=.6)][(j // 6) % 4])
        a, b = ang[R][j], ang[R][j + 1]; p, r_ = pt(1, a), pt(1, b); P, Q = pt(1.10, a), pt(1.10, b); g.add([(p[0], yt, p[1]), (r_[0], yt, r_[1]), (Q[0], yt, Q[1]), (P[0], yt, P[1])], [(0, 3, 2, 1), (0, 1, 2, 3)], **BET); g.add([(P[0], yt - .9, P[1]), (Q[0], yt - .9, Q[1]), (Q[0], yt + 1.2, Q[1]), (P[0], yt + 1.2, P[1])], [(0, 3, 2, 1), (0, 1, 2, 3)], **BL)
        g.add([(P[0], 4.6, P[1]), (Q[0], 4.6, Q[1]), (Q[0], 5.4, Q[1]), (P[0], 5.4, P[1])], [(0, 3, 2, 1)], **BL); W0, W1 = pt(1.02, a), pt(1.02, b); g.add([(W0[0], 0, W0[1]), (W1[0], 0, W1[1]), (W1[0], yt, W1[1]), (W0[0], yt, W0[1])], [(0, 3, 2, 1)], col='#7d786d' if j % 3 else '#3c4a52', rough=.8)
        if j % 3 == 0: P2 = pt(1.18, a); g.add([(W0[0], 0, W0[1]), (P2[0], 0, P2[1]), (P[0], yt - .9, P[1]), (W0[0], yt - .9, W0[1])], [], **BL); t = np.array([P2[0] - W0[0], 0, P2[1] - W0[1]]); t /= np.linalg.norm(t); n_ = np.array([-t[2], 0, t[0]]) * .22; base = [np.array([W0[0], 0, W0[1]]), np.array([P2[0], 0, P2[1]]), np.array([P[0], yt + .3, P[1]]), np.array([W0[0], yt + .3, W0[1]])]; g.add([p + n_ for p in base] + [p - n_ for p in base], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (0, 1, 2, 3)[::-1], (4, 5, 6, 7)], **BL)
    for sx in (1, -1):   # joues des portes, portique et enseigne
        for sz in (1, -1): g.prof([(0, 0), (A1 - A0 + 2.3, 0), (A1 - A0 + 2.3, yt + 1.2), (A1 - A0, yt + 1.0), (0, 2.4)], .4, .03, m=ry(math.pi / 2), at=(A0 * .985, 0, sz * trou * .93), **BL) if sx > 0 else g.prof([(0, 0), (-(A1 - A0 + 2.3), 0), (-(A1 - A0 + 2.3), yt + 1.2), (-(A1 - A0), yt + 1.0), (0, 2.4)], .4, .03, m=ry(math.pi / 2), at=(-A0 * .985, 0, sz * trou * .93), **BL)
        g.box((sx * (A1 + 1.2), yt - .6, 0), (2.4, 3.4, 13), .08, **BLEU if False else dict(col='#16633a', rough=.5)); g.text("STADE DE L'AMITIÉ", 1.35, .12, m=ry(sx * math.pi / 2), at=(sx * (A1 + 2.45), yt - .5, 0), **BL); g.box((sx * (A1 + 1.2), 4.1, 0), (2.6, .4, 13), .05, col=J_, rough=.5)
    # tribune couverte
    for s_ in (1,):
        aa = np.linspace(-math.pi * .80, -math.pi * .20, 25)
        for a, b in zip(aa, aa[1:]):
            P = [pt(.10, a), pt(.10, b), pt(1.12, b), pt(1.12, a)]; Y = (yt + 8.4, yt + 8.4, yt + 6.2, yt + 6.2)
            for o, o2 in ((0, (0, 1, 2, 3)), (.22, (0, 3, 2, 1))): g.add([(p[0], y + o, p[1]) for p, y in zip(P, Y)], [o2], **(BL if o else ALU))
            g.add([(P[0][0], Y[0] - .5, P[0][1]), (P[1][0], Y[1] - .5, P[1][1]), (P[1][0], Y[1] + .35, P[1][1]), (P[0][0], Y[0] + .35, P[0][1])], [(0, 1, 2, 3), (0, 3, 2, 1)], col='#16633a', rough=.5)
        for a in aa[::3]: p, r_, m_ = pt(1.12, a), pt(.12, a), pt(.62, a); g.cyl((p[0], 0, p[1]), (p[0], yt + 6.2, p[1]), .28, n=8, **BL); g.cyl((p[0], yt + 6.0, p[1]), (r_[0], yt + 8.2, r_[1]), .15, n=6, **GRIS); g.cyl((p[0], yt + 2.4, p[1]), (m_[0], yt + 7.0, m_[1]), .11, n=6, **GRIS); g.box((r_[0], yt + 7.7, r_[1]), (1.2, .3, .3), 0, **LU)
    # tableau d'affichage jaune
    g.box((-A1 + 3, yt + 6.2, 0), (.8, 6.4, 15), .1, col=J_, rough=.5); g.box((-A1 + 3.45, yt + 6.0, 0), (.1, 5.0, 13.6), .02, **NO); [g.box((-A1 + 3, yt + 1.6, z), (.5, 3.4, .5), .03, **GRIS) for z in (-6, 6)]
    for t, y, s_, c in (("BÉNIN  2 - 1  VISITEURS", 1.5, 1.05, '#ffb52e'), ("STADE DE L'AMITIÉ", -.1, .95, '#ff7a2a'), ("COTONOU  21:30", -1.6, .95, '#5fe08a')): g.text(t, s_, .04, m=ry(math.pi / 2), at=(-A1 + 3.53, yt + 6.0 + y, 0), col=c, rough=.5, em=5)
    for sx in (1, -1):   # mâts d'éclairage
        for sz in (1, -1):
            b = np.array([sx * 82, 0, sz * 66]); g.treillis(b, b + [0, 36, 0], 3.2, 1.5, 11, .13, .06, col='#d5d9dc', rough=.4, metal=.6); r0 = ry(math.atan2(-b[0], -b[2])) @ rx(.28); q_ = Geo(); q_.box((0, 0, 0), (8.4, 5.2, .35), .05, **GRIS); [q_.cyl((-3.5 + i * 1.4, -1.9 + j * 1.27, .18), (-3.5 + i * 1.4, -1.9 + j * 1.27, .34), .50, n=10, **LU) for i in range(6) for j in range(4)]; g.join(q_, r0, b + [0, 38, 0])
    g.box((0, -.02, 0), (.1, .02, .1), 0, **BET)
    for sx in (1, -1):   # buts et drapeaux
        for z in (-3.66, 3.66): g.cyl((sx * 50, 0, z), (sx * 50, 2.44, z), .07, n=8, **BL); g.cyl((sx * 50, 2.44, z), (sx * 52, 0, z), .03, n=5, **ALU)
        g.cyl((sx * 50, 2.44, -3.7), (sx * 50, 2.44, 3.7), .07, n=8, **BL)
        for i in range(15): z = -3.6 + i * .514; g.cyl((sx * 50, 2.42, z), (sx * 52, .02, z), .012, n=3, caps=False, **BL)
        for i in range(8): k = i / 8; g.cyl((sx * (50 + 2 * k), 2.42 - 2.4 * k, -3.6), (sx * (50 + 2 * k), 2.42 - 2.4 * k, 3.6), .012, n=3, caps=False, **BL)
        for sz in (1, -1): g.cyl((sx * 50, 0, sz * 32), (sx * 50, 1.6, sz * 32), .025, n=5, **BL); g.box((sx * 50 - sx * .2, 1.42, sz * 32), (.4, .3, .02), 0, col=R_)
        q_ = Geo(); q_.box((0, .35, 0), (6, .1, .5), .02, **GRIS); q_.box((0, 1.1, -.5), (6.4, 2.2, .1), .02, col='#9cc4d8', rough=.1); q_.box((0, 2.2, 0), (6.4, .1, 1.3), .03, col='#9cc4d8', rough=.1); g.join(q_, None, (sx * 12, 0, -38))
    pk.mesh('stade', g, ao=9, dist=4, floor=.5)
    # pelouse et piste
    g = Geo(); n = 96; ov = lambda a, b, e=.86: [(a * np.sign(math.cos(t)) * abs(math.cos(t)) ** e, b * np.sign(math.sin(t)) * abs(math.sin(t)) ** e) for t in np.arange(n) / n * 2 * math.pi]
    def ann(o, i, y, **k): g.add([(x, y, z) for x, z in o] + [(x, y, z) for x, z in i], [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(n)], **k)
    ann(ov(74.2, 51.2), ov(69.5, 46.5), .03, **BET); ann(ov(69.5, 46.5), ov(59, 36.5), .04, col='#a8432c', rough=.9)
    for l in range(9): ann(ov(69.4 - l * 1.28, 46.4 - l * 1.22), ov(69.3 - l * 1.28, 46.3 - l * 1.22), .05, **BL)
    ann(ov(59, 36.5), ov(1, 1), .035, col='#4f8a3a', rough=.95)
    for i in range(20): x0 = -50 + i * 5; g.add([(x0, .045, -32), (x0, .045, 32), (x0 + 5, .045, 32), (x0 + 5, .045, -32)], [(0, 1, 2, 3)], col='#4b8c36' if i % 2 else '#5ba044', rough=.95)
    L = lambda x, z, w, d: g.box((x, .056, z), (w, .004, d), 0, **BL); L(0, 32, 100, .14); L(0, -32, 100, .14); L(50, 0, .14, 64); L(-50, 0, .14, 64); L(0, 0, .14, 64)
    for s in (1, -1):
        for d, w in ((16.5, 40.3), (5.5, 18.3)): L(s * (50 - d), 0, .14, w); L(s * (50 - d / 2), w / 2, d, .14); L(s * (50 - d / 2), -w / 2, d, .14)
    P = [(9.15 * math.cos(t), 9.15 * math.sin(t)) for t in np.arange(49) / 48 * 6.2832]; [g.add([(a[0], .058, a[1]), (b[0], .058, b[1]), (b[0] * .985, .058, b[1] * .985), (a[0] * .985, .058, a[1] * .985)], [(0, 3, 2, 1), (0, 1, 2, 3)], **BL) for a, b in zip(P, P[1:])]
    pk.mesh('pelouse', g)
if want('concession'):
    g = Geo(); v = Geo(); g.box((0, .06, 0), (30, .16, 18), .03, col='#e6e4de', rough=.12); g.box((0, 3, -9), (30, 6, .4), .05, **BL); [g.box((s * 15, 3, 0), (.4, 6, 18), .05, **BL) for s in (1, -1)]; g.box((0, 6.3, .8), (31.5, .6, 20.5), .12, 2, col='#1a1c20', rough=.3); g.box((0, 6.3, 11.1), (31.6, .14, .1), 0, col='#ffd9a0', em=6); g.text("PRESTIGE MOTORS", 1.5, .15, at=(0, 7.7, 10.4), col='#d8a53a', rough=.25, metal=1); [g.cyl((x, 6.5, 10.3), (x, 7.2, 10.3), .05, n=5, **NO) for x in (-6, 0, 6)]
    for a in np.arange(-15, 15, 3.):
        if abs(a + 1.5) > 5: v.box((a + 1.5, 3, 9), (2.9, 5.8, .05), 0, **VB); g.box((a, 3, 9), (.08, 6, .16), .01, **NO)
    [g.cyl((x, .14, -1), (x, .32, -1), 3.0, n=36, col='#2a2c31', rough=.2) for x in (-9.5, 0, 9.5)]; [g.lathe([(0, 0), (0, 0)], 3) if False else g.tube([(x + 3.02 * math.cos(t), .25, -1 + 3.02 * math.sin(t)) for t in np.arange(36) / 36 * 6.283], .04, 5, closed=True, **LU) for x in (-9.5, 0, 9.5)]
    [g.box((x, 5.9, z), (3.4, .1, .35), 0, **LU) for x in (-9.5, 0, 9.5) for z in (-4, 2)]; g.box((12, .65, -6.8), (4, 1.1, .9), .06, 2, col='#1a1c20', rough=.3); g.box((12, 1.23, -6.8), (4.2, .07, 1.1), .02, col='#d8a53a', rough=.3, metal=.9); g.box((0, 3.6, -8.76), (12, 2.6, .06), .02, **NO); g.text("LUXE · VITESSE · PRESTIGE", .7, .03, at=(0, 3.6, -8.70), col='#d8a53a', rough=.4, em=5); [g.join(Geo().lathe([(0, .3), (.5, .4), (.52, .01)], 12, 'y', **BL), None, (s * 13.6, .14, 7.6)) for s in (1, -1)]; [g.join(Geo().lathe([(.5, .05), (1.2, .55), (1.9, .4), (2.4, .03)], 9, 'y', **VERT), None, (s * 13.6, .14, 7.6)) for s in (1, -1)]
    pk.mesh('concession', g, ao=14, dist=4, floor=.45); pk.mesh('concession_v', v)
if want('nautique'):
    g = Geo(); P = dict(col='#a47c52', rough=.8)   # paillote et ponton (la mer est vers +z)
    for i in range(7): x = -4.5 + i * 1.5; g.box((x, .30, 0), (1.46, .08, 7), .01, col=['#a47c52', '#96704a', '#ad865c'][i % 3], rough=.8)
    [g.cyl((x, 0, z), (x, 3.1, z), .11, n=8, **BOI) for x in (-4.6, 0, 4.6) for z in (-3.1, 3.1)]; [g.join(Geo().lathe([(-.9 + k * .75, 5.9 - k * 1.75), (-.55 + k * .75, 4.6 - k * 1.75)], 24, 'y', col='#b89a5c', rough=1), None, (0, 3.6, 0)) for k in range(3)]; g.join(Geo().lathe([(2.7, 5.8), (5.4, .1)], 24, 'y', col='#a98a4f', rough=1), None, (0, 0, 0)); [g.cyl((5.85 * math.cos(a), 2.62, 5.85 * math.sin(a)), (5.95 * math.cos(a), 2.25 - .1 * (i % 3), 5.95 * math.sin(a)), .05, .01, n=4, col='#c2a566', rough=1) for i, a in enumerate(np.linspace(0, 6.28, 70))]
    g.box((0, .95, -1.4), (5, 1.1, .7), .04, col='#1f63b5', rough=.5); g.box((0, 1.53, -1.4), (5.3, .08, .95), .02, **P); g.box((0, 3.4, 6.05), (7.2, 1.0, .12), .03, col='#1f63b5', rough=.5) if False else g.box((0, 3.3, -5.0), (7.2, 1.0, .12), .03, col='#1f63b5', rough=.5); g.text("BASE NAUTIQUE", .75, .05, m=ry(math.pi), at=(0, 3.3, -5.08), **BL); [g.cyl((x, 0, -4.9), (x, 3.7, -4.9), .07, n=6, **BOI) for x in (-3.4, 3.4)]
    for i in range(4): q = Geo(); q.lathe([(-.35, .001), (-.35, .07), (-.33, .09), (.17, .09), (.26, .03), (.30, .02), (.30, .001)], 14, 'y', col=['#e2b21c', '#d8dcdf', '#1f63b5', '#c8281f'][i], rough=.3, metal=.3); g.join(q, None, (3.4 - i * .3, .72, 1.9))
    for i in range(4): x = -3.6 + i * .5; g.prof([(-.03, .95), (.03, .95), (.03, 2.35), (-.03, 2.35)], .34, .02, x=x, at=(0, 0, 2.2), col='#17181b', rough=.7); g.box((x, 1.9, 2.24), (.36, .10, .06), .01, col=['#1f63b5', '#e2b21c', '#c8281f', '#3aa79a'][i], rough=.5)
    g.box((-2.85, 2.42, 2.2), (2.4, .05, .05), .01, **BOI); [g.prof([(-.02, .4), (.02, .4), (.05, 1.6), (.0, 2.6), (-.05, 1.6)], .5, .03, x=x, at=(0, 0, -2.6), col=c, rough=.3) for x, c in ((-4, '#e8b81f'), (-3.3, '#e8553a'))]
    for i in range(46): z = 4 + i * 1.0; g.box((0, .30, z), (2.6, .08, .94), .012, col=['#a47c52', '#96704a', '#ad865c', '#8e6a45'][i * 7 % 4], rough=.8)
    for i in range(12): z = 4.5 + i * 4; [g.cyl((s * 1.2, -5.5, z), (s * 1.2, .9 if i % 2 else .55, z), .11, n=8, **BOI) for s in (1, -1)]; [g.cyl((s * 1.2, .72, z), (s * 1.2, .72, min(z + 8, 49)), .025, n=5, **P) for s in (1, -1) if i % 2]
    g.box((0, .30, 51.5), (9, .08, 5), .012, **P); [g.cyl((x, -6, z), (x, .8, z), .12, n=8, **BOI) for x in (-4.3, 4.3) for z in (49.4, 53.7)]; [g.tube([(s * 1.4, .28, 53.9), (s * 1.4, -1.6, 54.1)], .03, 6, **ALU) for s in (.2, -.2)] ; [g.cyl((-.28, -.2 - i * .35, 54.0), (.28, -.2 - i * .35, 54.0), .025, n=6, **ALU) for i in range(4)]
    pk.mesh('nautique', g, ao=14, dist=2.5, floor=.45)
if want('heliport'):
    g = Geo(); g.cyl((0, 0, 0), (0, .16, 0), 9, n=48, col='#6d7174', rough=.8); g.tube([(8 * math.cos(t), .165, 8 * math.sin(t)) for t in np.arange(48) / 48 * 6.283], .14, 4, closed=True, col='#f0c02a', rough=.6); [g.box((s * 1.6, .17, 0), (.8, .03, 6), 0, **BL) for s in (1, -1)]; g.box((0, .17, 0), (3, .03, .8), 0, **BL); [g.cyl((8.7 * math.cos(t), .16, 8.7 * math.sin(t)), (8.7 * math.cos(t), .30, 8.7 * math.sin(t)), .1, n=8, col='#7dffb0', em=6) for t in np.arange(12) * .5236]; pk.mesh('heliport', g)

# ------------------------------------------------------------ récif et poissons
def bosse(P, amp, f, seed=0): P = np.array(P); n = np.linalg.norm(P, axis=1, keepdims=True) + 1e-6; w = sum(np.sin(P @ (rnd.normal(size=3) * f * (1 + k)) + k) / (1 + k) for k in range(4)); return P + P / n * (w * amp)[:, None]
if want('recif'):
    def ico(sub, r, sc=(1, 1, 1)): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]) * sc; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return P, F
    for i, sc in enumerate(((1.5, .8, 1.2), (1.0, 1.1, .9), (2.2, .6, 1.4))): P, F = ico(3, 1, sc); P = bosse(P, .16, 1.9); g = Geo(); [g.add(P[f], [(0, 1, 2)], col=np.array(hexc('#6e6a5c')) * (.8 + .3 * rnd.random()) + (np.array([.10, .02, .08]) * (rnd.random() > .82)), rough=.95) for f in F]; pk.mesh(f'rocher{i}', g, ao=12, dist=1.2, sharp=1.2)
    g = Geo()
    def br(p, d, r, l, k): q = p + d * l; g.cyl(p, q, r, r * .72, n=6, col='#ffffff', tint=1, rough=.75) if k else g.cyl(p, q, r, r * .45, n=6, col='#ffffff', tint=1, rough=.6); [br(q, (lambda e: e / np.linalg.norm(e))(d + rnd.normal(size=3) * .55 + [0, .28, 0]), r * .72, l * .78, k - 1) for _ in range(3 if k > 2 else 2)] if k else None
    [br(np.zeros(3), (lambda e: e / np.linalg.norm(e))(np.array([math.cos(a), 1.1, math.sin(a)])), .065, .34, 3) for a in np.arange(5) * 1.257]; pk.mesh('corail_branche', g, ao=10, dist=.5)
    g = Geo()
    for (cx, cz, h, r) in ((0, 0, .75, .95), (.55, .35, .42, .7), (-.6, .2, .30, .6)): P = []; n = 22; [P.append((cx + (r * t + .05 * math.sin(i * 1.7) * t) * math.cos(i / n * 6.283), h + .09 * t * t + .02 * math.sin(i * 2.3) + o, cz + (r * t) * math.sin(i / n * 6.283))) for o in (0, -.05) for t in (.08, .5, 1) for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in (0, 1) for i in range(n)] + [((j + 3) * n + i, (j + 3) * n + (i + 1) % n, (j + 4) * n + (i + 1) % n, (j + 4) * n + i) for j in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 5 * n + (i + 1) % n, 5 * n + i)[::-1] for i in range(n)] + [tuple(range(n))[::-1]]; g.add(P, F, col='#ffffff', tint=1, rough=.8); g.cyl((cx, 0, cz), (cx, h, cz), .20, .12, n=8, col='#ffffff', tint=1, rough=.8)
    pk.mesh('corail_table', g, ao=10, dist=.6)
    g = Geo(); P, F = ico(4, .55, (1, .8, 1)); a = np.array([sum(math.sin(q @ k * 13 + 3 * math.sin(q @ k2 * 5)) for k, k2 in (((1, .3, .2), (.2, 1, .5)), ((-.3, .9, .6), (1, .1, -.4)))) for q in P]); P = P * (1 + .035 * np.sign(a) * np.abs(a[:]) ** .5)[:, None]; P[:, 1] += .3; [g.add(P[f], [(0, 1, 2)], col=np.ones(3) * (.72 + .28 * (a[f].mean() > 0)), tint=1, rough=.85) for f in F if P[f][:, 1].max() > -.02]; pk.mesh('corail_boule', g, ao=8, dist=.2, sharp=2)
    g = Geo()
    for i in range(9): a = i * 2.4; r = .1 + .09 * math.sqrt(i) * 1.6; h = .9 - r + .25 * rnd.random(); q = Geo(); q.lathe([(0, .07), (h * .6, .10), (h, .125), (h + .02, .105), (h - .05, .08), (h * .5, .06), (h * .5, .001)], 11, 'y', col='#ffffff', tint=1, rough=.8); g.join(q, rx(rnd.normal() * .18) @ rz(rnd.normal() * .18), (r * math.cos(a), 0, r * math.sin(a)))
    pk.mesh('corail_tube', g, ao=10, dist=.4)
    g = Geo()
    for i in range(60): a = i * 2.4; r = .30 * math.sqrt(i / 60); q = np.array([math.cos(a), 0, math.sin(a)]); p0 = q * r; g.tube([p0, p0 * 1.15 + [0, .16, 0], p0 * 1.35 + q * .05 + [0, .30 + .05 * rnd.random(), 0]], [.022, .018, .024], 5, col='#ffffff' if i % 5 else '#f4d6ff', tint=1, rough=.4)
    pk.mesh('anemone', g, ao=6, dist=.15)
    g = Geo()
    for i in range(26):
        a = rnd.random() * 6.28; r = .5 * math.sqrt(rnd.random()); b = np.array([r * math.cos(a), 0, r * math.sin(a)]); h = .5 + rnd.random() * .9; w = np.array([math.cos(a * 3), 0, math.sin(a * 3)]) * .03; k = 6; P = [b + s * w * (1 - .7 * j / k) + [math.sin(j * .9 + a) * .05 * j / k * 2, h * j / k, math.cos(j * .8 + a) * .05] for j in range(k + 1) for s in (1, -1)]; g.add(P, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(k)] + [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(k)], col='#5d8f3a' if i % 3 else '#86a842', rough=.7)
    pk.mesh('algue', g)
    def poisson(n, L, H, W, bandes, queue=1, dor=1, c2='#ffffff'):
        g = Geo(); S_ = [(L * .5, 0, .012, .014), (L * .46, 0, W * .5, H * .30), (L * .36, .0, W * .85, H * .62), (L * .2, 0, W, H * .92), (L * .02, 0, W * .95, H), (-L * .16, 0, W * .66, H * .72), (-L * .30, 0, W * .32, H * .36), (-L * .38, 0, W * .16, H * .20)]
        g.loft([(z, y, w / 2, h / 2, .95) for z, y, w, h in S_][::-1], 14, pick=lambda z, a: bandes(z / L, a), rough=.35)
        def nag(P, c): g.add([(0.003, y, z) for z, y in P] + [(-.003, y, z) for z, y in P], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2 * len(P)))], col=c, rough=.4)
        nag([(-L * .36, H * .08), (-L * .52, H * .42 * queue), (-L * .47, 0), (-L * .52, -H * .42 * queue), (-L * .36, -H * .08)], c2); nag([(L * .22, H * .44), (L * .05, H * (.60 + .14 * dor)), (-L * .20, H * (.44 + .12 * dor)), (-L * .26, H * .24), (0, H * .46)], c2); nag([(L * .02, -H * .46), (-L * .14, -H * .66), (-L * .24, -H * .26)], c2)
        for s in (1, -1): g.add([(s * W * .46, 0, L * .20), (s * W * 1.1, -H * .10, L * .06), (s * W * 1.0, -H * .26, L * .08), (s * W * .44, -H * .12, L * .18)], [(0, 1, 2, 3), (3, 2, 1, 0)], col=c2, rough=.4); g.join(Geo().lathe([(0, .0001), (.001, H * .055), (-.004, H * .07)], 8, 'x', col='#0a0a0c', rough=.1), ry(0 if s > 0 else math.pi), (s * W * .37, H * .10, L * .40))
        pk.mesh(n, g)
    poisson('p_orange', .16, .075, .035, lambda z, a: dict(col='#ff6a14' if a < 180 or z > 0 else '#ff9a3c', rough=.35), 1.2, 1, '#ff8a2a'); poisson('p_clown', .13, .06, .034, lambda z, a: dict(col='#ffffff' if .20 < z < .30 or -.06 < z < .05 or z < -.30 else '#ff6a14', rough=.35), .9, .6, '#ff7a1c'); poisson('p_bleu', .24, .13, .045, lambda z, a: dict(col='#1450d8' if a < 200 and a > -20 and z > -.2 else '#f2c51a' if z < -.2 else '#2f74f2', rough=.35), 1, .5, '#f2c51a'); poisson('p_jaune', .22, .17, .035, lambda z, a: dict(col='#111318' if .28 < z < .36 or -.24 < z < -.16 else '#ffd21f', rough=.35), .7, 1.2, '#ffd21f'); poisson('p_sardine', .20, .045, .025, lambda z, a: dict(col='#3f6f8f' if 20 < a < 160 else '#dfe8ee', rough=.2, metal=.5), 1.2, .1, '#8fa8b8'); poisson('p_merou', .75, .28, .16, lambda z, a: dict(col='#5e5136' if int(z * 14) % 2 else '#7b6c49', rough=.6), 1, .6, '#51462f')
    # requin
    g = Geo(); DO = dict(col='#5f7078', rough=.45); VE = dict(col='#dfe4e4', rough=.5); L = 3.2; g.loft([(z * L, y, w, h, .95) for z, y, w, h in ((-.44, .02, .03, .05), (-.36, .02, .06, .08), (-.22, .02, .15, .17), (-.05, 0, .25, .27), (.12, 0, .29, .30), (.28, 0, .25, .25), (.40, .02, .17, .16), (.48, .05, .07, .06), (.50, .06, .01, .01))], 18, pick=lambda z, a: VE if 205 < a < 335 else DO)
    F2 = lambda P, x=0, w=.03, **k: g.prof(P, w, .012, x=x, **k); F2([(.55, .24), (.12, .78), (.02, .78), (.02, .24)], **DO); F2([(-1.35, .05), (-1.95, .72), (-2.02, .70), (-1.62, .06), (-1.85, -.38), (-1.78, -.40), (-1.35, -.02)], **DO); F2([(-.85, .10), (-1.05, .26), (-1.10, .10)], **DO)
    for s in (1, -1): g.join(Geo().prof([(.62, 0), (.05, .85), (-.08, .85), (.18, 0)], .035, .012, **DO), rz(-s * 1.95), (s * .22, -.12, 0)); g.join(Geo().lathe([(0, .001), (.004, .020), (-.01, .028)], 8, 'x', col='#07080a', rough=.05), ry(0 if s > 0 else math.pi), (s * .165, .09, 1.24)); [g.box((s * .245, .0, .72 - i * .07), (.02, .20, .012), 0, col='#2f3a40') for i in range(4)]
    pk.mesh('requin', g, ao=6, dist=.4, ground=False)
    # tortue
    g = Geo(); g.loft([(-.42, 0, .02, .02, 1), (-.32, .02, .20, .08, 1), (-.10, .05, .34, .14, 1), (.12, .05, .36, .15, 1), (.30, .03, .26, .10, 1), (.38, .01, .08, .04, 1)], 18, pick=lambda z, a: dict(col=('#5b4a22' if int(z * 9 + 20) % 2 ^ int(a / 40) % 2 else '#7f6a32'), rough=.4) if a < 180 else dict(col='#d8cf9c', rough=.6)); g.loft([(.34, .02, .05, .045, 1), (.46, .05, .075, .07, 1), (.55, .05, .06, .055, 1), (.60, .03, .02, .02, 1)], 12, col='#6f7a3a', rough=.6)
    for s in (1, -1): g.join(Geo().prof([(.10, 0), (.02, .28), (-.16, .62), (-.24, .64), (-.16, .30), (-.10, 0)], .03, .01, col='#6f7a3a', rough=.6), rz(-s * 1.75), (s * .24, 0, .18)); g.join(Geo().prof([(.06, 0), (-.02, .26), (-.14, .28), (-.10, 0)], .025, .01, col='#6f7a3a', rough=.6), rz(-s * 1.8), (s * .18, 0, -.28))
    pk.mesh('tortue', g)
    # épave et coffre
    g = Geo(); BO2 = dict(col='#5a4a35', rough=.95); secs = [(-4.2, 1.35), (-3, 1.7), (-1, 1.95), (1.2, 1.8), (3, 1.2), (4.6, .15)]
    for s in (1, -1):
        for (z0, w0), (z1, w1) in zip(secs, secs[1:]):
            for k in range(6):
                if (k * 7 + int(z0 * 3) + s) % 6 == 0 and k > 1: continue
                a, b = k * .26, k * .26 + .235; f = lambda w, t: (s * w * math.sin(min(1.57, .5 + t * .72)), t * 1.15 + .05); g.add([(*f(w0, a), z0), (*f(w1, a), z1), (*f(w1, b), z1), (*f(w0, b), z0)], [(0, 1, 2, 3), (3, 2, 1, 0)], col=np.array(hexc('#5a4a35')) * (.75 + .5 * rnd.random()), rough=.95)
        for z, w in secs[:-1]: g.tube([(s * w * math.sin(min(1.57, .45 + t * .72)) * .96, t * 1.15 + .05, z) for t in np.linspace(0, 1.75, 7)], .07, 5, **BO2)
    g.box((0, .08, 0), (.25, .22, 8.6), .03, **BO2); g.cyl((0, .2, 1), (.9, 5.2, .4), .13, .08, n=8, **BO2); g.cyl((-.9, 3.9, .5), (2.2, 4.4, .55), .07, n=6, **BO2); [g.join(Geo().box((0, 0, 0), (.9, .05, .5), .01, **BO2), ry(i) @ rx(.2 * i), (-.6 + .5 * i, .4, -3 + i * 1.1)) for i in range(5)]; pk.mesh('epave', g, ao=10, dist=1.5)
    g = Geo(); g.box((0, .22, 0), (.8, .42, .5), .02, **BOI); g.join(Geo().prof([(.25 * math.cos(a), .25 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .8, .01, **BOI), rx(-1.0), (0, .45, -.27) ) ; [g.box((x, .22, 0), (.06, .44, .52), .01, **dict(col='#c99a35', rough=.35, metal=1)) for x in (-.3, .3)]; [g.join(Geo().cyl((0, 0, 0), (0, .012, 0), .035, n=10, col='#ffcf4a', rough=.25, metal=1), rx(rnd.normal() * .5) @ rz(rnd.normal() * .5), (rnd.uniform(-.33, .33), .43 + rnd.random() * .06, rnd.uniform(-.2, .2))) for _ in range(46)]; pk.mesh('coffre', g, ao=12, dist=.4)
pk.save(OUT + '/lieux')
