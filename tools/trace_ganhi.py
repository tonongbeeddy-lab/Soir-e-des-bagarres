"""Plan du centre de Cotonou : Ganhi, la cathédrale, Dantokpa, Saint-Michel, les deux ponts et Akpakpa (Overture Maps / OpenStreetMap), distances raccourcies -> js/ganhi_plan.js et js/ganhi_sol.js
Usage : python3 tools/trace_ganhi.py <dossier avec building.parquet, water.parquet> <dossiers des bibliothèques pyarrow et shapely...>"""
import sys, math, json, random, base64, collections
D, *LIBS = sys.argv[1:]; sys.path[:0] = LIBS
import pyarrow.parquet as pq, shapely, shapely.ops, numpy as np
E = .36; LON, LAT = 2.4375, 6.3588            # une longueur du jeu = 36 % de la vraie ; repère : carrefour de l'échangeur de Ganhi à (0, 50)
G = lambda lo, la: ((lo - LON) * 110490 * E, -(la - LAT) * 110600 * E); random.seed(11); rnd = random.random
# noeuds (x, z, genre, hauteur) : 0 croisement, 1 coude, 2 rond-point, 3 bout, 4 tablier
N = dict(MW=(-474, 312, 3), W4=(-385, 304, 0), M1=(-196, 288, 1), M0=(-112, 239, 0), C0=(65, 128, 0), JW=(-474, 247, 3), JP=(-385, 243, 0), W3=(-388, 97, 0), V1=(-78, 90, 0), R=(0, 50, 2), G1=(-20, 284, 1), MI=(-474, 22, 3),
         P2=(-237, -116, 0), S2=(-175, -165, 0), D2=(-98, -226, 0), S1=(-352, -286, 0), SW=(-474, -192, 3), TK=(-303, -337, 0), LG=(-388, -447, 2), LW=(-478, -458, 3), LO=(-440, -525, 3), S3=(-126, -103, 0), D3=(-50, -162, 0), D5=(10, -92, 1), F0=(-72, -36, 0),
         U1=(-21.8, 23.9, 4, 5.5), U2=(21.8, 76.1, 4, 5.5), K1=(60, 4, 1), K2=(116, -25, 4, 3.5), K3=(216, -58, 4, 3.5), K4=(272, -98, 1), K5=(306, -132, 0), RA=(362, -180, 2), RE=(478, -262, 3), L0=(366, -308, 0), LE=(371, -430, 2), LN=(371, -530, 0), LT=(371, -600, 3), NE=(478, -530, 3),
         BA=(204, -524, 0), Q1=(134, -520, 1), Q2=(68, -506, 4, 3.5), Q3=(-80, -478, 4, 3.5), Q4=(-142, -458, 1), T0=(-192, -424, 0), TN=(-206, -560, 3), D1=(-214, -394, 0), DB=(-165, -324, 0), TM=(-88, -374, 3), A1=(214, -430, 1), A2=(186, -288, 1), A3=(206, -214, 0))
BD, RU, VD, PT, TA = 1, 0, 2, 3, 4            # boulevard, rue, voies latérales sous l'échangeur, pont à deux chaussées, tablier de l'échangeur
L = [('MW', 'W4', BD), ('W4', 'M1', BD), ('M1', 'M0', BD), ('M0', 'C0', BD), ('W4', 'JP', RU), ('JP', 'W3', RU), ('JW', 'JP', RU), ('JP', 'M0', RU), ('W3', 'V1', BD), ('V1', 'R', BD), ('M0', 'G1', RU), ('G1', 'C0', RU), ('W3', 'MI', RU), ('W3', 'P2', RU), ('P2', 'S2', RU), ('S2', 'D2', RU), ('S1', 'P2', RU), ('P2', 'V1', RU),
     ('SW', 'S1', BD), ('S1', 'TK', BD), ('TK', 'D1', BD), ('D1', 'T0', BD), ('T0', 'Q4', BD), ('LG', 'TK', BD), ('TK', 'S2', BD), ('S2', 'S3', BD), ('S3', 'F0', BD), ('LW', 'LG', BD), ('LO', 'LG', RU), ('D1', 'DB', RU), ('DB', 'D2', RU), ('D2', 'D3', RU), ('D3', 'D5', RU), ('D5', 'F0', RU), ('S3', 'D3', RU), ('DB', 'TM', RU), ('T0', 'TN', RU),
     ('F0', 'R', VD), ('R', 'C0', VD), ('F0', 'U1', TA), ('U1', 'U2', TA), ('U2', 'C0', TA), ('R', 'K1', BD), ('K1', 'K2', PT), ('K2', 'K3', PT), ('K3', 'K4', PT), ('K4', 'K5', BD), ('K5', 'RA', BD), ('RA', 'RE', BD), ('RA', 'L0', BD), ('L0', 'LE', BD), ('LE', 'LN', BD), ('LN', 'LT', BD), ('LN', 'NE', BD), ('BA', 'LN', BD),
     ('Q4', 'Q3', PT), ('Q3', 'Q2', PT), ('Q2', 'Q1', PT), ('Q1', 'BA', BD), ('BA', 'A1', RU), ('A1', 'A2', RU), ('A2', 'A3', RU), ('A3', 'K5', RU), ('A3', 'L0', RU)]
DEMI = {BD: 9.85, RU: 5, VD: 11.6, PT: 10.6, TA: 5.4}
# rampes et tabliers : axe (x, z, hauteur), demi-largeur
v2 = lambda a, b, d: (a[0] + (b[0] - a[0]) * d / math.dist(a[:2], b[:2]), a[1] + (b[1] - a[1]) * d / math.dist(a[:2], b[:2]))
def lisse(P, n=9):                             # passe par les points en arrondissant les coudes (Catmull-Rom)
    o = []; Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(n): t = i / n; o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return o + [P[-1]]
def profil(axe, r0, r1, H):                    # hauteur le long de l'axe : rampe douce, plat, rampe douce
    s = [0]; [s.append(s[-1] + math.dist(a, b)) for a, b in zip(axe, axe[1:])]; T = s[-1]; f = lambda u: u * u * (3 - 2 * u) * .35 + u * .65; h = lambda q: H * f(max(0, min(1, q / r0))) * 1 if q < r0 else H * f(max(0, min(1, (T - q) / r1))) if q > T - r1 else H
    return [[round(x, 2), round(z, 2), round(h(q), 3)] for (x, z), q in zip(axe, s)]
def fin(axe, pas=4):
    l = shapely.LineString(axe); n = max(1, round(l.length / pas)); return [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]
R0 = N['R'][:2]; TAB = [dict(nom='echangeur', w=5.4, p=profil(fin([v2(R0, N['F0'], 92), v2(R0, N['C0'], 84)]), 57, 50, 5.5)),
    dict(nom='adenauer', w=10.6, p=profil(fin(lisse([N[k][:2] for k in ('K1', 'K2', 'K3', 'K4')])), 58, 62, 3.5)), dict(nom='king', w=10.6, p=profil(fin(lisse([N[k][:2] for k in ('Q4', 'Q3', 'Q2', 'Q1')])), 60, 62, 3.5))]
axe = lambda i: shapely.LineString([p[:2] for p in TAB[i]['p']])
# places réservées : monuments, marchés (polygones ou rectangles)
bo = shapely.box; TRI = shapely.Polygon([N['C0'][:2], N['M0'][:2], N['G1'][:2]])
def coin(p, q, r, dp, dr):                      # coin intérieur en q, entre les trottoirs des rues pq et qr
    u = np.array(p) - q; v = np.array(r) - q; u, v = u / np.hypot(*u), v / np.hypot(*v); s = abs(u[0] * v[1] - u[1] * v[0]); return [round(float(c), 2) for c in np.array(q) + (u * dr + v * dp) / s]
HALLE = [coin(N['G1'][:2], N['C0'][:2], N['M0'][:2], 8.6, 13.2), coin(N['C0'][:2], N['M0'][:2], N['G1'][:2], 13.2, 8.6), coin(N['M0'][:2], N['G1'][:2], N['C0'][:2], 8.6, 8.6)]   # terrain du marché de Ganhi
RES = dict(cathedrale=(76, 62, 118, 118), tokpa_nord=(-188, -575, -66, -482), tokpa_quai=(-150, -458, -40, -285), saint_michel=(-300, -430, -212, -350), tour=(-262, -300, -232, -270), poste=(98, 128, 140, 170), akpakpa=(384, -166, 470, -84), brasserie=(384, -300, 470, -236), depot=(-375, 108, -100, 176))
RES.pop('saint_michel'); RES.pop('tour')
TY = {'ma_imm0': (22, 16), 'ma_imm1': (18, 18), 'ma_imm2': (20, 17), 'ma_imm3': (26, 16), 'ma_villa0': (17, 17), 'im_arcades': (30, 18), 'im_balcons': (15, 16), 'im_boutiques': (16, 12.5), 'im_bureaux': (19, 16), 'im_villa': (13, 15.6), 'ga_arcade': (36, 15), 'ga_verre': (24, 20), 'ga_beige': (30, 18), 'ga_jaune': (18, 13)}
seg = [(N[a][:2], N[b][:2], DEMI[k], k, a, b) for a, b, k in L if k != TA]
def pres(x, z):
    m = (1e9,)
    for (ax, az), (bx, bz), w, k, a, b in seg:
        dx, dz = bx - ax, bz - az; l = math.hypot(dx, dz); t = min(1, max(0, ((x - ax) * dx + (z - az) * dz) / l / l)); px, pz = ax + dx * t, az + dz * t; d = math.hypot(x - px, z - pz) - w
        if d < m[0]: m = (d, px, pz, dx / l, dz / l, w, t, k, a, b)
    return m
def rect(x, z, r, w, d): c, s = math.cos(r), math.sin(r); return shapely.Polygon([(x + a * c + b * s, z - a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
RR = {'R': (14, 28), 'LG': (12.8, 28), 'RA': (0, 0), 'LE': (15, 30)}; OV = (12.5, 24)
ell = lambda c, a, b: shapely.affinity.scale(shapely.Point(c[0], c[1]).buffer(1, quad_segs=20), a, b)
import shapely.affinity
eau = shapely.union_all([shapely.transform(g, lambda c: np.stack(G(c[:, 0], c[:, 1]), 1)) for g in shapely.from_wkb(pq.read_table(D + '/water.parquet', columns=['geometry'])['geometry'].to_pylist())]).intersection(bo(-900, -1000, 1000, 900)).buffer(0); eau = shapely.union_all([p for p in shapely.get_parts(eau) if p.area > 2500]).difference(bo(-900, 330, -205, 500).union(bo(-900, 300, -300, 900)))
rues = shapely.union_all([shapely.LineString([a, b]).buffer(w + 4.6, cap_style='flat') for a, b, w, *_ in seg] + [shapely.Point(N[k][:2]).buffer(r[1] + 7) for k, r in RR.items() if r[1]] + [ell(N['RA'], OV[0] + 17, OV[1] + 17)] + [axe(i).buffer(15) for i in (1, 2)]); zones = shapely.union_all([bo(*r) for r in RES.values()] + [TRI.buffer(4), eau.buffer(9)])
if __name__ == '__main__':
    pris, BAT = [], []
    def pose(n, x, z, r, jeu=.8):
        w, d = TY[n]; q = rect(x, z, r, w + jeu, d + jeu)
        if q.intersects(rues) or q.intersects(zones) or any(q.intersects(p) for p in pris): return 0
        pris.append(q); BAT.append([n, round(x, 1), round(z, 1), round(r, 3), random.randrange(10)]); return 1
    t = pq.read_table(D + '/building.parquet', columns=['geometry']); g = shapely.from_wkb(np.array(t['geometry'].to_pylist(), dtype=object)); c = shapely.centroid(g); X, Z = G(shapely.get_x(c), shapely.get_y(c)); ok = (X > -466) & (X < 470) & (Z > -592) & (Z < 372); g, X, Z = g[ok], X[ok], Z[ok]; A = shapely.area(g) * 110490 * 110600; print('vrais bâtiments dans la zone :', len(g)); o = np.argsort(-A)
    # façades imposées par les photos : longue barre jaune à piliers rouges de Saint-Michel, immeubles de Ganhi
    def rang(a, b, cote, u0, u1, noms, recul=1.2):
        p, q = N[a][:2], N[b][:2]; l = math.dist(p, q); ux, uz = (q[0] - p[0]) / l, (q[1] - p[1]) / l; nx, nz = -uz * cote, ux * cote; r = math.atan2(-nx, -nz); w = next(s[2] for s in seg if {s[4], s[5]} == {a, b}); u = u0; i = 0
        while u < u1:
            n = noms[i % len(noms)]; W, dd = TY[n]; e = w + 4.6 + recul + dd / 2; pose(n, p[0] + ux * (u + W / 2) + nx * e, p[1] + uz * (u + W / 2) + nz * e, r, .1); u += W + (.2 if noms == [n] else 2); i += 1
    rang('TK', 'S2', 1, 24, 190, ['ga_arcade']); rang('S1', 'TK', -1, 24, 50, ['ga_arcade']); rang('TK', 'D1', 1, 24, 90, ['ga_jaune']); rang('M0', 'C0', -1, 22, 180, ['ga_beige', 'ga_verre', 'ma_imm0', 'ga_beige', 'im_bureaux', 'ga_verre']); rang('W4', 'M1', -1, 20, 180, ['ga_verre', 'im_bureaux', 'ma_imm1', 'ga_beige']); rang('G1', 'C0', 1, 18, 130, ['ma_imm2', 'ga_jaune', 'ga_verre', 'im_arcades', 'ga_beige']); rang('S2', 'S3', -1, 20, 130, ['ma_imm3', 'ga_beige']); rang('W3', 'V1', -1, 20, 290, ['im_bureaux', 'ga_jaune', 'ma_imm3', 'ga_verre', 'im_arcades', 'ma_imm0']); rang('K5', 'RA', -1, 16, 60, ['ga_jaune']); rang('RA', 'L0', -1, 40, 130, ['ga_jaune', 'im_arcades', 'ma_imm3']); rang('L0', 'LE', -1, 20, 100, ['ga_beige', 'im_arcades', 'ga_jaune'])
    for i in o:
        x, z = X[i], Z[i]; d, px, pz, dx, dz, w, u, k, *_ = pres(x, z)
        if d > 24 or A[i] < 60: continue
        s = 1 if (x - px) * -dz + (z - pz) * dx > 0 else -1; nx, nz = -dz * s, dx * s; r = math.atan2(-nx, -nz); gros = w > 7; est = x > 60
        for n in random.sample(['ma_imm0', 'ma_imm1', 'ma_imm2', 'ma_imm3', 'im_bureaux', 'im_arcades', 'im_balcons', 'im_boutiques', 'ga_jaune'] if gros and not est else ['im_arcades', 'im_balcons', 'im_boutiques', 'ga_jaune', 'ma_imm3', 'im_boutiques'] if gros else ['im_balcons', 'im_villa', 'im_boutiques', 'ga_jaune', 'im_arcades', 'im_boutiques'], 4) + ['im_balcons', 'im_boutiques', 'im_villa']:
            e = w + 5.4 + TY[n][1] / 2
            if pose(n, px + nx * e, pz + nz * e, r, .2): break
    for i in o:
        x, z = float(X[i]), float(Z[i]); d, *_ = pres(x, z)
        if d < 14 or A[i] < 50: continue
        q = np.asarray(shapely.minimum_rotated_rectangle(g[i]).exterior.coords); a = math.atan2(-(q[1][1] - q[0][1]), q[1][0] - q[0][0]); a = -(a % (math.pi / 2)); r = a + random.randrange(4) * math.pi / 2
        pose(random.choice(['ma_villa0', 'im_villa', 'im_villa', 'im_balcons', 'im_boutiques', 'ma_villa0'] if A[i] < 500 else ['ma_imm3', 'ma_imm1', 'im_balcons', 'im_arcades']), x, z, r, 1.4)
    print('marché', HALLE); print(len(BAT), collections.Counter(b[0] for b in BAT)); noms = sorted(TY); J = lambda o: json.dumps(o, separators=(',', ':'))
    # distance au rivage (positive sur l'eau), une valeur tous les 8 m
    PX, PZ, PAS, NX_, NZ_ = -760, -760, 8, 200, 180; gx, gz = np.meshgrid(PX + np.arange(NX_) * PAS, PZ + np.arange(NZ_) * PAS); pt = shapely.points(gx.ravel(), gz.ravel()); shapely.prepare(eau); b = eau.boundary; dist = shapely.distance(pt, b); ded = shapely.contains(eau, pt); mer = (gz.ravel() > 520) ; sd = np.where(ded, dist, -dist); sd = np.clip(np.round(sd * 1.5), -127, 127).astype(np.int8)
    open('js/ganhi_plan.js', 'w').write('// Écrit par tools/trace_ganhi.py à partir de la vraie ville. Plan © contributeurs OpenStreetMap (ODbL), via Overture Maps.\n// Noeuds : [x, z, genre, hauteur] ; rues : [a, b, genre] ; tabliers : axe [x, z, hauteur] et demi-largeur ; bâtiments : [modèle, x, z, cap, couleur] ; rivage : distance à l’eau tous les 8 m (x 1,5).\nexport const N = ' + J([list(v) for v in N.values()]) + ', NOM = ' + J({k: i for i, k in enumerate(N)}) + ',\n  L = ' + J([[list(N).index(a), list(N).index(b), k] for a, b, k in L]) + ',\n  TAB = ' + J(TAB) + ',\n  HALLE = ' + J(HALLE) + ',\n  RES = ' + J(RES) + ',\n  TY = ' + J(TY) + ', M = ' + J(noms) + ',\n  BAT = ' + J([[noms.index(b[0]), *b[1:]] for b in BAT]) + ',\n  RIVE = { x: %d, z: %d, pas: %d, w: %d, h: %d, d: "%s" };\n' % (PX, PZ, PAS, NX_, NZ_, base64.b64encode(sd.tobytes()).decode()))
    # ---- sols
    P2 = lambda q, r: q.buffer(r, quad_segs=4); rond = lambda x, z, r: shapely.Point(x, z).buffer(r, quad_segs=14)
    def chaine(ks, w): t = shapely.line_merge(shapely.union_all([shapely.LineString([N[a][:2], N[b][:2]]) for a, b, q in L if q in ks])); return t.buffer(w, cap_style='flat', join_style='round', quad_segs=8)
    ponts = shapely.union_all([axe(i).buffer(10.9, cap_style='flat') for i in (1, 2)])
    grand = shapely.union_all([rond(*N[k][:2], r[1]) for k, r in RR.items() if r[1]] + [ell(N['RA'], OV[0] + 12, OV[1] + 12)]); ilots = shapely.union_all([rond(*N[k][:2], r[0]) for k, r in RR.items() if r[1]] + [ell(N['RA'], *OV)])
    chaussee = shapely.union_all([chaine((BD,), 9.6), chaine((RU,), 5), chaine((VD,), 11.4), grand]); chaussee = chaussee.buffer(7, quad_segs=5).buffer(-7, quad_segs=5).difference(ponts).simplify(.04).difference(ilots)
    crois = [k for k, v in N.items() if v[2] == 0]; bouts_ = [k for k, v in N.items() if v[2] == 3]
    plein = chaine((BD,), 1.35).difference(shapely.union_all([rond(*N[k][:2], 17) for k in crois] + [grand.buffer(5)] + [rond(*N[k][:2], 14) for k in bouts_] + [ponts.buffer(3)])); plein = P2(P2(plein, -.6), .6).simplify(.04)
    trott = chaussee.union(ilots).buffer(3.6, quad_segs=3).difference(chaussee.union(ilots)).difference(shapely.union_all([rond(*N[k][:2], 13) for k in bouts_])).difference(ponts).simplify(.04)
    lib = chaussee.union(trott).union(ilots).union(ponts); terre = eau.buffer(6)
    pave = shapely.union_all([TRI, bo(*RES['cathedrale']), bo(-150, -458, -62, -300), bo(-188, -560, -78, -484), bo(384, -166, 470, -84), bo(98, 128, 140, 170), bo(-375, 108, -330, 176)]).difference(lib).difference(terre).simplify(.05)
    pel = shapely.union_all([P2(bo(80, 104, 90, 116), 1), P2(bo(104, 104, 116, 116), 1)]); pelouse = ilots.difference(ell(N['RA'], *OV)).difference(rond(*R0, 14)).buffer(-.4); pelouse = shapely.union_all([rond(*N['LG'][:2], 12.4).difference(rond(*N['LG'][:2], 6)), rond(*N['LE'][:2], 14.6).difference(rond(*N['LE'][:2], 7))]); clair = ilots.difference(pelouse)
    from trace_outils import tri, anneaux
    SOL = dict(route=tri(chaussee), trottoir=tri(trott), pave=tri(pave), pelouse=tri(pelouse), plein=tri(plein), place=tri(clair)); BORD = dict(route=anneaux(chaussee.simplify(.08)), plein=anneaux(plein))
    corps = chaussee.union(ilots).buffer(2.1, quad_segs=3); MARCHE = []; ote = shapely.union_all([rond(*N[k][:2], 16) for k in bouts_] + [ponts.buffer(5)])
    for q in shapely.get_parts(shapely.line_merge(corps.boundary.difference(ote))):
        n = max(1, round(q.length / 90))
        for i in range(n): m = [round(v) for p in np.asarray(shapely.LineString(shapely.get_coordinates(shapely.ops.substring(q, i / n, (i + 1) / n, normalized=True))).simplify(.3).segmentize(18).coords) for v in p]; len(m) >= 4 and MARCHE.append(m)
    print('trottoirs à passants', len(MARCHE))
    open('js/ganhi_sol.js', 'w').write('// Écrit par tools/trace_ganhi.py. Plan © contributeurs OpenStreetMap (ODbL), via Overture Maps. Sols [sommets, triangles] et bordures en vingtièmes de mètre, chemins des passants en mètres.\nexport const SOL = ' + J(SOL) + ',\n  BORD = ' + J(BORD) + ',\n  MARCHE = ' + J(MARCHE) + ';\n')
    from PIL import Image, ImageDraw
    k = 1.8; im = Image.new('RGB', (int(1000 * k), int(1000 * k)), '#d9c7a0'); d = ImageDraw.Draw(im); q = lambda P: [((x + 500) * k, (z + 620) * k) for x, z in P]
    for p in shapely.get_parts(eau): d.polygon(q(p.exterior.coords), fill='#7db6d8')
    for v, c in ((SOL['pave'], '#c9a58a'), (SOL['pelouse'], '#7fa65a'), (SOL['route'], '#777'), (SOL['trottoir'], '#e6dccb'), (SOL['plein'], '#4f8a3a'), (SOL['place'], '#eee')):
        for i in range(0, len(v[1]), 3): d.polygon(q([(v[0][j * 2] / 20, v[0][j * 2 + 1] / 20) for j in v[1][i:i + 3]]), fill=c)
    for m in MARCHE: d.line(q(list(zip(m[::2], m[1::2]))), fill='#00f')
    for t in TAB: d.polygon(q(shapely.LineString([p[:2] for p in t['p']]).buffer(t['w'], cap_style='flat').exterior.coords), outline='#7a1fd0', width=2)
    for n, r in RES.items(): d.polygon(q(bo(*r).exterior.coords), outline='#c00'); d.text(q([r[:2]])[0], n, fill='#c00')
    for p, b in zip(pris, BAT): d.polygon(q(p.exterior.coords), fill={'g': '#c78a1f', 'm': '#a5623a'}.get(b[0][0], '#5a7a9a'))
    for n, v in N.items(): d.text(q([v[:2]])[0], n, fill='#f0f')
    im.save('/tmp/plan2.png')
