# Rendu d'un plan :  python tourner.py fond <plan...>   (décor seul, une fois, fin)
#                    python tourner.py jeu  <plan...>   (acteurs image par image, reprend où il s'est arrêté)   ESSAI=1 → 1 image par plan
import os, sys, math, time
from plans import *; import decor as D
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rendu'); ECH = float(os.environ.get('ECH', .5)); SPP = int(os.environ.get('SPP', 16)); FPS = 30
def reglages(s, w, h, spp):
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r.use_persistent_data = True; r.hair_type = 'STRIP' if hasattr(r, 'hair_type') else None
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 4))
def scene(p, jeu):
    bpy.ops.wm.read_factory_settings(use_empty=True); D._c.clear(); s = bpy.context.scene; d = p.decor
    if d == 'cabine': D.cabine(); D.lumiere((.3, .2, 0), 0, ciel=((.7, .8, .9), (.5, .5, .5)), fciel=.8); [(lambda l, o: (setattr(l, 'energy', e), setattr(l, 'size', z), setattr(l, 'color', c), setattr(o, 'location', q), setattr(o, 'rotation_euler', (Vector((0, 0, 1)) - Vector(q)).to_track_quat('-Z', 'Y').to_euler()), s.collection.objects.link(o)))(l := bpy.data.lights.new('l', 'AREA'), bpy.data.objects.new('l', l)) for q, e, z, c in (((0, -1.9, 2.05), 60, 1.4, (1, .94, .85)), ((-1.9, -1.4, 1.5), 55, .7, (.85, .93, 1)))]
    elif d == 'cieux': D.cieux(); D.lumiere((.9, .2, 2.7), 4.5, (1, .93, .80), ((.30, .50, .92), (.80, .86, .95)), .95, .1)
    elif d == 'canopee': D.canopee(); D.lumiere((.85, .1, .7), 4.6, (1, .93, .82), ((.22, .42, .78), (.55, .68, .80)), .9)
    else: getattr(D, {'vigne': 'foret_vigne'}.get(d, d))(); D.lumiere((.62, .16, .55) if d == 'village' else (.72, .25, .35), 5.6 if d == 'village' else 7.0, ciel=((.42, .60, .66), (.13, .19, .13)), fciel=2.5 if d != 'village' else 1.35)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = p.cam; o.rotation_euler = (Vector(p.cible) - Vector(p.cam)).to_track_quat('-Z', 'Y').to_euler(); c.lens = p.foc; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; c.clip_end = 600
    if p.net is not None and d not in ('canopee',):
        q = Vector((0, float(p.net), 1.2)) if not isinstance(p.net, str) else Vector((0, 4.45, 1.6)) if p.net == 'chef' else Vector((0, -.08, 1.5)) if p.nom not in ('panier',) else Vector((0, -.3, .7)); q = Vector((0, 0, .05)) if p.nom == 'dernier' else q; c.dof.use_dof = True; c.dof.focus_distance = abs((q - Vector(p.cam)).dot((Vector(p.cible) - Vector(p.cam)).normalized())); c.dof.aperture_fstop = p.ouv * (.62 if p.foc >= 44 else 1.)
    s.view_settings.exposure = p.expo + (.55 if d in ('sentier', 'fourche', 'vigne', 'cabine') else .25 if d in ('village', 'epave') else 0)
    if d not in ('cabine', 'canopee'):       # débouche les visages : grande source douce côté caméra
        l = bpy.data.lights.new('face', 'AREA'); l.size = 3.2; v = Vector(p.cible) - Vector(p.cam); n = v.length; l.energy = (26 if d != 'cieux' else 120) * n ** 1.2; l.color = (1, .95, .86); f = bpy.data.objects.new('face', l); f.location = Vector(p.cam) + Vector((-.9 * n ** .5, 0, 1.1)); f.rotation_euler = (Vector(p.cible) - f.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(f); f.visible_camera = False
    return s
AV = {'avion1': lambda u: ((-7.5 - 7 * u, 14, 13.6 + .2 * u), (0, .02, .22), 1.), 'avion2': lambda u: ((9 - 6.5 * u, 24, 15.5 - .3 * u), (.10 * sin(u * 3), .05, -.55), 1.), 'avion3': lambda u: ((3.4 - .7 * u, 10.5 + .05 * sin(u * 9), 24.4 - .35 * u + .10 * sin(u * 23)), (.10 + .05 * sin(u * 5), -.05 - .05 * u, .18), 1.)}
def monter(p, s):
    """acteurs et accessoires"""
    A = {n: Acteur(n) for n in p.distrib}; G = {}
    for q in (p.props or '').split():
        if q == 'lances': G['lances'] = [D.lance() for n in p.distrib if n[0] == 'g']
        elif q == 'baton': G['baton'] = D.baton()
        elif q == 'charrette': G['charrette'] = D.charrette()
        elif q == 'panier': G['panier'] = D.panier(0 if p.nom == 'panier' else 100); G['grains'] = [o for o in G['panier'].children if o.name.startswith('grain')]; G['panier'].rotation_mode = 'XYZ'
        elif q == 'paravent':
            V, F = [], []; g = D.R(8)
            for k in range(60): x = -0.62 + 1.24 * (k % 20) / 19; z = .98 - .30 * (k // 20); D.feuille(V, F, [x + g.normal(0, .02), g.normal(0, .015), z], [g.normal(0, .12), -.15, -1], [0, -1, .1], .50, .13, .1, 5)
            o = bpy.data.objects.new('paravent', D.maille('paravent', V, F, D.feuillage(1))); s.collection.objects.link(o); o.location = (0, -.40, .05); o.parent = None
            for x in (-.66, .66): V, F = D.tube([[x, 0, -.1], [x, 0, 1.12]], .025, 8, .2); b = bpy.data.objects.new('pq', D.maille('pq', V, F, D.bois(2))); s.collection.objects.link(b); b.location = (0, -.38, 0)
            V, F = D.tube([[-.72, 0, 1.05], [0, .01, 1.03], [.72, 0, 1.05]], .02, 8, .2); b = bpy.data.objects.new('pq', D.maille('pq', V, F, D.bois(2))); s.collection.objects.link(b); b.location = (0, -.38, 0)
    if p.dep in AV: G['avion'] = D.avion(); [(D.coll().objects.unlink(o), s.collection.objects.link(o)) for o in [G['avion']] + list(G['avion'].children_recursive) if o.name in D.coll().objects]; G['avion'].rotation_mode = 'XYZ'
    return A, G
def appliquer(p, A, G, t):
    if p.dep in AV: l, r, e = AV[p.dep](t - p.a); G['avion'].location, G['avion'].rotation_euler, G['avion'].scale = l, r, (e,) * 3
    p.jeu(A, G, t)
def fumees():
    from bpy_extras.object_utils import world_to_camera_view as wc; import json; R = {}
    for p in P:
        if p.dep != 'avion3': continue
        s = scene(p, True); bpy.context.view_layer.update(); L = []
        for u in (0, p.b - p.a): l, r, e = AV[p.dep](u); from mathutils import Euler; W = Matrix.Translation(l) @ Euler(r).to_matrix().to_4x4(); a, b = [wc(s, s.camera, W @ Vector(v)) for v in ((-2.6, -5.4, -1.3), (6, -5.4, .6))]; L.append((a.x * 1080, (1 - a.y) * 1920, (b.x - a.x) * 1080, (a.y - b.y) * 1920, 1.7))
        R[p.nom] = [list(x) for x in zip(*L)]
    json.dump(R, open('fumee.json', 'w')); print(R)
if sys.argv[1] == 'fumee': fumees(); sys.exit()
mode, noms = sys.argv[1], sys.argv[2:]; ESS = os.environ.get('ESSAI')
for p in P:
    if noms != ['tout'] and p.nom not in noms: continue
    if mode == 'fond':
        out = os.path.join(R_, 'fond', p.fond + '.png')
        if os.path.exists(out): continue
        t0 = time.time(); s = scene(p, False); reglages(s, *((432, 768) if ESS else (648, 1152)), 12 if ESS else 18); s.view_layers[0].use_pass_mist = True; s.world.mist_settings.start = 2; s.world.mist_settings.depth = 60; s.world.mist_settings.falloff = 'LINEAR'; r = s.render; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'; r.filepath = out[:-4] + '.exr'; bpy.ops.render.render(write_still=True)
        r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; bpy.data.images['Render Result'].save_render(out); print('FOND', p.nom, round(time.time() - t0), 's', flush=True); continue
    if p.dep == 'chute': continue
    dos = os.path.join(R_, 'essai' if ESS else 'jeu', p.nom); os.makedirs(dos, exist_ok=True); i0, i1 = round(p.a * FPS), round(p.b * FPS); L = [i0 + int((i1 - i0) * float(ESS))] if ESS and ESS != '1' else [(i0 + i1) // 2] if ESS else list(range(i0, i1, p.pas)) if p.pas < 50 else [i0]
    if not ESS and p.pas < 50 and L[-1] != i1 - 1: L.append(i1 - 1)
    d0, d1 = int(os.environ.get('PART', '0/1').split('/')[0]), int(os.environ.get('PART', '0/1').split('/')[1]); L = [i for k, i in enumerate(L) if k % d1 == d0]; L = [i for i in L if ESS or not os.path.exists(f'{dos}/{i:05d}.png')]
    if os.environ.get('MANQUE'):     # images intermédiaires réelles pour les gestes rapides (rapide.py)
        import json; L = [i for v, i in json.load(open('rendu/rapide.json')).get(p.nom, []) if v > 5 and not os.path.exists(f'{dos}/{i:05d}.png')][d0::d1]
    if not L: continue
    t0 = time.time(); s = scene(p, True); e_ = ECH * {'cabine': 1.4, 'indemnes': 1.25, 'reaction': 1.2, 'conduits': 1.2, 'marche': 1.1}.get(p.nom, 1.); reglages(s, round(1080 * e_ / 2) * 2, round(1920 * e_ / 2) * 2, SPP); s.render.film_transparent = True; r = s.render; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 40
    for o in D.coll().objects: o.visible_camera = False
    if p.decor not in ('cabine', 'cieux', 'canopee'):          # le feuillage n'est pas recalculé à chaque image : on garde le sol (rebond, ombres) et le trône
        for q in D.coll().objects:
            if q.type == 'MESH' and q.name.split('.')[0] != 'sol' and not (q.parent and q.parent.name == 'trone' and p.net == 'chef' and not (p.sol and q.name.startswith('socle'))): q.hide_render = True
        if p.decor in ('sentier', 'fourche', 'vigne'): bpy.data.lights['soleil'].energy *= .5
        if p.sol: o = bpy.data.objects['sol']; o.visible_camera = True; o.is_shadow_catcher = True
    if p.decor == 'cieux': [setattr(o, 'hide_render', True) for o in D.coll().objects]
    A, G = monter(p, s); tm = time.time() - t0
    for i in L:
        t1 = time.time(); t = i / FPS; appliquer(p, A, G, t); r.use_motion_blur = False; f = f'{dos}/{i:05d}.png'; r.filepath = dos + f'/.{i:05d}.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath, f); print('JEU', p.nom, i, round(time.time() - t1, 1), 's', '(prépa %.0f s)' % tm if i == L[0] else '', flush=True)
