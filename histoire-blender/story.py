# Reconstruit « Le bracelet rouge » dans Blender à partir de bake.json (exporté par bake.js)
# et rend les images en Cycles : matériaux physiques, arêtes arrondies, vrais cheveux (mèches),
# visages HD, ciel physique, lumière des pièces, profondeur de champ.
# blender -b -P story.py -- bake.json dossier_sortie largeur hauteur échantillons debut fin [pas]
import bpy, bmesh, sys, os, json, math, base64, time
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
BAKE, OUT = a[0], a[1]
W, H, SPP, F0, F1 = int(a[2]), int(a[3]), int(a[4]), int(a[5]), int(a[6])
STEP = int(a[7]) if len(a) > 7 else 1
os.makedirs(OUT, exist_ok=True)
D = json.load(open(BAKE))
FR = D["frames"]; F1 = min(F1, len(FR))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = SPP; sc.cycles.use_denoising = False
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 6
sc.cycles.sample_clamp_indirect = 4.0; sc.cycles.blur_glossy = 1.0
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'
sc.view_settings.exposure = 0.0

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]

# ------------------------------------------------------------------ monde
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
wn = world.node_tree; bg = wn.nodes["Background"]
sky = wn.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'NISHITA'
sky.sun_disc = False; sky.sun_elevation = math.radians(52); sky.sun_rotation = math.radians(150); sky.air_density = 1.2; sky.dust_density = 1.5
wn.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.32

root = bpy.data.objects.new("three", None); sc.collection.objects.link(root)
root.rotation_euler = (math.pi / 2, 0, 0)          # y vers le haut (three.js) -> z vers le haut (Blender)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.6; sun.data.angle = math.radians(2.5); sun.data.color = (1, 0.92, 0.8)
d = Vector((25, -30, 60)).normalized()          # direction du soleil de la version three.js
sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

# ------------------------------------------------------------------ textures
TEXDIR = os.path.join(OUT, "_tex"); os.makedirs(TEXDIR, exist_ok=True)
IMGS = []
for i, t in enumerate(D["texs"]):
    if str(i) in D["faces"]:
        p = os.path.join(HERE, "faces", D["faces"][str(i)] + ".png")
    else:
        p = os.path.join(TEXDIR, f"t{i}.png")
        open(p, "wb").write(base64.b64decode(t["url"].split(",", 1)[1]))
    IMGS.append(bpy.data.images.load(p, check_existing=True))

# ------------------------------------------------------------------ matériaux
def make_mat(i, m):
    M = bpy.data.materials.new(f"m{i}"); M.use_nodes = True
    nt = M.node_tree; b = nt.nodes["Principled BSDF"]
    col = lin(m["col"]); face = str(m["map"]) in D["faces"]
    rough = m["rough"]
    # rendu plus « vrai » : plastique satiné pour les blocs, métal brillant pour l'or
    rough = 0.32 + 0.4 * rough if m["metal"] < 0.3 else 0.25
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = m["metal"]
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["Base Color"].default_value = col
    if m["map"] >= 0:
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = IMGS[m["map"]]
        tx.interpolation = 'Cubic' if face else 'Linear'
        if m["rep"] != [1, 1]:
            uv = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (m["rep"][0], m["rep"][1], 1)
            nt.links.new(uv.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1; mix.inputs[6].default_value = col
        nt.links.new(tx.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        if m["tr"] or face:
            nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"]); M.blend_method = 'HASHED'
        if face:
            b.inputs["Roughness"].default_value = 0.45
    elif m["tr"] and m["op"] < 1:
        b.inputs["Alpha"].default_value = m["op"]
    if m["emI"] > 0 and m["em"] != "000000":
        b.inputs["Emission Color"].default_value = lin(m["em"])
        b.inputs["Emission Strength"].default_value = m["emI"] * 2.2
    if m["basic"] and not face and m["map"] < 0:      # couleurs « non éclairées » (ciel, lumières…)
        b.inputs["Emission Color"].default_value = col; b.inputs["Emission Strength"].default_value = 0.6
    return M
MATS = [make_mat(i, m) for i, m in enumerate(D["mats"])]

# peau : diffusion sous la surface
SKINS = {c["skin"].lstrip('#').lower() for c in D["chars"]}
for M, m in zip(MATS, D["mats"]):
    if m["col"].lower() in SKINS and m["map"] < 0:
        b = M.node_tree.nodes["Principled BSDF"]
        b.inputs["Subsurface Weight"].default_value = 0.25
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25); b.inputs["Subsurface Scale"].default_value = 0.06
        b.inputs["Roughness"].default_value = 0.5

# ------------------------------------------------------------------ géométries
def make_mesh(i, g):
    me = bpy.data.meshes.new(f"g{i}")
    P = g["pos"]; nv = len(P) // 3
    verts = [(P[3*k], P[3*k+1], P[3*k+2]) for k in range(nv)]
    idx = g["idx"] or list(range(nv))
    tris = [tuple(idx[3*k:3*k+3]) for k in range(len(idx) // 3)]
    me.from_pydata(verts, [], tris)
    if g["uv"]:
        U = g["uv"]; uvl = me.uv_layers.new(name="UV")
        for l in me.loops: v = l.vertex_index; uvl.data[l.index].uv = (U[2*v], U[2*v+1])
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if g["type"] in ("BoxGeometry", "PlaneGeometry", "CircleGeometry"):
        bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges, delimit={'UV'})
    bm.to_mesh(me); bm.free()
    smooth = g["type"] in ("SphereGeometry", "CylinderGeometry", "ConeGeometry")
    for p in me.polygons: p.use_smooth = smooth or g["type"] == "BoxGeometry"
    if hasattr(me, "use_auto_smooth"):
        me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(35)
    return me
GEOS = [make_mesh(i, g) for i, g in enumerate(D["geos"])]

def bevel_for(g):
    p = g["par"] or {}
    if g["type"] == "BoxGeometry":
        m = min(p.get("width", 1), p.get("height", 1), p.get("depth", 1))
        return min(0.12, m * 0.18) if m > 0.05 else 0
    if g["type"] == "CylinderGeometry":
        return min(0.1, min(p.get("radiusTop", 1) or 1, p.get("height", 1)) * 0.15)
    return 0

# ------------------------------------------------------------------ objets
OB = []
for i, n in enumerate(D["nodes"]):
    if n["k"] == 'g':
        o = bpy.data.objects.new(f"n{i}", None)
    else:
        o = bpy.data.objects.new(f"n{i}", GEOS[n["g"]])
        o.data.materials.append(None) if not o.data.materials else None
        o.material_slots[0].link = 'OBJECT'
        bw = bevel_for(D["geos"][n["g"]])
        if bw:
            md = o.modifiers.new("bev", 'BEVEL'); md.width = bw; md.segments = 3
            md.limit_method = 'ANGLE'; md.angle_limit = math.radians(40); md.harden_normals = False
    o.rotation_mode = 'QUATERNION'
    sc.collection.objects.link(o); OB.append(o)
for i, n in enumerate(D["nodes"]):
    OB[i].parent = OB[n["p"]] if n["p"] >= 0 else root

# ------------------------------------------------------------------ vrais cheveux
def hair_mat(col):
    M = bpy.data.materials.new("hair_" + col); M.use_nodes = True; nt = M.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'BSDF_PRINCIPLED': nt.nodes.remove(nd)
    hb = nt.nodes.new("ShaderNodeBsdfHairPrincipled"); hb.parametrization = 'COLOR'
    c = lin(col); hb.inputs["Color"].default_value = c
    hb.inputs["Roughness"].default_value = 0.35; hb.inputs["Radial Roughness"].default_value = 0.6; hb.inputs["Coat"].default_value = 0.15
    nt.links.new(hb.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return M

def add_hair(o, col, style, dense):
    me = o.data
    area = sum(p.area for p in me.polygons)
    o.data.materials.append(hair_mat(col)) if len(o.data.materials) < 2 else None
    o.material_slots[0].link = 'OBJECT'
    md = o.modifiers.new("hair", 'PARTICLE_SYSTEM'); ps = md.particle_system.settings
    ps.type = 'HAIR'; ps.use_advanced_hair = True
    ps.count = int(min(260, max(30, area * dense)))
    ps.hair_length = 0.07 if style != 'long' else 0.09
    ps.emit_from = 'FACE'; ps.use_emit_random = True; ps.use_even_distribution = True
    ps.normal_factor = 0.05; ps.factor_random = 0.01; ps.brownian_factor = 0.0
    ps.child_type = 'INTERPOLATED'; ps.rendered_child_count = 8; ps.child_percent = 3
    ps.clump_factor = 0.55; ps.clump_shape = -0.2; ps.roughness_1 = 0.012; ps.roughness_2 = 0.02; ps.roughness_endpoint = 0.01
    ps.child_length = 0.9; ps.child_length_threshold = 0.2
    ps.root_radius = 0.006; ps.tip_radius = 0.0; ps.radius_scale = 1.0
    ps.material = 2; ps.display_step = 3; ps.render_step = 4
    ps.use_hair_bspline = True
    # le volume reste visible sous les mèches
    md.particle_system.seed = len(o.name)
    if o.data.users > 1: pass

SM = {}
def strand_mat(o, col):
    # matière « mèches » : stries fines le long des mèches, reflets anisotropes comme de vrais cheveux
    if col not in SM:
        M = bpy.data.materials.new("strands_" + col); M.use_nodes = True; nt = M.node_tree; b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs["Scale"].default_value = 14; wv.inputs["Distortion"].default_value = 6
        wv.inputs["Detail"].default_value = 4; wv.inputs["Detail Scale"].default_value = 2
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        c = lin(col); dark = [x * 0.45 for x in c[:3]] + [1]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = dark; mx.inputs[7].default_value = c
        nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.38; b.inputs["Anisotropic"].default_value = 0.8
        b.inputs["Coat Weight"].default_value = 0.2; b.inputs["Sheen Weight"].default_value = 0.4
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.35; bm.inputs["Distance"].default_value = 0.02
        nt.links.new(wv.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
        SM[col] = M
    o.material_slots[0].link = 'DATA'; o.data.materials[0] = SM[col]
    STRAND.add(o.name)
STRAND = set()
seen = set()
for c in D["chars"]:
    for h in c["hair"]:
        o = OB[h]
        if o.data.name in seen:              # chaque cheveu a sa propre géométrie dans three.js
            o.data = o.data.copy()
        seen.add(o.data.name)
        add_hair(o, c["col"], c["style"], 160)
        strand_mat(o, c["col"])
    if c["beard"] >= 0:
        add_hair(OB[c["beard"]], c["col"], 'short', 120)

# ------------------------------------------------------------------ lumière des pièces
ROOMS = {  # set : (centre x, centre z three.js, largeur, profondeur, hauteur, puissance, couleur)
    'nursery': (300, 0, 40, 40, 22, 2400, (1, .82, .55)),
    'class':   (400, 0, 40, 40, 16, 4200, (1, .96, .9)),
    'hall':    (500, -45, 16, 100, 14, 6500, (1, .95, .85)),
    'home':    (600, 0, 40, 40, 16, 4000, (1, .9, .78)),
    'kinder':  (700, 0, 40, 40, 15, 4200, (1, .96, .9)),
}
RL = {}
for k, (x, z, w, dd, h, pw, col) in ROOMS.items():
    L = bpy.data.lights.new("room_" + k, 'AREA'); L.shape = 'RECTANGLE'; L.size = w * 0.8; L.size_y = dd * 0.8
    L.energy = pw; L.color = col
    o = bpy.data.objects.new("room_" + k, L); o.location = (x, -z, h - 0.3); sc.collection.objects.link(o)
    f = bpy.data.lights.new("fill_" + k, 'AREA'); f.shape = 'RECTANGLE'; f.size = w * 0.7; f.size_y = h * 0.6; f.energy = pw * 0.25; f.color = col
    fo = bpy.data.objects.new("fill_" + k, f); fo.location = (x, -(z + dd / 2 - 0.5), h * 0.45)
    fo.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(fo)
    RL[k] = (o, fo)

# ------------------------------------------------------------------ pluie
RAIN = []
rmat = bpy.data.materials.new("rain"); rmat.use_nodes = True
rb = rmat.node_tree.nodes["Principled BSDF"]; rb.inputs["Base Color"].default_value = (0.8, 0.9, 1, 1)
rb.inputs["Transmission Weight"].default_value = 0.6; rb.inputs["Roughness"].default_value = 0.1
rb.inputs["Emission Color"].default_value = (0.75, 0.85, 1, 1); rb.inputs["Emission Strength"].default_value = 0.08
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.012, depth=1.0)
drop = bpy.context.active_object; drop.data.materials.append(rmat); drop.hide_render = True
sc.collection.objects.unlink(drop) if drop.name in sc.collection.objects else None
for i in range(420):
    o = bpy.data.objects.new(f"rain{i}", drop.data); o.parent = root; o.hide_render = True
    sc.collection.objects.link(o); RAIN.append(o)

# ------------------------------------------------------------------ caméra
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.parent = root; cam.rotation_mode = 'QUATERNION'
cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_start = 0.1; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 3.2; cam.data.dof.aperture_blades = 6

# ------------------------------------------------------------------ état par image
def apply(f):
    for ch in FR[f]["ch"]:
        k, px, py, pz, qx, qy, qz, qw, sx, sy, sz, v, mi = ch
        o = OB[k]
        o.location = (px, py, pz); o.rotation_quaternion = (qw, qx, qy, qz); o.scale = (sx, sy, sz)
        if o.type == 'MESH':
            o.hide_render = not v
            if mi >= 0 and o.name not in STRAND: o.material_slots[0].material = MATS[mi]

def frame_setup(f):
    fr = FR[f]; c = fr["cam"]
    cam.location = c[:3]; cam.rotation_quaternion = (c[6], c[3], c[4], c[5])
    cam.data.angle_y = math.radians(c[7])
    look = Vector(fr["look"]); pos = Vector(c[:3])
    cam.data.dof.focus_distance = max(1.0, (look - pos).length)
    st = fr["set"]
    for k, (o, fo) in RL.items(): o.hide_render = fo.hide_render = (k != st)
    outdoor = st in ("plaza", "course")
    sun.data.energy = 2.8 if outdoor else 0.0
    bg.inputs["Strength"].default_value = 0.25 if outdoor else 0.0
    if fr["rain"]:
        r = fr["rain"]
        for i, o in enumerate(RAIN):
            a_ = Vector(r[6*i:6*i+3]); b_ = Vector(r[6*i+3:6*i+6])
            o.location = (a_ + b_) / 2; o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = (a_ - b_).normalized().to_track_quat('Z', 'Y')
            o.scale = (1, 1, (a_ - b_).length); o.hide_render = False
    else:
        for o in RAIN: o.hide_render = True

for f in range(0, F0): apply(f)
t0 = time.time(); n = 0
for f in range(F0, F1):
    apply(f)
    if (f - F0) % STEP: continue
    p = os.path.join(OUT, f"{f:05d}.png")
    if os.path.exists(p): continue
    frame_setup(f)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True); n += 1
    print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", n, "images", round(time.time() - t0, 1), "s")
