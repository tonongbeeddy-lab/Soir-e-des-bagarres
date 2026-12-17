# Bibliothèque Blender : personnages en blocs, cheveux, visages, décor de ville.
import bpy, bmesh, math, os, random
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(7)

# ---------------------------------------------------------------- matériaux
_MATS = {}
def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]

def mat(col, rough=0.55, metal=0.0, emit=0.0, sss=0.0, name=None):
    key = (col, rough, metal, emit, sss)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(name or f"m_{col}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexrgb(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexrgb(col)
        b.inputs["Emission Strength"].default_value = emit
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.6, 0.3, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.08
    _MATS[key] = m
    return m

def img_mat(path, name, rough=0.6, alpha=False, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if alpha:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
        m.blend_method = 'HASHED'
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m

# ---------------------------------------------------------------- formes
def link(o, parent=None):
    bpy.context.collection.objects.link(o) if o.name not in bpy.context.collection.objects else None
    if parent: o.parent = parent
    return o

def bevel(o, w=0.08, seg=3):
    md = o.modifiers.new("bev", "BEVEL"); md.width = w; md.segments = seg; md.limit_method = 'NONE'
    for p in o.data.polygons: p.use_smooth = True
    o.data.use_auto_smooth = True if hasattr(o.data, "use_auto_smooth") else None
    return o

def box(name, size, loc, m, parent=None, bev=0.08):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; me.materials.append(m)
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    if bev: bevel(o, min(bev, min(size) * 0.3))
    return o

def cyl(name, r, h, loc, m, parent=None, seg=32, bev=0.06, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 if r2 is not None else r, depth=h)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; me.materials.append(m)
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    if bev: bevel(o, bev, 3)
    for p in me.polygons: p.use_smooth = True
    return o

def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale; me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def plane(name, w, h, loc, m, rot=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, 0))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; me.materials.append(m)
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- visage (décalque courbe)
FACE_MATS = {}
def face_mat(expr):
    if expr not in FACE_MATS:
        FACE_MATS[expr] = img_mat(os.path.join(HERE, "faces", f"{expr}.png"), f"face_{expr}", rough=0.45, alpha=True)
    return FACE_MATS[expr]

def face_decal(r, h, parent):
    me = bpy.data.meshes.new("face"); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    N, A = 16, math.radians(62)
    rows = []
    for j in range(2):
        row = []
        for i in range(N + 1):
            a = -A + 2 * A * i / N
            row.append(bm.verts.new((math.sin(a) * r, -math.cos(a) * r, (j - 0.5) * h)))
        rows.append(row)
    for i in range(N):
        f = bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
        for l, (u, v) in zip(f.loops, ((i / N, 0), ((i + 1) / N, 0), ((i + 1) / N, 1), (i / N, 1))): l[uv].uv = (u, v)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("face", me); o.parent = parent
    bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    for e in FACE_MATS.values(): pass
    return o

# ---------------------------------------------------------------- cheveux
def spike(name, base, tip, rad, m, parent):
    """Mèche : cône lissé et légèrement courbé, de base vers tip."""
    d = Vector(tip) - Vector(base); L = d.length
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=rad, radius2=0.01, depth=L)
    for v in bm.verts:  # courbure douce vers le bas/l'extérieur
        t = (v.co.z + L / 2) / L
        v.co.x += 0.18 * L * t * t
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); me.materials.append(m)
    bpy.context.collection.objects.link(o); o.parent = parent
    o.location = (Vector(base) + Vector(tip)) / 2
    o.rotation_euler = d.to_track_quat('Z', 'X').to_euler()
    sd = o.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    return o

def hair(head, style, col):
    """Cheveux en mèches 3D sculptées, posées sur la tête (rayon .62, haut à z=+.6)."""
    m = mat(col, rough=0.42, sss=0.0)
    top = 0.62
    if style == 'bald': return
    # calotte
    cap = sphere("cap", 0.68, (0, 0.03, top - 0.12), m, head, scale=(1, 1, 0.62))
    if style in ('spiky', 'short'):
        n = 26 if style == 'spiky' else 18
        ln = 0.75 if style == 'spiky' else 0.4
        for i in range(n):
            a = i / n * math.tau + R.uniform(-.15, .15)
            ring = 0.35 + 0.3 * R.random()
            bx, by = math.cos(a) * ring * 0.9, math.sin(a) * ring * 0.9 + 0.05
            bz = top + 0.05 - 0.1 * ring
            out = Vector((math.cos(a), math.sin(a), 0.9 + R.uniform(-.2, .4)))
            if math.sin(a) < -0.4:  # devant : mèches qui retombent sur le front
                out = Vector((math.cos(a) * 0.6, -0.9, -0.15))
            tip = Vector((bx, by, bz)) + out.normalized() * ln * R.uniform(0.7, 1.15)
            spike(f"sp{i}", (bx, by, bz), tip, 0.2 + 0.06 * R.random(), m, head)
        box("nape", (1.3, 0.35, 0.7), (0, 0.55, top - 0.55), m, head, bev=0.15)
    if style == 'long':
        box("back", (1.4, 0.4, 2.0), (0, 0.55, -0.15), m, head, bev=0.18)
        for s in (-1, 1): box("side", (0.28, 1.0, 1.6), (s * 0.66, 0.0, 0.0), m, head, bev=0.12)
        for i in range(7):
            x = -0.5 + i / 6
            spike(f"fr{i}", (x, -0.45, top), (x * 1.2 + 0.25, -0.68, top - 0.35), 0.16, m, head)
    if style == 'bob':
        box("back", (1.45, 0.4, 1.1), (0, 0.55, 0.15), m, head, bev=0.18)
        for s in (-1, 1): box("side", (0.28, 1.0, 1.0), (s * 0.68, 0.0, 0.15), m, head, bev=0.12)
        box("fringe", (1.3, 0.3, 0.35), (0.1, -0.5, top - 0.12), m, head, bev=0.12)
    if style == 'curly':
        for i in range(22):
            a = i / 22 * math.tau; z = top - 0.1 + 0.2 * (i % 3)
            sphere(f"cu{i}", 0.25, (math.cos(a) * 0.6, math.sin(a) * 0.6 + 0.08, z), m, head)
        sphere("cutop", 0.45, (0, 0.05, top + 0.25), m, head)

# ---------------------------------------------------------------- personnage
BR = {'vert': '#22d14a', 'jaune': '#ffd21f', 'rouge': '#ff2a2a'}

class Char:
    def __init__(self, name, hair_col, style='spiky', shirt='#f4f4f4', pants='#17917f', skin='#f0c8a0',
                 br=None, sleeves='short', stripe=None, beard=False, scale=1.0, shoes='#262626'):
        self.root = empty(name)
        self.root.scale = (scale,) * 3
        self.base = scale
        sk, sh, pa = mat(skin, 0.5, sss=0.15), mat(shirt, 0.62), mat(pants, 0.62)
        box("torso", (2, 1, 2), (0, 0, 3), sh, self.root, bev=0.12)
        if stripe: box("stripe", (2.03, 1.03, 0.25), (0, 0, 2.3), mat(stripe, 0.4), self.root, bev=0.05)
        self.head = empty("headpiv", (0, 0, 4), self.root)
        cyl("head", 0.62, 1.2, (0, 0, 0.62), sk, self.head, bev=0.18)
        cyl("neck", 0.3, 0.2, (0, 0, 0.05), sk, self.head, bev=0)
        self.headc = empty("headc", (0, 0, 0.62), self.head)
        self.face = face_decal(0.628, 1.16, self.headc)
        self.face.data.materials.append(face_mat('smile'))
        hair(self.headc, style, hair_col)
        if beard: box("beard", (1.05, 0.3, 0.45), (0, -0.52, -0.38), mat(hair_col, 0.5), self.headc, bev=0.12)
        self.arms, self.legs = {}, {}
        for side, x in (('L', -1.5), ('R', 1.5)):
            p = empty("arm" + side, (x, 0, 4), self.root)
            box("up", (1, 1, 0.85), (0, 0, -0.42), sh, p, bev=0.1)
            box("lo", (0.98, 0.98, 1.2), (0, 0, -1.42), sh if sleeves == 'long' else sk, p, bev=0.1)
            if stripe: box("st", (1.02, 1.02, 0.2), (0, 0, -0.9), mat(stripe, 0.4), p, bev=0.05)
            self.arms[side] = p
        self.brac = None
        if br:
            self.brac = box("brac", (1.12, 1.12, 0.3), (0, 0, -1.62), mat(BR[br], 0.25, emit=0.6), self.arms['L'], bev=0.06)
        self.cast = box("cast", (1.14, 1.14, 1.3), (0, 0, -1.35), mat('#ffffff', 0.8), self.arms['R'], bev=0.1)
        for side, x in (('L', -0.5), ('R', 0.5)):
            p = empty("leg" + side, (x, 0, 2), self.root)
            box("leg", (0.98, 0.98, 1.7), (0, 0, -0.85), pa, p, bev=0.08)
            box("shoe", (1.0, 1.06, 0.34), (0, -0.03, -1.84), mat(shoes, 0.5), p, bev=0.1)
            self.legs[side] = p
        self.hide(True)

    def hide(self, h):
        for o in [self.root] + list(self.root.children_recursive):
            o.hide_render = h; o.hide_viewport = h
        if not h: self.cast.hide_render = True

    def set_expr(self, e):
        self.face.data.materials[0] = face_mat(e)

    def set_br(self, col):
        if self.brac: self.brac.data.materials[0] = mat(BR[col], 0.25, emit=0.6)
