# Personnages de « La Grande Porte » (corps MakeHuman CC0, vêtements, armure, cheveux et mimiques : notre code) -> cache/<nom>.blend
#   $PY persos.py heros dixmille barreau huissier gens1 gens2
import sys, os, math
ICI_ = os.path.dirname(os.path.abspath(__file__)); N_ = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, os.path.join(ICI_, '..', 'raisins'))
from persos import *; import persos as Q
from PIL import ImageDraw, ImageFont
ICI, NOMS = ICI_, N_
B.TMP = os.path.join(ICI, 'tex'); CACHE = os.path.join(ICI, 'cache'); [os.makedirs(d, exist_ok=True) for d in (B.TMP, CACHE)]
JB = ['pelvis', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'spine_01', 'foot_l', 'foot_r']
def etoffe(col, k1=.25, k2=.12):
    col = np.array(col, float); return lambda P, N: np.tile(col, (len(P), 1)) * (1 + (vn(P, 700, 3) - .5) * k1 + (vn(P, 9, 5) - .5) * k2)[:, None]
def rangs(c, S, nom, pts, r, m, bombe=.6):
    """boutons / rivets : demi-sphères posées sur une surface (x, z)"""
    P, F, W = [], [], []
    for x, z in pts:
        p, n = S.avant(x, z); n = n / np.linalg.norm(n); a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(n, a); o = len(P); w = S.poids(p); P.append(p + n * r * bombe); W.append(w)
        for k, h in ((.6, .8), (1., 0.)):
            for j in range(10): t = 2 * math.pi * j / 10; P.append(p + (a * math.cos(t) + b * math.sin(t)) * r * k + n * r * bombe * h); W.append(w)
        for j in range(10): j2 = (j + 1) % 10; F.append([o, o + 1 + j, o + 1 + j2]); F.append([o + 1 + j, o + 11 + j, o + 11 + j2, o + 1 + j2])
    c.mesh(nom, np.array(P), F, [[(0, 0)] * len(f) for f in F], m, W)
def ceinture(c, S, z, h, m, e=.010, nom='ceinture', ep=.012, n=56, poids=None):
    P = []; ax = np.array([0, c.J_('joint-pelvis')[1], 0]); R = [[], []]
    for q, dz in enumerate((-h, h)):
        for i in range(n): a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0]); k = S.rayon(ax + d * .7 + [0, 0, z + dz], -d); R[q].append(np.hypot(*(k[0] - ax)[:2]) if k else .16)
    r = np.maximum(*[np.array(x) for x in R])
    for _ in range(3): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    for i in range(n):
        a = 2 * math.pi * i / n; d = np.array([math.sin(a), -math.cos(a), 0])
        for dz, k in ((-h, 0), (-h, ep), (h, ep), (h, 0)): P.append(ax + d * (r[i] + e + k) + [0, 0, z + dz])
    F = [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k] for i in range(n) for k in range(4)]; c.mesh(nom, np.array(P), F, [[(0, 0)] * 4] * len(F), m, [poids or {'pelvis': .5, 'spine_01': .5}] * len(P))
def sangle(c, S, nom, pts, l, m, ep=.006):
    """bandoulière : pts = [(angle autour du torse, z)] interpolés, posée sur la surface"""
    pts = np.array(pts, float); t = np.linspace(0, 1, 60); a = np.interp(t, np.linspace(0, 1, len(pts)), pts[:, 0]); z = np.interp(t, np.linspace(0, 1, len(pts)), pts[:, 1]); ax = np.array([0, c.J_('joint-neck')[1] - .01, 0]); C, D = [], []
    for u, v in zip(a, z): d = np.array([math.sin(u), -math.cos(u), 0]); h = S.rayon(ax + d * .7 + [0, 0, v], -d); C.append((h[0] if h else ax + d * .13 + [0, 0, v])); D.append(d)
    C = np.array(C); D = np.array(D)
    for _ in range(6): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    P, W = [], []; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for p, d, k in zip(C, D, T):
        b = np.cross(k, d); b /= np.linalg.norm(b); w = S.poids(p); w = {q: v for q, v in w.items() if 'arm' not in q} or {'spine_03': 1.}
        for x, y in ((-1, .002), (-1, ep), (1, ep), (1, .002)): P.append(p + b * l * x + d * (y + .004)); W.append(w)
    F = [[i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k] for i in range(len(C) - 1) for k in range(4)]; c.mesh(nom, np.array(P), F, [[(0, 0)] * 4] * len(F), m, W)
def coiffe(c, nom, f, m, na=72, nk=26, ep=.004, os_='head', res=None):
    """chapeau : f(angle, t) -> (site, rayon ajouté (m)) ou point absolu ; t=0 au bord, 1 au sommet"""
    H = c.h; C = H.head_center(); P = []
    for k in range(nk):
        for i in range(na):
            a = 2 * math.pi * i / na; v = f(a, k / (nk - 1))
            if len(v) == 2: d = tete_dir(c, a, v[0]); P.append(mh.to_bl(C + d * (H.head_r(d[None])[0] + v[1] * 10)))
            else: P.append(np.array(v))
    F = [[k * na + i, k * na + (i + 1) % na, (k + 1) * na + (i + 1) % na, (k + 1) * na + i] for k in range(nk - 1) for i in range(na)]; U = [[((i + a) / na, (k + b) / (nk - 1)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] for k in range(nk - 1) for i in range(na)]
    ob = c.mesh(nom, np.array(P), F, U, m, [{os_: 1.}] * len(P)); s = ob.modifiers.new('ep', 'SOLIDIFY'); s.thickness = ep; s.offset = 1; return ob
def tete_bl(c): C = mh.to_bl(c.h.head_center()); return np.array(C)
def base_tenue(c, spec, keep, iris, pant, souliers, chemise, tige=(.05, .04, .03), manche=1.97, neck=.012, large=.022):
    pel = c.J_('joint-pelvis')[2]; ank = c.J_('joint-l-ankle')[2]; a, _ = B.top_region(c, dict(sleeve=manche - .12, neck=neck - .024, hem=-.03)); b, _ = B.band_region(c, -1, pel + .1, JB + ['ball_l', 'ball_r'])
    corps(c, a | b, spec, keep); yeux(c, iris); ins, cl = B.band_region(c, ank - .02, pel + .075, JB); vetement(c, 'pantalon', ins, cl, large, 30, pant, .85, pel, False, .012); ins, cl = B.top_region(c, dict(sleeve=manche, neck=neck, hem=.0)); X = vetement(c, 'chemise', ins, cl, .010, 14, chemise, .8, None, True, plis=.8); B.shoes(c, souliers, tuple(np.array(souliers) * .5), .4, 'souliers', .02); return Surface(*X)
def laiton(c, k='laiton'): m = mat(c.name + k, col=(.80, .58, .24), rough=.28, spec=.5); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.; return m
def cuir(c, col=(.30, .17, .09), k='cuir'): return tissu(c.name + k, col, r=.5)
def manteau(c, tex, manche=1.90, off=.020, bas=.50, flare=.10, col_h=.05, neck=.02, ouvert=None, tours=24):
    pel = c.J_('joint-pelvis')[2]; ins, cl = B.top_region(c, dict(sleeve=manche, neck=neck, hem=-.02)); X = vetement(c, 'veste', ins, cl, off, tours, tex, .9, pel, True, .004, ouvert, 2048); S = Surface(*X)
    if bas: B.skirt(c, 'pans', bas, flare, tex, off + .012)
    return S
def cheveux_crepus(c, keep, n=15000, L=.013, col=(.016, .012, .010)): poils(c, 'cheveux', keep, n, L, col, .00020, None, .0022, 3, 6)

def heros():
    """jeune voyageur : manteau bleu pétrole boutonné, écharpe tissée ocre, calot brodé, sacoche"""
    c = perso('heros', base_h({'african': 1}) + [('head/head-oval', .5), ('chin/chin-prominent-incr', .2)], AFR); keep = B.keep_std(.47, -.5, .25); pel = c.J_('joint-pelvis')[2]; nz = c.J_('joint-neck')[2]
    base_tenue(c, dict(skin=(.36, .215, .14), lip=(.40, .21, .185), hair=(.03, .02, .018), brow=.055, brow_arch=.04, beard=.0, palm=.6, scalp=.95), keep, (.24, .14, .08), etoffe((.46, .36, .24)), (.20, .11, .06), etoffe((.88, .84, .74)))
    base = np.array((.035, .205, .235)); gold = np.array((.80, .56, .20))
    def tex(P, N):
        k = etoffe(base, .3, .16)(P, N); av = N[:, 1] < -.1; x = P[:, 0]; z = P[:, 2]
        k = lerp(k, gold, (av & (np.abs(np.abs(x - .035) - .010) < .0022)) * .95); k = lerp(k, base * .45, (av & (np.abs(x - .035) < .0016)) * .9)
        for s in 'lr':
            t, _ = B.arm_t(c, s); 
        q = np.abs(x) > .38; k = lerp(k, gold, (q & (np.abs(np.abs(x) - (np.abs(c.J_('joint-l-hand')[0]) - .035)) < .004)) * .9); return lerp(k, gold, (z < pel - .335) * (np.abs((z - (pel - .375))) < .004) * .9)
    S = manteau(c, tex, bas=.50); lt = laiton(c); rangs(c, S, 'boutons', [(x, pel + .13 + .062 * k) for k in range(6) for x in (-.045, .115 - .03)], .0105, lt); mc = cuir(c); ceinture(c, S, pel + .075, .021, mc); bande(c, S, 'boucle', pel + .050, pel + .100, lambda t: -.026, lambda t: .026, .036, lt, 6, 6, .002, .004)
    sangle(c, S, 'sangle', [(-1.0, nz - .02), (-.45, nz - .11), (.25, nz - .30), (.95, pel + .14), (1.45, pel + .03)], .014, mc); sangle(c, S, 'sangle_d', [(-1.7, nz - .02), (-2.3, nz - .10), (-3.4, nz - .28), (-4.3, pel + .12), (-4.83, pel + .03)], .014, mc)
    # sacoche sur la hanche gauche
    x = max(p[0] for p in S.X if abs(p[2] - pel) < .06 and abs(p[0]) < .28) + .055; V, F = [], []
    for i, (dx, w) in enumerate(((-.045, 1.), (.0, 1.06), (.045, .94))):
        for dy, dz in ((-.13, -.12), (.13, -.12), (.14, .0), (.12, .09), (-.12, .09), (-.14, .0)): V.append([x + dx, .02 + dy * w, pel - .09 + dz * w])
    F = [[i * 6 + k, i * 6 + (k + 1) % 6, (i + 1) * 6 + (k + 1) % 6, (i + 1) * 6 + k] for i in range(2) for k in range(6)] + [[5, 4, 3, 2, 1, 0], [12, 13, 14, 15, 16, 17]]; ob = c.mesh('sac', np.array(V), F, [[(0, 0)] * len(f) for f in F], mc, [{'pelvis': 1.}] * len(V)); s = ob.modifiers.new('b', 'BEVEL'); s.width = .014; s.segments = 3
    # écharpe tissée : gros anneau + pan
    me = tissu(c.name + '_echarpe', (.78, .46, .10), True, (.12, .24, .20), 34, .95)
    for j, (z0, z1, r0, r1) in enumerate(((-.040, .012, .030, .034), (-.015, .036, .020, .022))): o = anneau_cou(c, S, f'echarpe{j}', z0, z1, r0, r1, me, chute=.035 - .012 * j, e=.016)
    bande(c, S, 'pan', nz - .24, nz - .035, lambda t: -.085 + .02 * t, lambda t: -.022 + .03 * t, .020, me, 24, 7, .008, .006)
    cheveux_crepus(c, keep, 17000, .017)
    p = os.path.join(B.TMP, 'calot.png'); im = Image.new('RGB', (1024, 256), (104, 26, 36)); d = ImageDraw.Draw(im)
    for k in range(32): x = k * 32; d.polygon([(x, 236), (x + 16, 196), (x + 32, 236)], fill=(222, 168, 62)); d.polygon([(x + 8, 236), (x + 16, 214), (x + 24, 236)], fill=(24, 84, 92)); d.ellipse((x + 11, 168, x + 21, 178), fill=(236, 214, 160))
    [d.rectangle((0, y, 1024, y + 4), fill=(222, 168, 62)) for y in (184, 240, 150)]; im.save(p); mk = mat(c.name + '_tissu_calot', p, rough=.9)
    def f(a, t): e0 = .50 * (.5 + .5 * math.cos(a)) + .20 * (.5 - .5 * math.cos(a)); e = e0 + (math.pi / 2 - .02 - e0) * t; return e, .020 + .026 * math.sin(math.pi * min(1, t * 1.15)) ** .7 + .016 * t * math.sin(a - .6)
    coiffe(c, 'chapeau', f, mk); return c

def peau_cachee(c, keep): a, _ = B.top_region(c, dict(sleeve=1.85, neck=.03, hem=-.03)); b, _ = B.band_region(c, -1, c.J_('joint-pelvis')[2] + .1, JB + ['ball_l', 'ball_r']); return a | b
def acier(o, rough=.34, col=None):
    for m in o.data.materials:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .92; N, L = nt.nodes, nt.links; b.inputs['Sheen Weight'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .5
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'repos'; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 38; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .7; L.new(a.outputs['Vector'], n.inputs[0]); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[3].default_value = rough - .10; r.inputs[4].default_value = rough + .22; L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Roughness'])
        u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .16; u.inputs['Distance'].default_value = .002; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
ACI, ORR, NOI = np.array((.70, .72, .74)), np.array((.86, .60, .24)), np.array((.05, .05, .055))
def usure(P, k): u = vn(P, 14, 31) * .6 + vn(P, 60, 32) * .4; return lerp(k * (.86 + .28 * vn(P, 5, 33))[:, None], np.array((.30, .24, .18)), ss(.64, .80, u) * .55)
def coque(c, nom, V, F, U, m, os_, ep=.004, bev=0):
    o = c.mesh(nom, np.array(V), F, U or [[(0, 0)] * len(f) for f in F], m, [os_] * len(V)); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = ep; s.offset = 0; return o
def dixmille():
    """chevalier au heaume fermé : armure d'acier et de laiton, panache bleu, « 10 000 » gravé sur l'épaulière gauche"""
    c = perso('dixmille', base_h({'caucasian': 1}, muscle=.5, poids=.12), CAU); J = c.J_; pel, nz, ank, kn = J('joint-pelvis')[2], J('joint-neck')[2], J('joint-l-ankle')[2], J('joint-l-knee')[2]; keep = B.keep_std(.46, -.5, .22); corps(c, peau_cachee(c, keep), dict(skin=(.10, .09, .09), lip=(.1, .08, .08), hair=(.05, .05, .05), brow=.01, palm=.0, scalp=0), keep); c._n = 0
    maille_ = lambda P, N: np.tile((.10, .10, .11), (len(P), 1)) * (.55 + .9 * (np.abs(np.sin(P[:, 2] * 620)) * np.abs(np.sin((P[:, 0] + P[:, 1]) * 620)))[:, None])
    ins, cl = B.top_region(c, dict(sleeve=2.05, neck=.05, hem=-.03)); vetement(c, 'cotte', ins, cl, .008, 12, maille_, .5, None, True, plis=.5); acier(c.objs[-1], .45); ins, cl = B.band_region(c, ank - .03, pel + .08, JB); vetement(c, 'chausses', ins, cl, .010, 14, maille_, .5, pel, False); acier(c.objs[-1], .45)
    dom = c.dom[:len(c.P)]; Z = c.P[:, 2]
    def plaque(nom, ins, cl, off, tours, tex, res=1024, plis=.12, taille=None): X = vetement(c, nom, ins, cl, off, tours, lambda P, N: usure(P, tex(P, N)), .3, taille, True, plis=plis, res=res); acier(c.objs[-1]); c.objs[-1].modifiers['ep'].thickness = .006; return Surface(*X)
    # plastron
    ins, cl = B.top_region(c, dict(sleeve=.02, neck=-.012, hem=.05))
    def tp(P, N):
        k = np.tile(ACI, (len(P), 1)); av = N[:, 1] < -.2; k = lerp(k, ORR, ((P[:, 2] < pel + .085) | (P[:, 2] > nz - .055)) * 1.); k = lerp(k, ORR, (av & (np.abs(P[:, 0]) < .0075)) * 1.); d = np.abs(np.abs(P[:, 0]) * .55 + (P[:, 2] - (nz - .20))); k = lerp(k, ORR * .9, (av & (d < .006) & (P[:, 2] > nz - .33)) * 1.); return lerp(k, NOI, (av & (np.abs(d - .009) < .0018) & (P[:, 2] > nz - .33)) * .8)
    S = plaque('plastron', ins, cl, .040, 46, tp, 2048, taille=pel); lt = laiton(c); acier_ = [lt]
    # braconnière : lames autour des hanches
    ax = np.array([0, J('joint-pelvis')[1], 0]); ma = mat(c.name + '_lames', col=tuple(ACI), rough=.3); 
    P0 = c.P[:13380]; hx = np.abs(P0[(np.abs(P0[:, 2] - pel) < .04) & (np.abs(P0[:, 0]) < .25)]); ra, rb = hx[:, 0].max() + .045, max(abs(P0[(np.abs(P0[:, 2] - pel) < .06) & (np.abs(P0[:, 0]) < .12)][:, 1] - ax[1])) + .045
    for j in range(4):
        z1 = pel + .085 - j * .042; V = []; n = 64
        for z, e in ((z1, 0), (z1 - .028, .008), (z1 - .056, .014)): V += [ax + [(ra + e + j * .010) * math.sin(2 * math.pi * i / n), -(rb + e + j * .010) * math.cos(2 * math.pi * i / n), z] for i in range(n)]
        F = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(2) for i in range(n)]; o = coque(c, f'lame{j}', V, F, None, lt if j == 3 else ma, {'pelvis': 1.})
    acier(c.objs[-2], .3)
    # jambes
    for s, g in (('l', 1), ('r', -1)):
        for nom, os_, z0, z1, off in (('cuisse', f'thigh_{s}', kn + .06, pel - .06, .030), ('greve', f'calf_{s}', ank + .035, kn - .055, .026)):
            ins, cl = B.band_region(c, z0, z1, [os_]); plaque(f'{nom}_{s}', ins, cl, off, 24, lambda P, N, z0=z0, z1=z1: lerp(np.tile(ACI, (len(P), 1)), ORR, ((P[:, 2] < z0 + .016) | (P[:, 2] > z1 - .016) | ((np.abs(P[:, 0] - J(f'joint-{s}-knee')[0]) < .005) & (N[:, 1] < -.5))) * 1.), 512)
        k = J(f'joint-{s}-knee'); ell(c, f'genou_{s}', k + [0, -.030, .0], (.072, .070, .080), ma, {f'calf_{s}': .5, f'thigh_{s}': .5}, (0, -1, 0), 1.25); ell(c, f'genoub_{s}', k + [0, -.040, 0], (.030, .072, .030), lt, {f'calf_{s}': .5, f'thigh_{s}': .5}, (0, -1, 0), .9)
        # brassard, canon, cubitière
        t, (sh, e, w) = B.arm_t(c, s); am = np.isin(dom, [f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}'])
        for nom, a, b, off in (('brassard', .30, .86, .022), ('canon', 1.14, 1.90, .022)):
            ins = am & (t[:len(dom)] > a) & (t[:len(dom)] < b)
            def tb(P, N, a=a, b=b): u = np.where(a < 1, (P - sh) @ (e - sh) / ((e - sh) @ (e - sh)), 1 + (P - e) @ (w - e) / ((w - e) @ (w - e))); return lerp(np.tile(ACI, (len(P), 1)), ORR, ((u < a + .05) | (u > b - .05)) * 1.)
            plaque(f'{nom}_{s}', ins, lambda X, ids: X, off, 24, tb, 512)
        ell(c, f'coude_{s}', e + [0, .012, 0], (.060, .062, .060), ma, {f'lowerarm_{s}': .5, f'upperarm_{s}': .5}, (g * .3, 1, 0), 1.4); ell(c, f'main_{s}', w + (w - e) / np.linalg.norm(w - e) * .055 + [0, -.004, .012], (.062, .052, .034), ma, {f'hand_{s}': 1.}, (0, 0, 1), 1.2)
        # épaulières
        q = sh + [g * .035, 0, .010]; wo = {f'upperarm_{s}': .65, f'clavicle_{s}': .35}
        for j, (dz, dx, r) in enumerate(((0, 0, .122), (-.045, .022, .110), (-.088, .040, .098))): ell(c, f'epaule{j}_{s}', q + [g * dx, 0, dz], (r * .92, r, r * .80), ma, wo, (g * .5, 0, 1), 1.25 if j == 0 else 1.0); 
        ell(c, f'epaulo_{s}', q + [0, 0, -.004], (.122 * .95, .1262, .122 * .82), lt, wo, (g * .5, 0, 1), 1.38, 1.24)
        if s == 'l':
            p = os.path.join(B.TMP, 'dixmille.png'); im = Image.new('RGBA', (1024, 512), (40, 34, 30, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 260); d.text((512, 256), '10 000', font=f, fill=(24, 20, 18, 255), anchor='mm'); im.save(p); V, F, U = [], [], []; r = np.array((.122 * .92, .122, .122 * .80)) + .0022
            n_ = np.array((.42, -.74, .52)); n_ /= np.linalg.norm(n_); u_ = np.cross([0, 0, 1.], n_); u_ /= np.linalg.norm(u_); v_ = np.cross(n_, u_); r = r + .0035
            for i in range(17):
                for j in range(13): d_ = n_ + u_ * (-.62 + 1.24 * i / 16) + v_ * (-.31 + .62 * j / 12); V.append(q + d_ / np.linalg.norm(d_) * r)
            for i in range(16):
                for j in range(12): F.append([i * 13 + j, (i + 1) * 13 + j, (i + 1) * 13 + j + 1, i * 13 + j + 1]); U.append([((i + a) / 16, (j + b) / 12) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
            c.mesh('numero', np.array(V), F, U, mat(c.name + '_numero', p, rough=.6, alpha=True), [wo] * len(V))
        # solerets
    acier_mat(ma); B.shoes(c, tuple(ACI), tuple(NOI), .35, 'solerets', .035)
    for o in c.objs:
        if o.get('nom', '').startswith('solerets'): [m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].__setattr__('default_value', .9) for m in o.data.materials]
    # gorgerin + heaume
    anneau_cou(c, S, 'gorgerin', -.055, .060, .052, .036, ma, e=.006); anneau_cou(c, S, 'gorgerin_or', -.064, -.044, .055, .056, lt, e=.008)
    C = tete_bl(c); top = float(P0[:, 2].max()); m0, m1 = nz + .020, top + .055; rx, ry = .112, .134; yc = C[1] - .004; V, F, U = [], [], []; na, nk = 96, 44; ey = J('joint-l-eye')[2]
    def rr(t): return (.96 + .10 * math.sin(math.pi * min(1, t * 1.1)) ** .8) if t < .62 else 1.055 * math.sqrt(max(0, 1 - ((t - .62) / .385) ** 2.3))
    for k in range(nk):
        t = k / (nk - 1); z = m0 + (m1 - m0) * t
        for i in range(na): a = 2 * math.pi * i / na; av = max(0, math.cos(a)); pointe = 1 + .13 * av ** 6 * (1 - abs(t - .42) / .6 if abs(t - .42) < .6 else 0); V.append([rx * rr(t) * math.sin(a), yc - ry * rr(t) * math.cos(a) * pointe, z])
    trou = set()
    for k in range(nk - 1):
        z = m0 + (m1 - m0) * (k + .5) / (nk - 1)
        for i in range(na):
            a = 2 * math.pi * (i + .5) / na; a = a if a < math.pi else a - 2 * math.pi
            if ey - .006 < z < ey + .008 and .07 < abs(a) < .98: continue
            if ey - .11 < z < ey - .035 and .30 < abs(a) < .75 and i % 3 == 1 and k % 3 == 0: continue
            F.append([k * na + i, k * na + (i + 1) % na, (k + 1) * na + (i + 1) % na, (k + 1) * na + i])
    coque(c, 'heaume', V, F, None, ma, {'head': 1.}, .005)
    ell(c, 'ombre', np.array([0, yc + .01, C[2]]), (rx * .90, ry * .90, .14), mat(c.name + '_noir', col=(.004, .004, .004), rough=1, spec=0), {'head': 1.}, (0, 0, 1), 3.1)
    def ruban(nom, pts, l, h, m):   # bande sur le heaume : pts (a,t)
        V = []
        for a, t in pts: z = m0 + (m1 - m0) * t; av = max(0, math.cos(a)); pt = 1 + .13 * av ** 6 * (1 - abs(t - .42) / .6 if abs(t - .42) < .6 else 0); V.append(np.array([rx * rr(t) * math.sin(a), yc - ry * rr(t) * math.cos(a) * pt, z]))
        V = np.array(V); T = np.gradient(V, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; O = V - [0, yc, 0]; O[:, 2] = np.maximum(O[:, 2] - (C[2]), 0) * .9; O /= np.linalg.norm(O, axis=1, keepdims=True); S_ = np.cross(T, O); R = []
        for v, s, o in zip(V, S_, O): R += [v - s * l, v - s * l * .8 + o * h, v + s * l * .8 + o * h, v + s * l]
        F = [[i * 4 + k, i * 4 + k + 1, (i + 1) * 4 + k + 1, (i + 1) * 4 + k] for i in range(len(V) - 1) for k in range(3)]; coque(c, nom, R, F, None, m, {'head': 1.}, .002)
    te = (ey - m0) / (m1 - m0); ruban('nasal', [(0, .02 + .96 * k / 40) for k in range(41)], .009, .009, lt); ruban('crete', [(math.pi, .10 + .88 * k / 40) for k in range(41)], .007, .008, lt)
    for nom, t in (('fronthaut', te + .075), ('frontbas', te - .055), ('col', .015)): ruban(nom, [(2 * math.pi * k / 96, t) for k in range(97)], .007, .006, lt)
    # panache
    g = np.random.default_rng(4); R = []
    for k in range(120): b = g.uniform(0, 1); d = np.array([g.normal(0, .22), .55 + .5 * b, 1.1 - .6 * b]); R.append((np.array([g.normal(0, .006), yc + .045 + .02 * b, m1 - .010]), d, [0, -1, .6], g.uniform(.16, .30), .020, (0, .55, -1.25)))
    feuilles(c, 'panache', R, [mat_feuille('dm_p0', (.05, .22, .46)), mat_feuille('dm_p1', (.10, .34, .60)), mat_feuille('dm_p2', (.86, .84, .78))], lambda p: {'head': 1.}, 4)
    # ceinture à épée, fourreau
    mc = cuir(c, (.20, .11, .06)); V = []; h = np.array([ra + .055, ax[1] + .02, pel + .03])
    for t in np.linspace(0, 1, 12):
        for a, b in ((-.016, -.030), (.016, -.030), (.016, .030), (-.016, .030)): e = 1 - .55 * t ** 3; V.append(h + [a * e + .03 * t, b * e + .30 * t, -.78 * t])
    F = [[i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k] for i in range(11) for k in range(4)]; coque(c, 'fourreau', V, F, None, mc, {'pelvis': 1.}); return c
def acier_mat(m):
    class O: pass
    o = O(); o.data = O(); o.data.materials = [m]; acier(o)
def ell(c, nom, p, r, m, w, axe=(0, 0, 1), am=1.57, a0=0., n=28, k=12):
    """calotte d'ellipsoïde d'axe donné, de l'angle a0 à am"""
    axe = np.array(axe, float); axe /= np.linalg.norm(axe); u = np.cross(axe, [0, 1, .01] if abs(axe[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(axe, u); V = []
    for j in range(k):
        t = max(a0, .02) + (am - max(a0, .02)) * j / (k - 1)
        for i in range(n): a = 2 * math.pi * i / n; V.append(np.array(p) + (axe * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t)) * r)
    F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)]; F += [] if a0 else [list(range(n))[::-1]]; return coque(c, nom, V, F, None, m, w, .005)

def barreau():
    """vieux grimpeur : bonnet de laine, grosse moustache blanche, gilet de toile, harnais et corde"""
    et = {'african': .75, 'caucasian': .25}; c = perso('barreau', base_h(et, vieux=.72, poids=.30) + [('nose/nose-scale-horiz-incr', .3)], et); pel = c.J_('joint-pelvis')[2]; nz = c.J_('joint-neck')[2]; keep = B.keep_std(.5, -.55, .2); bl = (.90, .89, .86)
    def laine(P, N): k = etoffe((.80, .74, .60), .35, .1)(P, N); return k * (1 + .22 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 90))[:, None]
    base_tenue(c, dict(skin=(.40, .25, .165), lip=(.42, .25, .21), hair=(.8, .8, .78), brow=.06, age=.85, beard=.2, beard_col=(.7, .69, .67), palm=.5, scalp=.35), keep, (.28, .22, .16), etoffe((.26, .20, .15)), (.16, .10, .07), laine)
    t = np.array((.62, .30, .10))
    def ouv(P, N): return ~((N[:, 1] < .2) & (P[:, 1] < c.J_('joint-neck')[1]) & (np.abs(P[:, 0]) < .030 + .075 * ss(pel + .1, nz, P[:, 2])))
    def tex(P, N): k = etoffe(t, .35, .2)(P, N); return lerp(k, t * .55, ((N[:, 1] < -.2) & (np.abs(P[:, 2] - (pel + .17)) < .004) & (np.abs(np.abs(P[:, 0]) - .11) < .055)) * 1.)
    S = manteau(c, tex, manche=.16, off=.020, bas=0, ouvert=ouv, neck=.0); mc = cuir(c, (.34, .19, .09)); lt = laiton(c); ceinture(c, S, pel + .07, .026, mc); bande(c, S, 'boucle', pel + .040, pel + .100, lambda t: -.030, lambda t: .030, .034, lt, 6, 6, .002, .004)
    for g in (1, -1): sangle(c, S, f'harnais{g}', [(g * .62, nz - .03), (g * .50, nz - .14), (g * .42, nz - .28), (g * .35, pel + .09)], .015, mc)
    # corde lovée en bandoulière
    mr = tissu('corde', (.72, .58, .36), True, (.45, .33, .18), 160, .95)
    for j in range(4): sangle(c, S, f'corde{j}', [(-.95 - .03 * j, nz - .02), (-.45, nz - .12 - .016 * j), (.25, nz - .30 - .018 * j), (.95, pel + .16 - .014 * j), (1.55, pel + .10 - .012 * j)], .006, mr, .013); sangle(c, S, f'corded{j}', [(-1.75 - .03 * j, nz - .02), (-2.4, nz - .10 - .016 * j), (-3.4, nz - .28 - .018 * j), (-4.2, pel + .14 - .014 * j), (-4.73, pel + .10 - .012 * j)], .006, mr, .013)
    poils(c, 'cheveux', keep, 9000, .035, bl, .0004, lambda u, g: np.array([u[0] * .6, -.6, -.5]), .004, 3, 7)
    poils(c, 'barbe', None, 5200, .034, bl, .00036, lambda u, g: np.array([u[0] * .5, -.9, .35]), .003, 4, 7, racines_barbe(c, 5200, lambda M: (ss(-.10, -.24, M[:, 1]) * ss(.8, .5, np.abs(M[:, 0]))) * ss(-.8, -.65, M[:, 1]) * (M[:, 2] > -.9)))
    # grosse moustache : part du centre vers l'extérieur puis remonte
    z = racines_barbe(c, 3600, lambda M: ((np.abs(M[:, 1] - .15) < .05) * ss(.34, .26, np.abs(M[:, 0]))) * (M[:, 2] > -.4), 9); poils(c, 'moustache', None, 3600, .062, (.95, .945, .92), .00042, lambda u, g: np.array([np.sign(u[0]) * 1.2 + u[0] * 2, -.42, .30]), .002, 5, 9, z)
    mk = tissu('bonnet', (.46, .09, .08), r=.95)
    def f(a, t): e0 = .40 * (.5 + .5 * math.cos(a)) + .02 * (.5 - .5 * math.cos(a)); e = e0 + (math.pi / 2 - .02 - e0) * t; return e, (.030 if t < .16 else .020 + .030 * t * t) + .0016 * math.sin(a * 60) * (1 - t)
    coiffe(c, 'chapeau', f, mk, 180, 30); return c

def huissier():
    """silhouette noire : longue robe, rabat blanc, chaîne d'argent, tricorne, visage pâle et immobile"""
    c = perso('huissier', base_h(CAU, vieux=.35, muscle=.0) + [('head/head-rectangular', .7), ('cheek/l-cheek-volume-decr', .8), ('cheek/r-cheek-volume-decr', .8)] if False else base_h(CAU, vieux=.35), CAU); J = c.J_; pel, nz, ank = J('joint-pelvis')[2], J('joint-neck')[2], J('joint-l-ankle')[2]; keep = B.keep_std(.5, -.5, .2); noir = etoffe((.032, .030, .036), .5, .3)
    base_tenue(c, dict(skin=(.80, .74, .70), lip=(.52, .40, .40), hair=(.35, .34, .34), brow=.05, age=.55, beard=.0, palm=.1, scalp=.4), keep, (.42, .44, .46), noir, (.03, .03, .03), etoffe((.05, .05, .055)))
    S = manteau(c, noir, 1.93, .026, 0, neck=.012); B.skirt(c, 'robe', pel + .09 - .035, .16, noir, .036)
    # pèlerine courte
    V, F = [], []; ax = np.array([0, J('joint-neck')[1], 0]); n = 72
    for k in range(10):
        t = k / 9; z = nz + .015 - .26 * t
        for i in range(n): a = 2 * math.pi * i / n; r = .085 + .175 * math.sin(min(1, t * 1.5) * math.pi / 2) ** .8 + .05 * t; V.append(ax + [r * 1.05 * math.sin(a) * (1 + .03 * math.sin(a * 11) * t), -r * .74 * math.cos(a) * (1 + .03 * math.sin(a * 11) * t), z])
    F = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(9) for i in range(n)]; mn_ = tissu('drapnoir', (.040, .037, .044), r=.9); o = c.mesh('pelerine', np.array(V), F, [[(0, 0)] * 4] * len(F), mn_, [{'spine_03': 1 - .35 * min(1, abs(v[0]) / .25), ('clavicle_l' if v[0] > 0 else 'clavicle_r'): .35 * min(1, abs(v[0]) / .25)} for v in V]); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = .006
    SV = Surface(np.array(V), F, [{'spine_03': 1.}] * len(V)); anneau_cou(c, S, 'col_haut', -.020, .072, .026, .034, mn_, chute=.010, e=.006); mb = tissu('rabat', (.90, .89, .86), r=.8)
    for g in (1, -1): bande(c, SV, f'rabat{g}', nz - .175, nz - .010, lambda t: g * (.004), lambda t: g * (.044 - .018 * t), .010, mb, 16, 6, .003, .002)
    ar = mat('argent', col=(.75, .76, .78), rough=.25); ar.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.
    P = [];
    for k in range(27): t = k / 26 * 2 - 1; x = t * .13; z = nz - .055 - .17 * (1 - abs(t) ** 2.2); P.append((x, z))
    rangs(c, SV, 'chaine', P, .0085, ar, .9); rangs(c, SV, 'medaille', [(0, nz - .245)], .028, ar, .25)
    poils(c, 'cheveux', keep, 11000, .10, (.42, .41, .41), .00036, lambda u, g: np.array([u[0] * .5, -.95, -.35]), .0015, 3, 8)
    # tricorne
    mf = tissu('feutre', (.030, .028, .033), r=.95); C = tete_bl(c)
    def f(a, t): e0 = .34 * (.5 + .5 * math.cos(a)) + .10 * (.5 - .5 * math.cos(a)); e = e0 + (math.pi / 2 - .02 - e0) * t; return e, .016 + .030 * t
    coiffe(c, 'calotte', f, mf, 72, 20); H = c.h; Cc = H.head_center(); V = []; n = 144; m = 12
    for k in range(m):
        t = k / (m - 1)
        for i in range(n):
            a = 2 * math.pi * i / n; e0 = .34 * (.5 + .5 * math.cos(a)) + .10 * (.5 - .5 * math.cos(a)); d = tete_dir(c, a, e0); p0 = np.array(mh.to_bl(Cc + d * (H.head_r(d[None])[0] + .15))); u = np.array([math.sin(a), -math.cos(a), 0]); q = (.5 + .5 * math.cos(3 * a)) ** 1.4      # trois pointes
            L = .085 + .115 * q; rel = 1 - q; ang = t * 1.55 * rel; V.append(p0 + u * L * (t if rel < .02 else math.sin(ang) / max(1.55 * rel, .02) if True else t) + np.array([0, 0, 1]) * L * ((1 - math.cos(ang)) / max(1.55 * rel, .02) * 1.2 + .05 * t))
    F = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(m - 1) for i in range(n)]; coque(c, 'chapeau', V, F, None, mf, {'head': 1.}, .006); V = V[-n:]; T = []
    G = []; 
    for i, v in enumerate(V):
        for j in range(6): b = 2 * math.pi * j / 6; w = V[(i + 1) % n] - v; w /= np.linalg.norm(w) + 1e-9; s = np.cross(w, [0, 0, 1.]); s /= np.linalg.norm(s) + 1e-9; G.append(v + s * .004 * math.cos(b) + np.cross(w, s) * .004 * math.sin(b))
    c.mesh('galon', np.array(G), [[i * 6 + j, i * 6 + (j + 1) % 6, ((i + 1) % n) * 6 + (j + 1) % 6, ((i + 1) % n) * 6 + j] for i in range(n) for j in range(6)], [[(0, 0)] * 4] * (n * 6), ar, [{'head': 1.}] * len(G)); return c

def gens(nom, et, sp, iris, haut, bas, tablier, ch, poids=.1):
    c = perso(nom, base_h(et, poids=poids), {k: v for k, v in et.items() if k in ('african', 'caucasian')}); pel = c.J_('joint-pelvis')[2]; keep = B.keep_std(.47, -.5, .22); S = base_tenue(c, sp, keep, iris, etoffe(bas), (.16, .10, .06), etoffe(haut, .35), manche=1.55); S = manteau(c, etoffe(tablier, .35), manche=.1, off=.018, bas=.42, neck=-.01); ceinture(c, S, pel + .07, .02, cuir(c)); cheveux_crepus(c, keep, 12000, .012); mk = tissu(nom + '_ch', ch, r=.95)
    def f(a, t): e0 = .46 * (.5 + .5 * math.cos(a)) + .10 * (.5 - .5 * math.cos(a)); e = e0 + (math.pi / 2 - .02 - e0) * t; return e, .018 + .020 * t
    coiffe(c, 'chapeau', f, mk); return c
def gens1(): return gens('gens1', {'african': 1}, dict(PG, skin=(.33, .19, .12)), (.2, .12, .07), (.80, .60, .16), (.20, .24, .32), (.16, .38, .36), (.80, .60, .16))
def gens2(): return gens('gens2', {'african': .6, 'caucasian': .4}, dict(PG, skin=(.52, .34, .23)), (.26, .18, .1), (.72, .74, .70), (.36, .26, .16), (.60, .18, .12), (.90, .86, .74), .3)
for n in NOMS:
    bpy.ops.wm.read_factory_settings(use_empty=True); c = globals()[n]()
    for o in c.objs:
        if o.type == 'MESH' and (o.get('nom', '') in ('peau',)): s = o.modifiers.new('lisse', 'SUBSURF'); s.levels = 0; s.render_levels = 1
    col = bpy.data.collections.new(n); [col.objects.link(o) for o in [c.arm] + c.objs]; c.arm['sol'] = 0.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CACHE, n + '.blend'), compress=False); print('PERSO', n, len(c.objs), 'taille', round(float(c.P[:13380, 2].max()), 2), flush=True)
