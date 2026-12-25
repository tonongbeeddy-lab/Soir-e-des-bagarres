"""Cotonou, quartier de la Marina : palais des congrès, tours administratives, ministères, hôtels, centre commercial, cavalier de Bio Guéra, villas, clôtures, lampes.
Plan au sol tiré de la vraie ville (tools/trace_marina.py). Unités en mètres, façade vers +z. Usage : python tools/build_marina.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_portonovo import *
BLANC2, SABLE, GRIS = '#ece7db', '#d9c6a2', '#9b9d9c'
MUR = dict(col='#f3eee3', rough=.9, tint=1); PL = dict(col=BLANC2, rough=.88); BET = dict(col='#b3ada2', rough=.93, em=BETON); ALU = dict(col='#dfe2e2', rough=.4, metal=.5); NOIRM = dict(col='#2b2d30', rough=.5, metal=.5)
BLEUV, VERTV, FUME, DORE = (.31, .55, .74), (.28, .54, .54), (.30, .38, .45), (.62, .46, .24)
ROT = [ry(i * pi / 2) for i in range(4)]
def B(g, x0, x1, y0, y1, z0, z1, bev=0, **k): g.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), bev, **k)
def rideau(g, x0, x1, y0, y1, nx, ny, z=0, v=BLEUV, m=ALU, ep=.1, h=1):
    """Mur de verre : panneaux de teintes voisines, montants et traverses."""
    a, b = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        for i in range(nx): x, y = x0 + i * a, y0 + j * b; g.add([(x, y, z), (x + a, y, z), (x + a, y + b, z), (x, y + b, z)], [(0, 1, 2, 3)], col=np.array(v) * R(.75, 1.22), rough=.12, metal=.18, em=5)
    for i in range(nx + 1): B(g, x0 + i * a - .04, x0 + i * a + .04, y0, y1, z, z + ep, **m)
    if h:
        for j in range(ny + 1): B(g, x0, x1, y0 + j * b - .05, y0 + j * b + .05, z, z + ep * .8, **m)
def boite(g, w, d, h, f, at=(0, 0, 0), cotes=(0, 1, 2, 3)):
    """Applique f(q, largeur, n° de face) sur les faces d'un bloc."""
    for i in cotes:
        q = Geo(); L, e = (w, d / 2) if i % 2 == 0 else (d, w / 2); f(q, L, i)
        if q.n: g.join(q, m=ROT[i], at=(at[0] + e * [0, 1, 0, -1][i], at[1], at[2] + e * [1, 0, -1, 0][i]))
def toiture(g, w, d, h, at=(0, 0), acr=.9, edic=1, c=None):
    x, z = at; m = c or MUR
    for a, b, p, q in ((0, d / 2 - .12, w, .24), (0, -d / 2 + .12, w, .24), (w / 2 - .12, 0, .24, d), (-w / 2 + .12, 0, .24, d)): g.box((x + a, h + acr / 2, z + b), (p, acr, q), 0, **m)
    g.add([(x - w / 2, h, z + d / 2), (x + w / 2, h, z + d / 2), (x + w / 2, h, z - d / 2), (x - w / 2, h, z - d / 2)], [(0, 1, 2, 3)], col='#a39d92', rough=.96)
    if edic:
        g.box((x + w * .18, h + 1.6, z - d * .12), (w * .26, 3.2, d * .34), 0, **m)
        for i in range(3): g.box((x - w * .30 + i * w * .13, h + .65, z - d * .18), (1.7, 1.2, 1.1), .04, col='#cfd1cf', rough=.6, metal=.2); g.cyl((x - w * .30 + i * w * .13, h + 1.25, z - d * .18), (x - w * .30 + i * w * .13, h + 1.32, z - d * .18), .42, n=12, col='#4c4f52', rough=.6)
def mot(g, t, h, x, y, z, m=None, **k): k = {**dict(col='#ffffff', rough=.4, em=8), **k}; g.text(t, h, .12, bold=.004, res=2, at=(x, y, z), m=m, **k)

# ------------------------------------------------------------------ palais des congrès : croissant de colonnes, deux pavillons ronds, grande salle ronde
def congres():
    g = Geo(); C = np.array([0, 0, 38.]); r0, r1, H, A = 46., 61., 12.5, math.radians(57); n = 34; T = np.linspace(-A, A, n + 1); P = lambda r, t, y: (C[0] + r * math.sin(t), y, C[2] - r * math.cos(t))
    def bande(r, y0, y1, dedans, ts=T, **k):
        for a, b in zip(ts[:-1], ts[1:]): q = [P(r, a, y0), P(r, b, y0), P(r, b, y1), P(r, a, y1)]; g.add(q, [(0, 1, 2, 3) if dedans else (3, 2, 1, 0)], **k)
    def anneau(ra, rb, y, haut=1, ts=T, **k):
        for a, b in zip(ts[:-1], ts[1:]): q = [P(ra, a, y), P(ra, b, y), P(rb, b, y), P(rb, a, y)]; g.add(q, [(0, 1, 2, 3) if haut else (3, 2, 1, 0)], **k)
    # socle, marches
    for i in range(5): anneau(r0 - 5.5 + i * .4, r1 + 2, .18 * (i + 1), col='#cfc6b6', rough=.9, em=BETON); bande(r0 - 5.5 + i * .4, .18 * i, .18 * (i + 1), 1, col='#bfb5a4', rough=.9)
    bande(r1 + 2, 0, .9, 0, **BET)
    # verre bleu en retrait, montants ; colonnade blanche ; mur du fond
    for a, b in zip(T[:-1], T[1:]):
        for j in range(4): y = .9 + j * 2.65; g.add([P(r0 + 3.2, a, y), P(r0 + 3.2, b, y), P(r0 + 3.2, b, y + 2.65), P(r0 + 3.2, a, y + 2.65)], [(0, 1, 2, 3)], col=np.array(BLEUV) * R(.8, 1.2), rough=.12, metal=.18, em=5)
        for y in (3.55, 6.2, 8.85): p, q = P(r0 + 3.12, a, y), P(r0 + 3.12, b, y); g.tube([p, q], .06, 4, **ALU)
    for t in T: g.cyl(P(r0 + 3.1, t, .9), P(r0 + 3.1, t, 11.5), .07, n=4, caps=False, **ALU)
    for t in T[1:-1:2]: g.cyl(P(r0 - .6, t, .9), P(r0 - .6, t, 11.4), .46, .40, n=14, caps=False, **PL); g.cyl(P(r0 - .6, t, .9), P(r0 - .6, t, 1.4), .62, n=14, **PL)
    bande(r1, .9, 11.5, 0, **MUR)
    for t in T[1:-1:2]: x, y, z = P(r1 + .02, t, 6); q = Geo(); B(q, -.9, .9, -3.6, 3.2, 0, .1, col='#44708c', rough=.12, metal=.15, em=5); g.join(q, m=ry(pi - t), at=(x, y, z))
    # grand bandeau blanc qui déborde
    anneau(r0 - 2.6, r1 + 1.2, 11.4, 0, **PL); bande(r0 - 2.6, 11.4, 13.4, 1, **PL); bande(r1 + 1.2, 11.4, 13.4, 0, **PL); anneau(r0 - 2.6, r1 + 1.2, 13.4, col='#c9c4b8', rough=.95); bande(r0 - 2.75, 12.0, 12.35, 1, col='#2b5f8c', rough=.6)
    # pavillons ronds au bout des ailes
    for s in (1, -1):
        c = np.array(P((r0 + r1) / 2, s * (A + .10), 0)); q = Geo(); Rr = 10.4
        q.lathe([(0, Rr + 1.6), (.9, Rr + 1.6), (.9, Rr)], 40, 'y', col='#cfc6b6', rough=.9); q.lathe([(14.6, Rr + 1.3), (16.4, Rr + 1.3), (16.4, Rr + .6), (17.6, Rr * .55), (18.4, .02)], 40, 'y', **PL); q.lathe([(14.6, .02), (14.6, Rr + 1.3)], 40, 'y', **PL)
        for i in range(40):
            a, b = [2 * pi * k / 40 for k in (i, i + 1)]
            for j in range(5): y = .9 + j * 2.74; q.add([(Rr * math.sin(u), v, Rr * math.cos(u)) for u, v in ((a, y), (b, y), (b, y + 2.74), (a, y + 2.74))], [(0, 1, 2, 3)], col=np.array(BLEUV) * R(.75, 1.25), rough=.12, metal=.18, em=5)
            if i % 2 == 0: q.cyl(((Rr + .55) * math.sin(a), .9, (Rr + .55) * math.cos(a)), ((Rr + .55) * math.sin(a), 14.6, (Rr + .55) * math.cos(a)), .32, n=10, caps=False, **PL)
        for y in (3.64, 6.38, 9.12, 11.86): q.lathe([(y - .1, Rr + .12), (y + .1, Rr + .12)], 40, 'y', **ALU)
        g.join(q, at=c)
    # grande salle ronde
    q = Geo(); Rr = 21.; q.lathe([(0, Rr), (17, Rr), (17, Rr + 1.4), (19, Rr + 1.4), (19, Rr), (20.6, Rr * .72), (21.6, Rr * .36), (22, .02)], 56, 'y', **PL)
    for i in range(28): a = 2 * pi * i / 28; f = Geo(); B(f, -.35, .35, 0, 17, 0, .8, **PL); B(f, .75, 3.9, 1.5, 15.5, .0, .1, col='#47789a', rough=.12, metal=.15, em=5); q.join(f, m=ry(a), at=(Rr * math.sin(a), 0, Rr * math.cos(a)))
    g.join(q, at=(0, 0, -36))
    # porche d'honneur
    B(g, -13, 13, 9.6, 12.2, -11.5, -4.5, .06, **PL); B(g, -13.05, 13.05, 9.75, 10.1, -11.55, -4.42, col='#2b5f8c', rough=.6)
    for x in (-12, -7, 7, 12): B(g, x - .55, x + .55, .9, 9.6, -5.9, -4.8, .05, **PL)
    mot(g, 'PALAIS DES CONGRÈS', 1.35, 0, 11.15, -4.42, col='#1d4d7a', em=0, rough=.5, metal=.3); return g
# ------------------------------------------------------------------ tours administratives : deux lames jumelles reliées par un noyau
def tours():
    g = Geo(); fl, H = 13, 3.3; h = 4.6 + fl * H
    for s in (1, -1):
        def f(q, L, i):
            nb = round(L / 2.2); a = L / nb; B(q, -L / 2, L / 2, 0, 4.6, -.02, 0, col='#8f8a80', rough=.9); rideau(q, -L / 2 + .6, L / 2 - .6, .3, 4.2, nb, 1, .02, FUME)
            if i % 2 == 0:
                B(q, -L / 2, L / 2, 4.6, h, -.02, .02, **MUR)
                for j in range(fl): B(q, -1.1, 1.1, 5.4 + j * H, 7.2 + j * H, .02, .05, col='#48738e', rough=.12, metal=.15, em=5)
            else:
                rideau(q, -L / 2, L / 2, 4.6, h, nb, fl * 2, 0, BLEUV, h=0)
                for j in range(fl + 1): B(q, -L / 2, L / 2, 4.35 + j * H, 5.05 + j * H, 0, .28, **PL)
                for k in range(nb + 1): B(q, -L / 2 + k * a - .14, -L / 2 + k * a + .14, 4.6, h, 0, .85, **MUR)
        boite(g, 13, 40, h, f, (s * 13.5, 0, 0)); toiture(g, 14.6, 41, h, (s * 13.5, 0), 1.6)
    def f(q, L, i): rideau(q, -L / 2, L / 2, 0, h + 3, max(3, round(L / 1.6)), fl + 1, 0, FUME)
    boite(g, 14, 14, h + 3, f, (0, 0, 0), (0, 2)); toiture(g, 14, 14.4, h + 3, (0, 0), 1.2, 0); g.cyl((0, h + 3, 0), (0, h + 15, 0), .12, .04, n=6, col='#c0392b')
    B(g, -9, 9, 4.2, 4.8, 7, 14, .05, **PL); [g.cyl((x, 0, 13), (x, 4.2, 13), .28, n=12, caps=False, **PL) for x in (-8, -3, 3, 8)]; mot(g, 'TOURS ADMINISTRATIVES', .62, 0, 4.5, 14.08, col='#1d4d7a', em=0); return g
# ------------------------------------------------------------------ ministères
def ministere(v=0):
    g = Geo(); w, d, fl, H = [(44, 17, 5, 3.5), (34, 18, 7, 3.4), (38, 16, 4, 3.6)][v]; h = 4.8 + fl * H; V = [BLEUV, VERTV, FUME][v]
    def f(q, L, i):
        nb = round(L / 2.8); a = L / nb; rideau(q, -L / 2, L / 2, .4, 4.4, nb, 1, -.5, FUME); B(q, -L / 2, L / 2, 0, .4, -.6, .1, **BET)
        for k in range(0, nb + 1, 2): B(q, -L / 2 + k * a - .3 + (.3 if not k else 0) - (.3 if k == nb else 0), -L / 2 + k * a + .3 + (.3 if not k else 0) - (.3 if k == nb else 0), 0, 4.8, -.5, .1, **MUR)
        if v == 0:   # brise-soleil verticaux devant le verre
            rideau(q, -L / 2 + .8, L / 2 - .8, 4.8, h, nb, fl, -.25, V); [B(q, -L / 2, L / 2, 4.5 + j * H, 5.3 + j * H, -.3, .16, **MUR) for j in range(fl + 1)]
            for k in range(nb * 2 + 1): x = -L / 2 + .4 + k * (L - .8) / (nb * 2); B(q, x - .06, x + .06, 5.3, h - .3, .1, .55, col='#c2b08c', rough=.6, metal=.2)
        elif v == 1:   # grille de béton blanc
            rideau(q, -L / 2, L / 2, 4.8, h, nb, fl, -.45, V); [B(q, -L / 2, L / 2, 4.6 + j * H, 5.05 + j * H, -.45, .2, **MUR) for j in range(fl + 1)]; [B(q, -L / 2 + k * a - .16, -L / 2 + k * a + .16, 4.8, h, -.45, .2, **MUR) for k in range(nb + 1)]
        else:   # bandeaux et loggias
            for j in range(fl): B(q, -L / 2, L / 2, 4.8 + j * H, 6.0 + j * H, -.3, .12, **MUR); rideau(q, -L / 2, L / 2, 6.0 + j * H, 8.1 + j * H, nb, 1, -.15, V); B(q, -L / 2, L / 2, 8.1 + j * H, 8.4 + j * H, -.3, .5, **MUR)
        B(q, -L / 2 - .3, L / 2 + .3, h - .1, h + .9, -.6, .5, **MUR)
    boite(g, w, d, h, f); g.box((0, h / 2, 0), (w - 1.3, h - .3, d - 1.3), 0, col='#1a2126', rough=.3); toiture(g, w, d, h, (0, 0), .9); B(g, -w / 2 + .5, w / 2 - .5, 4.4, 4.8, -d / 2 + .5, d / 2 - .4, **PL)
    B(g, -7.5, 7.5, 4.7, 5.5, d / 2 - .5, d / 2 + 5.2, .05, **PL); [B(g, x - .35, x + .35, 0, 4.7, d / 2 + 4, d / 2 + 4.7, .03, **PL) for x in (-6.8, -2.6, 2.6, 6.8)]; [B(g, -7, 7, 0, .15 * (4 - i), d / 2 - .5, d / 2 + 2.6 + i * .4, col='#c9bfae', rough=.9) for i in range(4)]; return g
def justice():
    g = Geo(); w, d, h = 42, 20, 14.5
    def f(q, L, i):
        nb = round(L / 3.5); a = L / nb; B(q, -L / 2, L / 2, 1.2, h, -.3, 0, **MUR)
        for k in range(nb):
            if i == 0 and abs(-L / 2 + (k + .5) * a) < 11: continue
            for y in (2.4, 6.4, 10.4): x = -L / 2 + (k + .5) * a; B(q, x - .7, x + .7, y, y + 2.6, 0, .04, col='#48708a', rough=.12, metal=.15, em=5); B(q, x - .9, x + .9, y + 2.6, y + 2.85, 0, .45, **PL); B(q, x - .85, x + .85, y - .2, y, 0, .22, **PL)
    boite(g, w, d, h, f); B(g, -w / 2 - .4, w / 2 + .4, 0, 1.2, -d / 2 - .4, d / 2 + .4, **BET); B(g, -w / 2 - .7, w / 2 + .7, h, h + .9, -d / 2 - .7, d / 2 + .7, .06, **PL); toiture(g, w, d, h + .9, (0, 0), .7, 0)
    B(g, -12.5, 12.5, 0, 1.2, d / 2, d / 2 + 6, **BET); [B(g, -11, 11, .17 * i, .17 * (i + 1), d / 2 + 6, d / 2 + 8.4 - i * .34, col='#c9bfae', rough=.9) for i in range(7)]
    rideau(g, -11, 11, 1.2, 12.4, 10, 4, d / 2 + .1, FUME); [colonne_en2(g, x, 1.2, 12.4, d / 2 + 4.9) for x in np.linspace(-11, 11, 7)]; B(g, -12.6, 12.6, 12.4, 14.4, d / 2 - .2, d / 2 + 6.2, .05, **PL)
    g.add([(-12.8, 14.4, d / 2 + 6.3), (12.8, 14.4, d / 2 + 6.3), (0, 18, d / 2 + 6.3), (-12.8, 14.4, d / 2 - .3), (12.8, 14.4, d / 2 - .3), (0, 18, d / 2 - .3)], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5)], **PL)
    mot(g, 'COUR D’APPEL · PALAIS DE JUSTICE', .8, 0, 13.4, d / 2 + 6.28, col='#5a3a20', em=0); return g
def colonne_en2(g, x, y0, y1, z, r=.62): q = Geo(); q.lathe([(y0, r * 1.4), (y0 + .4, r * 1.4), (y0 + .5, r), (y1 - .9, r * .86), (y1 - .5, r * 1.3), (y1, r * 1.35)], 18, 'y', **PL); g.join(q, at=(x, 0, z))
# ------------------------------------------------------------------ hôtels
def etage_hotel(q, L, y, H, nb, V, mur=MUR, balcon=1, gc='#d7dbdb'):
    a = L / nb; B(q, -L / 2, L / 2, y + H - .75, y + H, -.3, 0, **mur)
    for k in range(nb):
        x = -L / 2 + k * a; B(q, x, x + .55, y, y + H - .75, -.3, 0, **mur); rideau(q, x + .55, x + a, y, y + H - .75, 2, 1, -.18, V, ep=.05, h=0)
        if balcon: B(q, x + .2, x + a - .2, y - .16, y, 0, 1.35, **PL); B(q, x + .2, x + a - .2, y, y + 1.0, 1.29, 1.33, col=gc, rough=.2, metal=.3); B(q, x + .2, x + a - .2, y + 1.0, y + 1.06, 1.26, 1.36, **ALU); B(q, x + .2, x + .26, y, y + 1.9, 0, 1.33, **PL)
def orisha():   # deux ailes ouvertes comme un livre, tour d'entrée au centre
    g = Geo(); fl, H = 6, 3.2; h = 5 + fl * H; an = .42; L = 36; OCR = dict(col='#c98a56', rough=.9)
    for s in (1, -1):
        q = Geo()
        def f(u, W, i):
            B(u, -W / 2, W / 2, 0, 5, -.3, 0, **OCR); rideau(u, -W / 2 + 1, W / 2 - 1, .4, 4.2, max(3, round(W / 2.4)), 1, .02, FUME)
            if i % 2: B(u, -W / 2, W / 2, 5, h, -.3, 0, **OCR); [B(u, -.8, .8, 6 + j * H, 7.8 + j * H, 0, .04, col='#48738e', rough=.12, metal=.15, em=5) for j in range(fl)]
            else: [etage_hotel(u, W, 5 + j * H, H, 8, BLEUV, PL) for j in range(fl)]
        boite(q, L, 13, h, f); toiture(q, L + .4, 13.4, h, (0, 0), 1.1, 1, PL); g.join(q, m=ry(-s * an), at=(s * (L / 2 * math.cos(an) + 5.5), 0, L / 2 * math.sin(an) - 1))
    def f(u, W, i): B(u, -W / 2, W / 2, 0, h + 5, -.3, 0, **OCR); rideau(u, -W / 2 + 2, W / 2 - 2, 1, h + 2, 5, fl + 3, .03, BLEUV)
    boite(g, 14, 16, h + 5, f, (0, 0, -3)); toiture(g, 14.4, 16.4, h + 5, (0, -3), 1.1, 0, PL)
    B(g, -10, 10, 5.0, 5.7, 4, 14, .06, **PL); [g.cyl((x, 0, 12.6), (x, 5, 12.6), .34, n=14, caps=False, **PL) for x in (-9, -3.4, 3.4, 9)]; mot(g, 'HÔTEL ORISHA', 1.7, 0, h + 3.6, 5.12, col='#ffe9c4'); return g
def diplomate():
    g = Geo(); w, d, fl, H = 34, 16, 8, 3.2; h = 5.2 + fl * H
    def f(q, W, i):
        rideau(q, -W / 2, W / 2, .4, 5.2, round(W / 2.4), 2, -.3, DORE); [etage_hotel(q, W, 5.2 + j * H, H, round(W / 4.2), DORE, MUR, i % 2 == 0, '#b08a4a') for j in range(fl)]; B(q, -W / 2 - .3, W / 2 + .3, h, h + 1.1, -.5, .8, **PL)
    boite(g, w, d, h, f); toiture(g, w, d, h, (0, 0), 1.1); B(g, w / 2 - 6, w / 2 + .6, 0, h + 4.4, d / 2 - 7, d / 2 + .9, .05, col='#a8743a', rough=.85); B(g, -9, 5, 4.9, 5.6, d / 2, d / 2 + 6.5, .06, **PL); [g.cyl((x, 0, d / 2 + 5.8), (x, 4.9, d / 2 + 5.8), .3, n=14, caps=False, **PL) for x in (-8.2, -2, 4.2)]
    mot(g, 'LE DIPLOMATE', 1.5, -4, h + 1.9, d / 2 + .5, col='#ffd98a'); return g
def erevan():   # centre commercial : longue boîte claire, bande rouge, entrée de verre
    g = Geo(); w, d, h = 72, 40, 11.5
    def f(q, L, i):
        B(q, -L / 2, L / 2, 0, h, -.3, 0, **PL); B(q, -L / 2, L / 2, h - 2.6, h - 1.5, 0, .12, col='#b3241d', rough=.6); B(q, -L / 2, L / 2, 0, .8, 0, .1, **BET)
        for k in range(round(L / 6) + 1): x = -L / 2 + k * L / round(L / 6); B(q, max(-L / 2, x - .2), min(L / 2, x + .2), .8, h - 2.6, 0, .18, col='#d9d3c6', rough=.9)
        if i == 0:
            for k in range(8):
                x = -32 + k * 8.0 + (0 if k < 4 else 4)
                if abs(x + 2) > 10: rideau(q, x, x + 6, .8, 4.6, 4, 1, .2, FUME); B(q, x - .2, x + 6.2, 4.6, 5.1, .1, 1.9, col=['#b3241d', '#1f5f8b', '#d9a02b', '#2f7d4f'][k % 4], rough=.7)
    boite(g, w, d, h, f); toiture(g, w, d, h, (0, 0), 1.0, 0, PL); [g.box((-24 + i * 12, h + .9, -8), (3.4, 1.8, 2.2), .05, col='#c9ccca', rough=.6, metal=.2) for i in range(5)]
    q = Geo(); rideau(q, -9, 9, 0, 13, 9, 5, 0, BLEUV); g.join(q, at=(0, 0, d / 2 + 5)); [(lambda q: (rideau(q, -2.5, 2.5, 0, 13, 2, 5, 0, BLEUV), g.join(q, m=ry(s * pi / 2), at=(s * 9, 0, d / 2 + 2.5))))(Geo()) for s in (1, -1)]; B(g, -10.5, 10.5, 13, 16.6, d / 2 - 1, d / 2 + 6.4, .08, col='#b3241d', rough=.55); mot(g, 'EREVAN', 2.5, 0, 14.8, d / 2 + 6.5); B(g, -6, 6, 4.3, 4.7, d / 2 + 5, d / 2 + 9.5, .05, **ALU); [g.cyl((x, 0, d / 2 + 9), (x, 4.3, d / 2 + 9), .14, n=8, **ALU) for x in (-5.6, 5.6)]; return g
# ------------------------------------------------------------------ immeubles modernes : la couleur du mur est donnée par le jeu
def immeuble(v):
    g = Geo(); w, d, fl, H = [(22, 16, 8, 3.3), (18, 15, 6, 3.2), (20, 15, 5, 3.3), (26, 14, 4, 3.4)][v]; h = 4.2 + fl * H
    def f(q, L, i):
        nb = round(L / 3); a = L / nb; B(q, -L / 2, L / 2, 0, 4.2, -.4, -.3, **MUR); 
        if i == 0:
            for k in range(nb): x = -L / 2 + k * a; rideau(q, x + .3, x + a - .3, .15, 3.1, 2, 1, -.28, FUME); B(q, x + .2, x + a - .2, 3.2, 3.85, -.1, .12, col=['#1f5f8b', '#b03a2e', '#2f7d4f', '#d9a02b', '#4a3a7a', '#c9622c'][(k + v * 2) % 6], rough=.6)
        [B(q, max(-L / 2, -L / 2 + k * a - .22), min(L / 2, -L / 2 + k * a + .22), 0, 4.2, -.4, .1, **MUR) for k in range(nb + 1)]
        if v == 0 and i % 2 == 0: rideau(q, -L / 2 + 3, L / 2, 4.2, h, round((L - 3) / 1.6), fl, .05, BLEUV); B(q, -L / 2, -L / 2 + 3, 4.2, h + 1.2, -.3, .5, **MUR); [B(q, -L / 2 + 3, L / 2, 4.0 + j * H, 4.45 + j * H, .05, .22, **ALU) for j in range(fl + 1)]; return
        if v == 1 and i == 0:
            for j in range(fl): y = 4.2 + j * H; B(q, -L / 2, L / 2, y - .1, y + .25, -.3, 1.5, **MUR); B(q, -L / 2, L / 2, y + .25, y + 1.1, 1.42, 1.5, col='#c9d4d6', rough=.15, metal=.4); rideau(q, -L / 2 + .4, L / 2 - .4, y + .25, y + H - .1, nb * 2, 1, -.25, VERTV)
            [B(q, x, x + .4, 4.2, h, -.3, 1.5, **MUR) for x in (-L / 2, -.2, L / 2 - .4)]; return
        if v == 2 and i == 0:
            for j in range(fl): y = 4.2 + j * H; B(q, -L / 2, L / 2, y, y + 1.05, -.3, .25, **MUR); rideau(q, -L / 2, L / 2, y + 1.05, y + H - .3, nb, 1, 0, FUME); B(q, -L / 2, L / 2, y + H - .3, y + H, -.3, .75, **PL)
            B(q, -1.8, 1.8, 4.2, h + 2.2, -.3, 1.0, col='#a8482c', rough=.88); [B(q, -.7, .7, 5.2 + j * H, 6.8 + j * H, 1.0, 1.04, col='#40586a', rough=.12, metal=.15, em=5) for j in range(fl)]; return
        B(q, -L / 2, L / 2, 4.2, h, -.3, 0, **MUR)
        for j in range(fl):
            for k in range(nb):
                x = -L / 2 + (k + .5) * a; y = 4.2 + j * H
                if (k + j) % 5 == 4: g_clim(q, x, y + 1.2); continue
                B(q, x - .75, x + .75, y + .95, y + 2.35, 0, .03, col='#4a6a78', rough=.12, metal=.15, em=5); B(q, x - .85, x + .85, y + .85, y + .95, 0, .16, **PL); B(q, x - .85, x + .85, y + 2.35, y + 2.45, 0, .4, **PL)
                if v == 3 and i == 0 and k % 2: B(q, x - 1.3, x + 1.3, y - .12, y, 0, 1.2, **PL); [B(q, x - 1.3 + u * .29, x - 1.27 + u * .29, y, y + 1, 1.14, 1.18, **NOIRM) for u in range(10)]; B(q, x - 1.3, x + 1.3, y + 1, y + 1.05, 1.12, 1.2, **NOIRM)
    boite(g, w, d, h, f); toiture(g, w, d, h, (0, 0), 1.0); return g
def g_clim(g, x, y): g.box((x, y, .2), (.85, .58, .34), 0, col='#dcdad4', rough=.6); g.cyl((x + .12, y, .37), (x + .12, y, .39), .2, n=10, col='#3a3b3d')
def villa(v):   # villa des Cocotiers dans sa cour : mur, portail, terrasse, bougainvillier
    g = Geo(); W, D = 17, 17; q = Geo(); w, d, H = (11, 9.5, 3.2) if v == 0 else (12, 8.5, 3.2)
    B(g, -W / 2, W / 2, -.05, .05, -D / 2, D / 2, col='#b9a387', rough=.95, em=BETON)
    for a, b, p, r in ((0, -D / 2 + .1, W, .2), (W / 2 - .1, 0, .2, D), (-W / 2 + .1, 0, .2, D), (-5.4, D / 2 - .1, 6.2, .2), (5.6, D / 2 - .1, 5.8, .2)): g.box((a, 1.15, b), (p, 2.3, r), 0, **MUR); g.box((a, 2.36, b), (p + .1, .12, r + .14), 0, **PL)
    for x in (-2.4, 2.8): B(g, x - .25, x + .25, 0, 2.8, D / 2 - .45, D / 2 + .1, .03, **PL)
    for i in range(12): B(g, -2.1 + i * .39, -1.8 + i * .39, .1, 2.2, D / 2 - .22, D / 2 - .14, col='#3a3f45' if v else '#6b3f24', rough=.6, metal=.3)
    def f(u, L, i):
        B(u, -L / 2, L / 2, 0, 2 * H, -.25, 0, **MUR)
        for j in (0, 1):
            for x in np.linspace(-L / 2 + 1.7, L / 2 - 1.7, 3): 
                if i == 0 and j == 0 and abs(x) < 1: continue
                big = i == 0; a = 1.25 if big else .7; y = j * H + (.25 if big else .95); B(u, x - a, x + a, y, j * H + 2.5, 0, .03, col='#4a6a78', rough=.12, metal=.15, em=5); B(u, x - .03, x + .03, y, j * H + 2.5, .03, .06, **ALU); B(u, x - a - .1, x + a + .1, j * H + 2.5, j * H + 2.65, 0, .5, **PL)
    boite(q, w, d, 2 * H, f); B(q, -w / 2 - .7, w / 2 + .7, 2 * H, 2 * H + .3, -d / 2 - .7, d / 2 + 1.9, .04, **PL)
    if v == 0: B(q, -w / 2, w / 2, H - .1, H + .15, 0, d / 2 + 1.8, **PL); [B(q, x - .18, x + .18, 0, 2 * H, d / 2 + 1.3, d / 2 + 1.66, **PL) for x in (-w / 2 + .3, 0, w / 2 - .3)]; B(q, -w / 2, w / 2, H + .15, H + 1.05, d / 2 + 1.68, d / 2 + 1.74, col='#c9d4d6', rough=.15, metal=.4)
    else: B(q, -w / 2, -.5, H - .1, H + .15, 0, d / 2 + 2.2, **PL); [q.cyl((x, 0, d / 2 + 1.8), (x, H, d / 2 + 1.8), .16, n=10, **PL) for x in (-w / 2 + .4, -1)]; B(q, 1.6, 3.8, 0, 2 * H + 1.1, d / 2, d / 2 + .4, col='#a8683a', rough=.95, em=ROCHE)
    B(q, -.6, .6, 0, 2.3, d / 2, d / 2 + .06, col='#5b3420', rough=.5, em=BOIS); g.box((-w / 2 + 2, 2 * H + 1.2, -3), (1.5, 1.7, 1.5), 0, col='#1d1f22', rough=.6); g.join(q, at=(.6, .05, -2.2)); C = ['#c2347a', '#d94f8f'] if v == 0 else ['#e0752c', '#c2347a']
    for x0, x1 in ((-8.3, -3), (3.4, 8.3)):
        for i in range(330): x, y = R(x0, x1), 2.3 + R(-.9, .5) * R(.2, 1); s = R(.07, .17); a = R(0, 6.28); t = np.array([math.cos(a), R(-.5, .5), math.sin(a)]) * s; b = np.array([-math.sin(a) * .5, R(.4, 1), math.cos(a) * .5]) * s; c = np.array([x, y, D / 2 + R(-.45, .32)]); g.add([c - t, c + b, c + t, c - b], [(0, 1, 2, 3), (3, 2, 1, 0)], col=teinte(C[i % 2] if R() < .55 else '#4f7a30', .2), rough=.8, em=7)
    return g
# ------------------------------------------------------------------ cavalier de bronze
# ------------------------------------------------------------------ cavalier de bronze : cheval cabré, chef au bras levé (sculpture originale)
def cavalier():
    bras = []; C = Geo()
    def el(c, r, m=None):
        q = Geo(); q.lathe([(-math.cos(t), 1e-3 + math.sin(t)) for t in np.linspace(0, pi, 15)], 20, 'z'); P = q.V[0] * np.array(r); P = P if m is None else P @ np.asarray(m).T; C.add(P + np.array(c, float), q.F)
    def tb(pts, k=5, plat=1):
        p = np.array(pts, float); q = []
        for i in range(len(p) - 1):
            a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; q += [b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))) for t in np.arange(k) / k]
        q.append(p[-1]); q = np.array(q); g = Geo(); g.tube(q[:, :3], np.maximum(q[:, 3], .004), 14); P = g.V[0]; c = np.repeat(q[:, :3], 14, 0); P[:, 0] = c[:, 0] + (P[:, 0] - c[:, 0]) * plat; C.add(P, g.F); [el(q[e][:3], [max(q[e][3], .004) * (plat if i == 0 else 1) for i in range(3)]) for e in (0, -1)]
    A = .66; h0 = np.array([0, 1.0, -.55]); M = rx(-A); T = lambda x, y, z: tuple(M @ (np.array([x, y, z]) - h0) + h0)
    def tt(l, **k): tb([(*T(x, y, z), r) for x, y, z, r in l], **k)
    # corps
    for c, r in (((0, 1.03, -.54), (.25, .28, .33)), ((0, .98, -.05), (.26, .285, .50)), ((0, 1.03, .42), (.235, .31, .31)), ((.09, .92, .60), (.12, .17, .12)), ((-.09, .92, .60), (.12, .17, .12))): el(T(*c), r, M)
    # encolure arquée, tête rentrée
    q = [T(0, 1.10, .46), T(0, 1.38, .68)]; n0 = np.array(q[1]); tb([(*q[0], .235), (*n0, .165), *[(0, n0[1] + dy, n0[2] + dz, r) for dy, dz, r in ((.24, .10, .128), (.36, .26, .118))]], 6, .74); t0 = n0 + [0, .37, .28]
    tb([(0, t0[1], t0[2], .122), (0, t0[1] - .10, t0[2] + .17, .098), (0, t0[1] - .27, t0[2] + .33, .066), (0, t0[1] - .33, t0[2] + .37, .064)], 5, .78); el((0, t0[1] - .10, t0[2] + .06), (.068, .11, .12)); [tb([(s * .055, t0[1] + .08, t0[2] - .03, .032), (s * .065, t0[1] + .20, t0[2] - .01, .008)]) for s in (1, -1)]
    # crinière au vent
    for i in range(13): t = i / 12; a = np.array(T(0, 1.32, .44)) * (1 - t) + np.array([0, t0[1] + .10, t0[2] - .02]) * t; b = math.sin(i * 1.7) * .05; tb([(b * .3, a[1], a[2] - .05, .045), (b, a[1] + .03, a[2] - .20, .038), (b * 1.6, a[1] - .07, a[2] - .34 - .05 * math.sin(i * 2.3), .012)], 4)
    # queue
    e = T(0, 1.16, -.82); tb([(*e, .05), (0, e[1] - .02, e[2] - .18, .075), (.03, e[1] - .30, e[2] - .32, .10), (.05, e[1] - .58, e[2] - .26, .07), (.02, max(.06, e[1] - .80), e[2] - .14, .02)], 5)
    # pattes : arrière campées, avant repliées
    for s in (1, -1):
        d = .16 * s; h = T(s * .14, 1.0, -.60); tb([(*h, .19), (s * .16, .74, -.42 + d * .4, .115), (s * .15, .46, -.66 + d * .6, .062), (s * .145, .20, -.52 + d * .8, .042), (s * .145, .09, -.47 + d * .8, .05), (s * .145, .03, -.44 + d * .8, .062)]); f = T(s * .15, .92, .48)
        tb([(*f, .135), (s * .16, f[1] - .02 + d * .7, f[2] + .30, .085), (s * .155, f[1] - .05 + d, f[2] + .47, .062), (s * .15, f[1] - .30 + d, f[2] + .42, .040), (s * .15, f[1] - .42 + d, f[2] + .33, .046), (s * .15, f[1] - .48 + d, f[2] + .30, .052)])
    # cavalier
    a = np.array(T(0, 1.27, -.06)); Q = lambda x, y, z: (a[0] + x, a[1] + y, a[2] + z); tb([(*Q(0, .04, 0), .165), (*Q(0, .24, .02), .15), (*Q(0, .44, .05), .175), (*Q(0, .57, .06), .12)], 5, 1.22); tb([(*Q(0, .60, .06), .066), (*Q(0, .72, .075), .06)]); el(Q(0, .815, .09), (.083, .118, .10)); el(Q(0, .80, .185), (.018, .028, .022)); el(Q(0, .755, .165), (.036, .016, .02)); el(Q(0, .70, .14), (.05, .04, .04))
    [tb([(*(np.array(Q(.105 * math.sin(u), .87 + .03 * k, .075 + .115 * math.cos(u)))), .032) for u in np.linspace(0, 2 * pi, 13)]) for k in (0, 1, 2)]; el(Q(0, .96, .06), (.09, .07, .10))
    for s in (1, -1): tb([(*Q(s * .10, .05, .02), .13), (*Q(s * .27, -.10, .20), .098), (*Q(s * .31, -.22, .30), .075), (*Q(s * .30, -.48, .16), .058), (*Q(s * .29, -.62, .10), .045)]); tb([(*Q(s * .29, -.65, .08), .045), (*Q(s * .30, -.67, .24), .032)])
    tb([(*Q(-.20, .52, .06), .078), (*Q(-.32, .74, .10), .062), (*Q(-.30, 1.02, .16), .046), (*Q(-.29, 1.10, .17), .052)]); tb([(*Q(.20, .52, .06), .078), (*Q(.28, .30, .14), .062), (*Q(.12, .22, .36), .045), (*Q(.08, .24, .42), .05)])
    # manteau : pans qui volent derrière
    for i in range(13): x = (i - 6) * .034; b = .02 * math.sin(i * 1.9); tb([(*Q(x, .52, -.07), .045), (*Q(x * 1.25, .30 + b, -.20), .042), (*Q(x * 1.5, .10 + b * 2, -.40), .042), (*Q(x * 1.7, .0 + b * 2, -.60), .034)], 5)
    for s in (1, -1): tb([(*Q(s * .16, .06, .0), .05), (*Q(s * .30, -.06, .0), .07), (*Q(s * .33, -.26, -.02), .055), (*Q(s * .32, -.38, -.03), .018)])
    me = bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in np.concatenate(C.V)], [], [tuple(f) for f in C.F]); o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0125; l = o.modifiers.new('l', 'SMOOTH'); l.factor = .5; l.iterations = 5; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 1
    n = sum(len(p.vertices) - 2 for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons); d.ratio = 15000 / n; bpy.context.evaluated_depsgraph_get().update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); BR = dict(col='#8a6a45', rough=.42, metal=.85); K = 3.3
    g = Geo(); g.add(np.array([v.co[:] for v in m.vertices]) * K, [tuple(p.vertices) for p in m.polygons], **BR); p0 = np.array(Q(-.29, 1.10, .17)) * K; u = np.array([0, .30, .95]); g.cyl(p0 - u * 3.6, p0 + u * 4.2, .055, n=8, **BR); g.cyl(p0 + u * 4.2, p0 + u * 5.2, .17, .01, n=8, **BR); g.box((0, -.12, -1.2), (3.4, .3, 3.2), .1, 2, **BR); return g
def mur():      # clôture pleine de 6 m
    g = Geo(); B(g, -3, 3, 0, 2.5, -.12, .12, **MUR); B(g, -3, 3, 2.5, 2.64, -.2, .2, **PL); [B(g, s * 2.98 - .2, s * 2.98 + .2, 0, 2.9, -.22, .22, .03, **PL) for s in (1,)]; B(g, -3, 3, 0, .4, -.16, .16, **BET); return g
def grille():   # grille officielle de 6 m : muret blanc, barreaux, pointes dorées
    g = Geo(); B(g, -3, 3, 0, .75, -.16, .16, **PL); B(g, -3, 3, .75, .85, -.22, .22, **PL); B(g, 2.7, 3.3, 0, 3.3, -.3, .3, .04, **PL); B(g, 2.6, 3.4, 3.3, 3.45, -.4, .4, .03, **PL)
    for y in (1.05, 2.6): B(g, -2.7, 2.7, y - .04, y + .04, -.03, .03, **NOIRM)
    for i in range(20): x = -2.62 + i * .275; g.cyl((x, .85, 0), (x, 2.86, 0), .022, n=5, caps=False, **NOIRM); g.cyl((x, 2.86, 0), (x, 3.06, 0), .05, .004, n=5, col='#d9b04a', rough=.35, metal=.6)
    return g
def lampe():    # candélabre double du boulevard
    g = Geo(); W_ = dict(col='#e4e6e6', rough=.4, metal=.35); g.cyl((0, 0, 0), (0, .9, 0), .17, .14, n=12, **W_); g.cyl((0, .9, 0), (0, 9.6, 0), .11, .07, n=10, **W_)
    for s in (1, -1): g.tube([(0, 8.7, 0), (s * .8, 9.7, 0), (s * 1.9, 10.05, 0), (s * 2.5, 10.05, 0)], [.05, .05, .045, .045], 7, **W_); g.box((s * 2.75, 10.02, 0), (1.1, .10, .34), .03, **W_); g.box((s * 2.8, 9.96, 0), (.9, .02, .26), 0, col='#fff2d8', em=6)
    return g
def lampe1():   # lampe de rue simple
    g = Geo(); W_ = dict(col='#c9ccca', rough=.5, metal=.4); g.cyl((0, 0, 0), (0, 7.4, 0), .09, .06, n=9, **W_); g.tube([(0, 7.2, 0), (0, 7.6, .5), (0, 7.7, 1.3)], [.045] * 3, 6, **W_); g.box((0, 7.68, 1.6), (.28, .08, .8), .02, **W_); g.box((0, 7.63, 1.62), (.22, .02, .64), 0, col='#fff2d8', em=6); return g
def drapeau():  # mât et drapeau du Bénin
    g = Geo(); g.cyl((0, 0, 0), (0, .35, 0), .35, n=16, **PL); g.cyl((0, .35, 0), (0, 11, 0), .07, .04, n=8, **ALU); g.join(Geo().lathe([(-.1, .01), (-.07, .07), (0, .1), (.07, .07), (.1, .01)], 10, 'y', col='#d9b04a', rough=.3, metal=.7), at=(0, 11.05, 0)); n = 10
    X = lambda t: .06 + 3.0 * t; Zf = lambda t, y: .16 * math.sin(t * 7 + y * .5) * t ** .5
    for i in range(n):
        for c, y0, y1 in (('#0f7a3e', 8.7, 10.8), ('#f2c318', 9.75, 10.8), ('#c8202b', 8.7, 9.75)):
            a, b = i / n, (i + 1) / n
            if (c == '#0f7a3e') != (a < .4): continue
            q = [(X(a), y0, Zf(a, y0)), (X(b), y0, Zf(b, y0)), (X(b), y1, Zf(b, y1)), (X(a), y1, Zf(a, y1))]; g.add(q, [(0, 1, 2, 3)], col=c, rough=.8); g.add([(x, y, z - .01) for x, y, z in q], [(3, 2, 1, 0)], col=c, rough=.8)
    return g
def abri():     # arrêt de bus
    g = Geo(); B(g, -2.6, 2.6, 2.5, 2.62, -.9, .9, .03, **ALU); [g.cyl((x, 0, -.7), (x, 2.5, -.7), .05, n=8, **NOIRM) for x in (-2.4, 0, 2.4)]; B(g, -2.4, 2.4, .5, 2.3, -.72, -.69, col='#9fb9c2', rough=.1, metal=.4); B(g, -2, 1, .42, .5, -.6, -.15, .02, col='#a8683a', rough=.6, em=BOIS); B(g, 1.5, 2.5, .3, 2.3, -.62, -.5, .02, col='#1c6b3c', rough=.5); return g
def bac():      # jardinière longue de l'esplanade
    g = Geo(); B(g, -3, 3, 0, .5, -.7, .7, .05, col='#d8cfbf', rough=.85, em=BETON); B(g, -2.85, 2.85, .5, .52, -.55, .55, col='#4a3524', rough=1)
    for i in range(420): p = np.array([R(-2.8, 2.8), .5 + R(.02, .5), R(-.5, .5)]); a = R(0, 6.28); s = R(.07, .15); t = np.array([math.cos(a), R(-.4, .4), math.sin(a)]) * s; b = np.array([-math.sin(a) * .6, .8, math.cos(a) * .6]) * s; g.add([p - t, p + b, p + t, p - b * .4], [(0, 1, 2, 3), (3, 2, 1, 0)], col=teinte(['#c8202b', '#f2c318', '#4f7a30', '#4f7a30', '#3f6a28'][i % 5], .15), rough=.8, em=7)
    return g
def socle():    # socle du cavalier : trois gradins de granit, dé de pierre, plaque
    g = Geo(); [B(g, -a, a, y, y + .45, -b, b, .04, col='#b9b1a4', rough=.8, em=BETON) for a, b, y in ((6.4, 4.8, 0), (5.7, 4.1, .45), (5.0, 3.4, .9))]; B(g, -4.1, 4.1, 1.35, 6.6, -2.3, 2.3, .1, col='#7a5a48', rough=.45, em=ROCHE); B(g, -4.5, 4.5, 6.6, 7.1, -2.7, 2.7, .08, col='#c9bfae', rough=.7); B(g, -4.4, 4.4, 1.35, 1.8, -2.6, 2.6, .06, col='#c9bfae', rough=.7)
    for s in (1, -1): q = Geo(); B(q, -2.4, 2.4, 3, 5.4, 0, .1, .03, col='#2a2320', rough=.35, metal=.5); q.text('BIO GUÉRA', .72, .05, at=(0, 4.55, .12), col='#d9b04a', metal=.6, rough=.4); q.text('Héros du Borgou', .42, .04, at=(0, 3.65, .12), col='#d9b04a', metal=.6, rough=.4); g.join(q, m=ry(0 if s > 0 else pi), at=(0, 0, s * 2.32))
    return g
def souvenir():   # mémorial : trois voiles blanches autour d'une flamme
    g = Geo(); g.lathe([(0, 9), (.35, 9), (.35, 7.6), (.7, 7.6), (.7, .02)], 40, 'y', col='#a8482c', rough=.85); g.lathe([(.7, 4.6), (1.05, 4.6), (1.05, .02)], 32, 'y', col='#cfc6b6', rough=.8)
    for i in range(3):
        q = Geo(); n = 16; pts = []
        for k in range(n + 1): t = k / n; x = 3.9 - 2.6 * t ** 1.6; y = 1 + 20 * t; w = 1.9 * (1 - t) ** .8 + .22; e = .55 * (1 - t) + .18; pts += [(x + e, y, -w), (x + e, y, w), (x - e, y, w), (x - e, y, -w)]
        q.add(pts, [(k * 4 + a, k * 4 + (a + 1) % 4, k * 4 + 4 + (a + 1) % 4, k * 4 + 4 + a)[::-1] for k in range(n) for a in range(4)] + [tuple(range(n * 4, n * 4 + 4))[::-1]], **PL); g.join(q, m=ry(i * 2 * pi / 3))
    g.join(Geo().lathe([(0, .9), (.5, 1.2), (.9, 1.25), (1.0, 1.0), (.95, .02)], 24, 'y', col='#6b5230', rough=.4, metal=.7), at=(0, 1.05, 0)); g.join(Geo().lathe([(0, .02), (.25, .42), (.7, .34), (1.3, .13), (1.8, .01)], 10, 'y', col='#ff9a2c', em=9), at=(0, 2, 0))
    for i in range(3): g.join(Geo().text(['PLACE DU SOUVENIR', 'AUX MARTYRS', 'À NOS HÉROS'][i], .5, .05, col='#5a3a20', at=(0, .53, 7.66)), m=ry(i * 2 * pi / 3))
    return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'ma_congres': (congres, 12, 4., 0), 'ma_tours': (tours, 10, 3., 0), 'ma_minist0': (lambda: ministere(0), 12, 2.5, 4), 'ma_minist1': (lambda: ministere(1), 12, 2.5, 4), 'ma_minist2': (lambda: ministere(2), 12, 2.5, 4), 'ma_justice': (justice, 14, 3., 3), 'ma_orisha': (orisha, 12, 2.5, 4), 'ma_diplomate': (diplomate, 12, 2.5, 4), 'ma_erevan': (erevan, 14, 3., 4),
         'ma_imm0': (lambda: immeuble(0), 16, 1.6, 2), 'ma_imm1': (lambda: immeuble(1), 12, 2., 3), 'ma_imm2': (lambda: immeuble(2), 12, 2., 3), 'ma_imm3': (lambda: immeuble(3), 12, 2., 3), 'ma_villa0': (lambda: villa(0), 16, 1.6, 1.5), 'ma_villa1': (lambda: villa(1), 16, 1.6, 1.5),
         'ma_mur': (mur, 12, .8, 1.2), 'ma_grille': (grille, 0, 1, 0), 'ma_lampe': (lampe, 0, 1, 0), 'ma_lampe1': (lampe1, 0, 1, 0), 'ma_drapeau': (drapeau, 0, 1, 0), 'ma_abri': (abri, 0, 1, 0), 'ma_bac': (bac, 14, .5, 0), 'ma_cavalier': (cavalier, 20, 1.5, 0), 'ma_socle': (socle, 16, 1.5, 1.2), 'ma_souvenir': (souvenir, 16, 2., 0)}
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d, floor=.45, coupe=c)
    pk.save(SORTIE + '/marina')
