# Fabrique les personnages de l'histoire (corps MakeHuman CC0, vêtements, cheveux, mimiques : notre code) -> cache/<nom>.blend
#   python persos.py sen fra ame g1 g2 chef ciel
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); NOMS = sys.argv[1:]; sys.argv = ['x', '--']
for d in ('ville', 'balade', 'pov3d'): sys.path.insert(0, os.path.join(ICI, '..', d))
import bpy, numpy as np; from PIL import Image, ImageFilter; import PIL.ImageDraw
import build as B, fabrique as Fa, mh
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
B.TMP = os.path.join(ICI, 'tex'); CACHE = os.path.join(ICI, 'cache'); [os.makedirs(d, exist_ok=True) for d in (B.TMP, CACHE)]
vn, ss, lerp = B.vnoise, B.sstep, B.lerp

def mat(name, tex=None, col=(1, 1, 1), rough=.6, alpha=False, double=False, spec=.35, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Base Color'].default_value = (*mh.srgb(col), 1)
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
        if 'peau' in name:
            b.inputs['Subsurface Weight'].default_value = .10; b.inputs['Subsurface Radius'].default_value = (.010, .0035, .002); b.inputs['Subsurface Scale'].default_value = 1
            tc = nt.nodes.new('ShaderNodeAttribute'); tc.attribute_name = 'repos'; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 2; nt.links.new(tc.outputs['Vector'], n.inputs[0])
            bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .22; bu.inputs['Distance'].default_value = .0012; nt.links.new(n.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
        elif 'tissu' in name:
            b.inputs['Sheen Weight'].default_value = .04
    return m
B.mat = mat
_mesh = B.Char.mesh
def mesh(self, nm, P, faces, uvs, material, weights, morphs=None):
    ob = _mesh(self, nm, P, faces, uvs, material, weights, morphs)
    if ob.data.shape_keys: [setattr(k, 'value', 0.) for k in ob.data.shape_keys.key_blocks]
    ob.data.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(P, np.float32).ravel()); ob['nom'] = nm; return ob
B.Char.mesh = mesh

MIMES = {  # combinaisons d'unités d'expression -> clés de forme
    'cligne': [('eye-left-closure', 1), ('eye-right-closure', 1)], 'plisse': [('eye-left-slit', 1), ('eye-right-slit', 1)],
    'grands': [('eye-left-opened-up', 1), ('eye-right-opened-up', 1)], 'sourire': [('mouth-corner-puller', .9), ('mouth-elevation', .2)],
    'ouvre': [('mouth-open', 1)], 'rond': [('mouth-pursing', .8), ('mouth-protusion', .5), ('mouth-open', .25)], 'large': [('mouth-retraction', .8), ('mouth-parling', .6)],
    'dents': [('mouth-part-later', .9), ('mouth-retraction', .8), ('mouth-parling', .8)], 'triste': [('mouth-depression', 1)], 'serre': [('mouth-compression', 1)],
    'leve': [('eyebrows-left-up', 1), ('eyebrows-right-up', 1)], 'fronce': [('eyebrows-left-down', 1), ('eyebrows-right-down', 1), ('nose-compression', .3)],
    'inquiet': [('eyebrows-left-inner-up', 1), ('eyebrows-right-inner-up', 1)], 'nez': [('nose-left-elevation', .8), ('nose-right-elevation', .8)]}

def perso(nom, cibles, race):
    c = B.Char(nom, cibles, race); V = c.V
    def unit(n):
        d = np.zeros_like(V)
        for r, w in race.items(): i, dd = mh.target(f'expression/units/{r}/{n}'); d[i] += dd * w
        return d
    c.morphs = {k: mh.to_bl(V + sum(unit(n) * w for n, w in l)) - c.P for k, l in MIMES.items()}
    # os des yeux
    bpy.context.view_layer.objects.active = c.arm; bpy.ops.object.mode_set(mode='EDIT'); eb = c.arm.data.edit_bones
    for s in 'lr': e = eb.new('oeil_' + s); e.head = Vector(c.J_(f'joint-{s}-eye')); e.tail = e.head + Vector((0, -.03, 0)); e.parent = eb['head']
    bpy.ops.object.mode_set(mode='OBJECT'); c.h.rest = {b.name: b.matrix_local.copy() for b in c.arm.data.bones}
    for p in c.arm.pose.bones: p.rotation_mode = 'QUATERNION'
    return c

def yeux(c, iris):
    B.eyes(c); ob = c.h.eyes; ob['nom'] = 'yeux'; ob.vertex_groups.clear(); g = {s: ob.vertex_groups.new(name='oeil_' + s) for s in 'lr'}
    for v in ob.data.vertices: g['l' if v.co.x > 0 else 'r'].add([v.index], 1, 'REPLACE')
    a = np.asarray(B.Image.open(os.path.join(mh.D, 'eyes', 'materials', 'brown_eye.png')).convert('RGBA').resize((512, 512))).astype(np.float32) / 255; rgb = a[..., :3].copy()
    bl = rgb.min(-1) > .45; rgb[bl] *= [.93, .90, .88]; l = rgb[~bl].mean(-1, keepdims=True); rgb[~bl] = np.clip(l * np.array(iris) * 2.2, 0, 1)
    im = B.Image.fromarray((rgb * 255).astype(np.uint8)); im.putalpha(B.Image.fromarray((a[..., 3] * 255).astype(np.uint8))); p = os.path.join(B.TMP, c.name + '_oeil.png'); im.save(p)
    ob.data.materials.clear(); m = mat(c.name + '_oeil', p, rough=.08, alpha=True, spec=.7); ob.data.materials.append(m); B.lashes(c)

def vetement(c, nom, inside, clamp, off, tours, tex_fn, rough, taille=None, haut=True, flare=0., alpha=None, res=1024, plis=1.):
    """vêtement lissé posé sur le corps ; alpha(P,N) découpe (col en V, bas arrondi)"""
    fidx = [i for i in c.B.G['body'] if sum(inside[v] for v in c.B.F[i]) >= 2]
    ids, F, U = c.subset(fidx); Q = clamp(c.P[ids], ids); N = c.N[ids]; n = len(ids); A = B.neighbours(n, F); mx = max(len(a) for a in A)
    idx = np.array([list(a) + [i] * (mx - len(a)) for i, a in enumerate(A)]); nb = np.array([len(a) for a in A])[:, None]; edge = {}
    for f in F:
        for k in range(len(f)): e = tuple(sorted((f[k], f[(k + 1) % len(f)]))); edge[e] = edge.get(e, 0) + 1
    bord = np.zeros(n, bool); bord[[v for e, m in edge.items() if m == 1 for v in e]] = True
    def lap(X): return (X[idx].sum(1) - X * (mx - nb)) / nb - X
    def lisse(X, k):
        for _ in range(k):
            for w in (.6, -.61): D = lap(X) * w; D[bord] = 0; X = X + D
        return X
    Ns = N.copy()
    for _ in range(12): Ns = Ns + lap(Ns) * .6
    Ns /= np.linalg.norm(Ns, axis=1, keepdims=True); z = Q[:, 2]; e_ = np.full(n, float(off))
    if taille and haut: e_ = off + np.maximum(.026 - off, 0) * (1 - ss(taille + .06, taille + .16, z))
    elif taille: e_ = off + (.004 - off) * ss(taille - .10, taille - .02, z)
    X = lisse(Q + Ns * e_[:, None], tours)
    for _ in range(4): d = ((X - Q) * N).sum(1); mn = e_ * .45; low = d < mn; X[low] += N[low] * (mn - d)[low][:, None]; X = X + np.where(bord[:, None], 0, lap(X) * .5)
    if flare: z0, z1 = X[:, 2].min(), X[:, 2].max(); X = X + Ns * [1, 1, 0] * (flare * ss(z1 - (z1 - z0) * .5, z0, X[:, 2]))[:, None]
    X = X + Ns * (((vn(X * [1, 1, 2.6], 17, 11) - .5) * .009 + (vn(X, 42, 12) - .5) * .003) * np.where(bord, .3, 1) * plis)[:, None]
    Nn = B.vnormals(X, F); ao = B.vertex_ao(X, Nn, F); pos, nor, occ, msk = B.raster(res, X, Nn, ao, F, U); P = pos[msk].astype(float); Nt = nor[msk]
    col = tex_fn(P, Nt) * (.5 + .5 * occ[msk] ** 1.1)[:, None] * (1 + (vn(P, 500, 13) - .5) * .12)[:, None]
    tex = B.save_tex(f'{c.name}_{nom}', col, msk, res, 88, alpha=alpha(P, Nt).astype(np.float32) if alpha else None)
    ob = c.mesh(nom, X, F, U, mat(f'{c.name}_tissu_{nom}', tex, rough=rough, double=True, spec=.2, alpha=alpha is not None), [c.vw[i] for i in ids])
    if not alpha: s = ob.modifiers.new('ep', 'SOLIDIFY'); s.thickness = .003; s.offset = -1
    return X, F, [c.vw[i] for i in ids]

class Surface:
    """projette de petites pièces cousues sur un vêtement (cravate, revers, boutons)"""
    def __init__(s, X, F, W): s.X, s.W = X, W; s.t = BVHTree.FromPolygons([Vector(p) for p in X], [list(f) for f in F]); s.F = F
    def rayon(s, o, d, defaut=None): h = s.t.ray_cast(Vector(o), Vector(d).normalized()); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else defaut
    def avant(s, x, z):
        h = s.t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        if h[0] is None: q = s.t.find_nearest(Vector((x, -.15, z))); return np.array(q[0]), np.array(q[1])
        return np.array(h[0]), np.array(h[1])
    def poids(s, p): return s.W[int(np.argmin(((s.X - p) ** 2).sum(1)))]
def bande(c, S, nom, z0, z1, xa, xb, ep, m, nz=26, nx=7, bombe=0., e=.0025, lisse_y=True):
    """pièce entre les courbes xa(t) et xb(t), t=0 en bas (z0) → 1 en haut (z1)"""
    P = []; 
    for j in range(nz):
        t = j / (nz - 1); z = z0 + (z1 - z0) * t; a, b = xa(t), xb(t)
        for i in range(nx): u = i / (nx - 1); p, n = S.avant(a + (b - a) * u, z); P.append([a + (b - a) * u, p[1] - ep - bombe * math.sin(math.pi * u), z])
    P = np.array(P); Y = P[:, 1].reshape(nz, nx)
    for _ in range(3 if lisse_y else 0): Y[1:-1] = np.minimum(Y[1:-1], (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4)
    P[:, 1] = Y.ravel(); F = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(nz - 1) for i in range(nx - 1)]
    U = [[(P[v][0] * 4, P[v][2] * 4) for v in f] for f in F]; ob = c.mesh(nom, P, F, U, m, [S.poids(p) for p in P]); s = ob.modifiers.new('ep', 'SOLIDIFY'); s.thickness = e; s.offset = 0; return ob
def tissu(nom, col, motif=None, col2=None, ech=60, r=.8):
    m = mat(nom + '_tissu', col=col, rough=r, spec=.25); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Sheen Weight'].default_value = .2
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'repos'; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 500; L.new(a.outputs['Vector'], n.inputs[0]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .2; u.inputs['Distance'].default_value = .001; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    if motif:
        w = N.new('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = ech; w.inputs['Distortion'].default_value = 0; L.new(a.outputs['Vector'], w.inputs[0]); k = N.new('ShaderNodeValToRGB'); k.color_ramp.elements[0].position = .72; k.color_ramp.elements[1].position = .78
        k.color_ramp.elements[0].color = (*mh.srgb(col), 1); k.color_ramp.elements[1].color = (*mh.srgb(col2), 1); L.new(w.outputs[0], k.inputs[0]); L.new(k.outputs[0], b.inputs['Base Color'])
    return m
def anneau_cou(c, S, nom, dz0, dz1, dr0, dr1, m, a0=0., a1=2 * math.pi, chute=0., e=.003, n=48):
    """col : ruban autour du cou ; angle 0 = devant ; chute = descente vers l'avant"""
    nk = c.J_('joint-neck'); zc = nk[2]; body = BVHTree.FromPolygons([Vector(p) for p in c.P], c.body_faces); ax = np.array([0, nk[1], 0]); P = []; K = 5
    R = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); r = max((lambda h: (np.array(h[0]) - ax)[:2] @ d[:2] if h[0] is not None else .06)(body.ray_cast(Vector(ax + d * .5 + [0, 0, zc + dz]), Vector(-d))) for dz in ((.0, .012) if math.cos(a) > .1 else (.012, .03))); R.append(r)
    R = np.array(R); 
    for _ in range(3): R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); f = max(0, math.cos(a)) ** 2; b = min(1, (min(i, n - i) + .6) / (n * .16)) if a0 else 1.
        for k in range(K): t = k / (K - 1); P.append(ax + d * (R[i] + dr0 + (dr1 - dr0) * t) + [0, 0, zc + dz0 + (dz1 - dz0) * t * b - chute * f - .012 * (1 - b)])
    F = [[i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k] for i in range(n) for k in range(K - 1)]; U = [[(0, 0)] * 4] * len(F)
    ob = c.mesh(nom, np.array(P), F, U, m, [{'neck_01': .5, 'spine_03': .5}] * len(P)); s = ob.modifiers.new('ep', 'SOLIDIFY'); s.thickness = e; s.offset = 0; return ob

def costume(c, col, cravate, raye=None, chemise=(.90, .92, .95), souliers=(.05, .035, .03), rayure=0.):
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]; nz = c.J_('joint-neck')[2]; col = np.array(col, float); legs = ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r']
    def drap(P, N):
        k = np.tile(col, (len(P), 1)) * (1 + (vn(P, 700, 3) - .5) * .25 + (vn(P, 9, 5) - .5) * .12)[:, None]
        if rayure: k = lerp(k, col + .16, (np.abs((P[:, 0] * (1 if True else 0) + 5) % .022 - .011) < .0009) * rayure)
        return k
    def pant(P, N): k = drap(P, N); pli = np.abs(np.abs(P[:, 0]) - .095) < .0022; return lerp(k, col * 1.35, pli * (N[:, 1] < -.5) * .6)
    ins, cl = B.band_region(c, ank - .025, pel + .075, legs); vetement(c, 'pantalon', ins, cl, .022, 30, pant, .8, pel, False, .016)
    ins, cl = B.top_region(c, dict(sleeve=1.97, neck=.012, hem=.0)); X = vetement(c, 'chemise', ins, cl, .007, 10, Fa.uni(1.0) if False else (lambda P, N: np.tile(np.array(chemise), (len(P), 1))), .7, None, True, plis=.5); Sc = Surface(*X)
    zb = pel + .175; zt = nz + .02; W0 = .086                       # bouton de la veste, haut du V
    def larg(z): return W0 * np.clip((z - zb) / (zt - zb), 0, 1.2) ** .85
    bas = pel - .075
    def alpha(P, N):
        av = N[:, 1] < .25; ax = np.abs(P[:, 0]); trou = av & (P[:, 2] > zb) & (ax < larg(P[:, 2])) & (P[:, 1] < c.J_('joint-neck')[1] + .02)
        ouv = av & (P[:, 2] < zb - .12) & (ax < .5 * np.maximum(zb - .12 - P[:, 2], 0) ** 1.25)           # pans qui s'écartent sous le bouton
        return ~(trou | ouv)
    def veste(P, N):
        k = drap(P, N); av = N[:, 1] < -.2; k = lerp(k, col * .55, (av & (np.abs(np.abs(P[:, 0]) - .105) < .055) & (np.abs(P[:, 2] - (pel + .055)) < .004)) * 1.); k = lerp(k, col * .6, (av & (np.abs(P[:, 0]) < .0016) & (P[:, 2] < zb)) * .9)
        return lerp(k, col * .5, (av & (np.abs(P[:, 0] - .095) < .042) & (np.abs(P[:, 2] - (nz - .175) - (P[:, 0] - .095) * .12) < .0035)) * 1.)
    ins, cl = B.top_region(c, dict(sleeve=1.88, neck=.012, hem=-.075)); X = vetement(c, 'veste', ins, cl, .016, 26, veste, .82, pel, True, .006, alpha, 2048); Sv = Surface(*X)
    md = tissu(c.name + '_revers', np.clip(col * 1.12 + .006, 0, 1), r=.7)
    for s in (1, -1):
        def bi(t): return s * (float(larg(np.array(zb + (zt - .030 - zb) * t))) - .003)
        def bo(t): w = .062 * min(1, t * 2.0 + .06) if t < .70 else (.040 if t < .76 else .056) * (1 - (t - .7) * .8); return bi(t) + s * w
        bande(c, Sv, f'revers{s}', zb - .004, zt - .030, bi, bo, .006, md, 40, 6, .002, .003)
        # pointes du col de chemise
        bande(c, Sc, f'col{s}', nz - .050, nz + .004, lambda t: s * (.034 - .026 * t), lambda t: s * (.036 + .020 * min(1, t * 1.6)), .007, tissu(c.name + f'_col{s}', chemise), 12, 6, .001, .002)
    anneau_cou(c, Sc, 'col_debout', -.004, .034, .008, .006, tissu(c.name + '_colb', chemise), chute=.024); anneau_cou(c, Sv, 'col_veste', -.024, .022, .026, .013, md, .95, 2 * math.pi - .95)
    # cravate : nœud + pan
    mc = tissu(c.name + '_cravate', cravate, raye is not None, raye, 26, .45); zn = nz - .004; zp = zb + .012
    bande(c, Sc, 'cravate', zp, zn - .018, lambda t: -(.034 - .020 * t) * min(1, .15 + t * 9), lambda t: (.034 - .020 * t) * min(1, .15 + t * 9), .009, mc, 40, 7, .003, .003)
    bande(c, Sc, 'noeud', zn - .024, zn + .010, lambda t: -(.012 + .008 * t), lambda t: .012 + .008 * t, .014, mc, 8, 7, .006, .004)
    mb = mat(c.name + '_bouton', col=np.clip(col * .5, .02, 1), rough=.3)
    for z in (zb - .012, zb - .10):
        p, n = Sv.avant(.004, z); an = np.linspace(0, 2 * math.pi, 13)[:-1]; P = [p + [0, -.007, 0]] + [p + [.009 * math.cos(a), -.004, .009 * math.sin(a)] for a in an]; c.mesh(f'bouton{z:.2f}', np.array(P), [[0, i + 1, (i + 1) % 12 + 1] for i in range(12)], [[(0, 0)] * 3] * 12, mb, [Sv.poids(p)] * 13)
    # pochette
    bande(c, Sv, 'pochette', nz - .176, nz - .152, lambda t: .070, lambda t: .118 - .022 * t, .003, tissu(c.name + '_poch', chemise), 6, 8, .003, .002)
    B.shoes(c, souliers, tuple(np.array(souliers) * .5), .22, 'souliers', -.004)

def poils(c, nom, garde, n, longueur, col, rayon=.00022, dirf=None, boucle=0., graine=1, pts=5, zone=None, leve=.9):
    """vrais brins : longueur(u) en m, dirf(u, normale) = direction de coiffage (repère MakeHuman)"""
    h = c.h; C = h.head_center(); g = np.random.default_rng(graine); R = h.scalp_points(n, garde, graine) if zone is None else zone; T = []
    for p in R:
        u = (p - C) / np.linalg.norm(p - C); L = (longueur(u) if callable(longueur) else longueur) / mh.S * g.uniform(.75, 1.1); d = u if dirf is None else dirf(u, g); d = d + g.normal(0, .10, 3); d /= np.linalg.norm(d); q = p - u * .02; S = [q]
        ph = g.uniform(0, 6.28); a = np.cross(d, [0, 1, .3]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a)
        for k in range(1, pts):
            t = k / (pts - 1); dd = u * (1 - t) ** 1.5 * leve + d * (.35 + t); dd /= np.linalg.norm(dd); q = q + dd * L / (pts - 1); r = np.linalg.norm(q - C); s = p if dirf is None else None
            if dirf is not None: rmin = h.head_r((q - C)[None])[0] + .035 + .05 * t; q = C + (q - C) * max(1, rmin / r) if garde is not None else q
            S.append(q + (a * math.cos(ph + t * 9) + b * math.sin(ph + t * 9)) * boucle / mh.S * min(1, 2 * t))
        T.append(np.array(S))
    m = bpy.data.materials.new(c.name + nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization = 'COLOR'; b.inputs['Color'].default_value = (*mh.srgb(col), 1); b.inputs['Roughness'].default_value = .5
    if 'Random Roughness' in b.inputs: b.inputs['Random Roughness'].default_value = .2
    nt.links.new(b.outputs[0], o.inputs[0]); ob = h.curves_obj(c.name + '_' + nom, T, rayon, m); ob['nom'] = nom; c.objs.append(ob); return ob
def racines_barbe(c, n, f, graine=7):
    """racines sur le bas du visage, f(M relatif à la bouche) -> densité 0..1"""
    g = np.random.default_rng(graine); V = c.V; T = np.array([c.B.F[i] for i in c.B.G['body']]); m = c.mouth; ct = V[T].mean(1); d = f(ct - m) * (ct[:, 1] > c.J['joint-neck'][1] - .1) * (np.abs(ct[:, 0]) < 1.2)
    ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 3]] - V[T[:, 0]]), axis=1); w = d * ar; k = g.choice(len(T), n, p=w / w.sum()); a, b = g.random((2, n, 1)); q = V[T[k]]; return (q[:, 0] * (1 - a) + q[:, 1] * a) * (1 - b) + (q[:, 3] * (1 - a) + q[:, 2] * a) * b

VERTS = [(.16, .36, .08), (.24, .46, .12), (.10, .27, .08), (.36, .50, .14)]
def mat_feuille(nom, col):
    m = mat(nom, col=col, rough=.45, spec=.4); nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes, nt.links; uv = N.new('ShaderNodeUVMap'); s = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], s.inputs[0]); w = N.new('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = 5; w.inputs['Distortion'].default_value = 1; L.new(uv.outputs[0], w.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*mh.srgb(np.array(col) * .72), 1); x.inputs[7].default_value = (*mh.srgb(np.clip(np.array(col) * 1.2, 0, 1)), 1); L.new(w.outputs[0], x.inputs[0]); L.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Transmission Weight'].default_value = 0; return m
def feuilles(c, nom, racines, mats, poids, graine=2, pli=.22):
    """racines : liste (point, direction, normale, longueur, largeur, courbure vers -normale/bas)"""
    g = np.random.default_rng(graine); G = [([], [], [], []) for _ in mats]; n = 7
    for (p, d, nr, L, l, crb) in racines:
        P, F, U, W = G[g.integers(len(mats))]; d = np.array(d, float); d /= np.linalg.norm(d); nr = np.array(nr, float); nr -= d * (nr @ d); nr /= np.linalg.norm(nr); sd = np.cross(d, nr); q = np.array(p, float); o = len(P); dd = d.copy(); wp = poids(p)
        for k in range(n):
            t = k / (n - 1); w = l * math.sin(math.pi * min(1, .16 + t * .84)) ** .8 * (1 if t < .98 else .12) / 2
            for x in (-1, 0, 1): P.append(q + sd * w * x + nr * w * pli * abs(x)); W.append(wp)
            dd = dd + np.array(crb) * (1 / n); dd /= np.linalg.norm(dd); q = q + dd * L / (n - 1)
        for k in range(n - 1):
            for x in (0, 1): F.append([o + 3 * k + x, o + 3 * k + x + 1, o + 3 * k + x + 4, o + 3 * k + x + 3]); U.append([(x / 2, k / n), ((x + 1) / 2, k / n), ((x + 1) / 2, (k + 1) / n), (x / 2, (k + 1) / n)])
    for i, (P, F, U, W) in enumerate(G):
        if P: c.mesh(f'{nom}{i}', np.array(P), F, U, mats[i], W)
def tete_dir(c, a, el): return np.array([math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)])   # repère MH : z devant
def bandeau(c, nom, m, el0=.42, h=.022, dr=.012, arr=-.28, n=56):
    H = c.h; C = H.head_center(); P = []
    for i in range(n):
        a = 2 * math.pi * i / n; e = el0 * (.5 + .5 * math.cos(a)) + (el0 + arr) * (.5 - .5 * math.cos(a))
        for de, r in ((-h, dr), (-h, dr + .006), (h, dr + .006), (h, dr)): d = tete_dir(c, a, e + de / .1 * 1.0); P.append(mh.to_bl(C + d * (H.head_r(d[None])[0] + r * 10)))
    F = [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k] for i in range(n) for k in range(4)]; c.mesh(nom, np.array(P), F, [[(0, 0)] * 4] * len(F), m, [{'head': 1.}] * len(P))
def couronne(c, nom, mats, el0, arr, a0, a1, n, L, l, ouv=.55, dr=.016, graine=3, crb=(0, .10, 0)):
    H = c.h; C = H.head_center(); R = []; g = np.random.default_rng(graine)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n + g.normal(0, .02); e = el0 * (.5 + .5 * math.cos(a)) + (el0 + arr) * (.5 - .5 * math.cos(a)); d = tete_dir(c, a, e); p = mh.to_bl(C + d * (H.head_r(d[None])[0] + dr * 10)); o = mh.to_bl(d) - 0; o = np.array([o[0], o[1], 0]); o /= np.linalg.norm(o)
        R.append((p, o * ouv + [0, 0, 1], o, (L(a) if callable(L) else L) * g.uniform(.88, 1.1), l, crb))
    feuilles(c, nom, R, mats, lambda p: {'head': 1.}, graine)
def perles(c, S, nom, z, dr, r, cols, n, chute=0.):
    """collier : perles autour du cou posées sur le vêtement"""
    nk = c.J_('joint-neck'); G = [([], [], [], []) for _ in cols]
    for i in range(n):
        a = 2 * math.pi * i / n; f = .5 + .5 * math.cos(a); d = np.array([math.sin(a), -math.cos(a), 0]); zz = z - chute * f ** 1.5; h = S.rayon(np.array([0, nk[1], zz]) + d * .5, -d); p = h[0] + d * (r * .7 + dr) if h else np.array([0, nk[1], zz]) + d * .1
        P, F, U, W = G[i % len(cols)]; o = len(P); w = S.poids(p); w = {k: v for k, v in w.items() if 'arm' not in k} or {'spine_03': 1.}
        for t in range(1, 5):
            for u in range(8): th = math.pi * t / 5; ph = 2 * math.pi * u / 8; P.append(p + np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]) * r); W.append(w)
        for t in range(3):
            for u in range(8): F.append([o + t * 8 + u, o + t * 8 + (u + 1) % 8, o + (t + 1) * 8 + (u + 1) % 8, o + (t + 1) * 8 + u]); U.append([(0, 0)] * 4)
        F += [list(range(o, o + 8))[::-1], list(range(o + 24, o + 32))]; U += [[(0, 0)] * 8] * 2
    for i, (P, F, U, W) in enumerate(G): c.mesh(f'{nom}{i}', np.array(P), F, U, mat(f'{c.name}_{nom}{i}', col=cols[i], rough=.3, spec=.5), W)

def peinture(c, bandes):
    """peinture de visage par-dessus la texture de peau : bandes = [(fonction(M relatif aux yeux/bouche) -> 0..1, couleur)]"""
    c.paint = bandes
def corps(c, couvert, spec, keep):
    if getattr(c, 'paint', None):
        _s = B.save_tex
        def st(name, col, msk, res, q=90, alpha=None):
            pos = c._pos[c._msk].astype(float); M = np.stack([pos[:, 0], pos[:, 2], -pos[:, 1]], 1) / mh.S
            for f, k in c.paint: col = lerp(col, k, f(M) * np.clip(.55 + vn(M, 60, 71) * .7, 0, 1) * .85)
            return _s(name, col, msk, res, q, alpha)
        _r = B.raster
        def ra(*a): o = _r(*a); c._pos, c._msk = o[0], o[3]; return o
        B.raster, B.save_tex = ra, st
        try: B.body(c, couvert, spec, keep)
        finally: B.raster, B.save_tex = _r, _s
    else: B.body(c, couvert, spec, keep)

AFR = {'african': 1}; CAU = {'caucasian': 1}
def base_h(eth, w=.85, muscle=.15, poids=0., vieux=0.):
    y = 1 - vieux; L = [(f'macrodetails/{e}-male-young', p * y) for e, p in eth.items()] + [('macrodetails/universal-male-young-averagemuscle-averageweight', (1 - muscle - poids) * y), ('macrodetails/universal-male-young-maxmuscle-averageweight', muscle * y), ('macrodetails/universal-male-young-averagemuscle-maxweight', poids * y), ('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions', .8 * y)]
    if vieux: L += [(f'macrodetails/{e}-male-old', p * vieux) for e, p in eth.items()] + [('macrodetails/universal-male-old-averagemuscle-averageweight', (1 - poids) * vieux), ('macrodetails/universal-male-old-averagemuscle-maxweight', poids * vieux)]
    if not vieux and muscle < .4: L += [('torso/measure-shoulder-dist-decr', .8), ('arms/l-upperarm-shoulder-muscle-decr', .8), ('arms/r-upperarm-shoulder-muscle-decr', .8), ('arms/l-upperarm-muscle-decr', .5), ('arms/r-upperarm-muscle-decr', .5)]
    return [x for x in L if x[1]]
def couvert_costume(c):
    a, _ = B.top_region(c, dict(sleeve=1.85, neck=-.012, hem=-.03)); b, _ = B.band_region(c, -1, c.J_('joint-pelvis')[2] + .1, ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r', 'ball_l', 'ball_r']); return a | b
def sen():
    c = perso('sen', base_h({'african': 1}) + [('chin/chin-prominent-incr', .3), ('head/head-oval', .3)], AFR); keep = B.keep_std(.47, -.5, .25)
    corps(c, couvert_costume(c), dict(skin=(.30, .175, .115), lip=(.36, .185, .165), hair=(.03, .02, .018), brow=.055, brow_arch=.035, beard=.55, palm=.6, scalp=.95), keep); costume(c, (.045, .068, .155), (.86, .62, .10), (.60, .36, .04)); yeux(c, (.22, .13, .08))
    poils(c, 'cheveux', keep, 15000, .011, (.016, .012, .010), .00020, None, .0022, 3, 6)
    poils(c, 'barbe', None, 2600, .010, (.014, .011, .009), .00015, lambda u, g: np.array([u[0] * .4, -.8, .6]), .0012, 4, 5, racines_barbe(c, 2600, lambda M: (ss(-.10, -.22, M[:, 1]) * ss(.42, .25, np.abs(M[:, 0])) * ss(-.7, -.6, M[:, 1]) + (np.abs(M[:, 1] - .16) < .035) * ss(.30, .22, np.abs(M[:, 0])) * .5) * (M[:, 2] > -.55)))
    # montre
    return c
def fra():
    c = perso('fra', base_h({'caucasian': 1}, muscle=.0) + [('head/head-oval', .8), ('nose/nose-scale-vert-incr', .4)], CAU); keep = B.keep_std(.52, -.45, .2)
    corps(c, couvert_costume(c), dict(skin=(.80, .60, .49), lip=(.70, .42, .39), hair=(.24, .14, .08), brow=.045, beard=.22, palm=.2, scalp=.55), keep); costume(c, (.60, .57, .52), (.13, .22, .46), (.55, .62, .75), souliers=(.26, .13, .06)); yeux(c, (.16, .24, .26))
    def d(u, g): v = np.array([u[0] * .35 + .22, .30, -.70]) if u[1] > .35 else np.array([u[0] * .1, -.75, -.6]); return v - u * (v @ u) * .55
    poils(c, 'cheveux', keep, 14000, lambda u: .012 + .036 * max(0, u[1]) ** 1.1, (.20, .115, .065), .00032, d, .0007, 3, 7, leve=.55)
    return c
def ame():
    c = perso('ame', base_h({'caucasian': 1}, muscle=.35, poids=.22) + [('head/head-square', .5), ('chin/chin-bones-incr', .4)], CAU); keep = B.keep_std(.46, -.5, .22)
    corps(c, couvert_costume(c), dict(skin=(.84, .62, .52), lip=(.72, .44, .41), hair=(.40, .28, .15), brow=.04, beard=.12, palm=.2, scalp=.5), keep); costume(c, (.055, .055, .062), (.62, .06, .08), (.85, .85, .88), souliers=(.03, .03, .03)); yeux(c, (.15, .25, .36))
    def d(u, g): v = np.array([u[0] * .5, .55, .45]) if u[2] > .1 and u[1] > .4 else np.array([u[0] * .2, -.2 if u[1] < .6 else .1, -.9]); return v
    poils(c, 'cheveux', keep, 11000, lambda u: .008 + .022 * max(0, u[1]) ** 1.5, (.44, .31, .17), .00032, d, .0003, 3, 6, leve=.30)
    return c

def tisse(c1, c2, c3, pas=.06):
    def f(P, N):
        a = np.arctan2(P[:, 0], -P[:, 1]) * .16; z = P[:, 2]; k = np.tile(np.array(c1, float), (len(P), 1)); q = (z / pas) % 1; k = lerp(k, c2, (q < .28) * 1.); d = np.abs(((a / .04) % 1) - .5) * .5 + np.abs(((z / pas) % 1) - .64) * 1.4; k = lerp(k, c3, (d < .17) * 1.)
        fil = np.sin(P[:, 2] * 2600) * np.sin(a * 2600); return k * (1 + fil * .10)[:, None]
    return f
def tribu(nom, eth, spec, poids=0., vieux=0., tenue=0, grand=False):
    c = perso(nom, base_h(eth, muscle=.45 if not grand else .1, poids=poids, vieux=vieux) + ([('head/head-round', .5)] if grand else []), {k: v for k, v in eth.items() if k in ('african', 'caucasian')} or AFR)
    pel = c.J_('joint-pelvis')[2]; kn = c.J_('joint-l-knee')[2]; nz = c.J_('joint-neck')[2]; keep = B.keep_std(.45, -.62, .25); ey = c.J['joint-l-eye']; g = np.random.default_rng(tenue + 5)
    tou = [[(.45, .24, .10), (.16, .09, .06), (.80, .62, .30)], [(.20, .26, .12), (.10, .10, .06), (.78, .56, .22)], [(.50, .16, .09), (.12, .07, .05), (.86, .70, .38)], [(.36, .10, .07), (.10, .06, .05), (.90, .66, .20)]][tenue]
    cr = (.90, .86, .74); oc = (.72, .22, .08)
    P = [[(lambda M: ((np.abs(M[:, 1] - ey[1] + .30 + .25 * np.abs(M[:, 0])) < .035) & (np.abs(M[:, 0]) > .16) & (np.abs(M[:, 0]) < .62) & (M[:, 2] > ey[2] - .5)) * 1., cr), (lambda M: ((np.abs(M[:, 1] - ey[1] + .42 + .25 * np.abs(M[:, 0])) < .03) & (np.abs(M[:, 0]) > .2) & (np.abs(M[:, 0]) < .6) & (M[:, 2] > ey[2] - .5)) * 1., oc)],
         [(lambda M: ((np.abs(M[:, 0]) < .045) & (M[:, 1] > ey[1] + .1) & (M[:, 1] < ey[1] + .8) & (M[:, 2] > ey[2])) * 1., oc), (lambda M: (((M[:, 0] ** 2 % .02 < .006) | True) & (np.hypot((np.abs(M[:, 0]) - .42), (M[:, 1] - ey[1] + .38)) < .07) & (M[:, 2] > ey[2] - .5)) * 1., cr)],
         [(lambda M: ((np.abs(M[:, 1] - ey[1] + .02) < .10) & (np.abs(M[:, 0]) < .75) & (M[:, 2] > ey[2] - .45)) * 1., (.10, .05, .04))],
         [(lambda M: ((np.abs(M[:, 1] - ey[1] + .33) < .028) & (np.abs(M[:, 0]) > .14) & (np.abs(M[:, 0]) < .6) & (M[:, 2] > ey[2] - .5)) * 1., cr), (lambda M: ((np.abs(M[:, 1] - ey[1] + .44) < .028) & (np.abs(M[:, 0]) > .16) & (np.abs(M[:, 0]) < .58) & (M[:, 2] > ey[2] - .5)) * 1., oc), (lambda M: ((np.abs(M[:, 0]) < .03) & (M[:, 1] > c.mouth[1] - .75) & (M[:, 1] < c.mouth[1] - .22) & (M[:, 2] > c.mouth[2] - .5)) * 1., cr)]][tenue]
    bras = lambda z0, z1, k: (lambda M: ((np.abs(M[:, 0]) > 2.1) & (((M[:, 0] ** 2 + M[:, 1] ** 2) ** .5 * k % 1) < .16)) * .0, cr)
    peinture(c, P); top = dict(sleeve=.10 if not grand else .55, neck=-.03, hem=-.02); ins, cl = B.top_region(c, top); cov, _ = B.top_region(c, top, .03); hip, _ = B.band_region(c, kn + .14, pel + .06, ['pelvis', 'thigh_l', 'thigh_r', 'spine_01'])
    corps(c, cov | hip, spec, keep); yeux(c, (.20, .12, .07)); X = vetement(c, 'tunique', ins, cl, .010, 12, tisse(*tou), .9, pel, True); S = Surface(*X)
    i2, c2 = B.band_region(c, kn + .07, pel + .075, ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01']); Y = vetement(c, 'pagne', i2, c2, .016, 12, tisse(tou[1], tou[0], tou[2], .05), .9, pel, False, .02); Sy = Surface(*Y)
    # jupe de feuilles, ceinture, mantelet
    R = []; ax = np.array([0, c.J_('joint-pelvis')[1], 0])
    for et, (z, n, L) in enumerate(((pel + .055, 34, .30), (pel + .075, 28, .22))):
        for i in range(n): a = 2 * math.pi * (i + .5 * et) / n; d = np.array([math.sin(a), -math.cos(a), 0]); h = S.rayon(ax + d * .6 + [0, 0, z], -d) or (ax + d * .17 + [0, 0, z], d); R.append((h[0] + d * (.006 + .008 * et), [d[0] * .35, d[1] * .35, -1], d, L * g.uniform(.8, 1.15) * (1.15 if grand else 1), .055, (d[0] * .1, d[1] * .1, -.3)))
    pw = lambda p: {'pelvis': .75, 'thigh_l' if p[0] > 0 else 'thigh_r': .25}; vm = [mat_feuille(f'{nom}_f{i}', k) for i, k in enumerate(VERTS)]; feuilles(c, 'jupe', R, vm, pw, 4)
    cuir = mat(nom + '_cuir', col=(.26, .13, .06), rough=.6); P_, F_ = [], []; n = 48
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0])
        for dz, e in ((-.022, .010), (-.022, .024), (.022, .024), (.022, .010)): h = S.rayon(ax + d * .6 + [0, 0, pel + .07 + dz], -d); P_.append((h[0] if h else ax + d * .16 + [0, 0, pel + .07 + dz]) + d * e)
    F_ = [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k] for i in range(n) for k in range(4)]; c.mesh('ceinture', np.array(P_), F_, [[(0, 0)] * 4] * len(F_), cuir, [{'pelvis': .7, 'spine_01': .3}] * len(P_))
    R = []
    for sd in 'lr':
        s = c.J_(f'joint-{sd}-shoulder'); sg = 1 if sd == 'l' else -1
        for i in range(11 if grand else 8): a = -1.25 + 2.5 * i / (10 if grand else 7); d = np.array([sg * math.cos(a), math.sin(a), 0]); R.append((s + [-sg * .02, 0, .060] + d * [.02, .055, 0], d * .8 + [0, 0, .05], [0, 0, 1], (.20 if grand else .15) * g.uniform(.85, 1.1), .05, (0, 0, -1.1)))
    feuilles(c, 'epaules', R, vm, lambda p: {'clavicle_l' if p[0] > 0 else 'clavicle_r': .6, 'spine_03': .4}, 5)
    os_ = (.88, .82, .68)
    perles(c, S, 'collier', nz - .035, .002, .0085, [os_, (.55, .13, .07), os_, (.12, .30, .28)], 44, .045)
    if grand: perles(c, S, 'collier2_', nz - .05, .004, .012, [(.88, .62, .16), (.55, .13, .07), (.10, .32, .30)], 40, .10); perles(c, S, 'collier3_', nz - .055, .004, .014, [os_, (.88, .62, .16)], 38, .16)
    bd = tissu(nom + '_band', (.80, .30, .06) if not grand else (.68, .10, .06), True, (.92, .74, .25), 40); bandeau(c, 'bandeau', bd, .50, .016)
    pl = [mat_feuille(f'{nom}_p{i}', k) for i, k in enumerate([(.86, .60, .08), (.72, .12, .05), (.90, .84, .70)])] if grand else vm
    if grand: couronne(c, 'plumes_a', pl, .55, -.28, -1.9, 1.9, 21, lambda a: .20 + .09 * math.cos(a * .8), .040, .5, .018, 3); couronne(c, 'plumes_b', vm, .55, -.28, -2.2, 2.2, 23, lambda a: .27 + .11 * math.cos(a * .8), .055, .75, .024, 6)
    else: couronne(c, 'feuilles_t', vm, .55, -.28, -math.pi, math.pi, 17 + 2 * tenue, .13, .036, .45, .016, 3 + tenue)
    poils(c, 'cheveux', keep, 9000, .012, (.03, .022, .018) if vieux < .5 else (.30, .29, .28), .00022, None, .002, 3, 5)
    if grand: poils(c, 'barbe', None, 3500, .022, (.62, .60, .58), .0002, lambda u, g: np.array([u[0] * .3, -.9, .45]), .0015, 4, 6, racines_barbe(c, 3500, lambda M: (ss(-.10, -.24, M[:, 1]) * ss(.62, .4, np.abs(M[:, 0])) * ss(-.8, -.65, M[:, 1]) + (np.abs(M[:, 1] - .15) < .05) * ss(.30, .22, np.abs(M[:, 0]))) * (M[:, 2] > -.75)))
    return c
PG = dict(lip=(.42, .21, .18), hair=(.03, .02, .018), brow=.05, brow_arch=.03, palm=.6, scalp=.9)
def g1(): return tribu('g1', {'african': 1}, dict(PG, skin=(.40, .235, .145)), tenue=0)
def g2(): return tribu('g2', {'african': .7, 'asian': .3}, dict(PG, skin=(.46, .275, .17)), tenue=1)
def g3(): return tribu('g3', {'african': .8, 'caucasian': .2}, dict(PG, skin=(.36, .20, .125)), tenue=2, poids=.15)
def chef(): return tribu('chef', {'african': .85, 'asian': .15}, dict(PG, skin=(.38, .215, .135), hair=(.45, .43, .42), age=.9, beard=.2, beard_col=(.6, .58, .56), brow=.07), poids=.55, vieux=.55, tenue=3, grand=True)
def ciel():
    c = perso('ciel', base_h({'african': .6, 'caucasian': .4}, vieux=.8), {'african': .6, 'caucasian': .4}); pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]; keep = B.keep_std(.5, -.5, .2); bl = lambda P, N: np.tile([.93, .91, .86], (len(P), 1))
    top = dict(sleeve=1.9, neck=-.01, hem=-.02); ins, cl = B.top_region(c, top); cov, _ = B.top_region(c, top, .03); hip, _ = B.band_region(c, ank + .1, pel + .1, ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01'])
    corps(c, cov | hip, dict(skin=(.55, .37, .26), lip=(.5, .3, .26), hair=(.9, .9, .88), brow=.06, age=.7, scalp=.4), keep); yeux(c, (.2, .15, .1)); vetement(c, 'tunique', ins, cl, .03, 24, bl, .8, pel, True, .02)
    B.skirt(c, 'robe', pel + .12 - .03, .16, bl, .03)
    poils(c, 'cheveux', keep, 9000, lambda u: .07, (.92, .91, .88), .0004, lambda u, g: np.array([u[0] * .5, -.9, -.4]), .003, 3, 8); poils(c, 'barbe', None, 6000, .13, (.92, .91, .88), .0004, lambda u, g: np.array([u[0] * .25, -1, .22]), .004, 4, 9, racines_barbe(c, 6000, lambda M: (ss(-.10, -.24, M[:, 1]) * ss(.8, .5, np.abs(M[:, 0])) * ss(-.8, -.65, M[:, 1]) + (np.abs(M[:, 1] - .15) < .06) * ss(.32, .22, np.abs(M[:, 0]))) * (M[:, 2] > -.9)))
    return c
for n in NOMS:
    bpy.ops.wm.read_factory_settings(use_empty=True); c = globals()[n]()
    for o in c.objs:
        if o.type == 'MESH' and (o.get('nom', '') in ('peau',)): s = o.modifiers.new('lisse', 'SUBSURF'); s.levels = 0; s.render_levels = 1
    col = bpy.data.collections.new(n); [col.objects.link(o) for o in [c.arm] + c.objs]; c.arm['sol'] = 0.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CACHE, n + '.blend'), compress=False); print('PERSO', n, len(c.objs), 'taille', round(float(c.P[:13380, 2].max()), 2), flush=True)
