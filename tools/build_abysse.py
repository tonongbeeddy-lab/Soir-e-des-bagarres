"""Vie du grand large et des abysses, de la surface à 10 000 mètres : poissons, calmars, méduses, cachalot, faune du fond, cheminées, épave, balise.
Modelés dans Blender. Mètres, x à gauche, y en haut, z vers l'avant. Peints par sommet ; les organes lumineux portent le code 9.
Usage : python tools/build_abysse.py <sortie> [noms,...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_faune import Corps, lisse, bruit, melange, teinte, normales, A3
from gbt import *
pi = math.pi; H = hexc; SEUL = sys.argv[2].split(',') if len(sys.argv) > 2 else None; pk = Pack(); JOBS = []
def job(f): JOBS.append(f); return f

# ------------------------------------------------------------------ outils
def spl(p, n):
    """Courbe adoucie passant par les points, n points en sortie."""
    p = np.array(p, float); t = np.linspace(0, len(p) - 1, n); i = np.clip(t.astype(int), 0, len(p) - 2); f = (t - i)[:, None]; g = np.gradient(p, axis=0)
    return p[i] * (2 * f ** 3 - 3 * f ** 2 + 1) + g[i] * (f ** 3 - 2 * f ** 2 + f) + p[i + 1] * (3 * f ** 2 - 2 * f ** 3) + g[i + 1] * (f ** 3 - f ** 2)
def grille(m, n, ferme=True):
    F = []
    for j in range(m - 1):
        for i in range(n if ferme else n - 1): i2 = (i + 1) % n; a, b, c, d = j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i; F += [(a, b, c), (a, c, d)]
    return np.array(F)
A5 = np.array([1, 1, 0, 0, 1.])
class Bete:
    def __init__(s): s.P = []; s.F = []; s.C = []; s.R = []; s.n = 0
    def add(s, P, F, col, rough=.4, metal=0, em=0):
        """col : couleur ou fonction (P, N) -> couleurs ; em : 0, 9 ou fonction -> vrai là où ça brille."""
        P = np.asarray(P, float); F = np.asarray(F, int); N = normales(P, F)
        C = np.tile(H(col), (len(P), 1)) if isinstance(col, str) else np.array(col(P, N), float); R = np.zeros((len(P), 4)); R[:, 0] = rough; R[:, 1] = metal; R[:, 3] = np.where(em(P, N), 9, 0) if callable(em) else em
        s.P.append(P); s.F.append(F + s.n); s.C.append(C); s.R.append(R); s.n += len(P); return s
    @staticmethod
    def dehors(P, F):   # faces tournées vers l'extérieur
        P = np.asarray(P, float); q = P - P.mean(0); return F if (q[F[:, 0]] * np.cross(q[F[:, 1]], q[F[:, 2]])).sum() > 0 else F[:, ::-1]
    def geo(s, g):
        F = [t for f in g.F for t in [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]]; V = np.concatenate(g.V)
        P, C, R, I = [], [], [], []   # une face, une matière
        for f, m in zip(g.F, g.M):
            for k in range(1, len(f) - 1): I.append((len(P), len(P) + k, len(P) + k + 1))
            P += [V[i] for i in f]; C += [m[:3]] * len(f); R += [(m[3], m[4], 0, m[6])] * len(f)
        s.P.append(np.array(P)); s.F.append(np.array(I) + s.n); s.C.append(np.array(C)); s.R.append(np.array(R, float)); s.n += len(P); return s
    def corps(s, prof, col, m=34, n=22, rough=.35, metal=0, em=0, defo=None):
        """Volume lissé : lignes (z, y, demi-largeur, demi-hauteur[, x])."""
        q = np.array([[*r, 0] if len(r) == 4 else r for r in prof], float); q = spl(q, m - 1); q = np.concatenate([q, q[-1:] * A5]); q[:, 2:4] = np.maximum(q[:, 2:4], .0004); a = np.arange(n) / n * 2 * pi; P = np.stack([q[:, 4:5] + q[:, 2:3] * np.cos(a), q[:, 1:2] + q[:, 3:4] * np.sin(a), np.repeat(q[:, :1], n, 1)], 2).reshape(-1, 3)
        if defo: P = defo(P)
        return s.add(P, s.dehors(P, grille(m, n)), col, rough, metal, em)
    def aile(s, base, bout, ep, col, m=14, n=5, rough=.45, rayons=.25, feston=.06, courbe=0, em=0, metal=0):
        """Nageoire à rayons, tendue entre une ligne de base et une ligne de bout ; épaisse à la base, fine au bord."""
        a, b = spl(base, m), spl(bout, m); v = np.linspace(0, 1, n)[:, None, None]; k = np.arange(m) % 2 * 1.; Q = a[None] * (1 - v) + b[None] * v; Q += (b - a)[None] * v * (-feston * k)[None, :, None]
        nr = np.cross(b[m // 2] - a[m // 2], a[-1] - a[0]); nr /= np.linalg.norm(nr) + 1e-9; Q += nr * np.sin(v * pi / 2 * 1.2) * courbe; w = ep * (1 - v * .93) * (1 - .35 * k[None, :, None]); P = np.concatenate([(Q + nr * w).reshape(-1, 3), (Q - nr * w).reshape(-1, 3)])
        f = grille(n, m, False); F = np.concatenate([f[:, ::-1], f + n * m]); K = np.tile(k, n * 2)
        c0 = (lambda P, N: np.tile(H(col), (len(P), 1))) if isinstance(col, str) else col
        return s.add(P, s.dehors(P, F), lambda P, N: c0(P, N) * (1 - rayons * K[:, None]), rough, metal, em)
    def boule(s, c, r, col, rough=.4, metal=0, em=0, n=12, m=8):
        t = np.linspace(.02, pi - .02, m); a = np.arange(n) / n * 2 * pi; r = np.ones(3) * r; P = np.stack([np.outer(np.sin(t), np.cos(a)) * r[0], np.outer(np.sin(t), np.sin(a)) * r[1], np.repeat(-np.cos(t)[:, None], n, 1) * r[2]], 2).reshape(-1, 3) + np.array(c, float); return s.add(P, s.dehors(P, grille(m, n)), col, rough, metal, em)
    def oeil(s, c, r, iris='#c9b25a', pup=.55, dx=1):
        for q in (1, -1):
            P = A3(q * c[0], c[1], c[2]); s.boule(P, r, '#0b0d10', .06, n=14, m=8)
            t = np.linspace(pup, 1.05, 4); a = np.arange(16) / 16 * 2 * pi; L = r * 1.02; V = np.stack([np.repeat(np.cos(t)[:, None], 16, 1) * L * q, np.outer(np.sin(t), np.cos(a)) * L, np.outer(np.sin(t), np.sin(a)) * L], 2).reshape(-1, 3) + P; F = grille(4, 16); s.add(V, F if q < 0 else F[:, ::-1], iris, .12, .3)
        return s
    def tube(s, pts, r, col, m=16, n=7, rough=.4, em=0, metal=0):
        q = spl([(*p, k) for p, k in zip(pts, r if hasattr(r, '__len__') else [r] * len(pts))], m); P = []
        for i in range(m):
            t = q[min(i + 1, m - 1), :3] - q[max(i - 1, 0), :3]; t /= np.linalg.norm(t) + 1e-9; x = np.cross(t, [0, 1, .013]); x = x if np.linalg.norm(x) > .05 else np.cross(t, [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(x, t); P += [q[i, :3] + (x * math.cos(a) + y * math.sin(a)) * max(q[i, 3], .0003) for a in np.arange(n) / n * 2 * pi]
        return s.add(P, s.dehors(P, grille(m, n)), col, rough, metal, em)
    def dent(s, a, b, r, col='#e9f1ee'): a, b = A3(*a), A3(*b); return s.tube([a, (a * .55 + b * .45), b], [r, r * .7, r * .05], col, 5, 5, .08)
    def lampe(s, c, r, col='#0c6fd0'): return s.boule(c, r, col, .3, em=9, n=6, m=5)
    def fin(s, nom, meta=None, ao=20, dist=None, creux=.42):
        P, F, C, R = np.concatenate(s.P), np.concatenate(s.F), np.concatenate(s.C), np.concatenate(s.R); N = np.zeros_like(P); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        D = dist or float(np.ptp(P, 0).max()) * .10; d = rnd.normal(size=(ao, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in f) for f in F])
        for i in range(len(P)):
            if R[i, 3] == 9: continue
            o = Vector(P[i] + N[i] * D * .03); h = t = 0
            for q in d:
                c = q @ N[i]; q = q if c > 0 else -q; c = abs(c); t += c; r = bvh.ray_cast(o, Vector(q), D)
                if r[0] is not None: h += c * (1 - r[3] / D)
            C[i] = C[i] * max(creux, 1 - h / (t or 1) * .95)
        lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max() / 65000); I = F.reshape(-1)
        pk.h[nom] = {'o': np.round(lo, 5).tolist(), 's': sc, 'pos': pk.put(np.round((P - lo) / sc).astype(np.uint16)), 'nrm': pk.put(np.round(N * 127).astype(np.int8)), 'col': pk.put(np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)), 'prp': pk.put(np.stack([R[:, 0] * 255, R[:, 1] * 255, R[:, 2], R[:, 3]], 1).round().astype(np.uint8)), 'idx': pk.put(I.astype(np.uint16 if len(P) < 65536 else np.uint32)), 'meta': meta or {}}
        print(nom, 'sommets', len(P), 'triangles', len(F), flush=True)
def flanc(dos, mil, ventre, y0, y1, gr=.05, fr=20, ligne=None):
    """Dos, flanc, ventre fondus en hauteur."""
    def f(P, N): t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1); c = melange(P, H(ventre), H(mil), lisse(0, .45, t)); k = lisse(.5, .95, t)[:, None]; c = c * (1 - k) + H(dos)[None] * k; return c * (1 + gr * bruit(P, fr))[:, None]
    return f
def ouies(f, z, w, y0, y1, k=.45):  # fente des ouïes
    def g(P, N): c = f(P, N); q = np.exp(-((P[:, 2] - z + (P[:, 1] ** 2) * 2.2) / w) ** 2) * (P[:, 1] > y0) * (P[:, 1] < y1); return c * (1 - k * q[:, None])
    return g

def fuseau(c, prof): q = spl(prof, 40)[::-1]; c.g.loft([(z, y, max(w, .01), max(h, .01), 1) for z, y, w, h in q], 28)

# ------------------------------------------------------------------ zone de lumière
@job
def thon():
    b = Bete(); c = ouies(flanc('#10233d', '#5f7f98', '#e4ebee', -.24, .24, .04, 12), .58, .02, -.2, .16)
    b.corps([(1.12, -.01, .004, .004), (1.02, 0, .075, .085), (.80, .01, .155, .19), (.45, .02, .205, .27), (.05, .02, .20, .27), (-.35, .01, .135, .19), (-.70, .0, .062, .085), (-.92, 0, .030, .030), (-1.0, 0, .02, .026)], c, 40, 24, .2, .45)
    b.aile([(0, .0, -.95), (0, .012, -1.0)], [(0, .42, -1.30), (0, .40, -1.36)], .010, '#1b2c44', 5, 6, feston=0); b.aile([(0, .0, -.95), (0, -.012, -1.0)], [(0, -.40, -1.28), (0, -.38, -1.34)], .010, '#1b2c44', 5, 6, feston=0)
    b.aile([(0, .24, .42), (0, .27, .10)], [(0, .44, .28), (0, .33, .02)], .008, '#22354e', 14, 4); b.aile([(0, .24, -.04), (0, .20, -.18)], [(0, .56, -.34), (0, .30, -.24)], .009, '#e8c12c', 8, 6, feston=.02); b.aile([(0, -.23, -.10), (0, -.18, -.24)], [(0, -.54, -.40), (0, -.28, -.30)], .009, '#e8c12c', 8, 6, feston=.02)
    for i in range(7): z = -.32 - i * .085; h = np.interp(-z, [.3, .92], [.185, .035]); [b.aile([(0, q * h * .95, z), (0, q * h * .9, z - .03)], [(0, q * (h + .045), z - .05), (0, q * (h + .02), z - .065)], .004, '#f2cb2e', 4, 3, feston=0) for q in (1, -1)]
    for q in (1, -1): b.aile([(q * .19, .02, .50), (q * .19, -.03, .44)], [(q * .30, -.03, -.02), (q * .285, -.05, .0)], .008, '#1a2a40', 5, 6, feston=0); b.aile([(q * .06, -.24, .42), (q * .06, -.24, .34)], [(q * .10, -.36, .28), (q * .09, -.33, .24)], .005, '#8fa3b2', 5, 4)
    b.oeil((.128, .045, .86), .034, '#d9dfd6', .5); b.tube([(-.07, -.055, .93), (0, -.05, 1.07), (.07, -.055, .93)], .006, '#101a28', 12, 5); b.fin('thon', dict(nage=2, l=2.3))
@job
def barracuda():
    b = Bete(); f0 = flanc('#41535c', '#aebdc3', '#eef2f1', -.10, .10, .03, 30)
    def c(P, N): q = f0(P, N); k = lisse(.35, .8, np.sin(P[:, 2] * 27)) * lisse(-.02, .05, P[:, 1]); return q * (1 - .5 * k[:, None])
    b.corps([(.86, -.02, .003, .003), (.74, -.01, .030, .036), (.55, 0, .055, .068), (.25, 0, .068, .092), (-.15, 0, .064, .088), (-.48, 0, .038, .056), (-.66, 0, .018, .034), (-.72, 0, .012, .032)], c, 40, 20, .2, .5); b.corps([(.90, -.030, .003, .003), (.76, -.032, .022, .014), (.58, -.04, .038, .02)], '#8b9aa0', 12, 12, .3, .3)
    for q in (1, -1): b.aile([(0, .0, -.68), (0, q * .028, -.72)], [(0, q * .02, -.80), (0, q * .19, -.92)], .005, '#2c3a42', 9, 5, feston=.03); b.aile([(q * .055, -.02, .42), (q * .055, -.045, .39)], [(q * .10, -.03, .26), (q * .09, -.07, .28)], .003, '#5f7078', 6, 4)
    for z, y in ((.16, 1), (-.32, 1), (-.32, -1)): b.aile([(0, y * .085, z), (0, y * .07, z - .10)], [(0, y * .20, z - .06), (0, y * .11, z - .14)], .004, '#34434b', 8, 4)
    [b.dent((q * .018, -.012, .84 - i * .035), (q * .017, -.036, .84 - i * .035), .0035) for q in (1, -1) for i in range(5)]; b.oeil((.040, .022, .63), .017, '#e2d9a0', .5); b.fin('barracuda', dict(nage=2, l=1.75))
@job
def espadon():
    b = Bete(); c = ouies(flanc('#1a2233', '#56616e', '#cfd3d2', -.24, .24, .06, 8), .78, .02, -.2, .18)
    b.corps([(2.62, .05, .003, .003), (2.2, .045, .022, .009), (1.6, .03, .045, .018), (1.28, .01, .08, .06), (1.05, 0, .13, .15), (.70, .0, .175, .235), (.2, 0, .185, .25), (-.45, 0, .125, .17), (-.95, 0, .055, .072), (-1.15, 0, .032, .035), (-1.22, 0, .02, .03)], c, 48, 22, .3, .25)
    b.corps([(1.42, -.045, .004, .004), (1.25, -.06, .055, .022), (1.02, -.09, .10, .05)], '#9aa1a4', 10, 12, .4); b.aile([(0, .20, .86), (0, .235, .52)], [(0, .78, .50), (0, .34, .42)], .010, '#1c2435', 14, 7, feston=.02); b.aile([(0, -.18, -.45), (0, -.13, -.70)], [(0, -.46, -.66), (0, -.18, -.78)], .009, '#2a3344', 9, 5)
    for q in (1, -1): b.aile([(0, 0, -1.14), (0, q * .02, -1.24)], [(0, q * .62, -1.62), (0, q * .56, -1.72)], .012, '#1c2435', 7, 7, feston=0); b.aile([(q * .13, -.12, .78), (q * .12, -.16, .66)], [(q * .30, -.42, .18), (q * .26, -.42, .16)], .009, '#262f40', 6, 6, feston=0); b.aile([(q * .05, 0, -1.02), (q * .03, 0, -1.16)], [(q * .11, 0, -1.12), (q * .07, 0, -1.19)], .008, '#262f40', 5, 3, feston=0)
    b.oeil((.112, .055, 1.10), .042, '#5f8fc0', .5); b.fin('espadon', dict(nage=2, l=3.9))
@job
def lune():
    b = Bete()
    def c(P, N): f = flanc('#6a7680', '#a4aeb2', '#d9dcd8', -.6, .65, .10, 5)(P, N); k = lisse(.35, .7, bruit(P, 9, 2)); return f * (1 - .20 * k[:, None]) + .12 * k[:, None]
    b.corps([(.98, .02, .004, .004), (.93, .02, .05, .06), (.78, .03, .11, .24), (.45, .02, .20, .50), (.0, .0, .24, .64), (-.45, 0, .17, .58), (-.72, 0, .075, .50), (-.82, 0, .03, .46)], c, 34, 30, .6)
    b.aile([(0, .52, -.35), (0, .30, -.80), (0, -.30, -.80), (0, -.52, -.35)], [(0, .60, -.80), (0, .32, -1.04), (0, -.32, -1.04), (0, -.60, -.80)], .022, c, 22, 4, feston=.25, rayons=.12)
    for q in (1, -1): b.aile([(0, q * .50, -.18), (0, q * .46, -.66)], [(0, q * 1.42, -.62), (0, q * 1.26, -.86)], .026, '#69747d', 12, 7, feston=.01, rayons=.08); b.aile([(q * .20, .03, .30), (q * .20, -.12, .26)], [(q * .36, .12, .06), (q * .34, -.12, .04)], .008, '#808b92', 9, 4)
    b.boule((0, .02, .985), (.030, .026, .02), '#20262a', .4); b.oeil((.128, .16, .73), .036, '#c9c2a8', .55); b.fin('lune', dict(nage=5, l=2))
@job
def marteau():
    c = Corps(); fuseau(c, [(1.72, 0, .10, .07), (1.55, 0, .18, .16), (1.1, .02, .27, .28), (.4, .03, .31, .34), (-.4, .04, .24, .27), (-1.1, .07, .12, .14), (-1.72, .10, .05, .07)]); c.el((0, .0, 1.78), (.62, .055, .15)); c.el((0, 0, 1.7), (.30, .10, .24)); [c.el((s * .58, 0, 1.74), (.09, .065, .15)) for s in (1, -1)]
    c.tb([(0, .28, .62, .10), (0, .62, .30, .075), (0, .92, .06, .02)], 5, .28); c.tb([(0, .10, -1.6, .07), (0, .42, -2.05, .06), (0, .82, -2.45, .012)], 5, .3); c.tb([(0, .08, -1.6, .06), (0, -.10, -1.86, .045), (0, -.26, -2.02, .012)], 5, .3); c.tb([(0, .20, -.95, .045), (0, .30, -1.10, .02)], 4, .35)
    for s in (1, -1): c.tb([(s * .24, -.12, .78, .10), (s * .58, -.24, .50, .055), (s * .86, -.32, .24, .016)], 5, 1)
    P, F = c.maille(.024, 5200, 4); b = Bete()
    def p(P, N): q = flanc('#5a6468', '#7d888b', '#e2e4df', -.26, .16, .05, 6)(P, N); k = sum(np.exp(-((P[:, 2] - z) / .014) ** 2) for z in (1.02, .95, .88, .81, .74)) * (np.abs(P[:, 0]) > .18) * (np.abs(P[:, 1]) < .16) * (np.abs(P[:, 0]) < .34); return q * (1 - .6 * k[:, None])
    b.add(P, F, p, .5); b.oeil((.665, .005, 1.77), .030, '#a8a27c', .5); b.fin('marteau', dict(nage=2, l=4))

# ------------------------------------------------------------------ zone crépusculaire
def cephalo(nom, L, larg, c1, c2, bras, tent, photo, ailes, m, meta):
    """Calmar : manteau vers l'arrière, tête et bras vers l'avant."""
    b = Bete()
    def c(P, N): k = lisse(.35, .75, bruit(P / L, 26, 1) * .5 + bruit(P / L, 61, 3) * .5 + .45); return melange(P, H(c2), H(c1), k) * (1 + .15 * lisse(-.3, .8, N[:, 1]))[:, None]
    b.corps([(-L * .50, 0, .002, .002), (-L * .44, 0, larg * .25, larg * .25), (-L * .30, 0, larg * .66, larg * .66), (-L * .10, 0, larg * .98, larg * .96), (L * .10, 0, larg, larg), (L * .16, 0, larg * .92, larg * .9), (L * .17, 0, larg * .6, larg * .6)], c, m, 24, .25); b.corps([(L * .13, 0, larg * .5, larg * .5), (L * .20, 0, larg * .72, larg * .62), (L * .27, 0, larg * .70, larg * .58), (L * .33, 0, larg * .42, larg * .40)], c, 14, 20, .25)
    for q in (1, -1): b.aile([(q * larg * .15, larg * .2, -L * .49), (q * larg * .5, larg * .35, -L * .36), (q * larg * .72, larg * .35, -L * .22)], [(q * larg * .3, larg * .2, -L * .52), (q * larg * (.7 + ailes), larg * .3, -L * .38), (q * larg * .9, larg * .35, -L * .20)], larg * .05, c, 14, 5, feston=0, rayons=.05, courbe=larg * .08)
    b.oeil((larg * .66, larg * .04, L * .235), larg * .25, '#d8c27a', .62)
    for i in range(8): a = (i + .5) / 8 * 2 * pi; o = larg * .33; g = larg * (1.0 + .5 * (i % 3 == 0)); b.tube([(math.cos(a) * o, math.sin(a) * o, L * .31), (math.cos(a) * g * .75, math.sin(a) * g * .65, L * (.31 + bras * .35)), (math.cos(a + .2) * g * .8, math.sin(a + .2) * g * .6 - larg * .1, L * (.31 + bras * .7)), (math.cos(a + .5) * g * .45, math.sin(a + .5) * g * .4 - larg * .25, L * (.31 + bras))], [larg * .17, larg * .12, larg * .07, larg * .012], c, 18, 7, .25)
    for q in (1, -1): b.tube([(q * larg * .25, -larg * .1, L * .31), (q * larg * .8, -larg * .5, L * (.31 + tent * .3)), (q * larg * .5, -larg * .9, L * (.31 + tent * .65)), (q * larg * 1.1, -larg * .5, L * (.31 + tent * .95))], [larg * .08, larg * .05, larg * .045, larg * .05], c, 30, 6, .25); b.boule((q * larg * 1.12, -larg * .5, L * (.31 + tent * .98)), (larg * .11, larg * .06, L * tent * .07), c2, .4, n=10, m=7)
    for i in range(photo): a = rnd.random() * 2 * pi; z = rnd.uniform(-.38, .14) * L; r = np.interp(z / L, [-.5, -.3, -.1, .16], [0, .66, .97, .92]) * larg; b.lampe((math.cos(a) * r, math.sin(a) * r, z), larg * .035, '#0a5fd0')
    b.fin(nom, meta)
@job
def calmar(): cephalo('calmar', .62, .075, '#8f2f22', '#e2a58c', .42, .75, 22, 1.5, 26, dict(nage=6, l=1.2))
@job
def calmar_geant(): cephalo('calmar_geant', 4.6, .46, '#7d1f1a', '#c98a78', .62, 1.5, 0, 1.0, 34, dict(nage=6, l=11))
def petit(nom, prof, col, L, dr, ph, meta, oeil, queue='#3a4148', ec=.07, metal=.5):
    b = Bete(); b.corps(prof, col, 28, 18, .2, metal); z0 = min(p[0] for p in prof); h = [p for p in prof if p[0] == z0][0]
    for q in (1, -1): b.aile([(0, 0, z0 + .01 * L), (0, q * .03 * L, z0)], [(0, q * .03 * L, z0 - .08 * L), (0, q * .16 * L, z0 - .17 * L)], .004 * L, queue, 8, 4, feston=.05)
    for a, bb in dr: b.aile(a, bb, .004 * L, queue, 9, 4)
    for q in (1, -1):
        for x, y, z, r in ph: b.lampe((q * x, y, z), r, '#0a74d8')
    b.oeil(*oeil); b.fin(nom, meta); return b
@job
def lanterne():
    pr = [(.150, 0, .001, .001), (.140, .0, .014, .020), (.10, 0, .023, .033), (.05, 0, .024, .035), (-.02, 0, .017, .026), (-.09, 0, .008, .013), (-.125, 0, .005, .010)]
    petit('lanterne', pr, flanc('#1a222b', '#5d7484', '#8fa4b2', -.03, .03, .05, 90), .28, [([(0, .032, .05), (0, .028, -.0)], [(0, .062, .02), (0, .040, -.02)]), ([(0, -.028, .0), (0, -.015, -.06)], [(0, -.050, -.02), (0, -.026, -.075)])], [(.55 * np.interp(z, [-.125, -.09, -.02, .05, .1], [.005, .008, .017, .024, .023]), -.86 * np.interp(z, [-.125, -.09, -.02, .05, .1], [.010, .013, .026, .035, .033]), z, .0032) for z in (.10 - i * .024 for i in range(9))] + [(.021, .004, .06, .003), (.018, .0, .0, .003)], dict(nage=2, l=.30), ((.017, .008, .118), .0125, '#8fb3a0', .75))
@job
def hachette():
    pr = [(.085, .02, .001, .001), (.075, .012, .010, .026), (.045, -.006, .014, .056), (.0, -.004, .013, .058), (-.03, .008, .008, .030), (-.06, .012, .005, .013), (-.075, .012, .003, .010)]
    petit('hachette', pr, flanc('#20272d', '#c9d4da', '#eef4f6', -.06, .055, .03, 90), .17, [([(0, .045, .02), (0, .035, -.02)], [(0, .078, -.005), (0, .045, -.035)])], [(.007, -.95 * np.interp(z, [-.03, 0, .045, .075], [.022, .062, .060, .014]), z, .0042) for z in (.060 - i * .014 for i in range(6))], dict(nage=2, l=.17), ((.010, .026, .060), .0115, '#9fd0c0', .8), '#7a868d')
@job
def atolla():
    b = Bete(); R = .26
    def c(P, N): r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 0]); return melange(P, H('#7a0f16'), H('#d8433a'), lisse(.45, 1, r / R) * (.6 + .4 * np.cos(a * 22)))
    a = np.arange(44) / 44 * 2 * pi; prof = [(.002, .13), (.08, .125), (.15, .10), (.185, .065), (.19, .05), (.225, .045), (R, .015), (R * .98, .0), (.20, .012), (.17, .03), (.10, .07), (.002, .085)]; P = []
    for j, (r, y) in enumerate(prof): f = 1 + (.055 * np.cos(a * 22) if 5 <= j <= 8 else 0 * a); P += list(np.stack([np.cos(a) * r * f, np.full(44, y), np.sin(a) * r * f], 1))
    b.add(P, grille(len(prof), 44)[:, ::-1], c, .15); [b.lampe((math.cos(t) * .193, .062, math.sin(t) * .193), .0075, '#0848d8') for t in np.arange(22) / 22 * 2 * pi]
    for i in range(22): t = (i + .5) / 22 * 2 * pi; l = .35 + .30 * rnd.random(); x, z = math.cos(t), math.sin(t); w = rnd.uniform(-.06, .06, 4); b.tube([(x * .24, .01, z * .24), (x * .28 + w[0], -l * .35, z * .28 + w[1]), (x * .25 + w[2], -l * .7, z * .25 + w[3]), (x * .27 + w[1], -l, z * .27 + w[0])], [.006, .0045, .003, .001], '#c93a36', 11, 4, .3)
    b.tube([(.24, 0, 0), (.34, -.4, .06), (.26, -.9, .02), (.36, -1.5, .1)], [.009, .007, .006, .002], '#e2625a', 22, 5, .3); [b.tube([(math.cos(t) * .05, .06, math.sin(t) * .05), (math.cos(t) * .07, -.04, math.sin(t) * .07), (math.cos(t + .5) * .04, -.15, math.sin(t + .5) * .04)], [.03, .02, .004], '#5a0a10', 8, 7, .3) for t in np.arange(4) / 4 * 2 * pi]; b.fin('atolla', dict(nage=4, l=.5))
@job
def siphonophore():
    b = Bete(); L = 9.; f = lambda t: A3(.55 * math.sin(t * 7), .8 * math.sin(t * 4.2 + .6), L * (.5 - t)); b.tube([f(t) for t in np.linspace(0, 1, 40)], .012, '#a04a10', 90, 5, .3, em=9)
    b.boule(f(0) + A3(0, .10, .02), (.045, .085, .045), '#b04a14', .1, em=9)
    for i in range(54):
        t = .01 + i / 54 * .98; p = f(t); a = i * 2.4
        if t < .28: b.boule(p + A3(math.cos(a) * .075, math.sin(a) * .075, 0), (.052, .052, .066), '#a8d8e8', .05, n=9, m=6)
        else:
            b.boule(p + A3(math.cos(a) * .03, -.035, 0), (.026, .05, .026), '#b82a10' if i % 2 else '#0a78b8', .1, em=9, n=7, m=5); l = .5 + .9 * rnd.random(); w = rnd.uniform(-.15, .15, 3); b.tube([p, p + A3(w[0], -l * .5, w[1]), p + A3(w[1], -l, w[2])], [.005, .003, .001], '#8fc9da', 9, 3, .2)
    b.fin('siphonophore', dict(nage=7, l=9), ao=6)

# ------------------------------------------------------------------ zone de minuit
@job
def baudroie():
    b = Bete()
    def peau(P, N): q = bruit(P, 34) * .5 + bruit(P, 80, 2) * .5; return melange(P, H('#1b1410'), H('#4b3a2e'), lisse(-.5, .8, q + .5 * N[:, 1])) * (1 + .1 * q)[:, None]
    def bosse(P): q = bruit(P, 30) * .008 + bruit(P, 74, 4) * .005; c = P - A3(0, 0, 0); n = c / np.maximum(np.linalg.norm(c * A3(1, 1, .6), axis=1, keepdims=True), .02); return P + n * q[:, None]
    # crâne et corps, mâchoire séparée : la gueule reste ouverte
    b.corps([(.36, .10, .004, .004), (.34, .10, .10, .035), (.27, .12, .17, .10), (.14, .08, .215, .21), (-.04, .02, .205, .235), (-.20, .01, .135, .165), (-.33, .01, .060, .085), (-.42, .01, .030, .055), (-.44, .01, .015, .05)], peau, 36, 30, .75, defo=bosse)
    P = []; n = 26    # mâchoire du bas : gouttière relevée
    for z, y, w, h in spl([(.0, -.16, .19, .06), (.14, -.19, .205, .055), (.28, -.15, .18, .045), (.39, -.07, .10, .03), (.425, -.035, .03, .015)], 14): a = np.arange(n) / n * 2 * pi; P += list(np.stack([w * np.cos(a), y + h * np.sin(a), np.full(n, z)], 1))
    b.add(bosse(np.array(P)), grille(14, n), peau, .75); b.boule((0, -.03, .16), (.165, .13, .17), '#2a0d0e', .5, n=18, m=12); b.boule((0, -.10, .24), (.08, .02, .10), '#5a2220', .4)
    for i in range(13): t = -1.15 + i * 2.3 / 12; x, z = math.sin(t), math.cos(t); l = .055 + .055 * ((i * 5) % 3) / 2; b.dent((x * .155, .045 + .012 * z, .11 + z * .235), (x * .145, .045 - l, .12 + z * .245), .0075); l = .05 + .06 * ((i * 4 + 1) % 3) / 2; b.dent((x * .165, -.115 + .05 * z * z, .14 + z * .262), (x * .15, -.115 + .05 * z * z + l * 1.1, .13 + z * .245), .0075)
    b.oeil((.135, .155, .235), .020, '#8fb0b8', .5); b.tube([(0, .20, .24), (0, .36, .30), (0, .43, .44), (0, .36, .56)], [.013, .009, .007, .006], '#3a2c22', 20, 6, .7); b.boule((0, .335, .585), (.030, .034, .030), '#0f8fc0', .2, em=9, n=12, m=9); [b.tube([(0, .33, .60), (math.cos(t) * .03, .30, .62), (math.cos(t) * .05, .26, .62 + math.sin(t) * .04)], [.005, .003, .001], '#0a6a90', 6, 4, .3, em=9) for t in np.arange(5) / 5 * 2 * pi]
    for q in (1, -1): b.aile([(0, .01, -.41), (0, q * .05, -.43)], [(0, q * .03, -.60), (0, q * .16, -.58)], .006, '#2b211b', 9, 5, feston=.12); b.aile([(q * .18, -.02, -.02), (q * .18, -.08, -.03)], [(q * .30, .02, -.14), (q * .28, -.11, -.13)], .005, '#3a2d24', 9, 4, feston=.12)
    b.aile([(0, .15, -.22), (0, .085, -.36)], [(0, .25, -.32), (0, .17, -.44)], .006, '#2b211b', 9, 4, feston=.12); b.aile([(0, -.13, -.22), (0, -.07, -.36)], [(0, -.23, -.32), (0, -.15, -.44)], .006, '#2b211b', 9, 4, feston=.12)
    [b.tube([p, A3(*p) * A3(1.15, 1.2, 1) - A3(0, .04, .03)], [.004, .001], '#4b3a2e', 4, 4, .7) for p in [(q * .12, -.23, z) for q in (1, -1) for z in (.0, .1, .2, .3)]]; b.fin('baudroie', dict(nage=2, l=1.3, lent=1))
@job
def vipere():
    b = Bete(); c = flanc('#10151b', '#2f4653', '#141a20', -.045, .045, .12, 60)
    b.corps([(.36, .025, .003, .003), (.34, .028, .020, .014), (.30, .022, .030, .030), (.24, .01, .032, .044), (.10, 0, .030, .042), (-.10, 0, .024, .034), (-.28, 0, .014, .020), (-.38, 0, .006, .010)], c, 40, 18, .2, .45); P = []
    for z, y, w, h in spl([(.23, -.035, .028, .012), (.31, -.055, .028, .010), (.38, -.052, .020, .008), (.415, -.035, .006, .004)], 10): a = np.arange(14) / 14 * 2 * pi; P += list(np.stack([w * np.cos(a), y + h * np.sin(a), np.full(14, z)], 1))
    b.add(P, grille(10, 14), '#1b252d', .25, .4); b.boule((0, -.012, .28), (.022, .03, .05), '#3a1414', .5)
    for q in (1, -1): [b.dent((q * x, -.045, z), (q * (x + .004), -.045 + l, z - .012), .0036) for x, z, l in ((.010, .400, .095), (.019, .375, .070), (.024, .345, .045), (.027, .315, .03))]; [b.dent((q * x, .012, z), (q * x, .012 - l, z + .006), .0032) for x, z, l in ((.012, .345, .060), (.021, .325, .040), (.026, .30, .028))]; [b.lampe((q * .012, -.95 * np.interp(.22 - i * .031, [-.38, -.28, -.10, .10, .24], [.010, .020, .034, .042, .044]), .22 - i * .031), .0036) for i in range(17)]; b.aile([(0, 0, -.37), (0, q * .010, -.385)], [(0, q * .012, -.44), (0, q * .055, -.46)], .002, '#26323a', 7, 4); b.aile([(q * .028, -.02, .20), (q * .026, -.03, .19)], [(q * .06, -.05, .12), (q * .05, -.06, .13)], .002, '#26323a', 6, 4)
    b.tube([(0, .042, .17), (0, .13, .20), (0, .19, .30), (0, .17, .40)], [.004, .003, .002, .002], '#33454f', 18, 5); b.lampe((0, .168, .405), .009, '#0f8fc0'); b.aile([(0, -.018, -.26), (0, -.012, -.34)], [(0, -.055, -.31), (0, -.035, -.37)], .002, '#26323a', 7, 3); b.oeil((.024, .035, .315), .013, '#bfe2e6', .6); b.fin('vipere', dict(nage=2, l=.85))
@job
def grandgousier():
    b = Bete(); peau = lambda P, N: melange(P, H('#0c0a0c'), H('#33272c'), lisse(-.6, .9, bruit(P, 22) + N[:, 1] * .4))
    b.corps([(.42, .10, .002, .002), (.40, .10, .022, .016), (.30, .11, .040, .030), (.10, .07, .050, .055), (-.10, .02, .045, .055), (-.45, 0, .026, .034), (-1.0, .02, .012, .016), (-1.6, .06, .005, .006), (-1.95, .16, .002, .002)], peau, 60, 14, .6)
    U, Vv = 22, 12; P = []    # poche de la gueule : grande membrane en entonnoir
    for j in range(Vv):
        v = j / (Vv - 1); k = math.sin(v * pi * .55) ** .8
        for i in range(U): a = i / U * 2 * pi; o = 1 - v; z = .40 - v * .52 + .05 * math.sin(a) * o; P.append((math.cos(a) * (.17 * o ** .55 + .02) * (1 + .25 * math.sin(v * pi)), .02 - .10 * min(1, v * 3) * o ** .4 + math.sin(a) * (.09 + .12 * math.sin(min(1, v * 2.4) * pi / 2)) * o ** .5 + .012 * math.sin(a), z - .10 * (math.sin(a) < 0) * abs(math.sin(a)) * o))
    f = grille(Vv, U); b.add(np.concatenate([P, A3(0, 0, .004) + np.array(P) * A3(.97, .97, 1)]), np.concatenate([f, f[:, ::-1] + U * Vv]), lambda P, N: melange(P, H('#1c1216'), H('#5a3038'), lisse(.1, .9, np.sin(np.arctan2(P[:, 1] + .06, P[:, 0]) * 18) * .5 + .5)), .45)
    b.tube([(math.cos(a) * .192, .02 + math.sin(a) * .102, .40 + (.05 if math.sin(a) > 0 else .15) * math.sin(a)) for a in np.linspace(0, 2 * pi, 17)], .010, '#2a1d22', 40, 6, .5); [b.lampe((.004 * (i % 2), .055 + .012 * i, -1.66 - i * .055), .009, '#c0184e') for i in range(6)]; b.oeil((.028, .115, .385), .010, '#cfd8da', .55); [b.lampe((q * .035, .085 - i * .02, .15 - i * .08), .004, '#0a70c8') for q in (1, -1) for i in range(4)]; b.fin('grandgousier', dict(nage=8, l=2.4))
@job
def vampire():
    b = Bete(); c = lambda P, N: melange(P, H('#3a070a'), H('#a02a22'), lisse(-.4, .9, bruit(P, 16) * .6 + N[:, 1] * .5))
    b.corps([(-.24, 0, .003, .003), (-.21, 0, .06, .06), (-.10, 0, .115, .11), (.04, 0, .12, .115), (.12, 0, .10, .095), (.16, 0, .06, .06)], c, 24, 24, .3); n = 48; m = 11; P = []
    for j in range(m): v = j / (m - 1); a = np.arange(n) / n * 2 * pi; e = np.cos(a * 8) * .5 + .5; r = .09 + .19 * math.sin(v * 1.9) ** 1.1; z = .10 + v * (.30 + .16 * e ** 3); P += list(np.stack([np.cos(a) * r * (1 - .10 * v * (1 - e)), np.sin(a) * r * (1 - .10 * v * (1 - e)), z], 1))
    f = grille(m, n); b.add(np.concatenate([P, np.array(P) * A3(.955, .955, 1) + A3(0, 0, .004)]), np.concatenate([f, f[:, ::-1] + n * m]), lambda P, N: melange(P, H('#1a0406'), H('#8a201c'), lisse(.0, .8, np.cos(np.arctan2(P[:, 1], P[:, 0]) * 8) * .5 + .5)), .35)
    for i in range(8): t = i / 8 * 2 * pi; [b.tube([(math.cos(t) * r, math.sin(t) * r, z), (math.cos(t) * r * .80, math.sin(t) * r * .80, z + .03)], [.004, .001], '#e8b0a0', 4, 4, .4) for r, z in ((.19, .22), (.245, .29), (.27, .36), (.272, .43))]; b.lampe((math.cos(t) * .262, math.sin(t) * .262, .555), .008, '#0a80c8')
    for q in (1, -1): b.aile([(q * .075, .05, -.14), (q * .10, .05, -.05)], [(q * .24, .11, -.20), (q * .25, .11, -.10)], .010, c, 10, 5, feston=0, rayons=.05, courbe=.02); b.lampe((q * .055, .075, -.17), .010, '#1090c0')
    b.oeil((.092, .02, .085), .034, '#5fb8ff', .45); b.fin('vampire', dict(nage=4, l=.9, axe=1))
@job
def dumbo():
    b = Bete(); c = lambda P, N: melange(P, H('#d98a5a'), H('#f6d3b2'), lisse(-.5, .8, bruit(P, 14) * .4 + N[:, 1] * .7)); n = 40; m = 16; P = []
    for j in range(m): v = j / (m - 1); a = np.arange(n) / n * 2 * pi; e = np.cos(a * 8) * .5 + .5; r = .15 * math.sin(min(1, v * 2.2) * pi / 2) + max(0, v - .5) * .34; y = .20 - .42 * v - .06 * e ** 2 * max(0, v - .6) * 2; P += list(np.stack([np.cos(a) * r * (1 + .06 * (e - .5) * v), np.full(n, 0) + y, np.sin(a) * r * (1 + .06 * (e - .5) * v)], 1))
    f = grille(m, n); k = 9 * n; b.add(np.concatenate([P, np.array(P)[k - n * 2:] * A3(.94, 1, .94) - A3(0, .012, 0)]), np.concatenate([f[:, ::-1], grille(m - 7, n) + n * m]), c, .3)
    for i in range(8): t = i / 8 * 2 * pi; x, z = math.cos(t), math.sin(t); b.tube([(x * .20, -.12, z * .20), (x * .27, -.20, z * .27), (x * .33, -.28, z * .33), (x * .37, -.27, z * .37)], [.020, .016, .010, .002], c, 10, 7, .3); [b.boule((x * r * .94, y - .012, z * r * .94), .007, '#fff0dc', .3, n=6, m=4) for r, y in ((.24, -.175), (.28, -.225), (.32, -.27))]
    for q in (1, -1): b.aile([(q * .125, .10, .045), (q * .125, .12, -.045)], [(q * .33, .20, .075), (q * .34, .22, -.07)], .013, c, 10, 6, feston=0, rayons=.04, courbe=.03 * q)
    b.oeil((.128, .035, .075), .027, '#3a2a22', .3); b.tube([(0, -.02, .15), (0, -.035, .185)], [.022, .016], c, 5, 8, .3); b.fin('dumbo', dict(nage=9, l=.7))
@job
def cachalot():
    c = Corps(); fuseau(c, [(7.25, .34, .30, .45), (7.12, .32, .66, .88), (6.7, .30, .86, 1.12), (5.6, .28, 1.02, 1.28), (3.8, .20, 1.14, 1.38), (1.6, .05, 1.16, 1.33), (-1.0, 0, .98, 1.13), (-3.6, .05, .56, .72), (-5.6, .10, .25, .34), (-6.6, .12, .12, .16)]); c.tb([(0, -1.02, 2.7, .30), (0, -1.10, 3.8, .24), (0, -1.02, 5.2, .15), (0, -.95, 5.7, .10)], 6, .8)
    for i in range(6): c.el((0, 1.02 - i * .15, -1.9 - i * .62), (.14, .34 - i * .035, .34))
    for s in (1, -1): c.tb([(s * .85, -.55, 2.0, .30), (s * 1.45, -.95, 1.5, .26), (s * 1.75, -1.15, 1.0, .10)], 5); c.tb([(0, .12, -6.3, .20), (s * .8, .13, -6.75, .17), (s * 1.75, .13, -7.25, .05)], 5); c.tb([(0, .12, -6.4, .18), (s * .55, .12, -7.0, .12), (s * 1.5, .13, -7.35, .04)], 5)
    def d(P): k = np.sin(P[:, 2] * 5.2 + bruit(P, 1.5) * 2) * lisse(3.0, .5, P[:, 2]) * lisse(-6, -3, P[:, 2]) * lisse(.9, .2, np.abs(N0(P))) ; return P * (1 + np.stack([k, k * .4, k * 0], 1) * .016)
    N0 = lambda P: P[:, 1] / 1.4
    P, F = c.maille(.075, 9000, 5, d); b = Bete()
    def p(P, N): q = flanc('#3b3c3e', '#55565a', '#7c7c7e', -1.3, 1.1, .14, 2.4)(P, N); g = np.exp(-((P[:, 1] + .80) / .05) ** 2) * (P[:, 2] > 2.6) * (np.abs(P[:, 0]) > .1); r = lisse(.72, .92, np.sin(P[:, 1] * 9 + P[:, 2] * 3.1 + 3 * bruit(P, 1.1))) * (P[:, 2] > 3.2); q = q * (1 - .6 * g[:, None]); return q * (1 - .35 * r[:, None]) + H('#b9b8b4')[None] * .35 * r[:, None]
    b.add(P, F, p, .42); b.oeil((.98, -.42, 3.05), .075, '#6a5a44', .5); [b.dent((s * .13, -.90, 3.5 + i * .19), (s * .13, -.78, 3.5 + i * .19), .035) for s in (1, -1) for i in range(11)]; b.fin('cachalot', dict(nage=1, l=14), dist=1.2)

# ------------------------------------------------------------------ abysses et fosse
@job
def concombre():   # Enypniastes : concombre nageur, transparent et rouge
    b = Bete(); c = lambda P, N: melange(P, H('#7a1226'), H('#f0708a'), lisse(-.6, .8, bruit(P, 13) + N[:, 1] * .5)); b.corps([(.24, .02, .003, .003), (.21, .02, .06, .05), (.10, .01, .095, .085), (-.05, 0, .085, .08), (-.18, -.01, .05, .05), (-.24, -.01, .003, .003)], c, 26, 22, .15)
    b.aile([(-.09, .05, .16), (0, .09, .19), (.09, .05, .16)], [(-.22, .20, .22), (0, .30, .28), (.22, .20, .22)], .006, '#ff8fa6', 23, 6, feston=.16, courbe=.04); b.aile([(-.06, .0, -.16), (0, .03, -.20), (.06, 0, -.16)], [(-.15, .02, -.28), (0, .08, -.33), (.15, .02, -.28)], .005, '#ff8fa6', 15, 5, feston=.15); [b.tube([(x * .03, -.02, .215), (x * .07, -.05 - abs(x) * .01, .27), (x * .09, -.09, .28)], [.010, .008, .012], '#ffb0a0', 7, 6, .3) for x in (-1.5, -.9, -.3, .3, .9, 1.5)]; b.tube([(0, -.02, .2), (.03, -.03, .08), (-.03, -.02, -.05), (.0, -.01, -.18)], .024, '#7a1408', 16, 7, .3, em=9); b.fin('concombre', dict(nage=4, l=.6, axe=1))
@job
def limace():      # poisson-limace des fosses
    b = Bete(); c = lambda P, N: melange(P, H('#e8a8a4'), H('#f8e4de'), lisse(-.5, .6, bruit(P, 11) * .6 + N[:, 1] * .5)) * (1 - .22 * (np.exp(-((P[:, 2] - .20) / .10) ** 2) * (P[:, 1] < -.01))[:, None] * A3(.1, 1, 1))
    b.corps([(.40, .0, .004, .004), (.385, .0, .055, .035), (.32, .005, .095, .075), (.20, 0, .10, .095), (.05, 0, .065, .072), (-.15, .0, .030, .045), (-.38, .0, .010, .022), (-.55, 0, .002, .006)], c, 40, 22, .15)
    for q in (1, -1): b.aile([(0, q * .070, .06), (0, q * .036, -.20), (0, q * .006, -.54)], [(0, q * .125, .0), (0, q * .080, -.24), (0, q * .020, -.60)], .004, '#f4cfc8', 25, 4, feston=.08, rayons=.10); b.aile([(q * .085, .0, .24), (q * .055, -.075, .26)], [(q * .20, -.02, .12), (q * .10, -.13, .16)], .005, '#f6d4cc', 13, 5, feston=.14)
    b.oeil((.066, .036, .345), .012, '#2a2224', .3); b.tube([(-.045, -.014, .365), (0, -.018, .398), (.045, -.014, .365)], .004, '#b56a66', 9, 5); b.fin('limace', dict(nage=2, l=1.0))
@job
def amphipode():
    b = Bete(); c = lambda P, N: melange(P, H('#e08a4a'), H('#fbe0c0'), lisse(-.4, .8, N[:, 1] + bruit(P, 30) * .3)); n = 11
    for i in range(n): t = i / (n - 1); a = .5 - t * 2.1; r = .034 * (1 - .55 * t) + .006; y, z = .10 * math.sin(a + 1.0) - .06, .115 * math.cos(a + 1.35) * 1 - t * .02; b.boule((0, y, z), (r * .72, r * 1.15, .022), c, .2, n=12, m=7); [b.tube([(q * r * .5, y - r * .6, z), (q * (r * .9 + .012), y - r - .022, z + .010), (q * (r * .7 + .012), y - r - .052 - .01 * (i % 3), z - .012)], [.005, .0035, .001], '#f0b98a', 6, 4, .3) for q in (1, -1) if i < 9]; tete = (y, z) if i == 0 else tete
    y, z = tete; b.oeil((.020, y + .012, z + .018), .009, '#b02a1a', .2); [b.tube([(q * .010, y + .01, z + .025), (q * .03, y + .05, z + .08), (q * .05, y + .02, z + .17)], [.003, .002, .0006], '#f3c79c', 10, 4, .3) for q in (1, -1)]; b.fin('amphipode', dict(nage=2, l=.3))
@job
def cochon():      # cochon de mer, sur le fond
    b = Bete(); c = lambda P, N: melange(P, H('#b06a9a'), H('#f0c4dc'), lisse(-.5, .7, bruit(P, 14) * .5 + N[:, 1] * .7)); b.corps([(.17, .10, .003, .003), (.155, .10, .045, .038), (.06, .115, .075, .066), (-.06, .115, .072, .062), (-.155, .10, .038, .034), (-.17, .10, .003, .003)], c, 20, 18, .3)
    for q in (1, -1): [b.tube([(q * .045, .08, z), (q * .085, .045, z + .008), (q * .09, .0, z)], [.018, .015, .013], c, 7, 7, .3) for z in (-.11, -.045, .025, .09)]; b.tube([(q * .03, .165, .07), (q * .05, .235, .09), (q * .055, .29, .05)], [.012, .008, .002], c, 9, 6, .3)
    [b.tube([(x * .02, .085, .155), (x * .035, .05, .195), (x * .04, .02, .20)], [.009, .008, .012], '#ffd9e6', 6, 6, .3) for x in (-1.5, -.5, .5, 1.5)]; b.fin('cochon', dict(nage=0, l=.4))
@job
def crabe():
    b = Bete(); c = lambda P, N: melange(P, H('#cfc4a8'), H('#fbf6e6'), lisse(-.4, .8, N[:, 1])); b.boule((0, .07, 0), (.075, .035, .085), c, .5, n=18, m=12); b.oeil((.022, .088, .082), .006, '#d8c8b8', .2)
    for q in (1, -1):
        for i in range(4): a = -.9 + i * .55; x, z = math.cos(a), math.sin(a); b.tube([(q * .06, .06, z * .05 - .01), (q * (.08 + .07 * x), .115, z * .13 - .01), (q * (.09 + .15 * x), .0, z * .23 - .01)], [.010, .009, .002], c, 9, 6, .5)
        b.tube([(q * .055, .06, .07), (q * .13, .09, .15), (q * .09, .055, .26)], [.013, .015, .017], c, 11, 8, .5); [b.tube([(q * (.09 - o * .012), .055 + o * .008, .255), (q * (.085 - o * .02), .055 + o * .012, .29), (q * .075, .055 + o * .003, .325)], [.011, .009, .002], c, 6, 6, .4) for o in (1, -1)]
        for k in range(34): t = rnd.random(); p = A3(q * (.10 + .03 * math.sin(t * 3)), .075 - t * .015, .12 + t * .14); d = rnd.normal(size=3); d /= np.linalg.norm(d); b.tube([p, p + d * .022, p + d * .035 - A3(0, .01, 0)], [.0014, .001, .0004], '#e9d79a', 3, 3, .9)
    b.fin('crabe', dict(nage=0, l=.6), ao=10)
def roche(P, ): return melange(P, H('#1d1a19'), H('#6a5a4a'), lisse(-.5, .9, bruit(P, 1.7) * .6 + bruit(P, 5.1, 2) * .4))
@job
def cheminee():
    b = Bete()
    for x, z, h, r, s in ((0, 0, 7.5, .95, 1), (1.5, .7, 4.6, .62, 2), (-1.2, .9, 3.4, .55, 3), (.3, -1.4, 5.4, .6, 4), (-1.6, -.9, 2.0, .5, 5)):
        n, m = 22, 30; P = []
        for j in range(m): v = j / (m - 1); a = np.arange(n) / n * 2 * pi; R = r * (1.55 * (1 - v) ** 1.6 + .42 + .10 * math.sin(v * 17 + s) + .05 * math.sin(v * 41 + s * 3)); R = R * (1 + .16 * np.sin(a * 3 + v * 6 + s) + .10 * np.sin(a * 7 - v * 15)); w = .28 * math.sin(v * 3 + s) * v; P += list(np.stack([x + w + np.cos(a) * R, np.full(n, h * v - .15) + .05 * np.sin(a * 5), z + w * .6 + np.sin(a) * R], 1))
        b.add(P, grille(m, n)[:, ::-1], lambda P, N, h=h: melange(P, roche(P), H('#a08a62'), lisse(.45, .9, bruit(P, 3.2, 5)) * .8 + 0) if False else roche(P) * (1 - .0) + (H('#8a6a3a') - H('#1d1a19'))[None] * (lisse(.35, .9, bruit(P, 2.6, 5)) * .5)[:, None], .95)
        w = .28 * math.sin(3 + s); b.boule((x + w, h - .16, z + w * .6), (r * .30, .05, r * .30), '#c23a06', .5, em=9, n=12, m=6)
    b.fin('cheminee', dict(tetes=[[round(x + .28 * math.sin(3 + s), 2), h, round(z + .168 * math.sin(3 + s), 2), r] for x, z, h, r, s in ((0, 0, 7.5, .95, 1), (1.5, .7, 4.6, .62, 2), (.3, -1.4, 5.4, .6, 4))]), dist=.9)
@job
def vers():
    b = Bete()
    for i in range(26):
        a, d = i * 2.4, .16 * math.sqrt(i); x, z = math.cos(a) * d, math.sin(a) * d; h = 1.5 - d * .8 + rnd.random() * .5; l = A3(math.cos(a) * d * .5, 0, math.sin(a) * d * .5); p = A3(x, -.1, z); t = p + l + A3(0, h, 0); b.tube([p, p + l * .4 + A3(0, h * .5, 0), t], [.030, .032, .036], lambda P, N: melange(P, H('#b9ad92'), H('#f4efe2'), lisse(.0, 1.4, P[:, 1])), 8, 8, .6)
        for k in range(5): u = k / 5 * 2 * pi + i; o = A3(math.cos(u), 0, math.sin(u)); b.tube([t - A3(0, .02, 0), t + o * .035 + A3(0, .10, 0), t + o * .045 + A3(0, .22, 0)], [.020, .026, .004], '#c4141c', 6, 5, .4)
    b.fin('vers', dict(nage=0, l=2), ao=12, dist=.3)
@job
def eponge_verre():
    b = Bete(); n, m = 18, 14
    for j in range(m):
        v = j / (m - 1); r = .07 + .20 * math.sin(v * 2.2) ** 1.3; y = v * 1.1; b.tube([(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, 2 * pi, 19)], .011, '#dff2ee', 28, 4, .15)
    for q in (1, -1):
        for i in range(n): b.tube([(math.cos(i / n * 2 * pi + q * v * 1.8) * (.07 + .20 * math.sin(v * 2.2) ** 1.3), v * 1.1, math.sin(i / n * 2 * pi + q * v * 1.8) * (.07 + .20 * math.sin(v * 2.2) ** 1.3)) for v in np.linspace(0, 1, 8)], .009, '#c9e6e4', 13, 3, .15)
    b.tube([(0, -.4, 0), (0, .02, 0)], [.05, .08], '#a9c4c0', 5, 8, .4); b.fin('eponge_verre', dict(nage=0, l=1), ao=6)
@job
def epave_fond():   # avant d'un vapeur, planté dans la vase
    b = Bete(); L, HH, n = 34., 9.5, 60; m = 17
    def rouille(P, N): k = bruit(P, .9) * .5 + bruit(P, 2.7, 3) * .5; c = melange(P, H('#2a1a12'), H('#8a4a22'), lisse(-.5, .7, k)); v = lisse(.55, .9, np.sin(P[:, 2] * 5 + np.sin(P[:, 0] * 3)) * .5 + .5) * lisse(HH, HH - 6, P[:, 1]); c = c * (1 - .35 * v[:, None]); t = lisse(.3, .8, bruit(P, 1.6, 7)); return c * (1 - .5 * t[:, None]) + H('#2f4a4a')[None] * .5 * t[:, None]
    for q in (1, -1):
        P = []; dem = lambda z, v: 4.6 * min(1, ((L * .5 - z + 2.2 * v) / 15.)) ** .62 * (.55 + .45 * v ** .6) if z < L * .5 + 2.2 * v else 0
        for j in range(m): v = j / (m - 1); zs = np.linspace(-L * .5, L * .5 + 2.2 * v, n); P += [(q * max(.03, dem(z, v)) + .05 * q * math.sin(z * 1.9 + v * 4), v * HH - 1.2, z) for z in zs]
        P = np.array(P); f = grille(m, n, False); cz = P[f].mean(1); trou = (np.abs(cz[:, 2] + 6 - q * 3) < 2.3 + np.sin(cz[:, 1] * 3)) & (cz[:, 1] > .8) & (cz[:, 1] < 4.6) & (q > 0) | (cz[:, 2] < -L * .5 + 2.2 + 1.8 * np.sin(cz[:, 1] * 2.1 + q)); f = f[~trou]; f = f if q < 0 else f[:, ::-1]; ep = P - A3(q * .10, 0, 0); b.add(np.concatenate([P, ep]), np.concatenate([f, f[:, ::-1] + len(P)]), rouille, .9)
        for z in np.arange(-13, 15, 2.2): x = dem(z, 1); x2 = dem(z + 2.2, 1); [b.tube([(q * x, HH - 1.2, z), (q * x, HH - .1, z)], .05, rouille, 3, 6, .9), b.tube([(q * x, HH - .15, z), (q * x2, HH - .15 - .1 * ((z * 7) % 3), z + 2.2)], .045, rouille, 5, 6, .9)]
    zs = np.linspace(-L * .5 + 1.5, L * .5 + 1.4, 40); P = np.array([(x * max(.05, dem(z, .97)) * .99, HH - 1.32 + .10 * math.sin(z * 1.3 + x * 3), z) for z in zs for x in np.linspace(-1, 1, 9)]); f = grille(40, 9, False); cz = P[f].mean(1); f = f[~((np.abs(cz[:, 0]) < 2.0) & (np.abs(cz[:, 2] - 1.5) < 2.6))]; b.add(P, f[:, ::-1], lambda P, N: rouille(P, N) * .8, .95)
    g = Geo(); R = dict(col='#5a3520', rough=.95)
    for a, c, d in (((0, HH - .2, -9), (6.4, 2.6, 5.5), 0), ((0, HH + 2.2, -9.5), (5.0, 2.3, 3.8), 0)): g.box(a, c, .08, 2, **R); [g.box((a[0] + x, a[1] + .25, a[2] + c[2] / 2 + .02), (.75, .8, .1), .02, col='#0c1214', rough=.2) for x in (-1.6, -.5, .6, 1.7)]
    for s in (1, -1): g.box((0, HH - .9, 1.5 + s * 2.6), (4.1, .55, .14), .02, **R); g.box((s * 2.0, HH - .9, 1.5), (.14, .55, 5.2), .02, **R)
    g.cyl((0, HH - 1.3, 6.5), (.7, HH + 9.5, 5.2), .26, .13, n=12, **R); g.cyl((.35, HH + 4.2, 5.9), (3.6, HH + 7.6, 6.6), .10, .05, n=8, **R); [g.cyl((s * 1.1, HH - 1.3, 11.5), (s * 1.1, HH - .7, 11.5), .28, n=12, **R) for s in (1, -1)]; g.cyl((-.9, HH - .75, 9.6), (.9, HH - .75, 9.6), .42, n=14, **R); b.geo(g)
    for s in (1, -1): b.tube([(s * 1.4, HH - 2.4, 14.6), (s * 1.75, HH - 3.6, 14.8), (s * 1.75, HH - 5, 14.7)], .10, rouille, 9, 7, .9); b.tube([(s * 1.75, HH - 4.7, 14.0), (s * 1.8, HH - 5.3, 14.7), (s * 1.75, HH - 4.7, 15.4)], [.05, .16, .05], rouille, 9, 7, .9)
    for i in range(130): q = 1 if i % 2 else -1; z = rnd.uniform(-13, 14); v = rnd.uniform(.25, .95); x = q * (dem(z, v) + .06); y = v * HH - 1.2; l = rnd.uniform(.3, 1.5); b.tube([(x, y, z), (x + q * .06, y - l * .5, z), (x + q * .02, y - l, z)], [.09, .07, .01], '#a5562a' if i % 3 else '#6a3015', 5, 5, .95)
    b.fin('epave_fond', dict(nage=0, l=34), ao=16, dist=2.4, creux=.3)
@job
def balise():       # la marque des 10 000 mètres
    g = Geo(); J = dict(col='#f2b81e', rough=.4, metal=.2); N = dict(col='#14181d', rough=.5, metal=.3); T = dict(col='#c7ccd0', rough=.3, metal=.8)
    for i in range(3): a = i / 3 * 2 * pi; g.cyl((0, 1.5, 0), (math.cos(a) * 1.5, .1, math.sin(a) * 1.5), .07, n=10, **T); g.cyl((math.cos(a) * 1.5, -.05, math.sin(a) * 1.5), (math.cos(a) * 1.5, .12, math.sin(a) * 1.5), .28, n=18, **N)
    g.lathe([(1.2, .02), (1.25, .55), (1.9, .62), (2.0, .55), (2.05, .02)], 28, 'y', **J); g.cyl((0, 2.0, 0), (0, 5.6, 0), .06, n=10, **T); g.lathe([(5.55, .02), (5.6, .14), (5.8, .14), (5.86, .02)], 16, 'y', col='#10a0b0', em=9)
    g.box((0, 3.05, .05), (3.7, 1.35, .08), .03, 2, **N); g.text('10 000 M', .74, .05, bold=.012, at=(0, 3.22, .11), col='#1c98a8', em=9); g.text('GRANDE FOSSE DU BÉNIN', .235, .04, bold=.004, at=(0, 2.62, .11), col='#b07a08', em=9)
    g.box((.62, 5.0, 0), (.42, .82, .03), 0, col='#045a2c', rough=.6, em=9); g.box((1.32, 5.205, 0), (.98, .41, .03), 0, col='#a08004', rough=.6, em=9); g.box((1.32, 4.795, 0), (.98, .41, .03), 0, col='#8a060a', rough=.6, em=9); [g.lathe([(0, .07), (.06, .05), (.061, .001)], 12, 'y', at=(math.cos(a) * .62, 1.55, math.sin(a) * .62), col='#b89858', em=9) for a in np.arange(6) / 6 * 2 * pi]
    b = Bete(); b.geo(g); b.fin('balise', dict(nage=0, l=4), ao=10, dist=.8)

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for f in JOBS:
        if not SEUL or f.__name__ in SEUL: f()
    pk.save(sys.argv[1] + '/abysse' + ('_' + SEUL[0] if SEUL else ''))
