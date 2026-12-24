# Rendu 16:9 :  tourner.py fond <plans|tout>  (décor seul, une fois) ;  tourner.py jeu <plans|tout>  (acteurs, fond transparent, reprend où il s'est arrêté)
#   env : ESSAI=fraction (1 image d'essai), PART=i/n, TH, SPP, ECH (échelle des acteurs), MANQUE=1 (images de rendu/rapide.json)
import plans as Pl; from plans import *; import time, json
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rendu'); ECH = float(os.environ.get('ECH', .5)); SPP = int(os.environ.get('SPP', 12)); FPS = 30; ESS = os.environ.get('ESSAI')
def reglages(s, w, h, spp):
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r.use_persistent_data = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TH', 2))
LUM = dict(jour=(30, (1, .96, .90)), rose=(20, (1, .80, .74)), soir=(30, (1, .84, .66)), couchant=(22, (1, .72, .52)), nuit=(9, (.62, .74, 1)))
VIF = 'glisse volee taille1 taille2 taille3 grande marche tombe attrape grimpe secousse choc avance murs saut chute epee monte fl1 fl2 nacelle nacelle2'.split()
def scene(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); D._c.clear(); s = bpy.context.scene; n, h, k = p.lieu; ex = getattr(Pl, n)(h, **k); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = p.cam; o.rotation_euler = (Vector(p.cible) - Vector(p.cam)).to_track_quat('-Z', 'Y').to_euler(); c.lens = p.foc; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; c.clip_start = .05; c.clip_end = 6000
    v = Vector(p.cible) - Vector(p.cam)
    if p.net is not None: q = Vector((p.cam[0], float(p.net), p.cible[2])); d = abs((q - Vector(p.cam)).dot(v.normalized())); c.dof.use_dof = True; c.dof.focus_distance = max(.3, d); c.dof.aperture_fstop = p.ouv
    s.view_settings.exposure = ex + p.expo + .15; e, col = LUM[h]
    if p.face:      # grande source douce côté caméra : débouche les visages
        n = min(v.length, 6.); l = bpy.data.lights.new('face', 'AREA'); l.size = 2.6; l.energy = e * n ** 1.3 * p.face; l.color = col; f = bpy.data.objects.new('face', l); u = v.normalized(); f.location = Vector(p.cam) + Vector((-.8 * n ** .5, 0, .9)); f.rotation_euler = (Vector(p.cam) + u * n - f.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(f); f.visible_camera = False; f.visible_glossy = False
    return s
mode, noms = sys.argv[1], sys.argv[2:]
for p in P:
    if noms != ['tout'] and p.nom not in noms: continue
    if mode == 'fond':
        out = os.path.join(R_, 'fond_e' if ESS else 'fond', p.fond + '.png'); 
        if os.path.exists(out): continue
        w = 640 if ESS else 1600 if p.haut == 1 else 1280; t0 = time.time(); s = scene(p); reglages(s, w, round(w * 9 / 16 * p.haut / 2) * 2, 8 if ESS else 20); s.view_layers[0].use_pass_mist = True; m = s.world.mist_settings; m.start = 4; m.depth = 1000; m.falloff = 'LINEAR'; r = s.render; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'; r.filepath = out[:-4] + '.exr'; bpy.ops.render.render(write_still=True)
        r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; bpy.data.images['Render Result'].save_render(out); print('FOND', p.fond, round(time.time() - t0), 's', flush=True); continue
    if p.jeu is None: continue
    dos = os.path.join(R_, 'essai' if ESS else 'jeu', p.nom); os.makedirs(dos, exist_ok=True); i0, i1 = round(p.a * FPS), round(p.b * FPS); L = [i0 + int((i1 - i0) * float(q)) for q in ESS.split(',')] if ESS else list(range(i0, i1, p.pas))
    if not ESS and L[-1] != i1 - 1: L.append(i1 - 1)
    if os.environ.get('MANQUE'): L = [i for v, i in json.load(open(R_ + '/rapide.json')).get(p.nom, []) if v > 5]
    d0, d1 = map(int, os.environ.get('PART', '0/1').split('/')); LO = sorted(set(L[::1 if p.nom in VIF else 5] + L[-1:])); L = [i for i in L[d0::d1] if ESS or not os.path.exists(f'{dos}/{i:05d}.png')]; LO = [i for i in LO if ESS or not os.path.exists(f'{dos}/o{i:05d}.png')]
    if os.environ.get('MANQUE'): LO = []
    # deux passes : les acteurs seuls, puis leurs ombres portées (demi-définition, une image sur cinq dans les plans calmes)
    for omb, L in ((False, L), (True, LO)):
        if not L: continue
        t0 = time.time(); s = scene(p); e = ECH * p.ech * (.5 if omb else 1); reglages(s, round(1920 * e / 2) * 2, round(1080 * e / 2) * 2, 8 if omb else SPP); r = s.render; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 40; sup = []
        for o in list(D.coll().objects):
            if o.type != 'MESH': continue
            if omb and o.get('ombre'): o.is_shadow_catcher = True
            else: sup.append(o)
        bpy.data.batch_remove(sup)
        if omb and not any(o.is_shadow_catcher for o in s.objects): continue
        deja = set(bpy.data.objects); A = {n: Acteur(n) for n in p.acteurs}; G = p.prep() if p.prep else {}; tm = time.time() - t0
        for i in L:
            t1 = time.time(); p.jeu(A, G, i / FPS); n = ('o' if omb else '') + f'{i:05d}.png'
            if omb:
                for o in bpy.data.objects:
                    if o not in deja: o.visible_camera = False
            r.filepath = dos + '/.' + n; bpy.ops.render.render(write_still=True); os.replace(r.filepath, f'{dos}/{n}'); print('OMBRE' if omb else 'JEU', p.nom, i, round(time.time() - t1, 1), 's', '(prépa %.0f s)' % tm if i == L[0] else '', flush=True)
