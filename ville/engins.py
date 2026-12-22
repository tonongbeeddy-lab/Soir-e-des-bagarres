# Véhicules et armes (modèles originaux, sans marque) -> web/assets/engins.glb. Avant = -Y dans Blender = +Z dans le jeu.
import bpy, bmesh, math, os, sys
if os.environ.get("BLPY"): sys.path.insert(0, os.environ["BLPY"])
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
M = {}
def mat(n, col, r=.5, m=0., e=0., a=1.):
    if n in M: return M[n]
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    if e: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e
    if a < 1: b.inputs['Alpha'].default_value = a; x.blend_method = 'BLEND'
    M[n] = x; return x
def peinture(): return mat('peinture', (.8, .8, .8), .28, .35)
def verre(): return mat('verre', (.03, .04, .05), .05, .3)
def noir(): return mat('noir', (.02, .02, .022), .6)
def gomme(): return mat('gomme', (.012, .012, .012), .9)
def chrome(): return mat('chrome', (.65, .66, .68), .22, .95)
def phare(): return mat('phare', (1, .95, .8), .2, 0, 1.5)
def feu(): return mat('feu', (.8, .02, .02), .3, 0, .8)

def racine(n):
    o = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(o); return o
def ajoute(nom, bm, m, parent, lisse=True, sub=0, bev=0.):
    me = bpy.data.meshes.new(nom); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for x in (m if isinstance(m, list) else [m]): me.materials.append(x)
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    for p in me.polygons: p.use_smooth = lisse
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    return o
def boite(nom, sx, sy, sz, loc, m, parent, bev=.02, rx=0., rz=0.):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.rotate(bm, matrix=Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(rx, 3, 'X'), verts=bm.verts); bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return ajoute(nom, bm, m, parent, True, 0, bev)
def cyl(nom, r, l, loc, axe, m, parent, r2=None, n=24, bev=0.):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=l)
    q = Vector((0, 0, 1)).rotation_difference(Vector(axe)); bmesh.ops.rotate(bm, matrix=q.to_matrix(), verts=bm.verts); bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return ajoute(nom, bm, m, parent, True, 0, bev)
def loft(nom, st, m, parent, sub=1, fm=None):
    """st : liste de sections (anneaux de points)"""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in s] for s in st]; k = len(st[0])
    for i in range(len(R) - 1):
        for j in range(k):
            f = bm.faces.new((R[i][j], R[i][(j + 1) % k], R[i + 1][(j + 1) % k], R[i + 1][j]))
            if fm: f.material_index = fm(i, j)
    bm.faces.new(R[0]); bm.faces.new(R[-1])
    return ajoute(nom, bm, m, parent, True, sub)
def roue(nom, r, w, loc, parent, moto=False):
    p = racine(nom); p.parent = parent; p.location = loc
    bm = bmesh.new(); n, k = 28, 10
    V = []
    for i in range(n):
        a = 2 * math.pi * i / n; ring = []
        for j in range(k):
            b = 2 * math.pi * j / k; rr = r - w * .42 + math.cos(b) * w * .42; x = math.copysign(abs(math.sin(b)) ** .6, math.sin(b)) * w / 2
            ring.append(bm.verts.new((x, math.cos(a) * rr, math.sin(a) * rr)))
        V.append(ring)
    for i in range(n):
        for j in range(k): bm.faces.new((V[i][j], V[i][(j + 1) % k], V[(i + 1) % n][(j + 1) % k], V[(i + 1) % n][j]))
    ajoute(nom + '_pneu', bm, gomme(), p)
    ri = r - w * .8
    cyl(nom + '_moyeu', ri * .24, w * .9, (0, 0, 0), (1, 0, 0), chrome(), p, n=14)
    bm = bmesh.new()
    for i in range(5 if not moto else 12):
        t = bmesh.ops.create_cube(bm, size=1)['verts']; bmesh.ops.scale(bm, vec=(w * (.5 if not moto else .1), ri * (.2 if not moto else .04), ri), verts=t); bmesh.ops.translate(bm, vec=(0, 0, ri * .5), verts=t)
        bmesh.ops.rotate(bm, matrix=Matrix.Rotation(2 * math.pi * i / (5 if not moto else 12), 3, 'X'), verts=t)
    ajoute(nom + '_rayons', bm, chrome(), p, False)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=28, radius1=ri * 1.04, radius2=ri * 1.04, depth=w * .8); bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'), verts=bm.verts)
    ajoute(nom + '_jante', bm, chrome(), p)

def voiture(nom, police=False):
    R = racine(nom); L = 4.35
    # (y, demi-largeur, bas, haut capot/coffre)
    pr = [(-2.17, .70, .36, .60), (-2.10, .80, .27, .70), (-1.80, .88, .21, .80), (-1.35, .905, .20, .87), (-.85, .91, .20, .93), (-.2, .91, .20, .95), (.6, .91, .20, .96), (1.2, .91, .20, .97), (1.7, .885, .22, .96), (2.05, .82, .30, .90), (2.15, .74, .42, .82)]
    def sec(y, w, b, h):
        m = b + (h - b) * .55
        return [(-w * .80, y, b), (-w * .97, y, b + .08), (-w, y, m), (-w * .97, y, h - .06), (-w * .84, y, h), (0, y, h + .025), (w * .84, y, h), (w * .97, y, h - .06), (w, y, m), (w * .97, y, b + .08), (w * .80, y, b), (0, y, b)]
    loft(nom + '_caisse', [sec(*p) for p in pr], peinture(), R, 2)
    # habitacle : vitres sombres, montants et toit peints
    cab = [(-.98, .80, .90, .93), (-.45, .74, .92, 1.27), (-.15, .70, .92, 1.42), (.45, .69, .92, 1.46), (.95, .69, .92, 1.42), (1.35, .73, .92, 1.22), (1.80, .78, .92, .97)]
    def sc(y, w, b, h):
        t = max(h - .055, b + .01); wt = w - (h - b) * .20
        return [(-w * 1.04, y, b - .05), (-w * 1.04, y, b), (-wt, y, t), (-wt * .8, y, h), (0, y, h + .015), (wt * .8, y, h), (wt, y, t), (w * 1.04, y, b), (w * 1.04, y, b - .05)]
    loft(nom + '_cabine', [sc(*p) for p in cab], [verre(), peinture()], R, 1, lambda i, j: 1 if (j in (2, 3, 4, 5) and i in (2, 3)) or (j in (0, 7, 8)) else 0)
    for s in (-1, 1):
        boite(nom + '_bas', .05, 2.3, .1, (s * .89, 0, .23), noir(), R, .02)
        boite(nom + '_retro', .16, .1, .11, (s * .97, -.72, 1.0), peinture(), R, .035)
        boite(nom + '_poignee', .02, .15, .025, (s * .915, -.05, .80), chrome(), R, .008); boite(nom + '_poignee2', .02, .15, .025, (s * .915, .85, .80), chrome(), R, .008)
        for y in (-.62, .42, 1.15): boite(nom + '_joint', .006, .008, .55, (s * .912, y, .60), noir(), R, 0)
        boite(nom + '_phare', .34, .1, .11, (s * .58, -2.08, .66), phare(), R, .035, rz=s * .22)
        boite(nom + '_feu', .34, .08, .12, (s * .58, 2.09, .74), feu(), R, .03, rz=-s * .2)
        for y in (-1.36, 1.34):
            cyl(nom + '_passage', .385, .07, (s * .885, y, .36), (1, 0, 0), noir(), R, n=32)
    boite(nom + '_calandre', .78, .06, .15, (0, -2.155, .52), noir(), R, .025); boite(nom + '_barre', .7, .03, .02, (0, -2.19, .53), chrome(), R, .006)
    boite(nom + '_parechoc_av', 1.5, .14, .12, (0, -2.09, .32), noir(), R, .04); boite(nom + '_parechoc_ar', 1.5, .14, .14, (0, 2.08, .40), noir(), R, .04)
    boite(nom + '_plaque', .46, .02, .1, (0, 2.165, .55), mat('plaque', (.9, .9, .85), .5), R, .004); boite(nom + '_plaque2', .46, .02, .1, (0, -2.175, .38), mat('plaque', (.9, .9, .85)), R, .004)
    cyl(nom + '_pot', .035, .16, (.5, 2.14, .28), (0, 1, 0), chrome(), R, n=14)
    if police:
        boite(nom + '_rampe', 1.0, .22, .05, (0, .4, 1.51), noir(), R, .015)
        boite(nom + '_gyro_b', .42, .2, .11, (-.26, .4, 1.58), mat('gyro_b', (.05, .15, 1), .2, 0, 2), R, .03); boite(nom + '_gyro_r', .42, .2, .11, (.26, .4, 1.58), mat('gyro_r', (1, .05, .05), .2, 0, 2), R, .03)
        for s in (-1, 1): boite(nom + '_bande', .012, 2.6, .16, (s * .917, .1, .66), mat('bande', (.03, .10, .42), .35), R, .004)
    for i, (x, y) in enumerate(((-.80, -1.36), (.80, -1.36), (-.80, 1.34), (.80, 1.34))): roue(f'{nom}_roue{i}', .335, .21, (x * .985, y, .335), R)

def moto():
    R = racine('moto')
    roue('moto_roue0', .30, .11, (0, -.64, .30), R, True); roue('moto_roue1', .30, .13, (0, .62, .30), R, True)
    for s in (-1, 1):
        cyl('moto_fourche', .022, .74, (s * .085, -.50, .62), (0, .42, 1), chrome(), R, n=12); cyl('moto_guidon', .015, .30, (s * .19, -.30, 1.02), (1, s * .25, .08), chrome(), R, n=10)
        cyl('moto_poignee', .021, .13, (s * .35, -.255, 1.03), (1, s * .25, .08), noir(), R, n=10); cyl('moto_amort', .024, .38, (s * .10, .52, .52), (0, -.2, 1), chrome(), R, n=10)
        cyl('moto_bras', .02, .5, (s * .08, .40, .32), (0, 1, .02), noir(), R, n=8); cyl('moto_repose', .015, .16, (s * .19, .05, .33), (1, 0, 0), noir(), R, n=8)
        cyl('moto_retro_t', .006, .2, (s * .26, -.29, 1.12), (s * .3, 0, 1), chrome(), R, n=6); boite('moto_retro', .1, .02, .065, (s * .29, -.29, 1.23), noir(), R, .015)
    def sec(y, w, b, h): return [(math.cos(a) * w * (1.0), y, (b + h) / 2 + math.sin(a) * (h - b) / 2) for a in [2 * math.pi * k / 10 for k in range(10)]]
    loft('moto_reservoir', [sec(*p) for p in ((-.32, .05, .78, .88), (-.24, .13, .70, .96), (-.02, .14, .68, .95), (.14, .09, .70, .84))], peinture(), R, 1)
    loft('moto_selle', [sec(*p) for p in ((.08, .07, .74, .80), (.2, .13, .72, .82), (.55, .14, .74, .85), (.88, .11, .78, .88), (.95, .05, .81, .87))], noir(), R, 1)
    loft('moto_garde', [sec(*p) for p in ((.45, .05, .60, .66), (.70, .075, .62, .74), (.98, .06, .62, .72))], peinture(), R, 1)
    boite('moto_moteur', .24, .34, .32, (0, -.02, .45), mat('moteur', (.25, .25, .27), .45, .8), R, .05)
    for k in range(5): boite('moto_ailette', .27, .2, .012, (0, -.06, .50 + k * .028), chrome(), R, .003)
    cyl('moto_pot', .042, .62, (.16, .42, .33), (0, 1, .10), chrome(), R, n=14); cyl('moto_cadre', .022, .5, (0, -.22, .60), (0, -.55, 1), noir(), R, n=8)
    cyl('moto_phare', .085, .10, (0, -.46, .90), (0, 1, 0), phare(), R, n=18); boite('moto_feu', .12, .04, .06, (0, 1.0, .72), feu(), R, .015)
    boite('moto_aile', .12, .46, .02, (0, -.66, .625), peinture(), R, .008)

def avion():
    R = racine('avion')
    def sec(y, w, h, z, n=16): return [(math.cos(2 * math.pi * k / n) * w, y, z + math.sin(2 * math.pi * k / n) * h) for k in range(n)]
    f = [(-3.75, .22, .22, 1.32), (-3.6, .46, .42, 1.32), (-2.9, .58, .54, 1.35), (-2.0, .66, .64, 1.40), (-.9, .70, .72, 1.45), (.4, .68, .72, 1.47), (1.6, .50, .54, 1.52), (3.0, .28, .32, 1.62), (4.2, .10, .14, 1.72)]
    loft('avion_fuselage', [sec(*p) for p in f], peinture(), R, 2)
    loft('avion_verriere', [sec(*p) for p in ((-1.95, .52, .05, 1.92), (-1.35, .60, .42, 1.92), (-.6, .62, .50, 1.95), (.4, .60, .46, 1.95), (1.1, .42, .14, 1.98))], verre(), R, 2)
    def aile(nom, r0, r1, m, ep, sub=1):
        prof = [(0, 0), (.08, .5), (.3, .8), (.6, .6), (1, 0), (.6, -.3), (.3, -.45), (.08, -.35)]
        S = []
        for (x, y, z, c), t in ((r0, 1), (r1, .7)): S.append([(x, y + u * c, z + v * ep * t) for u, v in prof])
        loft(nom, S, m, R, 0)
    for s in (-1, 1):
        aile('avion_aile', (s * .3, -1.35, 2.42, 1.55), (s * 5.2, -1.15, 2.60, 1.15), peinture(), .13)
        aile('avion_bout', (s * 4.75, -1.17, 2.588, 1.19), (s * 5.24, -1.145, 2.606, 1.14), mat('rouge', (.7, .05, .04), .35), .137)
        aile('avion_empen', (s * .06, 3.35, 1.74, .95), (s * 1.7, 3.65, 1.78, .6), peinture(), .07)
        cyl('avion_hauban', .03, 2.35, (s * 1.45, -.72, 1.78), (s * 1.0, .02, .62), chrome(), R, n=10)
        cyl('avion_jambe', .035, .85, (s * .82, -.75, .66), (s * .62, 0, -.62), chrome(), R, n=10); roue('avion_roue' + ('0' if s < 0 else '1'), .25, .16, (s * 1.14, -.75, .25), R)
        boite('avion_filet', .012, 2.6, .07, (s * .70, -.7, 1.38), mat('ligne', (.08, .2, .5), .4), R, .004)
    prof = [(0, 0), (.1, .5), (.4, .6), (1, 0), (.4, -.6), (.1, -.5)]
    loft('avion_derive', [[(v * .09, 3.0 + u * 1.35, 1.75) for u, v in prof], [(v * .05, 3.95 + u * .62, 3.05) for u, v in prof]], mat('rouge', (.7, .05, .04), .35), R, 0)
    cyl('avion_jambe_av', .035, .7, (0, -3.0, .60), (0, 0, 1), chrome(), R, n=10); roue('avion_roue2', .22, .14, (0, -3.0, .22), R)
    h = racine('avion_helice'); h.parent = R; h.location = (0, -3.86, 1.32)
    cyl('avion_cone', .15, .3, (0, -.02, 0), (0, -1, 0), chrome(), h, .03, 18)
    for a in (0, 1): boite('avion_pale', .13, .03, .95, (0, 0, .5 if a else -.5), noir(), h, .012, rz=.35 if a else -.35)
    for s in (-1, 1): cyl('avion_feu', .05, .08, (s * 5.25, -.6, 2.60), (s, 0, 0), mat('feu_v' if s > 0 else 'feu_r', (.05, 1, .2) if s > 0 else (1, .05, .05), .3, 0, 2), R, n=10)

def armes():
    ac = mat('acier', (.055, .058, .065), .35, .85); gr = mat('crosse', (.03, .03, .03), .8); bois = mat('bois', (.22, .10, .04), .5)
    R = racine('pistolet')
    boite('p_culasse', .026, .185, .032, (0, -.07, .045), ac, R, .005); boite('p_corps', .024, .15, .022, (0, -.055, .018), gr, R, .004)
    boite('p_crosse', .026, .048, .105, (0, .012, -.035), gr, R, .008, rx=-.22); cyl('p_canon', .007, .02, (0, -.17, .045), (0, 1, 0), noir(), R, n=12)
    boite('p_pontet', .008, .045, .004, (0, -.035, -.018), ac, R, .001); boite('p_mire', .004, .008, .008, (0, -.155, .064), ac, R, .001)
    R = racine('mitraillette')
    boite('m_corps', .036, .30, .055, (0, -.10, .035), ac, R, .007); cyl('m_canon', .010, .13, (0, -.31, .04), (0, 1, 0), ac, R, n=14); boite('m_garde', .038, .11, .045, (0, -.20, .022), gr, R, .008)
    boite('m_crosse', .028, .05, .10, (0, .012, -.04), gr, R, .008, rx=-.25); boite('m_chargeur', .022, .035, .17, (0, -.12, -.075), ac, R, .004, rx=.1)
    boite('m_epaule1', .012, .18, .012, (0, .13, .045), ac, R, .002); boite('m_epaule2', .025, .015, .09, (0, .22, .02), gr, R, .005); boite('m_rail', .018, .2, .01, (0, -.09, .068), noir(), R, .001)
    R = racine('fusil')
    cyl('f_canon', .012, .55, (0, -.40, .05), (0, 1, 0), ac, R, n=16); cyl('f_tube', .011, .45, (0, -.35, .024), (0, 1, 0), ac, R, n=14); boite('f_pompe', .038, .15, .036, (0, -.36, .024), bois, R, .010)
    boite('f_corps', .036, .22, .06, (0, -.03, .035), ac, R, .008); boite('f_crosse', .034, .30, .07, (0, .22, -.005), bois, R, .014, rx=-.18)

voiture('voiture'); voiture('police', True); moto(); avion(); armes()
# un seul maillage par matériau et par pièce mobile : moins d'appels de dessin
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for P in [o for o in bpy.data.objects if o.type == 'EMPTY']:
    par = {}
    for o in [o for o in P.children if o.type == 'MESH']:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_local)
        par.setdefault(tuple(m.name for m in me.materials), []).append((o, me))
    for k, l in par.items():
        for o, me in l:
            n = o.name; bpy.data.objects.remove(o); q = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(q); q.parent = P; q.select_set(False)
        obs = [q for q in P.children if q.type == 'MESH' and tuple(m.name for m in q.data.materials) == k]
        if len(obs) > 1:
            bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
p = os.path.join(HERE, 'web', 'assets', 'engins.glb')
bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_yup=True, export_apply=False)
print('EXPORT engins', os.path.getsize(p), sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
