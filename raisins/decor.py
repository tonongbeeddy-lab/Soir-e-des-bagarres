# Décors modélisés par le code : jungle, clairière du village, épave, avion, cabine, sentier qui se sépare, vigne, nuages.
import os, sys, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voiture-benin'))
from commun import *
from mathutils import noise as mn
def R(s): return np.random.default_rng(s)
def coll(): return bpy.data.collections.get('decor') or (lambda c: (bpy.context.scene.collection.children.link(c), c)[1])(bpy.data.collections.new('decor'))
def bruit3(P, f, s=0): return np.array([mn.noise(Vector(p) * f + Vector((s * 7.1, s * 3.3, s))) for p in P])
def materiau(nom, c1, c2, ech=6, r=.8, bump=.3, dist=.02, detail=6, spec=.3, trans=0., coord='Object', etire=None, ramp=(.35, .65)):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = mat(nom, c1, r, spec=spec); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = ech; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .62; o = tc.outputs[coord]
    if etire: mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = etire; L.new(o, mp.inputs[0]); o = mp.outputs[0]
    L.new(o, n.inputs[0]); k = N.new('ShaderNodeValToRGB'); k.color_ramp.elements[0].position, k.color_ramp.elements[1].position = ramp; k.color_ramp.elements[0].color = (*c1, 1); k.color_ramp.elements[1].color = (*c2, 1); L.new(n.outputs[0], k.inputs[0]); L.new(k.outputs[0], b.inputs['Base Color'])
    if bump: u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = dist; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    if trans:
        t = N.new('ShaderNodeBsdfTranslucent'); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = trans; L.new(k.outputs[0], t.inputs[0]); L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs[0])
    return m
def feuillage(i): c = [((.030, .085, .014), (.075, .17, .028)), ((.05, .12, .018), (.13, .24, .04)), ((.018, .060, .016), (.045, .115, .026)), ((.09, .15, .02), (.20, .28, .05))][i % 4]; return materiau(f'feuille{i % 4}', *c, 9, .42, .15, .003, 3, .45, .32)
def maille(nom, V, F, m, lisse_=True):
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(V).tolist(), [], [list(f) for f in F]); me.polygons.foreach_set('use_smooth', [lisse_] * len(F)); [me.materials.append(x) for x in (m if isinstance(m, list) else [m])]; return me
def poser(me, loc=(0, 0, 0), rot=(0, 0, 0), ech=1., nom=None):
    o = bpy.data.objects.new(nom or me.name, me); o.location = loc; o.rotation_euler = rot; o.scale = (ech,) * 3 if np.isscalar(ech) else ech; coll().objects.link(o); return o
def feuille(V, F, p, d, nr, L, l, chute=.6, n=5, pli=.2, forme=.8):
    d = np.array(d, float); d /= np.linalg.norm(d); nr = np.array(nr, float); nr -= d * (nr @ d); nr /= np.linalg.norm(nr) + 1e-9; s = np.cross(d, nr); q = np.array(p, float); o = len(V); dd = d.copy()
    for k in range(n):
        t = k / (n - 1); w = l * .5 * (math.sin(math.pi * min(1, .10 + t * .90)) ** forme if t < .99 else .03)
        for x in (-1, 0, 1): V.append(q + s * w * x + nr * w * pli * abs(x))
        dd = dd + np.array([0, 0, -chute / n]); dd /= np.linalg.norm(dd); q = q + dd * L / (n - 1)
    for k in range(n - 1):
        for x in (0, 1): F.append((o + 3 * k + x, o + 3 * k + x + 1, o + 3 * k + x + 4, o + 3 * k + x + 3))
def tube(pts, ray, n=10, bos=0., s=0, cotes=0, prof=0.):
    """tube le long d'une courbe ; ray(t,a)"""
    V, F = [], []; pts = [np.array(p, float) for p in pts]; m = len(pts)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, [0, 1, .01] if abs(t[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(t, a)
        for j in range(n): th = 2 * math.pi * j / n; r = ray(i / (m - 1), th) if callable(ray) else ray; q = p + (a * math.cos(th) + b * math.sin(th)) * r; V.append(q * 1.0 + (q - p) * bos * mn.noise(Vector(q) * 1.7 + Vector((s, 0, 0))))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; return V, F
_c = {}
def memo(f):
    def g(*a):
        k = (f.__name__,) + a
        if k in _c:
            try: _c[k].name; return _c[k]
            except ReferenceError: pass
        _c[k] = f(*a); return _c[k]
    return g
@memo
def me_touffe(i, n=170, L=.30, l=.12):
    """boule de feuillage pour les cimes et les buissons"""
    g = R(i + 40); V, F = [], []
    for _ in range(n): d = g.normal(size=3); d /= np.linalg.norm(d); p = d * g.uniform(.45, 1.0) * [1, 1, .72]; o = d + g.normal(0, .5, 3); feuille(V, F, p, o, [0, 0, 1] + g.normal(0, .3, 3), L * g.uniform(.6, 1.2), l * g.uniform(.7, 1.2), .8, 4)
    return maille(f'touffe{i}', V, F, feuillage(i))
@memo
def me_grande(i):
    """plante à grandes feuilles (type bananier / balisier)"""
    g = R(i + 80); V, F = [], []; n = 9 + i % 4
    for k in range(n): a = 2.4 * k + g.normal(0, .15); e = .55 + .8 * k / n; d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); feuille(V, F, [0, 0, .02], d, [-d[0], -d[1], 1.2], g.uniform(.9, 1.35), g.uniform(.22, .32), 1.3, 9, .28, .6)
    return maille(f'grande{i}', V, F, feuillage(i + 1))
@memo
def me_fougere(i):
    g = R(i + 120); V, F = [], []
    for k in range(11):
        a = 2 * math.pi * k / 11 + g.normal(0, .12); e = g.uniform(.6, 1.1); L = g.uniform(.6, .9); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); q = np.zeros(3); sd = np.array([-math.sin(a), math.cos(a), 0])
        for j in range(14):
            t = j / 13; d = d + [0, 0, -.13]; d /= np.linalg.norm(d); q = q + d * L / 13
            for s in (-1, 1): feuille(V, F, q, sd * s + d * .5, [0, 0, 1], .20 * math.sin(math.pi * (.12 + .86 * t)) + .01, .035, .3, 3, .1)
    return maille(f'fougere{i}', V, F, feuillage(i))
@memo
def me_herbe(i):
    g = R(i + 160); V, F = [], []
    for k in range(26): a = g.uniform(0, 6.28); e = g.uniform(.9, 1.45); d = [math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]; feuille(V, F, [g.normal(0, .05), g.normal(0, .05), 0], d, [-d[0], -d[1], .5], g.uniform(.15, .42), .014, 1.0, 5, .1)
    return maille(f'herbe{i}', V, F, feuillage(3))
def ecorce(): return materiau('ecorce', (.035, .024, .015), (.15, .115, .075), 3.2, .92, .9, .06, 9, .2, etire=(2.2, 2.2, .45))
@memo
def me_tronc(i):
    g = R(i + 200); H = 16; r0 = g.uniform(.24, .46); k = 5 + i % 3; ph = g.uniform(0, 6); x = g.normal(0, .25, 2); m = 34
    pts = [[x[0] * math.sin(3 * t) * .6, x[1] * math.sin(2.3 * t) * .6, H * t ** 1.6 - .15] for t in np.linspace(0, 1, m)]
    def ray(t, a): z = H * t ** 1.6; b = math.exp(-z / .75); return r0 * (1 - .35 * t) * (1 + b * (.55 + 1.5 * max(0, math.cos(k * a + ph)) ** 3) + .05 * math.cos(9 * a + ph + z))
    V, F = tube(pts, ray, 40, .16, i); return maille(f'tronc{i}', V, F, ecorce())
@memo
def me_liane(i):
    g = R(i + 240); x = g.uniform(-1.5, 1.5); pts = [[x * t + .25 * math.sin(5 * t + i), .2 * math.sin(4 * t), 8 - 7.2 * math.sin(math.pi * .5 * t) + (3.0 * t * t if i % 2 else 0)] for t in np.linspace(0, 1, 26)]; V, F = tube(pts, .016 + .012 * (i % 3), 7, .1, i); return maille(f'liane{i}', V, F, ecorce())
@memo
def me_pierre(i):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1); g = R(i); s = g.uniform(.75, 1.2, 3) * [1, 1, .72]
    for v in b.verts: p = v.co.copy(); q = 1 + .28 * mn.noise(p * 1.3 + Vector((i * 5, 0, 0))) + .07 * mn.noise(p * 5) + .025 * mn.noise(p * 14); v.co = Vector((p.x * s[0], p.y * s[1], p.z * s[2])) * q
    me = bpy.data.meshes.new(f'pierre{i}'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(materiau('pierre', (.13, .125, .11), (.34, .32, .28), 5, .9, .5, .02, 9)); return me
@memo
def me_litiere(i):
    """feuilles mortes au sol"""
    g = R(i + 300); G = [[], []]; V, F = [], []
    for _ in range(420): a = g.uniform(0, 6.28); feuille(V, F, [g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(.004, .022)], [math.cos(a), math.sin(a), g.normal(.05, .15)], [g.normal(0, .25), g.normal(0, .25), 1], g.uniform(.05, .13), g.uniform(.025, .055), .3, 4, .3)
    return maille(f'litiere{i}', V, F, materiau(f'morte{i % 3}', *[((.10, .050, .018), (.24, .13, .05)), ((.07, .040, .02), (.17, .10, .045)), ((.10, .09, .022), (.20, .17, .05))][i % 3], 14, .8, .1, .002, 3))
def haut_sol(x, y): return .10 * mn.noise(Vector((x * .35, y * .35, 0))) + .02 * mn.noise(Vector((x * 1.7, y * 1.7, 3)))
def sol(piste, T=26, n=240, centre=(0, 0)):
    """terrain ; piste(x,y) -> 0..1 (1 = terre battue)"""
    g = np.linspace(-1, 1, n); g = np.sign(g) * np.abs(g) ** 1.6 * T; X, Y = np.meshgrid(g + centre[0], g + centre[1]); P = np.array([piste(x, y) for x, y in zip(X.ravel(), Y.ravel())]); Z = np.array([haut_sol(x, y) * (1 - .92 * p) for x, y, p in zip(X.ravel(), Y.ravel(), P)]); V = np.stack([X.ravel(), Y.ravel(), Z], 1); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    m = materiau('terre', (.045, .032, .018), (.115, .080, .045), 3, .95, .6, .03, 10); me = maille('sol', V, F, m); a = me.attributes.new('piste', 'FLOAT', 'POINT'); a.data.foreach_set('value', P.astype(np.float32)); o = poser(me, nom='sol')
    N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; k = next(q for q in N if q.type == 'VALTORGB'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'piste'; tc = N.new('ShaderNodeTexCoord'); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7; n2.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], n2.inputs[0]); k2 = N.new('ShaderNodeValToRGB'); k2.color_ramp.elements[0].color = (.21, .135, .07, 1); k2.color_ramp.elements[1].color = (.40, .285, .165, 1); k2.color_ramp.elements[0].position = .3; k2.color_ramp.elements[1].position = .72; L.new(n2.outputs[0], k2.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(at.outputs['Fac'], x.inputs[0]); L.new(k.outputs[0], x.inputs[6]); L.new(k2.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color']); return o
def foret(piste, vide, seed=1, n=70, T=20, plantes=230, cime=True, centre=(0, 0), lit=True):
    """jungle : vide(x,y) = True là où rien ne pousse ; piste = terre battue"""
    g = R(seed); sol(piste, T + 8, centre=centre); cx, cy = centre; tr = []
    for _ in range(4000):
        if len(tr) >= n: break
        a, r = g.uniform(0, 6.28), T * g.uniform(.05, 1) ** .7; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if vide(x, y, 1.3) or any((x - u) ** 2 + (y - v) ** 2 < 2.6 for u, v in tr): continue
        tr.append((x, y)); poser(me_tronc(int(g.integers(7))), (x, y, haut_sol(x, y)), (g.normal(0, .03), g.normal(0, .03), g.uniform(0, 6.28)), g.uniform(.65, 1.25))
        if g.random() < .5: b = g.uniform(0, 6.28); poser(me_grande(int(g.integers(6))), (x + .7 * math.cos(b), y + .7 * math.sin(b), 0), (0, 0, g.uniform(0, 6)), g.uniform(.7, 1.2))
        if g.random() < .5: poser(me_liane(int(g.integers(6))), (x + g.normal(0, .6), y + g.normal(0, .6), 0), (0, 0, g.uniform(0, 6)))
    k = 0
    for _ in range(6000):
        if k >= plantes: break
        a, r = g.uniform(0, 6.28), T * g.uniform(.02, 1) ** .6; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if vide(x, y, .55): continue
        k += 1; z = haut_sol(x, y); q = g.random(); me = me_grande(int(g.integers(6))) if q < .30 else me_fougere(int(g.integers(4))) if q < .62 else me_touffe(int(g.integers(4))); s = g.uniform(.6, 1.25) * (1 if q < .62 else .62); poser(me, (x, y, z + (.25 * s if q >= .62 else 0)), (g.normal(0, .08), g.normal(0, .08), g.uniform(0, 6.28)), s)
    for _ in range(plantes): 
        a, r = g.uniform(0, 6.28), T * .6 * g.uniform(.02, 1) ** .6; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if not vide(x, y, .05): poser(me_herbe(int(g.integers(4))), (x, y, haut_sol(x, y)), (0, 0, g.uniform(0, 6)), g.uniform(.7, 1.5))
    if lit:
        for _ in range(170):
            a, r = g.uniform(0, 6.28), T * .55 * g.uniform(.0, 1) ** .55; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            if piste(x, y) < .5: poser(me_litiere(int(g.integers(6))), (x, y, haut_sol(x, y) + .003), (0, 0, g.uniform(0, 6)))
    for i in range(150):                                      # rideau de végétation au loin
        a = 2 * math.pi * (i + g.random()) / 150; r = T * g.uniform(.72, 1.05); x, y = cx + r * math.cos(a), cy + r * math.sin(a); s = g.uniform(1.5, 3.0)
        poser(me_touffe(int(g.integers(4)), 420, .26, .11), (x, y, g.uniform(.2, 5.5)), (g.normal(0, .3), g.normal(0, .3), g.uniform(0, 6)), s)
    if cime:
        for _ in range(95):
            a, r = g.uniform(0, 6.28), T * g.uniform(0, 1.05) ** .5; x, y = cx + r * math.cos(a), cy + r * math.sin(a); s = g.uniform(1.3, 2.5)
            if vide(x, y, -.6) and g.random() < .93: continue
            poser(me_touffe(int(g.integers(4)), 420, .26, .11), (x, y, g.uniform(6.0, 12.0)), (0, 0, g.uniform(0, 6)), s)
    return tr
def lumiere(soleil=(.75, .1, .5), force=4.2, col=(1, .90, .74), ciel=((.40, .58, .62), (.10, .16, .11)), fciel=.75, ang=.03):
    s = bpy.context.scene; l = bpy.data.lights.new('soleil', 'SUN'); l.energy = force; l.color = col; l.angle = ang; o = bpy.data.objects.new('soleil', l); o.rotation_euler = soleil; s.collection.objects.link(o)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; bg.inputs[1].default_value = fciel; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); k = N.new('ShaderNodeValToRGB'); k.color_ramp.elements[0].position = .42; k.color_ramp.elements[1].position = .62; k.color_ramp.elements[0].color = (*ciel[1], 1); k.color_ramp.elements[1].color = (*ciel[0], 1); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = .5; m.inputs[2].default_value = .5; L.new(sp.outputs['Z'], m.inputs[0]); L.new(m.outputs[0], k.inputs[0]); L.new(k.outputs[0], bg.inputs[0]); return o
# ---------------- objets
def bois(i=0): return materiau(f'bois{i}', *[((.075, .036, .016), (.19, .10, .046)), ((.04, .020, .011), (.10, .052, .026)), ((.20, .13, .07), (.36, .25, .14))][i], 5, .7, .5, .008, 8, .3, etire=(5, 5, .7))
def mince(nom, col): return materiau(nom, tuple(np.array(col) * .8), col, 20, .6, .1, .002, 3)
def paille(): return materiau('paille', (.20, .15, .06), (.46, .37, .17), 12, .9, .3, .01, 5)
@memo
def me_toit(i):
    g = R(i + 400); V, F = [], []
    for et in range(9):
        r = .35 + 2.05 * et / 8; z = 3.55 - 1.75 * et / 8; n = int(26 + 11 * et)
        for k in range(n): a = 2 * math.pi * k / n + g.normal(0, .03); d = [math.cos(a) * .8, math.sin(a) * .8, -.72]; feuille(V, F, [math.cos(a) * r * .72, math.sin(a) * r * .72, z + .05], d, [math.cos(a), math.sin(a), 1], g.uniform(.6, .85), g.uniform(.10, .16), .45, 4, .15, .35)
    return maille(f'toit{i}', V, F, paille())
def hutte(x, y, r=0, s=1., i=0):
    poser(me_toit(i), (x, y, 0), (0, 0, r), s); V, F = tube([[0, 0, -.1], [0, 0, 1], [0, 0, 2.1]], 1.45, 40, .05, i); poser(maille(f'mur{i}{x:.0f}', V, F, materiau('torchis', (.20, .12, .065), (.36, .24, .14), 4, .95, .5, .02, 8)), (x, y, 0), (0, 0, r), s)
    c, sn = math.cos(r), math.sin(r); p = boite(f'porte{x:.1f}', (.8, .12, 1.55), (x + s * 1.44 * sn, y - s * 1.44 * c, .78 * s), mat('noir', (.008, .006, .005), 1), .05, (0, 0, r), col=coll()); p.scale = (s,) * 3
    for k in range(14): a = 2 * math.pi * k / 14 + .2; V, F = tube([[0, 0, -.1], [.01, .02, 1], [0, 0, 2.05]], .04, 8, .2, k); poser(maille('piquet', V, F, bois(1)), (x + s * 1.5 * math.cos(a), y + s * 1.5 * math.sin(a), 0), (0, 0, a), s)
COUL = [(.55, .10, .04), (.80, .50, .10), (.72, .66, .50), (.05, .16, .16), (.02, .015, .012)]
def totem(x, y, r=0., s=1., i=0):
    """poteau sculpté : têtes stylisées et bandes gravées (motifs inventés)"""
    g = R(i + 500); z = 0.; M = [mince(f'peint{k}', c) for k, c in enumerate(COUL)]; e = bpy.data.objects.new(f'totem{i}', None); coll().objects.link(e)
    def T(prof, m, n=28): o = tour('t', prof, m, 'Z', n, e); [c.objects.unlink(o) for c in list(o.users_collection)]; coll().objects.link(o); return o
    for k in range(4):
        h = .62; r0 = .21 - .012 * k; T([(z, .0), (z, r0 * 1.12), (z + .05, r0 * 1.15), (z + .07, r0), (z + h - .10, r0 * .97), (z + h - .08, r0 * 1.10), (z + h - .02, r0 * 1.10), (z + h, 0)], bois(k % 2))
        T([(z + .075, r0 * 1.02), (z + .115, r0 * 1.03), (z + .12, 0)], M[(k + i) % 3]); T([(z + h - .15, 0), (z + h - .145, r0 * 1.02), (z + h - .115, r0 * 1.02)], M[(k + i + 1) % 3])
        for sg in (-1, 1): o = tour('oeil', [(-.03, 0), (-.03, .05), (.015, .045), (.02, 0)], M[2], 'X', 20, e); o.rotation_euler = (0, 0, -math.pi / 2); o.location = (sg * .085, -r0 * .93, z + .40); o2 = tour('pup', [(-.03, 0), (-.03, .022), (.028, .02), (.03, 0)], M[4], 'X', 14, e); o2.rotation_euler = (0, 0, -math.pi / 2); o2.location = (sg * .08, -r0 * .95, z + .40); b = boite('sourcil', (.13, .05, .03), (sg * .085, -r0 * .95, z + .475), M[(k + i) % 2], .008, (0, sg * (.25 if k % 2 else -.2), 0), e); [([c.objects.unlink(q) for c in list(q.users_collection)], coll().objects.link(q)) for q in (o, o2, b)]
        for q in (boite('nez', (.05, .09, .15), (0, -r0 * 1.0, z + .32), bois(1 - k % 2), .015, (.15, 0, 0), e), boite('bouche', (.20, .05, .07), (0, -r0 * .97, z + .20), M[4], .012, (0, 0, 0), e), *[boite('dent', (.026, .02, .03), ((d - 2) * .038, -r0 * .97 - .02, z + .215 - .03 * (d % 2)), M[2], .004, (0, 0, 0), e) for d in range(5)]): [c.objects.unlink(q) for c in list(q.users_collection)]; coll().objects.link(q)
        z += h
    for sg in (-1, 1): q = boite('aile', (.55, .06, .20), (sg * .36, 0, z - .35), M[(i + 1) % 2], .02, (0, -sg * .25, 0), e); [c.objects.unlink(q) for c in list(q.users_collection)]; coll().objects.link(q)
    V, F = [], []
    for k in range(12): a = 2 * math.pi * k / 12; feuille(V, F, [0, 0, z - .05], [math.cos(a) * .5, math.sin(a) * .5, 1], [-math.cos(a), -math.sin(a), 1], .42, .09, .9, 6)
    q = poser(maille('coiffe', V, F, feuillage(1))); q.parent = e; e.location = (x, y, -.05); e.rotation_euler = (0, 0, r); e.scale = (s,) * 3; return e
def trone(x=0, y=0, r=0.):
    e = bpy.data.objects.new('trone', None); coll().objects.link(e); M = [mince(f'peint{k}', c) for k, c in enumerate(COUL)]
    def b(*a, **k): q = boite(*a, parent=e, **k); [c.objects.unlink(q) for c in list(q.users_collection)]; coll().objects.link(q); return q
    b('socle', (2.5, 2.1, .22), (0, .1, .11), bois(1), bev=.04); b('socle2', (1.9, 1.6, .20), (0, .2, .31), bois(0), bev=.04); b('assise', (.98, .80, .16), (0, .15, .83), bois(0), bev=.05); b('coussin', (.80, .70, .06), (0, .12, .925), mince('coussin', (.42, .06, .04)), bev=.03)
    for sg in (-1, 1):
        b('pied', (.15, .74, .50), (sg * .42, .15, .60), bois(1), bev=.03); b('bras', (.15, .80, .11), (sg * .53, .06, 1.17), bois(0), bev=.04); b('mont', (.12, .12, .34), (sg * .53, -.24, .98), bois(1), bev=.03); b('mont2', (.12, .12, .34), (sg * .53, .36, .98), bois(1), bev=.03)
        o = tour('pomme', [(-.10, 0), (-.09, .06), (-.03, .098), (.04, .09), (.09, .05), (.10, 0)], mince('os', (.70, .62, .46)), 'Z', 24, e); o.location = (sg * .53, -.36, 1.24); b('montant', (.14, .13, 1.55), (sg * .47, .52, 1.55), bois(1), bev=.03)
        o2 = tour('pointe', [(0, .075), (.05, .10), (.13, .07), (.30, .004)], M[1], 'Z', 20, e); o2.location = (sg * .47, .52, 2.32); [([c.objects.unlink(q) for c in list(q.users_collection)], coll().objects.link(q)) for q in (o, o2)]
    b('dossier', (.86, .09, 1.35), (0, .53, 1.60), bois(0), bev=.03)
    for k in range(5):
        for j in range(2): b('los', (.10, .02, .10), ((k - 2) * .165, .475, 2.02 - j * .20), M[(k + j) % 3], bev=.006, rot=(0, math.pi / 4, 0))
    V, F = [], []
    for k in range(19): a = math.pi * (k + .5) / 19; d = [math.cos(a), .10, math.sin(a) + .12]; feuille(V, F, [math.cos(a) * .25, .62 + .015 * (k % 3), 1.95 + .15 * math.sin(a)], d, [0, -1, 0], 1.25 + .25 * math.sin(a), .24, .12, 9, .25, .55)
    q = poser(maille('eventail', V, F, feuillage(1))); q.parent = e; e.location = (x, y, 0); e.rotation_euler = (0, 0, r); return e
def torche(x, y, h=1.7):
    V, F = tube([[0, 0, -.1], [.01, 0, .8], [0, 0, h]], .035, 10, .2, x); poser(maille('torche', V, F, bois(1)), (x, y, 0)); o = tour('bol', [(0, .02), (.03, .10), (.14, .12), (.12, .09), (.08, 0)], bois(1), 'Z', 20); o.location = (x, y, h); [c.objects.unlink(o) for c in list(o.users_collection)]; coll().objects.link(o)
    V, F = tube([[0, 0, 0], [.01, 0, .1], [-.01, .01, .22], [.01, 0, .34]], lambda t, a: .085 * math.sin(math.pi * (t * .85 + .12)) ** .8 + .002, 14, .5, x); poser(maille('flamme', V, F, mat('flamme', (1, .4, .05), 1, e=9, ec=(1, .35, .06))), (x, y, h + .08))
def village(seed=3):
    """clairière : cercle de pierres, trône au fond (y=+4.4), huttes, totems, torches"""
    def piste(x, y): d = math.hypot(x, y * .9); return 1 - float(lisse(5.6, 7.2, d + .5 * mn.noise(Vector((x * .7, y * .7, 1))))) if y > -5 else max(1 - float(lisse(5.6, 7.2, d)), 1 - float(lisse(.8, 1.5, abs(x - .3 * math.sin(y)))))
    def vide(x, y, m): return math.hypot(x, y * .9) < 6.9 + m or (abs(x) < 1.6 + m and y < 0) or math.hypot(x + 5.6, y - 5.2) < 2.6 + m or math.hypot(x - 5.9, y - 4.6) < 2.6 + m or math.hypot(x - 7.2, y + 2.2) < 2.6 + m or math.hypot(x + 7.4, y + 1.6) < 2.6 + m
    foret(piste, vide, seed, 95, 21, 250); g = R(9)
    for i in range(26):
        a = 2 * math.pi * i / 26
        if abs(math.sin(a) + 1) < .06: continue
        r = 4.1 + g.normal(0, .06); poser(me_pierre(int(g.integers(5))), (r * math.cos(a), r * math.sin(a), .03), (0, 0, g.uniform(0, 6)), g.uniform(.11, .24))
    trone(0, 4.9); hutte(-5.6, 5.4, .75, 1.05, 0); hutte(5.9, 4.8, -.8, 1.05, 1); hutte(7.4, -2.4, -1.6, 1., 2); hutte(-7.6, -1.8, 1.5, 1., 0)
    totem(-2.35, 5.3, .15, 1.05, 0); totem(2.35, 5.3, -.15, 1.05, 1); totem(-4.9, 1.6, 1.1, .95, 2); totem(4.9, 1.4, -1.1, .95, 3); totem(-3.4, -4.7, 2.7, .95, 4); totem(3.4, -4.7, -2.7, .95, 5)
    for x, y in ((-1.7, 4.0), (1.7, 4.0), (-4.3, 3.3), (4.3, 3.3)): torche(x, y)
# ---------------- avion
def avion(casse=False):
    """long-courrier blanc à filets vert et or (compagnie imaginaire) ; nez vers -X"""
    e = bpy.data.objects.new('avion', None); coll().objects.link(e); L = 34; n = 48; m = 90; V, F = [], []
    bl = mat('coque', (.86, .87, .88), .22, spec=.5, coat=.6); N, K = bl.node_tree.nodes, bl.node_tree.links; tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], s.inputs[0])
    def M(op, a, b=None): q = N.new('ShaderNodeMath'); q.operation = op; [K.new(v, q.inputs[i]) if not isinstance(v, (int, float)) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return q.outputs[0]
    def dans(v, a, b): return M('MULTIPLY', M('GREATER_THAN', v, a), M('LESS_THAN', v, b))
    x, z = s.outputs[0], s.outputs[2]; fx = M('FRACT', M('DIVIDE', M('ADD', x, 50.), .62)); hub = M('MULTIPLY', M('MULTIPLY', dans(fx, .28, .70), dans(z, .28, .68)), dans(x, -12.5, 11.8)); cock = M('MULTIPLY', dans(z, .45, .95), dans(x, -15.9, -14.75)); vert = dans(z, -.30, -.02); orr = dans(z, -.40, -.33)
    def mix(f, a, b): q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; K.new(f, q.inputs[0]); [K.new(v, q.inputs[i]) if not isinstance(v, tuple) else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, a), (7, b))]; return q.outputs[2]
    c = mix(vert, (.86, .87, .88), (.01, .20, .10)); c = mix(orr, c, (.75, .42, .04)); c = mix(M('MAXIMUM', hub, cock), c, (.012, .016, .022)); K.new(c, N['Principled BSDF'].inputs['Base Color'])
    for i in range(m):
        t = i / (m - 1); X = -L / 2 + L * t; r = 1.9 * min(1, (1 - (1 - min(t / .13, 1)) ** 2.2)) ** .62 * (1 - .93 * max(0, (t - .68) / .32) ** 1.7); zc = -.35 * (1 - min(t / .13, 1)) ** 2 + 1.25 * max(0, (t - .68) / .32) ** 1.6
        for j in range(n): a = 2 * math.pi * j / n; V.append([X, r * math.sin(a), zc + r * math.cos(a)])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; q = poser(maille('fuselage', V, F, bl)); q.parent = e; gris = mat('aile', (.62, .64, .67), .3, spec=.5, coat=.3); vt = mat('derive', (.01, .20, .10), .28, coat=.6)
    def aile(nom, A, Bp, ca, cb, ep, m_, vertical=False):
        V = []; pr = [(0, 0), (.02, .35), (.12, .8), (.35, 1), (.7, .55), (1, .03), (.7, -.25), (.35, -.45), (.1, -.4), (.02, -.2)]
        for (p, c_) in ((A, ca), (((np.array(A) + Bp) / 2), (ca + cb) / 2), (Bp, cb)):
            for u, w in pr: V.append(np.array(p) + ([u * c_, w * ep * c_, 0] if vertical else [u * c_, 0, w * ep * c_]))
        k = len(pr); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(2) for j in range(k)] + [tuple(range(2 * k, 3 * k))]; o = poser(maille(nom, V, F, m_)); o.parent = e; angle(o, .8); return o
    for sg in (-1, 1):
        if casse and sg == 1: aile('aile', (-3.5, sg * 1.5, -.9), (.6, sg * 6, -.55), 6.0, 4.2, .06, gris)
        else: aile('aile', (-3.5, sg * 1.5, -.9), (5.2, sg * 16.5, .9), 6.0, 1.5, .06, gris); aile('winglet', (5.2, sg * 16.5, .9), (6.4, sg * 16.9, 2.3), 1.5, .7, .05, vt)
        aile('empennage', (13.2, sg * .5, 1.35), (16.0, sg * 6, 1.8), 3.0, 1.1, .06, gris)
        if not (casse and sg == 1):
            o = tour('moteur', [(-1.70, .84), (-1.95, .86), (-1.8, .98), (-.6, 1.02), (.9, .78), (1.5, .52), (1.5, .3), (2.1, .05), (2.1, 0)], gris, 'X', 40, e); o.location = (-3.6, sg * 5.4, -1.85); f = tour('soufflante', [(-1.70, 0), (-1.72, .84), (-1.5, .84)], mat('sombre', (.02, .02, .025), .4, m=.6), 'X', 32, e); f.location = o.location; [([c.objects.unlink(q) for c in list(q.users_collection)], coll().objects.link(q)) for q in (o, f)]; b = boite('pylone', (2.6, .18, .8), (-2.4, sg * 5.4, -.85), gris, .06, parent=e, col=coll())
    aile('derive', (12.0, 0, 1.6), (16.4, 0, 7.4), 4.6, 1.9, .05, vt, True); return e
def cabine():
    """intérieur : fauteuils, hublots, coffres, allée"""
    pl = materiau('plastique', (.60, .60, .58), (.68, .68, .66), 3, .5, 0); tis = materiau('fauteuil', (.02, .075, .085), (.035, .11, .12), 90, .9, .3, .002); mo = materiau('moquette', (.035, .05, .07), (.06, .08, .11), 160, 1, .5, .004); V, F = [], []; n = 40
    prof = [(-2.05, 0), (-2.12, .5), (-2.08, 1.1), (-1.85, 1.65), (-1.35, 1.80), (-1.25, 1.62), (-.95, 1.66), (-.90, 2.02), (-.45, 2.18), (0, 2.22)]; prof = prof + [(-x, z) for x, z in prof[-2::-1]]
    for y in (-6, 4): V += [[x, y, z] for x, z in prof]
    k = len(prof); o = poser(maille('coque_int', V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], pl)); angle(o, .5); poser(maille('plancher', [[-2.2, -6, 0], [2.2, -6, 0], [2.2, 4, 0], [-2.2, 4, 0]], [(0, 1, 2, 3)], mo)); poser(maille('fond', [[-2.2, 2.9, 0], [2.2, 2.9, 0], [2.2, 2.9, 2.4], [-2.2, 2.9, 2.4]], [(0, 1, 2, 3)], materiau('cloison', (.42, .40, .36), (.47, .45, .41), 2, .6, 0)))
    clair = mat('jour', (1, 1, 1), 1, e=3.2, ec=(.80, .91, 1)); lum = mat('neon', (1, 1, 1), 1, e=5, ec=(1, .93, .82))
    for sg in (-1, 1):
        for y in np.arange(-3, 2.9, .72): b = boite('hublot', (.03, .27, .38), (sg * 2.075, y, 1.17), clair, .10, (0, 0, 0), col=coll()); b2 = boite('cadre', (.03, .36, .48), (sg * 2.092, y, 1.17), pl, .12, col=coll())
        boite('filet', (.03, 9, .03), (sg * .97, -1.4, 1.68), lum, .01, col=coll()); [boite('joint', (.012, .012, .34), (sg * 1.10, y, 1.80), mat('sombre', (.02, .02, .025), .4), 0, col=coll()) for y in np.arange(-3, 2.9, 1.1)]
    def siege(x, y, s=1.):
        for q in (('ass', (.52, .52, .17), (x, y, .42), (.05, 0, 0)), ('dos', (.50, .15, .82), (x, y + .30, .86), (-.14, 0, 0)), ('tete', (.40, .13, .22), (x, y + .37, 1.27), (-.10, 0, 0))): boite(q[0], q[1], q[2], tis, .06, q[3], seg=5, col=coll())
        boite('tetiere', (.36, .02, .20), (x, y + .285, 1.29), materiau('linge', (.75, .73, .68), (.8, .78, .73), 30, .9, .1), .01, (-.10, 0, 0), col=coll()); [boite('accoud', (.06, .42, .06), (x + sg * .29, y + .02, .66), mat('sombre2', (.05, .05, .055), .5), .02, col=coll()) for sg in (-1, 1)]; boite('piet', (.40, .36, .34), (x, y + .05, .17), mat('sombre2', (.05, .05, .055), .5), .02, col=coll())
    for x in (-.62, 0, .62): siege(x, 0)
    for x in (-1.75, 1.75): siege(x, .2); siege(x, 1.5)
    for x in (-.62, 0, .62): siege(x, 1.6)
def epave():
    """clairière de l'écrasement : fuselage couché, débris, terre retournée"""
    f = lambda x, y: float(lisse(6.5, 3.5, math.hypot(x * .8, y) + .8 * mn.noise(Vector((x * .8, y * .8, 2))))) * .75
    foret(f, lambda x, y, m: math.hypot(x, y) < 3.6 + m or (y > 1 and y < 11 and abs(x) < 18) , 5, 75, 24, 240); a = avion(True); a.location = (2, 6.6, 1.35); a.rotation_euler = (.16, .035, .10); a.scale = (.8,) * 3; g = R(31)
    for i in range(34): x, y = g.uniform(-5, 5), g.uniform(.4, 4.2); q = boite('debris', (g.uniform(.15, .7), g.uniform(.1, .5), .02), (x, y, .05), [mat('coque_d', (.7, .71, .72), .4), mat('aile', (.62, .64, .67), .3), mat('brule', (.02, .018, .016), .9)][i % 3], .004, (g.normal(0, .4), g.normal(0, .4), g.uniform(0, 6)), col=coll())
    for i, (x, y, c) in enumerate(((-2.0, .9, (.35, .04, .03)), (2.5, 1.4, (.03, .08, .14)), (3.1, .6, (.20, .12, .05)))): boite('valise', (.55, .22, .38), (x, y, .20), mat(f'val{i}', c, .5), .05, (0, .1 * i, i * .8 + .3), col=coll()); boite('poignee', (.16, .04, .04), (x, y, .42), mat('sombre2', (.05, .05, .055), .5), .015, (0, 0, i * .8 + .3), col=coll())
    for i in range(12): V, F = tube([[0, 0, 0], [.5, .1, .05], [1.3, 0, 0]], .05, 8, .5, i); poser(maille('branche', V, F, ecorce()), (g.uniform(-5, 5), g.uniform(.6, 4), .06), (0, g.normal(0, .1), g.uniform(0, 6)), g.uniform(.6, 1.4))
def sentier():
    c = lambda y: .5 * math.sin(y * .28); foret(lambda x, y: 1 - float(lisse(.65, 1.25, abs(x - c(y)) + .25 * mn.noise(Vector((x, y, 4))))), lambda x, y, m: abs(x - c(y)) < 1.5 + m or math.hypot(x, y) < 2.5 + m, 11, 100, 21, 300)
def fourche():
    def d(x, y): return abs(x) if y < 0 else abs(abs(x) - .62 * y ** .95) * .85
    foret(lambda x, y: 1 - float(lisse(.65, 1.3, d(x, y) + .2 * mn.noise(Vector((x, y, 4))))), lambda x, y, m: d(x, y) < 1.05 + m or (y < 1.5 and math.hypot(x, y) < 1.9 + m), 17, 100, 21, 330)
@memo
def me_grappe(i):
    import bmesh; g = R(i + 700); V, F = [], []; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=16, v_segments=10, radius=.0155); b.verts.ensure_lookup_table(); sv = [np.array(v.co) for v in b.verts]; sf = [[v.index for v in f.verts] for f in b.faces]; b.free()
    for k in range(46): t = (k / 46) ** .8; a = 2.4 * k; r = .046 * (1 - t) ** .6 + .004; p = np.array([r * math.cos(a), r * math.sin(a), -.02 - .17 * t]) + g.normal(0, .003, 3); o = len(V); V += [p + v for v in sv]; F += [[o + q for q in f] for f in sf]
    return maille(f'grappe{i}', V, F, raisin_mat())
def raisin_mat():
    m = bpy.data.materials.get('raisin')
    if m: return m
    m = materiau('raisin', (.055, .008, .055), (.14, .025, .13), 40, .28, 0, spec=.6); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .2; b.inputs['Subsurface Radius'].default_value = (.01, .003, .008); b.inputs['Coat Weight'].default_value = .4; return m
def vigne(x=0, y=0):
    """gros arbre enlacé par une vigne chargée de grappes"""
    poser(me_tronc(2), (x, y, -.22), (0, 0, .4), 1.3); g = R(77); r = .62; pts = [[x + (r + .05) * math.cos(a) , y + (r + .05) * math.sin(a), .25 + .30 * a] for a in np.linspace(0, 13, 90)]; pts = [[p[0], p[1], p[2]] for p in pts]; V, F = tube(pts, .022, 8, .3, 3); poser(maille('cep', V, F, ecorce())); V, F = [], []
    for k in range(150): p = np.array(pts[int(g.integers(4, 88))]); o = np.array([p[0] - x, p[1] - y, 0]); o /= np.linalg.norm(o); p = p + o * .03; feuille(V, F, p, o + g.normal(0, .5, 3), o + [0, 0, .8], g.uniform(.14, .24), g.uniform(.13, .20), .9, 5, .15, .45)
    poser(maille('feuilles_vigne', V, F, feuillage(1)))
    for k in range(26):
        p = np.array(pts[int(8 + k * 3)]); o = np.array([p[0] - x, p[1] - y, 0]); o /= np.linalg.norm(o)
        if o[1] < .5: poser(me_grappe(k % 5), p + o * .11 + [0, 0, -.02], (0, 0, k), g.uniform(.95, 1.3))
def foret_vigne():
    foret(lambda x, y: 1 - float(lisse(.7, 1.5, abs(x + .2 * y) + .25 * mn.noise(Vector((x, y, 4))))), lambda x, y, m: (abs(x + .2 * y) < 1.2 + m and y < 0) or math.hypot(x, y) < 2.4 + m or math.hypot(x - 1.0, y - 1.5) < 1.6 + m, 23, 100, 21, 320); vigne(1.0, 1.35)
def mat_nuage():
    m = bpy.data.materials.get('nuage') or mat('nuage', (.93, .94, .97), 1, spec=0); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = .0; b.inputs['Emission Color'].default_value = (.75, .85, 1, 1); b.inputs['Emission Strength'].default_value = .34; return m
@memo
def me_nuage(i):
    F0 = None; g = R(i + 800); n = 56; q = np.linspace(-1.5, 1.5, n); X, Y, Z = np.meshgrid(q, q, q, indexing='ij'); D = np.full(X.shape, 9.)
    for _ in range(16): c = g.uniform(-1, 1, 3) * [.95, .7, .25]; r = g.uniform(.22, .5); D = smin(D, np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + ((Z - c[2]) * 1.15) ** 2) - r, .12)
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); near = np.abs(D.ravel()) < .28; dd = np.zeros(len(P)); dd[near] = [.16 * mn.fractal(Vector(p) * 2.6 + Vector((i * 9, 0, 0)), .8, 2.1, 4) for p in P[near]]; D = D + dd.reshape(D.shape); D = np.maximum(D, -(Z + .75)); V, F, N = cubes(D, (-1.5,) * 3, 3 / (n - 1)); return maille(f'nuage{i}', V, F, mat_nuage())
def cieux():
    """sol de nuages, colonnes de lumière"""
    g = R(61)
    for i in range(190): a = g.uniform(0, 6.28); r = 34 * g.uniform(.0, 1) ** .6; s = g.uniform(1.0, 2.0) * (1 + r * .05); x, y = r * math.cos(a), r * math.sin(a); poser(me_nuage(i % 5), (x, y, -.52 * s - .10 + (max(0, r - 9) * .13 * g.random() if y > 0 else 0)), (0, 0, g.uniform(0, 6)), (s * 1.2, s * 1.2, s * .8))
    pi = materiau('marbre', (.74, .66, .50), (.86, .80, .66), 2.5, .35, .05, .01, 8)
    for sg in (-1, 1):
        for k in range(3):
            x, y = sg * (3.6 + k * 1.3), 9 + k * 5; V, F = tube([[0, 0, z] for z in np.linspace(-1, 17, 12)], lambda t, a: .85 * (1 + .035 * math.cos(20 * a)) * (1 - .12 * t), 120); poser(maille('colonne', V, F, pi), (x, y, 0)); o = tour('base', [(-.6, 1.3), (.25, 1.3), (.3, 1.18), (.5, 1.18), (.62, 1.0), (.8, .9)], pi, 'Z', 48); o.location = (x, y, 0); [c.objects.unlink(o) for c in list(o.users_collection)]; coll().objects.link(o); q = tour('or', [(.80, .9), (.84, .95), (.92, .95), (.96, .88)], mat('or', (.85, .55, .15), .25, m=1.), 'Z', 48); q.location = (x, y, 0); [c.objects.unlink(q) for c in list(q.users_collection)]; coll().objects.link(q)
def canopee():
    """jungle vue du ciel"""
    g = R(71); 
    for i in range(4200): x, y = g.uniform(-110, 110), -30 + 260 * g.uniform(0, 1) ** 1.25; s = g.uniform(2.6, 5.5); poser(me_touffe(int(g.integers(4)), 1500, .085, .042), (x, y, g.uniform(-1, 2.5) + 2.5 * mn.noise(Vector((x * .03, y * .03, 0)))), (g.normal(0, .2), g.normal(0, .2), g.uniform(0, 6)), (s, s, s * .8))
    for i in range(16): x, y = g.uniform(-160, 160), g.uniform(170, 330); s = g.uniform(14, 30); poser(me_nuage(i % 5), (x, y, g.uniform(20, 95)), (0, 0, g.uniform(0, 6)), (s * 1.6, s, s * .7))
    poser(maille('fond', [[-900, -100, -3], [900, -100, -3], [900, 1500, -3], [-900, 1500, -3]], [(0, 1, 2, 3)], materiau('fondv', (.02, .05, .012), (.03, .08, .02), 1, 1, 0)))
# ---------------- accessoires
def lance(h=2.1):
    e = bpy.data.objects.new('lance', None); bpy.context.scene.collection.objects.link(e); V, F = tube([[0, 0, -h * .5], [.004, 0, 0], [0, .004, h * .5]], .014, 10, .3, 1); a = bpy.data.objects.new('hampe', maille('hampe', V, F, bois(2))); m = mat('silex', (.10, .11, .10), .35); V = [[0, 0, h * .5 + .24], [.034, 0, h * .5 + .07], [0, .010, h * .5 + .09], [-.034, 0, h * .5 + .07], [0, -.010, h * .5 + .09], [0, 0, h * .5 - .02]]; b = bpy.data.objects.new('pointe', maille('pointe', V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], m, False)); V, F = tube([[0, 0, h * .5 - .03], [0, 0, h * .5 + .05]], .021, 10); c = bpy.data.objects.new('lien', maille('lien', V, F, mince('peint0', COUL[0]))); V, F = [], []
    for k in range(6): feuille(V, F, [0, 0, h * .5 - .03], [math.cos(k) * .6, math.sin(k) * .6, -1], [math.cos(k), math.sin(k), .2], .15, .03, .5, 4)
    d = bpy.data.objects.new('plumet', maille('plumet', V, F, feuillage(1)))
    for o in (a, b, c, d): bpy.context.scene.collection.objects.link(o); o.parent = e
    return e
def baton():
    """bâton du chef : bois noueux, crâne de calebasse et plumes"""
    e = bpy.data.objects.new('baton', None); C = bpy.context.scene.collection; C.objects.link(e); V, F = tube([[0, 0, -.95], [.012, 0, -.4], [-.01, .01, .1], [0, 0, .72]], lambda t, a: .020 + .004 * math.sin(t * 40), 12, .3, 2); L = [bpy.data.objects.new('b', maille('bat', V, F, bois(1)))]
    o = tour('gourde', [(.68, .02), (.74, .06), (.82, .085), (.90, .07), (.96, .035), (1.02, .028), (1.05, 0)], mince('peint1', COUL[1]), 'Z', 24); o2 = tour('cercle', [(.79, .082), (.80, .092), (.84, .092), (.85, .084)], mince('peint0', COUL[0]), 'Z', 24); V, F = [], []
    for k in range(9): a = 2 * math.pi * k / 9; feuille(V, F, [0, 0, .70], [math.cos(a) * .7, math.sin(a) * .7, -.8], [math.cos(a), math.sin(a), .3], .24, .045, .4, 6)
    L.append(bpy.data.objects.new('pl', maille('plumes', V, F, [mince('peint0', COUL[0])])))
    for q in L: C.objects.link(q)
    for q in L + [o, o2]: q.parent = e
    return e
def panier(nb=100, graine=1):
    """petit panier de grandes feuilles rempli de raisins"""
    e = bpy.data.objects.new('panier', None); C = bpy.context.scene.collection; C.objects.link(e); V, F = [], []; g = R(graine)
    for k in range(13): a = 2 * math.pi * k / 13; feuille(V, F, [.03 * math.cos(a), .03 * math.sin(a), .004 + .002 * (k % 3)], [math.cos(a), math.sin(a), .22 + .05 * (k % 2)], [-math.cos(a), -math.sin(a), 1], .24, .12, -1.7, 7, .1, .5)
    a = bpy.data.objects.new('vannerie', maille('vannerie', V, F, feuillage(1))); C.objects.link(a); a.parent = e; V, F = tube([[.142 * math.cos(t), .142 * math.sin(t), .088] for t in np.linspace(0, 2 * math.pi, 40)], .007, 6); b = bpy.data.objects.new('lien', maille('lienp', V, F, paille())); C.objects.link(b); b.parent = e
    if nb:
        import bmesh; q = bmesh.new(); bmesh.ops.create_uvsphere(q, u_segments=16, v_segments=10, radius=.0165); me = bpy.data.meshes.new('grain'); q.to_mesh(me); q.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(raisin_mat())
        for i in range(nb): r = .108 * math.sqrt((i + .5) / nb) if nb > 1 else .01; t = 2.4 * i; o = bpy.data.objects.new('grain', me); r *= .95; o.location = (r * math.cos(t), r * math.sin(t), .058 + .45 * r + .075 * (1 - (r / .12) ** 2) + g.uniform(-.006, .010) if nb > 5 else .021); C.objects.link(o); o.parent = e
    return e
def charrette():
    """charrette de bois débordant de noix de coco"""
    e = bpy.data.objects.new('charrette', None); C = bpy.context.scene.collection; C.objects.link(e); O = []
    for z in (.62, .74, .86): O += [boite('pl', (1.35, .03, .11), (0, s * .42, z), bois(2), .008) for s in (-1, 1)] + [boite('pl2', (.03, .84, .11), (s * .67, 0, z), bois(2), .008) for s in (-1, 1)]
    O += [boite('fondc', (1.35, .84, .03), (0, 0, .57), bois(0), .005)] + [boite('brancard', (1.0, .045, .05), (1.1, s * .30, .66), bois(1), .012, (0, -.18, 0)) for s in (-1, 1)] + [boite('poignee', (.045, .70, .045), (1.56, 0, .745), bois(1), .015)]
    roues = []
    for s in (-1, 1):
        w = bpy.data.objects.new('roue_c', None); C.objects.link(w); w.location = (-.05, s * .50, .40); V, F = tube([[.37 * math.cos(t), 0, .37 * math.sin(t)] for t in np.linspace(0, 2 * math.pi, 41)], .034, 8); q = bpy.data.objects.new('jante', maille('jante', V, F, bois(1))); C.objects.link(q); q.parent = w; [setattr(boite('rayon', (.70, .03, .045), (0, 0, 0), bois(2), .01, (0, a * math.pi / 4, 0), w), 'name', 'rayon') for a in range(4)]; m = tour('moyeu', [(-.06, 0), (-.06, .07), (.06, .07), (.06, 0)], bois(1), 'X', 20, w); m.rotation_euler = (0, 0, math.pi / 2); w.parent = e; roues.append(w)
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=.105)
    for v in b.verts: p = v.co; v.co = p * (1 + .05 * mn.noise(p * 22) + .02 * mn.noise(p * 70)) * 1.0; v.co.x *= 1.12
    me = bpy.data.meshes.new('coco'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(materiau('coco', (.055, .028, .013), (.20, .115, .055), 24, .95, .9, .012, 9, etire=(.25, 1.5, 1.5))); g = R(4); n = 0
    for c in range(6):
        nx, ny = 6 - c, 4 - (c + 1) // 2
        if nx < 1 or ny < 1: break
        for i in range(nx):
            for j in range(ny): o = bpy.data.objects.new('coco', me); o.location = ((i - (nx - 1) / 2) * .212 + g.normal(0, .012), (j - (ny - 1) / 2) * .200 + g.normal(0, .012), .69 + c * .165 + .09); o.rotation_euler = g.uniform(0, 6, 3); C.objects.link(o); o.parent = e; n += 1
    for o in O: o.parent = e
    return e, roues
