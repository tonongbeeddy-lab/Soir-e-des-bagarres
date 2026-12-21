# Les deux personnages (originaux) : « Lina » la grande, « Tidji » le petit.
import os, math
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import mh

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex'); os.makedirs(TEX, exist_ok=True)


def make_textures():
    from PIL import Image, ImageDraw
    p = os.path.join(TEX, 'pyjama.png')
    if os.path.exists(p): return
    W = 512; im = Image.new('RGB', (W, W), (122, 214, 190)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    def star(x, y, r, col):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        d.polygon(pts, fill=col)
    for gy in range(4):
        for gx in range(4):
            x = gx * 128 + 64 + (32 if gy % 2 else 0); y = gy * 128 + 64; k = (gx + gy) % 3
            if k == 0: star(x % W, y, 30, (255, 255, 255))
            elif k == 1:
                d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(255, 222, 96)); d.ellipse([x - 12, y - 34, x + 34, y + 12], fill=(122, 214, 190))
            else:
                d.ellipse([x - 22, y - 16, x, y + 6], fill=(255, 126, 182)); d.ellipse([x, y - 16, x + 22, y + 6], fill=(255, 126, 182)); d.polygon([(x - 21, y - 2), (x + 21, y - 2), (x, y + 24)], fill=(255, 126, 182))
    for _ in range(60):
        x, y = rng.random(2) * W; d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(240, 255, 250))
    im.save(p)


def jb(h, n): return mh.to_bl(h.J[n])


def nohands(h, cut=-.01):
    out = []
    for sd in 'lr':
        w = jb(h, f'joint-{sd}-hand'); e = jb(h, f'joint-{sd}-elbow'); d = (w - e) / np.linalg.norm(w - e)
        out.append(('nohand', w, d, cut))
    return out


def lina_layers(h):
    neck = jb(h, 'joint-neck')[2] - .012
    pj = lambda nt: mh.fabric_shader(nt, os.path.join(TEX, 'pyjama.png'), scale=7)
    return [('pyjama', pj, [('zlt', neck)] + nohands(h, -.015), .006)]


def tidji_layers(h):
    neck = jb(h, 'joint-neck')[2] - .03; belt = jb(h, 'joint-pelvis')[2] + .02; ank = jb(h, 'joint-l-ankle')[2] + .03
    return [('sweat', lambda nt: mh.fabric_shader(nt, col=(.98, .72, .10), sheen=.8), [('zlt', neck), ('zgt', belt)] + nohands(h, -.03), .012),
            ('jean', lambda nt: mh.fabric_shader(nt, col=(.12, .17, .30), rough=.75, bump=.4), [('zlt', belt), ('zgt', ank)] + nohands(h, -.03), .006),
            ('baskets', lambda nt: mh.fabric_shader(nt, col=(.92, .92, .92), rough=.45, sheen=0, bump=.05), [('zlt', ank)], .012)]


def scalp_keep(u, front=.42, nape=-.62):
    if u[1] < -.62: return False
    if u[2] > front and u[1] < .44: return False          # visage / front
    if abs(u[0]) > .7 and u[1] < -.08: return False       # oreilles
    if u[2] > .15 and u[1] < .18: return False            # tempes
    if u[2] > -.2 and u[1] < -.25: return False           # devant l'oreille
    if u[2] <= -.2 and u[1] < nape: return False
    return True


def slerp(a, b, t):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); om = math.acos(np.clip(a @ b, -1, 1))
    if om < 1e-4: return a
    return (math.sin((1 - t) * om) * a + math.sin(t * om) * b) / math.sin(om)


def brows(h, mat, col_seed=0, thick=1.0):
    """sourcils : petits poils sur l'arcade (courbes)"""
    V = h.Vmh; J = h.J; rng = np.random.default_rng(10 + col_seed)
    face = np.nonzero((V[:, 2] > J['joint-l-eye'][2] - .4) & (np.abs(V[:, 1] - J['joint-l-eye'][1]) < .9))[0]
    FV = V[face]
    out = []
    for s in (1, -1):
        e = J['joint-l-eye'] if s > 0 else J['joint-r-eye']
        for k in range(int(320 * thick)):
            t = rng.random(); x = e[0] + s * (-.17 + .44 * t); y = e[1] + .13 + .05 * math.sin(t * math.pi) - .03 * t + rng.normal(0, .015 * thick)
            j = np.argmin((FV[:, 0] - x) ** 2 + (FV[:, 1] - y) ** 2); z = FV[j, 2]
            p0 = np.array([x, y, z + .01])
            dirn = np.array([s * (.8 + .2 * t), .35 - .3 * t, .25]); dirn /= np.linalg.norm(dirn)
            L = .07 + .03 * rng.random()
            out.append(np.array([p0, p0 + dirn * L * .5 + [0, 0, .01], p0 + dirn * L]))
    return h.curves_obj(h.name + '_sourcils', out, .00012, mat)


def ponytail(h, mat, n=22000, seed=4):
    """cheveux longs tirés en queue de cheval haute, avec deux mèches qui encadrent le visage"""
    rng = np.random.default_rng(seed); C = h.head_center(); J = h.J
    roots = h.scalp_points(n, lambda u: scalp_keep(u), seed)
    uT = np.array([0, .55, -.84]); uT = uT / np.linalg.norm(uT); T = C + uT * (h.head_r(uT[None])[0] + .2)
    strands = []
    for p in roots:
        u = p - C; k1 = 10; pts = [p + (u / np.linalg.norm(u)) * .01]
        for i in range(1, k1):
            t = i / (k1 - 1); d = slerp(u, uT, t)
            rr = h.head_r(d[None])[0] + .035 + .06 * t + .12 * t ** 3
            pts.append(C + d * rr + rng.normal(0, .005, 3))
        # queue : tombe dans le dos en s'évasant puis en s'affinant
        L = 3.0 + .7 * rng.random(); off = rng.normal(0, 1, 3) * np.array([.16, .05, .12]); k2 = 13
        for i in range(1, k2):
            t = i / (k2 - 1)
            spread = math.sin(math.pi * (.15 + .7 * t)) * 1.4
            pts.append(T + np.array([0, -L * t ** 1.05, -.55 * math.sin(math.pi * t * .6) - .1 * t]) + off * spread + rng.normal(0, .01, 3))
        strands.append(np.array(pts))
    hair = h.curves_obj(h.name + '_cheveux', strands, .00012, mat)
    # élastique
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.008, location=tuple(mh.to_bl(T)))
    tie = bpy.context.object; tie.name = h.name + '_elastique'; tie.data.materials.append(mh.simple_mat('elastique', (.9, .15, .4), .4))
    tie.rotation_euler = (math.radians(70), 0, 0); h.attach_to_bone(tie)
    return hair


def short_hair(h, mat, n=9000, seed=6):
    rng = np.random.default_rng(seed); C = h.head_center()
    nc = np.array([0, 1, -.35]); nc /= np.linalg.norm(nc)
    roots = h.scalp_points(n, lambda u: scalp_keep(u, front=.5) and u @ nc < .3, seed)
    strands = []
    for p in roots:
        u = (p - C) / np.linalg.norm(p - C); down = np.array([0, -1, 0]); tng = down - u * (u @ down)
        if np.linalg.norm(tng) < 1e-3: tng = np.array([0, 0, -1.])
        tng /= np.linalg.norm(tng); L = .1 + .06 * rng.random(); pts = []
        for i in range(5):
            t = i / 4; ang = t * 5 + rng.random() * 6
            pts.append(p + u * (.008 + .02 * t) + tng * L * t + np.cross(u, tng) * .015 * math.sin(ang))
        strands.append(np.array(pts))
    return h.curves_obj(h.name + '_cheveux', strands, .00013, mat)


def cap(h):
    """casquette bleue : calotte posée sur le crâne (bord bien net) + visière + bouton"""
    C = h.head_center(); n = np.array([0, 1, -.35]); n /= np.linalg.norm(n); lim = .11
    # repère dont le pôle est n : la coupe tombe pile sur un parallèle
    a = np.cross(n, [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
    NU, NV = 64, 26; vmax = math.acos(lim)
    verts, faces = [], []
    for j in range(NV + 1):
        th = vmax * j / NV
        for i in range(NU):
            ph = 2 * math.pi * i / NU
            d = n * math.cos(th) + (a * math.cos(ph) + b * math.sin(ph)) * math.sin(th)
            verts.append(C + d * (h.head_r(d[None])[0] + .03))
    for j in range(NV):
        for i in range(NU):
            faces.append([j * NU + i, j * NU + (i + 1) % NU, (j + 1) * NU + (i + 1) % NU, (j + 1) * NU + i])
    me = bpy.data.meshes.new('casquette'); me.from_pydata(mh.to_bl(np.array(verts)).tolist(), [], faces)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(h.name + '_casquette', me); bpy.context.scene.collection.objects.link(ob)
    blue = mh.fabric_mat('casquette', col=(.10, .30, .85), sheen=.5); me.materials.append(blue)
    sol = ob.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = .005; sol.offset = 1
    ob.modifiers.new('l', 'SUBSURF').render_levels = 2
    # visière : au bord avant de la calotte, vers l'avant
    ring = np.array(verts[-NU:]); fpt = ring[np.argmax(ring[:, 2])]; w = (ring[:, 0].max() - ring[:, 0].min()) * .1
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=1.0)
    for v in bm.verts: v.co.y = max(v.co.y, 0.0)
    me2 = bpy.data.meshes.new('visiere'); bm.to_mesh(me2); bm.free()
    vis = bpy.data.objects.new(h.name + '_visiere', me2); bpy.context.scene.collection.objects.link(vis)
    vis.scale = (w * .46, w * .5, 1); vis.location = tuple(mh.to_bl(fpt + np.array([0, .1, -.2])))
    vis.rotation_euler = (math.radians(-16), 0, math.radians(180))
    s2 = vis.modifiers.new('ep', 'SOLIDIFY'); s2.thickness = .007; me2.materials.append(blue)
    tp = C + n * (h.head_r(n[None])[0] + .03)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.009, location=tuple(mh.to_bl(tp)))
    bt = bpy.context.object; bt.name = h.name + '_bouton'; bt.data.materials.append(blue)
    for o in (ob, vis, bt): h.attach_to_bone(o)


S2 = .1


def build_cast():
    make_textures()
    lina = mh.Human(dict(name='Lina', layers=lina_layers, skin=(.90, .70, .58), lip=(.80, .42, .44),
        race={'asian': .5, 'caucasian': .5},
        targets=[('macrodetails/asian-female-young', .5), ('macrodetails/caucasian-female-young', .5),
                 ('macrodetails/height/female-young-averagemuscle-averageweight-maxheight', .12),
                 ('macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions', .7),
                 ('breast/female-young-averagemuscle-averageweight-maxcup-averagefirmness', .25),
                 ('macrodetails/universal-female-young-averagemuscle-minweight', .25)]))
    hm_l = mh.hair_mat('Lina_cheveux', melanin=.62, red=.85, rough=.3)
    ponytail(lina, hm_l); brows(lina, mh.hair_mat('Lina_sourcils', melanin=.85, red=.6), 0, .9)
    tidji = mh.Human(dict(name='Tidji', layers=tidji_layers, skin=(.55, .36, .25), lip=(.48, .28, .26),
        race={'african': 1},
        targets=[('macrodetails/african-male-child', .6), ('macrodetails/african-male-young', .4),
                 ('macrodetails/universal-male-young-averagemuscle-minweight', .3)]))
    hm_t = mh.hair_mat('Tidji_cheveux', melanin=.95, red=.2, rough=.45)
    short_hair(tidji, hm_t); brows(tidji, hm_t, 1, 1.1); cap(tidji)
    return lina, tidji
