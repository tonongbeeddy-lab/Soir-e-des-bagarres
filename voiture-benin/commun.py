# Outils communs : champs de distance -> maillages lisses, matériaux, primitives.
import os, sys, math
import bpy   # Blender 5.0 (module officiel « bpy » de PyPI)
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(ICI, 'cache'); os.makedirs(CACHE, exist_ok=True)
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spline(P, n=12):
    P = np.array(P, float); m = len(P); out = []
    for i in range(m):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def poly2d(P, u, v):
    """distance signée au polygone, sur des tableaux u, v"""
    P = np.asarray(P, float); d = np.full(u.shape, 1e9); s = np.zeros(u.shape, bool)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; e = b - a; L = e @ e
        if L < 1e-12: continue
        t = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / L, 0, 1); d = np.minimum(d, (u - a[0] - t * e[0]) ** 2 + (v - a[1] - t * e[1]) ** 2)
        c = (a[1] > v) != (b[1] > v)
        with np.errstate(divide='ignore', invalid='ignore'): s ^= c & (u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1e-9) + a[0])
    return np.where(s, -1, 1) * np.sqrt(d)
def objet(nom, V, F, mats, N=None, col=None):
    me = bpy.data.meshes.new(nom); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N, float).tolist())
    for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
    o = bpy.data.objects.new(nom, me); (col or bpy.context.scene.collection).objects.link(o); return o
def angle(o, a): o.data.set_sharp_from_angle(angle=a)
def attribut(o, nom, v): a = o.data.attributes.new(nom, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
def cubes(F, org, pas):
    from skimage.measure import marching_cubes
    V, T, N, _ = marching_cubes(F, 0, spacing=(pas,) * 3, gradient_direction='ascent'); return V + np.array(org), T[:, ::-1] if False else T, N
def mat(nom, col=(.8, .8, .8), r=.5, m=0., spec=.5, **k):
    x = bpy.data.materials.get(nom)
    if x: return x
    x = bpy.data.materials.new(nom); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; b.inputs['Specular IOR Level'].default_value = spec
    if 'e' in k: b.inputs['Emission Color'].default_value = (*k.get('ec', col), 1); b.inputs['Emission Strength'].default_value = k['e']
    if 'coat' in k: b.inputs['Coat Weight'].default_value = k['coat']; b.inputs['Coat Roughness'].default_value = .03
    if 'alpha' in k: b.inputs['Alpha'].default_value = k['alpha']
    return x
def tour(nom, prof, m, axe='X', n=64, parent=None):
    """révolution d'un profil (position axiale, rayon)"""
    prof = np.array(prof); a = np.linspace(0, 2 * np.pi, n, endpoint=False); k = len(prof); V = np.zeros((n * k, 3)); V[:, 0] = np.tile(prof[:, 0], n); V[:, 1] = (np.cos(a)[:, None] * prof[None, :, 1]).ravel(); V[:, 2] = (np.sin(a)[:, None] * prof[None, :, 1]).ravel()
    if axe == 'Z': V = V[:, [1, 2, 0]]
    F = [[i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j] for i in range(n) for j in range(k - 1)]; o = objet(nom, V, F, m); o.parent = parent; angle(o, .7); return o
def boite(nom, dim, loc, m, bev=.02, rot=(0, 0, 0), parent=None, seg=3, col=None):
    d = np.array(dim) / 2; V = [[x * d[0], y * d[1], z * d[2]] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    o = objet(nom, V, F, m, col=col); o.location = loc; o.rotation_euler = rot; o.parent = parent
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.harden_normals = False; angle(o, .6)
    return o
def apercu(chemin, vues, res=(720, 480), moteur='CYCLES'):
    """studio neutre pour contrôler un modèle : vues = [(position caméra, cible, focale)]"""
    s = bpy.context.scene; s.render.engine = moteur; s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = 24; s.cycles.use_denoising = True; s.cycles.device = 'CPU'; s.cycles.max_bounces = 4; moteur = os.environ.get('MOTEUR', moteur); s.render.engine = moteur; s.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); s.world = w; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load('/usr/share/blender/datafiles/studiolights/world/city.exr'); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    objet('sol', [[-20, -20, 0], [20, -20, 0], [20, 20, 0], [-20, 20, 0]], [[0, 1, 2, 3]], mat('sol', (.3, .3, .32), .8))
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .1; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.8, .3, .6); s.collection.objects.link(lo)
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co
    for i, (p, t, f) in enumerate(vues[:int(os.environ.get('VUES', 9))]): co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = f; s.render.filepath = f'{chemin}_{i}.png'; bpy.ops.render.render(write_still=True)
