"""Campus d'Abomey-Calavi : le bois aux bancs de béton (acacias, bancs, tables, litière) et l'entrée des jardins botanique et zoologique.
Unités en mètres, façade vers +z. Les modèles rejoignent assets/calavi (tools/fusion.py).
Usage : python tools/build_bois.py <sortie> [noms...]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from build_calavi import *
CIM, CIM2 = '#b39c80', '#9c8468'
K = dict(col=CIM, rough=.95, em=BETON)
def lisse(P, k=2):   # coins arrondis d'un contour fermé
    for _ in range(k): P = [q for i in range(len(P)) for q in ((.75 * P[i][0] + .25 * P[(i + 1) % len(P)][0], .75 * P[i][1] + .25 * P[(i + 1) % len(P)][1]), (.25 * P[i][0] + .75 * P[(i + 1) % len(P)][0], .25 * P[i][1] + .75 * P[(i + 1) % len(P)][1]))]
    return P

# ------------------------------------------------------------ bancs et tables de béton
def banc_haut():
    """Banc à haut dossier : deux joues pleines, tête ronde, accoudoir en marche, planches du dossier et de l'assise, dalle pour les pieds."""
    g = Geo(); g.box((0, .03, .42), (1.75, .10, .95), .02, col='#a67d5e', rough=.95, em=BETON)
    cy, cz, r = 1.19, -.27, .165
    tete = [(cz + r * math.sin(a), cy - r * math.cos(a)) for a in np.linspace(.62, 2 * pi - .62, 15)]      # disque de la tête, ouvert en bas
    P = [(-.36, -.05), (.33, -.05), (.33, .56), (.30, .60), (.10, .585), (-.02, .60), (-.10, .70), (-.15, .86), (-.165, 1.0)] + tete + [(-.375, 1.0), (-.37, .6)]
    for s in (1, -1):
        g.prof(P, .125, .012, s * .93, **K); g.box((s * 1.0, .50, .02), (.05, .065, .50), .012, col=CIM2, rough=.95, em=BETON)    # moulure de côté
        g.box((s * 1.0, .02, -.02), (.03, .20, .16), .01, col='#6d5a45', rough=.98)
    T3 = ((0, 1.24), (.74, .24), (-.74, .24))    # planches en trois morceaux : l'ombre des joues reste dans les coins
    for x, w in T3: g.box((x, .455, .09), (w, .07, .44), 0, **K)
    for y, h in ((.90, .25), (.64, .10)): [g.box((x, y, -.20 - (y - .6) * .13), (w, h, .06), 0, m=rx(-.13), **K) for x, w in T3]
    return g
def pied_galbe(h, w0, w1, w2):   # pied taillé en taille de guêpe : (demi-largeurs en bas, à la taille, en haut)
    n = 9; D = [(w1 + ((w0 if t < .5 else w2) - w1) * abs(2 * t - 1) ** 2.2, t * h) for t in np.linspace(0, 1, n)]; return D + [(-x, y) for x, y in D[::-1]]
def table():
    """Table de pique-nique : plateau, deux bancs, pieds galbés, dalle en deux morceaux."""
    g = Geo(); D = dict(col='#a17a5c', rough=.96, em=BETON)
    for s in (1, -1): g.box((s * .02, .04, s * .60), (2.25, .11, 1.17), .025, m=ry(s * .012), **D)
    g.box((0, .775, 0), (2.05, .075, .66), .018, **K)
    for s in (1, -1):
        g.prof([(a, b + .08) for a, b in pied_galbe(.66, .30, .17, .30)], .13, .012, s * .78, **K); g.box((0, .485, s * .80), (2.05, .07, .33), .016, **K)
        for t in (1, -1): g.prof([(a + s * .80, b + .08) for a, b in pied_galbe(.38, .17, .10, .16)], .13, .012, t * .78, **K)
    return g
def livre(): g = Geo(); g.box((0, .012, 0), (.21, .024, .29), .004, col='#e9e6da', rough=.8); g.box((.01, .03, .0), (.20, .012, .28), .003, m=ry(.2), col='#2f62a8', rough=.6); return g

# ------------------------------------------------------------ souches, bûches, gravats
EC, EC2 = '#6d5947', '#8a7059'
def souche():
    g = Geo(); rnd = np.random.default_rng(3); n = 11; P = []; A_ = [1 + .16 * math.sin(i * 2.1) + .06 * rnd.random() for i in range(n)]
    for y, k in ((-.1, 1.55), (.06, 1.18), (.30, .98), (.62, .95)): P += [(.15 * k * A_[i] * math.cos(i / n * 2 * pi), y + (.05 * math.sin(i * 1.7) if y > .6 else 0), .15 * k * A_[i] * math.sin(i / n * 2 * pi)) for i in range(n)]
    g.add(P, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(3) for i in range(n)], col=EC, rough=.95, em=30); g.add(P[-n:], [tuple(range(n))[::-1]], col='#b58c62', rough=.9, em=BOIS); return g
def tronc(g, a, b, r0, r1, col=EC, n=8):
    a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2 + [R(-.03, .03), R(-.02, .02), R(-.03, .03)]; g.tube([a, m, b], [r0, (r0 + r1) / 2 * R(.94, 1.06), r1], n, col=teinte(col, .1), rough=.95, em=30)
    for q, u in ((a, a - b), (b, b - a)): u = u / np.linalg.norm(u); g.cyl(q, q + u * .004, r0 * .93 if q is a else r1 * .93, n=n, col='#b99068', rough=.9)
def buches():
    """Bûches dressées contre un arbre et gravats au pied."""
    random.seed(8); g = Geo()
    for i in range(8): a = -1.2 + i * .34; tronc(g, (math.sin(a) * .85, .03, .35 + math.cos(a) * .55), (math.sin(a) * .22, R(1.05, 1.45), R(-.05, .1)), R(.085, .12), R(.065, .09))
    tronc(g, (-1.15, .10, .25), (-.55, .75, .1), .1, .08); gravats(g, 1.35, .25, .75, .42, 26, 5); return g
def gravats(g, x, z, R0, H, n, s):
    rnd = np.random.default_rng(s); C = ['#a9764e', '#b98a63', '#9a6a48', '#c2a07c', '#8d7a66']
    g.add([(x + R0 * 1.15 * math.cos(i / 12 * 2 * pi), -.02, z + R0 * 1.0 * math.sin(i / 12 * 2 * pi)) for i in range(12)] + [(x + R0 * .5 * math.cos(i / 12 * 2 * pi), H * .62, z + R0 * .45 * math.sin(i / 12 * 2 * pi)) for i in range(12)] + [(x, H * .8, z)], [(i, 12 + i, 12 + (i + 1) % 12, (i + 1) % 12) for i in range(12)] + [(12 + i, 24, 12 + (i + 1) % 12) for i in range(12)], col='#9a6a4a', rough=.98)
    for i in range(n):
        a = rnd.random() * 2 * pi; q = rnd.random() ** .6; y = H * (1 - q) * .95 + .05; d = (.40 * rnd.uniform(.5, 1), .18, .19 * rnd.uniform(.7, 1.1)); m = ry(rnd.random() * 6.3) @ rx(rnd.uniform(-.5, .5)) @ rz(rnd.uniform(-.5, .5)); g.box((x + R0 * q * math.cos(a), y, z + R0 * q * math.sin(a)), d, .012, m=m, col=teinte(C[i % 5], .1), rough=.95, em=BETON)
def briques(): random.seed(4); g = Geo(); gravats(g, 0, 0, 1.75, .78, 64, 11); return g

# ------------------------------------------------------------ litière : feuilles mortes, gousses enroulées, papiers et sachets
def litiere(k):
    rnd = np.random.default_rng(70 + k); g = Geo(); A = lambda a, b: a + (b - a) * rnd.random()
    def pt(e=1.0): a = A(0, 2 * pi); r = 2.1 * math.sqrt(rnd.random()) * e; return np.array([r * math.cos(a), 0, r * math.sin(a)])
    C = ['#a87a54', '#8d5f40', '#c49a70', '#7a5138', '#b98a5a', '#d0ab80']
    for i in range(150):     # feuilles en faucille, un peu bombées
        c = pt() + [0, A(.012, .035), 0]; a = A(0, 6.3); L, w = A(.055, .11), A(.016, .028); u = np.array([math.cos(a), A(-.12, .12), math.sin(a)]); v = np.array([-u[2], 0, u[0]]); g.add([c - u * L, c + v * w + [0, A(0, .02), 0], c + u * L + v * .02, c - v * w * .6 + [0, A(0, .012), 0]], [(3, 2, 1, 0)], col=teinte(C[i % 6], .16), rough=.9)
    for i in range(26):      # gousses d'acacia : petits rubans enroulés
        c = pt(); a0 = A(0, 6.3); r = A(.035, .07); T_ = np.linspace(0, A(3.5, 6.5), 7); P = []; q = A(.7, 1.3)
        for t in T_: d = np.array([math.cos(a0 + t), 0, math.sin(a0 + t) * q]); P += [c + d * r + [0, .014, 0], c + d * (r + .016) + [0, .026, 0]]
        g.add(P, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(6)], col=teinte('#c7a582' if i % 3 else '#7d5a40', .12), rough=.8)
    for i in range(4 + k):       # papiers froissés, sachets d'eau
        c = pt(.9); s = A(.06, .13); n = 6; co = ['#f1efe9', '#e4e8ec', '#a9c6da', '#f4f2ec', '#d9d5c8'][i % 5]; V = [c + [0, A(.03, .07), 0]] + [c + [s * A(.6, 1.2) * math.cos(j / n * 6.283), A(.008, .05), s * A(.5, 1.1) * math.sin(j / n * 6.283)] for j in range(n)]; g.add(V, [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)], col=co, rough=.55)
    if k == 1:   # sachet noir noué
        c = np.array([.9, .07, .5]); ell(g, c, (.15, .08, .11), 9, 6, col='#141416', rough=.3); g.tube([c + [.05, .06, 0], c + [.11, .14, .02], c + [.10, .19, .05]], [.03, .012, .03], 5, col='#141416', rough=.3)
    return g

# ------------------------------------------------------------ acacias élancés : troncs minces, houppier haut et clair, feuilles pendantes
def acacia(k):
    """0 : tronc unique penché ; 1 : cépée de cinq troncs ; 2 : fourche ; 3 : jeune tige."""
    rnd = np.random.default_rng(300 + k); A = lambda a, b: a + (b - a) * rnd.random(); g = Geo(); B = []
    ECO = ['#6b5a4a', '#594738', '#77675a', '#4b3b30']
    def tige(x, z, H, r, dx, dz, n=7, bas=-.3, cr=1):
        w = [A(-.16, .16) for _ in range(4)]; P = [np.array([x + dx * t ** 1.4 + w[0] * math.sin(t * 6) * .8, bas + (H - bas) * t, z + dz * t ** 1.4 + w[1] * math.sin(t * 5 + 1) * .8]) for t in np.linspace(0, 1, 6)]
        g.tube(P, [r * 1.35, r, r * .86, r * .68, r * .45, .025], n, col=teinte(ECO[int(A(0, 4))], .08), rough=.95, em=30)
        for j in range(int(7 * cr)):    # branches montantes
            t = .46 + .5 * (j + A(.1, .9)) / (7 * cr); q = P[int(t * 5)] + (P[min(5, int(t * 5) + 1)] - P[int(t * 5)]) * (t * 5 % 1); a = j * 2.4 + A(-.5, .5); L = (1 - t) * 3.0 + A(.7, 1.3); e = q + np.array([math.cos(a) * L, L * A(.55, 1.0), math.sin(a) * L]); m = (q + e) / 2 + [0, -.12, 0]; g.tube([q, m, e], [r * .36 * (1.3 - t), r * .22, .012], 4, col='#77634f', rough=.95, em=30); B.append((m, .62)); B.append((e, 1.0)); B.append(((e + m) / 2 + [0, .2, 0], .8))
        B.append((P[5], .9))
    if k == 0: tige(0, 0, 14.5, .17, 1.3, .3, 8, cr=1.35)
    elif k == 1: [tige(.34 * math.cos(a), .34 * math.sin(a), h, r, 1.9 * math.cos(a), 1.9 * math.sin(a), 6, cr=.72) for a, h, r in ((.2, 14, .13), (1.5, 15.5, .14), (2.8, 12.5, .11), (4.1, 14.8, .13), (5.3, 11.6, .10))]
    elif k == 2: tige(.12, 0, 13.2, .19, 2.2, .4, 7, cr=1); tige(-.13, 0, 12.2, .16, -1.7, -.5, 7, cr=.9); g.tube([(0, -.3, 0), (0, .5, 0), (0, 1.2, 0)], [.42, .30, .25], 9, col='#6f5a47', rough=.95, em=30)
    else: tige(0, 0, 10.5, .085, .7, -.4, 6, cr=.8)
    # bouquets : grandes touffes (gardées de loin) puis feuilles en faucille qui pendent
    V = ['#3f5a2c', '#4a6730', '#334b25', '#577338', '#6d8545']; hy = max(b[0][1] for b in B); gros, fin_ = [], []
    for c, s in B:
        for i in range(8 if k != 1 else 6):
            d = rnd.normal(size=3); d /= np.linalg.norm(d); q = c + d * s * A(.35, 1.0) * np.array([1, .7, 1]); a = A(0, 6.3); u = np.array([math.cos(a), A(-.35, .35), math.sin(a)]); v = np.cross(u, rnd.normal(size=3)); v /= np.linalg.norm(v); L, w = A(.40, .68) * s, A(.13, .24) * s; h = .56 + .44 * (q[1] / hy) * (.7 + .3 * d[1]); co = np.clip(hexc(V[int(A(0, 5))]) * A(.8, 1.15) * h, 0, 1)
            gros.append(([q - u * L, q + v * w, q + u * L * .9 - [0, .12, 0], q - v * w], co))
        for i in range(17 if k != 1 else 11):
            d = rnd.normal(size=3); d /= np.linalg.norm(d); q = c + d * s * A(.6, 1.35) * np.array([1, .75, 1]); a = A(0, 6.3); u = np.array([math.cos(a) * .55, -A(.6, 1.0), math.sin(a) * .55]); v = np.array([-math.sin(a), 0, math.cos(a)]); L, w = A(.16, .28), A(.045, .085); co = np.clip(hexc(V[int(A(0, 5))]) * A(.75, 1.2), 0, 1); fin_.append(([q, q + u * L + v * w, q + u * L * 2.1 + v * .05, q + u * L - v * w], co))
    for P, c in gros: g.add(P, [(0, 1, 2, 3)], col=c, rough=.84, em=7)         # .84 : grande touffe (voir build_lod_pack.mjs)
    for P, c in fin_: g.add(P, [(0, 1, 2, 3)], col=c, rough=.76, em=7)
    return g

# ------------------------------------------------------------ entrée des jardins : mur à lettres, guichet vert, portail à affiches, mur ancien
MENTHE, SAPIN = '#a9cdb6', '#1f5a48'
def entree():
    """Origine au milieu du portail. De gauche à droite : mur à lettres, guichet, poteau, vantail fermé, passage, vantail ouvert contre le mur."""
    g = Geo(); W_ = dict(col='#b9a893', rough=.93, em=ECAILLE)
    g.box((-11.55, 1.08, -.1), (10.1, 2.24, .22), .015, **W_); g.box((-11.55, 2.22, -.1), (10.16, .07, .28), .01, col='#8d7c69', rough=.95, em=MOUSSE)
    g.box((-11.55, 1.18, .02), (9.5, .98, .03), .004, col='#1f4a3c', rough=.7); g.box((-11.55, 1.18, .032), (9.40, .88, .03), .004, col=MENTHE, rough=.7)
    g.box((-11.55, .16, .025), (10.1, .34, .03), 0, col='#a9704e', rough=.97, em=MOUSSE)
    # guichet
    g.box((-5.05, 1.32, -.75), (2.75, 2.64, 1.7), .02, col=MENTHE, rough=.85, em=ECAILLE); g.box((-5.05, .36, -.74), (2.80, .72, 1.74), .01, col=SAPIN, rough=.7); g.box((-5.05, 2.70, -.72), (3.05, .13, 2.0), .02, col='#9fb3a3', rough=.9, em=BETON)
    g.box((-5.35, 1.62, .11), (1.25, .98, .03), .005, col='#17392f', rough=.5); g.box((-5.35, 1.62, .14), (1.12, .84, .03), 0, col='#0e1c19', rough=.2); g.box((-5.35, 1.08, .22), (1.45, .06, .28), .01, col='#2a6a56', rough=.6); g.box((-5.92, 1.86, .165), (.20, .26, .01), 0, col='#efeee6', rough=.6); g.box((-4.95, 2.24, .13), (.34, .10, .04), 0, col='#10231e')
    # poteaux et potence en treillis avec sa longue pancarte
    for x in (-3.42, 3.2): g.box((x, 1.45, 0), (.36, 2.9, .36), .02, col='#b7b3a2', rough=.9, em=ECAILLE); g.box((x, 2.94, 0), (.46, .10, .46), .015, col='#8f8a7a', rough=.93)
    F = dict(col='#3d4a45', rough=.6, metal=.4)
    for x in (-3.1, 2.9): g.cyl((x, 0, -.1), (x, 5.0, -.1), .045, n=7, **F)
    for y in (2.95, 3.35, 4.2): g.cyl((-3.1, y, -.1), (2.9, y, -.1), .028, n=6, **F)
    for i in range(16): x = -3.1 + i * .4; g.cyl((x, 2.95, -.1), (x, 4.2, -.1), .012, n=4, caps=False, **F); (g.cyl((x, 3.35, -.1), (min(2.9, x + .4), 4.2, -.1), .010, n=4, caps=False, **F) if i < 15 else None)
    g.box((-.1, 4.62, -.1), (6.3, .74, .07), .008, col='#cfcabb', rough=.75); g.box((-.1, 4.62, -.1), (6.4, .84, .04), .004, col='#6d6f66', rough=.7)
    # vantaux de tôle : haut bleu nuit, bas vert, affiches
    def battant(L):
        q = Geo(); q.box((L / 2, 1.28, 0), (L, 2.36, .05), .006, col='#26344f', rough=.55, metal=.25); q.box((L / 2, .50, .004), (L, .78, .055), .004, col='#1f5a50', rough=.6, metal=.2)
        for x in (.04, L - .04): q.box((x, 1.28, 0), (.08, 2.44, .08), .008, col='#1b2538', rough=.5, metal=.4)
        for y in (.09, .92, 2.46): q.box((L / 2, y, 0), (L, .07, .08), .006, col='#1b2538', rough=.5, metal=.4)
        for i in range(int(L / .16)): q.box((.1 + i * .16, 1.7, .03), (.02, 1.46, .015), 0, col='#2f3f5e', rough=.5, metal=.25)
        return q
    b = battant(3.0); [b.box((x, y, .048), (w, h, .012), 0, m=None, col=c, rough=.7) for x, y, w, h, c in ((.38, 1.95, .42, .62, '#d9d6c6'), (1.18, 2.08, .46, .34, '#eceae0'), (1.10, 1.48, .30, .42, '#f1efe8'), (1.52, 1.36, .34, .56, '#f4f3ee'), (2.42, 1.98, .40, .64, '#cfc9b4'), (2.0, 2.12, .26, .34, '#e6d9a8'))]
    for x, y, w, n in ((.38, 1.95, .30, 5), (1.18, 2.08, .34, 3), (1.52, 1.36, .24, 6), (2.42, 1.98, .28, 5), (1.10, 1.48, .2, 4)): [b.box((x, y + .16 - i * .075, .056), (w * (1 if i else .7), .022, .004), 0, col='#3c4450' if i else '#a33327', rough=.7) for i in range(n)]
    g.join(b, at=(-3.2, .04, 0)); g.join(battant(2.9), m=ry(-1.32 + pi), at=(3.0, .04, -.12)); return g
def mur_blanc():
    """Six mètres de mur bas chaulé, piliers clairs, ouvertures sombres et bandes rouges sous un petit auvent."""
    g = Geo(); g.box((0, .50, 0), (6, 1.0, .24), .012, col='#d3dadb', rough=.9, em=ECAILLE); g.box((0, .10, .125), (6, .22, .02), 0, col='#a9704e', rough=.97, em=MOUSSE); g.box((0, 1.52, -1.55), (6, 1.05, .1), 0, col='#5e2f2a', rough=.85)
    for i in range(5): g.box((-2.85 + i * 1.425, 1.52, 0), (.17, 1.06, .20), .01, col='#cdbfae', rough=.9, em=PLATRE)
    for i, c in enumerate(('#8f3a33', '#2c5a4c', '#8f3a33', '#53483f')): g.box((-2.14 + i * 1.425, 1.42 if i % 2 else 1.24, -.10), (1.24, .84 if i % 2 else .44, .04), .004, col=c, rough=.7)
    g.box((0, 2.12, -.72), (6.05, .09, 2.1), .01, m=None, col='#7d4038', rough=.8, em=TOLE); g.box((0, 2.06, .26), (6.05, .14, .06), .005, col='#a89a86', rough=.85, em=BOIS); return g
def mur_vieux():
    """Mur ancien de six mètres, moisi, avec deux hauts piliers couverts de papiers."""
    g = Geo(); g.box((0, .58, 0), (6, 1.18, .26), .02, col='#b39d83', rough=.96, em=MOUSSE); g.box((0, 1.19, 0), (6.02, .10, .34), .02, col='#756650', rough=.97, em=MOUSSE)
    for x in (-2.95, .05):
        g.box((x, 1.42, .02), (.34, 2.84, .34), .015, col='#a5917c', rough=.95, em=ECAILLE); g.box((x, 2.86, .02), (.38, .07, .38), .01, col='#8a5a44', rough=.95)
        for y, h, c in ((1.72, .42, '#e3dfd2'), (2.24, .32, '#d9d3c0'), (1.30, .30, '#efece2')): g.box((x + .02, y, .196), (.23, h, .008), 0, col=c, rough=.75); [g.box((x + .02, y + h * .3 - i * .07, .202), (.16, .02, .003), 0, col='#4a4f58' if i else '#a33327', rough=.7) for i in range(max(2, int(h / .1)))]
    return g
def retour():
    """Retour du mur ancien vers le portail : panneau blanc écrit, avis collés, pilier d'angle."""
    g = Geo(); g.box((0, 1.10, 0), (3.6, 2.24, .24), .02, col='#a9967f', rough=.95, em=ECAILLE); g.box((.05, 1.30, .125), (3.1, 1.55, .012), .003, col='#d8dcdc', rough=.75); g.box((1.72, 1.42, .02), (.34, 2.84, .34), .015, col='#a5786a', rough=.95, em=ECAILLE); g.box((1.72, 2.86, .02), (.38, .07, .38), .01, col='#8a5a44', rough=.95)
    for i in range(9): g.box((-.1 + (i % 3) * .12, 1.88 - i * .145, .134), (2.5 - .35 * (i % 3), .06, .003), 0, col='#51606c' if i else '#24407a', rough=.7)
    for y, h in ((2.1, .5), (1.4, .42)): g.box((1.70, y, .195), (.24, h, .008), 0, col='#e9e5d8', rough=.75)
    return g
def fourre(k):
    """Fourré sombre et dense derrière le mur : masse de feuillage, lianes qui débordent."""
    rnd = np.random.default_rng(500 + k); A = lambda a, b: a + (b - a) * rnd.random(); g = Geo(); L = []; V = ['#2c4a22', '#38602a', '#223a1b', '#4a7431', '#5b853a']
    for i in range(7): c = np.array([A(-2.6, 2.6), A(1.2, 4.4 + k), A(-.8, .8)]); r = np.array([A(1.1, 1.8), A(1.0, 1.7), A(.9, 1.3)]); L.append((c, r)); ell(g, c, r * .60, 8, 5, col='#1f3516', rough=.95, em=7)
    g.box((0, 1.1, -.2), (6, 2.2, 1.0), .2, col='#1a2b14', rough=.95, em=7)
    for i in range(900):
        c, r = L[i % 7]; d = rnd.normal(size=3); d[2] = abs(d[2]) if i % 4 else d[2]; d /= np.linalg.norm(d); q = c + d * r * A(.58, 1.10); q[1] = max(q[1], .2); u = np.cross(d, rnd.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u) + d * .4; s = A(.13, .27); co = np.clip(hexc(V[int(A(0, 5))]) * A(.75, 1.25) * (.75 + .35 * d[1]), 0, 1); g.add([q - u * s, q - v * s * .55, q + u * s - [0, .05, 0], q + v * s * .55], [(0, 1, 2, 3)], col=co, rough=.97, em=7)
    return g
def touffu(k):
    """Grand arbre sombre du jardin : tronc court, large couronne dense."""
    rnd = np.random.default_rng(520 + k); A = lambda a, b: a + (b - a) * rnd.random(); g = Geo(); V = ['#2f4f24', '#3b652c', '#26401c', '#4d7833', '#5d8a3b']; H = 5.2 + k; L = []
    g.tube([(0, -.3, 0), (.1, 1.6, .05), (-.05, 3.2, 0), (0, H, .1)], [.48, .34, .28, .12], 8, col='#5a4838', rough=.95, em=30)
    for i in range(5): a = i * 1.257 + A(-.3, .3); g.tube([(0, 2.4 + .2 * i, 0), (math.cos(a) * 1.3, 3.8, math.sin(a) * 1.3), (math.cos(a) * 2.7, H + A(-.4, .8), math.sin(a) * 2.7)], [.2, .14, .05], 5, col='#5a4838', rough=.95, em=30)
    for i in range(11): a = i * 2.4; q = 0 if i == 0 else A(1.6, 3.2); c = np.array([q * math.cos(a), H + A(-.6, 1.2) + (1.4 if i == 0 else 0), q * math.sin(a)]); r = np.array([A(1.5, 2.1), A(1.0, 1.5), A(1.5, 2.1)]); L.append((c, r)); ell(g, c, r * .60, 8, 5, col='#1f3516', rough=.97, em=7)
    for i in range(1500):
        c, r = L[i % 11]; d = rnd.normal(size=3); d /= np.linalg.norm(d); q = c + d * r * A(.58, 1.10); u = np.cross(d, rnd.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d, u) + d * .4; s = A(.20, .40); co = np.clip(hexc(V[int(A(0, 5))]) * A(.75, 1.25) * (.74 + .34 * d[1]), 0, 1); g.add([q - u * s, q - v * s * .5, q + u * s - [0, .08, 0], q + v * s * .5], [(0, 1, 2, 3)], col=co, rough=.97, em=7)
    return g
def herbes():
    """Touffe de jeunes pousses au pied des bancs et des souches."""
    rnd = np.random.default_rng(9); A = lambda a, b: a + (b - a) * rnd.random(); g = Geo()
    for i in range(16):
        a, r = A(0, 6.3), .42 * math.sqrt(rnd.random()); b = np.array([r * math.cos(a), 0, r * math.sin(a)]); t = b + [A(-.12, .12), A(.12, .42), A(-.12, .12)]; g.cyl(b, t, .006, .003, n=3, caps=False, col='#6d7a3a', rough=.8)
        for j in range(5): q = b + (t - b) * (.35 + .16 * j); c = A(0, 6.3); u = np.array([math.cos(c), .25, math.sin(c)]); v = np.array([-u[2], 0, u[0]]); s = A(.05, .10); g.add([q, q + u * s + v * s * .42, q + u * s * 2, q + u * s - v * s * .42], [(0, 1, 2, 3)], col=teinte(['#5f8a34', '#7aa445', '#8fae52'][i % 3], .12), rough=.7, em=7)
    return g
def facade():
    """Arrière de la résidence, côté bois : enduit saumon, bandes claires, fenêtres à claustras."""
    g = Geo(); K_ = dict(col='#efbda4', rough=.92, em=PLATRE); g.box((0, 7.1, 0), (45.4, 14.3, .16), 0, **K_)
    for s in (1, -1): g.box((s * 22.62, 7.1, -1.7), (.16, 14.3, 3.5), 0, **K_)
    for y in (3.55, 7.05, 10.55, 14.2): g.box((0, y, .06), (45.6, .28, .3), 0, col='#ecd3bf', rough=.9)
    g.box((0, .35, .05), (45.5, .7, .2), 0, col='#8f4a3a', rough=.95, em=MOUSSE)
    for f in range(4):
        for i in range(14):
            x, y = -20.8 + i * 3.2, 1.95 + f * 3.5
            if i % 4 == 3: [g.box((x + (j - 1) * .62, y + (q - 1) * .55, .10), (.40, .36, .05), 0, col='#4a2a24', rough=.9) for j in range(3) for q in range(3)]; continue
            g.box((x, y, .09), (1.7, 1.35, .04), 0, col='#1d272c', rough=.2, metal=.1); g.box((x, y, .12), (.06, 1.35, .04), 0, col='#d8c9ba', rough=.6); g.box((x, y - .74, .16), (1.95, .10, .22), 0, col='#ecd3bf', rough=.9); g.box((x, y + .74, .20), (1.95, .09, .32), 0, col='#b5553f', rough=.85)
    return g
def chantier():
    """Bâtiment en construction au bout de l'avenue, sous son échafaudage de bois."""
    random.seed(2); g = Geo(); g.box((0, 3.6, -3), (13, .28, 6.4), .01, col='#b98f78', rough=.92, em=BETON); g.box((0, 7.1, -3), (13, .28, 6.4), .01, col='#b98f78', rough=.92, em=BETON)
    for i in range(5):
        for z in (.05, -6): g.box((-6.2 + i * 3.1, 3.7, z), (.34, 7.4, .34), .01, col='#c09a84', rough=.92, em=BETON); g.cyl((-6.2 + i * 3.1, 7.4, z), (-6.2 + i * 3.1, 8.3, z), .02, n=4, col='#6e4a36')
    g.box((0, 1.8, -5.9), (12.4, 3.5, .18), 0, col='#c98d74', rough=.92, em=BRIQUE); g.box((-4.6, 1.8, -.05), (2.8, 3.5, .18), 0, col='#d29a82', rough=.9, em=BRIQUE); g.box((4.65, 5.3, -.05), (2.8, 3.4, .18), 0, col='#d29a82', rough=.9, em=BRIQUE)
    P = dict(col='#b89a68', rough=.9, em=BOIS + 20)
    for z in (.7, 1.6):
        for i in range(11): x = -6.6 + i * 1.32; g.tube([(x + R(-.08, .08), -.1, z), (x + R(-.08, .08), 4.2, z), (x + R(-.12, .12), R(8.4, 9.6), z)], [.05, .045, .035], 5, **P)
        for y in (1.5, 3.0, 4.5, 6.0, 7.5): g.cyl((-6.9, y + R(-.08, .08), z + .05), (6.9, y + R(-.08, .08), z + .05), .036, n=5, **P)
    for y in (3.0, 6.0): [g.box((-5.4 + i * 2.7, y + .07, 1.15), (2.6, .05, .5 + .2 * (i % 2)), 0, m=None, col=teinte('#a98a5c', .12), rough=.9, em=BOIS) for i in range(5)]
    for i in range(5): g.cyl((-6.6 + i * 2.64, 0, 1.66), (-6.6 + (i + 1) * 2.64, 3.0 + 3 * (i % 2), 1.66), .032, n=5, **P)
    return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    L = {'ub_banc': (banc_haut, 14, .5, 0), 'ub_table': (table, 14, .6, 0), 'ub_livre': (livre, 0, 1, 0), 'ub_souche': (souche, 8, .4, 0), 'ub_buches': (buches, 12, .5, 0), 'ub_briques': (briques, 12, .6, 0), 'ub_litiere0': (lambda: litiere(0), 0, 1, 0), 'ub_litiere1': (lambda: litiere(1), 0, 1, 0), 'ub_herbes': (herbes, 0, 1, 0),
         **{f'ub_acacia{k}': (lambda k=k: acacia(k), 0, 1, 0) for k in range(4)}, 'ub_entree': (entree, 12, 1, 1.2), 'ub_murblanc': (mur_blanc, 12, 1, 0), 'ub_murvieux': (mur_vieux, 10, .8, .9), 'ub_retour': (retour, 10, .8, .9), 'ub_fourre0': (lambda: fourre(0), 0, 1, 0), 'ub_fourre1': (lambda: fourre(1), 0, 1, 0), 'ub_touffu0': (lambda: touffu(0), 0, 1, 0), 'ub_touffu1': (lambda: touffu(1), 0, 1, 0), 'ub_facade': (facade, 8, 1, 0), 'ub_chantier': (chantier, 10, 1.6, 2.4)}
    for k, (f, ao, d, c) in L.items():
        if SEUL and k not in SEUL: continue
        random.seed(len(k) * 7 + ord(k[-1])); g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d or 1, floor=.42, coupe=c)
    pk.save(SORTIE + '/bois')
