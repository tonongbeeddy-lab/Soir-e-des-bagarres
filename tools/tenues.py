"""Robes, gilets, blazer, trench et chaussures de ville, coupés sur le corps puis drapés dans Blender.

Exécuté par build_humans.py (partage ses variables). Chaque vêtement a la même topologie sur toutes les
morphologies : les sommets sont des combinaisons des sommets du corps (coupe) ou une grille (jupes simulées).
"""
import scipy.sparse as sp
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
BQ = FA[FA[:, 5] == 0][:, 1:5]
BODYTRI = np.concatenate([BQ[:, [0, 1, 2]], BQ[:, [0, 2, 3]]])
_AR = WB[:, [BI[x + q] for q in 'LR' for x in ('uarm', 'farm', 'hand', 'fing1', 'fing2', 'thumb')]].sum(1)
TORSO = BODYTRI[(_AR[BODYTRI] < .3).all(1)]   # sans les bras : pour les tailles et les jupes
OVERS = ['gilet', 'doudoune', 'blazer', 'manteau']
G_INFO = {}     # données de texture par vêtement

# ------------------------------------------------------------ coupe du tissu sur le corps
def refine(faces, n):
    """Subdivise des quads n fois ; renvoie la matrice qui donne les nouveaux sommets depuis le corps."""
    A = sp.identity(NV, format='csr'); q = faces
    for _ in range(n):
        N = A.shape[0]; ed = {}; rows = []; Q = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in ed: ed[k] = N + len(rows); rows.append(((a, b), .5))
            return ed[k]
        for f in q:
            f = [int(i) for i in f]; m = [mid(f[i], f[(i + 1) % 4]) for i in range(4)]
            c = N + len(rows); rows.append((tuple(f), .25))
            for i in range(4): Q.append((f[i], m[i], c, m[i - 1]))
        r = []; cc = []; d = []
        for i, (vs, w) in enumerate(rows):
            for v in vs: r.append(i); cc.append(v); d.append(w)
        A = sp.vstack([A, sp.csr_matrix((d, (r, cc)), (len(rows), N)) @ A]).tocsr(); q = np.array(Q)
    return A, q

def cut(faces, fn, n=1, ref='F1'):
    """Garde la zone fn>0, bord net par interpolation."""
    A, q = refine(faces, n); P = A @ BODY[ref]; W = A @ WB
    tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    used = np.unique(tri); nb = adj(tri, len(P)); W = W.copy()
    for _ in range(10): W[used] = (nb @ W)[used]
    f = fn(P, W); keep = []; rows = []; ed = {}; N = len(P)
    def cross(a, b):
        k = (min(a, b), max(a, b))
        if k not in ed:
            t = np.clip(f[k[0]] / (f[k[0]] - f[k[1]]), .02, .98); ed[k] = N + len(rows); rows.append((k[0], k[1], t))
        return ed[k]
    for t in tri:
        s = f[t] > 0
        if s.all(): keep.append(tuple(t)); continue
        if not s.any(): continue
        poly = []
        for i in range(3):
            a, b = int(t[i]), int(t[(i + 1) % 3])
            if f[a] > 0: poly.append(a)
            if (f[a] > 0) != (f[b] > 0): poly.append(cross(a, b))
        for i in range(1, len(poly) - 1): keep.append((poly[0], poly[i], poly[i + 1]))
    if rows:
        r = np.repeat(np.arange(len(rows)), 2); c = np.array([x[:2] for x in rows]).reshape(-1); d = np.array([(1 - x[2], x[2]) for x in rows]).reshape(-1)
        A = sp.vstack([A, sp.csr_matrix((d, (r, c)), (len(rows), N)) @ A]).tocsr()
    K = np.array(keep); u, inv = np.unique(K, return_inverse=True)
    # plus grand morceau seulement
    F = inv.reshape(-1, 3); g = sp.csr_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(u), len(u)))
    from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(g, False); big = np.bincount(lab); ok = big[lab] > max(60, big.max() * .3)
    F = F[ok[F[:, 0]]]; u2, inv = np.unique(F, return_inverse=True)
    return A[u[u2]], inv.reshape(-1, 3)

def adj(F, n):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    m = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); m.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(m.sum(1)).ravel(), 1)) @ m

def border(F, n):
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); return u[c == 1]

def bdist(P, F):
    """Distance de chaque sommet au bord libre."""
    b = border(F, len(P)); 
    if not len(b): return np.full(len(P), 9.)
    from scipy.spatial import cKDTree
    s = np.concatenate([P[b[:, 0]] * (1 - t) + P[b[:, 1]] * t for t in (0, .25, .5, .75)]); return cKDTree(s).query(P)[0]

def lisse(b, it=14):
    """Corps lissé : le tissu tendu ne moule pas les détails de la peau. Le devant du buste, déjà simple, est gardé tel quel."""
    nb = adj(BODYTRI, NV); V = BODY[b]; P = V.copy(); u = np.unique(BODYTRI)
    for _ in range(it): P[u] = (nb @ P)[u] * .7 + P[u] * .3
    if b[0] == 'F': m = (ss(2.2, 2.8, V[:, 1]) * ss(5.3, 4.7, V[:, 1]) * ss(.0, .4, V[:, 2]) * ss(.5, .2, _AR))[:, None]; P = P * (1 - m) + V * m
    N = vnormals(P, BODYTRI); d = ((P - V) * N).sum(1); return P + N * (np.maximum(-d, 0) + .03)[:, None]

def tree(P, F): return BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F])

def fit(P, F, cols, off, it=30, k=.6, bk=.5):
    """Tissu ajusté : lissage puis repoussé hors du corps, en alternance."""
    n = len(P); nb = adj(F, n); b = border(F, n); isb = np.zeros(n, bool)
    if len(b):
        isb[b.reshape(-1)] = True; m = sp.csr_matrix((np.ones(len(b) * 2), (np.r_[b[:, 0], b[:, 1]], np.r_[b[:, 1], b[:, 0]])), (n, n)); bn = sp.diags(1 / np.maximum(np.asarray(m.sum(1)).ravel(), 1)) @ m
    off = np.broadcast_to(off, n)
    for i in range(it):
        S = nb @ P; Q = P + (S - P) * k
        if len(b): Q[isb] = (P + (bn @ P - P) * bk)[isb]
        P = Q
        for r in range(2 if i == it - 1 else 1):
            for t in cols:
                for j in range(n):
                    h = t.find_nearest(Vector(P[j]))
                    if h[0] is None: continue
                    nn = np.array(h[1]); d = (P[j] - np.array(h[0])) @ nn
                    if d < off[j]: P[j] = P[j] + nn * (off[j] - d) * (1 if r or i == it - 1 else .8)
    return P

def drape(P, F, pin, col, frames=45, stiff=8, mass=.25):
    """Simulation de tissu Blender : la taille est épinglée, le reste tombe sur le corps."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    rot = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1) * .1; inv = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1) * 10
    c = obj_from(rot(col[0]), col[1], 'corps'); m = c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = .006; c.collision.cloth_friction = 8
    o = obj_from(rot(P), F, 'tissu'); vg = o.vertex_groups.new(name='pin')
    for i in np.where(pin > 0)[0]: vg.add([int(i)], float(pin[i]), 'REPLACE')
    m = o.modifiers.new('t', 'CLOTH'); s = m.settings; s.vertex_group_mass = 'pin'; s.quality = 7; s.mass = mass; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = stiff * .05; s.air_damping = 2.5
    m.collision_settings.distance_min = .006; m.collision_settings.collision_quality = 3; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); Q = np.array([v.co[:] for v in me.vertices]); return inv(Q)

# ------------------------------------------------------------ patron (UV), ombrage, texture
def unwrap(P, F, chart):
    """Un îlot par pièce de patron, à la même échelle, rangés dans le carré."""
    o = obj_from(P, F, 'uv'); me = o.data; lay = me.uv_layers.new(name='u')
    ef = {}
    for i, f in enumerate(F):
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): ef.setdefault((min(a, b), max(a, b)), []).append(i)
    for e in me.edges:
        l = ef.get((min(e.vertices), max(e.vertices)), [])
        if len(l) == 2 and chart[l[0]] != chart[l[1]]: e.use_seam = True
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.012, rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.zeros((len(F) * 3, 2)); me.uv_layers[0].data.foreach_get('uv', uv.ravel()); 
    q = np.zeros(len(F) * 3 * 2); me.uv_layers[0].data.foreach_get('uv', q); uv = q.reshape(-1, 2); bpy.data.objects.remove(o)
    key, inv = np.unique(np.concatenate([F.reshape(-1, 1), np.round(uv * 65536).astype(int)], 1), axis=0, return_inverse=True)
    return key[:, 1:] / 65536, inv.reshape(-1, 3)

def occl(P, F, extra):
    """Occlusion : creux des plis, dessous de ceinture, revers."""
    N = vnormals(P, F); ts = [tree(P, F)] + extra; r = np.random.default_rng(1).normal(size=(28, 3)); r /= np.linalg.norm(r, axis=1, keepdims=True); a = np.ones(len(P))
    for i in range(len(P)):
        k = 0; o = Vector(P[i] + N[i] * .03)
        for d in r:
            d = d if d @ N[i] > 0 else -d
            for t in ts:
                if t.ray_cast(o, Vector(d), 1.3)[0] is not None: k += 1; break
        a[i] = 1 - k / len(r)
    nb = adj(F, len(P)); a = nb @ (nb @ a) * .5 + a * .5; return a

def raster(uv, tuv, vals, S):
    """Interpole des valeurs de sommets dans le carré UV puis déborde les bords."""
    img = np.zeros((S, S, vals.shape[-1])); hit = np.zeros((S, S), bool); X = uv[tuv] * S; X[..., 1] = S - X[..., 1]
    for t in range(len(tuv)):
        a, b, c = X[t]; x0, y0 = np.floor(X[t].min(0) - .5).astype(int).clip(0, S - 1); x1, y1 = np.ceil(X[t].max(0) + .5).astype(int).clip(0, S - 1)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; px, py = xx + .5 - a[0], yy + .5 - a[1]
        u = (px * (c[1] - a[1]) - py * (c[0] - a[0])) / d; v = (py * (b[0] - a[0]) - px * (b[1] - a[1])) / d; m = (u >= -.02) & (v >= -.02) & (u + v <= 1.02)
        if m.any(): img[yy[m], xx[m]] = vals[t, 0] * (1 - u - v)[m][:, None] + vals[t, 1] * u[m][:, None] + vals[t, 2] * v[m][:, None]; hit[yy[m], xx[m]] = True
    i = distance_transform_edt(~hit, return_distances=False, return_indices=True); return img[i[0], i[1]]

def texture(name, uv, tuv, F, ao, zone, bd, S, weave=.05, stitch=True, relief=None, motif=None):
    """R = ombrage, V = zone de couleur ; + carte de relief (trame, ourlets, surpiqûres)."""
    z = zone if len(zone) == len(F) else None
    v = np.stack([ao[F], bd[F], (np.repeat(zone[:, None], 3, 1) if z is not None else zone[F]), (relief if relief is not None else np.zeros(len(ao)))[F]], -1)
    m = raster(uv, tuv, v, S); rng = np.random.default_rng(5); n = rng.normal(size=(S, S)); mot = gaussian_filter(rng.normal(size=(S, S)), 7) * 7
    sh = (.40 + .60 * np.clip(m[..., 0] / np.percentile(ao, 85), 0, 1.08)) * (1 + n * weave * .5 + mot * weave * .6); h = m[..., 3] + n * .05
    if stitch: g = np.exp(-((m[..., 1] - .13) / .022) ** 2); sh *= 1 - .22 * g; h = h - g * .5 + ss(.13, .10, m[..., 1]) * .35
    zz = np.clip(np.round(m[..., 2]), 1, 3); yy, xx = np.mgrid[0:S, 0:S].astype(float)
    if motif == 'maille':   # maille ajourée sur doublure opaque : losanges en relief
        a_, b_ = (xx + yy * .62) / 27, (xx - yy * .62) / 27; k = np.minimum(abs(a_ % 1 - .5), abs(b_ % 1 - .5)); fil = ss(.13, .19, .5 - k + (-.5 + .32)); trou = (k > .13) & (m[..., 1] > .16) & (zz < 3)
        fil = 1 - ss(.09, .17, k); torsade = np.sin((xx * 1.0 + yy * 2.4) * .8) * .5 + .5; h = h * .3 + fil * 2.6 + fil * torsade * .5; sh *= .82 + .18 * fil; zz = np.where(trou, 3, zz)
    if motif == 'jean':     # denim : sergé, délavage au centre des cuisses, plis usés
        d = zz == 2; sg = np.sin((xx + yy) * 2.1) * .05 + n * .055; us = gaussian_filter(rng.normal(size=(S, S)), (5, 26)) * 60; sh = np.where(d, sh * (.93 + sg + np.clip(us, -1, 1.6) * .10 + .16 * ss(.25, 1.1, m[..., 1])), sh)
    q = (np.stack([sh * .75, zz / 3, sh * 0], -1).clip(0, 1) * 255).astype(np.uint8); q[..., 0] = q[..., 0] // 4 * 4 + 2; Image.fromarray(q).save(f'{OUT}/{name}.png', optimize=True)
    h = gaussian_filter(h, .7); gy, gx = np.gradient(h); nm = np.stack([-gx * 1.6, gy * 1.6, np.ones_like(h)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
    Image.fromarray(((nm * .5 + .5) * 255).astype(np.uint8)).save(f'{OUT}/{name}_n.webp', quality=84, method=6)

class Garment:
    """Assemble plusieurs pièces (P par morphologie, F, poids, zone par face, pièce de patron)."""
    def __init__(s, name, bodies): s.name, s.b, s.p = name, bodies, []
    def add(s, P, F, W, zone, chart, relief=None):
        n = len(P[s.b[0]]); zone = np.broadcast_to(zone, len(F)).astype(float); s.p.append((P, np.asarray(F), W, zone, np.asarray(np.broadcast_to(chart, len(F))) + 10 * len(s.p), np.zeros(n) if relief is None else relief)); return s
    def done(s, S=512, weave=.05, extra=None, stitch=True, motif=None):
        o = 0; F = []; off = []
        for x in s.p: F.append(x[1] + o); o += len(x[0][s.b[0]])
        F = np.concatenate(F); PP = {b: np.concatenate([x[0][b] for x in s.p]) for b in s.b}; W = np.concatenate([x[2] for x in s.p]); Z = np.concatenate([x[3] for x in s.p]); ch = np.concatenate([x[4] for x in s.p]); rl = np.concatenate([x[5] for x in s.p])
        P0 = PP[s.b[0]]; uv, tuv = unwrap(P0, F, ch); W = np.maximum(W, 0); W = W / W.sum(1, keepdims=True)
        bd = np.concatenate([bdist(x[0][s.b[0]], x[1]) for x in s.p]); ao = occl(P0, F, [tree(BODY[s.b[0]], BODYTRI)]); texture(s.name, uv, tuv, F, ao, Z, bd, S, weave, stitch, rl, motif)
        pt = Part(s.name, F, tuv, uv, None, W); pt.pos = lambda b: (PP[b][pt.src], vnormals(PP[b], F)[pt.src]); pt.posf = None; pt.raw = (PP, F); pt.bd = bd; pt.delv = np.zeros(NV, bool); add(pt)
        print('vêtement', s.name, len(P0), len(F), flush=True); return pt

def sides(P, F, W, zs):
    """Pièces de patron : devant / dos, et deux par manche."""
    c = P[F].mean(1); a = np.zeros(len(F), int)
    for s, k in (('L', 2), ('R', 4)):
        w = W[F][..., [BI[x + s] for x in ('uarm', 'farm', 'hand')]].sum(-1).mean(1) > .55; a[w] = k
    z = zs(c); b = 'M1' if P[:, 1].max() > 6.7 else 'F1'; t = armt(c, b)
    for s, k in (('L', 2), ('R', 4)):   # couture de manche : le long du bras
        A_, E_, H2 = (J0[b][BI[x + s]] for x in ('uarm', 'farm', 'hand')); m = a == k; tt = t[m][:, None]; ax = np.where(tt < 1, A_ + (E_ - A_) * np.clip(tt, 0, 1), E_ + (H2 - E_) * (tt - 1)); z[m] = ax[:, 2]
    return a + (c[:, 2] < z)

J0 = {b: joints(BODY[b]) for b in BODY}
arm = lambda W: W[:, [BI[x + s] for s in 'LR' for x in ('uarm', 'farm', 'hand', 'fing1', 'fing2', 'thumb')]].sum(1)
leg = lambda W: W[:, [BI[x + s] for s in 'LR' for x in ('thigh', 'shin', 'foot', 'toe')]].sum(1)
def armt(P, b):
    """Avancée le long du bras : 0 épaule, 1 coude, 2 poignet."""
    r = np.zeros(len(P))
    for s, sg in (('L', 1), ('R', -1)):
        a, e, h = (J0[b][BI[x + s]] for x in ('uarm', 'farm', 'hand')); m = P[:, 0] * sg > 0
        t1 = ((P - a) @ (e - a)) / ((e - a) @ (e - a)); t2 = ((P - e) @ (h - e)) / ((h - e) @ (h - e)); r[m] = np.where(t1 < 1, t1, 1 + np.maximum(t2, 0))[m]
    return r
def halo(W): return (W * 1.0)

def bodice(b0, neckF, neckB, low, sleeve, n=1, off=.07, it=34, cols=None, arm_c=None, strap=None, dep=None):
    """Haut coupé sur le corps. sleeve : None = sans manche (arm_c règle l'emmanchure) ou longueur le long du bras."""
    J = J0[b0]; ny = J[BI['neck']][1]
    def fn(P, W):
        x = abs(P[:, 0]); front = P[:, 2] > .2; f = np.where(front, neckF(x), neckB(x)) - P[:, 1]
        f = np.where(arm(W) > .5, 9, f); f = np.minimum(f, P[:, 1] - low(P[:, 0], P[:, 2]))
        g = np.where(arm(W) > .02, (sleeve - armt(P, b0)) * 1.5, 9) if sleeve else np.minimum(arm_c + max(0, J[BI['uarmL']][0] * 1.06 - arm_c) * ss(J[BI['uarmL']][1] + .1, J[BI['uarmL']][1] - .7, P[:, 1]) + np.maximum(0, J[BI['uarmL']][1] - 1.0 - P[:, 1]) * 2.5 - x, (.5 - arm(W)) * 2)
        g = np.minimum(g, (.35 - W[:, [BI['head']]].sum(1)) * 3); f = np.minimum(f, g)
        if strap: f = np.maximum(f, np.minimum(strap[1] - abs(x - strap[0]), P[:, 1] - (J[BI['uarmL']][1] - strap[2])))
        return f
    A, F = cut(BQ, fn, n, b0); P = {}; bs = [b for b in BODY if b[0] == b0[0]]
    for b in bs: P[b] = fit(A @ (dep[b] if dep else BODY[b]), F, cols[b] if cols else [tree(BODY[b], BODYTRI)], off(A @ BODY[b0]) if callable(off) else off, it)
    W = A @ WB; nb = adj(F, len(W))
    for _ in range(3): W = nb @ W * .6 + W * .4
    return P, F, W

def ring(V, y, na, extra=0, hull=True, ts=None):
    """Tour du corps à la hauteur y (enveloppe convexe : le tissu ne rentre pas dans les creux)."""
    t = ts or tree(V, TORSO); a = np.arange(na) / na * 2 * np.pi; cz = .25; pts = []
    for q in a:
        d = Vector((math.sin(q), 0, math.cos(q))); best = 0
        for sx in (0, .9 * np.sign(math.sin(q)) if abs(math.sin(q)) > .3 else 0):
            o = Vector((sx, y, cz)); h = t.ray_cast(o + d * 3.2, -d, 3.2)
            if h[0] is not None: best = max(best, (h[0] - Vector((0, y, cz))).dot(d))
        pts.append(best)
    r = np.array(pts); p = np.stack([np.sin(a) * r, np.cos(a) * r], 1)
    if hull:   # fonction support -> rayon de l'enveloppe
        dirs = np.stack([np.sin(a), np.cos(a)], 1); sup = (p @ dirs.T).max(0); r = np.array([min(sup[k] / max(dirs[i] @ dirs[k], 1e-3) for k in range(na) if dirs[i] @ dirs[k] > .3) for i in range(na)])
    return np.stack([np.sin(a) * (r + extra), np.full(na, y), cz + np.cos(a) * (r + extra)], 1)

def gridF(na, nh, closed=True):
    F = []
    for j in range(nh - 1):
        for i in range(na if closed else na - 1):
            a, b = j * na + i, j * na + (i + 1) % na; c, d = a + na, b + na; F += [(a, c, d), (a, d, b)]
    return np.array(F)

def skirtW(P, b, y0, spread=1.0):
    """Une jupe suit le bassin, puis de plus en plus les cuisses, un peu les tibias."""
    J = J0[b]; W = np.zeros((len(P), len(BONES))); hy = J[BI['thighL']][1]; ky = J[BI['shinL']][1]; k = ss(hy + .9, hy - 1.6, P[:, 1]) * .92; l = ss(-1.15 * spread, 1.15 * spread, P[:, 0]); back = ss(.6, -.3, P[:, 2]); s = ss(ky + .4, ky - 2.2, P[:, 1]) * (.30 + .45 * back)
    sp_ = ss(hy + .3, hy + 1.6, P[:, 1]) * .5; W[:, BI['spine']] = sp_ * (1 - k); W[:, BI['hips']] = (1 - sp_) * (1 - k)
    for q, w in (('L', l), ('R', 1 - l)): W[:, BI['thigh' + q]] = k * w * (1 - s); W[:, BI['shin' + q]] = k * w * s
    return W

def skirt(bs, yt, yb, na, nh, top, flare, gather=0, ng=0, sim=True, frames=45, stiff=6, bodyoff=.05):
    """Jupe : grille autour du corps, évasée puis drapée."""
    F = gridF(na, nh); R = {}
    for b in bs:
        V = BODY[b]; ts = tree(V, TORSO); a = np.arange(na) / na * 2 * np.pi; rows = []; prev = None
        for j in range(nh):
            t = j / (nh - 1); y = yt + (yb - yt) * t; r = ring(V, y, na, top, ts=ts); q = r - [0, y, .25]; rad = np.hypot(q[:, 0], q[:, 2])
            if prev is not None: rad = np.maximum(rad, prev - .02)
            prev = rad; e = flare(t); g = gather * ss(0, .12, t) * np.sin(a * ng + 1.7 * np.sin(a * 3)) * (1 + .35 * np.sin(a * 5 + 1)); rad = rad + e + g
            rows.append(np.stack([np.sin(a) * rad, np.full(na, y), .25 + np.cos(a) * rad], 1))
        P = np.concatenate(rows)
        if sim: pin = np.zeros(len(P)); pin[:na * 2] = 1; P = drape(P, F, pin, (V, TORSO), frames, stiff)
        P = fit(P, F, [ts], bodyoff, 3, .25, .1); R[b] = P
    return R, F, na

def band(bs, y0, y1, na, off, ts=None, bulge=.05):
    """Ceinture : ruban fermé, bords arrondis."""
    prof = [(0, -.10), (.02, 0), (.5, bulge), (.98, 0), (1, -.10)]; F = gridF(na, len(prof)); R = {}
    for b in bs:
        t = ts[b] if ts else tree(BODY[b], TORSO); R[b] = np.concatenate([ring(BODY[b], y0 + (y1 - y0) * u, na, off + o, ts=t) for u, o in prof])
    return R, F

def bodyW(P, b):
    t = tree(BODY[b], BODYTRI); W = np.zeros((len(P), len(BONES)))
    for i, p in enumerate(P):
        h = t.find_nearest(Vector(p)); W[i] = WB[BODYTRI[h[2]]].mean(0)
    return W
half = lambda P, F: (P[F].mean(1)[:, 2] < .25).astype(int)

def boutons(bs, pts, r=.075):
    """Boutons bombés posés sur le tissu : pts[b] = liste (position, normale)."""
    n = 8; R = {b: [] for b in bs}; F = []
    for b in bs:
        for p, nn in pts[b]:
            nn = nn / np.linalg.norm(nn); x = np.cross([0, 1, 0], nn); x /= np.linalg.norm(x); y = np.cross(nn, x)
            for rr, h in ((1, .0), (.92, .045), (.0, .05)):
                R[b] += [p + (x * math.cos(k / n * 6.2832) + y * math.sin(k / n * 6.2832)) * r * rr + nn * h for k in range(n)]
    for q in range(len(pts[bs[0]])):
        for j in range(2):
            for k in range(n): a, b_ = q * 24 + j * n + k, q * 24 + j * n + (k + 1) % n; F += [(a, b_, b_ + n), (a, b_ + n, a + n)]
    return {b: np.array(R[b]) for b in bs}, np.array(F)

def surf(t, x, y, z=4, dz=-1):
    h = t.ray_cast(Vector((x, y, z)), Vector((0, 0, dz)), 6); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else None

# ============================================================ robes
FB = [b for b in BODY if b[0] == 'F']; YW = 2.45
def robe(name, neckF, neckB, arm_c=None, sleeve=None, skirt_a=None, belt=(.15, .10), strap=None, low=None, bodyoff=.07, S=512, ztop=1, zbot=2, btn=0, bsm=34, motif=None):
    g = Garment(name, FB); P, F, W = bodice('F1', neckF, neckB, low or (lambda x, z: YW - .25 + x * 0), sleeve, 1, bodyoff, bsm, {b: [tree(lisse(b), BODYTRI)] for b in FB}, arm_c=arm_c, strap=strap)
    g.add(P, F, W, ztop, sides(P['F1'], F, W, lambda c: np.full(len(c), .2)))
    if skirt_a: R, FS, na = skirt(FB, **skirt_a); g.add(R, FS, skirtW(R['F1'], 'F1', YW), zbot, half(R['F1'], FS))
    if belt: B, FBx = band(FB, YW - belt[0], YW + belt[0], 56, belt[1]); g.add(B, FBx, bodyW(B['F1'], 'F1'), 3, half(B['F1'], FBx))
    if btn:
        pts = {}
        for b in FB: t = tree(P[b], F); l = [surf(t, 0, y) for y in np.linspace(YW + .55, btn, 5)]; pts[b] = [q for q in l if q]
        k = min(len(v) for v in pts.values()); pts = {b: v[-k:] for b, v in pts.items()}; B, Fb = boutons(FB, pts); g.add(B, Fb, bodyW(B['F1'], 'F1'), 3, 0)
    return g.done(S, motif=motif)

JOBS = {}
# robe du soir : col en V, taille marquée, longue jupe fluide
JOBS['robe_soir'] = lambda: robe('F_robe_soir', lambda x: 4.5 + 1.5 * x, lambda x: 4.35 + 1.4 * x, arm_c=1.16, skirt_a=dict(yt=YW, yb=-7.75, na=112, nh=52, top=.07, flare=lambda t: 1.95 * t ** 1.45, gather=.045, ng=22, frames=42, stiff=5))
# robe d'été : bretelles larges, jupe froncée au genou, petits boutons
JOBS['robe_ete'] = lambda: robe('F_robe_ete', lambda x: np.where(x < .72, 4.72, 4.72 + 6 * (x - .72)), lambda x: np.where(x < .72, 4.75, 4.75 + 6 * (x - .72)), arm_c=1.24, skirt_a=dict(yt=YW, yb=-3.7, na=120, nh=32, top=.08, flare=lambda t: 2.3 * t ** .85, gather=.13, ng=20, frames=30, stiff=30), btn=4.45)
# fourreau de ville : encolure bateau, mancherons, droit au genou
JOBS['robe_droite'] = lambda: robe('F_robe_droite', lambda x: 5.02 + .62 * x, lambda x: 5.12 + .55 * x, arm_c=1.62, skirt_a=dict(yt=YW, yb=-3.35, na=80, nh=26, top=.09, flare=lambda t: .10 * ss(0, .3, np.array(t)) + .10 * t, sim=False, bodyoff=.09), belt=(.10, .10))
# robe bohème : manches longues, grande jupe à mi-mollet
JOBS['robe_boheme'] = lambda: robe('F_robe_boheme', lambda x: 4.75 + 1.3 * x, lambda x: 5.1 + .7 * x, sleeve=1.86, bodyoff=.13, bsm=26, skirt_a=dict(yt=YW, yb=-6.0, na=120, nh=42, top=.09, flare=lambda t: 2.3 * t, gather=.10, ng=18, frames=42, stiff=4), belt=(.20, .23))

# robe noire courte : col montant, épaules dégagées, maille en losanges sur doublure opaque
JOBS['robe_noire'] = lambda: robe('F_robe_noire', lambda x: 5.75 + x * 0, lambda x: 5.55 + x * 0, arm_c=.98, zbot=1, motif='maille', skirt_a=dict(yt=YW, yb=-2.35, na=96, nh=28, top=.08, flare=lambda t: .05 * ss(0, .3, np.array(t)) + .06 * t, sim=False, bodyoff=.085), belt=(.05, .085))
# tee-shirt rentré et short en jean à ourlet effiloché
def jean():
    b0 = 'F1'; J = J0[b0]; hem = J[BI['thighL']][1] - 1.55; tw = J[BI['hips']][1] + 1.25; g = Garment('F_jean', FB); L0 = {b: lisse(b) for b in FB}; cols = {b: [tree(L0[b], BODYTRI)] for b in FB}   # le tissu part d'une surface tendue
    P, F, W = bodice(b0, lambda x: 5.35 + .5 * x, lambda x: 5.6 + .2 * x, lambda x, z: tw - .35 + x * 0, .46, 1, lambda P: .05 + .14 * ss(tw + .1, tw + .9, P[:, 1]), 40, cols, dep=L0); g.add(P, F, W, 1, sides(P[b0], F, W, lambda c: np.full(len(c), .2)))
    fn = lambda P, W: np.minimum(np.minimum(P[:, 1] - hem - .22 * np.clip(abs(P[:, 0]) - .5, 0, 1), tw - P[:, 1]), (.4 - arm(W)) * 6)
    A, Fs = cut(BQ, fn, 1, b0); Q0 = A @ BODY[b0]; ent = np.exp(-(Q0[:, 0] / .55) ** 2) * ss(tw - .7, tw - 1.6, Q0[:, 1])   # coupe droite et ample à l'entrejambe
    R = {b: fit(A @ BODY[b], Fs, [tree(lisse(b), BODYTRI)], .15 + .16 * ent, 26) for b in FB}; Ws = A @ WB; nb = adj(Fs, len(Ws))
    for _ in range(3): Ws = nb @ Ws * .6 + Ws * .4
    c = R[b0][Fs].mean(1); y = fn(A @ BODY[b0], A @ WB)[Fs].mean(1); z = np.where((y < .16) & (c[:, 1] < tw - 1), 3, 2); g.add(R, Fs, Ws, z, sides(R[b0], Fs, Ws, lambda c: np.full(len(c), .15)) + 2 * (c[:, 0] > 0))
    C, Fc = band(FB, tw - .34, tw + .02, 64, .20, {b: tree(R[b], Fs) for b in FB} if False else None); g.add(C, Fc, bodyW(C[b0], b0), 2, half(C[b0], Fc))
    pts = {b: [q for q in [surf(tree(np.concatenate([C[b]]), Fc), 0, tw - .16)] if q] for b in FB}
    if all(pts.values()): B, Fb = boutons(FB, pts, .085); g.add(B, Fb, bodyW(B[b0], b0), 3, 0)
    pt = g.done(512, motif='jean'); return pt
JOBS['jean'] = jean

# ============================================================ dessus : gilets, doudoune, blazer, trench
OUTER = {'M': ['tee', 'chemise', 'raye', 'pull'], 'F': ['tee', 'short', 'tailleur']}
def envelope(b): return [tree(PARTS[f'{b[0]}_{k}'].posf(BODY[b]), PARTS[f'{b[0]}_{k}'].tris0) for k in OUTER[b[0]]]
ENV = {b: envelope(b) for b in BODY}
def noarm(P, F, W): return F[(arm(W)[F] < .3).all(1)]
def envT(b):
    r = []
    for k in OUTER[b[0]]:
        q = PARTS[f'{b[0]}_{k}']; w = np.zeros((q.tris0.max() + 1, len(BONES))); w[q.src] = q.W; P = q.posf(BODY[b]); r.append(tree(P, noarm(P, q.tris0, w)))
    return r
ENVT = {b: envT(b) for b in BODY}
class Multi:
    """Rayon contre plusieurs surfaces : garde le premier contact venant de l'extérieur."""
    def __init__(s, l): s.l = l
    def ray_cast(s, o, d, m):
        r = [h for h in (t.ray_cast(o, d, m) for t in s.l) if h[0] is not None]; return min(r, key=lambda h: h[3]) if r else (None,) * 4

def collar(bs, Pd, Fd, h, spread, a0, na=44, y_off=0, fold=True, ends=.0, lean=.05):
    """Col sculpté autour du cou, de a0 à 2π-a0 (0 = devant)."""
    rows = [(0, 0), (.45, .02), (.9, .06), (1, .13)] + ([(.8, .26), (.35, .42), (-.12, .56)] if fold else [(1.0, .20), (.5, .22), (0, .22)]); R = {}; F = gridF(na, len(rows), False)
    for b in bs:
        nk = J0[b][BI['neck']]; hd = J0[b][BI['head']]; bt = tree(BODY[b], BODYTRI); g = tree(Pd[b], Fd); aa = np.linspace(a0, 2 * np.pi - a0, na); out = []; ax = (hd - nk) / np.linalg.norm(hd - nk)
        bd = border(Fd, len(Pd[b])); bp = Pd[b][np.unique(bd)]; rel = bp - nk; ang = np.arctan2(rel[:, 0], rel[:, 2]) % (2 * np.pi); m = (np.hypot(rel[:, 0], rel[:, 2]) < 1.35) & (bp[:, 1] > nk[1] - 1.6)
        base = []
        for a in aa:
            dd = abs((ang[m] - a + np.pi) % (2 * np.pi) - np.pi); k = np.argsort(dd)[:3]; base.append(bp[m][k].mean(0))
        base = np.array(base)
        for _ in range(4): base[1:-1] = (base[:-2] + base[1:-1] * 2 + base[2:]) / 4
        for u, s_ in rows:
            for i, a in enumerate(aa):
                d = np.array([math.sin(a), 0, math.cos(a)]); front = max(0, math.cos(a)); hh = h * (1 - ends * front); p = base[i] + ax * (hh * u + y_off) + d * (s_ * spread + lean * u)
                out.append(p)
        R[b] = np.array(out)
    return R, F

def cover(name, sx):
    """Repère, sommet par sommet, ce que chaque dessus cache (corps et tenues)."""
    PP, F = PARTS[name].raw; b = sx + '1'; t = tree(PP[b], F); bd = PARTS[name].bd
    def test(P, N):
        r = np.zeros(len(P), bool)
        for i in range(len(P)):
            h = t.ray_cast(Vector(P[i] - N[i] * .02), Vector(N[i]), 1.1)
            if h[0] is not None and bd[F[h[2]]].min() > .22 and np.array(h[1]) @ N[i] > .1: r[i] = True
        return r
    return test

def dessus(sx, quoi):
    bs = [sx + '1', sx + '2']; b0 = bs[0]; J = J0[b0]; ny = J[BI['neck']][1]; hy = J[BI['hips']][1]; H_ = ny - hy; Yw = hy + H_ * (.36 if sx == 'F' else .27); clav = J[BI['clavL']][1]
    cols = {b: ENV[b] for b in bs}
    # gilet de costume
    if quoi == 'gilet': gilet(sx, bs, b0, J, ny, hy, H_, cols)
    elif quoi == 'doudoune': doudoune(sx, bs, b0, J, ny, hy, H_, cols)
    else: manteau(sx, bs, b0, J, ny, hy, H_, cols, Yw, quoi)

def gilet(sx, bs, b0, J, ny, hy, H_, cols):
    yv = hy + H_ * .52; nf = lambda x: yv + 1.95 * x + 0 * x; lowg = lambda x, z: np.where(z > .2, hy - .15 - .42 * np.maximum(0, 1 - abs(abs(x) - .42) / .42), hy + .12)
    P, F, W = bodice(b0, nf, lambda x: ny - .55 + .25 * x, lowg, None, 1, .09, 26, cols, arm_c=1.30 if sx == 'F' else 1.66); g = Garment(f'{sx}_x_gilet', bs); c = P[b0][F].mean(1); zone = np.where(c[:, 2] < .2, 2, 1); g.add(P, F, W, zone, sides(P[b0], F, W, lambda c: np.full(len(c), .2)))
    pts = {}
    for b in bs: t = tree(P[b], F); pts[b] = [surf(t, .06, y) for y in np.linspace(hy + .12, yv - .22, 5)]
    B, Fb = boutons(bs, pts, .07); g.add(B, Fb, bodyW(B[b0], b0), 3, 0); g.done(384)

def doudoune(sx, bs, b0, J, ny, hy, H_, cols):
    """Doudoune sans manches : boudins gonflés, col montant, fermeture."""
    P, F, W = bodice(b0, lambda x: ny - .85 + .55 * x, lambda x: ny - .35 + .2 * x, lambda x, z: hy - .55 + x * 0, None, 1, .16, 26, cols, arm_c=1.42 if sx == 'F' else 1.78); rl = None
    for b in bs:
        nb = adj(F, len(P[b])); N = vnormals(P[b], F)
        for _ in range(8): N = nb @ N
        N /= np.linalg.norm(N, axis=1, keepdims=True); y = P[b][:, 1]; d = bdist(P[b], F); u = (y - (hy - .55)) / .92 % 1; puff = np.sqrt(np.clip(np.sin(np.pi * u), 0, 1)); x = abs(P[b][:, 0]); zip_ = np.where(P[b][:, 2] > .3, ss(.03, .24, x), 1); e = ss(0, .35, d)
        wr = np.sin(P[b][:, 0] * 9 + y * 3) * np.sin(y * 17 + P[b][:, 0] * 4) * .018; P[b] = P[b] + N * ((.05 + puff * .30 + wr) * zip_ * (.25 + .75 * e))[:, None]
        if b == b0: rl = puff * .6
    g = Garment(f'{sx}_x_doudoune', bs); c = P[b0][F].mean(1); zone = np.where((abs(c[:, 0]) < .045) & (c[:, 2] > .3), 3, 1); g.add(P, F, W, zone, sides(P[b0], F, W, lambda c: np.full(len(c), .2)), rl)
    C, Fc = collar(bs, P, F, .68, .34, .10, fold=False, ends=.25, lean=.12); g.add(C, Fc, np.tile(np.eye(len(BONES))[BI['neck']] * .45 + np.eye(len(BONES))[BI['chest']] * .55, (len(C[b0]), 1)), 2, 0); g.done(384, weave=.03)

def manteau(sx, bs, b0, J, ny, hy, H_, cols, Yw, kind):
    """Blazer ouvert et trench ceinturé."""
    if True:
        ybt = hy + H_ * (.33 if kind == 'blazer' else .40); lowy = hy - .75 if kind == 'blazer' else Yw - .30
        gap = lambda x, y: x - np.where(y > ybt, .05 + (y - ybt) * .36, (.03 + np.maximum(0, ybt - y) ** 1.5 * .13) if kind == 'blazer' else .0)
        nk = lambda x: np.where(True, ny + 3, 0) + x * 0
        def fn(P_, W_, b0=b0):
            x = abs(P_[:, 0]); a = arm(W_); f = np.where(P_[:, 2] > .2, np.where(a > .4, 9, gap(x, P_[:, 1])), np.where(a > .4, 9, ny - .42 + .2 * x - P_[:, 1])); f = np.minimum(f, P_[:, 1] - lowy); f = np.minimum(f, np.where(a > .02, (1.90 - armt(P_, b0)) * 1.5, 9)); return np.minimum(f, (.55 - W_[:, BI['neck']] - W_[:, BI['head']] * 2) * 1.5)
        A, F = cut(BQ, fn, 1, b0); W = A @ WB; nb = adj(F, len(W)); P = {}
        for _ in range(3): W = nb @ W * .6 + W * .4
        for b in bs: P[b] = fit(A @ BODY[b], F, cols[b], .11 if kind == 'blazer' else .14, 24)
        g = Garment(f'{sx}_x_{kind}', bs); g.add(P, F, W, 1, sides(P[b0], F, W, lambda c: np.full(len(c), .2)))
        # revers : rubans pliés le long de l'ouverture, avec cran
        n = 26; top = ny - .42; L = {b: [] for b in bs}; prof = [(0, .02), (.12, .10), (.55, .12), (.93, .10), (1, .035)]; wmax = .92 if sx == 'M' else .80
        for b in bs:
            t = Multi([tree(P[b], F)] + ENV[b]); dy = J0[b][BI['neck']][1] - ny
            for sg in (1, -1):
                for u, h in prof:
                    for i in range(n):
                        s_ = i / (n - 1); y = ybt + (top - ybt) * s_; xi = .05 + (y - ybt) * .36 - .015; w = wmax * ss(-.05, .62, s_) * (1 - .42 * ss(.80, .84, s_)) * (1 - .35 * ss(.84, 1, s_)); x = xi + w * u; q = surf(t, sg * x, y + dy * s_ - .10 * u * (1 - s_)); q = q[0] if q is not None else L[b][-1]; L[b].append(q + np.array([0, 0, h]))
            L[b] = np.array(L[b])
        FL = gridF(n, len(prof), False); FL2 = FL[:, ::-1] + n * len(prof); m = L[b0][FL]; nn = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0])[:, 2].sum()
        if nn < 0: FL, FL2 = FL[:, ::-1], FL2[:, ::-1]
        FLa = np.concatenate([FL, FL2]); g.add(L, FLa, bodyW(L[b0], b0), 1, np.r_[np.zeros(len(FL)), np.ones(len(FL2))].astype(int))
        C, Fc = collar(bs, P, F, .34, .58, .50, fold=True, lean=-.02); g.add(C, Fc, np.tile(np.eye(len(BONES))[BI['neck']] * .25 + np.eye(len(BONES))[BI['chest']] * .75, (len(C[b0]), 1)), 1, 0)
        pts = {}
        if kind == 'blazer':
            for b in bs: t = tree(P[b], F); pts[b] = [surf(t, .22, ybt - .12), surf(t, .27, ybt - .85)]
        else:
            na, nh = 90, 26; Fk = gridF(na, nh); R = {}; yb = J[BI['shinL']][1] - .2; gapj = {}
            for b in bs:
                ts = Multi([tree(P[b], noarm(P[b], F, W))] + ENVT[b]); a = np.arange(na) / na * 2 * np.pi; rows = []; prev = None
                for j in range(nh):
                    t = j / (nh - 1); y = Yw + (yb - Yw) * t; r = ring(BODY[b], y, na, .10, ts=ts); q = r - [0, y, .25]; rad = np.hypot(q[:, 0], q[:, 2]); prev = rad = rad if prev is None else np.maximum(rad, prev - .05); rad = rad + .62 * t + .05 * t * np.sin(a * 9 + 1) * (1 + .5 * np.sin(a * 4))
                    # pan droit croisé sur le gauche : marche nette devant
                    ov = ss(.02, .10, (a - .16) % (2 * np.pi)) ; rad = rad + .07 * ss(-.0, .02, .16 - np.minimum(a, 9)) * (a < .16) + .07 * (a > 2 * np.pi - 1.1) * ss(2 * np.pi - 1.1, 2 * np.pi - .7, a); rows.append(np.stack([np.sin(a) * rad, np.full(na, y), .25 + np.cos(a) * rad], 1))
                R[b] = np.concatenate(rows)
            g.add(R, Fk, skirtW(R[b0], b0, Yw, 1.1), 1, half(R[b0], Fk)); tsb = {b: Multi([tree(P[b], noarm(P[b], F, W))] + ENVT[b]) for b in bs}; B, Fx = band(bs, Yw - .22, Yw + .22, 60, .24, tsb); g.add(B, Fx, bodyW(B[b0], b0), 2, half(B[b0], Fx))
            for b in bs: t = Multi([tree(P[b], F), tree(R[b], Fk)]); pts[b] = [surf(t, sg * x, y) for sg in (1, -1) for x, y in ((.42, Yw - .75), (.42, Yw - 1.5), (.50, Yw + .55))]
        for b in bs: pts[b] = [q for q in pts[b]]
        ok = [i for i in range(len(pts[b0])) if all(pts[b][i] is not None for b in bs)]; B, Fb = boutons(bs, {b: [pts[b][i] for i in ok] for b in bs}, .085); g.add(B, Fb, bodyW(B[b0], b0), 3, 0); g.done(384)
for _s in 'MF':
    for _q in OVERS: JOBS[f'{_s}_x_{_q}'] = lambda a=_s, q=_q: dessus(a, q)

# ============================================================ sandales compensées (portées avec les robes)
def sandales():
    J = J0['F1']; gy = PARTS['S_baskets'].posf(BODY['F1'])[:, 1].min(); fy = BODY['F1'][:13380, 1].min(); print('semelle', round(fy - gy, 3))
    foot = lambda W: W[:, [BI[x + s] for s in 'LR' for x in ('foot', 'toe')]].sum(1); fx = J[BI['footL']][0]
    # bride avant, bride cheville
    zmax = BODY['F1'][:13380][:, 2][BODY['F1'][:13380, 1] < fy + .4].max(); zmin = BODY['F1'][:13380][:, 2][BODY['F1'][:13380, 1] < fy + .4].min(); Lz = zmax - zmin; g = Garment('S_sandales', list(BODY))
    for z0, z1, y0, y1 in ((zmin + Lz * .60, zmin + Lz * .77, -9, fy + 1.2), (-9, 9, fy + .98, fy + 1.20), (zmin - 1, zmin + Lz * .13, fy - 1, fy + 1.05)):
        def fn(P, W): return np.minimum(np.minimum(P[:, 2] - z0, z1 - P[:, 2]), np.minimum(np.minimum(P[:, 1] - y0, y1 - P[:, 1]), (foot(W) + W[:, [BI['shinL'], BI['shinR']]].sum(1) - .5) * 2))
        A, F = cut(BQ, fn, 1, 'F1'); P = {b: fit(A @ BODY[b], F, [tree(BODY[b], BODYTRI)], .045, 4, .3, .3) for b in BODY}; g.add(P, F, A @ WB, 1, (P['F1'][F].mean(1)[:, 0] > 0).astype(int))
    n = 28; R = {}
    for b in BODY:
        V = BODY[b][:13380]; f0 = V[:, 1].min(); g0 = PARTS['S_baskets'].posf(BODY[b])[:, 1].min(); out = []
        for sg in (1, -1):
            p = V[(V[:, 1] < f0 + .35) & (V[:, 0] * sg > 0)]; c = (p.max(0) + p.min(0)) / 2; a = np.arange(n) / n * 2 * np.pi; d = np.stack([np.sin(a), np.cos(a)], 1); q = p[:, [0, 2]] - c[[0, 2]]; sup = (q @ d.T).max(0); pts = np.array([min(sup[k] / max(d[i] @ d[k], 1e-3) for k in range(n) if d[i] @ d[k] > .25) for i in range(n)]); xz = d * (pts + .05)[:, None]
            for k, (s_, y) in enumerate(((.02, f0 - .02), (.96, f0 - .02), (1, f0 - .08), (.99, g0 + .06), (.95, g0), (.02, g0))): out.append(np.stack([c[0] + xz[:, 0] * s_, np.full(n, y), c[2] + xz[:, 1] * s_], 1))
        R[b] = np.concatenate(out)
    f = gridF(n, 6); F = np.concatenate([f, f + n * 6]); m = R['F1'][F]; fn_ = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); mid = np.abs(m.mean(1)[:, 1] - (fy - .2)) < .1
    if (fn_ * (m.mean(1) - [0, 0, 0]))[mid & (m.mean(1)[:, 0] > fx)][:, 0].sum() < 0: F = F[:, ::-1]
    W = np.zeros((len(R['F1']), len(BONES)));
    for sg, s in ((1, 'L'), (-1, 'R')): h = R['F1'][:, 0] * sg > 0; k = ss(zmin + Lz * .60, zmin + Lz * .74, R['F1'][:, 2]); W[h, BI['foot' + s]] = (1 - k)[h]; W[h, BI['toe' + s]] = k[h]
    r = np.tile(np.repeat([1, 1, 2, 2, 2], n * 2), 2); g.add(R, F, W, r, np.tile(np.repeat([0, 1, 1, 1, 2], n * 2), 2) + np.repeat([0, 3], n * 10)); g.done(256)
JOBS['S_sandales'] = sandales

# combinaison de plongée : néoprène près du corps, du cou aux poignets et aux chevilles
def limite_plongee(P, W, b):
    J = J0[b]; f = np.minimum(J[BI['neck']][1] + .42 - P[:, 1], (.30 - W[:, BI['head']]) * 3); f = np.where(arm(W) > .5, 9, f)
    f = np.minimum(f, np.where(arm(W) > .02, (1.92 - armt(P, b)) * 1.5, 9)); return np.minimum(f, P[:, 1] - J[BI['footL']][1] - .75)
def plongee(sx):
    b0 = sx + '1'; bs = [b0, sx + '2']; A, F = cut(BQ, lambda P, W: limite_plongee(P, W, b0), 0, b0); P = {}
    for b in bs:
        L = lisse(b, 18); P[b] = A @ (L + vnormals(L, BODYTRI) * .055); nb = adj(F, len(P[b])); e = np.unique(border(F, len(P[b])))
        for _ in range(3): Q = nb @ P[b]; Q[e] = P[b][e]; P[b] = P[b] * .5 + Q * .5
    W = A @ WB; c = P[b0][F].mean(1); wa = arm(W)[F].mean(1) > .5; wl = leg(W)[F].mean(1) > .6; J = J0[b0]; z = np.ones(len(F)); x = abs(c[:, 0]); ys = J[BI['uarmL']][1]
    z[~wa & (c[:, 1] > ys - .95) & (c[:, 1] < ys + 3)] = 2; z[wa & (armt(c, b0) < .42)] = 2; k = J[BI['thighL']][0]; z[wl & (x > k + .38) & (c[:, 1] > J[BI['shinL']][1] - .2)] = 2; z[~wa & (x < .07) & (c[:, 2] > .2) & (c[:, 1] > J[BI['hips']][1] + 1.2)] = 3
    bd = bdist(P[b0], F); g = Garment(sx + '_plongee', bs); g.add(P, F, W, z, sides(P[b0], F, W, lambda c: np.full(len(c), .15)), ss(.35, .0, bd) * .6); g.done(512, .02)
JOBS['M_plongee'] = lambda: plongee('M'); JOBS['F_plongee'] = lambda: plongee('F')

def body_hidden(name):
    """Peau cachée par une robe : supprimée (rien ne perce, rien n'est montré)."""
    PP, F = PARTS[name].raw; t = tree(PP['F1'], F); V = BODY['F1']; N = vnormals(V, BODYTRI); d = PARTS[name].bd; r = np.zeros(NV, bool)
    for i in np.unique(BODYTRI):
        h = t.ray_cast(Vector(V[i] - N[i] * .35), Vector(N[i]), 5)
        if h[0] is not None and np.array(h[1]) @ N[i] > 0 and d[F[h[2]]].min() > .20: r[i] = True
    y = V[:, 1]; hem = PP['F1'][:, 1].min(); l = leg(WB) + WB[:, BI['hips']] > .5; r |= l & (y > hem + .75) & (y < 2.6); return r

# ------------------------------------------------------------ exécution : une tâche par processus, puis assemblage
import pickle, subprocess, time
CACHE = OUT + '/../tools/.tenues'; os.makedirs(CACHE, exist_ok=True)
if os.environ.get('TENUE'):
    k = os.environ['TENUE']; n0 = set(PARTS); t0 = time.time(); JOBS[k](); r = []
    for n in PARTS:
        if n not in n0: q = PARTS[n]; r.append((n, q.src, q.idx, q.uv, q.W, q.bd, q.raw))
    pickle.dump(r, open(f'{CACHE}/{k}.pkl', 'wb')); print(k, round(time.time() - t0), 's'); sys.exit()
todo = [k for k in JOBS if not os.path.exists(f'{CACHE}/{k}.pkl') or 'REFAIRE' in os.environ]; run = []
while todo or run:
    run = [r for r in run if r.poll() is None]
    if todo and len(run) < 4: run.append(subprocess.Popen([sys.executable] + sys.argv, env={**os.environ, 'TENUE': todo.pop(0)}))
    time.sleep(.2)
for k in JOBS:
    for n, src, idx, uv, W, bd, raw in pickle.load(open(f'{CACHE}/{k}.pkl', 'rb')):
        q = Part.__new__(Part); q.name, q.src, q.idx, q.uv, q.W, q.bd, q.raw, q.emo, q.posf, q.delv = n, src, idx, uv, W, bd, raw, None, None, np.zeros(NV, bool)
        q.pos = lambda b, q=q: (q.raw[0][b][q.src], vnormals(q.raw[0][b], q.raw[1])[q.src]); add(q)
