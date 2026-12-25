"""Fabrique les personnages de « Gangster in Benin » dans Blender (module bpy).

Usage : python tools/build_humans.py <dossier makehuman-data/package> <sortie>
Corps, vêtements et unités d'expression : base MakeHuman (voir CREDITS.md).
Morphologies, squelette de jeu, émotions, coiffures, casquettes et foulards : faits ici.
"""
import sys, json, glob, os, math
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MH, OUT = sys.argv[1], sys.argv[2]
DATA = MH + '/public/data/'
os.makedirs(OUT, exist_ok=True)

base = json.load(open(DATA + 'models/human_full_size.json'))
V0 = np.array(base['vertices']).reshape(-1, 3)
NV = len(V0)
FA = np.array(base['faces']).reshape(-1, 10)
UV = np.array(base['uvs'][0]).reshape(-1, 2)
SI = np.array(base['skinIndices']).reshape(-1, 4)
SW = np.array(base['skinWeights']).reshape(-1, 4)
JP = base['metadata']['joint_pos_idxs']
tl = json.load(open(MH + '/src/json/targets/target-list.json'))['targets']
TN = {n: i for i, n in enumerate(sorted(tl))}
TD = np.memmap(DATA + 'targets/targets.bin', dtype=np.int16, mode='r').reshape(len(TN), NV, 3)

def T(name):
    return TD[TN['data/targets/' + name + '.target']].astype(float) * 1e-3

# ---------------------------------------------------------------- squelette de jeu
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'eyeL', 'eyeR']
PAR = {'hips': None, 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck', 'eyeL': 'head', 'eyeR': 'head'}
for s in 'LR':
    for b, p in [('clav', 'chest'), ('uarm', 'clav'), ('farm', 'uarm'), ('hand', 'farm'), ('fing1', 'hand'),
                 ('fing2', 'fing1'), ('thumb', 'hand'), ('thigh', 'hips'), ('shin', 'thigh'), ('foot', 'shin'), ('toe', 'foot')]:
        BONES.append(b + s)
        PAR[b + s] = p if p in ('chest', 'hips') else p + s
BI = {b: i for i, b in enumerate(BONES)}

def game_bone(n):
    n = n.replace('____head', '').replace('____tail', '')
    s = n[-1] if n[-2:] in ('.L', '.R') else ''
    b = n[:-2] if s else n
    if b in ('root', 'spine05', 'pelvis'): return 'hips'
    if b in ('spine04', 'spine03'): return 'spine'
    if b in ('spine02', 'spine01', 'breast'): return 'chest'
    if b in ('neck01', 'neck02'): return 'neck'
    if b in ('clavicle', 'shoulder01'): return 'clav' + s
    if b.startswith('upperarm'): return 'uarm' + s
    if b.startswith('lowerarm'): return 'farm' + s
    if b == 'wrist' or b.startswith('metacarpal'): return 'hand' + s
    if b.startswith('finger1'): return 'thumb' + s
    if b.startswith('finger'): return ('fing1' if b.endswith('-1') else 'fing2') + s
    if b.startswith('upperleg'): return 'thigh' + s
    if b.startswith('lowerleg'): return 'shin' + s
    if b == 'foot': return 'foot' + s
    if b.startswith('toe'): return 'toe' + s
    if b == 'eye': return 'eye' + s
    return 'head'

bmap = np.array([BI[game_bone(b['name'])] for b in base['bones']])
WB = np.zeros((NV, len(BONES)))
for k in range(4):
    np.add.at(WB, (np.arange(NV), bmap[SI[:, k]]), SW[:, k])
WB /= np.maximum(WB.sum(1, keepdims=True), 1e-9)

JOINT = {'hips': 'spine05', 'spine': 'spine04', 'chest': 'spine02', 'neck': 'neck01', 'head': 'head', 'eyeL': 'eye.L', 'eyeR': 'eye.R'}
for s in 'LR':
    JOINT.update({'clav' + s: 'clavicle.' + s, 'uarm' + s: 'upperarm01.' + s, 'farm' + s: 'lowerarm01.' + s, 'hand' + s: 'wrist.' + s,
                  'fing1' + s: 'finger3-1.' + s, 'fing2' + s: 'finger3-2.' + s, 'thumb' + s: 'finger1-1.' + s,
                  'thigh' + s: 'upperleg01.' + s, 'shin' + s: 'lowerleg01.' + s, 'foot' + s: 'foot.' + s, 'toe' + s: 'toe3-1.' + s})

def jpos(V, n, end='head'):
    return V[JP[f'{n}____{end}']].mean(0)

def joints(V):
    J = np.array([jpos(V, JOINT[b]) for b in BONES])
    for s in 'LR':   # hanche au centre de l'articulation
        J[BI['thigh' + s]] = jpos(V, 'upperleg01.' + s)
    return J

def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

def canon(J, J2, J5):
    """Rotation monde repos -> pose neutre (bras le long du corps, jambes droites)."""
    C = {b: np.eye(3) for b in BONES}
    dn = np.array([0, -1., 0])
    for s in 'LR':
        p = lambda b: J[BI[b + s]]
        C['uarm' + s] = rot_between(p('farm') - p('uarm'), dn)
        C['farm' + s] = rot_between(p('hand') - p('farm'), dn)
        h = rot_between(p('fing1') - p('hand'), dn)
        # paume tournée vers la cuisse : index devant, auriculaire derrière
        ac = h @ (J5[s] - J2[s]); tw = math.atan2(-ac[0], -ac[2]) 
        ry = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        print('torsion main', s, round(math.degrees(tw)))
        C['farm' + s] = ry(tw * .5) @ C['farm' + s]
        for b in ('hand', 'fing1', 'fing2', 'thumb'): C[b + s] = ry(tw) @ h
        C['thigh' + s] = rot_between(p('shin') - p('thigh'), dn)
        C['shin' + s] = rot_between(p('foot') - p('shin'), dn)
    return C

# ---------------------------------------------------------------- morphologies
def macro(sex, age, muscle, weight, mix=1.0):
    V = T(f'macrodetails/african-{sex}-{age}') * mix + T(f'macrodetails/universal-{sex}-{age}-{muscle}muscle-{weight}weight')
    return V

BODY = {
    'M1': V0 + macro('male', 'young', 'average', 'average') * .55 + macro('male', 'young', 'max', 'average') * .45,
    'M2': V0 + macro('male', 'young', 'average', 'average') * .35 + macro('male', 'old', 'average', 'max') * .3 + macro('male', 'old', 'average', 'average') * .35,
    'F1': V0 + macro('female', 'young', 'average', 'average') * .8 + macro('female', 'young', 'max', 'average') * .2,
    'F2': V0 + macro('female', 'young', 'average', 'average') * .5 + macro('female', 'old', 'average', 'max') * .4 + macro('female', 'old', 'average', 'average') * .1,
}

# ---------------------------------------------------------------- émotions : combinaisons d'unités d'action faciales
U = 'expression/units/african/'
def E(**k):
    D = np.zeros((NV, 3))
    for n, w in k.items():
        n = n.replace('_', '-')
        if '-LR-' in n:
            D += w * (T(U + n.replace('-LR-', '-left-')) + T(U + n.replace('-LR-', '-right-')))
        else:
            D += w * T(U + n)
    return D

EMO = {
    'blink':    E(eye_LR_closure=1.0),
    'joie':     E(mouth_corner_puller=1.0, mouth_elevation=.30, mouth_part_later=.16, mouth_retraction=.12, eye_LR_slit=.42, eyebrows_LR_extern_up=.14, nose_LR_dilatation=.15) + sum(w * (T(f'cheek/l-cheek-{n}') + T(f'cheek/r-cheek-{n}')) for n, w in (('volume-inflate', .42),)),   # les pommettes montent : le sourire gagne les yeux
    'colere':   E(eyebrows_LR_down=1.0, nose_LR_elevation=.55, nose_LR_dilatation=.7, mouth_compression=.55, eye_LR_slit=.35, mouth_depression=.3, nose_compression=.3),
    'peur':     E(eyebrows_LR_inner_up=.9, eyebrows_LR_up=.5, eye_LR_opened_up=.95, mouth_retraction=.5, mouth_open=.3, neck_platysma=.6),
    'tristesse': E(eyebrows_LR_inner_up=1.0, mouth_depression=.8, eye_LR_slit=.35, mouth_depression_retraction=.35),
    'surprise': E(eyebrows_LR_up=1.0, eyebrows_LR_extern_up=.5, eye_LR_opened_up=.8, mouth_open=.6),
    'douleur':  E(eyebrows_LR_down=.8, eyebrows_LR_inner_up=.4, eye_LR_closure=.55, nose_LR_elevation=.6, mouth_retraction=.55, mouth_upward_retraction=.4, mouth_open=.18),
    'degout':   E(nose_LR_elevation=1.0, nose_compression=.7, eyebrows_LR_down=.5, mouth_elevation=.55, eye_LR_slit=.4),
    'parleA':   E(mouth_open=.42, mouth_part_later=.25),
    'parleO':   E(mouth_pursing=.6, mouth_protusion=.45, mouth_open=.15),
}
EN = list(EMO)

CALME = E(eyebrows_LR_up=.38, eyebrows_LR_inner_up=.12, eye_LR_slit=.26, mouth_corner_puller=.22)
for b in BODY: BODY[b] = BODY[b] + CALME

# ---------------------------------------------------------------- pièces
def quads_to_tris(q):
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])

def buste_simple(V, haut=.24):
    """Buste arrondi et sans détail sous les vêtements : le devant du torse suit un galbe calculé, large et doux."""
    D = np.abs(T('breast/nipple-size-max')).sum(1) > 0; u = np.unique(quads_to_tris(FA[FA[:, 5] == 0][:, 1:5])); P = V.copy(); c = V[D & (V[:, 0] > 0)].mean(0); s = c[0] / 1.046; st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    m = u[(np.abs(V[u, 0]) < .14) & (V[u, 2] > .3) & (np.abs(V[u, 1] - c[1]) < 2)]; k = np.polyfit(V[m, 1] - c[1], V[m, 2], 3); X, Y = np.abs(V[u, 0]) / s, V[u, 1] - c[1]
    z = np.polyval(k, np.clip(Y, -2, 2)) * np.clip(1 - (X / 1.65) ** 2.2, 0, 1) ** .75 + haut * np.clip(1 - ((X - .78) / .98) ** 2 - ((Y + .02) / 1.1) ** 2, 0, 1) ** 1.6
    w = st(-1.7, -1.1, Y) * st(1.35, .75, Y) * st(1.62, 1.2, X) * st(.2, .5, V[u, 2]); P[u, 2] = V[u, 2] * (1 - w) + z * w; return P
for b in ('F1', 'F2'): BODY[b] = buste_simple(BODY[b])

def vnormals(P, tris):
    n = np.zeros_like(P)
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3): np.add.at(n, tris[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

class Part:
    """Pièce ajustée sur chaque morphologie, sommets dédoublés aux coutures d'UV."""
    def __init__(s, name, tris, tuv, uv, posf, W, emo=None):
        key = np.stack([tris.reshape(-1), tuv.reshape(-1)], 1)
        uq, inv = np.unique(key, axis=0, return_inverse=True)
        s.name, s.src, s.idx = name, uq[:, 0], inv.reshape(-1, 3)
        s.uv = uv[uq[:, 1]]
        s.tris0, s.posf = tris, posf
        s.W = W[s.src]
        s.emo = emo
    def pos(s, b):
        P = s.posf(BODY[b]); N = vnormals(P, s.tris0)
        return P[s.src], N[s.src]

def load_proxy(path):
    c = json.load(open(path))
    m = c['metadata']
    f = np.array(c['faces']).reshape(-1, int(len(c['faces']) / m['faces'])) if m.get('faces') else None
    q = f[:, 1:5]; 
    uvi = f[:, 6:10] if f.shape[1] >= 10 else f[:, 5:9]
    return c, q, uvi, np.array(c['uvs'][0]).reshape(-1, 2)

def proxy(kind, name, out, push=0.0, emo=False, only=None):
    p = [x for x in glob.glob(DATA + f'proxies/{kind}/{name}/*.json')][0]
    c = json.load(open(p))
    nf = c['metadata']['faces']; raw = c['faces']; q = []; uvi = []; i = 0
    while i < len(raw):
        t = raw[i]; i += 1
        n = 4 if t & 1 else 3
        vs = raw[i:i + n]; i += n
        if t & 2: i += 1
        us = [0] * n
        if t & 8: us = raw[i:i + n]; i += n
        if n == 3: vs = vs + [vs[2]]; us = us + [us[2]]
        q.append(vs); uvi.append(us)
    q, uvi = np.array(q), np.array(uvi)
    uv = np.array(c['uvs'][0]).reshape(-1, 2)
    R = np.array(c['ref_vIdxs']); W = np.array(c['weights']); O = np.array(c['offsets'])
    tr, tu = quads_to_tris(q), quads_to_tris(uvi)
    ok = (tr[:, 0] != tr[:, 1]) & (tr[:, 1] != tr[:, 2]) & (tr[:, 0] != tr[:, 2])
    tr, tu = tr[ok], tu[ok]
    def posf(V):
        P = (V[R] * W[..., None]).sum(1) + O
        return P + vnormals(P, tr) * push if push else P
    Wb = (WB[R] * np.clip(W, 0, None)[..., None]).sum(1)
    Wb /= Wb.sum(1, keepdims=True)
    em = [(d[R] * W[..., None]).sum(1) for d in EMO.values()] if emo else None
    pt = Part(out, tr, tu, uv, posf, Wb, em)
    pt.delv = np.array(c['metadata'].get('deleteVerts') or [0] * NV, bool)
    return pt

PARTS = {}
def add(p): PARTS[p.name] = p; return p

OUTFIT = {'M': {'tee': 'male_casualsuit04', 'chemise': 'male_casualsuit01', 'raye': 'male_casualsuit03', 'salopette': 'male_worksuit01', 'veste': 'male_casualsuit05', 'pull': 'male_casualsuit02', 'costume': 'male_elegantsuit01'},
          'F': {'tee': 'female_casualsuit01', 'tailleur': 'female_elegantsuit01', 'short': 'female_casualsuit02'}}
SHOES = {'baskets': 'shoes06', 'cuir': 'shoes01'}
for sx in 'MF':
    for k, n in OUTFIT[sx].items(): add(proxy('clothes', n, f'{sx}_{k}', push=.02))
# le costume de base porte ses propres chaussures : on les retire
_p = PARTS['M_costume']; _f = _p.W[:, [BI[x + q] for q in 'LR' for x in ('foot', 'toe')]].sum(1) > .5; _p.idx = _p.idx[~(_f[_p.idx].any(1) & (_p.posf(BODY['M1'])[_p.src][:, 1][_p.idx].max(1) < -6.9))]
for k, n in SHOES.items(): add(proxy('clothes', n, f'S_{k}', push=.015))
add(proxy('eyes', 'Low-Poly', 'yeux'))
# regard : poids des yeux entièrement sur leur os
P = PARTS['yeux']; px = P.posf(BODY['M1'])[P.src][:, 0]
P.W[:] = 0; P.W[px > 0, BI['eyeL']] = 1; P.W[px <= 0, BI['eyeR']] = 1
add(proxy('eyebrows', 'eyebrow001', 'sourcils', emo=True))
add(proxy('eyelashes', 'Eyelashes01', 'cils', emo=True))
add(proxy('teeth', 'Teeth_Base', 'dents', emo=True))

# robes, gilets, manteaux et sandales : coupés et drapés ici
def obj_from(P, F, name='o'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/tenues.py').read(), 'tenues.py', 'exec'))
ROBES = [n[2:] for n in PARTS if n.startswith('F_robe') or n == 'F_jean']
for n in ROBES: PARTS['F_' + n].delv = body_hidden('F_' + n); OUTFIT['F'][n] = n
for sx in 'MF':
    PARTS[sx + '_plongee'].delv = limite_plongee(BODY[sx + '1'], WB, sx + '1') > .30; OUTFIT[sx]['plongee'] = 'plongee'
SHOES['sandales'] = ''

# corps : on ne garde que les faces visibles sous au moins une tenue (aucune nudité exportée)
bf = FA[FA[:, 5] == 0]
btr = quads_to_tris(bf[:, 1:5]); btu = quads_to_tris(bf[:, 6:10])
emo_l = list(EMO.values())
body = Part('corps', btr, btu, UV, lambda V: V[:], WB, emo_l)
masks = {}
for sx in 'MF':
    for k in OUTFIT[sx]:
        for sh in SHOES:
            d = PARTS[f'{sx}_{k}'].delv | PARTS[f'S_{sh}'].delv
            masks[f'{sx}_{k}_{sh}'] = ~d[btr].any(1)
torso = WB[:, [BI['hips'], BI['spine'], BI['thighL'], BI['thighR']]].sum(1) > .5
for k, m in masks.items():
    bas = .3 if k.startswith('F_short') else .1 if k.startswith('F_jean') else -1.2 if k.startswith('F') else -9   # sous un short, la cuisse reste
    hid = torso & (V0[:, 1] > bas)
    masks[k] = m & ~hid[btr].any(1)

# ---------------------------------------------------------------- modelage Blender : coiffures et couvre-chefs
bpy.ops.wm.read_factory_settings(use_empty=True)
def obj_from(P, F, name='o'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.calc_loop_triangles()
    P = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); return P, F

def scalp(V):
    """Sommets du crâne (au-dessus du front, derrière les oreilles)."""
    hv = np.unique(btr); hd = hv[WB[hv, BI['head']] > .6]
    top = V[hd][:, 1].max(); c = np.array([0, top - 1.05, .12])
    return hd, c, top

def head_shell(V, off, cut, name, sub=1, wrinkle=0, bulge=None):
    """Coque sculptée autour du crâne par lancer de rayons sur la vraie tête, puis subdivisée."""
    hd, c, top = scalp(V)
    ts = btr[np.isin(btr, hd).all(1)]
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in ts])
    nu, nv = 40, 14; P = []; F = []; UVs = []
    for j in range(nv + 1):
        for i in range(nu):
            a = i / nu * 2 * math.pi
            lim = cut(a); th = lim * j / nv + .001
            d = Vector((math.sin(th) * math.sin(a), math.cos(th), math.sin(th) * math.cos(a)))
            h = bvh.ray_cast(Vector(c) + d * 3, -d, 3)
            r = (h[0] - Vector(c)).length if h[0] else .95
            r = min(max(r, .78), 1.25)
            r += off + (wrinkle * (math.sin(a * 9 + j * 1.3) + .6 * math.sin(a * 17 - j * 2.1)) * (j / nv) if wrinkle else 0) + (bulge(a, j / nv) if bulge else 0)
            P.append(c + np.array(d) * r); UVs.append((i / nu * 3, j / nv))
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % nu
            F.append((j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i2, j * nu + i2))
    return np.array(P), F

SHAPES = {}
def head_part(name, build):
    """Construit la pièce sur chaque morphologie avec la même topologie."""
    res = {b: build(BODY[b]) for b in BODY}
    P0, F, uv = res['M1']
    pt = Part(name, F, F, uv, None, np.eye(len(BONES))[[BI['head']] * len(P0)])
    pt.posf = None
    def pos(b):
        P = res[b][0]; N = vnormals(P, F); return P[pt.src], N[pt.src]
    pt.pos = pos
    add(pt)

def cap(V):
    P, F = head_shell(V, .10, lambda a: 1.52 + .10 * math.cos(a) * -1, 'cap')
    o = obj_from(P, F); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05; m.offset = 1
    P1, F1 = apply(o)
    hd, c, top = scalp(V)
    # visière galbée
    G = []; Q = []; nu, nv = 14, 6
    front = max(p[2] for p in P)
    yb = c[1] + .12
    for j in range(nv + 1):
        for i in range(nu + 1):
            u = i / nu * 2 - 1; w = j / nv
            x = u * .80; z0 = c[2] + math.sqrt(max(0, 1 - (u * .80 / 1.02) ** 2)) * (front - c[2]) - .06
            z = z0 + w * .78 * (1 - .45 * u * u)
            G.append((x, yb - .16 * u * u - .10 * w * w + .02, z))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; Q.append((k, k + 1, k + nu + 2, k + nu + 1))
    o2 = obj_from(G, Q); m = o2.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05
    P2, F2 = apply(o2)
    P = np.concatenate([P1, P2]); F = np.concatenate([F1, F2 + len(P1)])
    return P, F, np.stack([P[:, 0] * .3 + .5, P[:, 2] * .3 + .5], 1)

def beret(V):
    def bulge(a, v): return .28 * math.sin(min(v * 1.25, 1) * math.pi) * (1 + .45 * math.sin(a)) 
    P, F = head_shell(V, .07, lambda a: 1.38 - .1 * math.cos(a), 'beret', bulge=bulge)
    o = obj_from(P, F); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05; m.offset = 1
    P, F = apply(o); return P, F, np.stack([P[:, 0] * .3 + .5, P[:, 2] * .3 + .5], 1)

def wrap(V):
    """Foulard noué façon « gèlè », sculpté : coque plissée + noeud."""
    def bulge(a, v): return .30 * math.sin(v * math.pi) + .22 * (1 - v) * max(0, -math.cos(a) + .5)
    P, F = head_shell(V, .10, lambda a: 1.62 - .30 * math.cos(a), 'w', wrinkle=.035, bulge=bulge)
    o = obj_from(P, F); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .06; m.offset = 1
    P1, F1 = apply(o); hd, c, top = scalp(V)
    bm = bmesh.new()
    for k in range(5):
        t = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.42)
        an = (k - 2) * .62
        for v in t['verts']:
            x, y, z = v.co; x *= .42 * (1 + .25 * math.sin(y * 14)); z *= .35; y = y * 1.25 + .35
            v.co = Vector((x * math.cos(an) + y * math.sin(an), y * math.cos(an) - x * math.sin(an), z)) + Vector((c[0] + .25, c[1] + 1.0, c[2] + .62))
    me = bpy.data.meshes.new('n'); bm.to_mesh(me); o2 = bpy.data.objects.new('n', me); bpy.context.scene.collection.objects.link(o2)
    P2, F2 = apply(o2)
    P = np.concatenate([P1, P2]); F = np.concatenate([F1, F2 + len(P1)])
    return P, F, np.stack([P[:, 0] * .45 + .5, (P[:, 1] - c[1]) * .35 + P[:, 2] * .2 + .3], 1)

def braids(V, n=46, L=(1.6, 2.3), jeu=.11):
    """Tresses : tubes torsadés qui tombent du crâne en suivant la tête et les épaules."""
    hd, c, top = scalp(V); rng = np.random.default_rng(4)
    ts = btr
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in ts])
    P = []; F = []; uv = []; seg, side = 11, 5
    for k in range(n):
        a = math.pi * (.42 + 1.16 * (k * .618 % 1)); th = .25 + 1.05 * ((k + .5) / n)
        d = np.array([math.sin(th) * math.sin(a), math.cos(th), math.sin(th) * math.cos(a)])
        h = bvh.ray_cast(Vector(c + d * 3), Vector(-d), 3)
        p = np.array(h[0]) + d * .05 if h[0] else c + d
        ln = rng.uniform(*L); step = ln / seg; v = d * .5; path = []
        for s in range(seg + 1):
            path.append(p.copy())
            v = v * .55 + np.array([0, -1., 0]) * .62
            q = p + v / np.linalg.norm(v) * step
            h = bvh.find_nearest(Vector(q))
            if h[0] is not None:
                nrm = np.array(h[1]); dd = (q - np.array(h[0])) @ nrm
                if dd < jeu: q = q + nrm * (jeu - dd)
            p = q
        for s, q in enumerate(path):
            t = path[min(s + 1, seg)] - path[max(s - 1, 0)]; t /= np.linalg.norm(t)
            x = np.cross(t, [0, 0, 1.]); x /= max(np.linalg.norm(x), 1e-6); y = np.cross(t, x)
            r = .062 * (1.25 if s % 2 else .85) * (1 - .45 * (s / seg) ** 3)
            for i in range(side):
                an = i / side * 2 * math.pi + s * .7
                P.append(q + (x * math.cos(an) + y * math.sin(an)) * r); uv.append((i / side, s * .5))
        b0 = len(P) - (seg + 1) * side
        for s in range(seg):
            for i in range(side):
                i2 = (i + 1) % side; A, B = b0 + s * side, b0 + (s + 1) * side
                F += [(A + i, A + i2, B + i2), (A + i, B + i2, B + i)]
    return np.array(P), np.array(F), np.array(uv)

def afro(V):
    r = np.random.default_rng(3); K = r.normal(size=(60, 3)); K /= np.linalg.norm(K, axis=1, keepdims=True); ph = r.uniform(0, 6, 60)
    def bulge(a, v):
        d = np.array([math.sin(v * 1.7) * math.sin(a), math.cos(v * 1.7), math.sin(v * 1.7) * math.cos(a)])
        return .40 * (1 - v ** 5) + .035 * math.sin((K[:20] @ d * 13 + ph[:20]).sum() * .35) + .03 * math.sin((K[20:40] @ d * 24 + ph[20:40]).sum() * .3)
    P, F = head_shell(V, .04, lambda a: 1.74 - .50 * math.cos(a) - .12 * math.cos(2 * a), 'af', bulge=bulge)
    o = obj_from(P, F); m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; P, F = apply(o)
    d = P - scalp(V)[1]; return P, F, np.stack([np.arctan2(d[:, 0], d[:, 2]) / 6.3 + .5, d[:, 1] * .4 + .4], 1)
head_part('H_afro', afro); head_part('C_casquette', cap); head_part('C_beret', beret); head_part('C_foulard', wrap); head_part('H_tresses', braids)
# les tresses longues suivent aussi le haut du dos
p = PARTS['H_tresses']; Ph = p.pos('F1')[0]; jn = joints(BODY['F1'])[BI['neck']][1]
k = np.clip((jn + .45 - Ph[:, 1]) / .9, 0, 1)
p.W[:] = 0; p.W[:, BI['head']] = 1 - k; p.W[:, BI['chest']] = k

# le corps : ne garder que les sommets utilisés
anyv = np.zeros(len(btr), bool)
for m in masks.values(): anyv |= m
used = np.unique(body.idx[anyv]); remap = -np.ones(len(body.src), int); remap[used] = np.arange(len(used))
bpos = body.pos
body.keep = used

# ---------------------------------------------------------------- visages : huit variantes (0 = visage de base)
def Fv(**k):
    D = np.zeros((NV, 3))
    for n, w in k.items():
        g, t = n.split('_', 1); t = t.replace('_', '-')
        D += w * (T(f'cheek/l-cheek-{t}') + T(f'cheek/r-cheek-{t}') if g == 'cheek' else T(f'{g}/{g}-{t}'))
    return D
VISAGES = [
    Fv(nose_scale_horiz_decr=.7, nose_point_width_less=.6, cheek_bones_out=.6, chin_width_min=.5, mouth_scale_horiz_decr=.3),
    Fv(nose_scale_horiz_incr=.6, nose_volume_potato=.4, cheek_volume_inflate=.7, chin_width_max=.6, mouth_lowerlip_volume_inflate=.5),
    Fv(nose_hump_morehump=.7, nose_scale_vert_incr=.5, chin_height_max=.6, cheek_volume_deflate=.7, forehead_scale_vert_more=.4),
    Fv(nose_scale_vert_decr=.6, nose_point_up=.5, mouth_scale_horiz_incr=.5, mouth_upperlip_volume_inflate=.5, chin_triangle=.6, cheek_bones_in=.3),
    Fv(chin_prominent_more=.6, chin_width_max=.8, forehead_temple_out=.5, nose_flaring_incr=.5, mouth_upperlip_volume_deflate=.4, eyebrows_trans_vert_less=.4),
    Fv(chin_height_min=.6, cheek_inner_inflate=.6, nose_width3_max=.5, nose_scale_depth_decr=.4, mouth_scale_horiz_decr=.4, mouth_lowerlip_volume_inflate=.6, eyebrows_trans_vert_more=.4),
    Fv(nose_greek_moregreek=.6, nose_scale_horiz_decr=.4, mouth_laugh_lines_in=.6, chin_cleft_in=.5, cheek_volume_deflate=.5, forehead_nubian_more=.4, eyebrows_angle_down=.5),
]
# ---------------------------------------------------------------- ce que chaque gilet ou manteau cache dessous
COUV = {}
for sx in 'MF':
    ref = sx + '1'; items = [('corps', BODY[ref], BODYTRI, None)] + [(f'{sx}_{k}', PARTS[f'{sx}_{k}'].raw[0][ref] if hasattr(PARTS[f'{sx}_{k}'], 'raw') else PARTS[f'{sx}_{k}'].posf(BODY[ref]), PARTS[f'{sx}_{k}'].raw[1] if hasattr(PARTS[f'{sx}_{k}'], 'raw') else PARTS[f'{sx}_{k}'].tris0, 1) for k in OUTFIT[sx]]
    for q, o in enumerate(OVERS):
        t = cover(f'{sx}_x_{o}', sx)
        for n, P_, F_, _ in items:
            u = np.unique(F_); r = np.zeros(len(P_), bool); r[u] = t(P_[u], vnormals(P_, F_)[u]); COUV.setdefault((n, sx), np.zeros(len(P_), np.uint8)); COUV[(n, sx)] |= (r << q).astype(np.uint8)

# ---------------------------------------------------------------- écriture
blob = bytearray(); H = {'bones': BONES, 'parents': [BI[PAR[b]] if PAR[b] else -1 for b in BONES], 'emotions': EN, 'bodies': {}, 'parts': {}, 'masks': {}, 'visages': 7, 'dessus': OVERS}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]

GY = {}
for b, V in BODY.items():
    ss = PARTS['S_baskets']; GY[b] = ss.posf(V)[:, 1].min()
    J = joints(V); C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'})
    Jm = (J - [0, GY[b], 0]) * .1
    H['bodies'][b] = {'joints': np.round(Jm, 5).tolist(), 'canon': [np.round(C[x], 6).tolist() for x in BONES]}
    print(b, 'taille', round((V[:13380, 1].max() - GY[b]) * .1, 3))

def top4(W):
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1)
    return i.astype(np.uint8), q.astype(np.uint8)

for name, p in [('corps', body)] + list(PARTS.items()):
    sel = body.keep if p is body else slice(None)
    i4, w4 = top4(p.W[sel])
    e = {'n': len(i4), 'uv': put(np.round(np.clip(p.uv[sel], -8, 8) * 4096).astype(np.int16)), 'si': put(i4), 'sw': put(w4), 'pos': {}, 'nrm': {}}
    bs = ['M1', 'M2'] if name.startswith('M_') else ['F1', 'F2'] if name.startswith('F_') else list(BODY)
    for b in bs:
        P, N = p.pos(b); P = (P[sel] - [0, GY[b], 0]) * .1; N = N[sel]
        e['pos'][b] = put(np.round(P * 10000).astype(np.int16)); e['nrm'][b] = put(np.round(N * 127).astype(np.int8))
    for sx in 'MF':
        if (name, sx) in COUV: e['cv' + ('' if p is not body else sx)] = put(COUV[(name, sx)][p.src][sel])
    if name in ('corps', 'sourcils', 'cils'):
        b0 = 'M1'; f = (lambda V: V[p.src][sel]) if p is body else (lambda V: p.posf(V)[p.src]); base_ = f(BODY[b0]); D = np.stack([f(BODY[b0] + d) - base_ for d in VISAGES]) * .1
        nr0 = p.pos(b0)[1][sel]; BODY['_'] = None; NR = []
        for d in VISAGES: BODY['_'] = BODY[b0] + d; NR.append(p.pos('_')[1][sel] - nr0)
        del BODY['_']; NR = np.stack(NR); hv = np.where(np.abs(D).max((0, 2)) > 4e-5)[0]
        e['fv'] = put(hv.astype(np.uint16)); e['fd'] = put(np.round(D[:, hv] * 100000).clip(-32767, 32767).astype(np.int16)); e['fn'] = put(np.round(NR[:, hv] * 127).clip(-127, 127).astype(np.int8)); print('visages', name, len(hv))
    if p is not body: e['idx'] = put(p.idx.astype(np.uint16))
    if p.emo is not None:
        D = np.stack([d[p.src][sel] if p is body else d[p.src] for d in p.emo], 0) * .1
        hv = np.where(np.abs(D).max((0, 2)) > 2e-5)[0]
        e['ev'] = put(hv.astype(np.uint16)); e['ed'] = put(np.round(D[:, hv] * 100000).clip(-32767, 32767).astype(np.int16))
    H['parts'][name] = e; print(name, e['n'], len(p.idx))
# masques du corps : une liste de triangles commune, un bit par triangle et par tenue
H['parts']['corps']['tri'] = put(remap[body.idx[anyv]].astype(np.uint16))
for k, m in masks.items():
    if not (k[0] == 'M' and k.endswith('sandales')): H['masks'][k] = put(np.packbits(m[anyv], bitorder='little'))
open(OUT + '/humains.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/humains.json', 'w'), separators=(',', ':'))
print('octets', len(blob))
# corps de base pour la statue (build_ville.py)
V = BODY['F1']; J = joints(V); C = canon(J, {s: jpos(V, 'finger2-1.' + s) for s in 'LR'}, {s: jpos(V, 'finger5-1.' + s) for s in 'LR'})
np.savez(OUT + '/../tools/.statue.npz', V=V[:13380], W=WB[:13380], F=bf[:, 1:5], J=J, C=np.array([C[b] for b in BONES]), PAR=np.array(H['parents']), B=np.array(BONES))
