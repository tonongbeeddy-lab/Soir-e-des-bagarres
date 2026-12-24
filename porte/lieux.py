# Décors de « La Grande Porte » : tout est modelé par le code. Repère : la caméra est vers -Y, les acteurs autour de l'origine.
import os, sys, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'raisins'))
import decor as D; from decor import *; import bmesh
from mathutils import Euler, Quaternion
from commun import boite as _boite, tour as _tour
H = dict(  # soleil (rotation), force, couleur, ciel (zénith, horizon), force du ciel, lueur des nuages (couleur, force), exposition
    jour=((.85, .10, .55), 5.0, (1, .94, .82), ((.10, .28, .72), (.58, .76, .93)), 1.0, ((.72, .84, 1), .30), 0.),
    rose=((1.25, 0, .95), 4.2, (1, .60, .40), ((.42, .26, .52), (1., .52, .46)), .95, ((1, .50, .48), .26), 0.),
    soir=((1.22, 0, -.75), 5.5, (1, .62, .32), ((.20, .20, .46), (1., .56, .30)), .85, ((.95, .50, .42), .18), 0.),
    couchant=((1.40, 0, 2.75), 5.5, (1, .52, .22), ((.24, .17, .36), (1., .50, .20)), .9, ((1, .46, .25), .22), 0.),
    nuit=((.95, .05, 2.5), .55, (.62, .76, 1), ((.006, .012, .045), (.030, .055, .15)), 1.0, ((.16, .26, .60), .14), .55))
def eclairer(h):
    s, f, c, ci, fc, (lc, lf), ex = H[h]; D.lumiere(s, f, c, ci, fc, .02 if h != 'soir' else .012); m = bpy.data.materials.get('nuage')
    if m: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*lc, 1); b.inputs['Emission Strength'].default_value = lf
    if h == 'nuit' and m: b.inputs['Base Color'].default_value = (.55, .62, .80, 1)
    return ex
class Tas:
    """accumulateur de boîtes, cylindres et sphères -> un seul maillage biseauté, à plusieurs matières"""
    def __init__(s): s.V, s.F, s.M, s.m = [], [], [], []
    def _i(s, m):
        if m not in s.m: s.m.append(m)
        return s.m.index(m)
    def box(s, c, d, m, rot=None):
        o = len(s.V); R_ = Euler(rot).to_matrix() if rot else None
        for x in (-.5, .5):
            for y in (-.5, .5):
                for z in (-.5, .5): v = Vector((x * d[0], y * d[1], z * d[2])); s.V.append((R_ @ v if R_ else v) + Vector(c))
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): s.F.append([o + k for k in f]); s.M.append(s._i(m))
        return s
    def cyl(s, a, b, r, m, n=10, r2=None):
        a, b = Vector(a), Vector(b); t = (b - a).normalized(); u = t.orthogonal().normalized(); v = t.cross(u); o = len(s.V); r2 = r if r2 is None else r2
        for p, q in ((a, r), (b, r2)): s.V += [p + (u * math.cos(2 * math.pi * j / n) + v * math.sin(2 * math.pi * j / n)) * q for j in range(n)]
        for j in range(n): s.F.append([o + j, o + (j + 1) % n, o + n + (j + 1) % n, o + n + j]); s.M.append(s._i(m))
        s.F += [[o + j for j in range(n)][::-1], [o + n + j for j in range(n)]]; s.M += [s._i(m)] * 2; return s
    def rev(s, c, prof, m, axe='Y', n=32):
        """révolution : prof = [(position, rayon)] ; axe Y = vers la caméra si négatif"""
        o = len(s.V); k = len(prof)
        for p, r in prof:
            for j in range(n):
                a = 2 * math.pi * j / n; q = (r * math.cos(a), p, r * math.sin(a)) if axe == 'Y' else (r * math.cos(a), r * math.sin(a), p) if axe == 'Z' else (p, r * math.cos(a), r * math.sin(a)); s.V.append(Vector(q) + Vector(c))
        for i in range(k - 1):
            for j in range(n): s.F.append([o + i * n + j, o + i * n + (j + 1) % n, o + (i + 1) * n + (j + 1) % n, o + (i + 1) * n + j]); s.M.append(s._i(m))
        return s
    def fin(s, nom, bis=.008, lisse_=False):
        me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in s.V], [], s.F); [me.materials.append(m) for m in s.m]; me.polygons.foreach_set('material_index', s.M); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bis: E_ = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .9]; bmesh.ops.bevel(b, geom=E_, offset=bis, segments=1, affect='EDGES', clamp_overlap=True)
        for f in b.faces: f.smooth = lisse_
        b.to_mesh(me); b.free(); return me
def P_(me, loc=(0, 0, 0), rot=(0, 0, 0), ech=1., par=None, ombre=False, cache=False):
    o = D.poser(me, loc, rot, ech); o.parent = par
    if ombre: o['ombre'] = 1
    if cache: o['cache'] = 1
    return o
# ---------------- matières
def or_(): return mat('or_vieux', (.86, .62, .26), .20, 1.)
def fer(): return mat('fer', (.09, .09, .10), .45, .9)
def lueur(k='lueur', c=(1, .62, .25), e=6.): return mat(k, c, .5, e=e, ec=c)
def bleu(i=0, ech=1.):
    """bois peint en bleu, écaillé par le temps"""
    nom = f'bleu{i}_{ech}'; m = bpy.data.materials.get(nom)
    if m: return m
    c = [((.030, .125, .34), (.055, .20, .47)), ((.022, .095, .27), (.045, .165, .40)), ((.05, .17, .38), (.09, .27, .52))][i % 3]; m = materiau(nom, *c, 1.6 * ech, .62, .35, .02 / ech, 8, .3, etire=(3.5, 3.5, .35)); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; k = next(q for q in N if q.type == 'VALTORGB'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.2 * ech, 4.2 * ech, .32 * ech); mp.inputs['Location'].default_value = (i * 3.1, 0, i); L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .7; L.new(mp.outputs[0], n.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .575, .60; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0, 0, 0, 1), (.85, .85, .85, 1); L.new(n.outputs[0], r.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(r.outputs[0], x.inputs[0]); L.new(k.outputs[0], x.inputs[6]); x.inputs[7].default_value = (.24, .165, .10, 1); L.new(x.outputs[2], b.inputs['Base Color']); return m
def peint(i): c = [(.62, .20, .14), (.16, .36, .30), (.72, .48, .14), (.30, .22, .44), (.74, .68, .54), (.10, .28, .44), (.50, .10, .16), (.42, .50, .24), (.80, .44, .36), (.36, .38, .40)][i % 10]; return materiau(f'peint_{i % 10}', tuple(np.array(c) * .62), c, 7, .7, .35, .006, 8, .3, etire=(4, 4, .5))
def pierre_(k=0): return materiau(f'pierreb{k}', *[((.26, .25, .22), (.50, .47, .41)), ((.10, .10, .11), (.22, .21, .21)), ((.42, .40, .34), (.62, .58, .49))][k], 3, .9, .5, .02, 9)
def planche(): return bois(2)
def toile(i): c = [(.74, .16, .10), (.86, .80, .66), (.10, .32, .34), (.82, .52, .12)][i % 4]; return materiau(f'toile{i % 4}', tuple(np.array(c) * .8), c, 40, .95, .1, .002, 3)
# ---------------- portes
PORTES = 14
@memo
def me_porte(i, noire=False):
    """porte debout dans son cadre, 0,95 x 2,05 m, face vers -Y ; chaque numéro a sa forme"""
    g = R(i + 900); t = Tas(); st = i % 5; mp = mat('noirporte', (.018, .016, .020), .35) if noire else peint(i); mc = mat('noircadre', (.030, .026, .030), .4) if noire else (peint(i + 3) if i % 3 == 0 else bois(i % 3)); w, h = (.90, 2.02) if noire else (g.uniform(.80, 1.0), g.uniform(1.85, 2.2)); e = .09
    for s in (-1, 1): t.box((s * (w / 2 + e / 2), 0, h / 2), (e, .16, h), mc)
    arc = st in (1, 3) and not noire
    if arc:
        n = 12
        for k in range(n): a = math.pi * (k + .5) / n; t.box((-(w / 2 + e / 2) * math.cos(a), 0, h + (w / 2 + e / 2) * math.sin(a) * .8), (e, .16, (w + e) * math.pi / 2 / n * 1.15), mc, (0, a - math.pi, 0))
        q = 9
        for k in range(q): x = -w / 2 + w * (k + .5) / q; z = h + math.sqrt(max(0, 1 - (x / (w / 2 + .03)) ** 2)) * w / 2 * .8; t.box((x, 0, z / 2), (w / q * .97, .05, z), mp)
    else:
        t.box((0, 0, h + e / 2), (w + 2 * e + .06, .18, e), mc); t.box((0, 0, h + e + .02), (w + 2 * e + .14, .22, .04), mc)
        if st in (0, 4) or noire:
            t.box((0, 0, h / 2), (w - .01, .045, h - .01), mp)
            for x in (-.25, .25):
                for z, dz in ((.25, .34), (.63, .30), (.89, .13)): t.box((x * w, -.026, z * h), (w * .36, .022, dz * h), mp); t.box((x * w, -.036, z * h), (w * .28, .022, dz * h - .07), mp)
        else:
            q = 6
            for k in range(q): t.box((-w / 2 + w * (k + .5) / q, g.normal(0, .003), h / 2), (w / q * .965, .05, h - .02), mp)
            for z in (.2, .8): t.box((0, -.035, h * z), (w * .94, .03, .12), mp)
    ml = or_() if noire or i % 2 else fer()
    if not noire and st != 0:
        for z in (.22, .78): t.box((-w * .22, -.055, h * z), (w * .5, .012, .045), ml)
    t.rev((w * .38, -.03, h * .48), [(-.012, .040), (-.018, .034), (-.03, .014), (-.055, .014), (-.062, .032), (-.085, .036), (-.105, .022), (-.110, .001)], ml, n=16); t.box((0, .0, -.02), (w + 2 * e, .26, .05), mc); return t.fin(f'porte{i}{noire}', .007)
def porte(i=0, noire=False):
    """porte animable (accessoire)"""
    o = bpy.data.objects.new('porte', me_porte(i, noire)); bpy.context.scene.collection.objects.link(o); return o
def judas(o, e=0.):
    m = mat('judas', (1, .62, .22), .4, e=1., ec=(1, .55, .16)); a = bpy.data.objects.new('judas', Tas().rev((0, -.05, 1.52), [(0, .034), (-.02, .034), (-.026, .026), (-.02, .018)], or_(), n=24).fin('judas_', 0, True)); b = bpy.data.objects.new('oeil', Tas().rev((0, -.058, 1.52), [(0, .018), (-.002, .0001)], m, n=20).fin('oeil_', 0)); [(bpy.context.scene.collection.objects.link(q), setattr(q, 'parent', o)) for q in (a, b)]; return m
# ---------------- la ville accrochée
@memo
def me_maison(i, nuit=False):
    g = R(i + 1000); t = Tas(); w, d, h = g.uniform(2.2, 3.2), g.uniform(1.6, 2.2), g.uniform(2.0, 2.7); m = peint(int(g.integers(10))); r = peint(int(g.integers(10))); q = int(w / .3); f = lueur('fenetre_n', (1, .60, .22), 9) if nuit else mat('vitre', (.04, .05, .07), .1); hp = g.uniform(.8, 1.4)
    for k in range(q): x = -w / 2 + w * (k + .5) / q; z = h + hp * (1 - abs(x) / (w / 2)); t.box((x, -d / 2, z / 2), (w / q * .96, .06, z), m)
    for s in (-1, 1): t.box((s * w / 2, 0, h / 2), (.07, d, h), m)
    a = math.atan2(hp, w / 2); L_ = math.hypot(hp, w / 2) + .35
    for s in (-1, 1): t.box((s * (w / 4 + .10), -.1, h + hp / 2 - .02), (L_, d + .5, .08), r, (0, s * a, 0))
    t.box((g.uniform(-.2, .2) * w, -d / 2 - .04, .95), (.75, .05, 1.8), peint(i + 4))
    for x, z in ((-.33, h * .62), (.33, h * .62), (0, h + hp * .35)): t.box((x * w, -d / 2 - .045, z), (.5, .04, .55), planche()); t.box((x * w, -d / 2 - .065, z), (.38, .03, .43), f)
    t.box((w * .3, .1, h + hp * .8), (.3, .3, .9), pierre_()); return t.fin(f'maison{i}{nuit}', .012)
@memo
def me_echelle(L=6., n=0):
    t = Tas(); m = materiau('echelle', (.40, .25, .08), (.62, .42, .15), 6, .6, .3, .005, 6, etire=(4, 4, .6)); [t.cyl((s * .24, 0, 0), (s * .24, 0, L), .030, m, 8) for s in (-1, 1)]; [t.cyl((-.27, 0, .18 + k * .32), (.27, 0, .18 + k * .32), .020, m, 7) for k in range(int(L / .32))]; return t.fin(f'echelle{L}{n}', 0, True)
@memo
def me_plate(L=4., p=2., i=0):
    """plancher sur consoles, 0 = bord supérieur ; profondeur p vers -Y"""
    t = Tas(); g = R(i + 1200); q = max(3, int(L / .28)); mb = [planche(), bois(0)]
    for k in range(q): t.box((-L / 2 + L * (k + .5) / q, -p / 2 + g.normal(0, .03), -.03), (L / q * .95, p + g.normal(0, .05), .055), mb[int(g.random() < .25)])
    for y in (-p + .15, -.2): t.box((0, y, -.12), (L, .10, .12), bois(0))
    for x in (-L / 2 + .2, L / 2 - .2): t.cyl((x, 0, -p * .9), (x, -p + .15, -.15), .05, bois(0), 8); t.cyl((x, -.03, -p), (x, -.03, 0), .05, bois(0), 8)
    return t.fin(f'plate{L}{p}{i}', .006)
@memo
def me_auvent(i, L=3.):
    t = Tas(); q = 10
    for k in range(q): t.box((-L / 2 + L * (k + .5) / q, -.8, 2.55), (L / q, 1.9, .03), toile(i if k % 2 else 1), (.32, 0, 0)); t.box((-L / 2 + L * (k + .5) / q, -1.70, 2.16), (L / q, .02, .22), toile(i if k % 2 else 1))
    for s in (-1, 1): t.cyl((s * L / 2, -1.65, 0), (s * L / 2, -1.65, 2.3), .04, bois(0), 8)
    t.box((0, -1.2, .85), (L * .92, .6, .06), planche()); t.box((0, -1.45, .42), (L * .92, .04, .8), planche()); g = R(i)
    for k in range(9): t.rev((-L * .4 + L * .1 * k, -1.2 + g.normal(0, .1), .88), [(0, .09), (.06, .12), (.13, .10), (.18, .02)], peint(int(g.integers(10))), 'Z', 12)
    return t.fin(f'auvent{i}{L}', .004)
@memo
def me_tonneau(): return Tas().rev((0, 0, 0), [(0, .01), (0, .26), (.2, .31), (.45, .33), (.7, .31), (.9, .26), (.9, .01)], bois(0), 'Z', 24).rev((0, 0, 0), [(.16, .312), (.16, .325), (.22, .33), (.22, .315)], fer(), 'Z', 24).rev((0, 0, 0), [(.68, .315), (.68, .33), (.74, .322), (.74, .30)], fer(), 'Z', 24).fin('tonneau', .004, True)
@memo
def me_caisse(i=0):
    t = Tas(); m = planche(); [t.box((0, 0, .06 + .12 * k), (.6, .6, .112), m) for k in range(5)]; [t.box((x * .3, y * .3, .3), (.07, .07, .62), bois(0)) for x in (-1, 1) for y in (-1, 1)]; return t.fin('caisse', .006)
@memo
def me_lanterne(nuit=True):
    t = Tas(); f = lueur('flamme', (1, .55, .18), 22); t.rev((0, 0, 0), [(0, .07), (.02, .075), (.04, .06)], fer(), 'Z', 16).rev((0, 0, 0), [(.05, .02), (.09, .032), (.14, .02), (.19, .002)], f, 'Z', 12).rev((0, 0, 0), [(.22, .075), (.25, .07), (.31, .02), (.33, .012)], fer(), 'Z', 16); [t.cyl((.06 * math.cos(a), .06 * math.sin(a), .03), (.06 * math.cos(a), .06 * math.sin(a), .23), .005, fer(), 6) for a in (0, 1.57, 3.14, 4.71)]; return t.fin('lanterne', 0, True)
@memo
def me_panier():
    """grande nacelle d'osier (1,25 m), fond à z=0"""
    V, F = [], []; n, k = 64, 30
    for j in range(k):
        z = j / (k - 1) * .82
        for i in range(n): a = 2 * math.pi * i / n; r = .50 + .12 * math.sin(z / .82 * 1.7) + .020 * (1 if (i // 4 + j // 3) % 2 else -1); V.append((r * math.cos(a), r * math.sin(a), z))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; o = len(V); V.append((0, 0, .02)); F += [(o, (i + 1) % n, i) for i in range(n)]; m = materiau('osier', (.30, .18, .07), (.60, .42, .20), 30, .8, .3, .004, 5); 
    a_, b_ = tube([[.62 * math.cos(a), .62 * math.sin(a), .83] for a in np.linspace(0, 2 * math.pi, 49)], .032, 8, .2); F += [tuple(o + 1 + q for q in f) for f in b_]; V += [tuple(v) for v in a_]; me = maille('panier', V, F, [m, materiau('osier2', (.16, .085, .03), (.36, .22, .09), 30, .85, .3, .004, 5)]); n_ = (k - 1) * n; [setattr(me.polygons[q], 'material_index', ((q % n) // 4 + (q // n) // 3) % 2) for q in range(n_)]; return me
def corde(P, r=.018, par=None, coll_=True):
    V, F = tube(P, r, 7); o = P_(maille('corde', V, F, materiau('chanvre', (.34, .24, .12), (.58, .44, .25), 60, .95, .4, .004, 3)), par=par); return o
def mur_bleu(x0, x1, z0, z1, y=0., ech=1., par=None, larg=.62, seed=0):
    """paroi de grandes planches bleues usées, face vers -Y"""
    g = R(seed + 77); T_ = [Tas(), Tas(), Tas()]; x = x0
    while x < x1:
        w = larg * g.uniform(.75, 1.3); z = z0 - g.uniform(0, 5)
        while z < z1: h = g.uniform(5, 13); i = int(g.integers(3)); T_[i].box((x + w / 2, y + .15 + g.uniform(-.02, .035), z + h / 2), (w * .985, .3, h - .02), bleu(i, ech)); z += h
        x += w
    P_(Tas().box(((x0 + x1) / 2, y + .5, (z0 + z1) / 2), (x1 - x0, .2, z1 - z0 + 8), mat('fondnoir', (.01, .02, .04), .9)).fin('doublure', 0), par=par); return [P_(t.fin('planches', .012), par=par) for t in T_]
def cloute(L, y=0., r=.16):
    t = Tas(); [t.rev((x, y, z), [(0, r * 1.25), (-.03, r * 1.2), (-.04, r), (-r * .6, r * .8), (-r * .95, r * .4), (-r, .001)], materiau('clou', (.10, .05, .03), (.26, .14, .07), 9, .6, .3, .01, 6), n=18) for x, z in L]; return P_(t.fin('clous', 0, True))
def quartier(x0, x1, z0, z1, n=30, y=0., vide=(), seed=1, nuit=False, par=None, pas=4.2, s=1.):
    """plateformes, maisons, échelles, auvents et cordages accrochés à la paroi ; vide = [(x,z,rayon x, rayon z)]"""
    g = R(seed); K = []
    ok = lambda x, z: not any(abs(x - a) < c and abs(z - b) < d for a, b, c, d in vide)
    for z in np.arange(z0, z1, pas):
        x = x0 + g.uniform(0, 2)
        while x < x1:
            L = [4., 5., 6.][g.integers(3)]; zz = z + g.uniform(-.8, .8)
            if g.random() < n / 30 and ok(x, zz):
                P_(me_plate(L, 2.4, int(g.integers(4))), (x, y, zz), par=par); K.append((x, zz, L)); u = g.random()
                if u < .62: P_(me_maison(int(g.integers(12)), nuit), (x + g.uniform(-.6, .6), y - 1.05, zz), par=par)
                elif u < .85: P_(me_auvent(int(g.integers(4))), (x, y - .1, zz), par=par)
                for _ in range(g.integers(1, 4)): P_(me_tonneau() if g.random() < .5 else me_caisse(), (x + g.uniform(-.45, .45) * L, y - g.uniform(1.9, 2.2), zz), (0, 0, g.uniform(0, 3)), g.uniform(.7, 1.), par=par)
                if g.random() < .7: P_(me_echelle(6.), (x + L * .42 * g.choice((-1, 1)), y - .25 - .3, zz - .2), (-.06, 0, 0), (1, 1, pas / 5.6 * 1.05), par=par)
                if g.random() < .5: P_(me_lanterne(), (x + L * .4, y - 2.2, zz + 1.5), ech=1.6, par=par)
            x += L + g.uniform(.3, 2.2)
    for k in range(len(K) // 2):
        a, b = K[g.integers(len(K))], K[g.integers(len(K))]
        if abs(a[0] - b[0]) < 16 and abs(a[1] - b[1]) < 9 and a != b:
            A, B_ = np.array([a[0], y - 2.3, a[1] + 1.8]), np.array([b[0], y - 2.3, b[1] + 1.8]); corde([A + (B_ - A) * t - np.array([0, 0, 1]) * 2.6 * t * (1 - t) for t in np.linspace(0, 1, 14)], .025, par)
            if g.random() < .6:      # linge / fanions
                V, F = [], []; tt = Tas()
                for t in np.linspace(.08, .92, 9): p = A + (B_ - A) * t - np.array([0, 0, 1]) * 2.6 * t * (1 - t); tt.box((p[0], p[1], p[2] - .22), (.34, .012, .42), toile(int(g.integers(4))), (g.normal(0, .15), 0, 0))
                P_(tt.fin('linge', 0), par=par)
    return K
def grande_porte(loc=(0, 0, 0), s=1., nuit=False, ville=True, seed=2, claire=False):
    """la Grande Porte : 100 unités de haut, avec sa ville accrochée ; s = échelle"""
    e = bpy.data.objects.new('grandeporte', None); D.coll().objects.link(e); e.location = loc; e.scale = (s,) * 3; t = Tas(); w, h = 44, 96; b0, b1, b2 = bleu(0, .16), bleu(1, .16), bleu(2, .16); o = or_()
    t.box((0, 1.2, h / 2), (w, 2, h), b1)
    for x, d in ((-w / 2 + 3, 6), (0, 5), (w / 2 - 3, 6)): t.box((x, -.1, h / 2), (d, 1.6, h), b0)
    for z, d in ((4, 8), (34, 6), (62, 6), (84, 5), (h - 2.5, 5)): t.box((0, -.15, z), (w, 1.6, d), b0)
    for x in (-1, 1):
        for z, d in ((19.5, 23), (48, 22), (73.2, 16.4), (90, 7)):
            t.box((x * 9.2, .1, z), (13.6, .9, d), b2); t.box((x * 9.2, -.25, z), (10.4, .9, d - 3.2), b1)
            for q in (-1, 1): t.box((x * 9.2 + q * 6.6, -.3, z), (.5, 1.3, d), b2); t.box((x * 9.2, -.3, z + q * (d / 2 - .25)), (13.6, 1.3, .5), b2)
    c = peint(5)
    for x in (-1, 1): t.box((x * (w / 2 + 2.6), 0, h / 2), (5.2, 4.5, h), b2); t.box((x * (w / 2 + 2.6), -2.4, h / 2), (3., .8, h - 3), b0)
    t.box((0, 0, h + 2.4), (w + 12, 5, 4.8), b2); t.box((0, -.4, h + 5.4), (w + 15, 7, 1.4), b0); t.box((0, -.2, h + 7.0), (w + 12, 6, 1.8), b2)
    for k in range(3): t.box((0, -.2, h + 8.6 + 1.7 * k), ((w + 6) * (1 - .30 * k), 5, 1.8), b0 if k % 2 else b2)
    for z in (16, 50, 82):     # pentures
        t.box((-w / 2 + 9, -1.15, z), (20, .7, 2.6), o); t.rev((-w / 2 + 19.5, -.8, z), [(0, 2.4), (-.8, 2.2), (-1.1, 1.2), (-1.2, .01)], o, n=24); t.cyl((-w / 2 - .4, -1.6, z - 3), (-w / 2 - .4, -1.6, z + 3), 1.1, o, 16); [t.rev((-w / 2 + 3 + 4 * k, -1.5, z), [(0, .6), (-.4, .4), (-.5, .01)], fer(), n=10) for k in range(4)]
    kx, kz = 17.2, 55; t.box((kx, -1.1, kz - 1), (5, .8, 17), o); t.rev((kx, -1.3, kz + 3), [(0, 2.9), (-.6, 2.7), (-1.0, 1.2), (-2.6, 1.1), (-3.2, 2.2), (-4.4, 3.1), (-5.9, 3.3), (-7.2, 2.7), (-8.0, 1.4), (-8.2, .01)], o, n=40); t.rev((kx, -1.55, kz - 5.6), [(0, .9), (-.05, .01)], lueur('serrure', (1, .72, .30), 7) if nuit else mat('trou', (.005, .005, .008), .9), n=20); t.box((kx, -1.55, kz - 7.2), (.8, .1, 2.6), lueur('serrure', (1, .72, .30), 7) if nuit else mat('trou', (.005, .005, .008), .9))
    if nuit:      # lumière qui filtre autour du battant
        for x in (-1, 1): t.box((x * (w / 2 - .08), -1.0, h / 2), (.30, .3, h), lueur('filet', (1, .72, .34), 5))
        t.box((0, -1.0, h - .1), (w, .3, .3), lueur('filet', (1, .72, .34), 5))
    P_(t.fin('battant', .10), par=e)
    if ville:
        g = R(seed); q = bpy.data.objects.new('ville', None); D.coll().objects.link(q); q.parent = e; q.scale = (.42,) * 3; q.location = (0, -1.0, 0); f = lambda z: max(2, 34 * (1 - z / 118))
        for k in range(26):
            z = 2 + k * 4.4; w_ = f(z); quartier(kx / .42 - w_, kx / .42 + w_ * .33, z, z + .1, 25, 0., (), seed + k, nuit, q, 4.2)
        for x in (kx / .42 - 4, kx / .42 + 2): P_(me_echelle(6., 1), (x, -.6, 0), (0, 0, 0), (2.2, 2, 20.), par=q)
        for x in (-20, -10, 0, 8): z = 100 * (1 - abs(x) / 40); P_(Tas().cyl((0, 0, 0), (0, 0, z), .22, bois(0), 8).fin('mat', 0), (kx / .42 + x, -2.6, 0), par=q)
    return e
def lune(p, r, e=1.6):
    m = bpy.data.materials.get('lune')
    if not m: m = materiau('lune', (.42, .44, .50), (.98, .95, .86), 2.2, 1, 0, 0, 9, 0, ramp=(.38, .60)); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; k = next(q for q in N if q.type == 'VALTORGB'); L.new(k.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = e; b.inputs['Base Color'].default_value = (0, 0, 0, 1); [L.remove(l) for l in list(b.inputs['Base Color'].links)]
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=32, radius=1); me = bpy.data.meshes.new('lune'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); o = P_(me, p, ech=r); o.visible_diffuse = o.visible_shadow = False; return o
def etoiles(n=700, r=1500, seed=4):
    g = R(seed); t = Tas(); m = lueur('etoile', (.8, .88, 1), 3.)
    for _ in range(n): a, e = g.uniform(-1.3, 1.3), g.uniform(.0, 1.2); p = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]) * r; k = g.uniform(.5, 1.6) ** 1.5; t.box(p, (k,) * 3, m)
    P_(t.fin('etoiles', 0))
def mer(n=170, z=-9., r0=8, r1=1100, vide=lambda x, y: False, s0=6., seed=5, y0=-30):
    """mer de nuages, de plus en plus gros au loin, + gros cumulus à l'horizon"""
    g = R(seed)
    for _ in range(n):
        q = g.uniform(0, 1) ** 2.2; y = y0 + (r1 - y0) * q; x = g.uniform(-1, 1) * (30 + y * .75 + 20); s = s0 * g.uniform(.8, 1.7) * (1 + max(0, y) * .022)
        if vide(x, y, s): continue
        P_(me_nuage(int(g.integers(5))), (x, y, z - s * .35 + g.normal(0, s * .10)), (0, 0, g.uniform(0, 6)), (s * 1.6, s * 1.3, s * .8))
def cumulus(L):
    for i, (x, y, z, s) in enumerate(L): P_(me_nuage(i % 5), (x, y, z), (0, 0, i * 1.7), (s * 1.5, s * 1.1, s))
@memo
def me_pave(i):
    g = R(i + 1300); n = 9 + i % 4; A = np.sort(np.linspace(0, 2 * math.pi, n, endpoint=False) + g.normal(0, .12, n)); r = g.uniform(.82, 1.06, n); V = []; F = []
    for k, z, q in ((0, -.3, 1.02), (1, -.03, 1.), (2, .012, .93)): V += [(math.cos(a) * u * q, math.sin(a) * u * q, z) for a, u in zip(A, r)]
    for k in range(2): F += [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for j in range(n)]
    F.append(tuple(2 * n + j for j in range(n))); return maille(f'pave{i}', V, F, pierre_(0), False)
def chaussee(h='jour', y0=-14, y1=260, porte_=(0, 900, -60, 4.6), nues=True):
    """route de pierre au-dessus des nuages, menant à la Grande Porte"""
    g = R(21); w = 2.6; y = y0; t = Tas(); t.box((0, (y0 + y1) / 2, -.55), (2 * w + .5, y1 - y0, 1.), pierre_(1)); o = P_(t.fin('tablier', .02), ombre=True)
    while y < y1:
        s = .36 * (1 + max(0, y - 20) * .012); n = max(2, int(2 * w / (s * 1.75)))
        for k in range(n): P_(me_pave(int(g.integers(8))), (-w + 2 * w * (k + .5 + g.normal(0, .06)) / n, y + g.normal(0, s * .10), g.normal(-.0, .006)), (0, 0, g.uniform(0, 6)), (s * 1.02 * (w / n / (s * .875)), s * .98, 1.), ombre=y < 14)
        y += s * 1.70
    for k in range(int((y1 - y0) / 1.25)):
        y = y0 + 1.25 * k
        for sd in (-1, 1):
            t = Tas() if k == 0 and sd == -1 else None
            P_(me_bloc(int(g.integers(5))), (sd * (w + .28), y, .20), (g.normal(0, .015), 0, g.normal(0, .03)), (1, 1, g.uniform(.9, 1.1)))
            if g.random() < .55: P_(me_herbe(int(g.integers(4))), (sd * (w - .05 - g.uniform(0, .3)), y + g.uniform(0, 1), -.01), (0, 0, g.uniform(0, 6)), g.uniform(.5, 1.0))
    # arches sous la route
    for k in range(int((y1 - 10) / 26)): P_(me_arche(), (0, 6 + 26 * k, -1.))
    if porte_: x, yy, z, s = porte_; grande_porte((x, yy, z), s, h == 'nuit')
    if nues: mer(230, -13, 8, 1500, lambda x, y, s: abs(x) < s * 2.2 + 3 and y < 330 and False, 6., 5); cumulus([(-150, 520, 10, 48), (190, 600, 24, 60), (-330, 900, 60, 95), (400, 1000, 70, 110), (90, 760, -30, 46), (-60, 700, -34, 40), (30, 640, -36, 38), (-560, 1300, 100, 130), (620, 1350, 60, 120)])
    return eclairer(h)
@memo
def me_bloc(i): g = R(i + 1400); t = Tas(); t.box((0, 0, 0), (.50, 1.18, .56 * g.uniform(.9, 1.05)), pierre_(0)); t.box((0, 0, .34), (.60, 1.24, .12), pierre_(2)); return t.fin(f'bloc{i}', .035)
@memo
def me_arche():
    t = Tas(); m = pierre_(0); n = 18
    for k in range(n): a = math.pi * (k + .5) / n; t.box((0, 11 * math.cos(a), -11.5 + 11 * math.sin(a)), (5.6, 1.98, 1.4), m, (math.pi / 2 - a if False else a - math.pi / 2, 0, 0))
    for y in (-11.98, 11.98): t.box((0, y, -30), (5.4, 2.04, 60), m)
    for y in np.arange(-10.5, 11, 1.): z = -11.5 + math.sqrt(max(0, 121.5 - min(121, y * y))) + .4; t.box((0, y, z / 2), (5.2, 1.0, -z), m) if z < -.2 else None
    return t.fin('arche', .05)
def cite(h='jour'):
    """la ville du héros, aux tours blanches, et la route où l'on emporte les portes"""
    g = R(31); n = 150; q = np.linspace(-1, 1, n); q = np.sign(q) * np.abs(q) ** 1.5; X, Y = np.meshgrid(q * 170, q * 170 + 70); route = lambda y: 3.5 * math.sin(y * .045) * min(1, max(0, (60 - y) / 40)); Z = np.array([1.6 * mn.noise(Vector((x * .03, y * .03, 0))) * min(1, max(0, abs(x - route(y)) - 3) / 12) for x, y in zip(X.ravel(), Y.ravel())]); V = np.stack([X.ravel(), Y.ravel(), Z], 1); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    P_(maille('pre', V, F, materiau('pre', (.10, .16, .035), (.24, .28, .07), .35, .95, .4, .05, 10)), ombre=True); V, F = [], []; ys = np.linspace(-60, 62, 90)
    for i, y in enumerate(ys):
        for x in (-2.0, -.8, .8, 2.0): V.append((route(y) + x * (1 + .08 * math.sin(y * 1.7)), y, .035 + .02 * (abs(x) < 1)))
    F = [(i * 4 + k, i * 4 + k + 1, (i + 1) * 4 + k + 1, (i + 1) * 4 + k) for i in range(len(ys) - 1) for k in range(3)]; P_(maille('chemin', V, F, materiau('chemin', (.30, .21, .12), (.52, .40, .26), 1.6, .95, .5, .03, 10)), ombre=True)
    for _ in range(2600): y = -45 + 95 * g.uniform(0, 1) ** 1.3; x = route(y) + g.choice((-1, 1)) * (2.0 + 40 * g.uniform(0, 1) ** 1.8); P_(me_herbe(int(g.integers(4))), (x, y, 0), (0, 0, g.uniform(0, 6)), g.uniform(.6, 1.3))
    @memo
    def me_fleur(i): t = Tas(); c = lueur(f'fl{i}', [(.85, .16, .06), (.92, .72, .14), (.86, .84, .78)][i], .15); r = R(i); [t.rev((r.normal(0, .3), r.normal(0, .3), r.uniform(.15, .32)), [(0, .001), (.02, .035), (.035, .03)], c, 'Z', 6) for _ in range(9)]; return t.fin(f'fleur{i}', 0)
    for _ in range(420): y = g.uniform(-40, 45); x = route(y) + g.choice((-1, 1)) * (2.4 + 22 * g.uniform(0, 1) ** 1.7); P_(me_fleur(int(g.integers(3))), (x, y, 0), (0, 0, g.uniform(0, 6)))
    m, m2, ar = pierre_(2), pierre_(0), materiau('ardoise', (.10, .14, .20), (.20, .26, .34), 8, .6, .4, .01, 6)
    def tr(x, y, r, h_, toit=True, z=0):
        t = Tas(); t.rev((x, y, z), [(0, r * 1.15), (1.2, r * 1.05), (1.6, r), (h_, r), (h_ + .3, r * 1.18), (h_ + 1.3, r * 1.18), (h_ + 1.3, r * 1.0)], m, 'Z', 28); [t.box((x + r * 1.12 * math.cos(a), y + r * 1.12 * math.sin(a), z + h_ + 1.7), (.6, .6, .9), m, (0, 0, a)) for a in np.linspace(0, 6.283, 11)[:-1]]
        if toit: t.rev((x, y, z + h_ + 1.3), [(0, r * 1.02), (r * 1.2, r * .55), (r * 2.9, .02)], ar, 'Z', 28); t.cyl((x, y, z + h_ + r * 2.8), (x, y, z + h_ + r * 2.8 + 3), .06, fer(), 6)
        for k in range(3): t.box((x, y - r, z + h_ * (.35 + .22 * k)), (.35, .3, 1.1), mat('meurt', (.02, .02, .025), .9))
        P_(t.fin('tour', .03))
    Y0 = 62; t = Tas(); 
    for x0, x1 in ((-95, -4.6), (4.6, 95)):
        t.box(((x0 + x1) / 2, Y0, 4.5), (x1 - x0, 2.4, 9), m); [t.box((x, Y0 - 1., 9.6), (1.1, .5, 1.3), m) for x in np.arange(x0 + .6, x1, 1.9)]
    t.box((0, Y0, 11), (10, 3.6, 7), m); t.box((-3.7, Y0, 4), (2.4, 3.6, 8.5), m); t.box((3.7, Y0, 4), (2.4, 3.6, 8.5), m); [t.box((x, Y0 - 1.7, 15), (1, .5, 1.2), m) for x in np.arange(-4.5, 5, 1.8)]
    for k in range(9): a = math.pi * (k + .5) / 9; t.box((-2.7 * math.cos(a), Y0 - 1.85, 5.2 + 2.7 * math.sin(a)), (.75, .3, 1.05), m2, (0, a, 0))
    P_(t.fin('rempart', .05)); [tr(x, Y0, r, h_) for x, r, h_ in ((-7.2, 3., 17), (7.2, 3., 17), (-34, 2.6, 12), (36, 2.6, 12), (-68, 3, 13), (70, 3, 13))]; [tr(x, Y0 + y, r, h_, True, 4) for x, y, r, h_ in ((-14, 62, 5, 34), (16, 70, 4.4, 40), (2, 88, 6.5, 48), (-32, 80, 3.6, 26), (38, 60, 3.6, 24))]; P_(Tas().box((0, Y0 + 82, 16), (46, 22, 32), m).fin('donjon', .1))
    @memo
    def me_logis(i):
        r = R(i + 60); t = Tas(); w, d, hh = r.uniform(4, 7), r.uniform(4, 6), r.uniform(4, 8); t.box((0, 0, hh / 2), (w, d, hh), pierre_(2) if i % 2 else pierre_(0)); a = math.atan2(3, w / 2); [t.box((s * w / 4, 0, hh + 1.4), (math.hypot(3, w / 2) + .5, d + .8, .25), ar if i % 3 else materiau('tuile', (.26, .10, .05), (.44, .19, .10), 6, .8, .4, .02), (0, s * a, 0)) for s in (-1, 1)]; t.box((0, 0, hh + 1), (w * .5, d, 2), pierre_(2)); t.box((0, -d / 2 - .02, 1.3), (1.4, .1, 2.6), mat('meurt', (.02, .02, .025), .9)); [t.box((x * w, -d / 2 - .02, hh * .7), (.8, .1, 1.1), mat('meurt', (.02, .02, .025), .9)) for x in (-.3, .3)]; return t.fin(f'logis{i}', .03)
    for _ in range(420): x, y = g.uniform(-110, 110), Y0 + 6 + 130 * g.uniform(0, 1); P_(me_logis(int(g.integers(9))), (x, y, (y - Y0) * .09), (0, 0, g.normal(0, .25)), g.uniform(.8, 1.2))
    cumulus([(-190, 480, 90, 42), (150, 520, 130, 56), (20, 600, 150, 40), (330, 560, 70, 50)]); return eclairer(h)
@memo
def me_ble(i):
    g = R(i + 1500); V, F = [], []
    for k in range(34):
        a = g.uniform(0, 6.28); p = np.array([g.normal(0, .11), g.normal(0, .11), 0]); h = g.uniform(.65, 1.05); d = np.array([math.cos(a) * .16, math.sin(a) * .16, 1]); feuille(V, F, p, d, [-d[1], d[0], .1], h, .012, .10, 5, .2, .1); q = p + d / np.linalg.norm(d) * h * .97
        feuille(V, F, q, d + [math.cos(a) * .5, math.sin(a) * .5, 0], [-d[1], d[0], .1], .15, .034, .8, 4, .5, .6); feuille(V, F, q, d + [math.cos(a) * .5, math.sin(a) * .5, 0], [d[0], d[1], .1], .15, .034, .8, 4, .5, .6)
    return maille(f'ble{i}', V, F, materiau('ble', (.42, .24, .055), (.80, .54, .17), 3, .7, .1, .002, 3, .3, .25))
def champ(h='jour', vide=None, large=1.0, dense=1., enfant=False):
    """le champ des portes : blé doré, sentier, portes de ceux qui sont partis"""
    g = R(41); n = 120; q = np.linspace(-1, 1, n); q = np.sign(q) * np.abs(q) ** 1.8 * 260; sent = lambda y: .9 * math.sin(y * .11) + .4 * math.sin(y * .31); X, Y = np.meshgrid(q, q + 60); hz = lambda x, y: .9 * mn.noise(Vector((x * .02, y * .02, 3))) * min(1, max(0, y) / 30) + .0006 * max(0, y) ** 1.6; V = [(x, y, hz(x, y)) for x, y in zip(X.ravel(), Y.ravel())]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]; P_(maille('terre_', V, F, materiau('champ', (.20, .15, .045), (.38, .28, .09), 1.4, .95, .5, .03, 10)), ombre=True)
    V = []; ys = np.linspace(-14, 90, 120)
    for y in ys:
        for x in (-.75, -.3, .3, .75): V.append((sent(y) + x * large * (1 + .15 * math.sin(y * 2.3)), y, hz(sent(y), y) + .012 + .012 * (abs(x) < .5)))
    P_(maille('sente', V, [(i * 4 + k, i * 4 + k + 1, (i + 1) * 4 + k + 1, (i + 1) * 4 + k) for i in range(len(ys) - 1) for k in range(3)], materiau('sente', (.30, .23, .12), (.50, .41, .25), 4, .95, .5, .02, 10)), ombre=True); Do = []
    for k in range(260):
        y = -6 + 150 * g.uniform(0, 1) ** 1.2; c = g.choice((-1, 1)); x = sent(y) + c * (1.75 * large + 55 * g.uniform(0, 1) ** 1.6 * (.25 + y / 90)); 
        if y < -2.0 and abs(x) < 6 or any(math.hypot(x - a, (y - b)) < 1.5 for a, b in Do) or (vide and vide(x, y)): continue
        Do.append((x, y)); s = g.uniform(.72, 1.1); P_(me_porte(int(g.integers(PORTES))), (x, y, hz(x, y) - .03), (g.normal(0, .03), g.normal(0, .035), g.normal(0, .25) + c * -.25), s)
    for _ in range(int(9500 * dense)):
        y = -7 + 120 * g.uniform(0, 1) ** 1.7; x = sent(y) + g.choice((-1, 1)) * (.95 * large + (6 + y * .8) * g.uniform(0, 1) ** 1.2)
        if (vide and vide(x, y)): continue
        P_(me_ble(int(g.integers(6))), (x, y, hz(x, y) - .02), (g.normal(0, .06), g.normal(0, .06), g.uniform(0, 6)), g.uniform(.75, 1.15) * (1 + max(0, y - 40) * .012))
    for _ in range(500): y = g.uniform(-7, 20); P_(me_herbe(int(g.integers(4))), (sent(y) + g.choice((-1, 1)) * g.uniform(.6, 1.1) * large, y, hz(sent(y), y)), (0, 0, g.uniform(0, 6)), g.uniform(.4, .9))
    grande_porte((30, 900, -10), 4.4); cumulus([(-190, 700, 70, 60), (220, 760, 90, 66), (-30, 980, 30, 70), (420, 900, 130, 80), (-460, 900, 120, 90), (120, 860, 20, 46)]); return eclairer(h)
def pont(h='rose'):
    """passerelle de corde entre deux falaises de nuages"""
    g = R(51); fal = materiau('falaise', (.16, .085, .07), (.36, .20, .15), .5, .95, 1., .3, 10); x0, x1 = -10., 26.
    for x, s in ((x0 - 11, 1), (x1 + 12, 1)):
        for k in range(16): o = P_(me_pierre(k % 6), (x + g.normal(0, 2.5), g.normal(0, 3), -7. - 6 * k * .6 + (2.2 if k == 0 else 0)), (g.uniform(0, 1), g.uniform(0, 1), g.uniform(0, 6)), (g.uniform(8, 11), g.uniform(6, 9), g.uniform(6, 8)))
    zf = lambda x: -1.6 * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
    t = Tas(); [t.box((x, 0, zf(x) - .03), (.30, 1.25, .05), planche(), (g.normal(0, .04), g.normal(0, .03), g.normal(0, .03))) for x in np.arange(x0, x1, .40)]; P_(t.fin('lattes', .005), ombre=True); X = np.linspace(x0 - .5, x1 + .5, 50)
    for y in (-.62, .62):
        corde([[x, y, zf(x) + 1.05] for x in X], .030); corde([[x, y, zf(x) - .04] for x in X], .026); [corde([[x, y, zf(x)], [x, y, zf(x) + 1.05]], .012) for x in np.arange(x0, x1, .8)]
    t = Tas(); [t.cyl((x, y, -1), (x, y, 1.7), .10, bois(0), 10) for x in (x0 - .4, x1 + .4) for y in (-.62, .62)]; P_(t.fin('pieux', .01)); t = Tas(); t.box((x0 - 5, 0, -.35), (9.6, 5, .6), fal); P_(t.fin('palier', .1), ombre=True)
    mer(200, -26, 8, 900, lambda x, y, s: False, 9., 6, 10); cumulus([(-60, 130, 8, 26), (50, 170, 14, 34), (0, 260, 36, 50), (110, 300, 60, 60), (-130, 320, 60, 66), (-20, 90, -14, 16), (30, 80, -18, 16)]); return eclairer(h)
def camp(h='nuit', feu=1.):
    """bivouac devant la Grande Porte, au clair de lune ; feu à (0,-.2), petite porte noire (accessoire) à part"""
    g = R(61); n = 110; q = np.linspace(-1, 1, n); q = np.sign(q) * np.abs(q) ** 1.6 * 34; X, Y = np.meshgrid(q, q + 8); bord = lambda x, y: float(lisse(13, 26, math.hypot(x, y - 3))); V = [(x, y, .10 * mn.noise(Vector((x * .5, y * .5, 1))) * min(1, math.hypot(x, y) / 4) - 9 * bord(x, y)) for x, y in zip(X.ravel(), Y.ravel())]; P_(maille('sable', V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], materiau('sable', (.20, .185, .165), (.40, .37, .33), 5, .95, .6, .02, 10)), ombre=True)
    for k in range(11): a = 2 * math.pi * k / 11; P_(me_pierre(k % 6), (.36 * math.cos(a), -.2 + .36 * math.sin(a), .03), (0, 0, a), .095, ombre=True)
    t = Tas(); [t.cyl((.24 * math.cos(a), -.2 + .24 * math.sin(a), .03), (-.05 * math.cos(a), -.2 - .05 * math.sin(a), .22), .035, bois(1), 9) for a in (.3, 1.4, 2.6, 3.8, 5.1)]; P_(t.fin('buches', .004))
    for _ in range(60): a, r = g.uniform(0, 6.28), g.uniform(3, 14); P_(me_pierre(int(g.integers(6))), (r * math.cos(a), 3 + r * math.sin(a), 0), (0, 0, a), g.uniform(.05, .28))
    for _ in range(120): a, r = g.uniform(0, 6.28), g.uniform(2.2, 12); P_(me_herbe(int(g.integers(4))), (r * math.cos(a), 2 + r * math.sin(a), 0), (0, 0, a), g.uniform(.4, .8))
    V, F = tube([[-4.6, 3.6, 0], [-4.4, 3.5, .8], [-4.7, 3.6, 1.6], [-4.3, 3.5, 2.3]], lambda t, a: .12 * (1 - .6 * t), 12, .4); P_(maille('arbre', V, F, ecorce())); [P_(me_touffe(k % 3), (-4.4 + g.normal(0, .55), 3.5 + g.normal(0, .5), 2.3 + g.normal(0, .3)), (0, 0, k), .55) for k in range(7)]
    mer(150, -9, 8, 900, lambda x, y, s: math.hypot(x, y - 3) < 20 + s * 1.5, 6., 7, 14); grande_porte((60, 1000, -70), 4.6, True); lune((95, 1700, 300), 330); etoiles(); return eclairer(h)
def colline(h='nuit'):
    """crête et pleine lune : silhouette de l'Huissier"""
    n = 90; q = np.linspace(-60, 60, n); X, Y = np.meshgrid(q, q); V = [(x, y, -.02 * y * y * (abs(y) > 0) + .11 * x + .25 * mn.noise(Vector((x * .2, y * .2, 0))) - .11 * 0) for x, y in zip(X.ravel(), Y.ravel())]; P_(maille('crete', V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], materiau('crete', (.015, .022, .05), (.03, .045, .09), 2, .95, .4, .03, 8)), ombre=True); g = R(3)
    for _ in range(900): x = g.uniform(-9, 9); y = g.uniform(-3, 1); P_(me_herbe(int(g.integers(4))), (x, y, -.02 * y * y + .11 * x + .25 * mn.noise(Vector((x * .2, y * .2, 0)))), (0, 0, g.uniform(0, 6)), g.uniform(.4, .9))
    lune((14, 700, 88), 105, 1.5); etoiles(500, 1500); return eclairer(h)
def serrure(h='nuit'):
    """gros plan du mécanisme : la serrure à sept verrous"""
    t = Tas(); g = R(71); f = materiau('ferforge', (.025, .025, .030), (.085, .08, .08), 6, .5, .5, .01, 8); b = f.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .8; m = mat('noirporte2', (.016, .014, .018), .4)
    [t.box((x, .22, 0), (.58, .2, 6), m) for x in np.arange(-3.2, 3.3, .6)]; t.box((0, .06, 0), (2.7, .14, 2.9), f); t.box((0, .0, 0), (2.4, .06, 2.6), f); [t.rev((x, .0, z), [(0, .07), (-.04, .06), (-.055, .001)], or_(), n=14) for x in (-1.24, -.6, 0, .6, 1.24) for z in (-1.36, 1.36)]; P_(t.fin('platine', .012)); s = eclairer(h)
    for q, e, z, c in (((-2.2, -2.6, 1.6), 95, .6, (1, .62, .26)), ((2.4, -2.2, 1.0), 40, .8, (.45, .62, 1)), ((0, -1.4, -2.0), 22, .5, (1, .55, .2))): l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e, z, c; o = bpy.data.objects.new('l', l); o.location = q; o.rotation_euler = (Vector((0, 0, 0)) - Vector(q)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    return s
def quai(h='jour'):
    """le pied de la porte : quai de bois, grue, nacelles, ville au-dessus"""
    g = R(81); t = Tas(); [t.box((x, -3, -.04), (.30, 22 + g.normal(0, .3), .08), planche() if g.random() < .7 else bois(0)) for x in np.arange(-12, 12, .315)]; P_(t.fin('pontlevis', .006), ombre=True); mur_bleu(-34, 34, -14, 90, 8.4, .5, larg=1.3); quartier(-26, 26, 4.6, 78, 24, 8.4, [(0, 4, 5.5, 3.4)], 3); cloute([(x, z) for x in np.arange(-30, 31, 6.) for z in np.arange(3, 60, 9.)], 8.35, .34)
    for x, y, r in ((-4.6, 3.2, .3), (-5.3, 4., 1), (-4.4, 4.3, 0), (5.8, 4.6, .4), (6.4, 3.8, .9), (-7.5, 1, .2), (7.6, .5, .5)): P_(me_caisse(), (x, y, 0), (0, 0, r), 1.2)
    for x, y in ((-3.5, 4.4), (5.0, 5.2), (-6.4, 3.0), (7.4, 2.8), (-8.4, 3)): P_(me_tonneau(), (x, y, 0))
    t = Tas(); [t.cyl((x, 5.6, 0), (x, 5.6, 6.2), .11, bois(0), 10) for x in (-2.3, 2.3)]; t.cyl((-3.4, 5.4, 6.1), (3.4, 5.4, 6.1), .11, bois(0), 10); t.box((0, 5.25, 4.75), (2.3, .08, .95), planche()); [t.cyl((x, 5.3, 5.2), (x, 5.35, 6.1), .02, fer(), 6) for x in (-.9, .9)]; P_(t.fin('portique', .01))
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'enseigne.png'); os.makedirs(os.path.dirname(p), exist_ok=True); from PIL import Image, ImageDraw, ImageFont; im = Image.new('RGB', (900, 360), (214, 190, 140)); d = ImageDraw.Draw(im); d.rectangle((12, 12, 888, 348), outline=(120, 40, 24), width=12); d.text((450, 150), 'MONTÉE', font=ImageFont.truetype(os.path.join(os.path.dirname(p), '..', '..', 'raisins', 'polices', 'LilitaOne.ttf'), 190), fill=(120, 40, 24), anchor='mm'); d.text((450, 290), '— vers la poignée —', font=ImageFont.truetype(os.path.join(os.path.dirname(p), '..', '..', 'raisins', 'polices', 'LilitaOne.ttf'), 64), fill=(40, 60, 70), anchor='mm'); im.save(p)
    m = bpy.data.materials.new('enseigne'); m.use_nodes = True; tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(p, check_existing=True); m.node_tree.links.new(tx.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); me = maille('ens', [(-1.1, 0, -.42), (1.1, 0, -.42), (1.1, 0, .42), (-1.1, 0, .42)], [(0, 1, 2, 3)], m); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; P_(me, (0, 5.19, 4.75))
    mer(70, -20, 8, 500, lambda x, y, s: y > -10 - s, 8., 8, -160); return eclairer(h)
def facade(h='jour', K=None, vide=((0, 0, 6, 3.4),), z0=-60, z1=70, n=26, bas=True):
    """à flanc de porte, échelle réelle ; paroi en y=0"""
    mur_bleu(-40, 40, z0 - 20, z1 + 20, 0., .5, larg=1.3, seed=2); quartier(-34, 34, z0, z1, n, 0., vide, 6); cloute([(x, z) for x in np.arange(-39, 40, 6.) for z in np.arange(z0, z1, 9.)], -.02, .34)
    if bas: mer(90, z0 - 26, 8, 700, lambda x, y, s: False, 14., 9, -300)
    return eclairer(h)
def bouton_or(x, y, z, r=3.):
    """la poignée : rosace à pétales et boule d'or"""
    o = or_(); t = Tas(); t.rev((x, y, z), [(.0, r * 1.62), (-.25, r * 1.60), (-.42, r * 1.45), (-.42, r * 1.3), (-.25, r * 1.22), (-.25, r * .62), (-.6, r * .50), (-1.6, r * .42), (-2.0, r * .55)], o, n=72); me = t.fin('rosace', 0, True); P_(me); t = Tas()
    for k in range(16): a = 2 * math.pi * (k + .5) / 16; t.box((x + r * .93 * math.cos(a), y - .30, z + r * .93 * math.sin(a)), (r * .50, .22, r * .16), o, (0, -a, 0))
    P_(t.fin('petales', .09)); t = Tas(); t.rev((x, y - 2.0 - r * .9, z), [(r * math.cos(a) * .95, r * math.sin(a) + .001) for a in np.linspace(0, math.pi, 40)], o, n=72); P_(t.fin('boule', 0, True))
def perchoir(h='soir', poignee=(6.5, 7.6), dessus=True, seed=4, banc=True):
    """la plateforme de Barreau, juste sous la poignée d'or ; plancher z=0, paroi y=1.3"""
    g = R(91); mur_bleu(-26, 26, -30, 30, 1.3, 1., larg=.55, seed=seed); cloute([(-4.4, 2.6), (-1.6, 3.4), (1.5, 2.8), (4.2, 3.6), (-5.6, 4.6), (2.9, 5.0), (-3.2, 5.2), (.2, 4.6)], 1.28, .15); t = Tas(); [t.box((x, -.2, -.035), (.27, 3.0 + g.normal(0, .06), .07), planche() if g.random() < .75 else bois(0)) for x in np.arange(-5.2, 5.2, .285)]; t.box((0, -1.55, -.16), (10.4, .14, .18), bois(0)); P_(t.fin('perchoir', .006), ombre=True)
    t = Tas(); t.box((0, .62, .44), (3.9, .42, .06), planche()); [t.box((x, .62, .21), (.09, .36, .42), bois(0)) for x in (-1.7, 0, 1.7)]; P_(t.fin('banc', .008), ombre=True) if banc else None
    P_(me_echelle(6.), (3.3, 1.02, 0), (-.03, 0, 0), (1.1, 1.1, 1.05)); [P_(me_caisse(), p, (0, 0, r), s) for p, r, s in (((-3.1, .75, 0), .2, 1.), ((-3.75, .8, 0), .7, .9), ((-3.2, .8, .62), .5, .7), ((4.5, .7, 0), .1, 1.1))]; P_(me_tonneau(), (2.55, .85, 0), ech=.85)
    t = Tas(); t.cyl((-1.55, 1.2, 2.25), (-1.55, .45, 2.35), .016, fer(), 8); t.cyl((-1.55, .5, 2.34), (-1.55, .5, 2.12), .006, fer(), 6); P_(t.fin('potence', 0)); P_(me_lanterne(), (-1.55, .5, 1.80), ech=1.15); l = bpy.data.lights.new('lampe', 'POINT'); l.energy = 26; l.color = (1, .60, .26); l.shadow_soft_size = .06; o = bpy.data.objects.new('lampe', l); o.location = (-1.55, .38, 1.92); bpy.context.scene.collection.objects.link(o)
    for k in range(3): corde([[1.1 + .12 * k + .34 * math.cos(a), 1.16, 1.95 + .42 * math.sin(a) - .05 * k] for a in np.linspace(0, 6.283, 30)], .016)
    trou = Tas().rev((2.05, 1.30, 3.55), [(-.02, .115), (-.03, .11), (-.03, .07)], fer(), n=20).rev((2.05, 1.31, 3.55), [(-.028, .07), (-.027, .001)], mat('trou', (.005, .005, .008), .9), n=20).fin('trou', 0); P_(trou)
    if dessus: bouton_or(poignee[0], 1.2, poignee[1], 2.6)
    quartier(-24, 24, -28, -4, 20, 1.3, (), 9); cumulus([(-60, 30, 8, 18), (-90, 80, 0, 26)]); mer(60, -60, 8, 500, lambda x, y, s: False, 14., 9, -260); return eclairer(h)
def porte_ronde():
    """la porte de Barreau : ronde comme un fond de tonneau, dans son cadre d'échelle"""
    t = Tas(); m = bois(0); q = 9; r = .62
    for k in range(q): x = -r + 2 * r * (k + .5) / q; h = 2 * math.sqrt(max(.02, r * r - x * x)); t.box((x, 0, r), (2 * r / q * .97, .06, h), m)
    t.rev((0, 0, r), [(.05, r * 1.02), (.05, r * 1.16), (-.07, r * 1.16), (-.07, r * 1.02), (.0, r * 1.0)], bois(1), n=48); [t.rev((r * 1.09 * math.cos(a), -.07, r + r * 1.09 * math.sin(a)), [(0, .028), (-.02, .02), (-.026, .001)], or_(), n=10) for a in np.linspace(0, 6.283, 13)[:-1]]; t.rev((0, -.03, r * .5), [(0, .05), (-.02, .045), (-.05, .02), (-.07, .04), (-.10, .038), (-.115, .001)], or_(), n=18); o = bpy.data.objects.new('ronde', t.fin('ronde', .006)); bpy.context.scene.collection.objects.link(o); return o
def entaille(k, o):
    """un trait rouge gravé et brûlant"""
    m = mat(f'braise{k}', (1, .06, .01), .5, e=1.7, ec=(1, .035, .005)); V, F = tube([[(-.13 + .17 * k) + .018 * math.sin(4 * u + k), -.036, .92 - .56 * u] for u in np.linspace(0, 1, 16)], lambda t, a: .013 * math.sin(math.pi * min(1, .06 + t * .92)) + .001, 8); e = bpy.data.objects.new(f'trait{k}', maille(f'trait{k}', V, F, m)); bpy.context.scene.collection.objects.link(e); e.parent = o; return e, m
def paroi_sol(h='couchant'):
    """la paroi vue comme un sol : l'Huissier y marche à la verticale. Sol z=0, soleil au fond"""
    g = R(101); T_ = [Tas(), Tas(), Tas()]
    for k in range(120):
        x = -40 + .68 * k; y = -12 - g.uniform(0, 5)
        while y < 170: L = g.uniform(6, 15); i = int(g.integers(3)); T_[i].box((x, y + L / 2, -.15 + g.uniform(-.012, .012)), (.67, L - .02, .3), bleu_sol(i)); y += L
    [P_(t.fin('planchers', .012), ombre=True) for t in T_]; t = Tas(); [t.rev((x + g.normal(0, .3), y, 0), [(0, .24), (.03, .22), (.10, .17), (.15, .07), (.16, .001)], materiau('clou', (.10, .05, .03), (.26, .14, .07), 9, .6, .3, .01, 6), 'Z', 18) for x in np.arange(-24, 25, 4.8) for y in np.arange(-6, 90, 7.)]; P_(t.fin('clousol', 0, True))
    e = bpy.data.objects.new('couchee', None); D.coll().objects.link(e); e.rotation_euler = (-math.pi / 2, 0, 0)       # la ville, couchée : son « haut » est vers +Y
    for x0, x1, s in ((-34, -6.0, 5), (6.0, 34, 8)): quartier(x0, x1, 4, 90, 17, 0., (), s, False, e)
    so = Tas(); so.rev((0, 0, 0), [(0, 13), (-.1, .001)], lueur('soleil_', (1, .74, .38), 14), n=48); o = P_(so.fin('disque', 0), (-26, 640, 62)); o.visible_diffuse = o.visible_glossy = False
    g = R(6); [P_(me_nuage(k % 5), (g.uniform(-420, 420), g.uniform(420, 620), g.uniform(-40, 190)), (g.uniform(0, 3), 0, g.uniform(0, 6)), g.uniform(18, 46)) for k in range(26)]; return eclairer(h)
def bleu_sol(i):
    m = bpy.data.materials.get(f'bleusol{i}')
    if m: return m
    m = bleu(i, .5).copy(); m.name = f'bleusol{i}'; [setattr(q.inputs['Scale'], 'default_value', Vector((q.inputs['Scale'].default_value[0], q.inputs['Scale'].default_value[2], q.inputs['Scale'].default_value[1]))) for q in m.node_tree.nodes if q.type == 'MAPPING']; return m
def vide(h='jour'):
    """plein ciel"""
    mer(60, -40, 8, 600, lambda x, y, s: False, 14., 11, 20); cumulus([(-40, 120, 10, 20), (45, 150, -6, 26), (0, 240, 40, 40)]); return eclairer(h)
def vers_or(h='soir'):
    """tout contre la boule d'or"""
    mur_bleu(-22, 22, -14, 18, 9., 1., larg=.55, seed=4); bouton_or(0, 8.9, 2.8, 2.6); return eclairer(h)
