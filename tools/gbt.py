"""Boîte à outils de modelage Blender : volumes biseautés, tubes, lissage, occlusion ambiante cuite, export compact."""
import math, json
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
rnd = np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True)

def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def hexc(h):
    if not isinstance(h, str): return np.array(h, float)
    if len(h) == 4: h = '#' + ''.join(c * 2 for c in h[1:])
    n = int(h[1:], 16); c = np.array([n >> 16, n >> 8 & 255, n & 255]) / 255; return c

class Geo:
    """Accumule des volumes. Chaque face : couleur, rugosité, métal, teinte (couleur d'instance), lumière."""
    def __init__(s): s.V = []; s.F = []; s.M = []; s.n = 0
    def add(s, P, F, col='#888888', rough=.7, metal=0, tint=0, em=0, m=None, at=None):
        P = np.asarray(P, float).reshape(-1, 3)
        if m is not None: P = P @ np.asarray(m).T
        if at is not None: P = P + np.asarray(at)
        c = hexc(col)
        for f in F: s.F.append(tuple(int(i) + s.n for i in f)); s.M.append((*c, rough, metal, tint, em))
        s.V.append(P); s.n += len(P); return s
    def join(s, g, m=None, at=None):
        P = np.concatenate(g.V)
        if m is not None: P = P @ np.asarray(m).T
        if at is not None: P = P + np.asarray(at)
        flip = m is not None and np.linalg.det(np.asarray(m)) < 0
        s.F += [tuple(i + s.n for i in (f[::-1] if flip else f)) for f in g.F]; s.M += g.M; s.V.append(P); s.n += len(P); return s
    def box(s, c, d, bev=0, seg=1, **k):
        """Boîte centrée en c, dimensions d, arêtes biseautées dans Blender."""
        if not bev:
            x, y, z = np.array(d) / 2
            P = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
            F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
        else:
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts: v.co = Vector([a * b for a, b in zip(v.co, d)])
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(d) * .49), segments=seg, affect='EDGES', profile=.5)
            bm.verts.index_update(); P = [v.co[:] for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        return s.add(P, F, at=c, **k)
    def cyl(s, a, b, r0, r1=None, n=12, caps=True, **k):
        a, b = np.array(a, float), np.array(b, float); r1 = r0 if r1 is None else r1
        t = b - a; t /= np.linalg.norm(t); x = np.cross(t, [0, 0, 1.] if abs(t[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(t, x)
        P = [p + (x * math.cos(i / n * 2 * math.pi) + y * math.sin(i / n * 2 * math.pi)) * r for p, r in ((a, r0), (b, r1)) for i in range(n)]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps: F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        return s.add(P, F, **k)
    def tube(s, path, r, n=8, closed=False, **k):
        path = np.array(path, float); L = len(path); rr = np.full(L, r) if np.isscalar(r) else np.array(r); P = []; F = []
        up = np.array([0, 0, 1.])
        for i in range(L):
            t = path[(i + 1) % L] - path[i - 1] if closed else path[min(i + 1, L - 1)] - path[max(i - 1, 0)]
            t /= np.linalg.norm(t); x = np.cross(t, up)
            if np.linalg.norm(x) < .05: x = np.cross(t, [1., 0, 0])
            x /= np.linalg.norm(x); y = np.cross(t, x); up = y if False else up
            for j in range(n): a = j / n * 2 * math.pi; P.append(path[i] + (x * math.cos(a) + y * math.sin(a)) * rr[i])
        for i in range(L if closed else L - 1):
            i2 = (i + 1) % L
            for j in range(n): j2 = (j + 1) % n; F.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
        if not closed: F += [tuple(range(n))[::-1], tuple(range((L - 1) * n, L * n))]
        return s.add(P, F, **k)
    def lathe(s, prof, n=24, axis='x', **k):
        """Révolution d'un profil [(position sur l'axe, rayon)...]."""
        P = []; F = []
        for h, r in prof:
            for i in range(n):
                a = i / n * 2 * math.pi; c, q = math.cos(a) * r, math.sin(a) * r
                P.append({'x': (h, c, q), 'y': (q, h, c), 'z': (c, q, h)}[axis])
        for j in range(len(prof) - 1):
            for i in range(n): i2 = (i + 1) % n; F.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
        return s.add(P, F, **k)
    def prof(s, pts, w, bev=.002, x=0, seg=1, m=None, at=None, **k):
        """Silhouette de côté [(z, y)...] extrudée sur la largeur w, arêtes biseautées."""
        bm = bmesh.new(); a = [bm.verts.new((-w / 2, y, z)) for z, y in pts]; b = [bm.verts.new((w / 2, y, z)) for z, y in pts]; n = len(pts)
        bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update()
        P = np.array([v.co[:] for v in bm.verts]) + [x, 0, 0]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return s.add(P, F, m=m, at=at, **k)
    def loft(s, secs, n=16, caps=True, pick=None, **k):
        """Volume lissé par sections (z, y, demi-largeur, demi-hauteur, exposant[, x]). pick(z, angle) peut changer la matière (dict) ou la couche (Geo, dict)."""
        P = []
        for q in secs:
            z, y, hw, hh, e = q[:5]; x0 = q[5] if len(q) > 5 else 0
            for i in range(n): a = i / n * 2 * math.pi; c, d = math.cos(a), math.sin(a); P.append((x0 + hw * np.sign(c) * abs(c) ** e, y + hh * np.sign(d) * abs(d) ** e, z))
        for j in range(len(secs) - 1):
            for i in range(n):
                i2 = (i + 1) % n; f = [P[q] for q in (j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i)]
                if secs[-1][0] > secs[0][0]: f = f
                else: f = f[::-1]
                r = pick((secs[j][0] + secs[j + 1][0]) / 2, (i + .5) / n * 360) if pick else None
                if isinstance(r, tuple): r[0].add(f, [(0, 1, 2, 3)], **r[1])
                else: s.add(f, [(0, 1, 2, 3)], **(r or k))
        if caps: d = 1 if secs[-1][0] > secs[0][0] else -1; s.add(P[:n], [tuple(range(n))[::-d]], **k); s.add(P[-n:], [tuple(range(n))[::d]], **k)
        return s
    def text(s, t, size, depth=.05, fn=None, m=None, at=None, bold=0, res=2, cut=0, **k):
        """Lettres en relief, dans le plan xy, lisibles depuis +z ; x vers la droite du lecteur, centrées. fn déforme les points."""
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = depth / 2; c.offset = bold; c.resolution_u = res; c.align_x = 'CENTER'; c.align_y = 'CENTER'
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o)
        bm = bmesh.new(); bm.from_mesh(me)
        if cut: bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > cut], cuts=2)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update()
        P = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); bpy.data.objects.remove(o)
        if fn is not None: P = np.array([fn(q) for q in P])
        return s.add(P, F, m=m, at=at, **k)
    def treillis(s, a, b, w0, w1, n, r=.05, r2=None, **k):
        """Mât en treillis à quatre montants."""
        a, b = np.array(a, float), np.array(b, float); r2 = r2 or r * .6
        C = lambda i: [a + (b - a) * i / n + np.array([sx, 0, sz]) * (w0 + (w1 - w0) * i / n) / 2 for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for j in range(4): s.cyl(C(0)[j], C(n)[j], r, n=4, caps=False, **k)
        for i in range(n):
            p, q = C(i), C(i + 1)
            for j in range(4): u, v = (p[j], q[(j + 1) % 4]) if i % 2 else (p[(j + 1) % 4], q[j]); s.cyl(u, v, r2, n=3, caps=False, **k); s.cyl(q[j], q[(j + 1) % 4], r2, n=3, caps=False, **k)
        return s
    def tris(s): return sum(len(f) - 2 for f in s.F)

def bake(g, ao=0, dist=2.5, ground=True, sharp=.62, occ=None, floor=.35):
    """Normales lissées par angle (Blender) + occlusion ambiante par lancer de rayons. Renvoie des tableaux prêts à exporter."""
    V = np.concatenate(g.V); F = g.F
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]; lay = bm.faces.layers.int.new('mi')
    for i, f in enumerate(F):
        if len(set(f)) < 3: continue
        try: bf = bm.faces.new([vs[j] for j in f]); bf[lay] = i; bf.smooth = True
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=sharp); me.calc_loop_triangles()
    mi = np.array([a.value for a in me.attributes['mi'].data]); co = np.array([v.co[:] for v in me.vertices])
    cn = np.array([c.vector[:] for c in me.corner_normals]); T = [(t.loops[:], t.vertices[:], mi[t.polygon_index]) for t in me.loop_triangles]
    M = np.array(g.M); keys = {}; P = []; N = []; C = []; R = []; I = []
    for lo, ve, m in T:
        for l, v in zip(lo, ve):
            n = cn[l]; k = (v, m if False else tuple(M[m]), tuple(np.round(n, 2)))
            if k not in keys: keys[k] = len(P); P.append(co[v]); N.append(n); C.append(M[m][:3]); R.append(M[m][3:])
            I.append(keys[k])
    P, N, C, R = map(np.array, (P, N, C, R)); I = np.array(I)
    if ao:
        src = [tuple(p) for p in co]; ft = [t[1] for t in T]
        if occ is not None: ov = np.concatenate(occ.V); b = len(src); src += [tuple(p) for p in ov]; ft += [tuple(i + b for i in f) for f in occ.F]
        ft = [tuple(int(x) for x in f) for f in ft]
        if ground: b = len(src); src += [(-60, -.001, -60), (60, -.001, -60), (60, -.001, 60), (-60, -.001, 60)]; ft += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
        bvh = BVHTree.FromPolygons(src, ft); cache = {}
        d = rnd.normal(size=(ao, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
        for i in range(len(P)):
            k = (tuple(np.round(P[i], 2)), tuple(np.round(N[i], 1)))
            if k not in cache:
                n = N[i]; o = Vector(P[i] + n * .008); h = t = 0.
                for q in d:
                    c = q @ n
                    if c < 0: q = -q; c = -c
                    t += c; r = bvh.ray_cast(o, Vector(q), dist)
                    if r[0] is not None: h += c * (1 - (r[3] / dist) ** 1.0)
                cache[k] = max(floor, 1 - h / t * 1.05)
            C[i] = C[i] * cache[k]
    bpy.data.meshes.remove(me); return P, N, C, R, I

class Pack:
    def __init__(s, only=None): s.b = bytearray(); s.h = {}; s.only = only
    def put(s, a):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b.extend(a.tobytes()); return [o, int(a.size), str(a.dtype)]
    def mesh(s, name, g, uv=None, meta=None, **k):
        P, N, C, R, I = bake(g, **k); lo, hi = P.min(0), P.max(0); sc = max((hi - lo).max() / 65000, 1e-6)
        s.h[name] = {'o': np.round(lo, 5).tolist(), 's': float(sc), 'pos': s.put(np.round((P - lo) / sc).astype(np.uint16)), 'nrm': s.put(np.round(N * 127).astype(np.int8)),
                     'col': s.put(np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)), 'prp': s.put(np.stack([R[:, 0] * 255, R[:, 1] * 255, R[:, 2] * 255, R[:, 3]], 1).round().astype(np.uint8)), 'idx': s.put(I.astype(np.uint16 if len(P) < 65536 else np.uint32))}
        if meta: s.h[name]['meta'] = meta
        print(name, 'sommets', len(P), 'triangles', len(I) // 3, flush=True)
    def save(s, path): open(path + '.bin', 'wb').write(bytes(s.b)); json.dump(s.h, open(path + '.json', 'w'), separators=(',', ':')); print(path, len(s.b))
