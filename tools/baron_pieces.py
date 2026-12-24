# Suite de build_baron.py : débardeur, ceinture, pantalon, tatouages, bandana, casque, barbe, puis écriture de baron.json et baron.bin.
from PIL import ImageDraw
HP = open(_d + '/heros_pieces.py').read(); J0['M3'] = J; NU = np.concatenate([VH[:13380], V[13380:]]); lisse_ = lambda a, s: gaussian_filter(a, s)
def rayon(t, c, d, loin=4.): h = t.ray_cast(Vector(c + d * loin), Vector(-d), loin); return np.array(h[0]) if h[0] is not None else None

# ================================================================ habit : débardeur côtelé, pantalon noir, ceinture de force
BODY['M3'] = NU; i0 = HP.index('def jogging():'); i1 = HP.index("    tb = Multi([tree(C[b0], Fc)")
exec(HP[i0:i1].replace('def jogging():', 'def pantalon():').replace("Garment('M_torse', FBs)", "Garment('M_debardeur', FBs)") + "    return g_, R, F, len(R), len(C[b0])\n")
FBs = ['M3']; gv, Rp, Fp, np_, nc_ = pantalon()
def encolure(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; b = np.where(z > .15, 5.72, 6.20); return b + (7.6 - b) * (x / 1.06) ** 3.6 - y
def emmanchure(P): return np.interp(P[:, 1], [4.55, 4.95, 5.4, 5.9, 6.5, 7.4], [3.2, 2.12, 1.76, 1.55, 1.46, 1.46]) - np.abs(P[:, 0])
BODY['M3'] = Vc; A_, F_ = cut(BQ, lambda P, W: np.minimum.reduce([encolure(P) * .5, emmanchure(P), .55 - arm(W), P[:, 1] - 1.62]), 1, 'M3'); Pd = fit(A_ @ Vc, F_, [tree(Vc, BODYTRI), tree(NU, BODYTRI)], .042, 10, .5, .5); Wd = A_ @ WB
nb_ = adj(F_, len(Pd)); 
for _ in range(4): Wd = nb_ @ Wd * .6 + Wd * .4
nd = len(Pd); gv.add({'M3': Pd}, F_, Wd, 1, (Pd[F_].mean(1)[:, 2] < .1).astype(int)); print('débardeur', nd, len(F_))
# ceinture : anneau raide, plus haut dans le dos ; langue, deux passants
ta = Multi([tree(Pd, F_), tree(NU, TORSO)]); na = 128; an = np.arange(na) / na * 2 * np.pi; cz = J[BI['hips']][2]; YC = 2.12
dos = lambda a: .5 - .5 * np.cos(a); hb = lambda a: YC - .33 - .05 * dos(a); ht = lambda a: YC + .33 + .26 * dos(a) ** 1.5
def tour(y):
    r = []
    for a_, y_ in zip(an, y): c = np.array([0, y_, cz]); q = rayon(ta, c, np.array([math.sin(a_), 0, math.cos(a_)])); r.append(np.hypot(*(q - c)[[0, 2]]) if q is not None else 1.4)
    r = np.array(r)
    for _ in range(8): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2)
    return r
rb, rh = tour(hb(an)), tour(ht(an)); rm_ = tour((hb(an) + ht(an)) / 2); k_ = np.maximum(rm_ - (rb + rh) / 2, 0); rb, rh = rb + k_ + .05, rh + k_ + .05
for _ in range(6): rb, rh = [(np.roll(r, 1) + r * 2 + np.roll(r, -1)) / 4 for r in (rb, rh)]
def ceint(a, v, e=0.):
    """Point de la ceinture : angle (0 devant, + vers sa gauche), hauteur 0 à 1, écart."""
    r = np.interp(a, an, rb, period=2 * np.pi) * (1 - v) + np.interp(a, an, rh, period=2 * np.pi) * v + e; return np.stack([np.sin(a) * r, hb(a) * (1 - v) + ht(a) * v, cz + np.cos(a) * r], -1)
vv = [(.03, -.06), (.0, .02), (.03, .065), (.10, .075), (.37, .075), (.63, .075), (.90, .075), (.97, .065), (1., .02), (.97, -.06)]; Cb = np.concatenate([ceint(an, np.full(na, v), e) for v, e in vv]); Fc = gridF(na, len(vv)); att = [(np.zeros((np_ + nc_ + nd, 4)))]; Pi = [np.zeros(np_), np.zeros(nc_), np.zeros(nd) + 1]
def dehors(P, F, c): n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); return F[:, ::-1] if (n * (P[F].mean(1) - c)).sum() < 0 else F
ax0 = np.array([0, YC, cz]); m_ = ((Fc // na >= 3) & (Fc // na <= 6)).all(1); n_ = np.cross(Cb[Fc[:, 1]] - Cb[Fc[:, 0]], Cb[Fc[:, 2]] - Cb[Fc[:, 0]]); Fc = Fc[:, ::-1] if ((n_ * (Cb[Fc].mean(1) - ax0) * [1, 0, 1]).sum(1)[m_]).sum() < 0 else Fc
def bodyP(P): d, i = cKDTree(NU[u_]).query(P, k=6); W = WB[u_][i].mean(1); W[:, BR] = 0; return W / W.sum(1, keepdims=True)
Wce = np.zeros((len(BONES),)); Wce[BI['hips']] = .55; Wce[BI['spine']] = .45; ang = lambda P: np.arctan2(P[:, 0], P[:, 2] - cz)
gv.add({'M3': Cb}, Fc, np.tile(Wce, (len(Cb), 1)), 3, (Cb[Fc].mean(1)[:, 2] < cz).astype(int)); att.append(np.stack([np.repeat([v for v, _ in vv], na), np.tile(np.where(an > np.pi, an - 2 * np.pi, an), len(vv)), np.ones(len(Cb)), np.zeros(len(Cb))], 1)); Pi.append(np.full(len(Cb), 2.))
A0_, A1_ = -.80, .56                     # bout arrondi de la langue (à sa droite), boucle (à sa gauche)
def bande(a0, a1, nu, v0, v1, e, rond, code, baisse=0.):
    """Pièce de cuir posée sur la ceinture."""
    P, U = [], []; us = np.linspace(0, 1, nu); vs = [(0, -.03), (.0, .0), (.06, .022), (.3, .026), (.5, .027), (.7, .026), (.94, .022), (1, .0), (1, -.03)]
    for u in us:
        a = a0 + (a1 - a0) * u; l = (a - a0) / .20; r_ = math.sqrt(max(0, 1 - (1 - min(l, 1)) ** 2)) if rond else 1.; r_ = max(r_, .03)
        for v, h in vs: w = .5 + (v - .5) * r_; P.append(ceint(np.array(a), np.array(v0 + (v1 - v0) * w), e + h) - [0, baisse * (1 - u), 0]); U.append((w, a, code, r_))
    P = np.array(P); n = len(vs); F = np.array([t for i in range(nu - 1) for j in range(n - 1) for k in (i * n + j,) for t in ((k, k + n, k + n + 1), (k, k + n + 1, k + 1))]); F = dehors(P, F, ax0); gv.add({'M3': P}, F, np.tile(Wce, (len(P), 1)), 3, 0); att.append(np.array(U)); Pi.append(np.full(len(P), 2.))
bande(A0_, A1_ + .10, 34, .02, .86, .085, True, 2, .10); bande(-.17, -.07, 4, -.06, .98, .125, False, 3, .05); bande(.02, .12, 4, -.06, .98, .125, False, 3, .04)
pt = gv.done(1024, .03, stitch=False); att, Pi = np.concatenate(att), np.concatenate(Pi)
def dessin_habit():
    S = 1024; P, F = pt.raw[0]['M3'], pt.raw[1]; bdn = pt.bd; m = raster(pt.uv, pt.idx, np.concatenate([P, Pi[:, None], bdn[:, None], att], 1)[pt.src][pt.idx], S); q = np.asarray(Image.open(OUT + '/M_debardeur.png').convert('RGB')).astype(float) / 255; x, y, z, pi_, bd, v, a, co, r_ = np.moveaxis(m, -1, 0); pi_ = np.round(pi_); co = np.round(co); sh, zo = q[..., 0] / .75, np.round(q[..., 1] * 3); h = np.zeros((S, S)); r = np.random.default_rng(4); g = r.normal(size=(S, S))
    # maille : côtes verticales, gris chiné, plis serrés au-dessus de la ceinture, biais cousu au bord
    t = pi_ == 1; aa = np.where(np.abs(z) + np.abs(x) > 0, np.arctan2(x, z - .1), 0); arc = aa * 1.75; co_ = np.cos(arc * 2 * np.pi / .052); chi = gaussian_filter(g, .8); chi /= chi.std(); chi2 = gaussian_filter(r.normal(size=(S, S)), (7, .8)); chi2 /= chi2.std()
    pli = lambda y0, l, f, p: np.exp(-((y - y0) / l) ** 2) * np.sin(y * f + np.sin(aa * 2.3 + p) * 2.2 + np.sin(aa * 5.1 + p * 2) * .7); pl = pli(2.75, .42, 24, .3) * .8 + pli(3.3, .5, 15, 1.7) * .55 + pli(4.0, .6, 9, 2.9) * .22
    bi = t & (bd < .085) & (y > 3); so = np.exp(-((bd - .098) / .012) ** 2) * (y > 3); sh = np.where(t, sh * np.where(bi, 1.06, .97 + .075 * co_) * (1 + chi * .035 + chi2 * .055 + pl * .10) * (1 - .32 * so), sh); h = np.where(t, np.where(bi, .8, co_ * .85) + pl * 2.4 - so * 1.2, h)
    # cuir : grain, usure, coutures, trous
    c = pi_ == 2; w = np.minimum(v, 1 - v) * .60; tache = gaussian_filter(r.normal(size=(S, S)), 9); tache /= tache.std(); gr = gaussian_filter(g, 1.1); gr /= gr.std(); L = np.where(co == 1, 1.04, np.where(co == 2, .93, 1.10)); sh = np.where(c, sh * L * (1 + tache * .05 + gr * .035) * (1 - .35 * st(.03, .0, w)), sh); h = np.where(c, gr * .22, h)
    dash = (np.sin(a * 150) > -.35); fil = np.exp(-((w - .062) / .009) ** 2) * c * (co < 3); sh = sh * (1 - .42 * fil * dash); h = h - fil * .7 + fil * dash * .5
    for code, A_, V_ in ((1, np.arange(.72, 1.35, .135), (.52,)), (2, (.24, .40), (.30, .72))):
        for a_ in A_:
            for v_ in V_: d = np.hypot((a - a_) * 1.75, (v - v_) * .60); k = (co == code) * c; tr = st(.036, .026, d) * k; an_ = np.exp(-((d - .042) / .010) ** 2) * k; sh = sh * (1 - .90 * tr) * (1 - .18 * an_); h = h + an_ * .8 - tr * 1.5
    # pantalon : toile mate, couture de braguette, poches
    p_ = pi_ == 0; k = p_ & (z > .3); cu = np.exp(-((x - .05 * st(1.6, .3, y) - .02) / .012) ** 2) * k * (y > .1) * (y < 1.75) + np.exp(-((np.abs(x) - 1.35 - (1.5 - y) * .22) / .012) ** 2) * k * (y > .5) * (y < 1.7); sh = sh * (1 - .35 * cu) * np.where(p_, 1 + gaussian_filter(g, .7) * .06, 1); h = h - cu * 1.4
    Image.fromarray((np.stack([sh * .75, zo / 3, sh * 0], -1).clip(0, 1) * 255).round().astype(np.uint8)).save(OUT + '/M_debardeur.png', optimize=True)
    h = gaussian_filter(h, .55); gy, gx = np.gradient(h); nm = np.stack([-gx * .9, gy * .9, np.ones_like(h)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); Image.fromarray(((nm * .5 + .5) * 255).round().astype(np.uint8)).save(OUT + '/M_debardeur_n.webp', quality=80, method=6)
dessin_habit(); print('habit fait', flush=True)

# ================================================================ corps : ce que l'habit cache est retiré
td = tree(Pd, F_); bdd = bdist(Pd, F_); cache = (V[:, 1] < 2.35) & (arm(WB) < .5) | PARTS['S_baskets'].delv
for i in u_:
    if cache[i] or arm(WB)[i] > .6 or V[i, 1] < 2: continue
    n = N0[i]; h_ = td.ray_cast(Vector(NU[i] - n * .12), Vector(n), .9); cache[i] = h_[0] is not None and bdd[F_[h_[2]]].min() > .46
MQ = {'debardeur_baskets': ~cache[BQ4].any(1)}
bout('voir = np.any(', "exec(compile(open(_d + '/heros_pieces.py')", ("'peau_H'", "'peau_B', 88"), ("'visage_H'", "'visage_B'"), ("'pec_H'", "'pec_B'"), ("'bras_H'", "'bras_B'"))

# ================================================================ tatouages : relevés sur l'image fournie, comme un rapport à la peau, remis au net
def releve(x0, y0, x1, y1, k=8):
    im = Image.open(sys.argv[3]).convert('RGB').crop((x0, y0, x1, y1)); im = np.asarray(im.resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)).astype(float) / 255; g_ = im @ [.4, .45, .15]; from scipy.ndimage import percentile_filter as pf
    p = g_[::k, ::k]; hi = np.asarray(Image.fromarray((lisse_(pf(p, 88, size=26), 8) * 255).astype(np.uint8)).resize(g_.shape[::-1], Image.BICUBIC)) / 255.; n = lisse_(g_ / np.maximum(hi, .08), 1.5); return .20 + .80 * st(.52, .86, n)
def pose_encre(A, nom, X, Y, enc, k):
    h, w = enc.shape; r = map_coordinates(enc, [Y * h, X * w], order=1, mode='nearest'); k = k * st(0, .05, X) * st(1, .80, X) * st(0, .22, Y) * st(1, .82, Y); r = 1 - (1 - r) * k; im = np.asarray(Image.open(f'{OUT}/{nom}.webp').convert('RGB')).astype(float); t = r[..., None] ** np.array([1.0, .93, .86]); Image.fromarray((im * t).clip(0, 255).round().astype(np.uint8)).save(f'{OUT}/{nom}.webp', quality=90, method=6)
if 'GEO' not in os.environ:
    t, a = bras_(A3[..., :3]); a = np.where(a < -80, a + 360, a); a2 = np.where(a > 96, 192 - a, a); Yp = 262 + (t + .06) / .56 * 136; bo = np.interp(Yp, [255, 262, 273, 284, 300, 328, 360, 386, 400], [100, 95, 85, 78, 71, 68, 63, 60, 58]) + 3     # bord du bras sur la photo : le fond n'est jamais copié
    pose_encre(A3, 'bras_B', (bo + (96 - a2) / 76 * (148 - bo) - 50) / 104, (Yp - 254) / 150, releve(50, 254, 154, 404), st(168, 130, a) * st(8, 24, a) * st(278, 298, Yp) * st(400, 380, Yp) * .95)
    pose_encre(A2, 'pec_B', (A2[..., 0] + .98) / .98, (6.52 - A2[..., 1]) / .86, releve(270, 268, 368, 354), .85 * st(-.96, -.80, A2[..., 0]))
exec(compile(open(_d + '/baron_tete.py').read(), 'baron_tete.py', 'exec'))
