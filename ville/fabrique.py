# Fabrique l'homme et la femme personnalisables (garde-robe, coiffures, visage, teints) -> web/assets/*.glb
#   blender -b --factory-startup --python fabrique.py -- homme femme
import sys, os, math, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'balade'))
import build as B
import mh, bpy
import numpy as np
from PIL import Image
from mathutils import Quaternion

OUT = os.path.join(HERE, 'web', 'assets'); os.makedirs(OUT, exist_ok=True)
B.TMP = os.path.join(HERE, 'tex'); os.makedirs(B.TMP, exist_ok=True)

TEINTS = {'clair': ((.78, .58, .47), (.66, .36, .36)), 'mat': ((.55, .35, .23), (.52, .27, .26)), 'fonce': ((.33, .19, .12), (.38, .19, .17))}
VISAGE = {'nez': ['nose/nose-scale-horiz-incr'], 'levres': ['mouth/mouth-lowerlip-volume-incr', 'mouth/mouth-upperlip-volume-incr'],
          'machoire': ['chin/chin-bones-incr'], 'menton': ['chin/chin-prominent-incr'], 'rond': ['head/head-round'], 'ovale': ['head/head-oval']}

def peau(c, sexe, keep):
    V = c.V
    for k, lst in VISAGE.items():
        d = np.zeros_like(V)
        for rel in lst:
            i, dd = mh.target(rel); d[i] += dd
        c.morphs[k] = mh.to_bl(V + d) - c.P
    ank = c.J_('joint-l-ankle')[2]; knee = c.J_('joint-l-knee')[2]
    feet, _ = B.band_region(c, -1, ank - .03, ['foot_l', 'foot_r', 'ball_l', 'ball_r'])
    c.body_fidx = [i for i in c.B.G['body'] if not all(feet[v] for v in c.B.F[i])]
    base = c.name; texs = {}
    for t, (col, lip) in TEINTS.items():
        c.name = f'{base}_{t}'
        texs[t] = B.paint_skin(c, dict(skin=col, lip=lip, hair=(.07, .05, .04), brow=.05 if sexe == 'homme' else .036,
                                       beard=.3 if sexe == 'homme' else 0, scalp=.6, palm=.4 if t == 'clair' else .7), keep)
        shutil.copy(texs[t], os.path.join(OUT, f'{base}_peau_{t}.jpg'))
    c.name = base
    nz = c.J_('joint-neck')[2]
    def region(v):
        d = str(c.dom[v]); z = c.P[v, 2]
        if d.startswith(('spine', 'clavicle')): return 'encolure' if z > nz - .075 and abs(c.P[v, 0]) < .1 else 'torse'
        if d.startswith('upperarm'): return 'brashaut'
        if d.startswith(('pelvis', 'thigh', 'calf')): return 'bassin' if z > knee + .12 else 'jambes'
        return 'tete'
    groups = {}
    for i in c.body_fidx:
        r = [region(v) for v in c.B.F[i]]
        groups.setdefault(max(set(r), key=r.count), []).append(i)
    m = B.mat(base + '_peau', texs['mat'], rough=.5, spec=.35)
    for r, fidx in groups.items():
        ids, F, U = c.subset(fidx)
        ob = c.mesh('peau_' + r, c.P[ids], F, U, m, [c.vw[i] for i in ids], {k: v[ids] for k, v in c.morphs.items()} if r == 'tete' else None)
        ob.data.use_auto_smooth = True; ob.data.auto_smooth_angle = math.pi
        ob.data.normals_split_custom_set_from_vertices(c.N[ids].tolist())     # pas de couture visible entre les morceaux
    for g, col, rg in (('helper-upper-teeth', (.86, .83, .76), .25), ('helper-lower-teeth', (.82, .79, .72), .3), ('helper-tongue', (.55, .24, .26), .4)):
        ids, F, U = c.subset(c.B.G[g])
        c.mesh(g[7:], c.P[ids], F, U, B.mat(f'{base}_{g}', col=col, rough=rg), [{'head': 1.0}] * len(ids))

# ---------------- tissus clairs, teintés ensuite dans le jeu
def uni(v=.86): return lambda P, N: np.full((len(P), 3), v) * (1 + (B.vnoise(P, 30, 21) - .5) * .08)[:, None]
def jersey_imprime(c):
    zc = (c.J_('joint-neck')[2] + c.J_('joint-pelvis')[2]) / 2 + .1
    def f(P, N):
        col = uni(.9)(P, N)
        x = P[:, 0]; z = P[:, 2] - zc; a = np.arctan2(z, x); r = np.hypot(x, z)
        star = (r < .055 + .028 * np.cos(5 * (a - math.pi / 2))) & (N[:, 1] < -.2)
        ring = (np.abs(r - .105) < .006) & (N[:, 1] < -.2)
        return B.lerp(col, (.16, .16, .18), (star | ring) * 1.0)
    return f
def cuir(c):
    def f(P, N):
        col = np.full((len(P), 3), .7) * (1 + (B.vnoise(P, 220, 41) - .5) * .35 + (B.vnoise(P, 18, 42) - .5) * .25)[:, None]
        front = N[:, 1] < -.3
        zip_ = front & (np.abs(P[:, 0]) < .007)
        col = B.lerp(col, (.95, .95, .95), (zip_ & (np.sin(P[:, 2] * 900) > -.3)) * 1.0)
        seam = front & (np.abs(np.abs(P[:, 0]) - .085) < .003)
        return B.lerp(col, (.3, .3, .3), seam * 1.0)
    return f
def jeans(P, N):
    c = np.full((len(P), 3), .78) * (1 + (B.vnoise(P * [1, 1, .2], 350, 23) - .5) * .35 + (B.vnoise(P, 8, 24) - .5) * .25)[:, None]
    wear = np.exp(-((P[:, 2] - .72) / .16) ** 2) * B.sstep(.3, .9, -N[:, 1])
    return B.lerp(c, (1, 1, 1), wear * .5)
def cargo(P, N):
    c = uni(.8)(P, N)
    poche = (np.abs(P[:, 2] - .66) < .075) & (np.abs(N[:, 0]) > .7)
    c = B.lerp(c, (.62, .62, .62), poche * 1.0)
    return B.lerp(c, (.45, .45, .45), (poche & (np.abs(P[:, 2] - .71) < .006)) * 1.0)

def vetement(c, nom, inside, clamp, off, tours, tex_fn, rough, taille, haut, flare=0.):
    """vêtement lissé (sans détails du corps) ; à la taille, le haut passe toujours par-dessus le bas"""
    fidx = [i for i in c.B.G['body'] if sum(inside[v] for v in c.B.F[i]) >= 2]
    ids, F, U = c.subset(fidx); Q = clamp(c.P[ids], ids); N = c.N[ids]; n = len(ids)
    A = B.neighbours(n, F); mx = max(len(a) for a in A)
    idx = np.array([list(a) + [i] * (mx - len(a)) for i, a in enumerate(A)]); nb = np.array([len(a) for a in A])[:, None]
    edge = {}
    for f in F:
        for k in range(len(f)): e = tuple(sorted((f[k], f[(k + 1) % len(f)]))); edge[e] = edge.get(e, 0) + 1
    bord = np.zeros(n, bool); bord[[v for e, m in edge.items() if m == 1 for v in e]] = True
    def lap(X): return (X[idx].sum(1) - X * (mx - nb)) / nb - X
    def lisse(X, k, lam=.6, mu=-.61):
        for _ in range(k):
            for w in (lam, mu): D = lap(X) * w; D[bord] = 0; X = X + D
        return X
    Ns = N.copy()
    for _ in range(12): Ns = Ns + lap(Ns) * .6
    Ns /= np.linalg.norm(Ns, axis=1, keepdims=True)
    z = Q[:, 2]
    if haut: e_ = off + np.maximum(.024 - off, 0) * (1 - B.sstep(taille + .06, taille + .16, z))
    else: e_ = off + (.004 - off) * B.sstep(taille - .10, taille - .02, z)
    X = lisse(Q + Ns * e_[:, None], tours)
    for _ in range(4):                                        # ne rentre jamais dans la peau
        d = ((X - Q) * N).sum(1); mn = e_ * .45; low = d < mn; X[low] += N[low] * (mn - d)[low][:, None]
        X = X + np.where(bord[:, None], 0, lap(X) * .5)
    if flare:
        z0, z1 = X[:, 2].min(), X[:, 2].max(); X = X + Ns * [1, 1, 0] * (flare * B.sstep(z1 - (z1 - z0) * .5, z0, X[:, 2]))[:, None]
    X = X + Ns * (((B.vnoise(X * [1, 1, 2.6], 17, 11) - .5) * .008 + (B.vnoise(X, 42, 12) - .5) * .0025) * np.where(bord, .3, 1))[:, None]
    Nn = B.vnormals(X, F); ao = B.vertex_ao(X, Nn, F)
    pos, nor, occ, msk = B.raster(1024, X, Nn, ao, F, U); P = pos[msk].astype(float)
    col = tex_fn(P, nor[msk]) * (.5 + .5 * occ[msk] ** 1.1)[:, None] * (1 + (B.vnoise(P, 500, 13) - .5) * .14)[:, None]
    c.mesh(nom, X, F, U, B.mat(f'{c.name}_{nom}', B.save_tex(f'{c.name}_{nom}', col, msk, 1024, 86), rough=rough, double=True, spec=.22), [c.vw[i] for i in ids])

def garde_robe(c, sexe):
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]; knee = c.J_('joint-l-knee')[2]
    def haut(nom, spec, off, smooth, tex, rough, flare=0.):
        ins, cl = B.top_region(c, spec)
        vetement(c, nom, ins, cl, off, smooth, tex, rough, pel, True, flare)
    F = sexe == 'femme'
    haut('haut_tshirt', dict(sleeve=.5, neck=-.02, hem=-.03 if not F else .03), .011 if not F else .009, 14, jersey_imprime(c), .8)
    haut('haut_debardeur', dict(sleeve=.12, neck=-.02, hem=-.03 if not F else .035), .010 if not F else .007, 12, uni(.9), .8)
    haut('haut_sweat', dict(sleeve=1.93, neck=.005, hem=-.045 if not F else .015), .016 if not F else .015, 22, uni(.85), .95)
    haut('haut_veste', dict(sleeve=1.93, neck=0., hem=-.035 if not F else .025), .017 if not F else .015, 18, cuir(c), .38)
    legs = ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r']
    def bas(nom, z0, off, smooth, tex, rough, flare=0.):
        ins, cl = B.band_region(c, z0, pel + .075, legs)
        vetement(c, nom, ins, cl, off, smooth, tex, rough, pel, False, flare)
    bas('bas_jean', ank - .02, .012, 14, jeans, .85, .012)
    bas('bas_cargo', ank - .02, .024, 18, cargo, .9, .02)
    bas('bas_short', knee + .06, .019, 12, uni(.85), .85, .012)
    if F: B.skirt(c, 'bas_jupe', pel + .09 - (knee + .09), .06, uni(.85), .007)
    B.shoes(c, (.92, .92, .92), (.98, .98, .96), .45, 'pieds_baskets', -.012)
    B.shoes(c, (.55, .55, .55), (.2, .2, .2), .35, 'pieds_bottes', .11)

# ---------------- coiffures en mèches fines (cartes de cheveux)
def tex_meches():
    p = os.path.join(B.TMP, 'meches.png')
    w, h = 128, 512; g = np.random.default_rng(4)
    a = np.zeros((h, w), np.float32); v = np.zeros((h, w), np.float32)
    y = np.arange(h)
    for _ in range(110):
        x0 = g.uniform(3, w - 4); ln = int(h * g.uniform(.6, 1.0)); shade = g.uniform(.45, 1.0)
        x = x0 + np.sin(y / h * g.uniform(2, 7) + g.uniform(0, 6)) * g.uniform(.5, 2.5)
        for dx in (0, 1):
            xi = np.clip((x + dx).astype(int), 0, w - 1)
            fade = np.clip((ln - y) / (h * .18), 0, 1)
            sel = fade > g.uniform(0, .5, h) * .3
            a[y[sel], xi[sel]] = np.maximum(a[y[sel], xi[sel]], fade[sel] * (1 if dx == 0 else .8)); v[y[sel], xi[sel]] = shade
    v[v == 0] = .6
    rgb = np.stack([v * .9] * 3, -1)
    im = np.dstack([rgb, np.clip(a * 1.6, 0, 1)])
    Image.fromarray((im * 255).astype(np.uint8), 'RGBA').save(p); return p

def meches(c, nom, keep, n, longueur, ecart=.012, largeur=.016, ondule=.004, arriere=.55, frange=0., graine=3):
    """rubans fins qui suivent le crâne puis retombent"""
    h = c.h; C = h.head_center(); g = np.random.default_rng(graine)
    roots = h.scalp_points(n, keep, graine)
    neck_z = c.J_('joint-neck')[2]
    dos = c.P[:13380][np.abs(c.P[:13380, 2] - (neck_z - .09)) < .05][:, 1].max() + .022
    P, F, U, W = [], [], [], []
    face_z = C[2]
    for p in roots:
        u = (p - C) / np.linalg.norm(p - C); side = 1 if u[0] > 0 else -1
        az = abs(math.atan2(u[0], u[2])); az = side * min(max(az, 1.45 + .35 * g.random()) + g.normal(0, .05), math.pi); el = -.28 + g.normal(0, .06)
        end = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
        if frange and u[2] > .3 and u[1] > .5 and g.random() < frange: end = np.array([u[0] * 1.3 + .35, .38 + g.normal(0, .09), .97])
        end /= np.linalg.norm(end)
        om = math.acos(np.clip(u @ end, -1, 1)); pts = []; k1 = 6; lift = .02 + ecart * 10 * g.random()
        for i in range(k1):
            t = i / (k1 - 1)
            d = (math.sin((1 - t) * om) * u + math.sin(t * om) * end) / math.sin(om) if om > 1e-3 else u
            pts.append(mh.to_bl(C + d * (h.head_r(d[None])[0] + .012 + lift * math.sin(math.pi / 2 * min(1, t * 1.6)))))
        q = pts[-1]; L = longueur * g.uniform(.75, 1.05); bang = frange and end[2] > .5
        if bang: L = 0
        if L > .01:
            k2 = 7
            out = np.array([q[0] - mh.to_bl(C)[0], q[1] - mh.to_bl(C)[1], 0]); out /= np.linalg.norm(out) + 1e-9
            for i in range(1, k2):
                t = i / (k2 - 1)
                pt = q + out * (.018 * math.sin(t * 2.6)) + np.array([0, 0, -L * t]) + out * math.sin(t * 9 + p[0] * 30) * ondule
                if pt[2] < neck_z + .02 and pt[1] > -.02: pt[1] = max(pt[1], dos - abs(pt[0]) * .1 + g.uniform(-.004, .012))
                pts.append(pt)
        o = len(P); m = len(pts); Cb = mh.to_bl(C); u0 = g.uniform(0, .5)
        for i, pt in enumerate(pts):
            tg = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]; nr = pt - Cb; nr[2] *= .4
            sd = np.cross(tg, nr); sd /= np.linalg.norm(sd) + 1e-9
            wd = largeur * (1 - .45 * i / (m - 1)) / 2
            P.append(pt - sd * wd); P.append(pt + sd * wd)
            k = min(max((neck_z - pt[2]) / .12, 0), 1) * .7
            bw = {a_: b_ for a_, b_ in {'head': 1 - k, 'spine_03': k}.items() if b_ > 0}; W += [bw, bw]
        for i in range(m - 1):
            F.append([o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2])
            v0, v1 = 1 - i / (m - 1), 1 - (i + 1) / (m - 1)
            U.append([(u0, v0), (u0 + .5, v0), (u0 + .5, v1), (u0, v1)])
    c.mesh(nom, np.array(P), F, U, B.mat(f'{c.name}_{nom}', tex_meches(), rough=.42, alpha=True, double=True, spec=.4), W)

def afro(c, keep, ep=.06):
    """volume bouclé : cœur opaque arrondi vers la lisière + couches ajourées"""
    h = c.h; C = h.head_center(); V = c.V; fidx = []
    for i in c.B.G['body']:
        m = V[c.B.F[i]].mean(0); u = m - C; r = np.linalg.norm(u)
        if r < 2.0 and m[1] > c.J['joint-neck'][1] + .25 and keep(u / r): fidx.append(i)
    ids, F, U = c.subset(fidx); Q = c.P[ids]; A = B.neighbours(len(ids), F)
    edge = {}
    for f in F:
        for k in range(len(f)): e = tuple(sorted((f[k], f[(k + 1) % len(f)]))); edge[e] = edge.get(e, 0) + 1
    bord = np.array(sorted({v for e, m in edge.items() if m == 1 for v in e}))
    dist = np.linalg.norm(Q[:, None] - Q[bord][None], axis=2).min(1); t = np.sqrt(np.clip(dist / .055, 0, 1))
    N = Q - mh.to_bl(C); N /= np.linalg.norm(N, axis=1, keepdims=True)
    pos, nor, occ, msk = B.raster(512, Q, N, np.ones(len(Q)), F, U); P = pos[msk].astype(float)
    boucle = np.abs(np.sin(B.vnoise(P, 130, 51) * 14)) * .6 + B.vnoise(P, 420, 52) * .4
    for k in range(6):
        a = None if k == 0 else (boucle > .30 + .09 * k).astype(np.float32)
        col = np.full((len(P), 3), .6) * ((.45 + .12 * k) * (.55 + .8 * boucle))[:, None]
        tex = B.save_tex(f'{c.name}_afro{k}', col, msk, 512, alpha=a)
        X = Q + N * (.002 + (ep * (.72 + .07 * k) + (B.vnoise(Q, 60, 53) - .5) * .014) * t)[:, None]
        c.mesh(f'coif_afro_{k}', X, F, U, B.mat(f'{c.name}_afro{k}', tex, rough=.8, alpha=k > 0, double=True, spec=.12), [{'head': 1.0}] * len(ids))

def coiffures(c, sexe, keep):
    B.short_hair(c, (.62, .62, .62), keep, .009, 4, .62, name='coif_court_', res=512)
    afro(c, keep)
    if sexe == 'homme':
        meches(c, 'coif_mi', keep, 1700, .05, .011, .022, .003, .45, 0, 3)
        meches(c, 'coif_meche', B.keep_std(.5, -.35, .15), 1400, .012, .022, .022, .0, .8, .6, 5)
    else:
        meches(c, 'coif_long', keep, 2100, .27, .009, .022, .006, .6, 0, 3)
        meches(c, 'coif_carre', keep, 1900, .11, .011, .022, .002, .4, 0, 8)
    B.braids(c, (.62, .62, .62), keep, 190, (.2, .3) if sexe == 'femme' else (.07, .12))

# ---------------- accessoires
def anneau(P, F, U, centre, axe_x, axe_y, rx, ry, r, n=28, m=6, carre=.7):
    o = len(P); nz = np.cross(axe_x, axe_y)
    for i in range(n):
        a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
        d = axe_x * rx * math.copysign(abs(ca) ** carre, ca) + axe_y * ry * math.copysign(abs(sa) ** carre, sa)
        rad = d / np.linalg.norm(d)
        for j in range(m):
            b = 2 * math.pi * j / m
            P.append(centre + d + rad * math.cos(b) * r + nz * math.sin(b) * r)
    for i in range(n):
        for j in range(m):
            F.append([o + i * m + j, o + ((i + 1) % n) * m + j, o + ((i + 1) % n) * m + (j + 1) % m, o + i * m + (j + 1) % m]); U.append([(.5, .5)] * 4)

def barre(P, F, U, pts, r, m=6):
    o = len(P)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t)
        a = np.cross(t, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(t, a)
        for j in range(m):
            th = 2 * math.pi * j / m; P.append(p + (a * math.cos(th) + b * math.sin(th)) * r)
    for i in range(len(pts) - 1):
        for j in range(m):
            F.append([o + i * m + j, o + i * m + (j + 1) % m, o + (i + 1) * m + (j + 1) % m, o + (i + 1) * m + j]); U.append([(.5, .5)] * 4)

def accessoires(c):
    body = c.P[:13380]
    eL, eR = c.J_('joint-l-eye'), c.J_('joint-r-eye')
    front = body[(np.abs(body[:, 2] - eL[2]) < .025) & (np.abs(body[:, 0]) < .075)][:, 1].min() - .006
    X, Z = np.array([1., 0, 0]), np.array([0, 0, 1.])
    P, F, U = [], [], []; LP, LF, LU = [], [], []
    hc = c.h.head_center()
    for e, s in ((eL, 1), (eR, -1)):
        ctr = np.array([e[0] + s * .002, front, e[2] - .002])
        anneau(P, F, U, ctr, X, Z, .026, .019, .0022)
        o = len(LP); LP.append(ctr)
        for i in range(28):
            a = 2 * math.pi * i / 28; ca, sa = math.cos(a), math.sin(a)
            LP.append(ctr + X * .026 * math.copysign(abs(ca) ** .7, ca) + Z * .019 * math.copysign(abs(sa) ** .7, sa))
        for i in range(28): LF.append([o, o + 1 + i, o + 1 + (i + 1) % 28]); LU.append([(.5, .5)] * 3)
        side = body[(np.abs(body[:, 2] - e[2]) < .012) & (body[:, 0] * s > 0) & (body[:, 1] < mh.to_bl(hc)[1] + .02)]
        xs = np.abs(side[:, 0]).max() + .004
        barre(P, F, U, [ctr + X * s * .027, np.array([s * xs, front + .025, e[2] + .004]), np.array([s * (xs + .004), mh.to_bl(hc)[1] + .012, e[2] + .004]), np.array([s * xs, mh.to_bl(hc)[1] + .04, e[2] - .022])], .0022)
    barre(P, F, U, [eL * [0, 0, 1] + [eL[0] - .024, front, .006], np.array([0, front - .004, eL[2] + .01]), eR * [0, 0, 1] + [eR[0] + .024, front, .006]], .0019)
    W = lambda k: [{'head': 1.0}] * k
    c.mesh('acc_lunettes_m', np.array(P), F, U, B.mat(c.name + '_monture', col=(.05, .05, .05), rough=.25, spec=.6), W(len(P)))
    c.mesh('acc_lunettes_v', np.array(LP), LF, LU, B.mat(c.name + '_verre', col=(.02, .03, .05), rough=.03, spec=1.0, double=True), W(len(LP)))
    # casquette
    h = c.h; C = h.head_center(); n = np.array([0, 1, -.28]); n /= np.linalg.norm(n); a = np.cross(n, [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(n, a)
    NU, NV = 48, 14; vmax = math.acos(.22); V_, F_, U_ = [], [], []
    for j in range(NV + 1):
        th = vmax * j / NV
        for i in range(NU):
            ph = 2 * math.pi * i / NU; d = n * math.cos(th) + (a * math.cos(ph) + b * math.sin(ph)) * math.sin(th)
            V_.append(mh.to_bl(C + d * (h.head_r(d[None])[0] + .11 + .06 * math.cos(th) ** 4)))
    for j in range(NV):
        for i in range(NU):
            F_.append([j * NU + i, (j + 1) * NU + i, (j + 1) * NU + (i + 1) % NU, j * NU + (i + 1) % NU]); U_.append([(.5, .5)] * 4)
    ring = np.array(V_[-NU:]); fi = int(np.argmin(ring[:, 1])); o = len(V_)
    for k in range(13):
        i = (fi - 9 + k * 1.5) % NU; i0 = int(i); p = ring[i0] * (1 - (i - i0)) + ring[(i0 + 1) % NU] * (i - i0)
        t = math.sin(math.pi * (k + .6) / 13.2)
        V_.append(p); V_.append(p + np.array([p[0] * .12, -.085 * t, -.014 * t]))
    for k in range(12):
        F_.append([o + 2 * k, o + 2 * k + 1, o + 2 * k + 3, o + 2 * k + 2]); U_.append([(.5, .5)] * 4)
    c.mesh('acc_casquette', np.array(V_), F_, U_, B.mat(c.name + '_casquette', col=(.85, .85, .85), rough=.8, double=True), W(len(V_)))

# ---------------- animations : marche, repos, course, salut
def course(c, ph):
    rot, aim, local = {}, {}, {}
    s = math.sin(ph)
    for sd, o in (('l', 0), ('r', math.pi)):
        p = ph + o
        a = .72 * math.sin(p) + .12
        k = .25 + 1.55 * max(0, math.cos(p)) ** 1.3 + .25 * max(0, -math.cos(p))
        B.leg_aim(aim, c, sd, a, k, .03, -.3 * max(0, math.sin(p)) + .5 * max(0, -math.sin(p - .5)))
    for sd, sg, v in (('l', 1, s), ('r', -1, -s)):
        aim[f'upperarm_{sd}'] = (sg * .22, v * .75, -1)
        aim[f'lowerarm_{sd}'] = (sg * .02, v * .5 - 1.0, -.15 + .25 * -v)
    rot['pelvis'] = mh.E(x=.1, z=.14 * s)
    rot['spine_01'] = mh.E(x=.12); rot['spine_03'] = mh.E(x=.06, z=-.24 * s)
    rot['neck_01'] = mh.E(x=-.14); rot['head'] = mh.E(x=-.08, z=.08 * s)
    B.fingers(local, .9)
    return rot, aim, local

def salut(c, t):
    rot, aim, local = B.idle(c, 0, {})
    k = min(1, t * 4, (1 - t) * 4); k = max(0, k) ** .7
    w = math.sin(t * math.pi * 8)
    def mix(a, b): return tuple(np.array(a) * (1 - k) + np.array(b) * k)
    aim['upperarm_r'] = mix(aim['upperarm_r'], (-.9, -.35, .12))
    aim['lowerarm_r'] = mix(aim['lowerarm_r'], (-.15 + .45 * w, -.2, 1))
    rot['head'] = mh.E(y=.08 * k)
    B.fingers(local, .1)
    return rot, aim, local

def animer(c):
    st = dict(hip=.43, knee=.95, arm=.3, roll=.04, out=.19)
    P_ = mh.Poser(c.h); arm = c.arm; arm.animation_data_create()
    clips = (('marche', 32, 1, lambda i, n: B.walk(c, 2 * math.pi * i / n, st)), ('repos', 144, 4, lambda i, n: B.idle(c, i / n, st)),
             ('course', 22, 1, lambda i, n: course(c, 2 * math.pi * i / n)), ('salut', 56, 2, lambda i, n: salut(c, i / n)))
    for nm, n, step, fn in clips:
        act = bpy.data.actions.new(c.name + '_' + nm); arm.animation_data.action = act; prev = {}
        for i in list(range(0, n, step)) + [n]:
            B.pose_apply(c, P_, *fn(i if nm == 'salut' else i % n, n), lift=.05 * abs(math.cos(2 * math.pi * i / n)) - .02 if nm == 'course' else 0.)
            for pb in arm.pose.bones:
                q = pb.rotation_quaternion.copy()
                if pb.name in prev and prev[pb.name].dot(q) < 0: q.negate(); pb.rotation_quaternion = q
                prev[pb.name] = q; pb.keyframe_insert('rotation_quaternion', frame=i)
                if pb.parent is None: pb.keyframe_insert('location', frame=i)
        tr = arm.animation_data.nla_tracks.new(); tr.name = nm; tr.strips.new(nm, 0, act); tr.mute = True
        arm.animation_data.action = None
    for tr in arm.animation_data.nla_tracks: tr.mute = False
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

def fabrique(sexe):
    if sexe == 'homme':
        c = B.Char('homme', [('macrodetails/caucasian-male-young', .55), ('macrodetails/african-male-young', .45),
                             ('macrodetails/universal-male-young-maxmuscle-averageweight', .15), ('macrodetails/universal-male-young-averagemuscle-averageweight', .85),
                             ('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions', .8),
                             ('torso/measure-shoulder-dist-decr', .9), ('arms/l-upperarm-shoulder-muscle-decr', .7), ('arms/r-upperarm-shoulder-muscle-decr', .7)], {'caucasian': .55, 'african': .45})
        keep = B.keep_std(.47, -.5, .25)
    else:
        c = B.Char('femme', [('macrodetails/caucasian-female-young', .55), ('macrodetails/african-female-young', .45),
                             ('macrodetails/universal-female-young-averagemuscle-averageweight', 1),
                             ('macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions', .85),
                             ('macrodetails/height/female-young-averagemuscle-averageweight-maxheight', .12)], {'caucasian': .55, 'african': .45})
        keep = B.keep_std(.42, -.6)
    peau(c, sexe, keep)
    garde_robe(c, sexe)
    B.eyes(c); B.lashes(c)
    coiffures(c, sexe, keep)
    accessoires(c)
    animer(c)
    bpy.ops.object.select_all(action='DESELECT'); c.arm.select_set(True)
    for o in c.objs: o.select_set(True)
    bpy.context.view_layer.objects.active = c.arm
    path = os.path.join(OUT, sexe + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_morph=True, export_morph_normal=False, export_skins=True,
                              export_yup=True, export_image_format='AUTO')
    print('EXPORT', sexe, os.path.getsize(path), sorted(o.name for o in c.objs))

for n in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); fabrique(n)
