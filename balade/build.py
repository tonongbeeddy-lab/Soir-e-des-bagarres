# Fabrique les personnages du jeu dans Blender et les exporte en GLB (maillage, textures, squelette, animations).
#   blender -b --factory-startup --python build.py -- awa koffi adjo senan
# Base : données CC0 de MakeHuman (voir ../pov3d/fetch_mh.sh). Aucun code MakeHuman n'est exécuté.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'pov3d'))
import mh                      # ajoute aussi numpy / PIL au chemin
import bpy
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

OUT = os.path.join(HERE, 'web', 'assets'); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(HERE, 'tex'); os.makedirs(TMP, exist_ok=True)
rng = np.random.default_rng(5)

# ------------------------------------------------------------------ bruit et couleurs
_PERM = np.random.default_rng(1).random(1 << 16)
def vnoise(P, freq, seed=0):
    q = P * freq + seed * 17.31; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f)
    def h(dx, dy, dz): return _PERM[((i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791) & 0xffff]
    x0 = h(0, 0, 0) * (1 - f[:, 0]) + h(1, 0, 0) * f[:, 0]; x1 = h(0, 1, 0) * (1 - f[:, 0]) + h(1, 1, 0) * f[:, 0]
    x2 = h(0, 0, 1) * (1 - f[:, 0]) + h(1, 0, 1) * f[:, 0]; x3 = h(0, 1, 1) * (1 - f[:, 0]) + h(1, 1, 1) * f[:, 0]
    return (x0 * (1 - f[:, 1]) + x1 * f[:, 1]) * (1 - f[:, 2]) + (x2 * (1 - f[:, 1]) + x3 * f[:, 1]) * f[:, 2]
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(c, col, m): return c + (np.asarray(col, float) - c) * np.asarray(m)[:, None]

# ------------------------------------------------------------------ géométrie
def vnormals(P, faces):
    N = np.zeros_like(P)
    for f in faces:
        p = P[list(f)]; n = np.cross(p[2] - p[0], p[-1] - p[1]) if len(f) == 4 else np.cross(p[1] - p[0], p[2] - p[0])
        N[list(f)] += n
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

def neighbours(nv, faces):
    A = [set() for _ in range(nv)]
    for f in faces:
        for i in range(len(f)): a, b = f[i], f[(i + 1) % len(f)]; A[a].add(b); A[b].add(a)
    return A

def raster(res, P, N, ao, faces, uvs):
    """pour chaque texel : position 3D, normale, occlusion (interpolées)"""
    pos = np.zeros((res, res, 3), np.float32); nor = np.zeros((res, res, 3), np.float32)
    occ = np.ones((res, res), np.float32); msk = np.zeros((res, res), bool)
    for f, uv in zip(faces, uvs):
        for tri in ([0, 1, 2], [0, 2, 3])[:len(f) - 2]:
            u = np.array([uv[k] for k in tri]) * [res, res]; u[:, 1] = res - u[:, 1]; v = [f[k] for k in tri]
            x0, y0 = np.floor(u.min(0) - 1).astype(int); x1, y1 = np.ceil(u.max(0) + 1).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, res - 1), min(y1, res - 1)
            if x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            (ax, ay), (bx, by), (cx, cy) = u
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            a = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; b = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d; c = 1 - a - b
            inside = (a >= -.04) & (b >= -.04) & (c >= -.04)
            if not inside.any(): continue
            yy, xx = (Y[inside] - .5).astype(int), (X[inside] - .5).astype(int)
            w = np.stack([a[inside], b[inside], c[inside]], 1)
            pos[yy, xx] = w @ P[v]; nor[yy, xx] = w @ N[v]; occ[yy, xx] = w @ ao[v]; msk[yy, xx] = True
    return pos, nor, occ, msk

def save_tex(name, col, msk, res, quality=90, alpha=None):
    img = np.zeros((res, res, 3), np.float32); img[msk] = np.clip(col, 0, 1)
    # dilate les bords d'îlots pour éviter les coutures
    m = msk.copy()
    for _ in range(6):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
            sh = np.roll(m, s, ax); new = sh & ~m; img[new] = np.roll(img, s, ax)[new]; m |= new
    img[~m] = col.mean(0)
    p = os.path.join(TMP, name + ('.png' if alpha is not None else '.jpg'))
    im = Image.fromarray((img * 255).astype(np.uint8))
    if alpha is not None:
        a = np.zeros((res, res), np.float32); a[msk] = alpha; im.putalpha(Image.fromarray((a * 255).astype(np.uint8))); im.save(p)
    else: im.save(p, quality=quality)
    return p

def vertex_ao(P, N, faces, extra=()):
    V = [Vector(p) for p in P]; F = [list(f) for f in faces]
    for Q, G in extra:
        o = len(V); V += [Vector(p) for p in Q]; F += [[i + o for i in f] for f in G]
    bvh = BVHTree.FromPolygons(V, F)
    d = rng.normal(size=(40, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    used = sorted({v for f in faces for v in f}); ao = np.ones(len(P))
    for i in used:
        n = N[i]; org = Vector(P[i] + n * .002); hit = 0.; tot = 0.
        for r in d:
            dd = r if r @ n > 0 else -r
            w = dd @ n; tot += w
            h = bvh.ray_cast(org, Vector(dd), .12)
            if h[0] is not None: hit += w * (1 - h[3] / .12)
        ao[i] = 1 - hit / tot
    return np.clip(ao, 0, 1)

# ------------------------------------------------------------------ matériaux et objets
def mat(name, tex=None, col=(1, 1, 1), rough=.6, alpha=False, double=False, spec=.35, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Base Color'].default_value = (*mh.srgb(col), 1)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha:
            gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4
            nt.links.new(t.outputs['Alpha'], gt.inputs[0]); nt.links.new(gt.outputs[0], b.inputs['Alpha'])
    m.blend_method = 'CLIP' if alpha else 'OPAQUE'; m.alpha_threshold = .4
    m.use_backface_culling = not double
    return m

class Char:
    def __init__(self, name, targets, race):
        B = mh.base(); self.name = name
        V = mh.apply_targets(B.V, targets)
        V[:, 1] -= V[B.group_verts('joint-ground')].mean(0)[1]; V[:, 1] += .2       # pieds à 2 cm du sol (semelles)
        J = {g: V[B.group_verts(g)].mean(0) for g in B.G if g.startswith('joint')}
        h = mh.Human.__new__(mh.Human); h.name = name; h.Vmh = V; h.J = J; h.faces = [B.F[i] for i in B.G['body']]
        self.h = h; self.B = B; self.V = V; self.J = J; self.P = mh.to_bl(V); self.race = race
        self.W = json.load(open(os.path.join(mh.D, 'rigs', 'weights.game_engine.json')))['weights']
        self.vw = [dict() for _ in range(len(V))]
        for bn, lst in self.W.items():
            for i, w in lst: self.vw[i][bn] = w
        self.dom = np.array([max(d, key=d.get) if d else '' for d in self.vw])
        self.body_faces = [B.F[i] for i in B.G['body']]
        self.N = vnormals(self.P, self.body_faces)
        self.objs = []
        # squelette (réutilise le générateur : il lui faut un objet « corps » pour les groupes)
        dummy = bpy.data.objects.new(name + '_d', bpy.data.meshes.new(name + '_d')); bpy.context.scene.collection.objects.link(dummy)
        h.body = dummy; dummy.data.from_pydata([(0, 0, 0)] * len(V), [], []); h.build_armature(); bpy.data.objects.remove(dummy)
        self.arm = h.arm; self.arm.name = name + '_rig'
        self.morphs = {}
        def unit(n):
            d = np.zeros_like(V)
            for r, w in race.items():
                i, dd = mh.target(f'expression/units/{r}/{n}'); d[i] += dd * w
            return d
        for k, lst in {'cligne': [('eye-left-closure', 1), ('eye-right-closure', 1)],
                       'sourire': [('mouth-corner-puller', .8), ('mouth-elevation', .2)]}.items():
            self.morphs[k] = mh.to_bl(V + sum(unit(n) * w for n, w in lst)) - self.P

    def J_(self, n): return mh.to_bl(self.J[n])

    def mesh(self, nm, P, faces, uvs, material, weights, morphs=None):
        """P : sommets (k,3) ; faces : indices locaux ; uvs : par coin ; weights : liste de dicts par sommet"""
        me = bpy.data.meshes.new(self.name + '_' + nm); me.from_pydata(np.asarray(P).tolist(), [], [list(f) for f in faces])
        uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', np.array([c for u in uvs for c in u], np.float32).ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(faces)); me.materials.append(material)
        ob = bpy.data.objects.new(self.name + '_' + nm, me); bpy.context.scene.collection.objects.link(ob)
        groups = {}
        for i, d in enumerate(weights):
            for bn, w in d.items():
                if bn not in groups: groups[bn] = ob.vertex_groups.new(name=bn)
                groups[bn].add([i], w, 'REPLACE')
        if morphs:
            ob.shape_key_add(name='Basis', from_mix=False)
            for k, D in morphs.items():
                sk = ob.shape_key_add(name=k, from_mix=False); sk.data.foreach_set('co', (np.asarray(P) + D).astype(np.float32).ravel())
        am = ob.modifiers.new('squelette', 'ARMATURE'); am.object = self.arm; ob.parent = self.arm
        self.objs.append(ob); return ob

    def subset(self, faces_idx):
        """extrait des faces MakeHuman : (indices de sommets d'origine, faces locales, uvs)"""
        B = self.B; used = sorted({v for i in faces_idx for v in B.F[i]}); rm = {v: k for k, v in enumerate(used)}
        F = [[rm[v] for v in B.F[i]] for i in faces_idx]
        U = [[B.VT[t] for t in B.FT[i]] for i in faces_idx]
        return np.array(used), F, U

# ------------------------------------------------------------------ peau
def paint_skin(c, spec, hairfn):
    B = c.B; res = 2048
    idx = c.body_fidx; F = [B.F[i] for i in idx]; U = [[B.VT[t] for t in B.FT[i]] for i in idx]
    ao = vertex_ao(c.P, c.N, c.body_faces)
    # creux (narines, lèvres, plis) : écart au voisinage
    A = neighbours(len(c.P), c.body_faces); cav = np.zeros(len(c.P))
    for i in range(len(c.P)):
        if A[i]: cav[i] = (c.P[list(A[i])].mean(0) - c.P[i]) @ c.N[i]
    ao = ao * (1 - np.clip(cav * 140, -.06, .35))
    pos, nor, occ, msk = raster(res, c.P, c.N, ao, F, U)
    P = pos[msk].astype(np.float64); O = occ[msk]
    M = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) / mh.S              # retour en repère MakeHuman
    base = np.array(spec['skin'], float)
    col = np.tile(base, (len(P), 1))
    col *= (1 + (vnoise(P, 45) - .5) * .13 + (vnoise(P, 260, 2) - .5) * .09 + (vnoise(P, 900, 3) - .5) * .10)[:, None]
    J = c.J
    def mask(f):
        im = np.asarray(Image.open(os.path.join(mh.D, 'textures', f)).convert('L').resize((res, res)), np.float32) / 255
        return im[msk]
    eyeL, eyeR = J['joint-l-eye'], J['joint-r-eye']; mouth = None
    lips = mask('mpfb_lips.jpg'); mouth = M[lips > .5].mean(0); c.mouth = mouth
    def blob(p, rx, ry, rz): return np.exp(-(((M[:, 0] - p[0]) / rx) ** 2 + ((M[:, 1] - p[1]) / ry) ** 2 + ((M[:, 2] - p[2]) / rz) ** 2))
    warm = base * [1.1, .82, .8]
    for s, e in ((1, eyeL), (-1, eyeR)):
        col = lerp(col, warm, .45 * blob(e + [s * .12, -.5, .1], .28, .24, .4))           # joues
        col = lerp(col, base * [.72, .66, .66], .35 * blob(e + [0, -.08, .12], .22, .14, .25))  # cernes, paupières
    col = lerp(col, warm, .4 * blob((0, mouth[1] + .45, mouth[2] + .12), .16, .14, .2))     # bout du nez
    # paumes et doigts plus clairs
    palm = base * [1.22, 1.12, 1.06]
    near = np.zeros(len(P), bool)
    wl, wr = c.J_('joint-l-hand'), c.J_('joint-r-hand')
    near = (np.linalg.norm(P - wl, axis=1) < .2) | (np.linalg.norm(P - wr, axis=1) < .2)
    nrm = nor[msk]
    col = lerp(col, palm, near * sstep(.1, .7, nrm[:, 1]) * spec.get('palm', .7))
    col = lerp(col, spec['lip'], sstep(.15, .8, lips) * (.82 + .18 * vnoise(P * [3, 1, 1], 500)))
    col = lerp(col, (.12, .03, .03), mask('mpfb_inside-mouth.jpg'))
    col = lerp(col, base * .55, mask('mpfb_eyelids.jpg') * .35)
    col = lerp(col, base * [1.15, .92, .9], mask('mpfb_fingernails.jpg') * .7)
    col = lerp(col, base * .7, mask('mpfb_aureolae.jpg') * .5)
    # sourcils peints poil par poil
    hair = np.array(spec['hair'], float)
    for s, e in ((1, eyeL), (-1, eyeR)):
        t = np.clip((s * (M[:, 0] - e[0]) + .2) / .5, 0, 1)
        yb = e[1] + .165 + spec.get('brow_arch', .055) * np.sin(t * math.pi * .85) - .035 * t
        th = spec.get('brow', .042) * (1.15 - .7 * t)
        d = np.abs(M[:, 1] - yb) / th
        m = (1 - sstep(.5, 1.35, d)) * sstep(-.24, -.14, s * (M[:, 0] - e[0])) * (1 - sstep(.27, .36, s * (M[:, 0] - e[0]))) * (M[:, 2] > e[2] - .1)
        strands = vnoise(np.stack([(M[:, 0] - s * M[:, 1] * .9) * 9, (M[:, 1] + s * M[:, 0] * .5) * 1.6, M[:, 2]], 1), 9)
        col = lerp(col, hair, m * np.clip(1.9 * strands - .25, 0, 1) * .85)
        # ligne des cils sur le bord des paupières
        col = lerp(col, (.08, .05, .04), .8 * blob(e + [0, .075, .2], .17, .028, .12))
    # cheveux ras sous la coiffure
    C = c.h.head_center(); u = M - C; r = np.linalg.norm(u, axis=1); u /= r[:, None]
    jit = np.stack([vnoise(M, 7, 4) - .5, vnoise(M, 7, 5) - .5, vnoise(M, 7, 6) - .5], 1) * .09
    hm = hairfn(u + jit) & (r < 2.0) & (M[:, 1] > J['joint-neck'][1] + .25)
    col = lerp(col, hair * .8, hm * (.75 + .25 * vnoise(M, 30, 8)) * spec.get('scalp', 1.0))
    if spec.get('beard'):
        my = mouth[1]
        jaw = sstep(my + .25, my + .02, M[:, 1]) * sstep(my - .85, my - .6, M[:, 1]) * sstep(mouth[2] - .95, mouth[2] - .5, M[:, 2])
        stache = blob(mouth + [0, .14, 0], .28, .07, .3)
        bm = np.clip(jaw + stache, 0, 1) * (1 - sstep(.05, .5, lips))
        col = lerp(col, spec.get('beard_col', hair), bm * np.clip(vnoise(M, 62, 9) * 1.3 - .1, 0, 1) * (.8 + .3 * vnoise(M, 9, 10)) * spec['beard'])
    if spec.get('age'):
        wr_ = np.zeros(len(P))
        for yy in (.62, .75, .88):
            wr_ += np.exp(-((M[:, 1] - (eyeL[1] + yy) - .02 * np.sin(M[:, 0] * 8)) / .018) ** 2) * (np.abs(M[:, 0]) < .45) * (M[:, 2] > eyeL[2])
        for s, e in ((1, eyeL), (-1, eyeR)):
            d = np.abs((M[:, 0] - s * mouth[0] - s * .3) - s * s * (mouth[1] + .2 - M[:, 1]) * .5)
            wr_ += np.exp(-(d / .025) ** 2) * sstep(mouth[1] - .15, mouth[1], M[:, 1]) * (1 - sstep(mouth[1] + .3, mouth[1] + .45, M[:, 1])) * (s * M[:, 0] > 0) * (M[:, 2] > mouth[2] - .4)
        col = lerp(col, base * .6, np.clip(wr_, 0, 1) * spec['age'] * .5)
    col *= (.45 + .55 * O ** 1.2)[:, None]
    return save_tex(c.name + '_peau', col, msk, res, 88)

# ------------------------------------------------------------------ vêtements
def arm_t(c, side):
    """abscisse le long du bras : 0 = épaule, 1 = coude, 2 = poignet"""
    s = c.J_(f'joint-{side}-shoulder'); e = c.J_(f'joint-{side}-elbow'); w = c.J_(f'joint-{side}-hand')
    u = c.P - s; l1 = np.linalg.norm(e - s); t = u @ (e - s) / l1 ** 2
    l2 = np.linalg.norm(w - e); t2 = (c.P - e) @ (w - e) / l2 ** 2
    return np.where(t < 1, t, 1 + np.maximum(t2, 0)), (s, e, w)

def top_region(c, spec, shrink=0.):
    """sommets couverts par le haut ; renvoie (masque, fonction de rabattement)"""
    neck = c.J_('joint-neck')[2] + spec.get('neck', -.005) - shrink
    hem = c.J_('joint-pelvis')[2] + spec.get('hem', .02) + shrink
    sl = spec.get('sleeve', .7) - shrink * 4
    dom = c.dom[:len(c.P)]
    tor = np.isin(dom, ['spine_01', 'spine_02', 'spine_03', 'pelvis', 'thigh_l', 'thigh_r', 'clavicle_l', 'clavicle_r', 'neck_01'])
    z = c.P[:, 2]; inside = tor & (z <= neck) & (z >= hem)
    T = {}
    for s in 'lr':
        t, J = arm_t(c, s); T[s] = (t, J)
        am = np.isin(dom, [f'upperarm_{s}', f'lowerarm_{s}'])
        inside |= am & (t <= sl) & (z <= neck)
    def clamp(Q, ids):
        Q = Q.copy()
        for k, i in enumerate(ids):
            if inside[i]: continue
            d = dom[i]
            if d.startswith(('upperarm', 'lowerarm', 'hand')):
                t, (s_, e, w) = T[d[-1]]
                if t[i] > sl:
                    a, b = (s_, e) if sl <= 1 else (e, w); ax = (b - a) / np.linalg.norm(b - a)
                    Q[k] -= ax * (t[i] - min(sl, 2)) * np.linalg.norm(b - a) * (1 if t[i] - sl < .6 else .3)
            Q[k, 2] = min(max(Q[k, 2], hem), neck)
        return Q
    return inside, clamp

def band_region(c, z0, z1, bones):
    dom = c.dom[:len(c.P)]; z = c.P[:, 2]
    inside = np.isin(dom, bones) & (z >= z0) & (z <= z1)
    def clamp(Q, ids):
        Q = Q.copy(); Q[:, 2] = np.clip(Q[:, 2], z0, z1); return Q
    return inside, clamp

def garment(c, nm, inside, clamp, off, smooth, tex_fn, rough=.85, flare=0.):
    B = c.B
    fidx = [i for i in B.G['body'] if any(inside[v] for v in B.F[i])]
    fidx = [i for i in fidx if sum(inside[v] for v in B.F[i]) >= 2]
    ids, F, U = c.subset(fidx)
    Q = clamp(c.P[ids], ids)
    N = c.N[ids]
    A = neighbours(len(ids), F)
    edge = {}
    for f in F:
        for k in range(len(f)):
            e = tuple(sorted((f[k], f[(k + 1) % len(f)]))); edge[e] = edge.get(e, 0) + 1
    border = {v for e, n in edge.items() if n == 1 for v in e}
    R = Q + N * off
    for it in range(smooth):
        S = R.copy()
        for k in range(len(R)):
            if k in border or not A[k]: continue
            S[k] = R[k] * .4 + R[list(A[k])].mean(0) * .6
        # jamais sous la peau
        d = ((S - Q) * N).sum(1)
        low = d < off * .8
        for k in border: low[k] = False
        S[low] += N[low] * (off * .8 - d[low])[:, None]
        R = S
    if flare:
        z0, z1 = R[:, 2].min(), R[:, 2].max()
        R = R + N * [1, 1, 0] * (flare * sstep(z1 - (z1 - z0) * .5, z0, R[:, 2]))[:, None]
    # plis du tissu
    fold = (vnoise(R * [1, 1, 3.2], 16, 11) - .5) * .009 + (vnoise(R, 40, 12) - .5) * .003
    R = R + N * fold[:, None]
    Nn = vnormals(R, F)
    ao = vertex_ao(R, Nn, F)
    res = 1024
    pos, nor, occ, msk = raster(res, R, Nn, ao, F, U)
    P = pos[msk].astype(np.float64); col = tex_fn(P, nor[msk])
    col = col * (.5 + .5 * occ[msk] ** 1.1)[:, None] * (1 + (vnoise(P, 500, 13) - .5) * .16)[:, None]
    tex = save_tex(f'{c.name}_{nm}', col, msk, res, 88)
    w = [c.vw[i] for i in ids]
    c.mesh(nm, R, F, U, mat(f'{c.name}_{nm}', tex, rough=rough, double=True, spec=.2), w)
    return R, F

def skirt(c, nm, length, flare, tex_fn, base=.016):
    """pagne / robe : tube lissé qui suit les hanches jusqu'au bas, pondéré bassin -> cuisses"""
    top = c.J_('joint-pelvis')[2] + .09
    bot = top - length
    body = c.P[:13380]
    arms = np.array([str(d).startswith(('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')) for d in c.dom[:13380]])
    body = body[~arms]
    NA, NR = 48, 26
    cy = body[np.abs(body[:, 2] - top + .12) < .06][:, 1].mean()
    rad = np.zeros((NR, NA))
    for j in range(NR):
        z = top + (bot - top) * j / (NR - 1)
        sl = body[np.abs(body[:, 2] - z) < .025]
        ang = np.arctan2(sl[:, 0], -(sl[:, 1] - cy)); r = np.hypot(sl[:, 0], sl[:, 1] - cy)
        for a in range(NA):
            th = -math.pi + 2 * math.pi * a / NA
            d = np.cos(ang - th)
            rad[j, a] = max((r * d).max(), .05) if len(r) else .1
    for j in range(1, NR): rad[j] = np.maximum(rad[j], rad[j - 1] * .985)
    for _ in range(3): rad = (np.roll(rad, 1, 1) + rad * 2 + np.roll(rad, -1, 1)) / 4
    P, W, F, U = [], [], [], []
    hipz = c.J_('joint-l-upper-leg')[2]; knee = c.J_('joint-l-knee')[2]
    for j in range(NR):
        t = j / (NR - 1); z = top + (bot - top) * t
        for a in range(NA):
            th = -math.pi + 2 * math.pi * a / NA
            r = rad[j, a] + base * (.4 + .6 * min(1, t * 3)) + flare * t ** 1.5 + .012 * t * math.sin(a * 11 * 2 * math.pi / NA) + .004 * math.sin(a * 2.3 + j)
            x = math.sin(th) * r; y = cy - math.cos(th) * r
            P.append((x, y, z))
            down = min(max((hipz + .03 - z) / .2, 0), 1); side = min(max(x / .09 * .5 + .5, 0), 1)
            low = min(max((knee + .05 - z) / .2, 0), 1)
            d = {'pelvis': 1 - down * .9, 'thigh_l': down * .9 * side * (1 - low * .6), 'thigh_r': down * .9 * (1 - side) * (1 - low * .6),
                 'calf_l': down * .9 * side * low * .6, 'calf_r': down * .9 * (1 - side) * low * .6}
            W.append({k: v for k, v in d.items() if v > .002})
    P = np.array(P)
    for j in range(NR - 1):
        for a in range(NA):
            F.append([j * NA + a, (j + 1) * NA + a, (j + 1) * NA + (a + 1) % NA, j * NA + (a + 1) % NA])
            u0, u1 = a / NA, (a + 1) / NA; v0, v1 = 1 - j / (NR - 1), 1 - (j + 1) / (NR - 1)
            U.append([(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    N = vnormals(P, F)
    res = 1024
    pos, nor, occ, msk = raster(res, P, N, np.ones(len(P)), F, U)
    Q = pos[msk].astype(np.float64); col = tex_fn(Q, nor[msk])
    ang = np.arctan2(Q[:, 0], -(Q[:, 1] - cy))
    pli = .86 + .14 * np.sin(ang * 11 + vnoise(Q, 6) * 3) * sstep(top, bot, Q[:, 2])
    col = col * (pli * (1 + (vnoise(Q, 500, 13) - .5) * .16))[:, None]
    tex = save_tex(f'{c.name}_{nm}', col, msk, res, 88)
    c.mesh(nm, P, F, U, mat(f'{c.name}_{nm}', tex, rough=.8, double=True, spec=.2), W)

def shoes(c, col, sole=(.9, .9, .88), rough=.45, nom='chaussure', haut=-.012):
    """chaussures : coques lissées autour des pieds"""
    for side, sg in (('l', 1), ('r', -1)):
        ankle = c.J_(f'joint-{side}-ankle')
        body = c.P[:13380]
        m = (body[:, 2] < ankle[2] + max(.02, haut)) & (body[:, 0] * sg > 0)
        ft = body[m]
        y0, y1 = ft[:, 1].max() + .004, ft[:, 1].min() - .006
        NS, NA = 22, 24
        rings = []
        for j in range(NS):
            t = j / (NS - 1); y = y0 + (y1 - y0) * t
            sl = ft[np.abs(ft[:, 1] - min(max(y, ft[:, 1].min() + .008), ft[:, 1].max() - .008)) < .018]
            xa, xb = sl[:, 0].min(), sl[:, 0].max()
            zt = min(sl[:, 2].max(), ankle[2] + haut)
            rings.append([(xa + xb) / 2, y, (xb - xa) / 2 + .0025, zt * (1 - .18 * sstep(.45, 1, t)) + .005])
        R = np.array(rings)
        for _ in range(2): R[1:-1, [0, 2, 3]] = (R[:-2, [0, 2, 3]] + 2 * R[1:-1, [0, 2, 3]] + R[2:, [0, 2, 3]]) / 4
        P, W, F, U = [], [], [], []
        ball = c.J_(f'joint-{side}-foot-1')[1] if f'joint-{side}-foot-1' in c.J else y1 + .07
        for j in range(NS):
            cx, y, w, zt = R[j]
            t = j / (NS - 1)
            endk = min(1., math.sin(math.pi * min(max(t * .9 + .05, 0), 1)) * 2.2) ** .5
            for a in range(NA):
                th = 2 * math.pi * a / NA
                x = cx + math.cos(th) * w * endk * (abs(math.cos(th)) ** -.18 if abs(math.cos(th)) > .3 else 1.24)
                s = math.sin(th)
                z = max(.001, zt * .45 + s * zt * .55 * (endk if s > 0 else 1.2))
                z = min(z, zt * (.55 + .45 * endk))
                P.append((x, y, z))
                k = min(max((ball + .03 - y) / .06, 0), 1)
                W.append({kk: v for kk, v in {f'foot_{side}': 1 - k, f'ball_{side}': k}.items() if v > 0})
        P = np.array(P)
        for j in range(NS - 1):
            for a in range(NA):
                F.append([j * NA + a, j * NA + (a + 1) % NA, (j + 1) * NA + (a + 1) % NA, (j + 1) * NA + a])
                u0, u1 = a / NA, (a + 1) / NA; v0, v1 = j / NS, (j + 1) / NS
                U.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        F.append(list(range(NA))[::-1]); U.append([(.5, .99)] * NA)
        F.append([(NS - 1) * NA + a for a in range(NA)]); U.append([(.5, .99)] * NA)
        res = 256
        img = np.zeros((res, res, 3))
        for px in range(res):
            a = px / res * 2 * math.pi; s = math.sin(a)
            img[:, px] = sole if s < -.55 else col
        img += (np.random.default_rng(2).random((res, res, 1)) - .5) * .06
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TMP, f'{c.name}_{nom}.jpg'), quality=90)
        c.mesh(f'{nom}_{side}', P, F, U, mat(f'{c.name}_{nom}_{side}', os.path.join(TMP, f'{c.name}_{nom}.jpg'), rough=rough), W)

# ---- motifs de tissu (calculés dans l'espace, donc sans étirement)
def cyl(P): return np.stack([np.arctan2(P[:, 0], P[:, 1]) * .17, P[:, 2]], 1)
def plain(col): return lambda P, N: np.tile(np.array(col, float), (len(P), 1)) * (1 + (vnoise(P, 30, 21) - .5) * .12)[:, None]
def wax(bg, c1, c2, scale=.11):
    def f(P, N):
        q = cyl(P) / scale; row = np.floor(q[:, 1]); q[:, 0] += .5 * (row % 2)
        d = q - np.floor(q) - .5; r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0])
        col = np.tile(np.array(bg, float), (len(P), 1))
        petal = r < .36 + .08 * np.cos(a * 8)
        col = lerp(col, c1, petal * 1.0); col = lerp(col, bg, (r < .25) * 1.0); col = lerp(col, c2, (r < .18 + .04 * np.cos(a * 6)) * 1.0)
        col = lerp(col, (.95, .92, .82), (r < .06) * 1.0); col = lerp(col, (.95, .92, .82), (np.abs(r - .47) < .025) * 1.0)
        dots = np.hypot(np.abs(d[:, 0]) - .5, np.abs(d[:, 1]) - .5) < .13
        col = lerp(col, c2, dots * 1.0)
        return col * (.93 + .1 * vnoise(P, 90, 22))[:, None]
    return f
def stripes(a, b, w=.012):
    def f(P, N):
        s = (np.floor(P[:, 0] / w) % 3 == 0)
        return lerp(np.tile(np.array(a, float), (len(P), 1)), b, s * 1.0)
    return f
def denim(col=(.17, .25, .40)):
    def f(P, N):
        c = np.tile(np.array(col, float), (len(P), 1))
        c *= (1 + (vnoise(P * [1, 1, .2], 350, 23) - .5) * .3 + (vnoise(P, 8, 24) - .5) * .25)[:, None]
        wear = np.exp(-((P[:, 2] - .72) / .16) ** 2) * sstep(.3, .9, -N[:, 1])
        return lerp(c, (.55, .62, .74), wear * .35)
    return f
def brode(base, gold, c):
    neck = c.J_('joint-neck')[2] - .03
    def f(P, N):
        col = plain(base)(P, N)
        d = np.hypot(P[:, 0] * 1.6, np.minimum(P[:, 2] - neck, 0) * .55)
        front = (P[:, 1] < 0) & (N[:, 1] < -.2)
        band = front & (d < .13) & ((np.abs((d * 90) % 2 - 1) < .45) | (vnoise(P, 160, 25) > .62))
        return lerp(col, gold, band * .9)
    return f

# ------------------------------------------------------------------ coiffures
def tube(c, paths, radius, nside, tex, rough, name, bone_w):
    P, F, U, W = [], [], [], []
    for path, rad in paths:
        o = len(P); n = len(path); L = 0
        for i, p in enumerate(path):
            t = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-12
            a = np.cross(t, [0, 0, 1.] if abs(t[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(t, a)
            if i: L += np.linalg.norm(path[i] - path[i - 1])
            r = rad * min(1, .35 + .3 * i) * (1 if i < n - 3 else max(.25, (n - 1 - i) / 3)) * (1 + .09 * math.sin(L * 700))
            for k in range(nside + 1):
                th = 2 * math.pi * k / nside
                P.append(p + (a * math.cos(th) + b * math.sin(th)) * r); W.append(bone_w(p))
        L = 0
        for i in range(n - 1):
            L2 = L + np.linalg.norm(path[i + 1] - path[i])
            for k in range(nside):
                s = nside + 1
                F.append([o + i * s + k, o + i * s + k + 1, o + (i + 1) * s + k + 1, o + (i + 1) * s + k])
                U.append([(k / nside, L * 14), ((k + 1) / nside, L * 14), ((k + 1) / nside, L2 * 14), (k / nside, L2 * 14)])
            L = L2
    c.mesh(name, np.array(P), F, U, mat(f'{c.name}_{name}', tex, rough=rough, spec=.4), W)

def braid_tex(c, col):
    res = 128; y, x = np.mgrid[0:res, 0:res] / res
    w = np.abs(np.sin(2 * math.pi * (y * 3 + np.abs(((x * 3) % 1) - .5))))
    v = .45 + .75 * w ** .7 + (np.random.default_rng(3).random((res, res)) - .5) * .25
    im = np.clip(np.array(col)[None, None, :] * v[..., None], 0, 1)
    p = os.path.join(TMP, c.name + '_tresse.jpg'); Image.fromarray((im * 255).astype(np.uint8)).save(p, quality=90); return p

def braids(c, col, keep, n=150, length=(.26, .36)):
    """tresses fines : partent du cuir chevelu, filent vers l'arrière et tombent"""
    h = c.h; C = h.head_center(); Cb = mh.to_bl(C)
    cand = h.scalp_points(2500, keep, 7)
    roots = [cand[0]]
    d2 = ((cand - cand[0]) ** 2).sum(1)
    for _ in range(n - 1):                                 # répartition régulière
        i = int(np.argmax(d2)); roots.append(cand[i]); d2 = np.minimum(d2, ((cand - cand[i]) ** 2).sum(1))
    paths = []; g = np.random.default_rng(12)
    neck_z = c.J_('joint-neck')[2]
    back_y = c.P[:13380][np.abs(c.P[:13380, 2] - (neck_z - .1)) < .05][:, 1].max() + .025
    for p in roots:
        u = (p - C) / np.linalg.norm(p - C)
        # direction d'arrivée : bas de l'arrière du crâne, réparti selon le côté
        side = u[0] * .75 + g.normal(0, .12)
        end = np.array([side, -.42 + g.normal(0, .04), -.82]); end /= np.linalg.norm(end)
        om = math.acos(np.clip(u @ end, -1, 1)); pts = []
        k1 = max(3, int(om * 6))
        for i in range(k1):
            t = i / k1
            d = (math.sin((1 - t) * om) * u + math.sin(t * om) * end) / math.sin(om) if om > 1e-3 else u
            rr = h.head_r(d[None])[0] + .012 + .075 * math.sin(math.pi * min(t * 1.1, 1) / 2) * (.55 + .45 * g.random())
            pts.append(mh.to_bl(C + d * rr))
        q = pts[-1] if len(pts) else mh.to_bl(p)
        L = g.uniform(*length); k2 = 9
        for i in range(1, k2):
            t = i / (k2 - 1)
            x = q[0] * (1 + .25 * t) + .008 * math.sin(t * 4 + side * 9)
            z = q[2] - L * t
            y = q[1] + .03 * math.sin(t * 2.2)
            if z < neck_z + .03: y = max(y, back_y - .02 + abs(x) * -.15 + g.random() * .004)
            pts.append(np.array([x, y, z]))
        paths.append((np.array(pts), .0052 + g.random() * .0012))
    def bw(p):
        k = min(max((neck_z + .02 - p[2]) / .14, 0), 1)
        return {kk: v for kk, v in {'head': 1 - k, 'spine_03': k}.items() if v > 0}
    tube(c, paths, .006, 5, braid_tex(c, col), .5, 'tresses', bw)

def short_hair(c, col, keep, thick=.011, layers=5, density=.55, name='cheveux', res=1024):
    """cheveux courts crépus : couches successives de plus en plus ajourées"""
    B = c.B; C = mh.to_bl(c.h.head_center())
    fidx = []
    for i in B.G['body']:
        m = c.V[B.F[i]].mean(0); u = m - c.h.head_center(); r = np.linalg.norm(u)
        if r < 2.0 and m[1] > c.J['joint-neck'][1] + .25 and keep((u / r)): fidx.append(i)
    ids, F, U = c.subset(fidx); Q = c.P[ids]; N = c.N[ids]
    pos, nor, occ, msk = raster(res, Q, N, np.ones(len(Q)), F, U)
    P = pos[msk].astype(np.float64)
    curl = vnoise(P, 430, 31) * .6 + vnoise(P, 900, 32) * .4
    clump = vnoise(P, 90, 33)
    allP, allF, allU, allW = [], [], [], []
    mats = []
    for k in range(layers):
        t = (k + 1) / layers
        a = (curl + (clump - .5) * .25 > (.5 + (1 - density) * .3 * t + .1 * t)).astype(np.float32)
        colr = np.array(col) * (.6 + .9 * t) * (.7 + .6 * vnoise(P, 250, 34))[:, None]
        tex = save_tex(f'{c.name}_{name}{k}', colr, msk, res, alpha=a)
        Rv = Q + N * (.0015 + thick * t)
        c.mesh(f'{name}{k}', Rv, F, U, mat(f'{c.name}_{name}{k}', tex, rough=.75, alpha=True, double=True, spec=.15), [{'head': 1.0}] * len(ids))

def headwrap(c, tex_fn):
    """foulard noué : calotte gonflée sur le crâne + nœud"""
    h = c.h; C = h.head_center()
    n = np.array([0, 1, -.55]); n /= np.linalg.norm(n); a = np.cross(n, [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
    NU, NV = 64, 22; vmax = math.acos(-.05)
    P, F, U = [], [], []
    for j in range(NV + 1):
        t = j / NV; th = vmax * t
        for i in range(NU):
            ph = 2 * math.pi * i / NU
            d = n * math.cos(th) + (a * math.cos(ph) + b * math.sin(ph)) * math.sin(th)
            r = h.head_r(d[None])[0] + .06 + .30 * max(0, math.cos(th * 1.15)) ** .7 + .035 * math.sin(ph * 7 + th * 9) * math.sin(math.pi * t) + .03 * math.sin(th * 14) * math.sin(math.pi * t)
            P.append(mh.to_bl(C + d * r))
    P = np.array(P)
    for j in range(NV):
        for i in range(NU):
            F.append([j * NU + i, (j + 1) * NU + i, (j + 1) * NU + (i + 1) % NU, j * NU + (i + 1) % NU])
            u0, u1 = i / NU, (i + 1) / NU
            U.append([(u0, 1 - j / NV * .7), (u0, 1 - (j + 1) / NV * .7), (u1, 1 - (j + 1) / NV * .7), (u1, 1 - j / NV * .7)])
    # nœud sur le dessus
    top = mh.to_bl(C + n * (h.head_r(n[None])[0] + .36))
    for kx, sx in ((-1, .055), (1, .055), (0, .035)):
        o = len(P); ctr = top + np.array([kx * .05, -.02, .012 if kx else .01])
        nu, nv = 16, 10; pts = []
        for j in range(nv + 1):
            th = math.pi * j / nv
            for i in range(nu):
                ph = 2 * math.pi * i / nu
                v = np.array([math.sin(th) * math.cos(ph) * sx, math.sin(th) * math.sin(ph) * .03, math.cos(th) * (.028 if kx else .035)])
                if kx: v = np.array([v[0], v[1], v[2] + v[0] * kx * .5])
                pts.append(ctr + v * (1 + .12 * math.sin(ph * 5)))
        P = np.vstack([P, pts])
        for j in range(nv):
            for i in range(nu):
                F.append([o + j * nu + i, o + (j + 1) * nu + i, o + (j + 1) * nu + (i + 1) % nu, o + j * nu + (i + 1) % nu])
                U.append([(i / nu, .28 - j / nv * .28), (i / nu, .28 - (j + 1) / nv * .28), ((i + 1) / nu, .28 - (j + 1) / nv * .28), ((i + 1) / nu, .28 - j / nv * .28)])
    N = vnormals(P, F); ao = vertex_ao(P, N, F)
    res = 1024
    pos, nor, occ, msk = raster(res, P, N, ao, F, U)
    Q = pos[msk].astype(np.float64); col = tex_fn(Q * [1.4, 1.4, 1.4], nor[msk]) * (.5 + .5 * occ[msk])[:, None]
    tex = save_tex(c.name + '_foulard', col, msk, res, 88)
    c.mesh('foulard', P, F, U, mat(c.name + '_foulard', tex, rough=.75, double=True, spec=.2), [{'head': 1.0}] * len(P))

# ------------------------------------------------------------------ yeux et cils
def eyes(c):
    h = c.h
    dummy = []
    h.eyes_ = None
    orig = mh.eye_mat
    h.name = c.name
    h.build_eyes()
    ob = h.eyes
    for m in list(ob.modifiers):
        if m.type == 'SUBSURF': ob.modifiers.remove(m)
    src = Image.open(os.path.join(mh.D, 'eyes', 'materials', 'brown_eye.png')).convert('RGBA').resize((512, 512))
    a = np.asarray(src).astype(np.float32) / 255
    rgb = a[..., :3].copy()
    white = (rgb.min(-1) > .45)
    rgb[white] *= np.array([.90, .85, .83])             # blanc de l'œil moins éclatant
    rgb[~white] *= np.array([.55, .52, .50])            # iris brun sombre
    out = Image.fromarray((rgb * 255).astype(np.uint8)); out.putalpha(Image.fromarray((a[..., 3] * 255).astype(np.uint8)))
    p = os.path.join(TMP, 'oeil.png'); out.save(p)
    ob.data.materials.clear(); ob.data.materials.append(mat(c.name + '_oeil', p, rough=.12, alpha=True, spec=.6))
    c.objs.append(ob)

def lashes(c):
    B = c.B
    for g in ('helper-l-eyelashes-1', 'helper-r-eyelashes-1'):
        ids, F, U = c.subset(B.G[g])
        res = 128
        y, x = np.mgrid[0:res, 0:res] / res
        U0 = np.array([u for f in U for u in f]); lo, hi = U0.min(0), U0.max(0)
        U = [[tuple((np.array(u) - lo) / (hi - lo + 1e-9)) for u in f] for f in U]
        al = ((np.abs((x * 46 + y * 2) % 1 - .5) < .2) | (np.abs(y - .5) < .0)).astype(np.float32)
        im = np.zeros((res, res, 4), np.uint8); im[..., :3] = (14, 9, 8); im[..., 3] = (al * 255).astype(np.uint8)
        p = os.path.join(TMP, 'cils.png'); Image.fromarray(im, 'RGBA').save(p)
        D = {k: v[ids] for k, v in c.morphs.items()}
        c.mesh(g[7:], c.P[ids], F, U, mat(c.name + '_' + g, p, rough=.6, alpha=True, double=True), [{'head': 1.0}] * len(ids), D)

# ------------------------------------------------------------------ corps visible
def body(c, covered, spec, hairfn):
    B = c.B
    c.body_fidx = [i for i in B.G['body'] if not all(covered[v] for v in B.F[i])]
    tex = paint_skin(c, spec, hairfn)
    ids, F, U = c.subset(c.body_fidx)
    D = {k: v[ids] for k, v in c.morphs.items()}
    c.mesh('peau', c.P[ids], F, U, mat(c.name + '_peau', tex, rough=spec.get('rough', .52), spec=.35), [c.vw[i] for i in ids], D)
    for g, col, r in (('helper-upper-teeth', (.86, .83, .76), .25), ('helper-lower-teeth', (.82, .79, .72), .3), ('helper-tongue', (.55, .24, .26), .4)):
        ids, F, U = c.subset(B.G[g])
        c.mesh(g[7:], c.P[ids], F, U, mat(f'{c.name}_{g}', col=col, rough=r), [c.vw[i] or {'head': 1.0} for i in ids], {k: v[ids] for k, v in c.morphs.items()})

# ------------------------------------------------------------------ animations
def pose_apply(c, P_, rot, aim, local, lift=0.):
    absolute = ('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')
    W = P_.apply(rot, aim, (0, 0, 0), local, None, write=False, absolute=absolute)
    R = c.h.rest
    rest = min(R['foot_l'].to_translation().z, R['foot_r'].to_translation().z)
    low = min(W['foot_l'].to_translation().z, W['foot_r'].to_translation().z)
    P_.apply(rot, aim, (0, 0, rest - low + lift), local, None, absolute=absolute)

def leg_aim(aim, c, s, a, k, spread, pitch):
    x = spread if s == 'l' else -spread
    aim[f'thigh_{s}'] = (x, -math.sin(a), -math.cos(a))
    aim[f'calf_{s}'] = (x * .35, -math.sin(a - k), -math.cos(a - k))
    b = c.arm.data.bones[f'foot_{s}']; d = (b.tail_local - b.head_local).normalized()
    d = Quaternion((1, 0, 0), pitch) @ d
    aim[f'foot_{s}'] = tuple(d)

def fingers(local, curl):
    for s in 'lr':
        for f in ('index', 'middle', 'ring', 'pinky'):
            for j, w in ((1, .8), (2, 1.0), (3, .8)): local[f'{f}_0{j}_{s}'] = Quaternion((1, 0, 0), curl * w)
        for j in (2, 3): local[f'thumb_0{j}_{s}'] = Quaternion((1, 0, 0), curl * .4)

def walk(c, ph, st):
    rot, aim, local = {}, {}, {}
    s = math.sin(ph); co = math.cos(ph)
    for sd, o in (('l', 0), ('r', math.pi)):
        p = ph + o
        a = st['hip'] * math.sin(p) + .03
        swing = max(0, math.cos(p))
        k = .06 + st['knee'] * swing ** 1.6 + .18 * max(0, math.sin(p * 2 + 1.1)) * (math.cos(p) < 0)
        pitch = -.22 * max(0, math.sin(p)) ** 3 + .45 * max(0, -math.sin(p - .6)) ** 3       # talon puis pointe
        leg_aim(aim, c, sd, a, k, .025, pitch)
    sa = st['arm'] * s
    out = st.get('out', .17)
    aim['upperarm_l'] = (out, sa, -1); aim['lowerarm_l'] = (out * .45, sa * 1.25 - .16 - .12 * max(0, -s), -1)
    aim['upperarm_r'] = (-out, -sa, -1); aim['lowerarm_r'] = (-out * .45, -sa * 1.25 - .16 - .12 * max(0, s), -1)
    lean = st.get('lean', .02)
    rot['pelvis'] = mh.E(y=st['roll'] * co, z=.09 * s)
    rot['spine_01'] = mh.E(x=lean, y=-st['roll'] * .7 * co)
    rot['spine_03'] = mh.E(x=lean, z=-.13 * s)
    rot['neck_01'] = mh.E(x=-lean, z=.04 * s)
    rot['head'] = mh.E(x=-lean * .6 + .015 * math.cos(2 * ph))
    fingers(local, .32)
    return rot, aim, local

def idle(c, t, st):
    rot, aim, local = {}, {}, {}
    w = 2 * math.pi * t
    br = math.sin(w * 2)
    for sd, sg in (('l', 1), ('r', -1)):
        leg_aim(aim, c, sd, .0, .04 + (.05 if sd == 'r' else 0), .045, 0)
    out = st.get('out', .17)
    aim['upperarm_l'] = (out + .006 * br, .02 * math.sin(w), -1); aim['lowerarm_l'] = (out * .4, -.14, -1)
    aim['upperarm_r'] = (-out - .006 * br, -.015 * math.sin(w), -1); aim['lowerarm_r'] = (-out * .4, -.14, -1)
    rot['spine_01'] = mh.E(x=.02, y=.012 * math.sin(w))
    rot['spine_03'] = mh.E(x=-.014 * br + st.get('lean', 0) * 2)
    rot['neck_01'] = mh.E(x=.012 * br - st.get('lean', 0))
    rot['head'] = mh.E(x=.02 * math.sin(w + 1), y=.02 * math.sin(w), z=.14 * math.sin(w) ** 3)
    fingers(local, .3)
    return rot, aim, local

def animate(c, st):
    P_ = mh.Poser(c.h); arm = c.arm
    arm.animation_data_create()
    for nm, n, fn in (('marche', 32, lambda i, n: walk(c, 2 * math.pi * i / n, st)), ('repos', 144, lambda i, n: idle(c, i / n, st))):
        act = bpy.data.actions.new(c.name + '_' + nm); arm.animation_data.action = act
        prev = {}
        step = 1 if nm == 'marche' else 4
        for i in list(range(0, n, step)) + [n]:
            pose_apply(c, P_, *fn(i % n, n))
            for pb in arm.pose.bones:
                q = pb.rotation_quaternion.copy()
                if pb.name in prev and prev[pb.name].dot(q) < 0: q.negate(); pb.rotation_quaternion = q
                prev[pb.name] = q
                pb.keyframe_insert('rotation_quaternion', frame=i)
                if pb.parent is None: pb.keyframe_insert('location', frame=i)
        tr = arm.animation_data.nla_tracks.new(); tr.name = nm
        tr.strips.new(nm, 0, act); tr.mute = True
        arm.animation_data.action = None
    for tr in arm.animation_data.nla_tracks: tr.mute = False
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ------------------------------------------------------------------ distribution
def keep_std(front=.45, nape=-.55, temple=.2):
    def f(u):
        x, y, z = u[..., 0], u[..., 1], u[..., 2]
        out = (y < -.62)
        out |= (z > front) & (y < .50)
        out |= (np.abs(x) > .7) & (y < -.08)
        out |= (z > temple) & (y < .18)
        out |= (z > -.2) & (y < -.22)
        out |= (z <= -.2) & (y < nape)
        return ~out
    return f

def T(*l): return list(l)

def awa(c_):
    c = Char('awa', T(('macrodetails/african-female-young', 1), ('macrodetails/universal-female-young-averagemuscle-averageweight', 1),
                      ('macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions', .8)), {'african': 1})
    top = dict(sleeve=.42, neck=-.035, hem=.01)
    ins, cl = top_region(c, top); cov, _ = top_region(c, top, .03)
    pel = c.J_('joint-pelvis')[2]; kn = c.J_('joint-l-knee')[2]
    hip, _ = band_region(c, kn + .1, pel + .1, ['pelvis', 'thigh_l', 'thigh_r', 'spine_01'])
    feet, _ = band_region(c, -1, c.J_('joint-l-ankle')[2] - .02, ['foot_l', 'foot_r', 'ball_l', 'ball_r'])
    keep = keep_std(.42, -.6)
    body(c, cov | hip | feet, dict(skin=(.43, .26, .17), lip=(.50, .24, .23), hair=(.06, .04, .03), brow=.036), keep)
    garment(c, 'haut', ins, cl, .006, 6, wax((.93, .66, .10), (.80, .18, .12), (.10, .42, .38), .085), rough=.8)
    skirt(c, 'pagne', pel + .09 - (kn - .2), .035, wax((.09, .22, .46), (.93, .60, .10), (.76, .16, .18), .14))
    shoes(c, (.55, .30, .14), (.25, .15, .08), .4)
    eyes(c); lashes(c)
    braids(c, (.075, .048, .032), keep, 210, (.24, .34))
    return c, dict(hip=.40, knee=.95, arm=.28, roll=.055, out=.2)

def koffi(c_):
    c = Char('koffi', T(('macrodetails/african-male-young', 1), ('macrodetails/universal-male-young-maxmuscle-averageweight', .45),
                        ('macrodetails/universal-male-young-averagemuscle-averageweight', .55),
                        ('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions', .7)), {'african': 1})
    top = dict(sleeve=.55, neck=-.012, hem=-.055)
    ins, cl = top_region(c, top); cov, _ = top_region(c, top, .03)
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]
    legs = ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r']
    pins, pcl = band_region(c, ank + .005, pel + .075, legs)
    pcov, _ = band_region(c, ank + .03, pel + .05, legs)
    feet, _ = band_region(c, -1, ank + .02, ['foot_l', 'foot_r', 'ball_l', 'ball_r', 'calf_l', 'calf_r'])
    keep = keep_std(.47, -.5, .25)
    body(c, cov | pcov | feet, dict(skin=(.33, .19, .12), lip=(.38, .19, .17), hair=(.035, .025, .02), brow=.052, brow_arch=.035, beard=.85, palm=.6), keep)
    garment(c, 'pantalon', pins, pcl, .012, 14, denim((.13, .19, .31)), rough=.85, flare=.012)
    garment(c, 'chemise', ins, cl, .025, 10, stripes((.91, .92, .93), (.42, .56, .78), .007), rough=.7)
    shoes(c, (.92, .92, .90), (.75, .75, .73), .5)
    eyes(c); lashes(c)
    short_hair(c, (.045, .032, .025), keep, .010, 5, .6)
    return c, dict(hip=.44, knee=.95, arm=.30, roll=.03, out=.2)

def adjo(c_):
    c = Char('adjo', T(('macrodetails/african-female-old', .75), ('macrodetails/african-female-young', .25),
                       ('macrodetails/universal-female-old-averagemuscle-maxweight', .35),
                       ('macrodetails/universal-female-old-averagemuscle-averageweight', .65)), {'african': 1})
    top = dict(sleeve=.75, neck=-.02, hem=-.02)
    ins, cl = top_region(c, top); cov, _ = top_region(c, top, .03)
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]
    hip, _ = band_region(c, ank + .2, pel + .1, ['pelvis', 'thigh_l', 'thigh_r', 'spine_01', 'calf_l', 'calf_r'])
    feet, _ = band_region(c, -1, ank - .02, ['foot_l', 'foot_r', 'ball_l', 'ball_r'])
    keep = keep_std(.45, -.55)
    body(c, cov | hip | feet, dict(skin=(.38, .23, .15), lip=(.40, .21, .20), hair=(.16, .15, .14), brow=.03, age=1.0), keep)
    cloth = wax((.36, .08, .30), (.95, .72, .18), (.08, .50, .46), .15)
    garment(c, 'haut', ins, cl, .013, 9, cloth, rough=.8)
    skirt(c, 'pagne', pel + .09 - (ank + .08), .05, cloth)
    shoes(c, (.20, .12, .08), (.12, .08, .05), .4)
    eyes(c); lashes(c)
    headwrap(c, wax((.36, .08, .30), (.95, .72, .18), (.08, .50, .46), .12))
    return c, dict(hip=.30, knee=.7, arm=.18, roll=.045, out=.24, lean=.05)

def senan(c_):
    c = Char('senan', T(('macrodetails/african-male-old', .75), ('macrodetails/african-male-young', .25),
                        ('macrodetails/universal-male-old-averagemuscle-averageweight', 1)), {'african': 1})
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]; kn = c.J_('joint-l-knee')[2]
    top = dict(sleeve=1.5, neck=-.012, hem=-.04)
    ins, cl = top_region(c, top); cov, _ = top_region(c, top, .03)
    legs = ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r']
    pins, pcl = band_region(c, ank + .01, pel + .075, legs); pcov, _ = band_region(c, ank + .03, pel + .05, legs)
    feet, _ = band_region(c, -1, ank + .02, ['foot_l', 'foot_r', 'ball_l', 'ball_r', 'calf_l', 'calf_r'])
    keep = keep_std(.55, -.5, .2)
    body(c, cov | pcov | feet, dict(skin=(.30, .18, .115), lip=(.34, .18, .16), hair=(.55, .54, .52), brow=.045, brow_arch=.035, beard=.45, beard_col=(.62, .61, .60), age=1.0, scalp=.55, palm=.6), keep)
    blue = (.12, .34, .55)
    garment(c, 'pantalon', pins, pcl, .012, 12, plain(blue), rough=.8, flare=.012)
    garment(c, 'haut', ins, cl, .018, 10, brode(blue, (.93, .76, .30), c), rough=.75)
    skirt(c, 'tunique', pel + .09 - (kn + .02), .025, brode(blue, (.93, .76, .30), c))
    shoes(c, (.30, .16, .07), (.15, .08, .04), .35)
    eyes(c); lashes(c)
    short_hair(c, (.50, .49, .47), keep, .006, 3, .5)
    return c, dict(hip=.32, knee=.75, arm=.2, roll=.02, out=.22, lean=.05)

def export(c, st):
    animate(c, st)
    bpy.ops.object.select_all(action='DESELECT')
    c.arm.select_set(True)
    for o in c.objs: o.select_set(True)
    bpy.context.view_layer.objects.active = c.arm
    path = os.path.join(OUT, c.name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_morph=True, export_morph_normal=False,
                              export_skins=True, export_apply=False, export_yup=True, export_image_format='AUTO')
    J = c.J_; leg = J('joint-l-upper-leg')[2] - J('joint-l-ankle')[2]
    stride = 4 * leg * math.sin(st['hip'])
    print('EXPORT', c.name, os.path.getsize(path), 'foulée', round(float(stride), 3), 'taille', round(float(c.P[:13380, 2].max()), 3))

if __name__ == '__main__':
    names = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['awa']
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        c, st = {'awa': awa, 'koffi': koffi, 'adjo': adjo, 'senan': senan}[n](None)
        export(c, st)
