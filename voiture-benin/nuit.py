# Rue du Grand Nord, la nuit : 5 plans calés sur la voix. Rendu : python nuit.py <sortie> <temps en s> [temps...]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
import voiture, ourse, homme
PLANS = [(0, 5.3), (5.3, 7.8), (7.8, 9.95), (9.95, 11.9), (11.9, 12.75)]
g = np.random.default_rng(11)
def bruit(x, y, q, s=0):
    """bruit de valeur lissé en 2D"""
    x, y = x * q + s * 17.3, y * q + s * 9.1; i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); h = lambda a, b: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + s) * 43758.5453))[0]
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v
def m_neige():
    m = bpy.data.materials.new('neige'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.80, .83, .87, 1); b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.03, .035, .045); b.inputs['Specular IOR Level'].default_value = .35
    co = N.new('ShaderNodeNewGeometry').outputs['Position']; a, c = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 90; a.inputs['Detail'].default_value = 6; c.inputs['Scale'].default_value = 7; c.inputs['Detail'].default_value = 8; [L.new(co, n.inputs['Vector']) for n in (a, c)]
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .22; L.new(a.outputs[0], ad.inputs[0]); L.new(c.outputs[0], ad.inputs[2]); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .035; L.new(ad.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 260; L.new(co, v.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .90; r.inputs['From Max'].default_value = .93; r.inputs['To Min'].default_value = .62; r.inputs['To Max'].default_value = .12; L.new(v.outputs['Color'], r.inputs['Value']); L.new(r.outputs[0], b.inputs['Roughness'])      # cristaux qui brillent
    return m
def sol(neige):
    xs = np.unique(np.r_[np.arange(-14, -5, .12), np.arange(-5, 5, .045), np.arange(5, 14.1, .12)]); ys = np.unique(np.r_[np.arange(-12, 6, .045), np.arange(6, 22, .08), np.arange(22, 60.1, .3)]); X, Y = np.meshgrid(xs, ys, indexing='ij'); ax = np.abs(X)
    Z = .05 * (bruit(X, Y, .5) - .5) + .028 * (bruit(X, Y, 1.7, 1) - .5) + .012 * (bruit(X, Y, 6, 2) - .5) + .008 * (bruit(X, Y, 15, 3) - .5); Z += .48 * lisse(3.9, 4.8, ax) * (.75 + .6 * bruit(X, Y, .7, 4)) * lisse(6.6, 5.5, ax) + .22 * lisse(5.2, 6.2, ax) + .05 * lisse(3.7, 4.3, ax) * (bruit(X, Y, 4, 5) - .3)
    for c in (-.15, 1.35, .75, 2.25): c = c + .10 * np.sin(Y * .13 + c); d = np.abs(X - c); Z += -.045 * lisse(.15, .10, d) + .022 * np.exp(-((d - .19) / .05) ** 2) + .010 * lisse(.12, .08, d) * np.sign(np.sin(Y * 2 * np.pi / .07 + 4 * d))       # traces de pneus
    for k in range(70):      # pas dans la neige
        y0 = -9 + k * .36; x0 = -1.35 + .13 * (-1) ** k + .1 * math.sin(y0 * .7); d = np.sqrt(((X - x0) / .062) ** 2 + ((Y - y0) / .14) ** 2); Z += -.050 * lisse(1.15, .8, d) + .012 * np.exp(-((d - 1.35) / .25) ** 2)
    n, k = X.shape; i = np.arange(n * k).reshape(n, k); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); objet('sol', np.stack([X, Y, Z], -1).reshape(-1, 3), F, neige)
def hauteur(x, y): return 0.0
def lampe(nom, typ, loc, e, col, taille=.1, vers=None, **k):
    l = bpy.data.lights.new(nom, typ); l.energy = e; l.color = col; o = bpy.data.objects.new(nom, l); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if typ == 'AREA': l.size = taille
    elif typ == 'SUN': l.angle = taille
    else: l.shadow_soft_size = taille
    if vers is not None: o.rotation_euler = (Vector(vers) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    [setattr(l, a, v) for a, v in k.items()]; return o
def bosse(o, amp=.05, ech=1.3): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 3; s.subdivision_type = 'SIMPLE'; t = bpy.data.textures.get('nuage') or bpy.data.textures.new('nuage', 'CLOUDS'); t.noise_scale = ech; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = amp; d.texture_coords = 'GLOBAL'
def bois(nom, col):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .72; co = N.new('ShaderNodeTexCoord').outputs['Object']; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.7, .7, 14); L.new(co, mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 7; L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[0].color = (*[c * .45 for c in col], 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (*col, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .4; bu.inputs['Distance'].default_value = .01; L.new(n.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal']); return m
def maison(x, y, cote, larg, prof, h, col, neige, allume=(1, 0, 1), i=0):
    """maison en clins ; cote=+1 : à droite de la rue, façade vers -x"""
    E = bpy.data.objects.new('maison', None); bpy.context.scene.collection.objects.link(E); E.location = (x, y, .18); E.rotation_euler = (0, 0, math.pi / 2 * (-1 if cote > 0 else 1)); m, bl = bois(f'bois{i}', col), bois(f'blanc{i}', (.62, .60, .56)); W, D = larg / 2, prof    # repère : façade à y=0 vers -Y
    V, F = [], []; pi = .16; pic = h + larg * .36
    def clin(p, q, z0, z1, n):
        b = len(V); p, q, n = map(np.array, (p, q, n)); V.extend([[*(p + n * .030), z0], [*(q + n * .030), z0], [*(q + n * .006), z1], [*(p + n * .006), z1], [*p, z0], [*q, z0]]); F.extend([[b, b + 1, b + 2, b + 3], [b + 4, b + 5, b + 1, b]])
    for k in range(int(pic / pi) + 1):
        z0, z1 = k * pi, (k + 1) * pi; w = W if z1 <= h else W * max(0, 1 - (z1 - h) / (pic - h)) + .02
        if w > .05: clin((-w, 0), (w, 0), z0, z1, (0, -1)); clin((w, D), (-w, D), z0, z1, (0, 1))
        if z1 <= h + .1: clin((W, 0), (W, D), z0, z1, (1, 0)); clin((-W, D), (-W, 0), z0, z1, (-1, 0))
    objet('murs', V, F, m).parent = E
    for s in (-1, 1):
        L_ = math.hypot(W + .45, (pic - h) * (W + .45) / W); a = math.atan2(pic - h, W); c = (s * (W + .45) / 2, D / 2 - .1, pic - (pic - h) * (W + .45) / W / 2); boite('toit', (L_, D + 1.0, .10), (c[0], c[1], c[2] + .05), bl, .01, (0, s * a, 0), E); q = boite('toit_neige', (L_ + .10, D + 1.12, .30), (c[0] + s * .08 * math.sin(a), c[1], c[2] + .27), neige, .13, (0, s * a, 0), E, 5); bosse(q, .10)
        boite('rive', (L_, .05, .20), (c[0], -.62, c[2] + .0), bl, .008, (0, s * a, 0), E)
        for k in range(16): zz = g.uniform(.10, .42); q = tour('glacon', [(0, .016), (-zz * .5, .010), (-zz, .001)], mat('glace', (.75, .85, .95), .06, alpha=.55), 'Z', 8, E); q.location = (s * (W + .42), D * g.uniform(-.05, 1.0), h - .45 * (pic - h) / W - .02)
    def fenetre(cx, cz, w, hh, on):
        e = bpy.data.materials.new('vitre_maison'); e.use_nodes = True; N, L = e.node_tree.nodes, e.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.01, .012, .016, 1); b.inputs['Roughness'].default_value = .08
        if on: co = N.new('ShaderNodeTexCoord').outputs['Object']; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; L.new(co, n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (.35, .10, .02, 1); r.color_ramp.elements[1].position = .68; r.color_ramp.elements[1].color = (1, .55, .20, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.9
        boite('vitre', (w, .02, hh), (cx, -.045, cz), e, 0, parent=E)
        for dx in (-w / 2, 0, w / 2): boite('montant', (.075 if dx else .035, .07, hh + .1), (cx + dx, -.07, cz), bl, .006, parent=E)
        for dz in (-hh / 2, 0, hh / 2): boite('traverse', (w + .16 if dz else w, .07 if dz <= 0 else .09, .085 if dz else .035), (cx, -.07, cz + dz), bl, .006, parent=E)
        q = boite('rebord_neige', (w + .16, .17, .10), (cx, -.13, cz - hh / 2 + .085), neige, .045, parent=E, seg=4); bosse(q, .03, .3)
        if on: lampe('lueur', 'AREA', (0, 0, 0), 22, (1, .50, .16), .9).matrix_parent_inverse = Matrix(); o = bpy.context.scene.collection.objects[-1]; o.parent = E; o.location = (cx, -.20, cz); o.rotation_euler = (math.radians(68), 0, 0)
    fenetre(-W * .52, 1.55, 1.05, 1.25, allume[0]); fenetre(W * .55, 1.55, 1.05, 1.25, allume[1]); fenetre(0, h + .75, .85, .95, allume[2])
    boite('porte', (.95, .06, 2.05), (0, -.05, 1.03), bois(f'porte{i}', (.10, .035, .02) if i % 2 else (.03, .07, .09)), .01, parent=E); [boite('cadre', (.09, .09, 2.15), (s * .52, -.06, 1.07), bl, .008, parent=E) for s in (-1, 1)]; boite('linteau', (1.2, .11, .11), (0, -.06, 2.15), bl, .008, parent=E)
    boite('marche', (1.7, 1.1, .20), (0, -.6, .02), bl, .015, parent=E); q = boite('marche_neige', (1.6, 1.0, .10), (0, -.62, .15), neige, .045, parent=E, seg=4); bosse(q, .04, .5)
    boite('cheminee', (.45, .45, 1.1), (W * .45, D * .5, pic - .1), mat('brique', (.14, .05, .035), .85), .02, parent=E); q = boite('cheminee_n', (.52, .52, .14), (W * .45, D * .5, pic + .5), neige, .06, parent=E, seg=4)
def lampadaire(x, y, neige, force=520):
    s = 1 if x > 0 else -1; no = mat('fonte', (.02, .022, .024), .45, .6); q = tour('mat', [(0, .10), (.5, .085), (.55, .055), (4.5, .045)], no, 'Z', 20); q.location = (x, y, 0); bras = boite('bras', (1.15, .05, .05), (x - s * .52, y, 4.48), no, .012); boite('tete', (.50, .22, .10), (x - s * 1.12, y, 4.46), no, .03); boite('ampoule', (.38, .15, .03), (x - s * 1.12, y, 4.395), mat('ampoule', (1, .45, .10), .3, e=32), .01); q = boite('ln', (.52, .24, .09), (x - s * 1.12, y, 4.55), neige, .04, seg=4); q = tour('tas', [(.30, .0), (.27, .16), (.12, .34), (0, .46)], neige, 'Z', 24); q.location = (x, y, 0); bosse(q, .08, .4)
    l = lampe('sodium', 'SPOT', (x - s * 1.12, y, 4.34), force, (1, .42, .09), .12, (x - s * 1.6, y, 0)); l.data.spot_size = 2.45; l.data.spot_blend = .8
def flocons(n, boite_, nom, r=(.004, .009), v=(.12, .05, -.95)):
    """nappes de flocons qui tombent (objet animé, donc flou de mouvement)"""
    a, b = map(np.array, boite_); P = g.uniform(a, b, (n, 3)); R = g.uniform(*r, n); O = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); T = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); V = (P[:, None] + O[None] * R[:, None, None]).reshape(-1, 3); F = (T[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3); o = objet(nom, V, F, mat('flocon', (.9, .92, .95), .6, e=.10)); o['v'] = v; return o
def decor():
    s = bpy.context.scene; w = bpy.data.worlds.new('nuit'); s.world = w; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = (.030, .030, .040, 1); r.color_ramp.elements[1].position = .55; r.color_ramp.elements[1].color = (.004, .008, .022, 1); L.new(sp.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    ne = m_neige(); sol(ne); lampe('lune', 'SUN', (0, 0, 10), .10, (.45, .62, 1), .05, (3, 6, 0))
    C = [(.16, .035, .022), (.05, .10, .13), (.20, .15, .07), (.045, .085, .05), (.13, .05, .03), (.09, .10, .11)]; k = 0
    for y in (-7, 2.2, 11.6, 21, 30.5, 40): 
        for s_ in (-1, 1): maison(s_ * (7.6 + g.uniform(0, .6)), y + g.uniform(-.5, .5) + (2.5 if s_ > 0 else 0), s_, g.uniform(6.2, 7.2), 7, g.uniform(2.7, 3.2), C[(k * 5 + (s_ > 0) * 2) % 6], ne, [(1, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 0)][(k + (s_ > 0)) % 4], k); k += 1
    for y, s_ in ((-3.2, 1), (5.8, -1), (14.5, 1), (23.5, -1), (33, 1)): lampadaire(s_ * 4.25, y, ne)
    no = bois('poteau', (.07, .05, .035)); pts = []
    for y in (-10, 8, 26, 44): q = tour('poteau', [(0, .13), (8, .09)], no, 'Z', 14); q.location = (5.0, y, 0); boite('trav', (1.9, .10, .12), (5.0, y, 7.4), no, .01)
    for dx in (-.85, 0, .85):
        for a, b in ((-10, 8), (8, 26), (26, 44)): cu = bpy.data.curves.new('fil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .014; sp = cu.splines.new('POLY'); sp.points.add(16); [setattr(sp.points[i], 'co', (5.0 + dx, a + (b - a) * i / 16, 7.5 - 2.6 * (i / 16) * (1 - i / 16), 1)) for i in range(17)]; o = bpy.data.objects.new('fil', cu); s.collection.objects.link(o); cu.materials.append(mat('fil', (.01, .01, .01), .6))
    for i in range(26): # sapins au bout de la rue
        x, y, h = g.uniform(-16, 16), g.uniform(48, 60), g.uniform(5, 9)
        for q_ in range(7): z = h * (.14 + q_ * .125); rr = (h - z) * .30; a = np.linspace(0, 2 * np.pi, 26, endpoint=False); rad = rr * (1 + .18 * np.sin(a * 9 + q_)); V = [[x, y, z + h * .22]] + [[x + math.cos(t) * u, y + math.sin(t) * u, z - .12 * u] for t, u in zip(a, rad)]; objet('sapin', V, [[0, 1 + j, 1 + (j + 1) % 26] for j in range(26)], ne if q_ % 2 else mat('sapin', (.012, .028, .016), .9))
    fl = [flocons(5200, ((-7, -10, 0), (7, 28, 9)), 'flocons1'), flocons(2600, ((-4, -9, 0), (4, 12, 9)), 'flocons2', (.003, .006), (-.25, .10, -1.25))]
    # brouillard léger
    b = bpy.data.materials.new('brume'); b.use_nodes = True; nt = b.node_tree; nt.nodes.clear(); v = nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = .013; v.inputs['Anisotropy'].default_value = .35; v.inputs['Color'].default_value = (.85, .9, 1, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(v.outputs[0], o.inputs['Volume']); q = boite('brume', (30, 90, 9), (0, 22, 4.4), b, 0)
    return ne, fl
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; ne, fl = decor(); R, P = voiture.construire(); R.location = (-2.25, 0, -.02)
    # neige posée sur la voiture
    q = boite('neige_toit', (1.02, 1.75, .11), (0, .62, 1.585), ne, .05, parent=R, seg=5); bosse(q, .05, .5); q = boite('neige_capot', (1.15, .62, .07), (0, -1.40, 1.018), ne, .032, (.10, 0, 0), R, 5); bosse(q, .035, .4); lampe('plafonnier', 'POINT', (-2.25, .1, 1.38), 0, (1, .75, .45), .06)
    H = homme.construire(teint='clair', cheveux='court_'); O, om = ourse.construire(); c = bpy.data.cameras.new('cam'); C = bpy.data.objects.new('cam', c); s.collection.objects.link(C); s.camera = C; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.dof.use_dof = True; A = dict(voiture=R, porte=P, homme=H, ours=O, cam=C, flocons=fl, sol=ne)
    A['cle'] = lampe('cle', 'SPOT', (0, 0, 4), 0, (1, .5, .16), .25); A['contre'] = lampe('contre', 'SPOT', (0, 0, 4), 0, (.55, .7, 1), .3); return A
ease = lambda a, b, t: float(lisse(a, b, t))
def viser(C, p, t, f, net=None, ouv=2.0, roulis=0.): C.location = p; q = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y'); C.rotation_mode = 'QUATERNION'; C.rotation_quaternion = q @ Matrix.Rotation(roulis, 3, 'Z').to_quaternion(); C.data.lens = f; C.data.dof.focus_distance = (Vector(net if net is not None else t) - Vector(p)).length; C.data.dof.aperture_fstop = ouv
def eclairer(o, p, t, e, ouv=.9): o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e; o.data.spot_size = ouv; o.data.spot_blend = .7
def tremble(t, a): return Vector((a * (math.sin(t * 23.1) + .6 * math.sin(t * 41.7 + 1)), 0, a * (math.sin(t * 27.3 + 2) + .5 * math.sin(t * 37.9))))
def regler(A, t):
    """place tout le monde au temps t (secondes)"""
    R, P, H, O, C = (A[k] for k in ('voiture', 'porte', 'homme', 'ours', 'cam')); h = H['os']; n = next(i for i, (a, b) in enumerate(PLANS) if t < b or i == 4); a, b = PLANS[n]; u = (t - a) / (b - a)
    A['cle'].data.shadow_soft_size = .07 if n == 1 else .25; [setattr(o.data, 'energy', 520 * (.16 if n == 1 else 1)) for o in bpy.data.objects if o.name.startswith('sodium')]
    A['cle'].data.color = (1, .78, .55) if n >= 3 else (1, .5, .16)
    for f in A['flocons']: v = f['v']; dt = t - a; f.location = (v[0] * dt + .15 * math.sin(t * 1.1), v[1] * dt, v[2] * dt + 0.0)
    cacher = lambda o, x: ([setattr(q, 'hide_render', x) for q in [o, *o.children_recursive]]); pl = bpy.data.objects['plafonnier'].data; eclairer(A['cle'], (0, 0, 30), (0, 0, 0), 0); eclairer(A['contre'], (0, 0, 30), (0, 0, 0), 0); P.rotation_euler = (0, 0, 0); pl.energy = 0
    if n == 0:
        cacher(h, True); cacher(O, True); e = ease(2.6, 4.7, t); P.rotation_euler = (0, 0, -.32 * e); pl.energy = 9 * ease(2.6, 3.0, t); viser(C, (1.55 - .55 * ease(-1, 6, t), -9.6 + 2.7 * u, 1.45 - .2 * u), (-1.95 - .1 * u, 1.0 - .4 * u, 1.45), 35 + 4 * u, (-1.5, -1, .9), 1.8); eclairer(A['contre'], (-.6, -6.5, 3.6), (-2.2, 0, .8), 70, .7)
    elif n == 1:
        cacher(h, True); cacher(O, False); y = 20.4 - 4.6 * u; O.location = (.55, y, 0); O.rotation_euler = (0, 0, .06); r, z = ourse.allure(t * .85); r['tete'] = (-.10 + r['tete'][0], 0, 0); ourse.poser(O, r, z); eclairer(A['cle'], (.9, 27.5, 2.5), (.3, 11, .7), 15000, .7); e = ease(.26, .78, u); viser(C, (-.55, 4.6 + .5 * u, .66), (-.10 + .35 * e, 5.95 + 10.7 * e ** 1.6, .0 + 1.22 * e), 44, (.3, 8 + 8 * e, .3), 2.4)
    elif n == 2:
        cacher(h, False); cacher(O, False); d = (t - a) * 5.0; hx, hy = -.1 - .25 * u, 16.5 - d; h.location = (hx, hy, 0); h.rotation_euler = (0, 0, 0); homme.jouer(H, 'course', (t - a) * 1.25 + .28); O.location = (.85 - .3 * u, hy + 5.6 - 1.0 * u, 0); O.rotation_euler = (0, 0, .04); r, z = ourse.allure((t - a) * 1.75 + .3, 1.); ourse.poser(O, r, z); q = tremble(t, .014); viser(C, Vector((.42, hy - 4.1, .42)) + q, Vector((.28, hy + 1.5, 1.12)) + q * 1.5, 30, (hx, hy, 1.2), 2.8, .012 * math.sin(t * 19)); eclairer(A['cle'], (2.0, hy - 4.5, 2.9), (.1, hy + .5, 1.3), 800, .8); eclairer(A['contre'], (-2.6, hy + 10, 4.5), (.4, hy + 2, 1), 900, .8)
    else:
        cacher(h, False); cacher(O, False); k = t - 9.95; P.rotation_euler = (0, 0, -.95 * (1 - ease(.12, .42, k) ** 1.6) + (.02 * math.sin((k - .42) * 60) * math.exp(-(k - .42) * 14) if k > .42 else 0)); assis(H, A); pl.energy = 30 * (1 - .55 * ease(.4, 1.6, k)); e = 1 - (1 - min(1, k / 1.15)) ** 2; O.location = (2.4 - 1.86 * e, -.32, 0); O.rotation_euler = (0, 0, -math.pi / 2 - .05); r, z = ourse.allure(k * 1.5 + .2, .4 * (1 - e)); f = 1 - e; r = {i: tuple(x * f for x in v) for i, v in r.items()}; r['cou'] = (.10 * e + r['cou'][0], 0, .10 * e); r['tete'] = (-.06 + .04 * math.sin(k * 5), .10 * e, .05 * math.sin(k * 3)); ourse.poser(O, r, z * f)
        q = tremble(t, .006 * math.exp(-abs(k - .45) * 5) + .0015); viser(C, Vector((-.75, -5.0 + .25 * u, 1.62)) + q, Vector((-1.16, .10, 1.20)) + q, 38, (-1.7, -.2, 1.2), 3.2); eclairer(A['cle'], (2.6, -3.0, 4.6), (-.5, -.1, 1.0), 560, .8); eclairer(A['contre'], (.8, 5.5, 4.2), (-.2, .4, 1.3), 380, .8)
def assis(H, A):
    h = H['os']; homme.jouer(H, 'repos', .4); h.location = (-2.25 + .37, -.06, -.355); h.rotation_euler = (0, 0, 0); o = homme.orienter
    o(h, 'spine_01', (0, .16, 1)); 
    for s, k in ((1, 'l'), (-1, 'r')): o(h, 'thigh_' + k, (s * .10, -1, .10)); o(h, 'calf_' + k, (0, -.45, -1)); o(h, 'upperarm_' + k, (s * .22, -.55, -.8)); o(h, 'lowerarm_' + k, (-s * .05, -1, .32))
    o(h, 'neck_01', (.05, -.05, 1)); b = h.pose.bones['head']; bpy.context.view_layer.update(); T = Matrix.Translation(b.head); b.matrix = T @ Matrix.Rotation(.75, 4, 'Z') @ T.inverted() @ b.matrix
def cles(A, t, pas=1 / 30):
    """trois positions autour de t, pour un vrai flou de mouvement"""
    s = bpy.context.scene; n = next(i for i, (a, b) in enumerate(PLANS) if t < b or i == 4); a, b = PLANS[n]; suiv = [A['voiture'], A['porte'], A['homme']['os'], A['ours'], A['cam'], *A['flocons']]
    for o in suiv: o.animation_data_clear()
    for f, dt in ((1, -pas), (2, 0), (3, pas)):
        regler(A, min(max(t + dt, a), b - 1e-4)); bpy.context.view_layer.update()
        for o in suiv:
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=f)
            if o.type == 'ARMATURE':
                for p in o.pose.bones: p.rotation_mode = 'QUATERNION'; p.keyframe_insert('rotation_quaternion', frame=f); p.keyframe_insert('location', frame=f)
    regler(A, t); s.frame_set(2); s.render.use_motion_blur = True; s.render.motion_blur_shutter = .3
def reglages(l=1080, h=1920, spp=48, flou=True):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 12; s.cycles.volume_bounces = 0; s.cycles.sample_clamp_indirect = 4; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.render.resolution_x, s.render.resolution_y = l, h; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EXPO', .6)); s.render.fps = 30; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True
if __name__ == '__main__':
    A = scene(); ec = float(os.environ.get('ECH', 1)); reglages(int(1080 * ec), int(1920 * ec), int(os.environ.get('SPP', 48)))
    import time
    for t in map(float, sys.argv[2:]): cles(A, t); d = time.time(); bpy.context.scene.render.filepath = f'{sys.argv[1]}_{t:05.2f}.png'; bpy.ops.render.render(write_still=True); print('IMAGE', t, round(time.time() - d, 1), flush=True)
