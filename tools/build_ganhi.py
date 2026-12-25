"""Centre de Cotonou d'après les photos : marché de Ganhi, cathédrale, Dantokpa, galeries, hangars, immeubles, étals, port. Unités en mètres, façade vers +z.
Usage : python3 tools/build_ganhi.py <sortie> [noms...]"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_marina import *
BRIQ = dict(col='#b5512f', rough=.92, em=BRIQUE); BRIQ2 = dict(col='#c4552a', rough=.85); ACIER = dict(col='#8d9aa3', rough=.45, metal=.45); GRISP = dict(col='#9aa1a4', rough=.7); BLANC_T = dict(col='#e9ebe8', rough=.55, metal=.1); SOUS = dict(col='#6f777b', rough=.7, metal=.2)
JAUNE = dict(col='#e6b65c', rough=.93); JSALE = dict(col='#cf9c3c', rough=.95); BET2 = dict(col='#a59c8d', rough=.95, em=BETON); ROUGE = '#b3262a'; CREM = '#efe2c8'
def deux(g, P, e=.012, **k):                       # feuille mince visible des deux côtés
    P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); m = tuple(range(len(P))); g.add(P, [m], **k); g.add([p - n * e for p in P], [m[::-1]], **k)
def poly(g, P, haut=1, **k): g.add(P, [tuple(range(len(P)))[::1 if haut else -1]], **k)
def pan(g, P, e=.12, dessous=SOUS, **k):
    """Panneau épais : P vu de dessus dans l'ordre (x, y, z)."""
    P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); 
    if n[1] < 0: P = P[::-1]
    Q = [p - [0, e, 0] for p in P]; m = len(P); g.add(P, [tuple(range(m))], **k); g.add(Q, [tuple(range(m))[::-1]], **dessous); g.add(P + Q, [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], **k)
# ------------------------------------------------------------------ marché de Ganhi : triangle entre l'avenue Clozel et la rue, toits en dents de scie, grande corolle blanche
HALLE = json.loads(re.search(r'HALLE = (\[\[.*?\]\])', open('js/ganhi_plan.js').read())[1]); COL = []
def marche():
    A, B1, B2 = [np.array(p) for p in HALLE]; ax = (B1 + B2) / 2 - A; LG = float(np.hypot(*ax)); a = ax / LG; n = np.array([a[1], -a[0]])           # n vers l'avenue (nord-ouest)
    if (B1 - A) @ n < 0: n = -n
    e1 = (B1 - A) / np.hypot(*(B1 - A)); e2 = (B2 - A) / np.hypot(*(B2 - A)); k1 = (e1 @ n) / (e1 @ a); k2 = (e2 @ n) / (e2 @ a); IN = 3.6
    c1 = IN / math.cos(math.atan(k1)); c2 = IN / math.cos(math.atan(k2)); hi = lambda s: k1 * s - c1; lo = lambda s: k2 * s + c2            # bords de la halle
    O = A + ax * .5; W = lambda s, t, y=0: (A[0] + a[0] * s + n[0] * t - O[0], y, A[1] + a[1] * s + n[1] * t - O[1]); g = Geo(); S0, S1 = 15., LG - 5.5; SD = LG * .70; TD = (hi(SD) + lo(SD)) / 2; RA_ = 13.; RT = 17.5
    print('halle', LG, 'largeur', hi(S1) - lo(S1), 'cour', hi(SD) - lo(SD), flush=True)
    M = np.array([[a[0], 0, n[0]], [0, 1, 0], [a[1], 0, n[1]]]); inv = np.linalg.det(M) < 0
    def bl(s0, s1, t0, t1, y0, y1, **k): q = Geo(); q.box(((s0 + s1) / 2, (y0 + y1) / 2, (t0 + t1) / 2), (s1 - s0, y1 - y0, t1 - t0), 0, **k); g.join(q, m=M, at=W(0, 0))
    def solide(p, q, ep, h, y0=0):      # mur entre deux points (s, t) : collision
        P, Q = W(*p), W(*q); COL.append([round((P[0] + Q[0]) / 2, 2), round((P[2] + Q[2]) / 2, 2), round(math.dist(P, Q) / 2, 2), ep, round(-math.atan2(Q[2] - P[2], Q[0] - P[0]), 3), h, y0])
    # sol de la halle, cour de sable
    poly(g, [W(4, hi(6) if hi(6) > lo(6) else TD, .1), W(4, lo(6), .1), W(S1 + 3.5, lo(S1 + 3.5), .1), W(S1 + 3.5, hi(S1 + 3.5), .1)][::1], col='#b9b0a2', rough=.85, em=BETON); g.F[-1] = g.F[-1][::-1] if inv else g.F[-1]
    # boutiques sur les deux longs côtés : brique en bas, bandeau gris, brique en haut, volets
    def cote(bord, sg, ent):
        k = k1 if sg > 0 else k2; u = np.array([1, k]) / math.hypot(1, k); L0, L1 = S0, S1; P = 5.2
        s = L0; j = 0
        while s < L1 - .5:
            e = min(L1, s + P); m_ = (s + e) / 2; ouvert = any(abs(m_ - q) < 2.7 for q in ent) or m_ > L1 - .1
            q = Geo(); w = (e - s) * math.hypot(1, k); D = 3.5; f = 1
            def bx(x0, x1, y0, y1, z0, z1, **kk): q.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), 0, **kk)
            if not ouvert:
                bx(-w / 2, w / 2, .1, 1.0, -D, 0, **BRIQ); bx(-w / 2, w / 2, 3.3, 4.5, -D, 0, **BRIQ); bx(-w / 2, w / 2, 1.0, 3.3, -D, -.25, col='#4b5052', rough=.7); [bx(x - .22, x + .22, .1, 4.5, -.24, .04, **BRIQ) for x in (-w / 2 + .22, w / 2 - .22)]
                for i in range(2): c = (-w / 4, w / 4)[i]; bx(c - w / 4 + .3, c + w / 4 - .3, 1.05, 3.2, -.24, -.12, **(GRISP if (i + j) % 3 else dict(col='#d8622a', rough=.7))); [bx(c - w / 4 + .3, c + w / 4 - .3, 1.15 + r_ * .29, 1.28 + r_ * .29, -.12, -.06, col='#7f8689', rough=.6) for r_ in range(7)]
                bx(-w / 2 + .1, w / 2 - .1, .35, 3.1, -D - .06, -D, col=['#7a5a3a', '#4f6f86', '#8a3a2a', '#5a7a4a'][j % 4], rough=.75)
            else: bx(-w / 2, w / 2, 3.3, 4.5, -D, 0, **BRIQ); [bx(x - .25, x + .25, 0, 3.3, -.5, 0, **BRIQ) for x in (-w / 2 + .25, w / 2 - .25)]
            # étage : panneaux gris et brique orange
            bx(-w / 2, w / 2, 4.5, 4.75, -D - 1.6, .25, **GRISP); bx(-w / 2, w / 2, 4.75, 7.6, -D + .3, -.35, **(BRIQ if j % 3 == 1 else dict(col='#a9afb0', rough=.75))); bx(-w / 2 + .25, w / 2 - .25, 5.1, 7.0, -.36, -.26, **(dict(col='#5e686d', rough=.35, metal=.3) if j % 3 != 1 else dict(col='#3b4448', rough=.3))); [bx(x - .05, x + .05, 4.75, 7.6, -.36, -.18, **ACIER) for x in np.linspace(-w / 2, w / 2, 4)]
            if j % 3 != 1: [bx(-w / 2, w / 2, y, y + .06, -.3, -.2, col='#c5cacb', rough=.6) for y in np.arange(4.9, 7.5, .33)]
            bx(-w / 2, w / 2, 4.75, 5.75, -D - 1.55, -D - 1.5, col='#59636a', rough=.4, metal=.4); bx(-w / 2, w / 2, 5.75, 5.82, -D - 1.6, -D - 1.46, **ACIER)
            c = W(m_, bord(m_)); d = np.array([a[0] * u[0] + n[0] * u[1], 0, a[1] * u[0] + n[1] * u[1]]); z = np.array([-d[2], 0, d[0]]); ex = np.array([n[0], 0, n[1]]) * sg
            if z @ ex < 0: z = -z
            m = np.stack([np.cross([0, 1, 0], z), [0, 1, 0], z], 1); g.join(q, m=m, at=c)
            if not ouvert: z2 = -z * D / 2; COL.append([round(c[0] + z2[0], 2), round(c[2] + z2[2], 2), round(w / 2, 2), D / 2, round(math.atan2(m[0, 2], m[2, 2]), 3), 7.6, 0])
            s = e; j += 1
    cote(hi, 1, [44, SD]); cote(lo, -1, [38, SD - 8])
    # proue : bloc de brique à deux étages et portique d'entrée
    t0, t1 = lo(S0) + .1, hi(S0) - .1
    if t1 - t0 > 2.4: bl(S0 - .6, S0 + 3, t0, t1, .1, 7.6, **BRIQ); bl(S0 - .64, S0 - .58, t0 + .5, t1 - .5, 4.9, 7.1, col='#a9afb0', rough=.6); bl(S0 - .66, S0 - .58, t0 + .5, t1 - .5, 1.0, 3.2, col='#4a5458', rough=.4, metal=.3); solide((S0 + 1.2, t0), (S0 + 1.2, t1), 1.8, 7.6)
    # façade du fond : deux ailes de brique, entrée au milieu
    m0 = (lo(S1) + hi(S1)) / 2
    for t0, t1 in ((lo(S1), m0 - 4.4), (m0 + 4.4, hi(S1))): bl(S1 - .5, S1, t0, t1, .1, 4.5, **BRIQ); bl(S1 - .45, S1 + .05, t0 + 1, t1 - 1, 1.1, 3.1, **GRISP); bl(S1 - 3.4, S1 + .1, t0, t1, 4.5, 4.75, **GRISP); bl(S1 - .4, S1 - .1, t0, t1, 4.75, 7.6, col='#a9afb0', rough=.75); [bl(S1 - .1, S1, t0, t1, y, y + .06, col='#c5cacb', rough=.6) for y in np.arange(4.9, 7.5, .33)]; solide((S1 - .25, t0), (S1 - .25, t1), .3, 7.6)
    bl(S1 - 1.2, S1 + .3, m0 - 4.4, m0 + 4.4, 4.0, 7.6, **BRIQ); q = Geo(); q.text('MARCHÉ DE GANHI', .92, .12, bold=.01, col='#f2ece0', rough=.5, em=8); qm = np.stack([-np.array([n[0], 0, n[1]]), [0, 1, 0], [a[0], 0, a[1]]], 1); qm = qm if np.linalg.det(qm) > 0 else np.stack([np.array([n[0], 0, n[1]]), [0, 1, 0], [a[0], 0, a[1]]], 1); g.join(q, m=qm, at=W(S1 + .4, m0, 5.8))
    # toits en dents de scie : bacs blancs, panneaux solaires, sous-face d'acier, poteaux doubles
    s = 3.5; pas = 9.4; j = 0
    while s < S1 + 1:
        e = min(s + pas + 1.1, S1 + 5); b0, b1 = hi(max(s, 9)) + 2.6, hi(e) + 2.6; c0, c1 = lo(max(s, 9)) - 2.6, lo(e) - 2.6; y0, y1 = 12.4, 9.5; rec = s < 9
        def toit(t00, t01, t10, t11):
            P = [W(s, t00, y0), W(e, t10, y1), W(e, t11, y1), W(s, t01, y0)]; pan(g, P, .22, **BLANC_T); m_ = max(1, round(abs(t01 - t00 + t11 - t10) / 2 / 1.0))
            for i in range(m_): t = (i + .5) / m_; p, q_ = np.array(W(s, t00 + (t01 - t00) * t, y0 + .03)), np.array(W(e, t10 + (t11 - t10) * t, y1 + .03)); g.add([p + np.array(W(0, .06)) - W(0, 0), p - np.array(W(0, .06)) + W(0, 0), q_ - np.array(W(0, .06)) + W(0, 0), q_ + np.array(W(0, .06)) - W(0, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], col='#cfd3d1', rough=.6)
            for i in range(max(2, m_ // 2)): t = (i + .5) / max(2, m_ // 2); g.cyl(W(s + .2, t00 + (t01 - t00) * t, y0 - .35), W(e - .2, t10 + (t11 - t10) * t, y1 - .35), .07, n=4, caps=False, **ACIER)
            g.cyl(W(s + .3, t00, y0 - .5), W(s + .3, t01, y0 - .5), .14, n=6, **ACIER); g.cyl(W(e - .4, t10, y1 - .45), W(e - .4, t11, y1 - .45), .14, n=6, **ACIER)
            if j % 2 == 1 and abs(t01 - t00) > 7:
                for i in range(int(abs(t11 - t10) / 2.3) - 1):
                    if i % 4 == 3: continue
                    f = lambda ds, dt: W(s + .8 + ds * (pas - 2.2), min(t10, t11) + 1.6 + (i + dt) * 2.3, y0 + (y1 - y0) * (.8 + ds * (pas - 2.2)) / (e - s) + .12); P = [f(0, .04), f(1, .04), f(1, .96), f(0, .96)]; pan(g, P, .05, col='#1c2c4a', rough=.18, metal=.5)
        # la corolle laisse passer le jour au-dessus de la cour
        ds = max(0, max(s - SD, SD - e)); r_ = math.sqrt(max(0, 15.2 ** 2 - ds * ds)) if abs((s + e) / 2 - SD) < 15 else 0
        if r_ > 3: toit(TD + r_, b0, TD + r_, b1); toit(c0, TD - r_, c1, TD - r_)
        else: toit(c0, b0, c1, b1)
        for bo_, sg in ((hi, 1), (lo, -1)):
            for ss_ in (s + .3, e - .5):
                if ss_ < 9: continue
                t = bo_(ss_) + sg * 1.7; y = y0 - .5 if ss_ < s + 1 else y1 - .4
                if ss_ < s + 1: g.box(W(ss_, t, .45), (.9, .9, .9), .04, col='#8f9490', rough=.9); g.cyl(W(ss_, t, .9), W(ss_, t, y - 2.2), .19, n=10, caps=False, **ACIER); [g.cyl(W(ss_, t, y - 2.3), W(ss_ + d_, t + e_ * sg, y), .13, n=8, caps=False, **ACIER) for d_, e_ in ((.0, .8), (.0, -1.8), (2.4, 0))]; P = W(ss_, t); COL.append([round(P[0], 2), round(P[2], 2), .42, .42, 0, 9, 0])
        s += pas; j += 1
    # corolle : seize pétales pliés autour d'un œil rond, sur des poteaux en Y
    c = np.array(W(SD, TD)); N_ = 16; PT = lambda r, th, y: (c[0] + r * math.cos(th), y, c[2] + r * math.sin(th)); st = 2 * pi / N_
    for i in range(N_):
        th = i * st; m_ = th + st / 2; nx_ = th + st; In = lambda q, h: PT(7.2 - (.7 if h else 0), q, 13.6 + (.9 if h else 0)); Ex = lambda q, h: PT(RT + (1.4 if h else 0), q, 15.0 + (1.7 if h else 0)); Mi = lambda q, h: PT(12.4, q, 15.4 + (1.5 if h else 0))
        for u, v in ((In(th, 0), In(m_, 1)), ): pass
        for p, q_ in ((th, m_), (m_, nx_)):
            h0, h1 = (0, 1) if p == th else (1, 0)
            for (f0, f1) in ((In, Mi), (Mi, Ex)):
                P = [np.array(f0(p, h0)), np.array(f1(p, h0)), np.array(f1(q_, h1)), np.array(f0(q_, h1))]; nn = np.cross(P[1] - P[0], P[2] - P[0]); P = P if nn[1] > 0 else P[::-1]; F_ = [(0, 1, 2, 3)]; g.add(P, F_, **BLANC_T); Q = [x - [0, .14, 0] for x in P]; g.add(Q, [(3, 2, 1, 0)], **SOUS)
                for k_ in range(1, 5): t = k_ / 5; A_, B_ = P[0] + (P[1] - P[0]) * t, P[3] + (P[2] - P[3]) * t; g.cyl(A_ - [0, .24, 0], B_ - [0, .24, 0], .035, n=4, caps=False, col='#a9b1b4', rough=.5)
        g.cyl(np.array(In(th, 0)) - [0, .25, 0], np.array(Ex(th, 0)) - [0, .3, 0], .13, n=6, caps=False, **ACIER); g.cyl(np.array(In(th, 0)) - [0, .3, 0], np.array(In(nx_, 0)) - [0, .3, 0], .2, n=8, caps=False, **ACIER); g.cyl(np.array(Mi(th, 0)) - [0, .4, 0], np.array(Mi(nx_, 0)) - [0, .4, 0], .13, n=6, caps=False, **ACIER)
    for i in range(8):
        th = (i + .5) * 2 * st; P = PT(RA_ - 1.2, th, 0); g.cyl(P, (P[0], 7.4, P[2]), .26, n=12, caps=False, col='#7f95a6', rough=.4, metal=.35); g.box((P[0], .4, P[2]), (.8, .8, .8), .05, col='#b9b2a4', rough=.9); COL.append([round(P[0], 2), round(P[2], 2), .36, .36, 0, 9, 0])
        for d_ in (-st, st): Q = PT(12.4, th + d_ * .98, 15.0); g.cyl((P[0], 7.3, P[2]), Q, .19, n=10, caps=False, col='#7f95a6', rough=.4, metal=.35)
    # galerie d'étage autour de la cour, garde-corps ; jardinières de brique, palmes et bancs
    for i in range(48):
        th = i * 2 * pi / 48; u = (i + 1) * 2 * pi / 48; r0 = RA_ - .1; P = [PT(r0, th, 4.75), PT(r0, u, 4.75), PT(r0 + 2.2, u, 4.75), PT(r0 + 2.2, th, 4.75)]; pan(g, P, .3, dessous=dict(col='#b9b4a8', rough=.9), col='#a8a69e', rough=.85); g.cyl(PT(r0 + .05, th, 5.8), PT(r0 + .05, u, 5.8), .045, n=5, caps=False, **ACIER)
        for k_ in range(5): g.cyl(PT(r0 + .05, th + (u - th) * k_ / 5, 4.75), PT(r0 + .05, th + (u - th) * k_ / 5, 5.8), .016, n=3, caps=False, col='#59636a')
    g.join(Geo().lathe([(.1, 6.4), (.14, 6.3), (.14, .01)], 40, 'y', col='#d3c3a0', rough=.97), at=c)
    for i in range(4):
        th0 = i * pi / 2 + .28; th1 = th0 + pi / 2 - .56; K = 9; Z = np.linspace(th0, th1, K + 1)
        for u, v in zip(Z[:-1], Z[1:]):
            for r, y0, y1, s_ in ((6.4, .1, .62, -1), (9.4, .1, .62, 1)): P = [PT(r, u, y0), PT(r, v, y0), PT(r, v, y1), PT(r, u, y1)]; deux(g, P, .1, **BRIQ)
            for a0, a1, y, kw in ((6.3, 6.75, .66, dict(col='#a5472b', rough=.8)), (9.05, 9.5, .66, dict(col='#a5472b', rough=.8)), (6.75, 9.05, .5, dict(col='#55422e', rough=1))): deux(g, [PT(a0, u, y), PT(a0, v, y), PT(a1, v, y), PT(a1, u, y)], **kw)
        for z_ in (Z[0], Z[-1]): deux(g, [PT(6.4, z_, .1), PT(9.4, z_, .1), PT(9.4, z_, .62), PT(6.4, z_, .62)], .1, **BRIQ)
        for k_ in range(3): th = th0 + (th1 - th0) * (k_ + .5) / 3; P = PT(7.9, th, 0); COL.append([round(P[0], 2), round(P[2], 2), 1.9, 1.75, round(-th + pi / 2, 3), .95, 0])
    marche.meta = dict(bo=COL, cour=[round(float(c[0] + O[0]), 2), round(float(c[2] + O[1]), 2)], o=[round(float(v), 2) for v in O], entree=[round(float(v), 2) for v in np.array(W(S1 + 6, m0))[[0, 2]] + O]); return g
# ------------------------------------------------------------------ cathédrale Notre-Dame : rayures rouges et blanches
def cathedrale():
    g = Geo(); W, D, H, F = 15.6, 38., 9.6, 15.8; PASB = .42; RG = dict(col=ROUGE, rough=.88); CR = dict(col=CREM, rough=.9)
    def raye(q, demi, h, y0=1.5, z=0, x0=None):          # bandes : demi(y) donne la demi-largeur
        y = y0; i = 0
        while y < h - .01:
            e = min(h, y + (PASB * .55 if i % 2 else PASB)); a, b = demi(y), demi(e); q.add([(-a, y, z), (a, y, z), (b, e, z), (-b, e, z)], [(0, 1, 2, 3)], **(CR if i % 2 == 0 else RG)); 
            if i % 2: k = max(1, int(2 * a / .62)); [q.add([(x - .012, y, z + .004), (x + .012, y, z + .004), (x + .012, e, z + .004), (x - .012, e, z + .004)], [(0, 1, 2, 3)], col='#d9b9a0', rough=.9) for x in np.linspace(-a, a, k)[1:-1] if abs(x) < b]
            y = e; i += 1
    def arc_raye(q, x, y, r0, r1, z, n=26, demi=pi):      # claveaux alternés
        for i in range(n):
            a, b = i / n * demi, (i + 1) / n * demi; P = [(x + r * math.cos(t), y + r * math.sin(t), z) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]; q.add(P, [(0, 1, 2, 3)], **(RG if i % 2 else CR))
        if r0 > .1:
            for i in range(n): a, b = i / n * demi, (i + 1) / n * demi; q.add([(x + r0 * math.cos(a), y + r0 * math.sin(a), z), (x + r0 * math.cos(b), y + r0 * math.sin(b), z), (x + r0 * math.cos(b), y + r0 * math.sin(b), z - .32), (x + r0 * math.cos(a), y + r0 * math.sin(a), z - .32)], [(0, 1, 2, 3)], **(RG if i % 2 else CR))
    def ouverture(q, x, y0, w, h, z, bois='#a8642c', vit=1, r=0):
        rr = w / 2; ys = y0 + h - rr; B(q, x - rr, x + rr, y0, ys, z - .1, z + .012, col='#5a2f16', rough=.7)
        for s in (1, -1): B(q, x + (.04 if s > 0 else -rr + .06), x + (rr - .06 if s > 0 else -.04), y0 + .05, ys - .05, z, z + .06, col=bois, rough=.55, em=BOIS); [B(q, x + s * rr * .5 - rr * .32, x + s * rr * .5 + rr * .32, y0 + .3 + j * (ys - y0 - .4) / 4, y0 + .22 + (j + .8) * (ys - y0 - .4) / 4, z + .06, z + .09, col='#8f5222', rough=.6) for j in range(4)]
        n = 14; P = [(x, ys, z + .02)] + [(x + rr * math.cos(t), ys + rr * math.sin(t), z + .02) for t in np.linspace(0, pi, n)]; q.add(P, [(0, i, i + 1) for i in range(1, n)], col='#2f5a4a' if vit else '#4a2512', rough=.15, metal=.1, em=5); [q.cyl((x, ys, z + .05), (x + rr * math.cos(t), ys + rr * math.sin(t), z + .05), .03, n=4, caps=False, col=bois) for t in (pi / 4, pi / 2, 3 * pi / 4)]; B(q, x - rr, x + rr, ys - .06, ys + .06, z, z + .1, col=bois, rough=.6)
    dem = lambda y: W / 2 if y < H else max(.05, W / 2 * (F - y) / (F - H) + .0)
    # façade
    q = Geo(); raye(q, dem, F); B(q, -W / 2 - .1, W / 2 + .1, 0, 1.5, -.3, .14, col='#d9ceb4', rough=.9, em=ROCHE)
    for r in (3.4, 2.75, 2.1): arc_raye(q, 0, 3.4, r - .62, r, .32 - (3.4 - r) * .22 + .0, 30); [B(q, s * r - (.62 if s > 0 else 0), s * r + (0 if s > 0 else .62), 1.5, 3.4, -.2, .32 - (3.4 - r) * .22, **CR) for s in (1, -1)]; [B(q, s * r - (.63 if s > 0 else 0), s * r + (0 if s > 0 else .63), 1.5 + j * .65, 1.75 + j * .65, -.2, .33 - (3.4 - r) * .22, **RG) for s in (1, -1) for j in range(3)]
    ouverture(q, 0, .2, 2.96, 4.7, .16); 
    for s in (1, -1): ouverture(q, s * 5.6, .2, 1.5, 3.6, .16); arc_raye(q, s * 5.6, 3.05, .75, 1.35, .17, 16)
    P = [(1.25 * math.cos(t), 9.9 + 1.25 * math.sin(t)) for t in np.linspace(pi / 8, 2 * pi + pi / 8, 9)[:-1]]; P2_ = [(1.0 * math.cos(t), 9.9 + 1.0 * math.sin(t)) for t in np.linspace(pi / 8, 2 * pi + pi / 8, 9)[:-1]]; q.add([(x, y, .16) for x, y in P + P2_], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], col='#d9cfb4', rough=.8); q.add([(x, y, .05) for x, y in P2_], [tuple(range(8))], col='#1f3a44', rough=.15, metal=.1, em=5); [q.cyl((x0, y0, .1), (x1, y1, .1), .04, n=4, col='#4a3a2a') for x0, y0, x1, y1 in ((-1, 9.9, 1, 9.9), (0, 8.9, 0, 10.9))]
    for x, y in ((-4.2, 8.4), (4.2, 8.4), (-2.6, 12.4), (2.6, 12.4)): q.join(Geo().box((0, 0, 0), (.55, .55, .3), .03, col='#8a8478', rough=.7).box((0, 0, .1), (.36, .36, .16), 0, col='#241c18'), m=rz(pi / 4), at=(x, y, .05))
    for s in (1, -1):      # rampants, contreforts, pinacles
        a, b = np.array([s * (W / 2 + .5), H - .2, .1]), np.array([0, F + .3, .1]); d = b - a; ln = np.linalg.norm(d); q.join(Geo().box((0, 0, -.25), (ln, .5, 1.0), .04, col='#a81f22', rough=.8), m=rz(math.atan2(d[1], d[0])), at=(a + b) / 2)
        for x in (s * (W / 2 - .2), s * 3.95):
            h = H + 1.8 if abs(x) > 5 else H + 2.2 * 0 + 1.6; u = Geo(); raye(u, lambda y: .55, h, 1.5, .42); raye(u, lambda y: .5, h, 1.5, 0); B(u, -.55, .55, 0, h, -.6, .40, **CR); q.join(u, at=(x, 0, 0)); y = 1.5; i = 0
            while y < h - .01:
                e = min(h, y + (PASB * .55 if i % 2 else PASB))
                if i % 2: [B(q, x + t * .56 - .01, x + t * .56 + .01, y, e, -.6, .42, **RG) for t in (1, -1)]
                y = e; i += 1
            if abs(x) > 5: B(q, x - .75, x + .75, h, h + .3, -.75, .6, .03, **RG); q.add([(x - .5, h + .3, .4), (x + .5, h + .3, .4), (x + .5, h + .3, -.6), (x - .5, h + .3, -.6), (x, h + 1.3, -.1)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], col='#d9cfb4', rough=.8)
    for a, b, c in (((-.13, .13), (0, 1.7), 0), ((-.6, .6), (.95, 1.2), 0)): B(q, *a, F + .3 + b[0], F + .3 + b[1], -.12, .12, .03, col='#d9d2c0', rough=.7)
    g.join(q, at=(0, 0, D / 2))
    # flancs : portes cintrées, contreforts rouges en gueule, soubassement
    for s in (1, -1):
        q = Geo(); raye(q, lambda y: D / 2 - .3, H - .6); B(q, -D / 2, D / 2, 0, 1.5, -.3, .12, col='#d9ceb4', rough=.9, em=ROCHE)
        for i in range(8): x = -D / 2 + 2.6 + i * (D - 5.2) / 7; ouverture(q, x, .15, 1.9, 4.1, .14); arc_raye(q, x, 3.3, .95, 1.6, .15, 18); xx = x + (D - 5.2) / 14; i < 7 and (B(q, xx - .45, xx + .45, 6.1, 7.6, 0, .75, .05, **RG), B(q, xx - .35, xx + .35, 5.5, 6.1, 0, .45, .05, **RG), q.cyl((xx + .7, 0, .1), (xx + .7, H - .6, .1), .07, n=6, caps=False, col='#e8e4da'))
        g.join(q, m=ry(s * pi / 2), at=(s * W / 2, 0, 0))
    q = Geo(); raye(q, dem, F); g.join(q, m=ry(pi), at=(0, 0, -D / 2))
    for s in (1, -1): pan(g, [(s * (W / 2 + .9), H - .75, D / 2 - .3), (s * (W / 2 + .9), H - .75, -D / 2 - .5), (0, F - .05, -D / 2 - .5), (0, F - .05, D / 2 - .3)], .16, col='#6b5a50', rough=.8, em=TOLE)
    g.cyl((0, F, -D / 2), (0, F, D / 2 - .3), .14, n=6, col='#5a4a42')
    # clocher carré rayé
    T = 5.0; HT = 27.; tx, tz = -W / 2 - T / 2 + .6, -D / 2 + 7
    for i in range(4):
        q = Geo(); raye(q, lambda y: T / 2, HT); [ouverture(q, x, y, .9, 3.0, .04, vit=0) for x in (-1.1, 1.1) for y in (20.4,)]; [(B(q, -.35, .35, y, y + 1.7, 0, .05, col='#2a1f1a', rough=.6), B(q, -.5, .5, y - .15, y, 0, .2, **CR)) for y in (6, 11, 16)]; g.join(q, m=ry(i * pi / 2), at=(tx + T / 2 * [0, 1, 0, -1][i], 0, tz + T / 2 * [1, 0, -1, 0][i]))
    B(g, tx - T / 2 - .4, tx + T / 2 + .4, HT, HT + .5, tz - T / 2 - .4, tz + T / 2 + .4, .05, **CR); [B(g, tx + a * (T / 2) - .3, tx + a * (T / 2) + .3, HT + .5, HT + 1.9, tz + b * (T / 2) - .3, tz + b * (T / 2) + .3, .03, **RG) for a in (1, -1) for b in (1, -1)]
    g.add([(tx - T / 2, HT + .5, tz + T / 2), (tx + T / 2, HT + .5, tz + T / 2), (tx + T / 2, HT + .5, tz - T / 2), (tx - T / 2, HT + .5, tz - T / 2), (tx, HT + 5.2, tz)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], col='#8a2f2a', rough=.7); B(g, tx - .1, tx + .1, HT + 5, HT + 7.6, tz - .1, tz + .1, **ALU); B(g, tx - .75, tx + .75, HT + 6.4, HT + 6.62, tz - .1, tz + .1, **ALU)
    # parvis et haut-parleurs
    for i in range(3): B(g, -7 - i * .4, 7 + i * .4, 0, .16 * (3 - i), D / 2, D / 2 + 1.2 + i * .4, col='#b9ad98', rough=.9, em=BETON)
    g.cyl((6.6, 0, D / 2 + 1.6), (6.6, 5.6, D / 2 + 1.6), .06, n=6, col='#8a8f92'); [g.join(Geo().lathe([(0, .06), (.25, .1), (.55, .30), (.57, .28), (.3, .03)], 14, 'z', col='#5b6064', rough=.5, metal=.3), m=ry(r), at=(6.6, 5.3, D / 2 + 1.6)) for r in (.5, -1.2)]; return g
# ------------------------------------------------------------------ Dantokpa
def lettres(g, t, h, at, cols=('#1d6b3a', '#e0b020', '#b3262a'), m=None):   # enseigne peinte sur panneau
    L = len(t) * h * .62; q = Geo(); B(q, -L / 2 - .5, L / 2 + .5, -h * .8, h * .8, -.12, 0, col='#cbb183', rough=.85); q.text(t, h, .05, bold=.02, at=(0, 0, .03), col='#22262a', rough=.6); B(q, -L / 2 - .5, L / 2 + .5, h * .8, h * .8 + .12, -.14, .02, col=cols[0]); B(q, -L / 2 - .5, L / 2 + .5, -h * .8 - .12, -h * .8, -.14, .02, col=cols[2])
    for i in range(int(L / 3) + 1): x = -L / 2 + i * 3; q.cyl((x, -h * .8 - 2, -.6), (x, h * .7, -.14), .05, n=4, col='#5a5d60')
    g.join(q, m=m, at=at)
def dantokpa():   # grand bâtiment : trois niveaux de béton brut, terrasse, enseigne sur le toit
    g = Geo(); W, D, H = 66., 26., 4.0
    B(g, -W / 2, W / 2, 0, 3 * H, -D / 2 + 1.4, D / 2 - 1.4, col='#a89a86', rough=.95, em=BETON)
    def f(q, L, i):
        n = round(L / 3.7); a = L / n
        for j in range(3):
            y = j * H; B(q, -L / 2, L / 2, y + H - .5, y + H - .1, -.1, 1.45, col='#c1b49e', rough=.93, em=BETON); 
            for k in range(n + 1): B(q, -L / 2 + k * a - .2, -L / 2 + k * a + .2, y, y + H - .5, 1.0, 1.4, col='#b8aa94', rough=.95, em=BETON)
            for k in range(n):
                x = -L / 2 + (k + .5) * a; t = (k * 5 + j * 3 + i) % 7
                if j == 0: B(q, x - a * .4, x + a * .4, .1, 2.9, .0, .06, col=['#3f5a6a', '#7a3a24', '#51606a', '#8a6a3a', '#2f5a44', '#6a6a64', '#574a40'][t], rough=.7, em=TOLE)
                elif t < 5: B(q, x - .85, x + .85, y + .6, y + 2.7, 0, .05, col='#1c1a18', rough=.7); B(q, x - .95, x + .95, y + .5, y + .6, 0, .2, **BET2)
                else: B(q, x - a * .42, x + a * .42, y, y + H - .6, 0, .05, col='#8d5b3e', rough=.95, em=BRIQUE)
            if j: B(q, -L / 2, L / 2, y, y + .85, 1.28, 1.4, col='#cbbd9f' if j == 1 else '#b9aa90', rough=.94)
    boite(g, W - 2.8, D - 2.8, 3 * H, f); B(g, -W / 2 - .5, W / 2 + .5, 3 * H, 3 * H + .35, -D / 2 - .5, D / 2 + .5, col='#cdbfa4', rough=.95, em=BETON); [B(g, x0, x1, 3 * H + .35, 3 * H + 1.1, z0, z1, col='#a8432e', rough=.9) for x0, x1, z0, z1 in ((-W / 2 - .3, W / 2 + .3, D / 2 + .1, D / 2 + .35), (-W / 2 - .3, W / 2 + .3, -D / 2 - .35, -D / 2 - .1), (-W / 2 - .35, -W / 2 - .1, -D / 2, D / 2), (W / 2 + .1, W / 2 + .35, -D / 2, D / 2))]
    B(g, -12, 14, 3 * H + .35, 3 * H + 3.4, -5, 4, col='#b9ab92', rough=.95); B(g, -13, 15, 3 * H + 3.4, 3 * H + 3.7, -6, 5, col='#cdbfa4', rough=.95); lettres(g, 'MARCHÉ DANTOKPA', 2.3, (0, 3 * H + 6.3, 4.5)); lettres(g, 'MARCHÉ DANTOKPA', 2.3, (0, 3 * H + 6.3, -5.5), m=ry(pi))
    for x in (-24, -17, 20, 27): [g.cyl((x + a, 3 * H + .3, b), (x + a, 3 * H + 2.6, b), .06, n=5, col='#7a7d80') for a in (-2, 2) for b in (-4, 4)]; B(g, x - 2.6, x + 2.6, 3 * H + 2.6, 3 * H + 2.75, -5, 5, col='#d9c24a' if x in (-24, 20) else '#9a9d98', rough=.7, em=TOLE)
    g.treillis((29, 3 * H, -8), (29, 3 * H + 16, -8), 1.0, .4, 12, r=.04, col='#b9443a', rough=.6); return g
def galerie():    # galerie marchande jaune à deux niveaux : balcon sur poutres, garde-corps brun, portes de fer
    g = Geo(); L, D, H = 24., 9., 3.9; B(g, -L / 2, L / 2, 0, 2 * H, -D, 0, **JAUNE); n = 6; a = L / n; FER = ['#6b3a24', '#5a3a2a', '#7a4a2e', '#4a4038']
    for k in range(n):
        x = -L / 2 + (k + .5) * a; o = k in (1, 4)
        if o: B(g, x - 1.45, x + 1.45, .02, 2.9, -.02, .02, col='#1d1712', rough=.9); [B(g, x + s * 1.75 - .3, x + s * 1.75 + .3, .05, 2.9, .02, .16, col=FER[k % 4], rough=.6, em=TOLE) for s in (1, -1)]; [g.join(Geo().box((0, 0, 0), (.95, .34, .6), .13, 2, col=['#e6e0d2', '#d9c9d6', '#7f9fc4'][(i + k) % 3], rough=.95), m=ry(R(-.1, .1)), at=(x - .7 + (i % 2) * .98, .22 + (i // 2) * .33, .34)) for i in range(12)]
        else: [B(g, x + s * .74 - .7, x + s * .74 + .7, .05, 2.9, 0, .07, col=FER[k % 4], rough=.6, em=TOLE) for s in (1, -1)]; [B(g, x - 1.45, x + 1.45, y, y + .06, .07, .11, col='#3a2a20') for y in (.6, 1.5, 2.4)]
        for y0 in (3.05, H + 2.75):       # claustras
            B(g, x - .75, x + .75, y0, y0 + .5, 0, .03, col='#4a3a22', rough=.9); [g.join(Geo().box((0, 0, 0), (.05, .62, .05), 0, **JSALE), m=rz(s * .8), at=(x - .6 + i * .3, y0 + .25, .05)) for i in range(5) for s in (1, -1)]
        B(g, x - .55, x + .55, H + .1, H + 2.3, 0, .05, col=FER[(k + 1) % 4], rough=.6); B(g, x + 1.0, x + 1.7, H + 1.2, H + 2.2, 0, .04, col='#2a2420', rough=.5)
    B(g, -L / 2, L / 2, H - .35, H, 0, 2.3, col='#b7a483', rough=.95, em=BETON); B(g, -L / 2, L / 2, H - .4, H + .22, 2.2, 2.38, col='#cdbd9b', rough=.95, em=BETON); B(g, -L / 2, L / 2, 2 * H, 2 * H + .3, -D, 2.6, col='#b7a483', rough=.95, em=BETON); B(g, -L / 2, L / 2, 2 * H - .1, 2 * H + .55, 2.5, 2.68, col='#d9b45a', rough=.95)
    for k in range(n + 1): x = -L / 2 + k * a; x = min(max(x, -L / 2 + .16), L / 2 - .16); g.add([(x + s * .15, y, z) for s in (1, -1) for y, z in ((H - .35, 2.2), (H - .35, 0), (H - .95, 0), (H - .6, 2.2))], [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (2, 3, 7, 6)[::-1]], **JSALE); g.add([(x + s * .15, y + H, z) for s in (1, -1) for y, z in ((H, 2.5), (H, 0), (H - .6, 0), (H - .25, 2.5))], [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (2, 3, 7, 6)[::-1]], **JSALE); g.cyl((x, H, 2.28), (x, H + 1.1, 2.28), .035, n=5, col='#7a3a24', rough=.7)
    for y in (.3, .55, .8, 1.1): g.cyl((-L / 2, H + y, 2.28), (L / 2, H + y, 2.28), .026 if y < 1 else .04, n=5, caps=False, col='#7a3a24', rough=.7)
    B(g, -L / 2, L / 2, 0, .12, 0, 1.1, col='#a59a86', rough=.95, em=BETON); return g
ROUIL = [('#8a4a2e', '#7a3f28', '#9a5a3a'), ('#9a948a', '#8a857c', '#a39d92'), ('#7a5a48', '#93674a', '#6a5040'), ('#4f7f93', '#5a8a9c', '#46727f')]
def hangar(v):    # abri de tôle du marché : poteaux de bois, tôles rouillées, établis
    g = Geo(); W, D = 9., 7.; h = 2.7
    for x in np.linspace(-W / 2 + .2, W / 2 - .2, 4): [g.cyl((x, 0, z), (x + R(-.05, .05), h + (.55 if z < 0 else 0), z), .06, n=5, col='#6b533c', rough=.95) for z in (-D / 2 + .3, D / 2 - .4)]
    for i in range(3): x0 = -W / 2 - .3 + i * (W + .6) / 3; e = R(-.06, .06); tole(g, (x0, h + e, D / 2 + .4), (x0 + (W + .6) / 3 + .1, h + e, D / 2 + .4), (x0 + (W + .6) / 3 + .1, h + .75 + e, -D / 2 - .2), (x0, h + .75 + e, -D / 2 - .2), col=ROUIL[(v + (i == 1) * 2) % 4], pas=.42)
    for i in range(9): g.join(Geo().box((0, 0, 0), (R(.3, .5), .16, R(.3, .4)), .02, col='#6f6a62', rough=.95), at=(R(-W / 2, W / 2), h + .42 + R(-.05, .05), R(-1, 1)))
    C = ['#c62a2a', '#f1b323', '#4f8f2f', '#d9772b', '#e8dcc0', '#2c6fa5', '#7a2f5c']
    for x in (-2.9, 0, 2.9):
        B(g, x - 1.2, x + 1.2, .75, .82, .6, 2.6, col='#7a5f42', rough=.9, em=BOIS); [g.cyl((x + a, 0, b), (x + a, .75, b), .035, n=4, col='#6b533c') for a in (-1.1, 1.1) for b in (.7, 2.5)]
        for i in range(8): c = C[(i + v + int(x)) % 7]; X_, Z_ = x - .85 + (i % 4) * .56, 1.05 + (i // 4) * .95; g.join(Geo().lathe([(0, .17), (.13, .25), (.15, .25)], 8, 'y', col=['#b7b2a6', '#2f7fc0', '#c23a2a'][i % 3], rough=.5), at=(X_, .82, Z_)); g.join(Geo().lathe([(0, .24), (.1, .16), (.16, .02)], 8, 'y', col=c, rough=.7), at=(X_, .95, Z_))
    B(g, -W / 2, W / 2, 0, 2.4, -D / 2 + .1, -D / 2 + .2, col='#5a4a3a', rough=.95, em=BOIS); return g
def parasol(v):   # grand parasol de vendeuse, bassines, tabourets
    g = Geo(); PALS = [['#8a2c24', '#c9d44a', '#d9d6cb', '#5a1f1a'], ['#1f4fa8', '#1f4fa8', '#2a5fc0', '#1f4fa8'], ['#1f7a5a', '#239068', '#1f7a5a', '#f0ede2'], ['#e2b32c', '#f0c83a', '#e2b32c', '#d9a020']][v]; n = 8; r, y0, y1 = 1.75, 2.05, 2.62; cx, cz = 0, -.35
    g.cyl((cx, 0, cz), (cx, y1, cz), .03, n=6, col='#c9ccca', rough=.4, metal=.4); g.cyl((cx, 0, cz), (cx, .16, cz), .26, n=10, col='#9a958a', rough=.95)
    for i in range(n):
        a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; P = [(cx, y1, cz)] + [(cx + r * .55 * math.cos(t), y1 - .2, cz + r * .55 * math.sin(t)) for t in (a, b)] + [(cx + r * math.cos(t), y0, cz + r * math.sin(t)) for t in (a, b)] + [(cx + r * math.cos(t), y0 - .22, cz + r * math.sin(t)) for t in (a, b)]
        for F_ in ((0, 2, 1), (1, 2, 4, 3), (3, 4, 6, 5)): deux(g, [P[q] for q in F_], .02, col=PALS[i % 4], rough=.85)
        g.cyl((cx, y1 - .5, cz), P[3], .009, n=3, caps=False, col='#9a9d98')
    C = ['#c62a2a', '#f1b323', '#4f8f2f', '#d9772b', '#e8dcc0', '#8a2f3c', '#e6c65a']
    B(g, -1.0, 1.0, .42, .5, .1, 1.0, col='#7a5f42', rough=.9, em=BOIS); [B(g, x - .05, x + .05, 0, .42, .2, .9, col='#6b533c') for x in (-.85, .85)]
    for i in range(7):
        x, z, y = ((-.7 + i * .47, .55, .5) if i < 4 else (-1.0 + (i - 4) * .95, 1.45, 0)); s = .24 if i < 4 else .34; g.join(Geo().lathe([(0, s * .72), (s * .5, s), (s * .58, s * 1.03), (s * .5, s * .92)], 12, 'y', col=['#2f7fc0', '#c23a2a', '#d8dadb', '#2f8f5a', '#23262a'][(i + v) % 5], rough=.45), at=(x, y, z)); c = C[(i * 3 + v) % 7]
        for k in range(8): t = k / 6 * 2 * pi; e = s * .52 if k < 6 else s * .16; q = s * .30; g.join(Geo().lathe([(-q, .01), (-q * .5, q * .86), (q * .5, q * .86), (q, .01)], 6, 'y', col=teinte(c, .12), rough=.55), at=(x + e * math.cos(t), y + s * .62 + (q if k > 5 else 0), z + e * math.sin(t)))
    g.box((-.55, .18, -1.05), (.36, .36, .36), .04, col='#b03a2e', rough=.6); return g
def sac(q, c, b, m, at): s = Geo(); s.box((0, 0, 0), (1.0, .40, .62), .16, 2, col=c, rough=.95); s.box((0, 0, 0), (1.004, .06, .40), 0, col=b, rough=.95); q.join(s, m=m, at=at)
def sacs(v):      # sacs de cent kilos, bassines de maïs, vieux pneu
    g = Geo(); C = [('#ddd6c6', '#9a2f3a'), ('#7f9fc4', '#c94f4a'), ('#e6e0d2', '#7a2f5c')]
    for i in range(14 if v == 0 else 6):
        if v == 0: k = i % 4; j = i // 4; sac(g, *C[(j + (k > 1)) % 3], ry(R(-.08, .08) + (j % 2) * .05), (-1.55 + k * 1.03 + (j % 2) * .1, .2 + j * .38, 0))
        else: sac(g, *C[i % 3], rz(pi / 2 + R(-.1, .1)) @ rx(R(-.1, .1)), (-1.2 + (i % 3) * .75, .52, -.5 + (i // 3) * .7))
    for i, (x, z, r, c) in enumerate(((-.9, 1.25, .42, '#1d2024'), (.15, 1.45, .40, '#2c8f8a'), (1.1, 1.2, .38, '#1d2024'))): g.join(Geo().lathe([(0, r * .72), (r * .55, r), (r * .6, r * 1.04), (r * .5, r * .95)], 14, 'y', col=c, rough=.5), at=(x, 0, z)); g.join(Geo().lathe([(r * .42, r * .93), (r * .62, r * .4), (r * .68, .01)], 14, 'y', col='#e6d7a8', rough=.95), at=(x, 0, z))
    return g
def pousse():     # pousse-pousse chargé de sacs
    g = Geo(); FE = dict(col='#4a3a30', rough=.7, metal=.3)
    for s in (1, -1):
        g.join(wheel_(.36, .09), at=(s * .62, .36, 0)); g.tube([(s * .42, .62, -1.3), (s * .42, .62, .9), (s * .40, .78, 2.1)], .03, 6, **FE)
    g.cyl((-.62, .36, 0), (.62, .36, 0), .03, n=6, **FE); g.cyl((-.40, .78, 2.1), (.40, .78, 2.1), .03, n=6, **FE); B(g, -.5, .5, .62, .68, -1.35, 1.0, col='#7a5f42', rough=.9, em=BOIS); [g.cyl((s * .3, 0, .9), (s * .3, .62, .9), .025, n=5, **FE) for s in (1, -1)]
    for i in range(5): sac(g, '#ddd6c6', '#9a2f3a', ry(R(-.12, .12)), (R(-.05, .05), .89 + (i // 2) * .39, -.75 + (i % 2) * .8 + (i // 2) * .1)); 
    return g
def wheel_(r, w): return Geo().lathe([(-w / 2, r * .8), (-w / 2, r * .96), (0, r), (w / 2, r * .96), (w / 2, r * .8)], 18, 'x', col='#1b1b1c', rough=.9).lathe([(-w / 3, r * .8), (-w / 4, r * .1), (w / 4, r * .1), (w / 3, r * .8)], 18, 'x', col='#8a8d90', rough=.5, metal=.5)
def reine():      # rond de brique de Tokpa : vendeuse de bronze, panier sur la tête
    g = Geo(); g.lathe([(0, 1.7), (.5, 1.75), (2.0, 2.5), (2.6, 3.2), (3.0, 3.3), (3.0, .02)], 30, 'y', col='#a5563c', rough=.92, em=BRIQUE); g.lathe([(2.98, 3.4), (3.2, 3.4), (3.2, .02)], 30, 'y', col='#b9684a', rough=.9); BR = dict(col='#7a5a3a', rough=.45, metal=.7)
    g.join(Geo().lathe([(0, .62), (.3, .60), (1.1, .44), (1.5, .36), (1.75, .28), (2.15, .34), (2.45, .30), (2.55, .12), (2.72, .11)], 18, 'y', **BR), at=(0, 3.2, 0)); g.join(Geo().lathe([(-.2, .02), (-.12, .14), (.02, .18), (.14, .15), (.22, .04)], 14, 'y', **BR), at=(0, 6.08, 0)); g.join(Geo().lathe([(0, .3), (.05, .5), (.28, .62), (.32, .6), (.2, .45), (.42, .02)], 18, 'y', **BR), at=(0, 6.28, 0))
    for s in (1, -1): g.tube([(s * .30, 5.55, 0), (s * .62, 5.8, .05), (s * .50, 6.35, .05)] if s > 0 else [(-.30, 5.55, 0), (-.52, 5.1, .12), (-.30, 4.75, .34)], [.095, .075, .055], 8, **BR)
    return g
# ------------------------------------------------------------------ immeubles
def arcade():     # longue barre jaune de Saint-Michel : piliers rouge brique, escaliers et passerelle au-dessus de la rue
    g = Geo(); W, D, H, fl = 36., 15., 3.35, 4; h = 4.4 + fl * H; RB = dict(col='#9c4a30', rough=.9); B(g, -W / 2, W / 2, 0, h, -D / 2, D / 2 - 2.4, **JAUNE); z = D / 2 - 2.4; n = 12; a = W / n
    for j in range(fl):
        y = 4.4 + j * H; B(g, -W / 2, W / 2, y - .15, y + .2, z, z + 1.0, col='#ecd08a', rough=.9); B(g, -W / 2, W / 2, y + .2, y + 1.15, z + .85, z + 1.0, **(JAUNE if j % 2 else JSALE))
        for k in range(n):
            x = -W / 2 + (k + .5) * a; B(g, x - 1.05, x + 1.05, y + 1.2, y + 2.6, z, z + .04, col='#3a4a50', rough=.14, metal=.15, em=5); B(g, x - 1.15, x + 1.15, y + 2.6, y + 2.75, z, z + .7, col='#ecd08a', rough=.9); B(g, x - .03, x + .03, y + 1.2, y + 2.6, z + .04, z + .07, col='#d9d2c0')
            if (k * 3 + j) % 7 == 0: g_clim(g, x + .2, y + .8) if False else B(g, x + .1, x + .9, y + .35, y + .9, z + 1.0, z + 1.3, col='#dcdad4', rough=.6)
    for k in range(n + 1): x = min(max(-W / 2 + k * a, -W / 2 + .3), W / 2 - .3); B(g, x - .3, x + .3, 4.2, h + .4, z, z + 1.35, .03, **RB)
    B(g, -W / 2, W / 2, h, h + 1.1, z - .2, z + 1.4, **JAUNE); B(g, -W / 2, W / 2, h + 1.1, h + 1.3, z - .3, z + 1.55, col='#ecd08a', rough=.9); B(g, -W / 2, W / 2, h, h + .02, -D / 2, z, col='#a39d92', rough=.96); [B(g, x0, x1, h, h + 1, z0, z1, **JAUNE) for x0, x1, z0, z1 in ((-W / 2, W / 2, -D / 2, -D / 2 + .25),)]; B(g, -4, 4, h, h + 3.2, -5, 1.5, **JAUNE); B(g, -4.3, 4.3, h + 3.2, h + 3.5, -5.3, 1.8, **RB)
    C = ['#2c6fa5', '#b03a2e', '#2f7d4f', '#d9d6cd', '#3c3f45', '#8a6d1f', '#7a2f5c', '#d9772b']
    for k in range(n): x = -W / 2 + (k + .5) * a; B(g, x - 1.25, x + 1.25, 1.3, 3.5, z, z + .06, col='#26333a' if k % 3 else '#6b6f72', rough=.15 if k % 3 else .6, metal=.2, em=5 if k % 3 else 0); B(g, x - 1.35, x + 1.35, 3.5, 4.15, z, z + .25, col=C[(k * 5) % 8], rough=.7); k % 2 == 0 and deux(g, [(x - 1.3, 3.5, z + .25), (x + 1.3, 3.5, z + .25), (x + 1.3, 3.0, z + 1.7), (x - 1.3, 3.0, z + 1.7)], col=C[(k * 3 + 1) % 8], rough=.85)
    B(g, -W / 2, W / 2, 1.05, 1.25, z, D / 2, col='#c9b48a', rough=.93, em=BETON); B(g, -W / 2, W / 2, 0, 1.05, z, D / 2 - .1, **JSALE); [B(g, -W / 2 + .2, W / 2 - .2, y, y + .05, D / 2 - .1, D / 2 - .05, col='#e8e4da', rough=.5) for y in (1.7, 2.15)]; [g.cyl((x, 1.2, D / 2 - .08), (x, 2.18, D / 2 - .08), .03, n=4, col='#e8e4da') for x in np.arange(-W / 2 + .2, W / 2, 1.7)]
    return g
def verre():      # immeuble de verre bleu de Ganhi, bandeaux blancs, angle arrondi
    g = Geo(); W, D, fl, H = 24., 20., 7, 3.5; h = 4.4 + fl * H; R0 = 5.; pts = [(-W / 2, -D / 2), (W / 2, -D / 2)] + [(W / 2 - R0 + R0 * math.cos(t), D / 2 - R0 + R0 * math.sin(t)) for t in np.linspace(0, pi / 2, 9)] + [(-W / 2, D / 2)]
    def anneau(y0, y1, e, **k): Q = [(x * (1 + e / 12), z * (1 + e / 10)) for x, z in pts]; m = len(Q); g.add([(x, y0, z) for x, z in Q] + [(x, y1, z) for x, z in Q], [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)] + [tuple(range(m)), tuple(range(m, 2 * m))[::-1]], **k)
    for i in range(len(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]; L = math.hypot(x1 - x0, z1 - z0); m = max(1, round(L / 1.7))
        for k in range(m):
            for j in range(fl + 1):
                y, e = (0.2, 4.0) if j == 0 else (4.4 + (j - 1) * H + .9, 4.4 + j * H); p, q = [(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in (k / m, (k + 1) / m)]; g.add([(p[0], y, p[1]), (p[0], e, p[1]), (q[0], e, q[1]), (q[0], y, q[1])], [(0, 1, 2, 3)], col=np.array((.16, .42, .60)) * R(.75, 1.25), rough=.1, metal=.25, em=5)
            g.cyl((*(p := (x0 + (x1 - x0) * k / m, .2, z0 + (z1 - z0) * k / m)),), (p[0], h, p[2]), .06, n=4, caps=False, **ALU)
    for j in range(fl + 1): y = 4.0 + j * H; anneau(y, y + 1.3 if j < fl else y + 1.6, .22, **PL)
    anneau(0, .2, .3, **BET); toiture(g, W - 4, D - 4, h + 1.1, (0, 0), .4); return g
def beige():      # tour beige de Ganhi : deux ailes percées de fenêtres et une bande de verre sombre
    g = Geo(); W, D, fl, H = 30., 18., 9, 3.3; h = 4.2 + fl * H
    def f(q, L, i):
        B(q, -L / 2, L / 2, 0, 4.2, -.02, .0, col='#7a5a40', rough=.7); nb = round(L / 3); a = L / nb
        for k in range(nb): x = -L / 2 + (k + .5) * a; B(q, x - 1.1, x + 1.1, .3, 3.3, 0, .04, col='#22303a', rough=.12, metal=.2, em=5)
        B(q, -L / 2 - .3, L / 2 + .3, 3.7, 4.3, -.1, .9, **PL); B(q, -L / 2, L / 2, 4.2, h, -.02, 0, **MUR)
        for j in range(fl):
            for k in range(nb):
                x = -L / 2 + (k + .5) * a; y = 4.2 + j * H
                if i == 0 and abs(x) < 3.2: continue
                B(q, x - .7, x + .7, y + 1.0, y + 2.4, 0, .03, col='#2d3a42', rough=.12, metal=.15, em=5); B(q, x - .8, x + .8, y + .88, y + 1.0, 0, .14, **PL)
        if i == 0: B(q, -3.4, 3.4, 4.2, h + 1.4, 0, .5, **PL); rideau(q, -2.9, 2.9, 4.4, h + .8, 3, fl * 2, .52, (.16, .22, .27))
    boite(g, W, D, h, f); toiture(g, W, D, h, (0, 0), 1.3); return g
def jaune():      # petit immeuble jaune à boutiques et balcons
    g = Geo(); W, D, H, fl = 18., 13., 3.2, 3; h = 3.8 + (fl - 1) * H; T = dict(MUR, col='#f0d9a0')
    def f(q, L, i):
        B(q, -L / 2, L / 2, 0, h, -.02, 0, **T); nb = round(L / 3.4); a = L / nb
        for j in range(1, fl):
            y = 3.8 + (j - 1) * H
            for k in range(nb): x = -L / 2 + (k + .5) * a; B(q, x - .65, x + .65, y + .95, y + 2.3, 0, .03, col='#3a4a52', rough=.13, metal=.15, em=5); B(q, x - .75, x + .75, y + 2.3, y + 2.42, 0, .5, **PL)
            if i == 0: B(q, -L / 2, L / 2, y - .15, y, 0, 1.5, **PL); [B(q, x - .05, x + .05, y, y + 1, 1.38, 1.46, **PL) for x in np.arange(-L / 2 + .1, L / 2, .32)]; B(q, -L / 2, L / 2, y + 1, y + 1.1, 1.32, 1.5, **PL)
        if i == 0:
            for k in range(5): x = -L / 2 + (k + .5) * L / 5; B(q, x - 1.4, x + 1.4, .05, 2.8, 0, .06, col=['#2f5f8b', '#8a3a2a', '#1d1712', '#3d6b4a', '#1d1712'][k], rough=.6, em=TOLE if k % 2 == 0 else 0); B(q, x - 1.6, x + 1.6, 2.85, 3.5, 0, .2, col=['#d9d6cd', '#e0b13a', '#b03a2e', '#2c6fa5', '#2f7d4f'][k], rough=.7)
            [B(q, x - .16, x + .16, 0, h, 1.18, 1.5, **PL) for x in (-L / 2 + .2, -L / 6, L / 6, L / 2 - .2)]
    boite(g, W, D, h, f); toiture(g, W, D, h, (0, 0), .9); return g
def tour():       # tour de verre près de Tokpa, fût de béton sur le côté
    g = Geo(); n = 20; Rr = 9.5; H = 46.; q = Geo()
    for i in range(n):
        a, b = -pi * .15 + i * pi * 1.3 / n, -pi * .15 + (i + 1) * pi * 1.3 / n
        for j in range(14): y0, y1 = 3.5 + j * (H - 3.5) / 14, 3.5 + (j + 1) * (H - 3.5) / 14; q.add([(Rr * math.cos(t), y, Rr * math.sin(t)) for t, y in ((a, y0), (a, y1), (b, y1), (b, y0))], [(0, 1, 2, 3)], col=np.array((.20, .42, .60)) * R(.8, 1.2), rough=.1, metal=.25, em=5)
        q.cyl((Rr * math.cos(a), 3.5, Rr * math.sin(a)), (Rr * math.cos(a), H, Rr * math.sin(a)), .05, n=4, caps=False, col='#3a5a74', rough=.4, metal=.4)
    for j in range(15): q.tube([(Rr * 1.004 * math.cos(-pi * .15 + i * pi * 1.3 / n), 3.5 + j * (H - 3.5) / 14, Rr * 1.004 * math.sin(-pi * .15 + i * pi * 1.3 / n)) for i in range(n + 1)], .07, 4, col='#a9c0cf', rough=.4, metal=.4)
    g.join(q); g.lathe([(0, 8.6), (3.5, 8.6)], 24, 'y', col='#c9c4b8', rough=.9); g.lathe([(H, 9.8), (H + .8, 9.8), (H + .8, .02)], 28, 'y', **PL); B(g, -12.5, -4, 0, H + 4, -9, 2, col='#9a958c', rough=.92, em=BETON); [B(g, -12.6, -12.5, 5 + j * 3.2, 7 + j * 3.2, -6, -4, col='#2a3a44', rough=.2, em=5) for j in range(13)]; B(g, -9, 9, 0, 3.6, -9, -2, col='#b3ada2', rough=.93); return g
def halle():      # halle d'Akpakpa : socle de brique, grands pans de toit clairs en gradins
    g = Geo(); W, D = 44., 30.; B(g, -W / 2, W / 2, 0, 5, -D / 2, D / 2, **BRIQ)
    def f(q, L, i):
        n = round(L / 4.4); a = L / n
        for k in range(n): x = -L / 2 + (k + .5) * a; o = i == 0 and k == n // 2; B(q, x - 1.6, x + 1.6, .2 if o or k % 2 else 1.4, 3.6, 0, .05, **(dict(col='#1f1a17', rough=.9) if o else dict(col='#d8622a', rough=.7) if k % 2 else GRISP)); [B(q, x - 1.6, x + 1.6, 1.5 + r_ * .3, 1.62 + r_ * .3, .05, .1, col='#6f777b') for r_ in range(7) if not o and not k % 2]
        [B(q, -L / 2 + k * a - .25, -L / 2 + k * a + .25, 0, 5, 0, .3, **BRIQ) for k in range(n + 1)]; B(q, -L / 2, L / 2, 5, 6.6, -.6, -.5, col='#8d9aa3', rough=.5, metal=.3)
    boite(g, W, D, 5, f)
    for i in range(3):
        y = 7.2 + i * 1.5; d0, d1 = D / 2 + 2.6 - i * 5.6, D / 2 - 5.2 - i * 5.6; 
        for s in (1, -1): pan(g, [(-W / 2 - 2, y - .9, s * d0), (W / 2 + 2, y - .9, s * d0), (W / 2 + 2, y + .8, s * max(.2, d1)), (-W / 2 - 2, y + .8, s * max(.2, d1))], .18, col='#ddd8c8', rough=.6, metal=.1); [g.cyl((x, 4.8, s * (d0 - 2.4)), (x, y - .5, s * (d0 - 1)), .13, n=6, caps=False, **ACIER) for x in np.linspace(-W / 2 + 1, W / 2 - 1, 8)] if i == 0 else 0
    mot(g, 'MARCHÉ D’AKPAKPA', 1.1, 0, 4.3, D / 2 + .36, col='#f2ece0'); return g
def cuves():      # réservoirs blancs du port
    g = Geo()
    for x, z, r, h in ((-11, 0, 8, 11), (8, 3, 7, 9), (6, -13, 6, 10)):
        q = Geo(); q.lathe([(0, r), (h, r), (h + 1.1, r * .3), (h + 1.2, .02)], 32, 'y', col='#e4e4de', rough=.55, metal=.15); [q.lathe([(y, r + .03), (y + .08, r + .03)], 32, 'y', col='#b9bbb6', rough=.6) for y in np.arange(1.8, h, 1.8)]
        for i in range(26): t = i * .11; p = (r + .5) * math.cos(t), (r + .5) * math.sin(t); q.box((p[0], i * h / 26, p[1]), (.8, .06, .8), 0, col='#7a7d80', metal=.4)
        g.join(q, at=(x, 0, z))
    return g
def grue():       # portique à conteneurs du port
    g = Geo(); K = dict(col='#e0a02a', rough=.6, metal=.2); 
    for x in (-7, 7):
        for z in (-9, 9): B(g, x - .5, x + .5, 0, 26, z - .5, z + .5, **K)
        for y in (9, 25): B(g, x - .4, x + .4, y, y + 1, -9, 9, **K)
        g.cyl((x, 10, -9), (x, 25, 9), .25, n=6, **K); B(g, x * .5 - .35, x * .5 + .35, 27, 28.6, -16, 42, **K); g.cyl((x * .5, 28, 34), (x * .4, 41, 6), .14, n=5, **K); g.cyl((x * .4, 26, 9), (x * .4, 41, 6), .3, n=6, **K); g.cyl((x * .5, 28, -14), (x * .4, 41, 6), .14, n=5, **K)
    for z in (-9, 9): B(g, -7, 7, 25, 26.2, z - .5, z + .5, **K); B(g, -7, 7, 9, 10, z - .4, z + .4, **K)
    B(g, -4, 4, 28.6, 32, -15, -6, col='#c9ccca', rough=.6); B(g, -1.6, 1.6, 23.6, 26.4, 20, 23, col='#2b4a6a', rough=.4, metal=.2); [g.cyl((a, 27, b), (a, 14, b), .04, n=3, caps=False, col='#2a2a2a') for a in (-1, 1) for b in (20.5, 22.5)]; B(g, -1.3, 1.3, 11.4, 14, 15.4, 27.6, col='#a8432e', rough=.7, em=TOLE); return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'ga_marche': (marche, 14, 3.5, 0), 'ga_cathedrale': (cathedrale, 12, 2., 0), 'ga_dantokpa': (dantokpa, 12, 2.5, 5), 'ga_galerie': (galerie, 14, 2., 3), 'ga_hangar0': (lambda: hangar(0), 12, 1.5, 0), 'ga_hangar1': (lambda: hangar(1), 12, 1.5, 0), 'ga_hangar2': (lambda: hangar(3), 12, 1.5, 0),
         'ga_parasol0': (lambda: parasol(0), 12, 1., 0), 'ga_parasol1': (lambda: parasol(1), 12, 1., 0), 'ga_parasol2': (lambda: parasol(2), 12, 1., 0), 'ga_parasol3': (lambda: parasol(3), 12, 1., 0), 'ga_sacs0': (lambda: sacs(0), 14, 1., 0), 'ga_sacs1': (lambda: sacs(1), 14, 1., 0), 'ga_pousse': (pousse, 14, 1., 0), 'ga_reine': (reine, 16, 1.5, 0),
         'ga_arcade': (arcade, 12, 2., 4), 'ga_verre': (verre, 10, 2., 0), 'ga_beige': (beige, 12, 2., 0), 'ga_jaune': (jaune, 12, 2., 0), 'ga_tour': (tour, 10, 3., 0), 'ga_halle': (halle, 12, 2.5, 5), 'ga_cuves': (cuves, 10, 2., 0), 'ga_grue': (grue, 0, 1, 0)}
    FL = {'ga_cathedrale': .82, 'ga_beige': .8, 'ga_jaune': .72, 'ga_galerie': .6, 'ga_marche': .55}
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d, floor=FL.get(k, .5), sharp=1.3 if re.search('parasol|hangar|sacs|pousse', k) else .62, coupe=c, meta=getattr(f, 'meta', None))
    pk.save(SORTIE + '/ganhi')
