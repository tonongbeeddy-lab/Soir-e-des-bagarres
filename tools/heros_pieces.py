# Suite de build_heros.py : tatouages, barbe, bonnet, tresses courtes, bandages, jogging, réajustement des tenues, écriture.
import pickle
cartes = np.load(OUT + '/cartes.npz'); A0, A1, A2, A3 = (cartes[k].astype(float) for k in ('A0', 'A1', 'A2', 'A3'))

# ================================================================ tatouages : relevés sur l'image fournie, écrits comme un rapport à la peau (se multiplient avec sa couleur)
def rapport(im, peau_):
    """Couleur divisée par celle de la peau claire voisine."""
    return im / np.array(peau_)
def ech(im, x, y, vide=1.):
    h, w = im.shape[:2]; r = np.stack([map_coordinates(im[..., k], [y, x], order=3, mode='nearest') for k in range(3)], -1); r[(x < 1) | (y < 1) | (x > w - 2) | (y > h - 2)] = vide; return r
REFP = (.74, .43, .20)
def contraste(r, t, bas=.09):
    """Encre remise au net : le plus sombre et la peau claire de chaque endroit donnent l'échelle."""
    from scipy.ndimage import percentile_filter as pf
    g_ = r @ [.45, .45, .10]; lo, hi = (gaussian_filter(pf(g_, q, size=t), t / 3) for q in (4, 93)); hi = np.maximum(hi, lo + .16); n = np.clip((g_ - lo) / (hi - lo), 0, 1.05) ** 1.15; n = bas + (1 - bas) * n; return np.clip(r, 0, 1.6) * (n / np.maximum(g_, .05))[..., None]
def releve(src):
    im = np.asarray(Image.open(src).convert('RGB')).astype(float) / 255; k = im.shape[1] / 440
    li = im[int(180 * k):int(340 * k), int(90 * k):int(245 * k)]; h, w = li.shape[:2]; y, x = np.mgrid[0:h, 0:w] * 700 / h     # repère : 700 px de haut
    el = np.hypot((x - 372) / 232, (y - 345) / np.where(y > 345, 236, 266)); tip = np.hypot((x - 150) / 105, (y - 185) / 110); d = np.minimum(el, tip); r = rapport(li, REFP)
    brut = np.clip(r, 0, 1.6) * (np.clip((r @ [.45, .45, .10] - .44) / .44, .05, 1.1) / np.maximum(r @ [.45, .45, .10], .05))[..., None]; cr = contraste(r, 34); r = brut + (cr - brut) * st(1.0, .88, el)[..., None]; k_ = st(1.03, .93, d)[..., None]; lion = np.clip(1 + (r - 1) * k_, .04, 1)
    lion[(d > 1) & (lion.min(-1) > .86)] = 1
    br = im[int(195 * k):int(375 * k), int(310 * k):int(400 * k)]; hb, wb = br.shape[:2]; ref = np.array([.70, .40, .19]); y, x = np.mgrid[0:hb, 0:wb] * 700 / hb; lum_ = br @ [.3, .59, .11]
    rb = contraste(rapport(br, REFP), 30)
    return lion, rb
def encre(r): g_ = (r @ [.4, .4, .2])[..., None]; rouge = np.clip((r[..., :1] - r[..., 1:2]) * 3, 0, 1); return g_ * [1, .985, .97] + (r - g_) * (.22 + .75 * rouge)
SRC = sys.argv[3] if len(sys.argv) > 3 else None
def tatouage(A, lion, bras_):
    P, N, wa = A[..., :3], A[..., 3:6], A[..., 6]; r = np.ones(P.shape)
    X = 625 + (P[..., 0] + .02) / .0037; Y = 612 - (P[..., 1] - 4.98) / .00325; h = lion.shape[0]; e = encre(ech(lion, X * h / 700 - .5, Y * h / 700 - .5)); r = np.where(((N[..., 2] > .02) & (P[..., 0] < .1))[..., None], e, r)
    a, e_ = J[BI['uarmL']], J[BI['farmL']]; ax = (e_ - a) / np.linalg.norm(e_ - a); t = (P - a) @ ax / np.linalg.norm(e_ - a); f = np.array([0, 0, 1.]) - ax * ax[2]; f /= np.linalg.norm(f); o = np.cross(ax, f); o *= np.sign(o[0]); q = P - a; an = np.degrees(np.arctan2(q @ o, q @ f))
    Y = 135 + (t - .02) / .84 * 560; bord = np.interp(Y, [60, 110, 180, 250, 350, 430, 520, 620, 700], [121, 181, 221, 233, 226, 246, 271, 286, 292]) - 9; an2 = np.where(an > 84, 168 - an, an); bg_ = np.interp(Y, [90, 200, 330, 420, 520, 660], [128, 112, 104, 108, 140, 236]); lin_ = bg_ + (bord - bg_) * (an2 - 6) / 78; X = np.where(an2 > 6, lin_, bg_ + (an2 - 6) * 1.6)
    h = bras_.shape[0]; e = encre(ech(bras_, X * h / 700 - .5, Y * h / 700 - .5)); gauche = np.interp(Y, [90, 200, 330, 420, 520, 660], [128, 112, 104, 108, 140, 236]); k_ = st(gauche - 14, gauche + 10, X) * st(80, 110, Y) * st(675, 650, Y) * st(.25, .5, wa) * (P[..., 0] > 0) * st(-10, 0, an) * st(178, 168, an)
    return np.where(k_[..., None] > 0, 1 + (e - 1) * k_[..., None], r)
if SRC:
    lion, bras_ = releve(SRC)
    for A, n in ((A2, 'tatou_lion'), (A0, 'tatou_corps'), (A3, 'tatou_bras')):
        r = tatouage(A, lion, bras_); r = np.clip(r + (r - gaussian_filter(r, (1.6, 1.6, 0))) * .5, 0.03, 1); r[r.min(-1) > .955] = 1
        Image.fromarray(((r[:384, :768] if n == 'tatou_corps' else r) * 255).round().astype(np.uint8)).save(f'{OUT}/{n}.webp', quality=90, method=6)

# ================================================================ barbe : duvet sombre sur la peau, puis coques de poils
S_ = 512; mb = barbe_m(A1[..., :3]) * (A1[..., 9] < .35); poil = np.clip(sens(rng.normal(size=(S_, S_)), 2.6, .75) * 3.2, -1, 1); mb2 = np.clip(mb * 1.25 + poil * .30 * (mb > .04), 0, 1); al = np.clip(st(.18, .80, mb2) * (.80 + poil * .14), 0, 1)
Image.fromarray(np.dstack([np.full((S_, S_, 3), 14, np.uint8), (al * 255).astype(np.uint8)]), 'RGBA').save(f'{OUT}/barbe_peau.webp', quality=82, alpha_quality=80, method=6, exact=True)
bm_ = barbe_m(P0[:NV]) * (V[:, 1] < 9.1); usd = np.zeros(NV, bool); usd[btr.reshape(-1)] = True; lv0 = lev[:NV]
ok = bm_[btr].max(1) > .30; ok &= (WB[btr][..., BI['head']].min(1) > .15) & (lv0[btr].max(1) < .75) & (V[btr][:, :, 2].min(1) > .3) & in_v[np.r_[np.arange(nq), np.arange(nq)]]
NC = 4; bt, btuv = btr[ok], btu[ok]; k_, inv_ = np.unique(np.stack([bt.reshape(-1), btuv.reshape(-1)], 1), axis=0, return_inverse=True); inv_ = inv_.reshape(-1, 3); nb0 = len(k_); bsrc = np.tile(k_[:, 0], NC); coq = np.repeat(np.arange(NC), nb0)
uvb = UV[k_[:, 1]].copy(); uvb = np.stack([(uvb[:, 0] - VIS[0]) / VIS[2], ((1 - uvb[:, 1]) - VIS[1]) / VIS[2]], 1); tuile = np.array([[0, 0], [.5, 0], [0, .5], [0, .5]]); BU = np.concatenate([(np.clip(uvb, .004, .996) * .5 + tuile[c]) for c in range(NC)])
epais = np.clip(bm_, 0, 1) * (.036 + .052 * st(8.0, 7.6, V[:, 1]) * st(.9, 1.5, V[:, 2])) + .004
def barbe_pos(P):
    N = vnormals(P, btr); lo = np.array([0, -1, .25]); q = P[bsrc] + (N[bsrc] + lo * .28 * (coq / NC)[:, None]) * (epais[bsrc] * (coq + 1) / NC)[:, None]; return q, N[bsrc]
BI_ = np.concatenate([inv_ + nb0 * c for c in range(NC)])
ti = np.zeros((512, 512, 4), np.uint8); mbs = np.asarray(Image.fromarray((mb * 255).astype(np.uint8)).resize((256, 256), Image.BOX)).astype(float) / 255
for c, (tx, ty) in enumerate(((0, 0), (256, 0), (0, 256))):   # plus on s'éloigne de la peau, plus les poils sont rares
    n = sens(rng.normal(size=(256, 256)), 1.25, .75); n /= n.std(); a = np.clip(mbs * 1.6, 0, 1) * 2.1 - .55 - [.0, .75, 1.35][c] + n * .75; ti[ty:ty + 256, tx:tx + 256, :3] = (np.array([[[26, 20, 17]]]) * (1 + n[..., None] * .35)).clip(4, 70); ti[ty:ty + 256, tx:tx + 256, 3] = (np.clip(a, 0, 1) * 255)
# ---- bandages : dessous noir, lignes rouges, marque « EJ » et couronne (bande de texture 256 x 256)
from PIL import ImageDraw, ImageFont
def police(n):
    f = [p for p in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in p and 'Sans' in p and 'Oblique' not in p]; return ImageFont.truetype(sorted(f, key=len)[0], n)
def couronne(d, x, y, l, c): h = l * .62; d.polygon([(x, y + h), (x - l * .04, y + h * .22), (x + l * .24, y + h * .55), (x + l * .5, y), (x + l * .76, y + h * .55), (x + l * 1.04, y + h * .22), (x + l, y + h)], fill=c); [d.ellipse([x + l * a - l * .07, y + h * b - l * .07, x + l * a + l * .07, y + h * b + l * .07], fill=c) for a, b in ((-.04, .16), (.5, -.06), (1.04, .16))]
im = Image.new('RGB', (1024, 1024), (24, 24, 27)); d = ImageDraw.Draw(im)
for y in (110, 250, 700, 850): d.rectangle([0, y, 1024, y + 62], fill=(176, 22, 26))
for x in (90, 602): d.rectangle([x - 40, 372, x + 330, 640], fill=(18, 18, 20)); couronne(d, x + 20, 432, 120, (240, 236, 226)); d.text((x + 160, 418), 'EJ', font=police(150), fill=(240, 236, 226))
b_ = np.asarray(im.resize((256, 256), Image.LANCZOS)).astype(float); yy, xx = np.mgrid[0:256, 0:256]; b_ *= (1 + .16 * np.sin(yy * 1.9)[..., None] + rng.normal(size=(256, 256, 1)) * .05) * (1 - .42 * np.exp(-((yy % 64 - 1) / 2.2) ** 2))[..., None]
ti[256:, 256:, :3] = b_.clip(0, 255); ti[256:, 256:, 3] = 255; Image.fromarray(ti, 'RGBA').save(f'{OUT}/barbe.webp', quality=88, alpha_quality=90, method=6, exact=True)

def poignets(P, Jx):
    """Bandes enroulées : anneaux posés sur l'avant-bras par lancer de rayons, bourrelets à chaque tour."""
    t_ = tree(P, btr); na, rows = 28, 17; out = []; uv = []; W = []
    for s in 'LR':
        e, h, f = Jx[BI['farm' + s]], Jx[BI['hand' + s]], Jx[BI['fing1' + s]]; a = (h - e) / np.linalg.norm(h - e); a2 = (f - h) / np.linalg.norm(f - h)
        for j in range(rows):
            v = j / (rows - 1); q = -.92 + 1.18 * v; c = h + (a * q if q < 0 else a2 * q); ax = a if q < -.1 else (a + a2) / np.linalg.norm(a + a2); x = np.cross(ax, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(ax, x)
            rr = []
            for i in range(na):
                an = i / na * 2 * math.pi; d_ = x * math.cos(an) + y * math.sin(an); k = t_.ray_cast(Vector(c), Vector(d_), 1.2); rr.append(k[3] if k[0] is not None else .33)
            rr = np.clip(np.array(rr), .18, .52); rr = (rr + np.roll(rr, 1) + np.roll(rr, -1)) / 3; bord_ = min(1, 6 * min(v, 1 - v) + .15); ep = .012 + (.040 + .016 * abs(math.sin(v * 4 * math.pi))) * bord_
            for i in range(na + 1): an = i / na * 2 * math.pi; out.append(c + (x * math.cos(an) + y * math.sin(an)) * (rr[i % na] + ep)); uv.append((1 - .5 * (i / na), .5 + .5 * v)); w = np.zeros(len(BONES)); k = st(-.45, .12, q) * .8; w[BI['hand' + s]] = k; w[BI['farm' + s]] = 1 - k; W.append(w)
    F = []; n1 = na + 1
    for o in (0, rows * n1):
        for j in range(rows - 1):
            for i in range(na): A_ = o + j * n1 + i; F += [(A_, A_ + 1, A_ + n1 + 1), (A_, A_ + n1 + 1, A_ + n1)]
    P_, F = np.array(out), np.array(F); c = P_[F].mean(1); n = np.cross(P_[F[:, 1]] - P_[F[:, 0]], P_[F[:, 2]] - P_[F[:, 0]])
    for o in (0, 1):   # faces vers l'extérieur
        m = slice(o * len(F) // 2, (o + 1) * len(F) // 2); s = 'LR'[o]
        if (n[m] * (c[m] - (Jx[BI['hand' + s]] * .7 + Jx[BI['farm' + s]] * .3))).sum() < 0: F[m] = F[m][:, ::-1]
    return P_, F, np.array(uv), np.array(W)

# ================================================================ bonnet souple qui retombe derrière
def bonnet(V):
    hd, c, top = scalp(V); ts = btr[np.isin(btr, hd).all(1)]; bvh = tree(V, ts); nu, nv = 80, 34; c = np.array([0, top - 1.06, .10]); P = []
    yb = lambda a: top - (.66 + .42 * (1 - math.cos(a)) / 2 + .42 * max(0, -math.cos(a)) ** 1.5)
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            a = i / nu * 2 * math.pi + math.pi; d2 = np.array([math.sin(a), 0, math.cos(a)]); lim = math.atan2(1.0, yb(a) - c[1])                  # angle du bord
            for _ in range(5):
                d_ = d2 * math.sin(lim) + np.array([0, math.cos(lim), 0]); h = bvh.ray_cast(Vector(c + d_ * 3), Vector(-d_), 3); r = np.linalg.norm(np.array(h[0]) - c) if h[0] is not None else 1.0; lim = math.atan2(math.sqrt(max(r * r - (yb(a) - c[1]) ** 2, .1)), yb(a) - c[1])
            th = lim * v ** .92 + .001; d_ = d2 * math.sin(th) + np.array([0, math.cos(th), 0]); h = bvh.ray_cast(Vector(c + d_ * 3), Vector(-d_), 3); r = np.linalg.norm(np.array(h[0]) - c) if h[0] is not None else 1.0
            av, ar = max(0, math.cos(a)), max(0, -math.cos(a)); s = math.sin(math.pi * min(1, v * 1.0)); band_ = st(.66, .70, v)            # bandeau du front
            r += .045 + .02 * band_ + .24 * (1 - band_) * st(1.0, .55, v) * (.55 + .45 * av) + ar ** .8 * .50 * s ** 1.1 + .035 * (1 - st(.985, 1, v)) * st(.93, .96, v)
            p = c + d_ * r; k = ar ** 1.2 * math.exp(-((v - .62) / .24) ** 2); p = p + np.array([0, -.30 * k, -.22 * k])
            # plis : tirés depuis l'arrière, plus un ourlet
            pl = (.030 * math.sin(a * 11 + v * 5) + .022 * math.sin(a * 19 - v * 9 + 1.3)) * (1 - av) ** .7 * s + .022 * math.sin(v * 26 + 2.2 * math.cos(a)) * (1 - band_) * s * (.4 + .6 * ar); P.append(p + d_ * pl)
    P = np.array(P).reshape(nv + 1, nu + 1, 3)
    for _ in range(2):
        Q = P.copy(); Q[1:-1] = (P[:-2] + P[2:] + P[1:-1] * 2) / 4; R = np.concatenate([Q[:, -2:-1], Q, Q[:, 1:2]], 1); P = (R[:, :-2] + R[:, 2:] + R[:, 1:-1] * 2) / 4
    P[0] = P[0].mean(0); inn = P[-1] - (P[-1] - c) * .07; P = np.concatenate([P, inn[None]]); nr = nv + 2; P = P.reshape(-1, 3); F = []
    for j in range(nr - 1):
        for i in range(nu): A_ = j * (nu + 1) + i; F += [(A_, A_ + nu + 1, A_ + nu + 2), (A_, A_ + nu + 2, A_ + 1)]
    uv = np.array([(i / nu, 1 - min(1, j / (nv + .6))) for j in range(nr) for i in range(nu + 1)]); return P, np.array(F), uv
_P, _F, _u = bonnet(BODY['M1']); _n = np.cross(_P[_F[:, 1]] - _P[_F[:, 0]], _P[_F[:, 2]] - _P[_F[:, 0]]); _s = (_n * (_P[_F].mean(1) - _P.mean(0))).sum() < 0
def bonnet_(V): P, F, uv = bonnet(V); return P, (F[:, ::-1] if _s else F), uv
def texture_bonnet(S=256):
    P, F, uv = bonnet_(BODY['M3']); ao = occl(P, F, [tree(BODY['M3'], BODYTRI)]); m = raster(uv, F, np.concatenate([ao[:, None], P], 1)[F], S * 2); sh = .42 + .58 * np.clip(m[..., 0] / np.percentile(ao, 80), 0, 1.05); y, x = np.mgrid[0:S * 2, 0:S * 2] / (S * 2)
    im = Image.new('L', (S * 2, S * 2), 0); d = ImageDraw.Draw(im); X = .5 + .055; c_ = S * 2; ImageDraw.Draw(im)
    l_ = Image.new('L', (360, 300), 0); dl_ = ImageDraw.Draw(l_); couronne(dl_, 110, 30, 140, 255); dl_.text((180, 118), 'EJ', font=police(150), fill=255, anchor='mt'); l_ = l_.resize((78, 96), Image.LANCZOS); im.paste(l_, (int(X * c_), int(.745 * c_))); z = np.asarray(im).astype(float) / 255
    n = rng.normal(size=sh.shape); sh = sh * (1 + n * .035) * (1 - .5 * np.exp(-((y - .69) / .004) ** 2)) * (1 - .25 * np.exp(-((y - .93) / .003) ** 2)); zz = np.where(z > .45, 3, 1); sh = np.where(zz == 3, .98, sh)
    q = (np.stack([sh * .75, zz / 3, sh * 0], -1).clip(0, 1) * 255).astype(np.uint8); Image.fromarray(q).save(f'{OUT}/C_durag.png')
texture_bonnet()

# ================================================================ petites tresses torsadées
def vanilles(V, n, dos):
    hd, c, top = scalp(V); bvh = tree(V, btr); r_ = np.random.default_rng(8); P, F, uv = [], [], []; seg, side = 9, 6
    for k in range(n):
        if dos: a = math.pi * (.60 + .80 * ((k + .5) / n)) + r_.uniform(-.05, .05); th = 1.50 + .22 * (k % 3) - .10 * abs(math.cos(a)); L = r_.uniform(.75, 1.25)
        else: g_ = (k + .5) / n; th = math.acos(1 - g_ * 1.05); a = k * 2.39996; L = r_.uniform(.8, 1.2) * (.75 + .35 * g_); th = th if math.cos(a) < .2 else min(th, .95)
        d_ = np.array([math.sin(th) * math.sin(a), math.cos(th), math.sin(th) * math.cos(a)]); h = bvh.ray_cast(Vector(c + d_ * 3), Vector(-d_), 3); p = np.array(h[0]) + d_ * .02 if h[0] is not None else c + d_; v = d_ * (.75 if dos else 1.0) + np.array([math.sin(a), 0, math.cos(a)]) * .25; path = []; ph = r_.uniform(0, 6)
        for s in range(seg + 1):
            path.append(p.copy()); v = v * .70 + np.array([.12 * math.sin(ph + s), -1., .12 * math.cos(ph * 2 + s)]) * .42; q = p + v / np.linalg.norm(v) * L / seg; h = bvh.find_nearest(Vector(q))
            if h[0] is not None: nn = np.array(h[1]); dd = (q - np.array(h[0])) @ nn; q = q + nn * max(0, .10 - dd)
            p = q
        b0 = len(P)
        for s, q in enumerate(path):
            t = path[min(s + 1, seg)] - path[max(s - 1, 0)]; t /= np.linalg.norm(t); x = np.cross(t, [0, 0, 1.]); x /= max(np.linalg.norm(x), 1e-6); y = np.cross(t, x); r = .082 * (1.10 if s % 2 else .88) * (1 - .5 * (s / seg) ** 4)
            for i in range(side): an = i / side * 2 * math.pi + s * .8; P.append(q + (x * math.cos(an) + y * math.sin(an)) * r * (1.12 if i % 3 == 0 else .95)); uv.append((i / side, s * .6))
        P.append(path[-1] + (path[-1] - path[-2]) * .25); uv.append((.5, 5.6))
        for s in range(seg):
            for i in range(side): i2 = (i + 1) % side; A_, B_ = b0 + s * side, b0 + (s + 1) * side; F += [(A_ + i, A_ + i2, B_ + i2), (A_ + i, B_ + i2, B_ + i)]
        for i in range(side): F.append((b0 + seg * side + i, b0 + seg * side + (i + 1) % side, b0 + (seg + 1) * side))
    return np.array(P), np.array(F), np.array(uv)

# ================================================================ jogging à bande, taille élastique et cordons
J0['M3'] = J; FBs = ['M3']; MODELE = {}
def jogging():
    b0 = 'M3'; tw, bas = 1.98, -7.02; g_ = Garment('M_torse', FBs); L0 = lisse(b0, 20)
    fn = lambda P, W: np.minimum(np.minimum(P[:, 1] - bas, tw - .22 - P[:, 1]), (.4 - arm(W)) * 6); A, F = cut(BQ, fn, 1, b0); Q = A @ BODY[b0]; y = Q[:, 1]; ent = np.exp(-(Q[:, 0] / .5) ** 2) * ss(tw - .8, tw - 1.7, y)
    off = .075 + .125 * ss(tw - .2, tw - 1.4, y) + .05 * ss(-1, -3, y) - .02 * ss(-5.0, -6.8, y) + .16 * ent; R = fit(A @ BODY[b0], F, [tree(L0, BODYTRI)], off, 30); nb = adj(F, len(R)); W = A @ WB
    for _ in range(4): W = nb @ W * .6 + W * .4
    for _ in range(3): R = R * .5 + (nb @ R) * .5
    # plis du tissu : tassement aux chevilles, tirages au genou et à l'aine
    N = vnormals(R, F); sg = np.sign(R[:, 0]); cx = np.interp(-R[:, 1], [-J[BI['thighL']][1], -J[BI['shinL']][1], -J[BI['footL']][1]], [J[BI[b]][0] for b in ('thighL', 'shinL', 'footL')]); cz = np.interp(-R[:, 1], [-J[BI['thighL']][1], -J[BI['shinL']][1], -J[BI['footL']][1]], [J[BI[b]][2] for b in ('thighL', 'shinL', 'footL')])
    an = np.arctan2(sg * R[:, 0] - cx, R[:, 2] - cz); y = R[:, 1]; yg = J[BI['shinL']][1]; pl = lambda f, a, p: np.sin(y * f + a * np.sin(an * 1 + p) * 2 + sg * p)
    h = .055 * ss(-5.2, -6.7, y) * ss(bas, bas + .25, y) * pl(9.5, .9, 1.1) + .030 * np.exp(-((y - yg) / .75) ** 2) * pl(7, 1.3, .4) * (.4 + .6 * (np.cos(an) < .3)) + .028 * np.exp(-((y - .55) / .7) ** 2) * np.sin((y - np.abs(R[:, 0]) * .9) * 8) * (R[:, 2] > 0) + .016 * pl(4, 2.1, 2.2) * ss(tw, tw - 1, y)
    R = R + N * h[:, None]; cu = ss(bas + .42, bas + .30, y); ax = np.stack([sg * cx, y, cz], 1); R = R + (ax - R) * (cu * .10)[:, None]; P = {b0: R}; z = np.full(len(F), 2.); g_.add(P, F, W, z, sides(R, F, W, lambda c: np.full(len(c), .05)) + 2 * (R[F].mean(1)[:, 0] > 0), h * 2)
    na = 96; tt = tree(BODY[b0], TORSO); rows = [(-.42, .050), (-.40, .095), (-.30, .120), (-.21, .128), (-.12, .120), (-.02, .100), (.005, .075), (-.01, .03), (-.10, -.01)]; Cb = []
    for dy, o_ in rows:   # taille élastique : anneau posé sur le bassin, bord replié
        yy_ = tw + dy; c_ = np.array([0, yy_, J[BI['hips']][2]]); rr = []
        for i in range(na): a_ = i / na * 2 * math.pi; h_ = tt.ray_cast(Vector(c_ + np.array([math.sin(a_), 0, math.cos(a_)]) * 4), Vector((-math.sin(a_), 0, -math.cos(a_))), 4); rr.append(np.hypot(h_[0][0], h_[0][2] - c_[2]) if h_[0] is not None else 1.4)
        rr = np.array(rr)
        for _ in range(6): rr = np.maximum(rr, (np.roll(rr, 1) + np.roll(rr, -1)) / 2)
        a_ = np.arange(na) / na * 2 * np.pi; rr = rr + o_ + (np.sin(a_ * 48) * .007 if -.41 < dy < 0 else 0); Cb.append(np.stack([np.sin(a_) * rr, np.full(na, yy_), c_[2] + np.cos(a_) * rr], 1))
    Cb = np.concatenate(Cb); Fc = gridF(na, len(rows)); n_ = np.cross(Cb[Fc[:, 1]] - Cb[Fc[:, 0]], Cb[Fc[:, 2]] - Cb[Fc[:, 0]]); m_ = Cb[Fc].mean(1); ext = ((Fc // na >= 1) & (Fc // na <= 5)).all(1); q_ = (n_ * (m_ - [0, 0, J[BI['hips']][2]]) * [1, 0, 1]).sum(1)[ext].sum(); print('ceinture', round(q_, 3))
    if q_ < 0: Fc = Fc[:, ::-1]
    C = {b0: Cb}; g_.add(C, Fc, bodyW(C[b0], b0), 2, half(C[b0], Fc))
    tb = Multi([tree(C[b0], Fc), tree(R, F)]); PP_, FF_ = [], []
    for sx, L in ((-1, 1.10), (1, .92)):    # cordons
        seg, sd = 12, 6; path = []
        for s in range(seg + 1): v = s / seg; q = surf(tb, sx * (.20 + .05 * math.sin(v * 3)), tw - .16 - L * v); path.append(q[0] + [0, 0, .035 + .02 * math.sin(v * math.pi)] if q is not None else path[-1])
        b1 = sum(len(x) for x in PP_); T_ = []
        for s, q in enumerate(path):
            for i in range(sd): an_ = i / sd * 2 * math.pi; r = .032 * (1.55 if s >= seg - 1 else 1); T_.append(q + [math.cos(an_) * r, 0, math.sin(an_) * r])
        PP_.append(np.array(T_)); FF_ += [t for s in range(seg) for i in range(sd) for A_, B_, i2 in ((b1 + s * sd, b1 + (s + 1) * sd, (i + 1) % sd),) for t in ((A_ + i, B_ + i, B_ + i2), (A_ + i, B_ + i2, A_ + i2))]
    PP_ = np.concatenate(PP_); FF_ = np.array(FF_); n_ = np.cross(PP_[FF_[:, 1]] - PP_[FF_[:, 0]], PP_[FF_[:, 2]] - PP_[FF_[:, 0]])
    if n_[FF_[:, 0] % 6 == 1][:, 2].sum() < 0: FF_ = FF_[:, ::-1]
    g_.add({b0: PP_}, FF_, bodyW(PP_, b0), np.where((FF_.min(1) // 6 % 13) >= 11, 3, 2), 0); pt = g_.done(1024, .03); q_ = Image.open(OUT + '/M_torse_n.webp').convert('RGB'); q_.resize((512, 512), Image.LANCZOS).save(OUT + '/M_torse_n.webp', quality=86, method=6)
    # bandes blanches et surpiqûres de taille, au pixel
    P_, F_ = pt.raw[0][b0], pt.raw[1]; q = np.asarray(Image.open(OUT + '/M_torse.png').convert('RGB')).astype(float) / 255; corps_n = len(R); m = raster(pt.uv, pt.idx, np.concatenate([P_[pt.src], (pt.src < corps_n)[:, None]], 1)[pt.idx], 1024); x, y, z = np.abs(m[..., 0]), m[..., 1], m[..., 2]; ys = -y
    cx = np.interp(ys, [-J[BI['thighL']][1], -J[BI['shinL']][1], -J[BI['footL']][1]], [J[BI[b]][0] for b in ('thighL', 'shinL', 'footL')]); cz = np.interp(ys, [-J[BI['thighL']][1], -J[BI['shinL']][1], -J[BI['footL']][1]], [J[BI[b]][2] for b in ('thighL', 'shinL', 'footL')])
    li = cz + .10 + .42 * ss(-.6, 1.8, y); band1 = (x > cx + .12) & (np.abs(z - li) < .085) & (m[..., 3] > .9) & (y < tw - .30) & (y > bas + .30); q[..., 1] = np.where(band1, 1, q[..., 1]); q[..., 0] = np.where(band1, .60 + (q[..., 0] - .5) * .5, q[..., 0])
    Image.fromarray((q.clip(0, 1) * 255).round().astype(np.uint8)).save(OUT + '/M_torse.png', optimize=True); return pt
BODY['M3'] = np.concatenate([VH[:13380], V[13380:]]); jogging(); BODY['M3'] = Vc   # posé sur le corps nu
exec(compile(open(_d + '/heros_ecrit.py').read(), 'heros_ecrit.py', 'exec'))
