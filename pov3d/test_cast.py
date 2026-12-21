# Rendu test des personnages : blender -b -P test_cast.py -- sortie.png
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, mh, cast
from mathutils import Vector, Quaternion
out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/t.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
lina, tidji = cast.build_cast()
lina.arm.location = (-.45, 0, lina.ground); tidji.arm.location = (.5, 0, tidji.ground)
print('SOL',lina.ground,tidji.ground)
# pose : bras le long du corps, coudes un peu pliés
for h, smile in ((lina, 'sourire'), (tidji, 'rire')):
    p = mh.Poser(h)
    aim = {'upperarm_l': (.18, .05, -1), 'upperarm_r': (-.18, .05, -1), 'lowerarm_l': (.1, -.35, -1), 'lowerarm_r': (-.1, -.35, -1)}
    p.apply({'neck_01': mh.E(x=.05)}, aim)
    h.body.data.shape_keys.key_blocks[smile].value = 1
for o in sc.objects: print(o.name, o.type, [round(x, 2) for x in o.dimensions])
# studio
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .25, .28, 1)
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(mh.simple_mat('sol', (.5, .45, .4), .6))
def light(loc, e, s=2):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.size = s; o = bpy.data.objects.new('l', L); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.2)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
light((-2, -3, 3), 400); light((3, -2, 2), 150); light((0, 3, 3), 200)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
mode = os.environ.get('VIEW', 'full')
if mode == 'face':
    cam.location = (-.75, -.7, 1.66); cd.lens = 60; tgt = Vector((-.45, 0, 1.58))
elif mode == 'face2':
    cam.location = (.5, -.75, 1.5); cd.lens = 70; tgt = Vector((.5, 0, 1.46))
else:
    cam.location = (0, -4.2, 1.1); cd.lens = 32; tgt = Vector((0, 0, .9))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', 24)); sc.cycles.use_denoising = False
sc.render.resolution_x = 540; sc.render.resolution_y = 960; sc.render.filepath = out
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'
sc.cycles.device = 'CPU'; sc.render.threads_mode = 'AUTO'
bpy.ops.render.render(write_still=True)
