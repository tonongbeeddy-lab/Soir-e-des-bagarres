# Générateur de personnages humains pour Blender, à partir des données CC0 de MakeHuman
# (maillage hm08, morphologies, unités d'expression, squelette « game_engine », yeux).
# Tout le code est ici : on ne lit que des fichiers de données.
import sys, os
sys.path.insert(0, os.environ.get("BLPY", "/tmp/claude-0/s/248689599750/scratchpad/py312"))
import bpy, gzip, json, math, random
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'mhdata')
S = 0.1  # 1 unité MakeHuman = 1 dm


def to_bl(a):
    """coordonnées MakeHuman (x gauche, y haut, z avant) -> Blender (x, -z, y) en mètres"""
    a = np.asarray(a, float)
    return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * S


# ---------------------------------------------------------------- maillage de base
class Base:
    def __init__(self):
        V, VT, F, FT, G = [], [], [], [], {}
        cur = None
        for ln in open(os.path.join(D, '3dobjs', 'base.obj')):
            if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith('vt '): VT.append([float(x) for x in ln.split()[1:3]])
            elif ln.startswith('g '): cur = ln.split()[1]
            elif ln.startswith('f '):
                p = [t.split('/') for t in ln.split()[1:]]
                f = [int(a[0]) - 1 for a in p]; ft = [int(a[1]) - 1 for a in p]
                G.setdefault(cur, []).append(len(F)); F.append(f); FT.append(ft)
        self.V = np.array(V); self.VT = np.array(VT); self.F = F; self.FT = FT; self.G = G

    def group_verts(self, g):
        return sorted({v for fi in self.G[g] for v in self.F[fi]})


BASE = None


def base():
    global BASE
    if BASE is None: BASE = Base()
    return BASE


def target(rel):
    p = os.path.join(D, 'targets', rel + '.target.gz')
    idx, d = [], []
    with gzip.open(p, 'rt') as f:
        for ln in f:
            if ln.startswith('#') or not ln.strip(): continue
            a = ln.split(); idx.append(int(a[0])); d.append([float(a[1]), float(a[2]), float(a[3])])
    return np.array(idx, int), np.array(d).reshape(-1, 3)


def apply_targets(V, lst):
    V = V.copy()
    for rel, w in lst:
        if w == 0: continue
        i, d = target(rel); V[i] += d * w
    return V


# ---------------------------------------------------------------- matériaux
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); return m, nt, out


def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    return im


def srgb(c):
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)


def skin_shader(nt, col, rough=.45, lip=(.62, .25, .25)):
    """peau (sous-surface, lèvres, intérieur de bouche, paupières, grain) -> sortie BSDF"""
    col = srgb(col); lip = srgb(lip)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = .25
    b.inputs['Subsurface Radius'].default_value = (1.0, .35, .2)
    b.inputs['Subsurface Scale'].default_value = .01
    b.inputs['Specular IOR Level'].default_value = .42
    uv = nt.nodes.new('ShaderNodeUVMap')
    def mask(f):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(os.path.join(D, 'textures', f), True)
        nt.links.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    # variation de teinte (légères rougeurs)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 18
    cr = nt.nodes.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (*col, 1)
    cr.inputs[7].default_value = (col[0] * 1.08, col[1] * .86, col[2] * .84, 1)
    nt.links.new(nz.outputs[0], cr.inputs['Factor'])
    mix1 = nt.nodes.new('ShaderNodeMix'); mix1.data_type = 'RGBA'; mix1.inputs[7].default_value = (*lip, 1)
    nt.links.new(mask('mpfb_lips.jpg'), mix1.inputs['Factor']); nt.links.new(cr.outputs[2], mix1.inputs[6])
    inm = nt.nodes.new('ShaderNodeMix'); inm.data_type = 'RGBA'; inm.inputs[7].default_value = (.06, .01, .01, 1)
    nt.links.new(mask('mpfb_inside-mouth.jpg'), inm.inputs['Factor']); nt.links.new(mix1.outputs[2], inm.inputs[6])
    lid = nt.nodes.new('ShaderNodeMix'); lid.data_type = 'RGBA'; lid.blend_type = 'MULTIPLY'; lid.inputs[7].default_value = (.35, .25, .24, 1)
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = .8
    nt.links.new(mask('mpfb_eyelids.jpg'), fm.inputs[0]); nt.links.new(fm.outputs[0], lid.inputs['Factor'])
    nt.links.new(inm.outputs[2], lid.inputs[6])
    g = nt.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 900; g.inputs['Detail'].default_value = 4
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .05; bump.inputs['Distance'].default_value = .0004
    nt.links.new(g.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs[0], b.inputs['Normal'])
    nt.links.new(lid.outputs[2], b.inputs['Base Color'])
    return b.outputs[0]


def fabric_shader(nt, image=None, col=(.5, .5, .5), scale=6.0, rough=.85, sheen=.6, bump=.25):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
    b.inputs['Specular IOR Level'].default_value = .2
    if image:
        uv = nt.nodes.new('ShaderNodeUVMap'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, 1)
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(image)
        nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*srgb(col), 1)
    w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 400; w.inputs['Distortion'].default_value = 2
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40
    add = nt.nodes.new('ShaderNodeMath'); nt.links.new(w.outputs[1], add.inputs[0]); nt.links.new(nz.outputs[0], add.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .002
    nt.links.new(add.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return b.outputs[0]


def skin_mat(name, col, **k):
    m, nt, out = node_mat(name); nt.links.new(skin_shader(nt, col, **k), out.inputs[0]); return m


# ---- zones de vêtements : termes évalués à la fois en numpy (sommets) et en nœuds (shader, bords nets)
#   ('zlt', z)  : sous la hauteur z      ('zgt', z) : au-dessus
#   ('nohand', centre_poignet, direction, coupe) : hors de la main
def zone_np(P, terms, soft=.01):
    m = np.ones(len(P))
    for t in terms:
        if t[0] == 'zlt': m *= np.clip((t[1] + soft - P[:, 2]) / (2 * soft), 0, 1)
        elif t[0] == 'zgt': m *= np.clip((P[:, 2] - t[1] + soft) / (2 * soft), 0, 1)
        elif t[0] == 'nohand':
            v = P - t[1]; a = np.clip(((v @ t[2]) - t[3] + soft) / (2 * soft), 0, 1); b = (np.linalg.norm(v, axis=1) < .3)
            m *= 1 - a * b
    return m


def zone_nodes(nt, pos, terms, soft=.004):
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(pos, sep.inputs[0])
    acc = None
    def mul(a, b):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; nt.links.new(a, n.inputs[0]); nt.links.new(b, n.inputs[1]); return n.outputs[0]
    def rng(val, lo, hi):
        r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.clamp = True
        nt.links.new(val, r.inputs['Value']); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; return r.outputs[0]
    for t in terms:
        if t[0] == 'zlt': o = rng(sep.outputs[2], t[1] + soft, t[1] - soft)
        elif t[0] == 'zgt': o = rng(sep.outputs[2], t[1] - soft, t[1] + soft)
        elif t[0] == 'nohand':
            sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; nt.links.new(pos, sub.inputs[0]); sub.inputs[1].default_value = tuple(t[1])
            dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; nt.links.new(sub.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = tuple(t[2])
            ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(sub.outputs[0], ln.inputs[0])
            a = rng(dot.outputs['Value'], t[3] - soft, t[3] + soft); b = rng(ln.outputs['Value'], .31, .29)
            ab = mul(a, b); inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; nt.links.new(ab, inv.inputs[1]); o = inv.outputs[0]
        acc = o if acc is None else mul(acc, o)
    return acc


def fabric_mat(name, image=None, **k):
    m, nt, out = node_mat(name); nt.links.new(fabric_shader(nt, image, **k), out.inputs[0]); return m


def hair_mat(name, melanin=.55, red=.3, rough=.32, coat=.1):
    m, nt, out = node_mat(name)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = melanin; h.inputs['Melanin Redness'].default_value = red
    h.inputs['Roughness'].default_value = rough; h.inputs['Coat'].default_value = coat
    h.inputs['Random Roughness'].default_value = .3
    nt.links.new(h.outputs[0], out.inputs[0]); return m


def simple_mat(name, col, rough=.5, metal=0, emit=0):
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    nt.links.new(b.outputs[0], out.inputs[0]); return m


def eye_mat(name):
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img(os.path.join(D, 'eyes', 'materials', 'brown_eye.png'))
    nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .05
    b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .0
    nt.links.new(b.outputs[0], out.inputs[0]); return m


# ---------------------------------------------------------------- personnage
class Human:
    """
    spec : name, targets [(rel, w)], race {'caucasian':..,'asian':..,'african':..} (pour les expressions),
           skin (rgb), outfit: fonction(centroïdes MH, joints) -> indices de matériau par face, mats: liste
    """
    def __init__(self, spec):
        B = base(); self.spec = spec; self.name = spec['name']
        V = apply_targets(B.V, spec['targets'])
        self.Vmh = V
        self.J = {g: V[B.group_verts(g)].mean(0) for g in B.G if g.startswith('joint')}
        self.ground = float(-to_bl(self.J['joint-ground'])[2])
        body = B.G['body'] + B.G['helper-upper-teeth'] + B.G['helper-lower-teeth'] + B.G['helper-tongue']
        nb = len(B.G['body']); nt_ = len(B.G['helper-upper-teeth']) + len(B.G['helper-lower-teeth'])
        # -------- maillage
        me = bpy.data.meshes.new(self.name + '_corps')
        faces = [B.F[i] for i in body]
        me.from_pydata(to_bl(V).tolist(), [], faces)
        uvl = me.uv_layers.new(name='UVMap')
        loops_uv = np.array([B.VT[t] for i in body for t in B.FT[i]])
        uvl.data.foreach_set('uv', loops_uv.ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(faces))
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        self.body = ob
        faces_all = faces; faces = [B.F[i] for i in B.G['body']]
        # matériau unique : peau + couches de vêtements découpées par zones (coordonnées de repos)
        self.faces = faces; faces = faces_all
        Pb = to_bl(V); bmin = Pb.min(0); bsize = Pb.max(0) - bmin
        layers = spec['layers'](self)          # [(nom, builder(nt)->BSDF, termes, gonflement)]
        m, nt, out = node_mat(self.name + '_corps')
        tc = nt.nodes.new('ShaderNodeTexCoord')
        pos = nt.nodes.new('ShaderNodeVectorMath'); pos.operation = 'MULTIPLY_ADD'
        nt.links.new(tc.outputs['Generated'], pos.inputs[0]); pos.inputs[1].default_value = tuple(bsize); pos.inputs[2].default_value = tuple(bmin)
        sh = skin_shader(nt, spec['skin'], lip=spec.get('lip', (.62, .25, .25)))
        puff = np.zeros(len(V))
        for nm, build, terms, pf in layers:
            mk = zone_nodes(nt, pos.outputs[0], terms)
            mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mk, mx.inputs[0]); nt.links.new(sh, mx.inputs[1]); nt.links.new(build(nt), mx.inputs[2]); sh = mx.outputs[0]
            if pf: puff = np.maximum(puff, zone_np(Pb, terms, .02) * pf)
        nt.links.new(sh, out.inputs[0]); me.materials.append(m)
        me.materials.append(simple_mat(self.name + '_dents', (.92, .9, .84), .25)); me.materials.append(simple_mat(self.name + '_langue', (.75, .35, .38), .4))
        mi = np.zeros(len(faces), int); mi[nb:nb + nt_] = 1; mi[nb + nt_:] = 2; me.polygons.foreach_set('material_index', mi)
        if puff.max() > 0:
            vg = ob.vertex_groups.new(name='gonfle')
            for v in np.nonzero(puff > 1e-4)[0]: vg.add([int(v)], float(puff[v] / puff.max()), 'REPLACE')
            self.puff_max = float(puff.max())
        else: self.puff_max = 0
        # -------- expressions (clés de forme)
        ob.shape_key_add(name='Basis', from_mix=False)
        race = spec.get('race', {'caucasian': 1})
        def unit(n):
            d = np.zeros_like(V)
            for r, w in race.items():
                i, dd = target(f'expression/units/{r}/{n}'); d[i] += dd * w
            return d
        EX = {'sourire': [('mouth-corner-puller', 1.0), ('mouth-elevation', .25)],
              'rire': [('mouth-open', .55), ('mouth-corner-puller', .9), ('mouth-part-later', .4)],
              'ouvre': [('mouth-open', .8)],
              'cligne': [('eye-left-closure', 1), ('eye-right-closure', 1)],
              'plisse': [('eye-left-slit', .7), ('eye-right-slit', .7)],
              'sourcils': [('eyebrows-left-up', .8), ('eyebrows-right-up', .8)],
              'narquois': [('eyebrows-left-down', .5), ('mouth-corner-puller', .5), ('eye-right-slit', .4)]}
        for k, lst in EX.items():
            d = sum(unit(n) * w for n, w in lst)
            sk = ob.shape_key_add(name=k, from_mix=False)
            sk.data.foreach_set('co', to_bl(V + d).ravel())
        # -------- squelette
        self.build_armature()
        # -------- yeux
        self.build_eyes()
        # -------- modificateurs
        if self.puff_max:
            dm = ob.modifiers.new('gonfle', 'DISPLACE'); dm.vertex_group = 'gonfle'; dm.strength = self.puff_max; dm.mid_level = 0
        am = ob.modifiers.new('squelette', 'ARMATURE'); am.object = self.arm
        sd = ob.modifiers.new('lisse', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
        ob.parent = self.arm

    # ---------- squelette game_engine (53 os)
    def build_armature(self):
        B = base(); V = self.Vmh
        rig = json.load(open(os.path.join(D, 'rigs', 'rig.game_engine.json')))
        W = json.load(open(os.path.join(D, 'rigs', 'weights.game_engine.json')))['weights']
        def pos(spec):
            st = spec.get('strategy')
            if st == 'CUBE': return to_bl(self.J[spec['cube_name']])
            if st == 'MEAN': return to_bl(V[spec['vertex_indices']].mean(0))
            if st == 'VERTEX': return to_bl(V[spec['vertex_index']])
            return np.array(spec['default_position'])
        ad = bpy.data.armatures.new(self.name + '_os'); arm = bpy.data.objects.new(self.name + '_rig', ad)
        bpy.context.scene.collection.objects.link(arm); self.arm = arm
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        eb = {}
        for n, b in rig.items():
            e = ad.edit_bones.new(n); e.head = Vector(pos(b['head'])); e.tail = Vector(pos(b['tail']))
            if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .02))
            e.roll = b['roll']; eb[n] = e
        for n, b in rig.items():
            if b['parent']: eb[n].parent = eb[b['parent']]; eb[n].use_connect = False
        bpy.ops.object.mode_set(mode='OBJECT')
        for n, lst in W.items():
            vg = self.body.vertex_groups.new(name=n)
            for vi, w in lst: vg.add([vi], w, 'REPLACE')
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        self.rest = {b.name: b.matrix_local.copy() for b in ad.bones}

    def build_eyes(self):
        B = base(); V = self.Vmh
        fol = os.path.join(D, 'eyes', 'high-poly')
        ev, evt, ef, eft = [], [], [], []
        for ln in open(os.path.join(fol, 'high-poly.obj')):
            if ln.startswith('v '): ev.append([float(x) for x in ln.split()[1:4]])
            elif ln.startswith('vt '): evt.append([float(x) for x in ln.split()[1:3]])
            elif ln.startswith('f '):
                p = [t.split('/') for t in ln.split()[1:]]; ef.append([int(a[0]) - 1 for a in p]); eft.append([int(a[1]) - 1 for a in p])
        sc = {}; rows = []; inv = False
        for ln in open(os.path.join(fol, 'high-poly.mhclo')):
            a = ln.split()
            if not a or a[0].startswith('#'): continue
            if a[0] in ('x_scale', 'y_scale', 'z_scale'):
                ax = 'xyz'.index(a[0][0]); sc[ax] = abs(B.V[int(a[1])][ax] - B.V[int(a[2])][ax]) / float(a[3])
            elif a[0] == 'verts': inv = True
            elif inv and len(a) == 9:
                rows.append(a)
            elif inv and len(a) != 9 and rows: inv = False
        sc_now = {}
        for ln in open(os.path.join(fol, 'high-poly.mhclo')):
            a = ln.split()
            if a and a[0] in ('x_scale', 'y_scale', 'z_scale'):
                ax = 'xyz'.index(a[0][0]); sc_now[ax] = abs(V[int(a[1])][ax] - V[int(a[2])][ax]) / float(a[3])
        P = []
        for a in rows:
            i = [int(x) for x in a[:3]]; w = [float(x) for x in a[3:6]]; o = [float(x) for x in a[6:9]]
            p = sum(V[i[k]] * w[k] for k in range(3)) + np.array([o[0] * sc_now[0], o[1] * sc_now[1], o[2] * sc_now[2]])
            P.append(p)
        P = np.array(P)
        me = bpy.data.meshes.new(self.name + '_yeux'); me.from_pydata(to_bl(P).tolist(), [], ef)
        uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', np.array([evt[t] for f in eft for t in f]).ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(ef))
        me.materials.append(eye_mat(self.name + '_oeil'))
        ob = bpy.data.objects.new(self.name + '_yeux', me); bpy.context.scene.collection.objects.link(ob)
        vg = ob.vertex_groups.new(name='head'); vg.add(list(range(len(P))), 1.0, 'REPLACE')
        am = ob.modifiers.new('squelette', 'ARMATURE'); am.object = self.arm; ob.parent = self.arm
        sd = ob.modifiers.new('lisse', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
        self.eyes = ob

    # ---------- utilitaires de surface (en coordonnées MH)
    def head_center(self):
        if hasattr(self, '_C'): return self._C
        V = self.Vmh; J = self.J; ey = J['joint-l-eye'][1]
        body = sorted({v for f in self.faces for v in f}); P = V[body]
        top = P[:, 1].max()
        sk = P[(P[:, 1] > ey) & (np.abs(P[:, 0]) < 1.2)]
        zmin = sk[:, 2].min(); fr = P[(P[:, 1] > ey + .35) & (np.abs(P[:, 0]) < .3)]; zmax = fr[:, 2].max()
        r = (zmax - zmin) / 2
        self._C = np.array([0., top - r * 1.02, (zmax + zmin) / 2]); self._r = r
        # rayon du crâne par direction (grille latitude/longitude), pour poser les cheveux sur la surface
        head = P[(P[:, 1] > J['joint-neck'][1] + .2)]
        u = head - self._C; R = np.linalg.norm(u, axis=1); u /= R[:, None]
        th = np.arccos(np.clip(u[:, 1], -1, 1)); ph = np.arctan2(u[:, 0], u[:, 2])
        G = np.zeros((60, 120)); ti = np.clip((th / np.pi * 60).astype(int), 0, 59); pi = ((ph + np.pi) / (2 * np.pi) * 120).astype(int) % 120
        np.maximum.at(G, (ti, pi), R)
        for _ in range(4):   # bouche les trous
            Gp = np.pad(G, ((1, 1), (0, 0)), mode='edge'); N = np.maximum.reduce([Gp[:-2], Gp[2:], np.roll(G, 1, 1), np.roll(G, -1, 1)])
            G = np.where(G == 0, N, G)
        self._G = G
        return self._C

    def head_r(self, d):
        """rayon du crâne dans la direction d (N,3)"""
        self.head_center(); d = d / np.linalg.norm(d, axis=-1, keepdims=True)
        th = np.arccos(np.clip(d[..., 1], -1, 1)); ph = np.arctan2(d[..., 0], d[..., 2])
        ti = np.clip((th / np.pi * 60).astype(int), 0, 59); pi = ((ph + np.pi) / (2 * np.pi) * 120).astype(int) % 120
        G = self._G
        return np.maximum.reduce([G[ti, pi], G[np.clip(ti + 1, 0, 59), pi], G[np.clip(ti - 1, 0, 59), pi], G[ti, (pi + 1) % 120], G[ti, (pi - 1) % 120]])

    def attach_to_bone(self, ob, bone='head'):
        """parente un objet (modélisé dans la pose de repos) à un os, sans le déplacer"""
        ob.parent = self.arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
        pb = self.arm.pose.bones[bone]
        M = self.arm.matrix_world @ self.rest[bone] @ Matrix.Translation((0, pb.bone.length, 0))
        ob.matrix_parent_inverse = M.inverted()

    # ---------- cheveux (courbes rendues comme de vrais cheveux)
    def scalp_points(self, n, keep, seed=1):
        """échantillonne des racines sur les faces du crâne. keep(u) : u = direction depuis le centre de la tête"""
        rng = np.random.default_rng(seed); V = self.Vmh; C = self.head_center()
        tri = []
        for f in self.faces:
            c = V[f].mean(0); u = c - C; r = np.linalg.norm(u)
            if r > 2.2: continue
            if keep(u / r): tri.append(f)
        tri = np.array(tri)
        area = np.array([np.linalg.norm(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])) for f in tri])
        pick = rng.choice(len(tri), n, p=area / area.sum())
        a = rng.random((n, 2)); m = a.sum(1) > 1; a[m] = 1 - a[m]
        f = tri[pick]
        half = rng.random(n) < .5
        k1 = np.where(half, f[:, 1], f[:, 2]); k2 = np.where(half, f[:, 2], f[:, 3])
        p = V[f[:, 0]] + (V[k1] - V[f[:, 0]]) * a[:, :1] + (V[k2] - V[f[:, 0]]) * a[:, 1:]
        return p

    def curves_obj(self, name, strands, radius, mat, bone='head'):
        """strands : liste de tableaux (k,3) en coordonnées MH"""
        cv = bpy.data.hair_curves.new(name)
        sizes = [len(s) for s in strands]; cv.add_curves(sizes)
        P = to_bl(np.concatenate(strands))
        cv.position_data.foreach_set('vector', P.ravel())
        rad = cv.attributes.new('radius', 'FLOAT', 'POINT')
        R = np.concatenate([radius * np.linspace(1, .35, k) for k in sizes])
        rad.data.foreach_set('value', R)
        cv.materials.append(mat)
        ob = bpy.data.objects.new(name, cv); bpy.context.scene.collection.objects.link(ob)
        self.attach_to_bone(ob, bone); return ob

    def surface_offset(self, p, C, h):
        u = p - C; return C + u * (1 + h / np.linalg.norm(u, axis=-1, keepdims=True))


# ---------------------------------------------------------------- pose (angles « humains »)
def swing(a, b):
    a = Vector(a).normalized(); b = Vector(b).normalized()
    return a.rotation_difference(b)


class Poser:
    """Pose un personnage avec des angles simples, comme une marionnette articulée :
       rot[bone] = quaternion appliqué dans le repère de repos (porté par le parent)
       aim[bone] = direction voulue de l'os, exprimée dans le repère du personnage au repos,
                   portée par la rotation du parent (les bras suivent le buste, etc.)"""
    ORDER = None

    def __init__(self, h):
        self.h = h; arm = h.arm.data
        if Poser.ORDER is None or True:
            order = []
            def rec(b):
                order.append(b.name); [rec(c) for c in b.children]
            for b in arm.bones:
                if b.parent is None: rec(b)
            self.order = order

    def apply(self, rot, aim, root_loc=(0, 0, 0), local=None, twist=None, write=True, absolute=()):
        local = local or {}; twist = twist or {}
        h = self.h; R = h.rest; W = {}
        pbs = h.arm.pose.bones
        for n in self.order:
            b = h.arm.data.bones[n]
            Rb = R[n]
            if b.parent:
                p = b.parent.name; W0 = W[p] @ R[p].inverted() @ Rb
            else:
                W0 = Matrix.Translation(root_loc) @ Rb
            R0 = W0.to_quaternion()
            if n in aim:
                anc = b.parent
                while anc is not None and anc.name in aim: anc = anc.parent
                carry = (W[anc.name] @ R[anc.name].inverted()).to_quaternion() if (anc and n not in absolute) else Quaternion()
                d = carry @ Vector(aim[n]).normalized()
                y0 = R0 @ Vector((0, 1, 0))
                Q = swing(y0, d) @ R0
                if n in twist:  # torsion autour de l'os
                    Q = Q @ Quaternion((0, 1, 0), twist[n])
            elif n in rot:
                q = rot[n]; Rq = Rb.to_quaternion()
                Q = W0.to_quaternion() @ (Rq.inverted() @ q @ Rq)
            else:
                Q = R0
            if n in local: Q = Q @ local[n]
            Wn = Matrix.Translation(W0.to_translation()) @ Q.to_matrix().to_4x4()
            W[n] = Wn
            # rotation locale de l'os = W0^-1 * Wn
            L = (W0.inverted() @ Wn)
            if write:
                pb = pbs[n]; pb.rotation_quaternion = L.to_quaternion()
                if not b.parent: pb.location = (Rb.to_3x3().inverted() @ Vector(root_loc))
        return W


def E(x=0, y=0, z=0):
    """rotation (radians) autour des axes du personnage : x = gauche, y = arrière, z = haut"""
    return (Quaternion((0, 0, 1), z) @ Quaternion((0, 1, 0), y) @ Quaternion((1, 0, 0), x))
