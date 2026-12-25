"""Plan du quartier de la Marina : la vraie ville (Overture Maps / OpenStreetMap), distances raccourcies, bâtiments éclaircis -> js/marina_plan.js
Usage : python3 tools/trace_marina.py <dossier avec building.parquet> <dossier des bibliothèques pyarrow et shapely...>"""
import sys, math, json, random
D, *LIBS = sys.argv[1:]; sys.path[:0] = LIBS
import pyarrow.parquet as pq, shapely, shapely.ops, numpy as np
E = .44                                        # une longueur du jeu = 44 % de la vraie, les bâtiments gardent leur taille
LON, LAT = 2.40754, 6.35001                    # milieu de l'esplanade, sur le boulevard de la Marina
G = lambda lo, la: ((lo - LON) * 110490 * E, -(la - LAT) * 110600 * E)
random.seed(7); rnd = random.random
# ---- rues : noeuds (x, z, genre) genre 0 croisement, 1 coude, 2 rond-point, 3 bout
N = dict(R1=(-973, -8, 2), M1=(-770, -67, 1), M2=(-664, -69, 0), M3=(-590, -58, 1), M4=(-458, -2, 1), M5=(-400, 0, 0), M6=(-310, 0, 0), M8=(132, 0, 0), ME=(336, -4, 3),
         R2=(-1035, -150, 2), J1=(-985, -188, 1), JA=(-870, -186, 0), J2=(-664, -182, 0), J3=(-499, -178, 0), J4=(-292, -173, 0), R3=(-135, -170, 2), J5=(222, -150, 0), JE=(336, -143, 3), C2=(-310, -72, 1),
         W0=(-1096, 24, 3), A0=(-1096, -150, 3), D1=(-330, -285, 3), NA=(-870, -252, 1), NB=(-664, -252, 0), NC=(-499, -252, 1), P1=(-400, 138, 3))
BD, RU = 1, 0                                  # boulevard à terre-plein, rue
L = [('R1', 'M1', BD), ('M1', 'M2', BD), ('M2', 'M3', BD), ('M3', 'M4', BD), ('M4', 'M5', BD), ('M5', 'M6', BD), ('M6', 'M8', BD), ('M8', 'ME', BD), ('R1', 'R2', BD), ('R2', 'J1', BD), ('J1', 'JA', BD), ('JA', 'J2', BD), ('J2', 'J3', BD), ('J3', 'J4', BD), ('J4', 'R3', BD), ('R3', 'J5', BD), ('J5', 'JE', BD),
     ('J2', 'M2', RU), ('J4', 'C2', RU), ('C2', 'M6', RU), ('J5', 'M8', RU), ('R1', 'W0', RU), ('R2', 'A0', RU), ('R3', 'D1', RU), ('JA', 'NA', RU), ('NA', 'NB', RU), ('NB', 'NC', RU), ('NC', 'J3', RU), ('J2', 'NB', RU), ('M5', 'P1', RU)]
DEMI = {BD: 9.85, RU: 5}
# ---- places réservées (x0, z0, x1, z1) : monuments, hôtels, jardins
RES = dict(esplanade=(-66, 10, 66, 150), congres=(-214, 12, -86, 150), orisha=(-346, 14, -254, 110), diplomate=(-253, 12, -214, 64), sofitel=(-740, -60, -596, 100), presidence=(4, -146, 170, -12), justice=(-82, -160, -26, -112), souvenir=(-168, -205, -102, -135), mae=(-88, -224, -32, -174), tours=(-324, -238, -276, -182), finances=(-368, -164, -322, -128), plan=(-424, -164, -378, -128),
           commerce=(-634, -170, -580, -132), chine=(-512, -72, -450, -14), erevan=(-1010, 22, -922, 96), tele=(-246, -162, -204, -126), chu=(118, -204, 166, -166), aeroport=(-1190, -215, -1062, -85), telecom=(-444, 12, -414, 46), promenade=(-22, -300, 22, -174))
TY = {'ma_imm0': (22, 16), 'ma_imm1': (18, 18), 'ma_imm2': (20, 17), 'ma_imm3': (26, 16), 'ma_villa0': (17, 17), 'ma_villa1': (17, 17), 'im_arcades': (30, 18), 'im_balcons': (15, 16), 'im_boutiques': (16, 12.5), 'im_bureaux': (19, 16), 'im_villa': (13, 15.6)}
seg = [(N[a][:2], N[b][:2], DEMI[k]) for a, b, k in L]
def pres(x, z):
    m = (1e9,)
    for (ax, az), (bx, bz), w in seg:
        dx, dz = bx - ax, bz - az; l = math.hypot(dx, dz); t = min(1, max(0, ((x - ax) * dx + (z - az) * dz) / l / l)); px, pz = ax + dx * t, az + dz * t; d = math.hypot(x - px, z - pz) - w
        if d < m[0]: m = (d, px, pz, dx / l, dz / l, w, t)
    return m
def rect(x, z, r, w, d): c, s = math.cos(r), math.sin(r); return shapely.Polygon([(x + a * c + b * s, z - a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
rues = shapely.union_all([shapely.LineString([a, b]).buffer(w + 4.6, cap_style='flat') for a, b, w in seg] + [shapely.Point(N[k][:2]).buffer(35) for k in ('R1', 'R2', 'R3')]); zones = shapely.union_all([shapely.box(*r) for r in RES.values()])
pris, BAT = [], []
def pose(n, x, z, r, jeu=.8):
    w, d = TY[n]; q = rect(x, z, r, w + jeu, d + jeu)
    if q.intersects(rues) or q.intersects(zones) or any(q.intersects(p) for p in pris): return 0
    pris.append(q); BAT.append([n, round(x, 1), round(z, 1), round(r, 3), random.randrange(10)]); return 1
t = pq.read_table(D + '/building.parquet', columns=['geometry']); g = shapely.from_wkb(np.array(t['geometry'].to_pylist(), dtype=object)); c = shapely.centroid(g); X, Z = G(shapely.get_x(c), shapely.get_y(c)); ok = (X > -1090) & (X < 325) & (Z > -318) & (Z < 112); g, X, Z = g[ok], X[ok], Z[ok]; A = shapely.area(g) * 110490 * 110600; print('vrais bâtiments dans la zone :', len(g))
o = np.argsort(-A)
# premier rang : aligné sur le trottoir
for i in o:
    x, z = X[i], Z[i]; d, px, pz, dx, dz, w, u = pres(x, z)
    if d > 26 or A[i] < 60: continue
    s = 1 if (x - px) * -dz + (z - pz) * dx > 0 else -1; nx, nz = -dz * s, dx * s; r = math.atan2(-nx, -nz); gros = w > 7
    for n in random.sample(['ma_imm0', 'ma_imm1', 'ma_imm2', 'ma_imm3', 'ma_imm2', 'im_bureaux', 'im_arcades', 'im_balcons', 'im_boutiques'] if gros else ['im_balcons', 'im_villa', 'im_boutiques', 'ma_villa0', 'ma_villa1', 'ma_imm3', 'ma_villa0'], 3) + (['im_balcons', 'im_boutiques'] if gros else ['ma_villa1', 'im_villa']):
        e = w + 5.4 + TY[n][1] / 2
        if pose(n, px + nx * e, pz + nz * e, r, .2 if n.startswith('im') else .8): break
# derrière : maisons, à leur place, tournées comme en vrai
for i in o:
    x, z = float(X[i]), float(Z[i]); d, *_ = pres(x, z)
    if d < 14 or A[i] < 50: continue
    q = np.asarray(shapely.minimum_rotated_rectangle(g[i]).exterior.coords); a = math.atan2(-(q[1][1] - q[0][1]), q[1][0] - q[0][0]); a = -(a % (math.pi / 2)); r = a + random.randrange(4) * math.pi / 2
    pose(random.choice(['ma_villa0', 'ma_villa1', 'im_villa', 'ma_villa0', 'ma_villa1', 'im_balcons'] if A[i] < 500 else ['ma_imm3', 'ma_imm1', 'im_balcons', 'ma_villa1']), x, z, r, 1.6)
import collections; print(len(BAT), collections.Counter(b[0] for b in BAT)); noms = sorted(TY)
open('js/marina_plan.js', 'w').write('// Écrit par tools/trace_marina.py à partir de la vraie ville. Plan © contributeurs OpenStreetMap (ODbL), via Overture Maps.\n// Noeuds : [x, z, genre] (0 croisement, 1 coude, 2 rond-point, 3 bout) ; rues : [a, b, boulevard] ; bâtiments : [modèle, x, z, cap, couleur].\nexport const N = ' + json.dumps(list(N.values()), separators=(',', ':')) + ', NOM = ' + json.dumps({k: i for i, k in enumerate(N)}, separators=(',', ':')) + ',\n  L = ' + json.dumps([[list(N).index(a), list(N).index(b), k] for a, b, k in L], separators=(',', ':')) + ',\n  RES = ' + json.dumps(RES, separators=(',', ':')) + ',\n  TY = ' + json.dumps(TY, separators=(',', ':')) + ', M = ' + json.dumps(noms, separators=(',', ':')) + ',\n  BAT = ' + json.dumps([[noms.index(b[0]), *b[1:]] for b in BAT], separators=(',', ':')) + ';\n')
# ---- surfaces au sol : chaussées, trottoirs, terre-pleins, places et pelouses, découpées en triangles
P2 = lambda q, r: q.buffer(r, quad_segs=4)
bo = shapely.box; rond = lambda x, z, r: shapely.Point(x, z).buffer(r, quad_segs=14)
def chaine(k, w):                              # grands axes dessinés d'un seul trait pour que les coudes soient nets
    t = shapely.line_merge(shapely.union_all([shapely.LineString([N[a][:2], N[b][:2]]) for a, b, q in L if q == k])); return t.buffer(w, cap_style='flat', join_style='round', quad_segs=8)
RR = ('R1', 'R2', 'R3'); chaussee = shapely.union_all([chaine(BD, 9.6), chaine(RU, 5)] + [rond(*N[k][:2], 28) for k in RR]); chaussee = chaussee.buffer(7, quad_segs=5).buffer(-7, quad_segs=5).simplify(.04)
ilots = shapely.union_all([rond(*N[k][:2], 12.8) for k in RR]); chaussee = chaussee.difference(ilots)
crois = [k for k, v in N.items() if v[2] == 0]; plein = chaine(BD, 1.35).difference(shapely.union_all([rond(*N[k][:2], 17) for k in crois] + [rond(*N[k][:2], 33) for k in RR] + [rond(N[k][0], N[k][1], 14) for k in ('ME', 'JE')])); plein = P2(P2(plein, -.6), .6).simplify(.04)
bouts = shapely.union_all([rond(*N[k][:2], 13) for k, v in N.items() if v[2] == 3]); trott = chaussee.union(ilots).buffer(3.6, quad_segs=3).difference(chaussee.union(ilots)).difference(bouts).simplify(.04)
r_ = lambda a, b, c, d, r=3: P2(bo(a + r, b + r, c - r, d - r), r)
DRIVE = shapely.union_all([bo(14, -34, 128, -25), bo(14, -60, 21, -25), bo(121, -60, 128, -25), bo(64, -34, 76, -13), rond(71, -33, 13)])   # allée rose de la Présidence, avec son demi-rond
pel = dict(esplanade=[r_(-54, 60, -22, 78), r_(22, 60, 54, 78), r_(-54, 96, -18, 140), r_(18, 96, 54, 140)], congres=[r_(-186, 20, -160, 36, 4), r_(-140, 20, -114, 36, 4)], promenade=[r_(-19, -300, -4, -182, 2), r_(4, -300, 19, -182, 2)], presidence=[shapely.Polygon([(9, -18), (127, -18), (167, -88), (167, -136), (9, -136)]).difference(bo(14, -84, 128, -55)).difference(DRIVE)], orisha=[r_(-340, 17, -316, 30), r_(-284, 17, -260, 30)], aeroport=[r_(-1094, -204, -1072, -172, 2), r_(-1094, -128, -1072, -98, 2)])
pave = shapely.union_all([bo(-58, 13, 58, 148), bo(-214, 13, -86, 70), bo(-22, -300, 22, -176), bo(14, -84, 128, -55), DRIVE, bo(-344, 13, -256, 46), bo(-252, 13, -214, 42), bo(-1100, -208, -1064, -92), bo(-1006, 23, -926, 40), bo(-86, -156, -22, -118), bo(-88, -206, -32, -178), bo(-324, -192, -276, -184), bo(-368, -164, -322, -150), bo(-424, -166, -378, -152), bo(-634, -170, -580, -156), bo(118, -180, 166, -166), bo(-246, -160, -204, -136), bo(-444, 12, -414, 34), bo(-677, -60, -657, -11), bo(-702, -36, -628, -11)])
lib = chaussee.union(trott).union(ilots); pelouse = shapely.union_all([q for l in pel.values() for q in l]).difference(lib); pave = pave.difference(lib).difference(pelouse).simplify(.05); pelouse = pelouse.simplify(.05)
def tri(g):
    V, I, m = [], [], {}
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        c = list(t.exterior.coords)[:3]; s = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]); c = c[::-1] if s > 0 else c; q = []
        for x, z in c:
            k = (round(x * 20), round(z * 20))
            if k not in m: m[k] = len(V) // 2; V.extend(k)
            q.append(m[k])
        if len(set(q)) == 3: I.extend(q)
    print('triangles', len(I) // 3); return [V, I]
anneaux = lambda g: [[round(v * 20) for p in r.coords for v in p] for q in shapely.get_parts(g) for r in [q.exterior, *q.interiors]]
SOL = dict(route=tri(chaussee), trottoir=tri(trott), pave=tri(pave), pelouse=tri(pelouse), plein=tri(plein.union(ilots)))
BORD = dict(route=anneaux(chaussee.simplify(.08)), plein=anneaux(plein)); passe = chaussee.union(ilots).buffer(2.1, quad_segs=3).difference(shapely.union_all([rond(*N[k][:2], 16) for k, v in N.items() if v[2] == 3])); MARCHE = []
for q in shapely.get_parts(shapely.line_merge(chaussee.union(ilots).buffer(2.1, quad_segs=3).boundary.difference(shapely.union_all([rond(*N[k][:2], 16) for k, v in N.items() if v[2] == 3])))):
    n = max(1, round(q.length / 90))
    for i in range(n): c = shapely.get_coordinates(shapely.ops.substring(q, i / n, (i + 1) / n, normalized=True) if hasattr(shapely, 'ops') else q); MARCHE.append([round(v) for p in np.asarray(shapely.LineString(c).simplify(.3).segmentize(18).coords) for v in p])
MARCHE = [m for m in MARCHE if len(m) >= 4]; print('trottoirs à passants', len(MARCHE))
J = lambda o: json.dumps(o, separators=(',', ':'))
open('js/marina_sol.js', 'w').write('// Écrit par tools/trace_marina.py. Plan © contributeurs OpenStreetMap (ODbL), via Overture Maps. Sols [sommets, triangles] et bordures en vingtièmes de mètre, chemins des passants en mètres.\nexport const SOL = ' + J(SOL) + ',\n  BORD = ' + J(BORD) + ',\n  MARCHE = ' + J(MARCHE) + ';\n')
if '--image' in sys.argv or 1:
    try:
        from PIL import Image, ImageDraw
        k = 1.5; im = Image.new('RGB', (int(1560 * k), int(520 * k)), '#d9c7a0'); d = ImageDraw.Draw(im); q = lambda P: [((x + 1200) * k, (z + 330) * k) for x, z in P]
        for v, c in ((SOL['pave'], '#c9a58a'), (SOL['pelouse'], '#7fa65a'), (SOL['route'], '#777'), (SOL['trottoir'], '#e6dccb'), (SOL['plein'], '#4f8a3a')):
            for i in range(0, len(v[1]), 3): d.polygon(q([(v[0][j * 2] / 20, v[0][j * 2 + 1] / 20) for j in v[1][i:i + 3]]), fill=c)
        for m in MARCHE: d.line(q(list(zip(m[::2], m[1::2]))), fill='#00f')
        for n, r in RES.items(): d.polygon(q(shapely.box(*r).exterior.coords), outline='#c00'); d.text(q([r[:2]])[0], n, fill='#c00')
        for p, b in zip(pris, BAT): d.polygon(q(p.exterior.coords), fill='#a5623a' if b[0][:2] == 'ma' else '#5a7a9a')
        im.save('/tmp/plan.png')
    except ImportError: pass
