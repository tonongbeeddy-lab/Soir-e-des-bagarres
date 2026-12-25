"""Découpe des sols en triangles, commune aux plans tirés de la vraie ville."""
import shapely
def tri(g):
    V, I, m = [], [], {}
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        c = list(t.exterior.coords)[:3]; s = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]); c = c[::-1] if s > 0 else c; q = []
        for x, z in c:
            k = (round(x * 20), round(z * 20))
            if k not in m: m[k] = len(V) // 2; V.extend(k)
            q.append(m[k])
        if len(set(q)) == 3: I.extend(q)
    print('triangles', len(I) // 3); return [V, I]
anneaux = lambda g: [[round(v * 20) for p in r.coords for v in p] for q in shapely.get_parts(g) if q.geom_type == 'Polygon' for r in [q.exterior, *q.interiors]]
