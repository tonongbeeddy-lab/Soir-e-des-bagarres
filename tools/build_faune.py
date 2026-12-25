"""Animaux de « Gangster in Benin », sculptés dans Blender : volumes assemblés, remaillés, lissés puis peints par sommet.
Repère : x à gauche, y en haut, z vers l'avant, pieds à y = 0. Usage : python tools/build_faune.py <sortie> [noms]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
OUT = sys.argv[1]; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; pk = Pack()
FL, FR, HL, HR, OR, QU = 21, 22, 23, 24, 25, 26  # pattes, oreilles, queue : lus par le moteur pour l'animation
A3 = lambda *a: np.array(a, float)
def lisse(a, b, v): v = np.clip((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
def bruit(P, f, s=0):
    q = P * f + s; return (np.sin(q[:, 0] * 1.7 + np.sin(q[:, 1] * 2.3 + q[:, 2])) + np.sin(q[:, 1] * 2.1 + np.sin(q[:, 2] * 1.9 + q[:, 0])) + np.sin(q[:, 2] * 2.4 + np.sin(q[:, 0] * 2.7 - q[:, 1]))) / 3

class Corps:
    def __init__(s): s.g = Geo(); s.x = Geo(); s.bras = []
    def el(s, c, r, m=None):  # ellipsoïde
        s.g.lathe([(-math.cos(t) * r[2], 1e-3 + math.sin(t)) for t in np.linspace(0, math.pi, 15)], 20, 'z'); P = s.g.V[-1]; P[:, 0] *= r[0]; P[:, 1] *= r[1]
        if m is not None: P[:] = P @ np.asarray(m).T
        P += np.array(c, float); return s
    def tb(s, pts, k=5, plat=1):  # membre : points (x, y, z, rayon), courbe adoucie. plat = largeur / hauteur
        p = np.array(pts, float); q = []
        for i in range(len(p) - 1):
            a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
            for t in np.arange(k) / k: q.append(b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))))
        q.append(p[-1]); q = np.array(q); n0 = len(s.g.V); s.g.tube(q[:, :3], np.maximum(q[:, 3], .002), 14)
        if plat != 1: P = s.g.V[-1]; c = np.repeat(q[:, :3], 14, 0); P[:, 0] = c[:, 0] + (P[:, 0] - c[:, 0]) * plat
        for e in (0, -1): s.el(q[e][:3], [max(q[e][3], .002) * (plat if i == 0 else 1) for i in range(3)])
        return s
    def pattes(s, av, ar):
        for sg in (1, -1):
            for l in (av, ar): s.tb([(x * sg, y, z, r) for x, y, z, r in l])
        BRAS[:] = [av, ar]; return s
    def maille(s, vox, tri, smooth=8, deform=None):
        me = bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in np.concatenate(s.g.V)], [], [tuple(f) for f in s.g.F]); o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o)
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True
        l = o.modifiers.new('l', 'SMOOTH'); l.factor = .5; l.iterations = smooth
        dg = bpy.context.evaluated_depsgraph_get(); n = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tri / n); dg.update()
        m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.calc_loop_triangles(); P = np.array([v.co[:] for v in m.vertices]); F = np.array([t.vertices[:] for t in m.loop_triangles]); bpy.data.objects.remove(o)
        if deform: P = deform(P)
        return P, F

BRAS = []
def pres_patte(P):  # seulement ce qui touche l'axe d'une patte
    ok = np.zeros(len(P), bool)
    for l in BRAS:
        for a, b in zip(l[:-1], l[1:]):
            a, b = np.array(a), np.array(b); q = np.abs(P) * A3(1, 1, 0) + P * A3(0, 0, 1); d = b[:3] - a[:3]; t = np.clip((q - a[:3]) @ d / (d @ d), 0, 1); r = a[3] + (b[3] - a[3]) * t; ok |= np.linalg.norm(q - a[:3] - t[:, None] * d, axis=1) < r * 1.35 + .004
    return ok
def normales(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, i], n) for i in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

def sortie(nom, P, F, peint, extra=None, rough=.85, pat=None, meta=None, ao=22, dist=None):
    """peint(P, N) -> couleurs. pat : [(z limite avant/arrière, hauteur hanche)] pour marquer les pattes."""
    N = normales(P, F); C = np.clip(peint(P, N), 0, 1); H = P[:, 1].max(); code = np.zeros(len(P))
    if pat:
        zm, hip, dx = pat; w = (P[:, 1] < hip) & (np.abs(P[:, 0]) > dx) & pres_patte(P); code[w] = np.where(P[w, 2] > zm, np.where(P[w, 0] > 0, FL, FR), np.where(P[w, 0] > 0, HL, HR))
    # ombre des creux
    d = rnd.normal(size=(ao, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); D = dist or H * .4; bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F]); K = np.ones(len(P))
    for i in range(len(P)):
        o = Vector(P[i] + N[i] * H * .004); h = t = 0
        for q in d:
            c = q @ N[i]; q = q if c > 0 else -q; c = abs(c); t += c; r = bvh.ray_cast(o, Vector(q), D)
            if r[0] is not None: h += c * (1 - r[3] / D)
        K[i] = max(.42, 1 - h / t * .95)
    C *= K[:, None]; R = np.stack([np.full(len(P), rough), np.zeros(len(P)), np.zeros(len(P)), code], 1); I = F.reshape(-1)
    if extra and extra.n: p, n, c, r, i = bake(extra, sharp=1.0); I = np.concatenate([I, i + len(P)]); P, N, C, R = [np.concatenate(z) for z in ((P, p), (N, n), (C, c), (R, r))]
    lo, hi = P.min(0), P.max(0); sc = (hi - lo).max() / 65000
    pk.h[nom] = {'o': np.round(lo, 5).tolist(), 's': float(sc), 'pos': pk.put(np.round((P - lo) / sc).astype(np.uint16)), 'nrm': pk.put(np.round(N * 127).astype(np.int8)), 'col': pk.put(np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)),
                 'prp': pk.put(np.stack([R[:, 0] * 255, R[:, 1] * 255, R[:, 2] * 255, R[:, 3]], 1).round().astype(np.uint8)), 'idx': pk.put(I.astype(np.uint16 if len(P) < 65536 else np.uint32)), 'meta': meta or {}}
    print(nom, 'sommets', len(P), 'triangles', len(I) // 3, flush=True)

def yeux(x, c, r, col='#140d08'):
    for s in (1, -1): x.lathe([(-math.cos(t) * r, 1e-4 + math.sin(t) * r) for t in np.linspace(0, math.pi, 7)], 10, 'x', at=(s * c[0], c[1], c[2]), col=col, rough=.08)
def oreille(x, base, pts, ep, col, dedans=None, cre=.25):
    """Pavillon : contour (u, v) dans le plan base + u*U + v*V, creusé ; des deux côtés de la tête."""
    b, U, Vv = [np.array(q, float) for q in base]; W = np.cross(U, Vv); W /= np.linalg.norm(W); L = max(np.linalg.norm(U), np.linalg.norm(Vv)); c = np.mean(pts, 0)
    for s in (1, -1):
        def pose(l, dz): return [(b + U * u + Vv * v + W * dz) * A3(s, 1, 1) for u, v in l]
        n = len(pts); anneaux = [pose([c + (np.array(p) - c) * k for p in pts], L * cre * (k * k - 1) * .5) for k in (1, .7, .35)] + [pose([c], -L * cre * .5)]
        for dec, kk, inv in ((0, dedans or col, 0), (-ep, col, 1)):
            P = [q + W * A3(s, 1, 1) * dec for a in anneaux for q in a]; F = []
            for j in range(2): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
            F += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; F = [f[::-1] for f in F] if (inv ^ (s < 0)) else F; x.add(P, F, col=kk, rough=.9, em=OR)
def corne(x, pts, r0, col='#3a332b', n=8, rough=.5, pw=1):
    p = np.array(pts, float); q = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for t in np.arange(5) / 5: q.append(b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))))
    q.append(p[-1]); q = np.array(q)
    for s in (1, -1): x.tube(q * A3(s, 1, 1), [max(r0 * (1 - i / (len(q) - 1)) ** pw, r0 * .06) for i in range(len(q))], n, col=col, rough=rough)
def queue(x, pts, r, col, touffe=None):
    q = np.array([(*a, b) for a, b in zip(pts, r)], float); t = np.linspace(0, len(q) - 1, len(q) * 4); i = np.clip(t.astype(int), 0, len(q) - 2); f = (t - i)[:, None]; g = np.gradient(q, axis=0); q = q[i] * (2 * f ** 3 - 3 * f ** 2 + 1) + g[i] * (f ** 3 - 2 * f ** 2 + f) + q[i + 1] * (3 * f ** 2 - 2 * f ** 3) + g[i + 1] * (f ** 3 - f ** 2)
    x.tube(q[:, :3], np.maximum(q[:, 3], .001), 8, col=col, rough=.9, em=QU)
    if touffe: c, l, rr, k = touffe; x.tube([(c[0], c[1] + l * .1, c[2]), (c[0], c[1] - l * .3, c[2]), (c[0], c[1] - l, c[2])], [rr * .5, rr, rr * .15], 8, col=k, rough=1, em=QU)
def sabots(x, pts, r, h, col='#2a241e'):
    for i, (px, pz) in enumerate(pts):
        for s in (1, -1): x.cyl((s * px, 0, pz + r * .15), (s * px, h, pz), r * 1.08, r * .92, n=10, col=col, rough=.6, em=[[FL, FR], [HL, HR]][i][s < 0])
H = hexc
def melange(P, a, b, k): return np.array(a)[None] * (1 - k[:, None]) + np.array(b)[None] * k[:, None]
def robe(dos, ventre, y0, y1, pied=None, yp=0, gr=.10, fr=9):
    def f(P, N):
        c = melange(P, H(ventre), H(dos), np.clip(lisse(y0, y1, P[:, 1]) + .25 * lisse(-.2, .8, N[:, 1]), 0, 1))
        if pied: k = 1 - lisse(yp * .6, yp, P[:, 1]); c = c * (1 - k[:, None]) + H(pied)[None] * k[:, None]
        return c * (1 + gr * bruit(P, fr))[:, None]
    return f
def teinte(c, P, centre, r, col, dur=.3):
    d = np.linalg.norm((P - np.array(centre)) / np.array(r), axis=1); k = 1 - lisse(1 - dur, 1, d); return c * (1 - k[:, None]) + H(col)[None] * k[:, None]

# ================================================================= savane
def elephant():
    c = Corps(); c.el((0, 2.05, -.95), (.80, .95, .95)); c.el((0, 1.98, -.1), (.92, 1.0, 1.15)); c.el((0, 2.15, .85), (.78, .92, .85)); c.el((0, 2.62, 1.75), (.46, .62, .55)); c.el((0, 2.95, 1.72), (.40, .32, .42)); c.tb([(0, 2.4, 1.0, .60), (0, 2.55, 1.5, .50)])
    c.tb([(0, 2.55, 2.05, .33), (0, 2.18, 2.38, .27), (0, 1.55, 2.55, .20), (0, .92, 2.55, .145), (0, .45, 2.62, .105), (0, .27, 2.82, .085)], 6)
    for s in (1, -1): c.el((s * .30, 2.38, 1.98), (.16, .22, .26)); c.el((s * .27, 2.8, 2.08), (.14, .12, .15))
    c.tb([(0, 2.08, 1.85, .20), (0, 1.90, 2.12, .11)]); c.pattes([(.48, 1.75, .92, .40), (.50, 1.05, .92, .29), (.50, .45, .90, .25), (.50, .12, .92, .29)], [(.46, 1.75, -1.05, .48), (.48, 1.02, -.92, .31), (.48, .5, -1.05, .24), (.48, .12, -1.0, .28)])
    def rides(P): N = normales(P, F0); k = np.sin(P[:, 1] * 46 + 3 * np.sin(P[:, 2] * 5)) * lisse(2.1, 2.5, P[:, 2]) * .012 + bruit(P, 9) * .012; return P + N * k[:, None]
    P, F0 = c.maille(.045, 7200); P = rides(P); x = c.x
    oreille(x, ((.40, 2.55, 1.52), (.82, .12, -.62), (-.05, 1.0, .05)), [(0, .42), (.35, .58), (.75, .52), (1.05, .2), (1.08, -.25), (.88, -.72), (.6, -1.02), (.36, -.92), (.15, -.5), (0, -.15)], .03, '#6b625c', '#7d6d66', .20)
    for s in (1, -1): x.tube([(s * .24, 2.22, 2.12), (s * .32, 1.86, 2.42), (s * .36, 1.62, 2.78), (s * .33, 1.60, 3.12)], [.075, .070, .052, .012], 12, col='#e6dcc2', rough=.3)
    yeux(x, (.405, 2.70, 2.10), .045); queue(x, [(0, 2.35, -1.82), (0, 1.9, -2.0), (0, 1.35, -1.98)], [.07, .05, .03], '#6b625c', ((0, 1.3, -1.98), .35, .05, '#241f1c'))
    for i, z in enumerate((1.17, -.76)):
        for s in (1, -1):
            for q in (-.13, 0, .13): x.box((s * .5 + q, .09, z - abs(q) * .3), (.10, .10, .05), .02, 2, col='#b7aa95', rough=.6, em=[[FL, FR], [HL, HR]][i][s < 0])
    def p(P, N): c = robe('#7a706a', '#665b54', .8, 2.6, '#5d4a3c', .8, .13, 7)(P, N); return teinte(c, P, (0, 2.3, 2.3), (.5, .35, .5), '#80706a', .8)
    sortie('elephant', P, F0, p, x, .95, (0, 1.6, .18), dict(hanche=1.75, genou=.85, zav=.92, zar=-1.0, cou=[2.45, 1.35, 0, 1.3], pas=2.6, ray=1.5, h=3.4))
def girafe():
    c = Corps(); c.el((0, 2.35, -.62), (.40, .50, .52)); c.el((0, 2.42, 0), (.45, .55, .72)); c.el((0, 2.62, .55), (.40, .60, .50)); c.tb([(0, 2.75, .62, .42), (0, 3.25, .92, .29), (0, 3.9, 1.18, .21), (0, 4.55, 1.40, .165), (0, 5.02, 1.55, .155)], 6, .8)
    c.tb([(0, 5.08, 1.55, .175), (0, 5.02, 1.80, .150), (0, 4.86, 2.08, .100), (0, 4.78, 2.22, .088)], 5, .82); c.el((0, 4.93, 1.82), (.075, .10, .22)); c.pattes([(.21, 2.30, .55, .22), (.20, 1.62, .55, .125), (.19, 1.18, .55, .115), (.19, .62, .53, .062), (.19, .22, .55, .068), (.19, .08, .57, .085)], [(.21, 2.20, -.68, .28), (.21, 1.60, -.55, .155), (.20, 1.12, -.78, .095), (.20, .6, -.74, .060), (.20, .22, -.70, .068), (.20, .08, -.68, .085)])
    P, F = c.maille(.026, 7600); x = c.x; oreille(x, ((.10, 5.14, 1.46), (.25, .05, -.09), (.0, .08, .05)), [(0, 0), (.3, .8), (.7, .7), (1.05, .1), (.7, -.65), (.3, -.7)], .012, '#c49a63', '#ead9b8', .3)
    for s in (1, -1): x.tube([(s * .07, 5.18, 1.56), (s * .085, 5.40, 1.50)], [.032, .026], 8, col='#a98256', rough=.9); x.lathe([(-.02, .001), (-.01, .036), (.03, .036), (.045, .001)], 8, 'y', at=(s * .086, 5.41, 1.498), col='#241812', rough=.95)
    yeux(x, (.128, 5.06, 1.72), .032); x.tube([(0, 3.05, .55), (0, 3.7, .92), (0, 4.4, 1.17), (0, 5.1, 1.38)], [.02, .035, .035, .02], 6, col='#6b4526', rough=1); queue(x, [(0, 2.6, -1.05), (0, 2.2, -1.18), (0, 1.7, -1.16)], [.045, .03, .02], '#b88d57', ((0, 1.68, -1.16), .55, .045, '#1d1511')); sabots(x, [(.19, .575), (.20, -.68)], .085, .09)
    def p(P, N): c = robe('#dcc197', '#eadcc0', 1.2, 2.6, '#e9dcc2', 1.0, .05, 8)(P, N); c = teinte(c, P, (0, 4.8, 2.2), (.16, .14, .2), '#8d6f55', .6); return c
    sortie('girafe', P, F, p, x, .85, (0, 2.1, .06), dict(hanche=2.25, genou=1.15, zav=.55, zar=-.70, cou=[2.8, .62, .85, 2.6], pas=2.5, ray=.9, h=5.5, motif=1))
def lion(n='lion', male=1):
    c = Corps(); c.el((0, .88, -.55), (.205, .235, .30)); c.el((0, .86, -.05), (.205, .235, .50)); c.el((0, .90, .42), (.215, .275, .32)); c.tb([(0, .96, .5, .20), (0, 1.09, .82, .165)]); c.el((0, 1.17, .98), (.155, .160, .175)); c.tb([(0, 1.13, 1.06, .112), (0, 1.09, 1.22, .092)], 4, 1.08); c.el((0, 1.035, 1.14), (.074, .050, .105))
    for s in (1, -1): c.el((s * .050, 1.072, 1.225), (.052, .050, .055)); c.el((s * .098, 1.20, 1.05), (.055, .050, .065))
    c.pattes([(.125, .82, .46, .125), (.135, .50, .46, .078), (.13, .22, .48, .056), (.13, .055, .50, .062), (.13, .045, .57, .058)], [(.13, .84, -.58, .165), (.14, .52, -.46, .098), (.13, .30, -.66, .054), (.13, .10, -.62, .050), (.13, .045, -.54, .058)])
    P, F = c.maille(.0125, 6800, 6); x = c.x; oreille(x, ((.075, 1.27, .93), (.075, .03, -.02), (-.01, .085, -.01)), [(-.5, -.3), (-.4, .6), (0, 1), (.5, .8), (.7, .2), (.5, -.4)], .008, '#b98a55', '#ddc3a0', .35); yeux(x, (.074, 1.195, 1.142), .018, '#6b4a14')
    x.el = None; x.lathe([(-.02, .004), (0, .026), (.014, .004)], 8, 'z', at=(0, 1.118, 1.290), col='#33211c', rough=.4)
    if male:
        rng = np.random.default_rng(3)
        for i in range(620):
            a = rng.uniform(0, 6.283); t = (i / 620) ** .8; bas = max(0, -math.sin(a)); R = .150 + .075 * t + .03 * bas; cz = .985 - t * .46; cy = 1.145 - t * .13 - .05 * bas; e = A3(math.cos(a), math.sin(a), 0); b = e * R * A3(1, 1.06, 0) + A3(0, cy, cz); d = e * (.9 - .5 * t) + A3(0, -.42 - .25 * bas, -.50 - .4 * t); d /= np.linalg.norm(d); l = rng.uniform(.12, .19) * (1 + .5 * bas)
            x.tube([b - d * .03, b + d * l * .45 + e * .02, b + d * l + A3(0, -.035, 0)], [.036, .034, .004], 5, col=['#7a4b22', '#5a3518', '#8f5f2e', '#46290f', '#6b4020'][rng.integers(5)] if t < .72 else ['#3a2210', '#4d2e16', '#2c1a0d'][rng.integers(3)], rough=1)
    queue(x, [(0, 1.0, -.82), (0, .8, -1.0), (0, .5, -1.08), (0, .32, -1.2)], [.035, .025, .02, .018], '#b98a55', ((0, .33, -1.2), .13, .035, '#3b2212'))
    def p(P, N): c = robe('#b98c58', '#dcc29a', .35, 1.0, None, 0, .07, 16)(P, N); return teinte(c, P, (0, 1.05, 1.2), (.09, .06, .1), '#e6d5b8', .5)
    sortie(n, P, F, p, x, .88, (0, .74, .03), dict(hanche=.82, genou=.42, zav=.46, zar=-.56, cou=[.98, .55, 0, .6], pas=1.25, ray=.55, h=1.4))
def equide(n, dos, ventre, motif=0, cri=1, k=1, xt=None):
    c = Corps(); c.el((0, 1.02, -.52), (.24, .27, .32)); c.el((0, .98, -.05), (.255, .28, .50)); c.el((0, 1.04, .42), (.225, .29, .30)); c.tb([(0, 1.12, .48, .22), (0, 1.36, .78, .145), (0, 1.55, .97, .115)], 6, .72); c.tb([(0, 1.60, 1.0, .118), (0, 1.48, 1.17, .092), (0, 1.33, 1.35, .062), (0, 1.29, 1.41, .062)], 5, .78); c.el((0, 1.50, 1.07), (.062, .10, .11))
    c.pattes([(.13, .95, .45, .125), (.13, .66, .46, .072), (.125, .42, .46, .052), (.125, .18, .45, .032), (.125, .07, .48, .042)], [(.13, .98, -.58, .17), (.14, .68, -.50, .092), (.13, .44, -.66, .052), (.125, .2, -.62, .034), (.125, .07, -.59, .042)])
    P, F = c.maille(.0135, 6200, 6); x = c.x; oreille(x, ((.055, 1.68, .95), (.055, .02, .0), (.012, .15, -.02)), [(-.5, 0), (-.55, .6), (0, 1.1), (.55, .6), (.5, 0)], .006, ventre, '#3a2f28', .4); yeux(x, (.086, 1.56, 1.09), .019)
    if cri:
        for i in range(26): t = i / 25; z = .42 + t * .52; y = 1.30 + t * .42; x.box((0, y + .045, z), (.030, .15, .035), .006, 1, col='#1b1613' if i % 3 else '#e8e0d2', rough=1, m=None)
    queue(x, [(0, 1.15, -.82), (0, .95, -.93), (0, .72, -.95)], [.03, .022, .018], ventre, ((0, .74, -.95), .34, .035, '#1c1613')); sabots(x, [(.125, .485), (.125, -.585)], .046, .055, '#1b1714')
    def p(P, N): c = robe(dos, ventre, .55, 1.0, None, 0, .04, 14)(P, N); return teinte(c, P, (0, 1.28, 1.42), (.09, .1, .12), '#241c18', .5)
    sortie(n, P, F, p, x, .8, (0, .88, .03), dict(hanche=.95, genou=.43, zav=.45, zar=-.58, cou=[1.15, .5, .55, .8], pas=1.5, ray=.6, h=1.75, motif=motif))
def antilope():
    c = Corps(); c.el((0, .82, -.36), (.155, .185, .23)); c.el((0, .79, -.02), (.165, .19, .36)); c.el((0, .84, .30), (.15, .195, .21)); c.tb([(0, .90, .34, .145), (0, 1.10, .54, .085), (0, 1.28, .66, .070)], 6, .78); c.tb([(0, 1.33, .69, .076), (0, 1.27, .82, .058), (0, 1.19, .94, .036)], 5, .82)
    c.pattes([(.085, .78, .32, .080), (.085, .55, .32, .046), (.08, .36, .32, .030), (.08, .14, .31, .019), (.08, .05, .33, .025)], [(.09, .82, -.40, .115), (.09, .58, -.34, .062), (.085, .38, -.47, .031), (.08, .15, -.44, .020), (.08, .05, -.42, .025)])
    P, F = c.maille(.0098, 5200, 5); x = c.x; oreille(x, ((.05, 1.38, .64), (.085, .06, -.03), (-.02, .05, .02)), [(-.1, -.4), (.1, .6), (.6, .8), (1.3, .3), (.8, -.4), (.3, -.6)], .005, '#a8713c', '#ead9c0', .35); yeux(x, (.058, 1.345, .745), .017); corne(x, [(.03, 1.385, .67), (.055, 1.52, .60), (.10, 1.66, .56), (.085, 1.80, .60)], .017, '#2c2520', 8, .6, .7); queue(x, [(0, .92, -.56), (0, .80, -.64), (0, .68, -.63)], [.022, .02, .008], '#5b3518'); sabots(x, [(.08, .335), (.08, -.415)], .025, .035, '#17120f')
    def p(P, N): c = robe('#b0733a', '#f1e6d4', .66, .80, None, 0, .05, 18)(P, N); k = np.exp(-((P[:, 1] - .755) / .03) ** 2) * (np.abs(P[:, 2]) < .32) * (np.abs(N[:, 0]) > .3); return c * (1 - .75 * k[:, None])
    sortie('antilope', P, F, p, x, .82, (0, .72, .02), dict(hanche=.78, genou=.36, zav=.32, zar=-.40, cou=[.92, .36, .7, .6], pas=1.2, ray=.4, h=1.4))
def buffle():
    c = Corps(); c.el((0, 1.12, -.70), (.36, .40, .42)); c.el((0, 1.05, -.05), (.42, .46, .70)); c.el((0, 1.18, .55), (.38, .48, .45)); c.tb([(0, 1.2, .7, .34), (0, 1.22, 1.08, .22)]); c.tb([(0, 1.26, 1.14, .185), (0, 1.12, 1.36, .15), (0, .98, 1.55, .115)], 5, .95); c.el((0, .96, 1.58), (.125, .10, .09)); c.el((0, .92, .9), (.10, .22, .3))
    c.pattes([(.23, 1.0, .58, .20), (.23, .66, .58, .12), (.22, .4, .58, .085), (.22, .16, .57, .062), (.22, .07, .59, .080)], [(.22, 1.02, -.76, .25), (.23, .68, -.66, .15), (.22, .42, -.82, .085), (.22, .17, -.78, .062), (.22, .07, -.76, .080)])
    P, F = c.maille(.020, 6000, 6); x = c.x; oreille(x, ((.17, 1.24, 1.10), (.24, -.08, -.04), (0, .09, .03)), [(-.1, -.5), (.1, .6), (.6, .9), (1.1, .1), (.7, -.8), (.3, -.9)], .012, '#2a211d', '#4a3a31', .35); yeux(x, (.158, 1.22, 1.27), .024); corne(x, [(.02, 1.42, 1.13), (.20, 1.44, 1.10), (.42, 1.30, 1.04), (.56, 1.34, 1.02), (.55, 1.54, 1.04)], .088, '#5d564c', 10, .55, .8); queue(x, [(0, 1.35, -1.10), (0, 1.05, -1.2), (0, .75, -1.18)], [.035, .025, .02], '#2a211d', ((0, .75, -1.18), .22, .035, '#110d0b')); sabots(x, [(.22, .59), (.22, -.76)], .078, .075)
    sortie("bovin", P, F, robe('#332823', '#4a3a30', .4, 1.2, '#2a201b', .4, .12, 10), x, .8, (0, .92, .05), dict(hanche=1.0, genou=.42, zav=.58, zar=-.76, cou=[1.2, .75, 0, .8], pas=1.5, ray=.85, h=1.6))
def phacochere():
    c = Corps(); c.el((0, .50, -.30), (.17, .19, .24)); c.el((0, .50, .05), (.185, .20, .36)); c.el((0, .52, .32), (.17, .20, .22)); c.tb([(0, .54, .42, .165), (0, .54, .62, .13), (0, .46, .80, .098), (0, .39, .95, .070)], 5, 1.05); c.el((0, .385, .97), (.066, .055, .035)); [c.el((s * .12, .47, .70), (.04, .04, .045)) for s in (1, -1)]
    c.pattes([(.10, .45, .32, .085), (.10, .28, .32, .050), (.10, .12, .32, .032), (.10, .04, .335, .036)], [(.10, .46, -.36, .11), (.10, .30, -.30, .062), (.10, .14, -.38, .032), (.10, .04, -.355, .036)])
    P, F = c.maille(.0105, 4200, 5); x = c.x; oreille(x, ((.075, .64, .55), (.05, .03, -.03), (-.01, .10, .0)), [(-.4, -.2), (-.4, .6), (.1, 1.05), (.6, .5), (.5, -.2)], .006, '#5a4536', '#8a6a55', .35); yeux(x, (.085, .59, .67), .014); corne(x, [(.075, .41, .88), (.15, .43, .92), (.165, .52, .90), (.12, .57, .885)], .018, '#ece2ca', 8, .35, .7)
    [x.tube([(q, .66 + .02 * math.sin(i), .45 - i * .035), (q * 2, .74, .41 - i * .04), (q * 3.5, .72, .36 - i * .04)], [.012, .010, .002], 4, col='#2c1e15', rough=1) for i in range(16) for q in (.012, -.012)]; queue(x, [(0, .60, -.53), (0, .74, -.58), (0, .90, -.58)], [.014, .011, .010], '#5a4536', ((0, .97, -.58), .10, .018, '#241811')); sabots(x, [(.10, .335), (.10, -.355)], .034, .035)
    sortie('phacochere', P, F, robe('#6b5140', '#8a705c', .25, .6, None, 0, .13, 20), x, .92, (0, .42, .02), dict(hanche=.46, genou=.18, zav=.32, zar=-.36, cou=[.55, .4, 0, .5], pas=.75, ray=.4, h=.8))
def hippo():
    c = Corps(); c.el((0, .92, -.85), (.60, .62, .62)); c.el((0, .88, 0), (.70, .68, 1.0)); c.el((0, .95, .85), (.58, .62, .6)); c.tb([(0, 1.02, 1.0, .52), (0, 1.05, 1.5, .40)]); c.tb([(0, 1.08, 1.55, .37), (0, .98, 1.95, .29), (0, .88, 2.25, .30)], 5, 1.0); c.el((0, .88, 2.38), (.40, .27, .24)); c.el((0, .74, 2.12), (.32, .14, .42))
    for s in (1, -1): c.el((s * .17, 1.12, 2.44), (.10, .09, .11)); c.el((s * .21, 1.36, 1.68), (.09, .10, .11))
    c.pattes([(.36, .65, .85, .27), (.37, .36, .86, .19), (.37, .10, .90, .20)], [(.36, .65, -.92, .32), (.37, .36, -.88, .20), (.37, .10, -.84, .20)]); P, F = c.maille(.030, 5600, 7); x = c.x; oreille(x, ((.24, 1.42, 1.48), (.10, .05, .0), (.0, .11, .0)), [(-.4, -.2), (-.3, .7), (.2, 1), (.7, .6), (.5, -.2)], .014, '#6d5650', '#b98a80', .35); yeux(x, (.275, 1.40, 1.74), .032); [x.lathe([(-.03, .001), (0, .035), (.012, .001)], 8, 'z', at=(s * .17, 1.175, 2.51), col='#1c1312', rough=.5) for s in (1, -1)]; queue(x, [(0, 1.05, -1.45), (0, .8, -1.53), (0, .62, -1.5)], [.06, .04, .015], '#5d4a46')
    def p(P, N): c = robe('#65524d', '#a87f74', .3, 1.05, None, 0, .10, 8)(P, N); c = teinte(c, P, (0, .75, 2.2), (.55, .30, .55), '#a37a6e', .7); return c
    sortie('hippo', P, F, p, x, .38, (0, .5, .08), dict(hanche=.62, genou=.3, zav=.86, zar=-.88, cou=[1.02, 1.15, 0, 1.0], pas=1.3, ray=1.2, h=1.6, eau=.95))
def croco():
    c = Corps(); c.tb([(0, .30, 1.0, .19), (0, .32, .5, .27), (0, .32, -.2, .30), (0, .30, -.9, .23), (0, .24, -1.7, .14), (0, .17, -2.5, .070), (0, .13, -3.1, .025)], 6, 1.25); c.tb([(0, .31, 1.0, .185), (0, .32, 1.35, .165), (0, .285, 1.65, .105), (0, .26, 2.0, .075), (0, .255, 2.28, .068)], 6, 1.35)
    for s in (1, -1): c.el((s * .095, .435, 1.44), (.055, .055, .075)); c.el((s * .045, .335, 2.27), (.035, .03, .045))
    for i, z in enumerate((.72, -.72)): [c.tb([(s * .22, .30, z, .10), (s * .46, .26, z + (.02 if i == 0 else -.05), .070), (s * .52, .09, z + .10, .050), (s * .56, .045, z + .22, .055)]) for s in (1, -1)]
    P, F = c.maille(.018, 6200, 4); x = c.x; yeux(x, (.125, .455, 1.47), .020, '#b08a1e')
    for i in range(26):
        z = .95 - i * .145; r = np.interp(-z, [-1, .2, .9, 1.7, 2.5, 3.1], [.19, .30, .23, .14, .07, .02]); y = np.interp(-z, [-1, .2, .9, 1.7, 2.5, 3.1], [.30, .32, .30, .24, .17, .13]) + r * .93; h = .05 if z > -1 else .085 if z < -1.4 else .06; w = [.17, .06] if z > -1.2 else [.02 + .05 * max(0, z + 2.2)]
        for q in w:
            for s in ((1, -1) if q > .01 else (1,)): yy = y - (q / (r * 1.25)) ** 2 * r * .4; x.add([(s * q - .025, yy - .01, z + .05), (s * q + .025, yy - .01, z + .05), (s * q, yy - .01, z - .06), (s * q, yy + h, z - .045)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], col='#3d3f2a', rough=.7)
    for s in (1, -1):
        for i in range(13): z = 1.62 + i * .052; q = np.interp(z, [1.6, 2.0, 2.3], [.145, .10, .088]); x.cyl((s * q, .262, z), (s * (q + .008), .215 if i % 2 else .305, z), .010, .001, n=4, col='#efe7d0', rough=.35)
    def p(P, N): c = robe('#555536', '#b9b184', .12, .34, None, 0, .10, 14)(P, N); b = np.sin(P[:, 2] * 9 + bruit(P, 6)) * lisse(.2, .4, P[:, 1]); s = np.maximum(np.sin(P[:, 2] * 62) * np.sin(P[:, 0] * 58), 0); return c * (1 - .20 * lisse(.2, .8, b) - .16 * s)[:, None]
    sortie('croco', P, F, p, x, .5, (0, .28, .30), dict(hanche=.30, genou=.15, zav=.72, zar=-.72, cou=[.3, 1.0, 0, .9], pas=.8, ray=1.2, h=.5, eau=.30, onde=1))

# ================================================================= ville
def chien():
    c = Corps(); c.el((0, .455, -.20), (.082, .098, .125)); c.el((0, .44, .0), (.085, .10, .20)); c.el((0, .455, .17), (.092, .125, .14)); c.tb([(0, .49, .20, .085), (0, .58, .31, .064)]); c.el((0, .635, .375), (.064, .064, .076)); c.tb([(0, .615, .42, .042), (0, .60, .515, .029)], 4, .95); c.el((0, .590, .485), (.024, .018, .045))
    c.pattes([(.055, .42, .19, .055), (.058, .27, .185, .032), (.056, .12, .20, .022), (.056, .028, .215, .026)], [(.056, .43, -.22, .068), (.058, .28, -.17, .040), (.056, .16, -.27, .022), (.056, .028, -.235, .026)])
    P, F = c.maille(.0055, 4600, 4); x = c.x; oreille(x, ((.040, .675, .355), (.030, .004, -.006), (.006, .075, .004)), [(-.6, 0), (-.5, .6), (.1, 1.05), (.6, .5), (.6, 0)], .004, '#a8703a', '#d8b48c', .4); yeux(x, (.038, .652, .435), .0095); x.lathe([(-.012, .002), (0, .014), (.010, .002)], 8, 'z', at=(0, .615, .541), col='#14100e', rough=.25); queue(x, [(0, .52, -.31), (0, .60, -.38), (0, .69, -.37), (0, .73, -.31)], [.024, .021, .017, .008], '#b07a42')
    def p(P, N): c = robe('#b8803f', '#e9d6b4', .28, .48, '#efe2c9', .16, .07, 34)(P, N); return teinte(c, P, (0, .592, .50), (.05, .035, .07), '#5c3a1e', .7)
    sortie('chien', P, F, p, x, .9, (0, .38, .012), dict(hanche=.42, genou=.18, zav=.19, zar=-.22, cou=[.50, .2, .4, .28], pas=.62, ray=.28, h=.75))
def chat():
    c = Corps(); c.el((0, .235, -.125), (.052, .058, .075)); c.el((0, .235, .0), (.050, .056, .125)); c.el((0, .238, .10), (.048, .060, .075)); c.tb([(0, .252, .13, .044), (0, .288, .185, .036)]); c.el((0, .312, .215), (.044, .040, .046)); c.el((0, .300, .250), (.021, .016, .020)); c.pattes([(.030, .22, .105, .030), (.030, .13, .105, .017), (.030, .06, .110, .012), (.030, .016, .122, .015)], [(.032, .225, -.13, .040), (.033, .14, -.10, .022), (.030, .08, -.155, .012), (.030, .016, -.132, .015)])
    P, F = c.maille(.0031, 3800, 4); x = c.x; oreille(x, ((.028, .342, .205), (.017, .0, -.003), (.004, .040, -.002)), [(-.9, 0), (-.5, .55), (.15, 1.1), (.6, .55), (.9, 0)], .003, '#8d8274', '#d9a79a', .35); yeux(x, (.0195, .318, .2505), .0072, '#7fa02a'); yeux(x, (.0215, .318, .2555), .0030); x.lathe([(-.004, .001), (0, .0055), (.003, .001)], 6, 'z', at=(0, .306, .270), col='#c9837a', rough=.4)
    [x.tube([(s * .013, .300, .262), (s * .055, .302 + j * .008, .258)], [.0007, .0003], 3, col='#f2efe8', rough=.5) for s in (1, -1) for j in (-1, 0, 1)]; queue(x, [(0, .262, -.19), (0, .30, -.25), (0, .37, -.285), (0, .435, -.27), (0, .46, -.235)], [.014, .013, .012, .011, .006], '#857a6d')
    def p(P, N): c = robe('#94897b', '#ece6da', .17, .235, '#efe9de', .045, .05, 60)(P, N); k = lisse(.1, .6, np.sin(P[:, 2] * 92 + 2 * bruit(P, 24))) * lisse(.19, .25, P[:, 1]); return c * (1 - .48 * k[:, None])
    sortie('chat', P, F, p, x, .9, (0, .20, .006), dict(hanche=.21, genou=.09, zav=.105, zar=-.13, cou=[.255, .12, .3, .14], pas=.36, ray=.17, h=.4))
def chevre():
    c = Corps(); c.el((0, .53, -.26), (.115, .125, .17)); c.el((0, .505, 0), (.135, .145, .27)); c.el((0, .54, .22), (.112, .135, .16)); c.tb([(0, .60, .25, .10), (0, .75, .38, .068), (0, .81, .43, .062)], 5, .8); c.tb([(0, .83, .44, .062), (0, .775, .55, .046), (0, .735, .62, .032)], 5, .85)
    c.pattes([(.07, .50, .22, .062), (.07, .33, .22, .036), (.066, .2, .22, .026), (.066, .08, .215, .018), (.066, .03, .225, .023)], [(.07, .52, -.28, .080), (.07, .35, -.24, .046), (.066, .22, -.33, .026), (.066, .09, -.31, .018), (.066, .03, -.295, .023)]); P, F = c.maille(.0075, 4000, 5); x = c.x; oreille(x, ((.05, .845, .43), (.095, -.035, -.01), (0, .035, .01)), [(-.1, -.5), (.1, .7), (.6, .9), (1.1, 0), (.6, -.9), (.2, -.9)], .005, '#5d3a22', '#c49a80', .35); yeux(x, (.044, .845, .50), .011, '#8a6a20'); corne(x, [(.022, .885, .44), (.03, .955, .41), (.045, 1.0, .345)], .013, '#4a4036', 8, .6, .8); x.tube([(0, .715, .585), (0, .655, .585), (0, .61, .575)], [.018, .014, .002], 6, col='#efe6d6', rough=1); queue(x, [(0, .62, -.41), (0, .68, -.46), (0, .665, -.50)], [.018, .016, .006], '#f0e8d8'); sabots(x, [(.066, .23), (.066, -.29)], .024, .03)
    def p(P, N): c = np.tile(H('#efe7d8'), (len(P), 1)); k = lisse(-.05, .12, bruit(P, 5, 1.3) + .3 * (P[:, 2] - .25) / .3); return (c * (1 - k[:, None]) + H('#6b4123')[None] * k[:, None]) * (1 + .06 * bruit(P, 30))[:, None]
    sortie('chevre', P, F, p, x, .92, (0, .45, .015), dict(hanche=.50, genou=.22, zav=.22, zar=-.28, cou=[.62, .27, .6, .32], pas=.7, ray=.32, h=.95))
def poule():
    c = Corps(); c.el((0, .205, -.01), (.062, .066, .095)); c.tb([(0, .225, .05, .046), (0, .295, .085, .026), (0, .325, .095, .024)]); c.el((0, .335, .102), (.023, .023, .027)); c.tb([(0, .225, -.08, .035), (0, .285, -.14, .026), (0, .31, -.165, .010)], 4, .5); [c.el((s * .055, .21, -.015), (.016, .042, .075)) for s in (1, -1)]
    P, F = c.maille(.0046, 1900, 3); x = c.x; yeux(x, (.020, .340, .113), .0045, '#c0701a'); x.cyl((0, .331, .124), (0, .324, .150), .008, .001, n=6, col='#d99a2a', rough=.5); [x.lathe([(-.014, .001), (0, .010), (.014, .001)], 6, 'y', at=(0, .366 - abs(q) * .3, .10 + q), col='#c41f1a', rough=.6) for q in (-.018, -.003, .012, .024)]; [x.lathe([(-.012, .001), (0, .006), (.010, .001)], 6, 'y', at=(s * .007, .308, .125), col='#c41f1a', rough=.6) for s in (1, -1)]
    for s, k in ((1, HL), (-1, HR)): x.cyl((s * .026, .155, .0), (s * .026, .012, .005), .0065, n=5, col='#d9a53a', rough=.6, em=k); [x.cyl((s * .026, .008, .005), (s * .026 + a, .004, .045 - abs(a) * .3), .0045, .002, n=4, col='#d9a53a', rough=.6, em=k) for a in (-.02, 0, .02)]
    def p(P, N): c = robe('#a8501f', '#c9772f', .16, .26, None, 0, .16, 60)(P, N); c = teinte(c, P, (0, .30, -.16), (.04, .06, .08), '#15231d', .5); return teinte(c, P, (0, .30, .09), (.04, .06, .05), '#d9902f', .5)
    sortie('poule', P, F, p, x, .8, None, dict(hanche=.15, genou=.08, zav=.1, zar=.0, cou=[.24, .06, .9, .12], pas=.22, ray=.12, h=.38))

# ================================================================= mer
def baleine():
    c = Corps(); c.tb([(0, 0, 6.2, .35), (0, -.12, 5.2, 1.0), (0, -.15, 3.4, 1.55), (0, -.05, 1.0, 1.72), (0, .05, -1.6, 1.32), (0, .12, -3.8, .72), (0, .15, -5.6, .30), (0, .15, -6.4, .18)], 7, 1.05)
    for s in (1, -1): c.tb([(s * 1.2, -.7, 2.2, .34), (s * 2.6, -1.35, 1.5, .26), (s * 4.0, -1.75, .5, .17), (s * 4.7, -1.8, -.2, .06)], 6); c.tb([(0, .15, -6.2, .20), (s * .9, .17, -6.7, .15), (s * 1.9, .2, -7.3, .05)], 5); c.tb([(0, .15, -6.35, .18), (s * .5, .16, -6.9, .10), (s * 1.6, .18, -7.35, .04)], 5)
    c.tb([(0, 1.35, -1.6, .20), (0, 1.62, -2.1, .14), (0, 1.68, -2.45, .04)])
    def d(P): k = lisse(-.1, -.7, P[:, 1]) * lisse(-1.5, .5, P[:, 2]) * (np.abs(P[:, 0]) < 1.5) * np.sin(np.arctan2(P[:, 0], -P[:, 1] + .2) * 34); r = np.hypot(P[:, 0], P[:, 1]); return P * (1 + np.stack([k, k, k * 0], 1) * .018)
    P, F = c.maille(.075, 8200, 6, d); x = c.x; yeux(x, (1.33, -.45, 3.7), .09); [x.lathe([(0, .09), (.05, .06), (.07, .001)], 6, 'y', at=(math.sin(i * 2.4) * .5, .86 + .07 * math.cos(i), 4.4 + (i % 5) * .28), col='#4a5057', rough=.7) for i in range(16)]
    def p(P, N): c = robe('#2f3a44', '#c6ccc9', -.95, -.35, None, 0, .10, 2.2)(P, N); k = lisse(.25, .6, bruit(P, 3.1, 2)) * (np.abs(P[:, 0]) > 1.9); return c * (1 - k[:, None]) + H('#d6dad6')[None] * k[:, None]
    sortie('baleine', P, F, p, x, .35, None, dict(nage=1, l=13.5, ray=3))
def dauphin():
    c = Corps(); c.tb([(0, 0, .95, .10), (0, .02, .65, .19), (0, .02, .2, .235), (0, .02, -.3, .19), (0, .02, -.8, .085), (0, .02, -1.1, .035)], 7, .92); c.tb([(0, -.03, .98, .055), (0, -.045, 1.18, .032)]); c.tb([(0, .20, .05, .050), (0, .36, -.08, .032), (0, .42, -.20, .010)], 5, .4)
    for s in (1, -1): c.tb([(s * .17, -.10, .45, .050), (s * .36, -.22, .28, .030), (s * .44, -.27, .14, .010)]); c.tb([(0, .02, -1.05, .035), (s * .14, .02, -1.16, .028), (s * .29, .02, -1.30, .008)])
    P, F = c.maille(.017, 3200, 4); x = c.x; yeux(x, (.150, .0, .80), .014)
    sortie('dauphin', P, F, robe('#4d5f6e', '#dfe5e6', -.10, .08, None, 0, .04, 4), x, .22, None, dict(nage=1, l=2.5, ray=.6))
def requinb():
    c = Corps(); c.tb([(0, 0, 4.3, .75), (0, .02, 3.4, .98), (0, .05, 1.6, 1.05), (0, .10, -.8, .82), (0, .12, -2.8, .42), (0, .15, -4.4, .16)], 7, 1.12); c.el((0, 0, 4.25), (1.05, .48, .5)); c.tb([(0, .95, -.4, .20), (0, 1.55, -1.0, .13), (0, 1.75, -1.35, .04)], 5, .5); c.tb([(0, .15, -4.3, .20), (0, 1.0, -5.1, .15), (0, 1.75, -5.7, .05)], 5, .5); c.tb([(0, .15, -4.3, .18), (0, -.5, -4.9, .11), (0, -.8, -5.1, .04)], 5, .5)
    for s in (1, -1): c.tb([(s * .9, -.35, 1.9, .24), (s * 1.8, -.6, 1.1, .16), (s * 2.5, -.7, .3, .05)])
    P, F = c.maille(.055, 5600, 5); x = c.x; yeux(x, (1.08, .02, 3.95), .055)
    def p(P, N): c = robe('#3d5a6a', '#e4e6e0', -.55, -.2, None, 0, .05, 2)(P, N); return c
    sortie('requin_baleine', P, F, p, x, .5, None, dict(nage=2, l=10, ray=2.5, motif=3))
def manta():
    c = Corps(); c.el((0, 0, .1), (.70, .25, 1.0)); c.el((0, 0, .12), (2.35, .11, .92)); [c.tb([(s * .32, 0, .85, .10), (s * .38, -.02, 1.22, .065), (s * .30, -.06, 1.45, .035)]) for s in (1, -1)]; c.tb([(0, .02, -.8, .07), (0, .02, -1.7, .035), (0, .02, -2.6, .014)])
    P, F = c.maille(.028, 3400, 4, lambda P: P - A3(0, 0, 1) * (np.maximum(0, np.abs(P[:, 0]) - .5) ** 1.35 * .42)[:, None]); x = c.x; yeux(x, (.44, .02, .92), .03)
    def p(P, N): k = lisse(-.2, .2, N[:, 1]); return melange(P, H('#e9ecea'), H('#1c252c'), k) * (1 + .05 * bruit(P, 4))[:, None]
    sortie('manta', P, F, p, x, .4, None, dict(nage=3, l=4, ray=2))
L = dict(elephant=elephant, girafe=girafe, lion=lion, lionne=lambda: lion('lionne', 0), zebre=lambda: equide('zebre', '#e9e3d8', '#f0ebe2', 2), antilope=antilope, bovin=buffle, phacochere=phacochere, hippo=hippo, croco=croco, chien=chien, chat=chat, chevre=chevre, poule=poule, baleine=baleine, dauphin=dauphin, requin_baleine=requinb, manta=manta)
if __name__ == '__main__':
    for n, f in L.items():
        if not ONLY or n in ONLY: f()
    pk.save(OUT + ('/faune' if not ONLY else '/faune_' + ONLY[0]))
