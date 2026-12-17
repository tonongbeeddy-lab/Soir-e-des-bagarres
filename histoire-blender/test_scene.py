# Scène de test : la place entourée de grands immeubles, le héros et Kai. Usage :
# blender -b -P test_scene.py -- sortie.png largeur hauteur échantillons
import bpy, sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, lib; importlib.reload(lib)
from lib import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/test.png"
W, H, SPP = (int(argv[1]), int(argv[2]), int(argv[3])) if len(argv) > 3 else (540, 960, 32)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = os.environ.get('ENGINE','CYCLES')
sc.eevee.taa_render_samples = 32; sc.eevee.use_gtao = True; sc.eevee.use_soft_shadows = True; sc.eevee.shadow_cascade_size = '2048'; sc.eevee.use_ssr = True
sc.view_settings.exposure = -0.6; sc.cycles.device = 'CPU'
sc.cycles.samples = SPP; sc.cycles.use_denoising = False
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.view_settings.look = 'None'

# ciel physique + soleil
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes["Background"]
skyn = nt.nodes.new("ShaderNodeTexSky"); skyn.sky_type = 'NISHITA'; skyn.sun_elevation = math.radians(38); skyn.sun_rotation = math.radians(200)
nt.links.new(skyn.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sun.data.energy = 4.2; sun.data.angle = math.radians(3)
sun.data.color = (1, 0.93, 0.82); sun.rotation_euler = (math.radians(50), math.radians(8), math.radians(20)); sc.collection.objects.link(sun)

# sol et place
box("ground", (600, 600, 1), (0, 0, -0.5), mat('#8d939a', 0.85), bev=0)
cyl("plaza", 34, 0.06, (0, 0, 0.03), mat('#ddd5c6', 0.8), bev=0, seg=96)
for i, (c, r) in enumerate((('#e8402e', 16), ('#ffcf1f', 11.5), ('#2fc65a', 7))):
    cyl("ring", r, 0.06, (0, -6, 0.07 + i * 0.01), mat(c, 0.55), bev=0, seg=96)

# immeubles : façades à fenêtres procédurales
def tower_mat(col, glass):
    m = bpy.data.materials.new("tower"); m.use_nodes = True; t = m.node_tree
    b = t.nodes["Principled BSDF"]
    tc = t.nodes.new("ShaderNodeTexCoord"); br = t.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.35; br.offset = 0; br.squash = 1
    br.inputs["Mortar Size"].default_value = 0.35; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.2
    br.inputs["Color1"].default_value = hexrgb(glass); br.inputs["Color2"].default_value = hexrgb(glass); br.inputs["Mortar"].default_value = hexrgb(col)
    t.links.new(tc.outputs["Object"], br.inputs["Vector"])
    t.links.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = t.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    t.links.new(br.outputs["Fac"], inv.inputs[1])
    mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.6; mr.inputs[4].default_value = 0.12
    t.links.new(inv.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs["Roughness"])
    mt = t.nodes.new("ShaderNodeMapRange"); mt.inputs[3].default_value = 0.0; mt.inputs[4].default_value = 0.6
    t.links.new(inv.outputs[0], mt.inputs[0]); t.links.new(mt.outputs[0], b.inputs["Metallic"])
    return m
cols = [('#e9e2d6', '#3f6f9c'), ('#cfd8e2', '#2f5a85'), ('#e6d3bb', '#4b77a3'), ('#bfc8d2', '#244a70'), ('#efe6da', '#5c86b0')]
for i in range(46):
    a = R.random() * math.tau; r = 55 + R.random() * 130
    x, y = math.cos(a) * r, math.sin(a) * r + 30
    if y < 28 and abs(x) < 75: continue
    h = 60 + R.random() * 170; w = 14 + R.random() * 14; d = 14 + R.random() * 14
    c = cols[i % len(cols)]
    o = box("tower", (w, d, h), (x, y, h / 2), tower_mat(*c), bev=0)
# école : tour + auvent rouge + enseigne
school = box("school", (50, 24, 150), (0, 40, 75), tower_mat('#f2e8d8', '#5f9fd6'), bev=0)
box("awning", (52, 26, 14), (0, 39, 7), mat('#ef5b3a', 0.6), bev=0.3)
box("door", (14, 1, 10), (0, 25.9, 5), mat('#3a2a20', 0.5), bev=0.05)
for i in range(5): box("step", (20, 2.2, 0.6), (0, 24 - i * 1.8, 0.3 + i * 0.6), mat('#bdb6aa', 0.8), bev=0.05)
# arbres en fleurs
def tree(x, y, s=1, col='#f29bd0'):
    cyl("trunk", 0.5 * s, 6 * s, (x, y, 3 * s), mat('#6e4a2e', 0.8), bev=0.05)
    for k in range(7):
        sphere("leaf", (2.0 + R.random()) * s, (x + R.uniform(-1.6, 1.6) * s, y + R.uniform(-1.6, 1.6) * s, 6.5 * s + R.random() * 2 * s), mat(col, 0.7))
tree(-24, 20); tree(24, 20); tree(36, -4, 1, '#7fd35a')

# personnages
hero = Char("hero", '#2f7bff', 'spiky', shirt='#f6f6f6', pants='#17917f', br='rouge')
kai = Char("kai", '#f4f4ff', 'spiky', shirt='#161616', pants='#161616', sleeves='long', stripe='#22d14a', br='vert', skin='#e6b98e')
hero.hide(False); kai.hide(False)
hero.root.location = (1.6, 0, 0); hero.root.rotation_euler = (0, 0, math.radians(-12))
kai.root.location = (-2.4, 1.2, 0); kai.root.rotation_euler = (0, 0, math.radians(18))
hero.set_expr('sad'); kai.set_expr('grin')
hero.arms['L'].rotation_euler = (math.radians(-80), 0, 0)  # montre le bracelet rouge
kai.arms['R'].rotation_euler = (0, math.radians(-150), 0); kai.arms['L'].rotation_euler = (0, math.radians(150), 0)
hero.headc.rotation_euler = (math.radians(6), 0, 0)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 38; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
cam.location = (0.4, -13.5, 2.6)
tgt = empty("tgt", (-0.2, 0, 5.6)); con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
cam.data.dof.focus_object = tgt

sc.render.filepath = out
t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER_SECONDS", round(time.time() - t0, 1))
