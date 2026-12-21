# POV « elles débarquent » : la même chorégraphie et les mêmes mouvements de caméra que la vidéo de
# référence, avec deux personnages humains originaux (Lina et Tidji), rendus avec Cycles.
#   blender -b -P scene.py -- [--frames 1,30,60] [--out dossier] [--spp 24] [--save fichier.blend]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh, cast
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d

FPS = 30; DUR = 8.3; NF = int(round(DUR * FPS))
BEAT = .511                       # tempo du son (~118 bpm)
T_B, T_C = 2.05, 3.75             # début des plans 2 et 3

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

# ------------------------------------------------------------------ outils
def cl(x, a=0., b=1.): return min(b, max(a, x))
def P(t, a, d): return cl((t - a) / d)
def sm(x): return x * x * (3 - 2 * x)
def eo(x): return 1 - (1 - x) ** 3
def lerp(a, b, k): return a + (b - a) * k
def nz(t, f, s=0.): return math.sin(t * f + s) * .6 + math.sin(t * f * 2.3 + s * 1.7) * .4

def link(o): sc.collection.objects.link(o); return o

def box(name, size, loc, mat, rot=(0, 0, 0), bev=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    o.data.materials.append(mat); return o

def cyl(name, r, h, loc, mat, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o

def mat(name, col, rough=.6, metal=0., emit=0., ecol=None):
    return mh.simple_mat(name, mh.srgb(col), rough, metal, emit) if not ecol else _emat(name, col, rough, emit, ecol)

def _emat(name, col, rough, emit, ecol):
    m = mh.simple_mat(name, mh.srgb(col), rough, 0, 0)
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*mh.srgb(ecol), 1); b.inputs['Emission Strength'].default_value = emit
    return m

def tex_mat(name, path, scale=(1, 1), rough=.5, bump=.0):
    m, nt, out = mh.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale[0], scale[1], 1)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = mh.img(path); t.projection = 'BOX'; t.projection_blend = .2
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(t.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m

def wall_mat(name, col, rough=.9):
    m, nt, out = mh.node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = rough
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 6
    r = nt.nodes.new('ShaderNodeMix'); r.data_type = 'RGBA'; c = mh.srgb(col)
    r.inputs[6].default_value = (*c, 1); r.inputs[7].default_value = (c[0] * .88, c[1] * .88, c[2] * .86, 1)
    nt.links.new(n.outputs[0], r.inputs['Factor']); nt.links.new(r.outputs[2], b.inputs['Base Color'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m

def area(name, loc, target, energy, size=1., col=(1, .93, .82), shape='RECTANGLE', sy=None):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.color = col; L.shape = shape; L.size = size
    if sy: L.size_y = sy
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def point(name, loc, energy, r=.1, col=(1, .9, .75)):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.shadow_soft_size = r; L.color = col
    o = link(bpy.data.objects.new(name, L)); o.location = loc; return o

# ------------------------------------------------------------------ textures des sols
TEX = os.path.join(HERE, 'tex')
def make_floor_textures():
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(5)
    p1 = os.path.join(TEX, 'planches.png')
    if not os.path.exists(p1):
        W = 1024; im = Image.new('RGB', (W, W)); d = ImageDraw.Draw(im)
        for row in range(8):
            x = -rng.integers(0, 400)
            while x < W:
                L = rng.integers(300, 700); base = rng.integers(105, 150)
                col = (int(base * 1.25), int(base * .86), int(base * .55))
                d.rectangle([x, row * 128, x + L, row * 128 + 127], fill=col)
                for k in range(40):
                    yy = row * 128 + rng.integers(0, 128); c2 = tuple(int(v * rng.uniform(.82, 1.08)) for v in col)
                    d.line([x, yy, x + L, yy + rng.integers(-6, 6)], fill=c2, width=int(rng.integers(1, 4)))
                d.line([x, row * 128, x, row * 128 + 127], fill=(50, 32, 20), width=3)
                x += L
            d.line([0, row * 128, W, row * 128], fill=(55, 36, 22), width=3)
        im.filter(ImageFilter.GaussianBlur(.7)).save(p1)
    p2 = os.path.join(TEX, 'parquet.png')
    if not os.path.exists(p2):
        W = 1024; im = Image.new('RGB', (W, W), (150, 100, 60)); d = ImageDraw.Draw(im); s = 64
        for gy in range(-2, W // s + 2):
            for gx in range(-2, W // (2 * s) + 2):
                for k in range(2):
                    x0 = gx * 2 * s + k * s; y0 = gy * s + k * s; base = rng.integers(120, 175)
                    col = (int(base * 1.15), int(base * .8), int(base * .48))
                    if k == 0: poly = [(x0, y0), (x0 + s, y0 + s), (x0 + s, y0 + 2 * s), (x0, y0 + s)]
                    else: poly = [(x0 + s, y0), (x0, y0 + s), (x0, y0 + 2 * s), (x0 + s, y0 + s)]
                    d.polygon(poly, fill=col, outline=(70, 45, 25))
        im.filter(ImageFilter.GaussianBlur(.6)).save(p2)
    p3 = os.path.join(TEX, 'ciel.png')
    if not os.path.exists(p3):
        W, H = 512, 512; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
        for y in range(H):
            k = y / H; d.line([0, y, W, y], fill=(int(120 + 90 * k), int(175 + 60 * k), int(235 + 15 * k)))
        for _ in range(6):
            x, y = rng.integers(0, W), rng.integers(40, 300); r = rng.integers(40, 90)
            for j in range(8): d.ellipse([x + j * 20 - r, y - r * .5, x + j * 20 + r, y + r * .5], fill=(245, 248, 252))
        im.filter(ImageFilter.GaussianBlur(6)).save(p3)
    return p1, p2, p3

# ------------------------------------------------------------------ décors
AX, BX, CX = 0., 30., 60.
def room(x0, w, d, h, wall, floor, ceil, y0=0.):
    box('sol', (w, d, .1), (x0, y0, -.05), floor, bev=0)
    box('plafond', (w, d, .1), (x0, y0, h + .05), ceil, bev=0)
    box('mur_fond', (w, .15, h), (x0, y0 + d / 2, h / 2), wall, bev=0)
    box('mur_avant', (w, .15, h), (x0, y0 - d / 2, h / 2), wall, bev=0)
    box('mur_g', (.15, d, h), (x0 - w / 2, y0, h / 2), wall, bev=0)
    box('mur_d', (.15, d, h), (x0 + w / 2, y0, h / 2), wall, bev=0)

def build_sets():
    planches, parquet, ciel = make_floor_textures()
    beige = wall_mat('mur_beige', (.86, .80, .70)); blanc = wall_mat('plafond', (.93, .92, .89), .95)
    # A · salon : canapé gris, cuisine au fond, porte en bois, plafonnier rond
    room(AX, 7, 8, 2.7, beige, tex_mat('bois_A', planches, (.45, .45), .45, .15), blanc, y0=1.5)
    gris = mh.fabric_mat('canape', col=(.50, .50, .52), sheen=.7)
    box('dossier', (2.2, .2, .5), (AX - .15, -1.2, .70), gris, bev=.06)   # dossier du canapé (au premier plan)
    box('assise', (2.2, .9, .42), (AX - .15, -1.7, .21), gris, bev=.06)
    box('accoudoir', (.25, 1.0, .62), (AX + 1.0, -1.65, .31), gris, bev=.06)
    bois = mat('meuble', (.33, .21, .14), .5)
    for i in range(4): box('placard', (.62, .35, .6), (AX - 1.6 + i * .66, 5.3, 2.05), bois, bev=.01)
    box('plan', (2.8, .6, .9), (AX - .6, 5.2, .45), mat('plan', (.85, .82, .78), .4), bev=.01)
    box('frigo', (.7, .65, 1.8), (AX + 1.6, 5.15, .9), mat('frigo', (.88, .88, .87), .3), bev=.03)
    box('porte_bois', (.06, .95, 2.05), (AX + 3.45, 2.2, 1.03), bois, bev=.01)
    box('tapis', (1.6, 2.2, .012), (AX - .2, 1.4, .006), mh.fabric_mat('tapisA', col=(.28, .36, .30)), bev=0)
    cyl('plafonnier', .32, .05, (AX - .8, 1.2, 2.67), mat('lampeA', (1, 1, 1), emit=6, ecol=(1, .95, .85)))
    area('lumA', (AX - .8, 1.2, 2.6), (AX - .8, 1.2, 0), 260, .6, shape='DISK')
    area('fillA', (AX + .5, -2.2, 2.2), (AX, 1, 1.2), 90, 1.5)
    area('fillA2', (AX, 1.5, 2.6), (AX, 1.5, 0), 120, 4.0, sy=5.0)
    # B · pièce aux grandes fenêtres, porte bleu clair
    room(BX, 8, 9, 2.8, wall_mat('mur_B', (.90, .87, .80)), tex_mat('parquet_B', parquet, (.6, .6), .35, .1), blanc, y0=2.5)
    cadre = mat('cadre', (.42, .26, .15), .45)
    sky = _emat('vitre', (.7, .85, 1.0), .05, 3.0, (.75, .87, 1.0))
    sky.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 1, 1, 1)
    sk = sky.node_tree; t = sk.nodes.new('ShaderNodeTexImage'); t.image = mh.img(ciel)
    sk.links.new(t.outputs[0], sk.nodes['Principled BSDF'].inputs['Emission Color'])
    for i in range(3):
        x = BX - 2.6 + i * 2.6
        box('fenetre', (2.3, .02, 1.6), (x, 6.9, 1.65), sky, bev=0)
        for dx in (-1.17, 1.17, 0): box('montant', (.08, .1, 1.7), (x + dx, 6.88, 1.65), cadre, bev=.005)
        for z in (.83, 2.47): box('traverse', (2.4, .1, .08), (x, 6.88, z), cadre, bev=.005)
    box('lambris', (8, .12, .12), (BX, 6.85, 2.62), cadre, bev=.005)
    sun = bpy.data.lights.new('soleilB', 'SUN'); sun.energy = 3.0; sun.angle = .08; sun.color = (1, .95, .86)
    so = link(bpy.data.objects.new('soleilB', sun)); so.rotation_euler = (math.radians(-55), math.radians(-20), math.radians(10))
    area('fenetresB', (BX, 6.6, 1.7), (BX, 2, 1.0), 900, 7.0, col=(.85, .92, 1.0), sy=1.6)
    # cloison avec la porte (au fond à droite), couloir derrière
    clo = wall_mat('cloison', (.90, .87, .80))
    box('cloison_g', (.3, .12, 2.8), (BX - .15, 4.4, 1.4), clo, bev=0)
    box('cloison_d', (2.2, .12, 2.8), (BX + 2.9, 4.4, 1.4), clo, bev=0)
    box('linteau', (1.8, .12, .7), (BX + .9, 4.4, 2.45), clo, bev=0)
    for dx in (0, 1.8): box('chambranle', (.08, .16, 2.12), (BX + dx, 4.4, 1.06), cadre, bev=.005)
    box('chambranle_h', (1.88, .16, .08), (BX + .9, 4.4, 2.12), cadre, bev=.005)
    bleu = mat('porte_bleue', (.72, .84, .93), .45)
    piv = link(bpy.data.objects.new('pivot_porte', None)); piv.location = (BX + 1.76, 4.4, 0)
    dp = box('porte', (.86, .05, 2.06), (BX + 1.76 - .45, 4.4, 1.03), bleu, bev=.01); dp.parent = piv; dp.matrix_parent_inverse = piv.matrix_world.inverted()
    vit = box('hublot', (.5, .06, .6), (BX + 1.76 - .45, 4.4, 1.55), sky, bev=.01); vit.parent = piv; vit.matrix_parent_inverse = piv.matrix_world.inverted()
    for k in range(5):
        g = box('grille', (.5, .06, .025), (BX + 1.76 - .45, 4.4, .35 + k * .06), mat('grille', (.55, .66, .75)), bev=0); g.parent = piv; g.matrix_parent_inverse = piv.matrix_world.inverted()
    piv2 = link(bpy.data.objects.new('pivot_porte2', None)); piv2.location = (BX + .04, 4.4, 0)
    dp2 = box('porte2', (.86, .05, 2.06), (BX + .04 + .45, 4.4, 1.03), mat('porte_grise', (.80, .84, .86), .45), bev=.01); dp2.parent = piv2; dp2.matrix_parent_inverse = piv2.matrix_world.inverted()
    area('couloirB', (BX + .9, 5.6, 2.6), (BX + .9, 5.6, 0), 120, 1.0)
    area('plafB', (BX, 1.5, 2.72), (BX, 1.5, 0), 190, 6.0, col=(1, .96, .9), sy=7.0)        # lumière directe (moins de bruit)
    area('rebondB', (BX, 1.5, .25), (BX, 1.5, 3), 70, 6.5, col=(1, .9, .75), sy=7.5)      # faux rebond du parquet vers murs/plafond
    # C · chambre sombre : tapis vert, échelle murale, porte entrouverte éclairée
    room(CX, 7, 8, 2.7, wall_mat('mur_C', (.60, .55, .47)), tex_mat('bois_C', planches, (.45, .45), .5, .15), wall_mat('plafondC', (.55, .52, .47)), y0=2.0)
    vert = mh.fabric_mat('tapisC', col=(.10, .30, .24), sheen=.8, bump=.6)
    box('tapis1', (2.6, 1.8, .015), (CX - .4, 1.2, .008), vert, bev=0)
    box('tapis2', (1.8, 1.4, .015), (CX + 1.9, 3.8, .008), vert, bev=0)
    ech = mat('echelle', (.30, .22, .15), .6)
    for dx in (0, .45): box('montant_ech', (.05, .05, 2.2), (CX - 2.2 + dx, 5.85, 1.1), ech, bev=.005)
    for k in range(8): box('barreau', (.45, .035, .035), (CX - 1.98, 5.85, .3 + k * .26), ech, bev=0)
    box('serviette', (.25, .05, .6), (CX - 1.0, 5.9, 1.4), mh.fabric_mat('serviette', col=(.12, .14, .22)), bev=.01)
    box('encadrement', (1.0, .1, 2.15), (CX + 2.0, 5.95, 1.07), mat('cadreC', (.42, .38, .32)), bev=.005)
    box('ouverture', (.86, .02, 2.05), (CX + 2.0, 5.99, 1.02), _emat('piece_eclairee', (.9, .8, .6), .6, 1.6, (1, .86, .62)), bev=0)
    cyl('plafonnierC', .18, .04, (CX + 1.1, 2.6, 2.68), mat('lampeC', (1, 1, 1), emit=8, ecol=(1, .9, .75)))
    area('lumC', (CX + 1.1, 2.6, 2.62), (CX + 1.1, 2.6, 0), 120, .35, shape='DISK', col=(1, .85, .68))
    area('fillC', (CX - .3, -1.0, 2.0), (CX, 2, 1.2), 35, 1.2, col=(1, .9, .78))
    area('fillC2', (CX, 2.0, 2.62), (CX, 2.0, 0), 70, 4.5, col=(1, .88, .72), sy=5.0)
    area('porteC', (CX + 2.0, 6.3, 1.2), (CX + 1, 2, 1), 40, .8, col=(1, .86, .62))
    area('murC', (CX - .8, 2.2, 1.6), (CX + 3.5, 2.4, 1.3), 30, 2.5, col=(1, .88, .7), sy=2.0)
    area('rebondC', (CX + .5, 2.0, .2), (CX + .5, 2.0, 3), 45, 6.0, col=(1, .86, .66), sy=7.0)   # faux rebond (moins de bruit)
    return piv, piv2

# ------------------------------------------------------------------ personnages
lina, tidji = cast.build_cast()
PIVOT, PIVOT2 = build_sets()

def moi_layers(h):
    return [('manche', lambda nt: mh.fabric_shader(nt, col=(.20, .21, .25), sheen=.5), cast.nohands(h, -.03), 0.0)]
moi = mh.Human(dict(name='Moi', layers=moi_layers, skin=(.80, .60, .48), race={'caucasian': 1},
                    targets=[('macrodetails/caucasian-male-young', 1)]))
# on ne garde que les deux bras (vue subjective)
arms_v = np.zeros(len(moi.Vmh))
for vg in moi.body.vertex_groups:
    if any(k in vg.name for k in ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')):
        for v in moi.body.data.vertices:
            for g in v.groups:
                if g.group == vg.index: arms_v[v.index] += g.weight
g = moi.body.vertex_groups.new(name='bras')
g.add([int(i) for i in np.nonzero(arms_v > .5)[0]], 1.0, 'REPLACE')
mk = moi.body.modifiers.new('bras', 'MASK'); mk.vertex_group = 'bras'
moi.body.modifiers.move(len(moi.body.modifiers) - 1, 0)
moi.eyes.hide_render = True
# tapis de yoga roulé tenu dans la main droite
bpy.ops.mesh.primitive_cylinder_add(radius=.06, depth=.62, vertices=40)
rouleau = bpy.context.object; rouleau.name = 'tapis_roule'
rouleau.data.materials.append(mat('tapis_noir', (.06, .06, .065), .55))
for p in rouleau.data.polygons: p.use_smooth = True
rouleau.modifiers.new('b', 'BEVEL').width = .01
rouleau.parent = moi.arm; rouleau.parent_type = 'BONE'; rouleau.parent_bone = 'hand_r'

cam_d = bpy.data.cameras.new('pov'); cam = link(bpy.data.objects.new('pov', cam_d)); sc.camera = cam
cam_d.sensor_fit = 'VERTICAL'; cam_d.angle = math.radians(78); cam_d.clip_start = .03
# le corps « Moi » est accroché à la caméra : yeux = caméra
M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
eye_rest = Vector(mh.to_bl((moi.J['joint-l-eye'] + moi.J['joint-r-eye']) / 2))
moi.arm.parent = cam
moi.arm.matrix_parent_inverse = Matrix()
moi.arm.rotation_euler = M.to_euler()
moi.arm.location = -(M @ (eye_rest + Vector((0, .02, 0))))

# ------------------------------------------------------------------ poses
def mir(v): return (-v[0], v[1], v[2])
def dirv(fwd, side=0., up=0.):
    """direction dans le repère du personnage : fwd vers l'avant (-Y), side vers SA gauche (+X), up vers le haut"""
    return (side, -fwd, up)

def arms(aim, ul, ll, ur=None, lr=None):
    aim['upperarm_l'] = ul; aim['lowerarm_l'] = ll
    aim['upperarm_r'] = ur if ur else mir(ul); aim['lowerarm_r'] = lr if lr else mir(ll)

def leg(aim, s, a, k, spread=.06):
    """a : angle de la cuisse vers l'avant ; k : flexion du genou"""
    x = spread if s == 'l' else -spread
    aim[f'thigh_{s}'] = (x, -math.sin(a), -math.cos(a))
    aim[f'calf_{s}'] = (x * .5, -math.sin(a - k), -math.cos(a - k))

FING = ['index', 'middle', 'ring', 'pinky']
def fingers(local, s, curl, thumb=None):
    for f in FING:
        for j, w in ((1, .8), (2, 1.0), (3, .8)):
            local[f'{f}_0{j}_{s}'] = Quaternion((1, 0, 0), curl * w)
    th = curl * .5 if thumb is None else thumb
    for j in (2, 3): local[f'thumb_0{j}_{s}'] = Quaternion((1, 0, 0), th)

LEGS = ('thigh_l', 'thigh_r', 'calf_l', 'calf_r')
def pose_set(h, rot, aim, local=None, twist=None, lift=0., absolute=LEGS):
    """applique la pose et pose les pieds au sol (les jambes restent dans le repère du sol)"""
    p = POSERS[h.name]
    W = p.apply(rot, aim, (0, 0, 0), local, twist, write=False, absolute=absolute)
    rest = min(h.rest['foot_l'].to_translation().z, h.rest['foot_r'].to_translation().z)
    lowest = min(W['foot_l'].to_translation().z, W['foot_r'].to_translation().z)
    p.apply(rot, aim, (0, 0, rest - lowest + lift), local, twist, absolute=absolute)

POSERS = {h.name: mh.Poser(h) for h in (lina, tidji, moi)}

def relaxed(aim, local, t, ph=0.):
    arms(aim, (.16, -.02 + .02 * math.sin(t * 1.3 + ph), -1), (.08, -.28, -1))
    fingers(local, 'l', .35); fingers(local, 'r', .35)

def shuffle(t, k=1.):
    """petit pas de danse de Tidji : genoux qui rebondissent, bras en ailes, buste qui tourne"""
    b = t / BEAT * math.pi; s = math.sin(b); s2 = math.sin(2 * b)
    rot, aim, local = {}, {}, {}
    leg(aim, 'l', .25 + .35 * max(0, s) * k, .45 + .7 * max(0, s) * k, .12)
    leg(aim, 'r', .25 + .35 * max(0, -s) * k, .45 + .7 * max(0, -s) * k, .12)
    arms(aim, (1, -.35 + .35 * s2, -.5 + .55 * s), (.55, -.9, .25 * s), (-1, -.35 - .35 * s2, -.5 - .55 * s), (-.55, -.9, -.25 * s))
    rot['pelvis'] = mh.E(z=.22 * s * k, y=.06 * s2 * k)
    rot['spine_02'] = mh.E(x=.12, z=.18 * s * k, y=.05 * s2)
    rot['neck_01'] = mh.E(x=.12 * s2, y=.15 * s)
    fingers(local, 'l', .5); fingers(local, 'r', .5)
    return rot, aim, local, .02 * abs(s)

def sway(t, lean, k=1.):
    """balancement « bourré » de Lina, penchée vers nous, bras ballants"""
    b = t / BEAT * math.pi; s = math.sin(b)
    rot, aim, local = {}, {}, {}
    rot['pelvis'] = mh.E(x=lean * .45, y=.08 * s * k, z=.10 * math.sin(b * .5) * k)
    rot['spine_01'] = mh.E(x=lean * .25, y=-.06 * s * k)
    rot['spine_02'] = mh.E(x=lean * .2, y=-.06 * s * k)
    rot['spine_03'] = mh.E(x=lean * .1)
    rot['neck_01'] = mh.E(x=-lean * .55, y=.14 * math.sin(b + .6) * k, z=.1 * math.sin(b * .5) * k)
    sw = .3 * s * k
    # bras qui pendent (repère du sol) et se balancent comme des pendules
    arms(aim, (.12 + sw * .3, -.15 - .5 * lean + .25 * sw, -1), (.05, -.3 - .6 * lean + .3 * sw, -1),
         (-.12 + sw * .3, -.15 - .5 * lean - .25 * sw, -1), (-.05, -.3 - .6 * lean - .3 * sw, -1))
    leg(aim, 'l', .05 - .03 * s, .08 + .12 * max(0, s), .07); leg(aim, 'r', .05 + .03 * s, .08 + .12 * max(0, -s), .07)
    fingers(local, 'l', .25); fingers(local, 'r', .25)
    return rot, aim, local

def catwalk(t, k=1.):
    """marche de podium : pas croisés, hanches qui roulent"""
    ph = t * 2 * math.pi * .95; s = math.sin(ph); c = math.cos(ph)
    rot, aim, local = {}, {}, {}
    a = .42 * s * k
    leg(aim, 'l', a, .1 + .95 * max(0, c) ** 1.4 * k, .02); leg(aim, 'r', -a, .1 + .95 * max(0, -c) ** 1.4 * k, .02)
    rot['pelvis'] = mh.E(y=.09 * s * k, z=.14 * s * k)
    rot['spine_02'] = mh.E(y=-.07 * s * k, z=-.16 * s * k)
    rot['neck_01'] = mh.E(y=.05 * s * k, z=.05 * s)
    sa = .35 * s * k
    arms(aim, (.22, math.sin(-sa) * -1, -1), (.12, math.sin(-sa) * -1 - .35, -1), (-.22, math.sin(sa) * -1, -1), (-.12, math.sin(sa) * -1 - .35, -1))
    fingers(local, 'l', .3); fingers(local, 'r', .3)
    return rot, aim, local

def run(t, k=1.):
    ph = t * 2 * math.pi * 1.6; s = math.sin(ph); c = math.cos(ph)
    rot, aim, local = {}, {}, {}
    a = .75 * s * k
    leg(aim, 'l', a + .1, .35 + 1.4 * max(0, c) * k, .06); leg(aim, 'r', -a + .1, .35 + 1.4 * max(0, -c) * k, .06)
    rot['spine_01'] = mh.E(x=.18 * k, z=-.12 * s * k); rot['neck_01'] = mh.E(x=-.15 * k)
    arms(aim, (.15, -.8 * s, -.6), (.1, -1, .6), (-.15, .8 * s, -.6), (-.1, -1, .6))
    fingers(local, 'l', .9); fingers(local, 'r', .9)
    return rot, aim, local

def blend(A, Bp, k):
    """mélange de deux poses (rot, aim, local) avec le poids k"""
    k = cl(k)
    rot = {}; aim = {}; local = {}
    for n in set(A[0]) | set(Bp[0]):
        rot[n] = A[0].get(n, Quaternion()).slerp(Bp[0].get(n, Quaternion()), k)
    for n in set(A[1]) | set(Bp[1]):
        a = Vector(A[1].get(n, Bp[1].get(n))).normalized(); b = Vector(Bp[1].get(n, A[1].get(n))).normalized()
        aim[n] = tuple(a.lerp(b, k))
    for n in set(A[2]) | set(Bp[2]):
        local[n] = A[2].get(n, Quaternion()).slerp(Bp[2].get(n, Quaternion()), k)
    return rot, aim, local

def faceset(h, t, **v):
    """clés de forme du visage (+ clignement à rythme propre)"""
    kb = h.body.data.shape_keys.key_blocks
    per = {'Lina': 3.1, 'Tidji': 2.6, 'Moi': 9}[h.name]; ph = {'Lina': .4, 'Tidji': 1.3, 'Moi': 0}[h.name]
    bl = 1 - abs(((t + ph) % per) - .07) / .07 if ((t + ph) % per) < .14 else 0
    for k in ('sourire', 'rire', 'ouvre', 'cligne', 'plisse', 'sourcils', 'narquois'):
        val = v.get(k, 0.)
        if k == 'cligne': val = max(val, bl)
        kb[k].value = val

def place(h, x, y, rz):
    h.arm.location = (x, y, h.ground); h.arm.rotation_euler = (0, 0, rz)

# ------------------------------------------------------------------ la chorégraphie, image par image
def look(p, l, roll):
    cam.location = p
    q = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y')
    cam.rotation_euler = (q @ Quaternion((0, 0, 1), roll)).to_euler()

def frame_state(t):
    for o in (lina, tidji, moi):
        for ob in [o.arm] + list(o.arm.children): ob.hide_render = False
    moi_vis = False
    if t < T_B:
        # 1 · sur le canapé : elle se penche par-dessus le dossier, bras ballants vers nous ; Tidji danse derrière
        roll = .06 * nz(t, 1.3) + .03; up = sm(P(t, 1.5, .4))
        look((AX + .05 * nz(t, .9), -1.98 + .03 * nz(t, 1.1, 2), .74 + .03 * nz(t, .8)),
             (AX - .05 + .12 * nz(t, .7, 1), -.6, lerp(1.25, 1.6, up) + .08 * nz(t, .8)), roll)
        place(lina, AX - .3 + .1 * up, -.93 + .2 * up, .06 * math.sin(t * 2))
        A = sway(t, 1.05 * (1 - up), 1 - up * .4)
        if up > 0:
            wv = math.sin(t * 13)
            Bp = ({}, {}, {}); Bp = list(sway(t, 0, .6))
            Bp[1]['upperarm_r'] = (-.85, -.35, .45); Bp[1]['lowerarm_r'] = (-.35 + .45 * wv, -.3, 1)
            A = blend(A, tuple(Bp), up)
        pose_set(lina, *A, absolute=LEGS + (('upperarm_l', 'lowerarm_l', 'upperarm_r', 'lowerarm_r') if up < .5 else ()))
        faceset(lina, t, sourire=.35 + .5 * up, narquois=.4 * (1 - up), rire=.4 * up * abs(math.sin(t * 9)), plisse=.3)
        place(tidji, AX + .48, -.3, -.3); r, a, l, lift = shuffle(t); pose_set(tidji, r, a, l, lift=lift)
        faceset(tidji, t, rire=.4 + .3 * abs(math.sin(t * 7)), sourire=.5)
    elif t < T_C:
        # 2 · la porte bleue s'ouvre, elle sort en roulant des hanches ; Tidji déboule de la droite
        l_ = t - T_B; roll = -.12 + .05 * nz(t, 1.2)
        look((BX + .2 + .06 * nz(t, 1), -1.2 - l_ * .25 + .04 * nz(t, 1.4), 1.6 + .04 * nz(t, 1.6)),
             (BX + .6 + .2 * nz(t, .8), 4, 1.2 + .15 * nz(t, .9, 1)), roll)
        op = eo(P(l_, 0, .55)); PIVOT.rotation_euler = (0, 0, math.radians(-100) * op); PIVOT2.rotation_euler = (0, 0, math.radians(25) * op)
        k = P(l_, .1, 1.55); y = lerp(5.4, .6, k); x = BX + .9 + lerp(0, -.5, k)
        place(lina, x, y, .08 * math.sin(l_ * 4))
        A = catwalk(l_)
        if l_ > 1.35: A = blend(A, sway(t, 0, .7), sm(P(l_, 1.35, .3)))
        pose_set(lina, *A)
        faceset(lina, t, sourire=.75, plisse=.25, rire=.3 * sm(P(l_, 1.0, .3)) * abs(math.sin(t * 8)))
        if l_ > .75:
            kk = eo(P(l_, .75, .6)); place(tidji, BX + lerp(4, 1.9, kk), lerp(1.6, 1.9, kk), lerp(-1.2, -.4, kk))
            r, a, l, lift = shuffle(t); pose_set(tidji, r, a, l, lift=lift); faceset(tidji, t, rire=.6 + .3 * abs(math.sin(t * 9)))
        else:
            place(tidji, BX + 30, 0, 0)
    else:
        # 3 · la chambre : elle rit tout près, le tapis roulé dans notre main ; bras écartés, dab, puis elle file
        l_ = t - T_C; roll = .04 * nz(t, 1.1) - .02
        pan = sm(P(l_, 2.85, .9))
        look((CX + .05 * nz(t, 1.2), -1.25 + .03 * nz(t, 1.5), 1.62 + .03 * nz(t, 1.7)),
             (CX + lerp(.05, 2.4, pan) + .08 * nz(t, .8), 2.0, lerp(1.45, 1.75, pan) + .06 * nz(t, 1, 2)), roll)
        moi_vis = True
        sp = sm(P(l_, 1.85, .3)) * (1 - sm(P(l_, 2.45, .2))); db = sm(P(l_, 2.45, .2)); go = P(l_, 2.75, .75)
        turn = sm(P(l_, 2.65, .25))
        place(lina, CX - .05 + lerp(0, 3.2, eo(go)), lerp(-.25, .4, go), lerp(.1 * math.sin(l_ * 3), math.radians(95), turn))
        # rire : buste qui sautille, tête en arrière, mains vers le ventre
        hb = abs(math.sin(t * 10))
        L = sway(t, 0, .5)
        L[0]['spine_02'] = mh.E(x=-.12 + .08 * hb, y=.05 * math.sin(t * 3)); L[0]['neck_01'] = mh.E(x=-.22 + .1 * hb, z=.08 * math.sin(t * 2))
        arms(L[1], (.35, -.45, -1), (-.4, -1, -.1 + .2 * hb), (-.35, -.45, -1), (.35, -1, -.05 + .2 * hb))
        SP = sway(t, 0, .3); arms(SP[1], (1, -.35, .1), (1, -.25, .2))
        SP[0]['neck_01'] = mh.E(x=-.15)
        DB = sway(t, 0, 0)
        DB[1]['upperarm_r'] = (-1, -.25, .55); DB[1]['lowerarm_r'] = (-1, -.1, .62)
        DB[1]['upperarm_l'] = (-.15, -1, .3); DB[1]['lowerarm_l'] = (-1, -.25, .45)
        DB[0]['neck_01'] = mh.E(x=.45, z=-.35); DB[0]['spine_02'] = mh.E(x=.15, z=-.25)
        A = blend(blend(L, SP, sp), DB, db * (1 - go))
        if go > 0: A = blend(A, run(t), sm(cl(go * 2)))
        pose_set(lina, *A)
        faceset(lina, t, rire=(.55 + .45 * hb) * (1 - db), plisse=.55 * (1 - db), sourire=.6, cligne=.5 * db)
        kgo = P(l_, 3.1, .7); kk = sm(P(l_, 1.6, .6))
        place(tidji, CX - 1.1 + lerp(0, .6, kk) + lerp(0, 4, eo(kgo)), 1.6 - .5 * kk, lerp(-.3, math.radians(95), sm(cl(kgo * 2))))
        r, a, l, lift = shuffle(t)
        T = (r, a, l)
        if sp > 0:
            TS = shuffle(t, .4)[:3]; arms(TS[1], (1, -.3, .15), (1, -.2, .2)); T = blend(T, TS, sp)
        if kgo > 0: T = blend(T, run(t), sm(cl(kgo * 2)))
        pose_set(tidji, *T, lift=lift * (1 - kgo))
        faceset(tidji, t, rire=.6 + .35 * abs(math.sin(t * 10)))
        if kgo >= 1: place(tidji, CX + 30, 0, 0)
        if go >= 1: place(lina, CX + 30, 0, 0)
    # bras de « Moi » (vue subjective)
    for ob in [moi.arm] + list(moi.arm.children): ob.hide_render = not moi_vis
    rouleau.hide_render = not moi_vis
    if moi_vis:
        l_ = t - T_C; b = t / BEAT * math.pi
        rot, aim, local = {}, {}, {}
        pan = sm(P(l_, 2.85, .9)); lh = sm(P(l_, 1.75, .35)) * (1 - sm(P(l_, 2.6, .3)))
        aim['upperarm_r'] = (-.38, -1, -.55 - .08 * math.sin(b) - .9 * pan); aim['lowerarm_r'] = (-.05, -1, .12 + .1 * math.sin(2 * b) - .8 * pan)
        twist = {'lowerarm_r': -.6}
        fingers(local, 'r', 1.25, .8)
        aim['upperarm_l'] = (lerp(.3, .42, lh), -1 * lh + -.1, lerp(-1.2, -.45, lh)); aim['lowerarm_l'] = (lerp(.1, .15, lh), -1, lerp(-1, .25 + .15 * math.sin(t * 10), lh))
        fingers(local, 'l', .25)
        POSERS['Moi'].apply(rot, aim, (0, 0, 0), local, twist)

def keyframe(f):
    for h in (lina, tidji, moi):
        for pb in h.arm.pose.bones:
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if pb.parent is None: pb.keyframe_insert('location', frame=f)
        h.arm.keyframe_insert('location', frame=f); h.arm.keyframe_insert('rotation_euler', frame=f)
        for kb in h.body.data.shape_keys.key_blocks[1:]: kb.keyframe_insert('value', frame=f)
        for ob in [h.arm] + list(h.arm.children): ob.keyframe_insert('hide_render', frame=f)
    rouleau.keyframe_insert('hide_render', frame=f)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    PIVOT.keyframe_insert('rotation_euler', frame=f); PIVOT2.keyframe_insert('rotation_euler', frame=f)

for f in range(1, NF + 1):
    frame_state((f - 1) / FPS); keyframe(f)
# interpolation constante : chaque image est exactement l'état calculé
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for k in bpy.data.shape_keys:
    if k.animation_data and k.animation_data.action:
        for fc in k.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# position du rouleau dans la paume (repère de l'os de la main)
rouleau.matrix_parent_inverse = Matrix()
rouleau.location = (0, -.03, .04); rouleau.rotation_euler = (0, math.radians(90), math.radians(12))

# ------------------------------------------------------------------ rendu
w = bpy.data.worlds.new('monde'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.03, .03, .035, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(arg('--spp', 32)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
sc.cycles.sample_clamp_indirect = 4
sc.render.resolution_x = int(arg('--w', 540)); sc.render.resolution_y = int(arg('--h', 960))
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'; sc.view_settings.exposure = .1
sc.render.image_settings.file_format = 'PNG'
if arg('--save'): bpy.ops.wm.save_as_mainfile(filepath=arg('--save'))
out = arg('--out', os.path.join(HERE, 'frames'))
os.makedirs(out, exist_ok=True)
frames = [int(x) for x in arg('--frames').split(',')] if arg('--frames') else range(1, NF + 1)
for f in frames:
    p = os.path.join(out, f'{f:04d}.png')
    if os.path.exists(p) and not arg('--force'): continue
    sc.frame_set(f); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
print('FINI')
