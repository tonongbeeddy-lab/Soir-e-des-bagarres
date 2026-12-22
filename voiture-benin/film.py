# Rendu image par image, reprenable : ECH=.5 SPP=16 python film.py nuit|benin <dossier> <image début> <image fin> [pas] [décalage]
# La brume est ajoutée après coup (film_post.py) à partir de la profondeur : plus rapide et sans grain.
import os, sys, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
import nuit, benin
q, d, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); pas, dec = int((sys.argv + [1, 0])[5] if len(sys.argv) > 5 else 1), int(sys.argv[6]) if len(sys.argv) > 6 else 0; os.makedirs(d, exist_ok=True)
F = [f for f in range(a + dec, b, pas) if not os.path.exists(f'{d}/{f:04d}.png')]
if F:
    m = nuit if q == 'nuit' else benin; A = m.scene(); ec = float(os.environ.get('ECH', .5)); nuit.reglages(int(round(540 * ec) * 2), int(round(960 * ec) * 2), int(os.environ.get('SPP', 16))); s = bpy.context.scene
    if q == 'benin': s.view_settings.exposure = .45
    elif not os.environ.get('BRUME'): bpy.data.objects.remove(bpy.data.objects['brume'])
    import OpenEXR; s.view_layers[0].use_pass_mist = True; s.world.mist_settings.start = 0; s.world.mist_settings.depth = 80; s.world.mist_settings.falloff = 'LINEAR'
    def brume(png):
        """garde la distance de chaque pixel (0 à 80 m) dans une petite image"""
        from PIL import Image
        i = s.render.image_settings; mt = i.media_type; i.media_type = 'MULTI_LAYER_IMAGE'; x = png + '.exr'; bpy.data.images['Render Result'].save_render(x, scene=s); i.media_type = mt; i.file_format = 'PNG'
        with OpenEXR.File(x, separate_channels=True) as e: z = next(np.array(c.pixels) for p in e.parts for n, c in p.channels.items() if 'Mist' in n)
        os.remove(x); Image.fromarray((np.clip(z, 0, 1) * 65535).astype(np.uint16)).save(png.replace('.png', '_z.png'))
    from bpy_extras.object_utils import world_to_camera_view as proj
    for f in F:
        t = f / 30 + 1e-4; z = time.time()
        if q == 'nuit': nuit.cles(A, t)
        else: m.regler(A, t); s.frame_set(2)
        z2 = time.time(); C = A['cam']; bpy.context.view_layer.update(); L = [[*proj(s, C, Vector(p)), e] for p, e in [((x - math.copysign(1.12, x), y, 4.36), 1.) for x, y in ((4.25, -3.2), (-4.25, 5.8), (4.25, 14.5), (-4.25, 23.5), (4.25, 33))]] if q == 'nuit' else []
        if q == 'nuit' and A['contre'].data.energy: L.append([*proj(s, C, A['contre'].location), -.5])
        if q == 'nuit' and A['cle'].data.energy: L.append([*proj(s, C, A['cle'].location), 2.])
        json.dump(dict(t=t, lampes=L), open(f'{d}/{f:04d}.json', 'w')); s.render.filepath = f'{d}/.{f:04d}.png'; bpy.ops.render.render(write_still=True); q == 'nuit' and brume(f'{d}/{f:04d}.png'); os.replace(f'{d}/.{f:04d}.png', f'{d}/{f:04d}.png'); print('IMAGE', f, round(z2 - z, 1), round(time.time() - z2, 1), flush=True)
