# La voiture détourée pour le motion design : python studio.py <dossier> <angles en degrés...>
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
import voiture
from nuit import lampe, viser, reglages
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .86, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
R, P = voiture.construire(); 
lampe('a', 'AREA', (0, 0, 5), 190, (1, .97, .92), 5, (0, 0, 0)); lampe('b', 'AREA', (4.5, -4, 2.2), 110, (1, 1, 1), 2.2, (0, 0, .7)); lampe('c', 'AREA', (-5, 1, 2.5), 140, (1, .9, .7), 1.6, (0, 0, .7)); c = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', c); s.collection.objects.link(C); s.camera = C; c.sensor_width = 36
e = float(os.environ.get('ECH', 1)); reglages(int(1500 * e), int(900 * e), int(os.environ.get('SPP', 40))); s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.exposure = -.1; viser(C, (0, -9.5, 1.7), (0, 0, .68), 66, None, 9.)
for a in map(float, sys.argv[2:]): R.rotation_euler = (0, 0, math.radians(a)); s.render.filepath = f'{sys.argv[1]}/auto_{int(round(a)):+04d}.png'; bpy.ops.render.render(write_still=True)
