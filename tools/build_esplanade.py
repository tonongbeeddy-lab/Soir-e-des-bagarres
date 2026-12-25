"""Esplanade des Amazones d'après les photos : statue de l'Amazone (pose, coupe-coupe, fusil, rocher), gradins, jardinières, projecteurs, auvents.
Unités en mètres, statue tournée vers +z. Usage : python tools/build_esplanade.py <sortie> [noms...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE, SEUL = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], SORTIE]
from gbt import *
pi = math.pi; ICI = os.path.dirname(os.path.abspath(__file__))
BRZ = dict(col='#c4ad83', rough=.38, metal=.50); BRZ2 = dict(col='#ae966c', rough=.48, metal=.45); ROC = dict(col='#a5977f', rough=.80, metal=.15); PIERRE = dict(col='#bdb2a0', rough=.86); PIERRE2 = dict(col='#a89c8a', rough=.88)
def corps(ps_=None):
    """Corps du jeu (F5) mis en pose, unités en décimètres."""
    D = np.load(ICI + '/.statue.npz'); W, F, PAR, B = [D[k] for k in ('W', 'F', 'PAR', 'B')]; Z = np.load(ICI + '/tetes.npz'); V = Z['F5'][:13380].astype(float) / 32767 * 16; gy = float(Z['GY'][2])
    E = json.load(open(ICI + '/../assets/tetes.json'))['bodies']['F5']; J = np.array(E['joints']) * 10 + [0, gy, 0]; C = np.array(E['canon']); ix = {str(b): i for i, b in enumerate(B)}; r = math.radians
    ps = {'hips': (0, 6, -2), 'spine': (-2, -4, 2), 'chest': (-5, -4, 3), 'neck': (2, 10, -2), 'head': (4, 14, -2), 'clavR': (0, 0, -2), 'uarmR': (14, 0, -17), 'farmR': (-34, 10, 0), 'handR': (20, 0, 0), 'uarmL': (0, 0, 27), 'farmL': (-62, 15, 0), 'handL': (-20, 10, 0),
          'thighR': (5, 4, -7), 'shinR': (3, 0, 0), 'footR': (-7, 0, 4), 'thighL': (-56, 20, 15), 'shinL': (60, 0, 0), 'footL': (-6, 0, -10), 'fing1R': (0, 0, 80), 'fing2R': (0, 0, 108), 'thumbR': (34, -50, 0), 'fing1L': (0, 0, -80), 'fing2L': (0, 0, -108), 'thumbL': (34, 50, 0)}
    ps.update(ps_ or {}); M = []
    for i, b in enumerate(B):
        a = [r(x) for x in ps.get(str(b), (0, 0, 0))]; R = rx(a[0]) @ ry(a[1]) @ rz(a[2]); p = PAR[i]; loc = J[i] if p < 0 else C[p] @ (J[i] - J[p]); M.append((R, loc) if p < 0 else (M[p][0] @ R, M[p][0] @ loc + M[p][1]))
    P = np.zeros_like(V)
    for i in range(len(B)): P += W[:, [i]] * ((V - J[i]) @ (M[i][0] @ C[i]).T + M[i][1])
    return V, P, F, W, ix, M, J
def normales(P, F):
    N = np.zeros_like(P); T3 = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); fn = np.cross(P[T3[:, 1]] - P[T3[:, 0]], P[T3[:, 2]] - P[T3[:, 0]]); [np.add.at(N, T3[:, k], fn) for k in range(3)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
def objet(P, F): me = bpy.data.meshes.new('a'); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); o = bpy.data.objects.new('a', me); bpy.context.scene.collection.objects.link(o); return o
def fini(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return np.array([v.co[:] for v in e.vertices]), [tuple(p.vertices) for p in e.polygons]
def peau(g, vox, liss=2, fac=.4):
    o = objet(np.concatenate(g.V), g.F); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = o.modifiers.new('s', 'SMOOTH'); m.factor = fac; m.iterations = liss; r = fini(o); bpy.data.objects.remove(o); return r
def reduit(P, F, n):
    o = objet(P, F); m = o.modifiers.new('t', 'TRIANGULATE'); m = o.modifiers.new('d', 'DECIMATE'); t = sum(len(f) - 2 for f in F); m.ratio = min(1, n / t); r = fini(o); bpy.data.objects.remove(o); return r
def bruit(P, f, s=3):
    r2 = np.random.default_rng(s); q = np.zeros(len(P))
    for k in range(7): d = r2.normal(size=3); d /= np.linalg.norm(d); q += np.sin(P @ d * f * r2.uniform(.6, 1.7) + r2.uniform(0, 6))
    return q / 7
def statue():
    V, P, F, W, ix, M, J = corps(); N = normales(P, F); w = lambda *n: W[:, [ix[k] for k in n]].sum(1); a = lambda b: M[ix[b]][1].copy(); h = V[:, 1]; kn = J[ix['shinL']][1]
    bv = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F])
    def touche(c, d, l=5):   # surface du corps vue de l'extérieur, dans la direction d
        r_ = bv.ray_cast(Vector(c + d * l), Vector(-d), l); return np.array(r_[0]) if r_[0] else None
    # ---- tunique et culotte bouffante : volumes autour du corps, fondus en une seule étoffe
    adj = [[] for _ in range(len(P))]
    for f in F:
        for k in range(4): adj[f[k]].append(f[(k + 1) % 4]); adj[f[(k + 1) % 4]].append(f[k])
    tors = np.clip(w('chest', 'spine', 'hips', 'clavL', 'clavR') * 1.3 - .1, 0, 1) * (h < 5.55); Q = P.copy(); idx = np.where(tors > .05)[0]
    for _ in range(26):
        A = Q.copy()
        for i in idx: A[i] = Q[i] + (np.mean(Q[adj[i]], 0) - Q[i]) * .55 * tors[i]
        Q = A
    Q += N * (tors * .20)[:, None]; g = Geo(); keep = [f for f in F if tors[f].min() > .4]; u_ = sorted({i for f in keep for i in f}); re = {v: i for i, v in enumerate(u_)}; g.add(Q[u_], [tuple(re[i] for i in f) for f in keep])
    def manchon(c0, c1, R0, prof, n=40, m=22, av=None):
        t = c1 - c0; L = np.linalg.norm(t); t /= L; x = np.cross(t, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(t, x); O = []
        for j in range(m + 1):
            s = j / m
            for i in range(n):
                q = i / n * 2 * pi; d = x * math.cos(q) + y * math.sin(q); c = c0 + t * L * s; p = touche(c, d, 2.6); r_ = np.linalg.norm(p - c) if p is not None else R0; O.append(c + d * (min(r_, 1.75) + prof(s, q)))
        g.add(O, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(m) for i in range(n)] + [tuple(range(n)), tuple(range(m * n, m * n + n))[::-1]])
    for s in 'LR':
        c0, c1 = a('thigh' + s), a('shin' + s); d = c1 - c0; bas = c1 + (a('foot' + s) - c1) * .10; ph = 1 if s == 'L' else 2.4
        manchon(c0 - d * .05, c1 + d * .02, 1.0, lambda u, q: .16 + .52 * math.sin(min(1, u * 1.06) * pi) ** .7 * (.75 + .25 * math.sin(q * 3 + ph)) + .20 * u)
        c = c1 + (a('foot' + s) - c1) * .02; manchon(c1 - d * .10, bas, .6, lambda u, q: .30 - .16 * u, m=10)
        t = (a('foot' + s) - c1); t /= np.linalg.norm(t); x = np.cross(t, [1., 0, .2]); x /= np.linalg.norm(x); y = np.cross(t, x)
        for dy, rr in ((0, .13), (.17, .12)): g.tube([bas + t * dy + (x * math.cos(q) + y * math.sin(q)) * (np.linalg.norm((lambda p: p if p is not None else bas + t * dy + x * .6)(touche(bas + t * dy, x * math.cos(q) + y * math.sin(q), 2)) - bas - t * dy) + .06) for q in np.linspace(0, 2 * pi, 30)[:-1]], rr, 7, closed=True)
    Rh, ph = M[ix['hips']]; rh = lambda x, y, z: Rh @ np.array([x, y, z], float) + ph
    # pans de la jupe-culotte sur les hanches
    n, m = 72, 14; O = []; prec = np.zeros(n)
    for j in range(m + 1):
        s = j / m; an = []
        for i in range(n):
            q = i / n * 2 * pi; de = max(0, -math.sin(q)) ** .7; c = rh(0, 1.25 - (2.0 + 1.5 * de) * s, .1); d = Rh @ np.array([math.cos(q), 0, math.sin(q)]); p = touche(c, d, 3); an.append((c, d, min(1.95, np.linalg.norm(p - c)) if p is not None else 1.5, de))
        rr = np.array([z[2] for z in an])
        for _ in range(9): rr = np.maximum(rr, (np.roll(rr, 4) + np.roll(rr, -4)) / 2)
        rr = np.maximum(rr, prec * .985); prec = rr
        for i in range(n): c, d, _, de = an[i]; O.append(c + d * (rr[i] + .16 + .14 * s + (.05 + .09 * de * s) * math.sin(i / n * 2 * pi * 13)))
    g.add(O, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(m) for i in range(n)] + [tuple(range(n)), tuple(range(m * n, m * n + n))[::-1]])
    # manche courte drapée sur l'épaule droite
    e, f_ = a('uarmR'), a('farmR'); d = f_ - e; ax = d / np.linalg.norm(d); x = np.cross(ax, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(ax, x); O = []; n, m = 28, 8
    for j in range(m + 1):
        s = -.16 + .62 * j / m; c = e + d * s
        for i in range(n): q = i / n * 2 * pi; k = x * math.cos(q) + y * math.sin(q); p = touche(c, k, 2.0); O.append(c + k * ((min(.95, np.linalg.norm(p - c)) if p is not None else .75) + .13 + .16 * max(0, s)))
    g.add(O, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1] for j in range(m) for i in range(n)] + [tuple(range(n)), tuple(range(m * n, m * n + n))[::-1]])
    PP, FF = peau(g, .075, 5, .5)
    # plis de l'étoffe : horizontaux en haut, en éventail sur les cuisses, froncés au genou
    me = objet(PP, FF); Nn = np.array([v.normal[:] for v in me.data.vertices]); bpy.data.objects.remove(me); aL, aR, bL, bR = a('thighL'), a('thighR'), a('shinL'), a('shinR'); dep = np.zeros(len(PP))
    for A_, B_, sg in ((aL, bL, 1), (aR, bR, -1)):
        t = B_ - A_; L = np.linalg.norm(t); t /= L; u = (PP - A_) @ t / L; c = PP - A_ - np.outer((PP - A_) @ t, t); r_ = np.linalg.norm(c, axis=1); x = np.cross(t, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(t, x); q = np.arctan2(c @ y, c @ x); k = np.clip((u + .05) / .2, 0, 1) * np.clip((1.15 - u) / .1, 0, 1) * (r_ < 2.4) * (np.sign(PP[:, 0] * sg) >= 0)
        cr_ = lambda v, e: 1 - (np.sin(v) ** 2 + .03) ** e; pli = cr_(q * 4 + u * 5.5 * sg + 1.2 * np.sin(u * 4 + q * 2), .34); pl2 = cr_(q * 11 + u * 2, .4); dep += k * (.24 * pli * np.clip(1.25 - u, 0, 1) + .10 * pl2 * np.clip(u * 1.8 - .7, 0, 1))
    Ch = M[ix['chest']]; loc = (PP - Ch[1]) @ Ch[0]; hau = np.clip((PP[:, 1] - rh(0, 1.2, 0)[1]) / .5, 0, 1); dia = loc[:, 1] * 5.2 + loc[:, 0] * 3.4 * np.where(loc[:, 2] > 0, 1, -1); dep += hau * .11 * (1 - (np.sin(dia + .7 * np.sin(loc[:, 0] * 2.1)) ** 2 + .04) ** .34)
    PP = PP + Nn * (dep + .03 * bruit(PP, 5))[:, None]; o_ = objet(PP, FF); m_ = o_.modifiers.new('s', 'SMOOTH'); m_.factor = .5; m_.iterations = 2; PP, FF = fini(o_); bpy.data.objects.remove(o_); PP, FF = reduit(PP, FF, 26000); G2 = Geo(); G2.add(PP, FF, **BRZ)
    # ---- peau visible
    cache = (tors > .75) & (w('clavL', 'clavR', 'neck') < .35); u = {s: (h < 99) & (w('thigh' + s) > .72) for s in 'LR'}; cache |= u['L'] | u['R']; vis = [tuple(f) for f in F if not cache[f].all()]
    hd = M[ix['head']]; loc = (P - hd[1]) @ hd[0]; o = objet(P, vis); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; TP, TF = fini(o); bpy.data.objects.remove(o)
    # cheveux ras : calotte en relief serré
    lt = (TP - hd[1]) @ hd[0]; Hn = np.array(lt); haut = Hn[:, 1]; av = Hn[:, 2]; top = haut.max(); front = .60 * top; lig = np.where(av > .1, front + .12 * np.cos(Hn[:, 0] * 1.6), np.where(av > -.35, front * .62, -.05 * top)); lisse = np.clip((haut - lig) / .16, 0, 1) * (np.abs(Hn[:, 0]) < 1.2) * (haut > -.2) * (np.linalg.norm(Hn - [0, .6 * top, -.1], axis=1) < 1.6)
    oreille = (np.abs(Hn[:, 0]) > .70) & (haut < .55 * top) & (av > -.35); lisse = np.where(oreille, 0, lisse); mo = objet(TP, TF); Nt = np.array([v.normal[:] for v in mo.data.vertices]); bpy.data.objects.remove(mo)
    gr = np.sin(Hn[:, 0] * 23 + 2 * np.sin(Hn[:, 1] * 9)) * np.sin(Hn[:, 1] * 21 + 1.5 * np.sin(Hn[:, 2] * 8)) * np.sin(Hn[:, 2] * 22); TP = TP + Nt * (lisse * (.085 + .05 * gr))[:, None]
    tete = [f for f in TF if ((TP[f[0]] - hd[1]) @ hd[0])[1] > -.9]; reste = [f for f in TF if ((TP[f[0]] - hd[1]) @ hd[0])[1] <= -.9]
    for L, nb in ((tete, 13000), (reste, 15000)): A_, B_ = reduit(TP, L, nb); G2.add(A_, B_, **BRZ)
    for s in 'LR':
        e = a('eye' + s); q = Geo().lathe([(-.135, .002), (-.10, .09), (0, .135), (.10, .09), (.128, .05), (.118, .035), (.118, .002)], 16, 'z'); G2.join(q, m=hd[0], at=e - hd[0] @ np.array([0, 0, .015])); G2.M[-len(q.F):] = [(.86, .78, .64, .45, .4, 0, 0)] * len(q.F)
    # ---- écharpes croisées, ceinture nouée, gibecière
    def bande(c, u, v, larg, ep, pas=0, **k):
        O = []; n = 64; ax = np.cross(u, v)
        bt = BVHTree.FromPolygons([tuple(p) for p in PP], [tuple(f) for f in FF]); pt = []
        for i in range(n):
            q = i / n * 2 * pi; d = u * math.cos(q) + v * math.sin(q); z = bt.ray_cast(Vector(c + d * 5), Vector(-d), 5); pt.append(np.linalg.norm(np.array(z[0]) - c) if z[0] else 1.5)
        pt = np.array(pt)
        for _ in range(5): pt = np.maximum(pt, (np.roll(pt, 1) + np.roll(pt, -1)) / 2)
        nw = 6
        for i in range(n):
            q = i / n * 2 * pi; d = u * math.cos(q) + v * math.sin(q)
            for j in range(nw + 1): t = j / nw - .5; e_ = ep * (1 - (2 * abs(t)) ** 4 * .8) + .035 * math.sin(t * 19 + q * 2); O.append(c + ax * (t * larg + pas * math.sin(q)) + d * (pt[i] + e_))
        m = nw + 1; G2.add(O, [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1)[::-1] for i in range(n) for j in range(nw)], **k)
    c = Ch[0] @ np.array([0, .35, .1]) + Ch[1]; nr = lambda v: v / np.linalg.norm(v)
    for sg, dy, l in ((1, 0, .62), (1, -.62, .5), (-1, -.35, .55)): u_ = nr(Ch[0] @ np.array([1., -1.05 * sg, 0])); v_ = Ch[0] @ np.array([0, 0, 1.]); bande(c + Ch[0] @ np.array([0, dy, 0]), u_, v_, l, .10, **(BRZ2 if sg < 0 else BRZ))
    for y_, l, ep in ((1.72, .34, .16), (1.42, .36, .22), (1.12, .30, .17)): bande(rh(0, y_, .1), Rh @ np.array([1., .06, 0]), Rh @ np.array([0, 0, 1.]), l, ep, .05, **BRZ2)
    G2.join(Geo().lathe([(-.34, .02), (-.30, .22), (0, .34), (.30, .22), (.34, .02)], 14, 'x'), m=Rh, at=rh(-.45, 1.4, 1.72)); G2.M[-14 * 4:] = [(*hexc(BRZ['col']), .42, .72, 0, 0)] * 56
    for x0, x1, L in ((-.62, -.95, 2.7), (-.30, -.15, 2.2)):
        O = []; m = 12
        for j in range(m + 1):
            t = j / m; c_ = rh(x0 + (x1 - x0) * t, 1.35 - L * t, 1.78 + .34 * math.sin(t * 2.2)); wd = .20 + .20 * t
            for i in range(9): s = i / 8 * 2 - 1; O.append(c_ + Rh @ np.array([s * wd, 0, .07 * math.cos(s * 7 + t * 2)]))
        k = (m + 1) * 9; O2 = [p - Rh @ np.array([0, 0, .1]) for p in O]; G2.add(O + O2, [(j * 9 + i, (j + 1) * 9 + i, (j + 1) * 9 + i + 1, j * 9 + i + 1) for j in range(m) for i in range(8)] + [(k + j * 9 + i, k + (j + 1) * 9 + i, k + (j + 1) * 9 + i + 1, k + j * 9 + i + 1)[::-1] for j in range(m) for i in range(8)] + [(j * 9 + i, k + j * 9 + i, k + (j + 1) * 9 + i, (j + 1) * 9 + i) for j in range(m) for i in (0,)] + [(j * 9 + 8, k + j * 9 + 8, k + (j + 1) * 9 + 8, (j + 1) * 9 + 8)[::-1] for j in range(m)] + [(m * 9 + i, m * 9 + i + 1, k + m * 9 + i + 1, k + m * 9 + i)[::-1] for i in range(8)], **BRZ)
    sac = Geo(); sac.box((0, 0, 0), (1.15, 1.5, .5), .16, 3); sac.box((0, .42, .06), (1.22, .72, .5), .14, 2); sac.box((0, .1, .33), (.2, .26, .1), .04); G2.join(sac, m=Rh @ ry(-1.15) @ rz(.12), at=rh(-1.95, -.15, .55)); G2.M[-len(sac.F):] = [(*hexc(BRZ2['col']), .5, .62, 0, 0)] * len(sac.F)
    G2.tube([rh(-1.75, .5, .7), rh(-1.55, 1.1, .75), rh(-1.25, 1.55, .85)], .10, 7, **BRZ2)
    # ---- bracelets, armes
    for s in 'LR':
        e, h2 = a('farm' + s), a('hand' + s); d = h2 - e
        for k, r_ in ((.52, .47), (.58, .455), (.64, .44), (.70, .425), (.76, .41), (.82, .395), (.88, .385)): c_ = e + d * k; G2.lathe([(-.045, r_ - .1), (-.045, r_), (.045, r_), (.045, r_ - .1)], 20, 'y', m=np.stack([nr(np.cross(d, [0, 0, 1.])), nr(d), np.cross(nr(np.cross(d, [0, 0, 1.])), nr(d))], 1), at=c_, **BRZ2)
    e = a('uarmR'); fR = M[ix['handR']]; pR = fR[1] + fR[0] @ np.array([.30, -.80, -.02]); ax = nr(np.array([.62, -.16, .8])); up = nr(np.array([0, 1., .1]) - ax * ax[1]); sd = np.cross(ax, up)
    pr = [(.55, -.13), (1.6, -.17), (3.2, -.34), (4.3, -.50), (4.9, -.40), (5.25, .02), (5.1, .22), (3.4, .20), (1.6, .15), (.55, .13)]; k = len(pr); G2.add([pR + ax * u + up * v + sd * t for t in (-.055, .055) for u, v in pr], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], **BRZ)
    G2.cyl(pR - ax * .75, pR + ax * .55, .17, n=12, **BRZ2); G2.cyl(pR + ax * .5, pR + ax * .6, .30, n=12, **BRZ2); G2.cyl(pR - ax * .86, pR - ax * .72, .24, n=12, **BRZ2)
    fL = M[ix['handL']]; pL = fL[1] + fL[0] @ np.array([-.30, -.80, -.02]); t = nr(np.array([.06, 1., -.05])); av = nr(np.array([.15, 0, 1.]) - t * t[2]); q = lambda y, z=0: pL + t * y + av * z
    G2.cyl(q(-1.2), q(3.7), .115, .10, n=14, **BRZ); G2.cyl(q(3.62), q(3.74), .14, n=14, **BRZ); G2.cyl(q(-1.0, -.17), q(3.1, -.15), .045, n=8, **BRZ2)
    for y_ in (.9, 1.9, 2.9): G2.cyl(q(y_), q(y_ + .16), .165, n=14, **BRZ2)
    cr = [(1.6, -.11, .10), (.6, -.14, .16), (-.4, -.13, .20), (-1.2, -.08, .24), (-1.9, -.02, .26), (-2.6, .10, .28), (-3.6, .22, .42), (-4.6, .34, .56), (-4.75, .34, .55)]; O = []; n = 14
    for y_, z_, r_ in cr:
        for i in range(n): u = i / n * 2 * pi; O.append(q(y_, z_ + math.sin(u) * r_) + np.cross(t, av) * math.cos(u) * min(.20, .10 + r_ * .25))
    G2.add(O, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(cr) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(cr) - 1) * n, len(cr) * n))], **BRZ2)
    G2.tube([q(-1.5, .22), q(-1.75, .46), q(-2.15, .48), q(-2.35, .25)], .05, 6, **BRZ2); G2.box(q(-1.45, -.30), (.16, .4, .22), .04, **BRZ2)
    return G2, P, M, ix, a
def rocher(blocs, graine=3, pas=.55, tri=9000, esp=1.7):
    """Rocher taillé : blocs fondus, facettes cassées."""
    g = Geo()
    for c, s in blocs:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); P = np.array([v.co[:] for v in bm.verts]); f = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); P = np.sign(P) * np.abs(P) ** .62; g.add(P * np.array(s) / 2, f, at=c)
    P, F = peau(g, pas, 3, .5); me = objet(P, F); N = np.array([v.normal[:] for v in me.data.vertices]); bpy.data.objects.remove(me); r2 = np.random.default_rng(graine)
    from mathutils.kdtree import KDTree
    g_ = P[r2.permutation(len(P))]; G_ = []
    for q in g_:
        if len(G_) >= 260: break
        if all(np.sum((q - z) ** 2) > esp ** 2 for z in G_): G_.append(q)
    kd = KDTree(len(P)); [kd.insert(tuple(q), i) for i, q in enumerate(P)]; kd.balance(); G_ = np.array(G_); NG = np.array([N[kd.find(tuple(q))[1]] for q in G_]); NG = NG + r2.normal(size=NG.shape) * .24; NG /= np.linalg.norm(NG, axis=1, keepdims=True); dec = r2.uniform(-.28, .28, len(G_)) * esp * .5
    for _ in range(2): # chaque point glisse sur le plan de l'éclat le plus proche
        dd = ((P[:, None, :] - G_[None]) ** 2).sum(2); c = dd.argmin(1); h_ = ((G_[c] + NG[c] * dec[c][:, None] - P) * NG[c]).sum(1); P = P + NG[c] * np.clip(h_, -.55 * esp, .55 * esp)[:, None] * np.clip(P[:, 1] / .6, 0, 1)[:, None]
    P[:, 1] = np.maximum(P[:, 1], 0); return reduit(P, F, tri)
def am_statue_():
    q, P, M, ix, a = statue(); PP = np.concatenate(q.V); k = 30 / (P[:, 1].max() - P[:, 1].min()); piedR, piedL = a('footR'), a('footL'); lw = P[:, 1].min(); base = 3.3; g = Geo(); g.V = [(PP - [0, lw, 0]) * k + [0, base, 0]]; g.F = q.F; g.M = q.M; g.n = len(PP)
    m = lambda p: (p - [0, lw, 0]) * k + [0, base, 0]; r_, l_, hip = m(piedR), m(piedL), m(a('hips')); solL = m(P[P[:, 1] < 99][np.argmin(np.where(np.linalg.norm(P - a('footL'), axis=1) < 2.4, P[:, 1], 99))])[1]
    print('pieds', r_, l_, 'sol gauche', solL, 'hanches', hip, 'haut', g.V[0].max(0), g.V[0].min(0))
    return g, l_, solL
def am_statue(): g, l, h = am_statue_(); np.savetxt(SORTIE + '/pied.txt', [*l, h]); return g
def am_rocher():
    import pickle; l_, solL = np.array([2.31, 7.12, 4.83]), 5.65
    if os.path.exists(SORTIE + '/pied.txt'): v = np.loadtxt(SORTIE + '/pied.txt'); l_, solL = v[:3], v[3]
    g = Geo(); A, F = rocher([((0, 1.6, .5), (15, 3.5, 14)), ((l_[0] + .5, solL / 2 - .05, l_[2] + .9), (5.2, solL + .1, 6.6)), ((l_[0] + .6, solL / 2 - 1, l_[2] - 3.5), (6.4, solL + 1, 7)), ((1.4, 5.2, -3.6), (8, 11.5, 5.5)), ((2.2, 8.2, -3.3), (5, 11.5, 4.4)), ((-3.2, 3.6, -4.2), (7.5, 7.4, 5)), ((-6.2, 2.2, -2.2), (5, 5, 6))], pas=.30, tri=9000)
    g.add(A, F, **ROC); g.box((1.2, 1.35, 9.0), (8.2, 2.7, 2.6), .12, 2, **ROC); g.box((1.2, 1.55, 10.32), (6.2, 1.8, .1), .03, col='#4b4236', rough=.35, metal=.7)
    for i, (t, z) in enumerate((('AMAZONE', .62), ('Hommage aux femmes d’hier,', .30), ('d’aujourd’hui et de demain', .30))): g.text(t, z, .04, at=(1.2, 2.02 - i * .5 - (.05 if i else 0), 10.38), col='#d8c9a0', metal=.6, rough=.4)
    return g
def am_terrasse():
    """Gradins autour du socle : cinq marches devant, murets-jardinières aux angles."""
    g = Geo(); g.box((0, .45, 0), (26, .9, 26), .03, **PIERRE)
    for i in range(4): h = .9 - .18 * (i + 1); e = 13 + .42 * (i + 1); g.box((0, h / 2, 0), (2 * e, h, 2 * e), .02, **(PIERRE2 if i % 2 == 0 else PIERRE))
    for sx in (1, -1):
        for sz in (1, -1):
            x, z = sx * 11.6, sz * 11.6
            for c, d in (((x, .75, z + sz * 3.2), (7.4, 1.5, .4)), ((x, .75, z - sz * 3.2), (7.4, 1.5, .4)), ((x + sx * 3.5, .75, z), (.4, 1.5, 6.8)), ((x - sx * 3.5, .75, z), (.4, 1.5, 6.8))): g.box(c, d, .04, **PIERRE)
            g.box((x, .6, z), (6.8, 1.2, 6.2), 0, col='#4a3827', rough=1)
    return g
def feuille(g, c, n, r, r2, col): # touffe de petites feuilles serrées
    for _ in range(n):
        d = r2.normal(size=3); d /= np.linalg.norm(d); d[1] = abs(d[1]) * .9 - .1; p = np.array(c) + d * np.array(r) * r2.uniform(.86, 1.06); t = np.cross(d, r2.normal(size=3)); t /= np.linalg.norm(t); b = np.cross(d, t); l, w = r2.uniform(.26, .42), r2.uniform(.10, .16); u = t * l + d * .10; g.add([p - u * .5, p + b * w, p + u * .5 + d * .08, p - b * w], [(0, 1, 2, 3)], col=np.array(hexc(col)) * r2.uniform(.6, 1.3), rough=.75, em=7)
def am_haie():
    """Massif taillé des jardinières, 6,6 x 6 m, 2,2 m de haut."""
    g = Geo(); r2 = np.random.default_rng(8)
    for i in range(3):
        for j in range(3): x, z, s = (i - 1) * 2.0 + r2.uniform(-.2, .2), (j - 1) * 1.9 + r2.uniform(-.2, .2), r2.uniform(.9, 1.15); g.join(Geo().lathe([(-.5, .9), (.3, 1.25 * s), (1.0, 1.05 * s), (1.45 * s, .5), (1.55 * s, .02)], 9, 'y', col='#1f3415', rough=1), at=(x, 0, z)); feuille(g, (x, .45, z), 230, (1.5 * s, 1.35 * s, 1.5 * s), r2, '#4f7a2e')
    return g
def am_projo():
    """Mât d'éclairage de l'esplanade : 14 m, couronne de projecteurs ronds."""
    g = Geo(); A = dict(col='#8d9294', rough=.45, metal=.6); g.cyl((0, 0, 0), (0, 13.6, 0), .17, .10, n=10, **A); g.box((0, .25, 0), (.8, .5, .8), .05, **PIERRE); g.cyl((0, 13.3, 0), (0, 13.45, 0), .75, n=14, **A)
    for i in range(6): q = i * pi / 3; d = np.array([math.sin(q), -.42, math.cos(q)]); p = np.array([math.sin(q) * .8, 13.55, math.cos(q) * .8]); g.cyl(p, p + d * .22, .19, .30, n=10, col='#3a3d40', rough=.5, metal=.5); g.cyl(p + d * .222, p + d * .23, .27, n=10, col='#fff6e0', rough=.3, em=6)
    return g
def am_auvent():
    """Auvent blanc à deux pointes, 12 x 6 m."""
    g = Geo()
    for x in (-3, 3):
        n = 10; O = []
        for j in range(n + 1):
            for i in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; r_ = max(abs(u), abs(v)); O.append((x + u * 3, 2.75 + 1.7 * (1 - r_) ** 1.7, v * 3))
        f = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(n) for i in range(n)]; g.add(O, f, col='#f2f0ea', rough=.7); g.add(np.array(O) - [0, .04, 0], [t[::-1] for t in f], col='#d9d6ce', rough=.8)
        for sx in (-1, 1):
            for sz in (-1, 1): g.cyl((x + sx * 2.92, 0, sz * 2.92), (x + sx * 2.92, 2.78, sz * 2.92), .045, n=6, col='#c9cccd', rough=.4, metal=.6)
        for s in (-1, 1): g.box((x, 2.62, s * 3), (6, .28, .03), 0, col='#f2f0ea', rough=.7); g.box((x + s * 3, 2.62, 0), (.03, .28, 6), 0, col='#f2f0ea', rough=.7)
    return g
def am_avion():
    """Vieux trimoteur posé sur le sable : peinture beige passée, coulures, moteur dans la dérive, escalier de bois."""
    g = Geo(); r2 = np.random.default_rng(4); n = 40; ST = [(23, .02, -.75), (22.7, .62, -.70), (22, 1.25, -.52), (20.8, 1.95, -.25), (19, 2.5, -.06), (17, 2.75, 0), (-8, 2.75, 0), (-12, 2.55, .15), (-16, 2.0, .62), (-20, 1.25, 1.2), (-23.5, .55, 1.7), (-24.2, .05, 1.8)]; cy = 4.55
    zz = np.concatenate([np.linspace(23, 17, 26), np.linspace(16.7, -24.2, 104)]); Z = [q[0] for q in ST][::-1]; RR = np.interp(zz, Z, [q[1] for q in ST][::-1]); YY = np.interp(zz, Z, [q[2] for q in ST][::-1]); P = [(q * math.sin(i / n * 2 * pi), cy + y + q * math.cos(i / n * 2 * pi), z) for z, q, y in zip(zz, RR, YY) for i in range(n)]
    tr = r2.uniform(0, 1, len(zz)); lo = r2.uniform(-.7, .6, len(zz))
    for j in range(len(zz) - 1):
        zm = (zz[j] + zz[j + 1]) / 2
        for i in range(n):
            a = (i + .5) / n * 2 * pi; up = math.cos(a); d = abs(math.sin(a)); f = [P[k] for k in (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)][::-1]
            if 14.6 < zm < 16.1 and -.45 < up < .42 and math.sin(a) > 0: continue
            if .34 < up < .66 and 19.6 < zm < 21.3 and abs(math.sin(a * 6)) > .30: g.add(f, [(0, 1, 2, 3)], col='#1b2226', rough=.15, metal=.2); continue
            if .16 < up < .30 and -11 < zm < 14 and j % 2: g.add(f, [(0, 1, 2, 3)], col='#2a2c2b', rough=.3); continue
            c = np.array([.80, .755, .66]); sale = max(0, up) ** .8 * .22 + (.20 * tr[j] ** 3 * min(1, (up - lo[j]) * 2.5) if up > lo[j] else 0) + r2.uniform(0, .07); c = c * (1 - sale) + np.array([.30, .25, .16]) * sale * .75
            if up < -.6: c = c * [.93, .88, .80]
            g.add(f, [(0, 1, 2, 3)], col=c, rough=.72)
    g.box((2.25, 4.45, 15.35), (.5, 2.3, 1.5), 0, col='#15130f', rough=1)
    def aile(rac, bout, e0, e1, **k):   # panneau trapézoïdal : (x, y, z avant, corde)
        O = [(x, y + s * e, z) for (x, y, z, c), e in ((rac, e0), (bout, e1)) for z, s in ((z, 0), (z - c * .3, .5), (z - c, .06), (z - c, -.06), (z - c * .3, -.5))]; g.add(O, [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i)[::(-1 if bout[0] > rac[0] else 1)] for i in range(5)] + [(5, 6, 7, 8, 9)[::(-1 if bout[0] < rac[0] else 1)]], **k)
    W_ = dict(col='#b9af9b', rough=.75)
    for x in (1, -1):
        aile((x * 1.8, 3.2, 5.5, 9.5), (x * 20, 4.7, -7.5, 3.2), 1.1, .3, **W_); aile((x * .8, 5.9, -17.5, 5), (x * 8.4, 6.7, -22, 2), .5, .15, **W_)
        g.join(Geo().lathe([(-2.4, .5), (-1.2, 1.15), (1.6, 1.3), (2.3, 1.18), (2.3, 1.0), (1.4, .9), (1.3, .02)], 22, 'z', **W_), at=(x * 8.2, 2.25, 2.6)); g.box((x * 8.2, 3.4, 1.0), (.3, 1.4, 3.6), .05, **W_)
        for z in (-2.2, -3.4): g.cyl((x * 3.0, .55, z), (x * 3.55, .55, z), .62, n=16, col='#1c1b1a', rough=.95)
        g.cyl((x * 3.2, .55, -2.8), (x * 2.6, 3.0, -2.6), .16, n=8, col='#6d675b')
    for x in (.35, -.35): g.cyl((x - .14, .5, 17.4), (x + .14, .5, 17.4), .5, n=14, col='#1c1b1a', rough=.95)
    g.cyl((0, .5, 17.4), (0, 2.6, 17.2), .14, n=8, col='#6d675b')
    O = [(s * .22 * (1 if k < 2 else .5), y, z) for s in (1, -1) for k, (y, z) in enumerate(((6.4, -14.5), (6.2, -22.5), (13.6, -24.4), (13.6, -21)))]; g.add(O, [(0, 1, 2, 3), (4, 5, 6, 7)[::-1], (0, 4, 5, 1)[::-1], (1, 5, 6, 2)[::-1], (2, 6, 7, 3)[::-1], (3, 7, 4, 0)[::-1]], col='#b7ad98', rough=.75)
    g.join(Geo().lathe([(-6, .55), (-3, 1.05), (1.5, 1.45), (2.6, 1.32), (2.6, 1.12), (1.2, .95), (1.1, .02)], 24, 'z', col='#c4baa5', rough=.7), at=(0, 8.35, -17.6)); g.box((0, 7.1, -17.6), (.7, 1.4, 5), .1, col='#b7ad98', rough=.75)
    # cabane et escalier de bois devant la porte
    B_ = lambda: dict(col=np.array([.62, .54, .44]) * r2.uniform(.75, 1.25), rough=.95)
    for i in range(11): g.box((3.9 + .13 * (i % 2), 1.55, 13.0 + i * .42), (.08, 3.1, .40), 0, **B_())
    for i in range(6): g.box((4.0 + i * .42, 1.55, 12.8), (.4, 3.1, .08), 0, **B_()); g.box((4.0 + i * .42, 1.55, 17.4), (.4, 3.1, .08), 0, **B_())
    for i in range(12): g.box((4.6, 3.2, 12.9 + i * .4), (3.8, .08, .36), 0, **B_())
    for i in range(14): g.box((5.2, 3.0 - i * .215, 12.4 - i * .34), (1.7, .07, .36), 0, **B_())
    for x in (4.35, 6.05):
        g.tube([(x, 4.25, 12.6), (x, 1.1, 7.6)], .05, 5, col='#8d7a62', rough=.9); g.tube([(x, 3.0, 12.6), (x, .05, 7.7)], .09, 5, col='#8d7a62', rough=.9)
        for i in range(5): g.box((x, 3.55 - i * .74, 12.4 - i * 1.17), (.07, 1.2, .07), 0, **B_())
    for z in (12.9, 15.2, 17.4): g.box((6.4, 3.75, z), (.08, 1.1, .08), 0, **B_())
    g.box((6.4, 4.25, 15.1), (.07, .07, 4.7), 0, **B_())
    return g
def am_plage():
    """Buvette devant l'avion : tables, chaises en plastique rouges, jaunes et vertes, arceaux."""
    g = Geo(); r2 = np.random.default_rng(2); C_ = ['#c22a22', '#d6c22e', '#7fae3a', '#c22a22', '#d6c22e']
    def chaise(x, z, a, c):
        q = Geo(); k = dict(col=c, rough=.45); q.box((0, .43, 0), (.46, .05, .46), .02, **k); q.box((0, .72, -.23), (.46, .55, .04), .02, **k)
        for i in (1, -1): q.box((i * .23, .62, 0), (.05, .04, .44), 0, **k); [q.box((i * .2, .21, j * .19), (.05, .42, .05), 0, **k) for j in (1, -1)]
        g.join(q, m=ry(a), at=(x, 0, z))
    for i, (x, z) in enumerate(((0, 0), (3.4, .8), (-3.6, .6))):
        g.cyl((x, 0, z), (x, .7, z), .05, n=6, col='#ddd8cc'); g.cyl((x, .7, z), (x, .74, z), .5, n=16, col='#e9e4d8', rough=.5)
        for j in range(4): a = j * pi / 2 + i * .5; chaise(x + math.sin(a) * .95, z + math.cos(a) * .95, a + pi, C_[(i + j) % 5])
    for i in range(8): x = -9 + i * 2.5; g.tube([(x + math.cos(q) * 1.15, math.sin(q) * 1.5, 5.2) for q in np.linspace(0, pi, 11)], .035, 5, col='#8b8577', rough=.8); g.cyl((x + 1.25, 0, 5.2), (x + 1.25, 1.25, 5.2), .06, n=6, col='#6b5a45', rough=.95)
    return g
def am_palais():
    """Présidence : même volume que le palais du jeu, avec les teintes de la photo (pierre claire, tours brique, vitres bleu-vert)."""
    t = open(ICI + '/build_ville.py').read(); i = t.index('def palais():'); e = dict(globals()); t = t[i:t.index('return g', i) + 8]
    for a, b in (("col='#d8c3a0'", "col='#eadfcd'"), ("col='#9a5f3c'", "col='#c99570'"), ("col='#1d4a44', rough=.10, metal=.55", "col='#4f8f96', rough=.12, metal=.18")): assert a in t; t = t.replace(a, b)
    exec(t, e); return e['palais']()
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); pk = Pack()
    for k, (f, ao, d, sh) in {'am_statue': (am_statue, 22, 3, 1.0), 'am_rocher': (am_rocher, 26, 5, .42), 'am_terrasse': (am_terrasse, 14, 1.5, .6), 'am_haie': (am_haie, 0, 1, .6), 'am_projo': (am_projo, 0, 1, .6), 'am_auvent': (am_auvent, 0, 1, .9), 'am_avion': (am_avion, 14, 1.2, .7), 'am_plage': (am_plage, 0, 1, .6), 'am_palais': (am_palais, 14, 2.5, .5)}.items():
        if SEUL and k not in SEUL: continue
        g = f(); print(k, 'brut', g.tris(), flush=True); pk.mesh(k, g, ao=ao, dist=d, floor=.7 if 'statue' in k else .5, sharp=sh)
    pk.save(SORTIE + '/esplanade')
