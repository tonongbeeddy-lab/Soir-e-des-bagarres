# Un acteur : chargé depuis cache/<nom>.blend, posé par des angles simples, avec mimiques, regard et objets tenus.
import os, sys, math
from decor import *; import mathutils
for d in ('pov3d',): sys.path.insert(0, os.path.join(ICI, '..', d))
from PIL import Image; import mh; sys.path[:] = [q for q in sys.path if 'py312' not in q]
from mathutils import Quaternion
E = mh.E; CP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')
class _H: pass
class Acteur:
    def __init__(s, nom):
        with bpy.data.libraries.load(os.path.join(CP, nom + '.blend'), link=False) as (a, b): b.objects = a.objects
        c = bpy.data.collections.new(nom); [c.objects.link(o) for o in b.objects if o and (o.type == 'ARMATURE' or o.get('nom'))]; bpy.context.scene.collection.children.link(c); s.nom, s.col = nom, c; s.arm = next(o for o in c.objects if o.type == 'ARMATURE'); s.o = {o.get('nom', o.name): o for o in c.objects if o != s.arm}; s.arm.rotation_mode = 'XYZ'
        h = _H(); h.arm = s.arm; h.rest = {x.name: x.matrix_local.copy() for x in s.arm.data.bones}; s.h = h; s.P = mh.Poser(h); s.cles = {}
        for o in s.o.values():
            if o.type == 'MESH' and o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks[1:]: s.cles.setdefault(k.name, []).append(k); k.value = 0
        # la barbe suit la peau quand la bouche bouge
        s.barbe = None
        if 'barbe' in s.o:
            cv = s.o['barbe'].data; n = len(cv.position_data); q = np.zeros(n * 3, np.float32); cv.position_data.foreach_get('vector', q); q = q.reshape(-1, 3); nb = n // len(cv.curves); pe = s.o['peau'].data; B = np.zeros(len(pe.vertices) * 3, np.float32); pe.vertices.foreach_get('co', B); B = B.reshape(-1, 3); k = mathutils.kdtree.KDTree(len(B)); [k.insert(v, i) for i, v in enumerate(B)]; k.balance(); ix = np.array([k.find(r)[1] for r in q[::nb]]); D = {}
            for kb in pe.shape_keys.key_blocks[1:]: z = np.zeros(len(B) * 3, np.float32); kb.data.foreach_get('co', z); D[kb.name] = (z.reshape(-1, 3) - B)[ix]
            s.barbe = (cv, q, nb, D)
        s.props = []; bpy.context.view_layer.update()
    def pose(s, p, pos=(0, 0, 0), cap=0., mime=None, regard=(0, 0), ech=1.):
        """p = (rot, aim, local, hauteur du bassin ou None) ; cap = orientation (0 = vers -Y)"""
        rot, aim, local, bas = p; s.arm.location = pos; s.arm.rotation_euler = (0, 0, cap); s.arm.scale = (ech,) * 3; rot = dict(rot); gx, gy = regard
        for c in 'lr': rot['oeil_' + c] = E(x=gy, z=gx)
        A = ('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')
        if bas is None: W = s.P.apply(rot, aim, (0, 0, 0), local, None, write=False, absolute=A); R0 = s.h.rest; z = min(R0['foot_l'].to_translation().z, R0['foot_r'].to_translation().z) - min(W['foot_l'].to_translation().z, W['foot_r'].to_translation().z); d = (0, 0, z)
        else: d = tuple(bas) if hasattr(bas, '__len__') else (0, 0, bas)
        W = s.P.apply(rot, aim, d, local, None, absolute=A); s.W = W; mime = {k: min(1.2, max(-.2, v)) for k, v in (mime or {}).items()}
        for k, l in s.cles.items():
            for b in l: b.value = mime.get(k, 0.)
        if s.barbe:
            cv, q, nb, D = s.barbe; dl = sum((D[k] * v for k, v in mime.items() if k in D and abs(v) > .01), np.zeros_like(q[::nb])); cv.position_data.foreach_set('vector', (q + np.repeat(dl, nb, 0)).astype(np.float32).ravel()); s.o['barbe'].data.update_tag()
        s.M = Matrix.Translation(pos) @ Matrix.Rotation(cap, 4, 'Z') @ Matrix.Scale(ech, 4)
    def main(s, c='r', d=.085):
        """creux de la main, dans le monde"""
        w = s.W['hand_' + c]; return s.M @ (w @ Vector((0, d, 0)))
    def os(s, n): return s.M @ s.W[n].to_translation()
def tenir(o, p, axe=(0, 0, 1), tour=0.): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()) @ Quaternion((0, 0, 1), tour); o.location = p
# ---------------- poses
sin, cos, pi = math.sin, math.cos, math.pi
def doigts(l, c, cotes='lr', pouce=.4):
    for s in cotes:
        for f in ('index', 'middle', 'ring', 'pinky'):
            for j, w in ((1, .8), (2, 1.), (3, .8)): l[f'{f}_0{j}_{s}'] = Quaternion((1, 0, 0), c * w)
        for j in (2, 3): l[f'thumb_0{j}_{s}'] = Quaternion((1, 0, 0), c * pouce)
def jambe(aim, H, s, a, k, ec, pied):
    x = ec if s == 'l' else -ec; aim['thigh_' + s] = (x, -sin(a), -cos(a)); aim['calf_' + s] = (x * .35, -sin(a - k), -cos(a - k)); R0 = H.h.rest['foot_' + s]; d = Quaternion((1, 0, 0), pied) @ (R0.to_quaternion() @ Vector((0, 1, 0))); aim['foot_' + s] = tuple(d)
def debout(A, t, tete=(0, 0, 0), buste=(0, 0, 0), ph=0., ec=.05, doigt=.3):
    """tete/buste = (tangage + vers le bas, roulis, lacet + vers sa gauche)"""
    r, a, l = {}, {}, {}; w = 2 * pi * (t * .23 + ph); br = sin(w * 1.9)
    for s in 'lr': jambe(a, A, s, 0, .04 + (.05 if s == 'r' else 0), ec, 0)
    for s, g in (('l', 1), ('r', -1)): a['upperarm_' + s] = (g * (.20 + .006 * br), .02 * sin(w), -1); a['lowerarm_' + s] = (g * .09, -.16, -1)
    r['pelvis'] = E(y=.010 * sin(w * .7), z=.02 * sin(w * .5)); r['spine_01'] = E(x=.02 + buste[0] * .5, y=buste[1] * .5, z=buste[2] * .5); r['spine_03'] = E(x=-.014 * br + buste[0] * .5, y=buste[1] * .5, z=buste[2] * .5); r['neck_01'] = E(x=.012 * br + tete[0] * .4, y=tete[1] * .4, z=tete[2] * .4); r['head'] = E(x=.012 * sin(w + 1) + tete[0] * .6, y=.012 * sin(w) + tete[1] * .6, z=.02 * sin(w * .8) + tete[2] * .6); doigts(l, doigt); return [r, a, l, None]
def marche(A, ph, bras=.30, tete=(0, 0, 0), hanche=.42, pench=.02):
    r, a, l = {}, {}, {}; s, c = sin(ph), cos(ph)
    for sd, o in (('l', 0), ('r', pi)): p = ph + o; k = .06 + .95 * max(0, cos(p)) ** 1.6 + .18 * max(0, sin(p * 2 + 1.1)) * (cos(p) < 0); jambe(a, A, sd, hanche * sin(p) + .03, k, .025, -.22 * max(0, sin(p)) ** 3 + .45 * max(0, -sin(p - .6)) ** 3)
    for sd, g, v in (('l', 1, s), ('r', -1, -s)): a['upperarm_' + sd] = (g * .20, bras * v, -1); a['lowerarm_' + sd] = (g * .09, bras * v * 1.25 - .16 - .12 * max(0, -v), -1)
    r['pelvis'] = E(y=.035 * c, z=.09 * s); r['spine_01'] = E(x=pench, y=-.024 * c); r['spine_03'] = E(x=pench, z=-.13 * s); r['neck_01'] = E(x=-pench + tete[0] * .4, z=.04 * s + tete[2] * .4); r['head'] = E(x=tete[0] * .6 + .015 * cos(2 * ph), y=tete[1], z=tete[2] * .6); doigts(l, .32); return [r, a, l, None]
FOULEE = 1.42   # mètres par cycle de marche
def course(A, ph):
    r, a, l = {}, {}, {}; s = sin(ph)
    for sd, o in (('l', 0), ('r', pi)): p = ph + o; jambe(a, A, sd, .72 * sin(p) + .12, .25 + 1.55 * max(0, cos(p)) ** 1.3 + .25 * max(0, -cos(p)), .03, -.3 * max(0, sin(p)) + .5 * max(0, -sin(p - .5)))
    for sd, g, v in (('l', 1, s), ('r', -1, -s)): a['upperarm_' + sd] = (g * .24, v * .75, -1); a['lowerarm_' + sd] = (g * .02, v * .5 - 1., -.15 + .25 * -v)
    r['pelvis'] = E(x=.1, z=.14 * s); r['spine_01'] = E(x=.12); r['spine_03'] = E(x=.06, z=-.24 * s); r['neck_01'] = E(x=-.14); r['head'] = E(x=-.08, z=.08 * s); doigts(l, .9); return [r, a, l, None]
def assis(A, t, h=.02, tete=(0, 0, 0), buste=(0, 0, 0), ec=.13, ph=0.):
    p = debout(A, t, tete, buste, ph); r, a, l, _ = p
    for s in 'lr': jambe(a, A, s, 1.50, 1.52, ec, 0)
    for s, g in (('l', 1), ('r', -1)): a['upperarm_' + s] = (g * .22, -.30, -1); a['lowerarm_' + s] = (-g * .02, -1, -.22)
    p[3] = (0, .0, h); return p
def bras(p, c, haut, avant, poing=None):
    g = 1 if c == 'l' else -1; p[1]['upperarm_' + c] = (g * haut[0], haut[1], haut[2]); p[1]['lowerarm_' + c] = (g * avant[0], avant[1], avant[2])
    if poing is not None: doigts(p[2], poing, c)
    return p
def mainsenlair(p, t, k=1.):
    q = .04 * sin(t * 5); base = {n: np.array(v) for n, v in p[1].items()}
    for c, g in (('l', 1), ('r', -1)):
        for n, v in (('upperarm_', (g * .95, -.25, .22 + q)), ('lowerarm_', (g * .10, -.18, 1.))): p[1][n + c] = tuple(base[n + c] * (1 - k) + np.array(v) * k)
    doigts(p[2], .08); return p
def mele(a, b, k):
    """fond deux jeux de bras : bras(p...) déjà appliqués"""
    return tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)
def pr(t, a, b): x = min(1., max(0., (t - a) / (b - a) if b != a else float(t >= a))); return x * x * (3 - 2 * x)
def cligne(t, ph=0.):
    u = (t + ph * 3.7) % 3.3; v = (t + ph * 1.9) % 5.1; return max(0., 1 - abs(u - .1) / .1, 1 - abs(v - 2.1) / .1)
