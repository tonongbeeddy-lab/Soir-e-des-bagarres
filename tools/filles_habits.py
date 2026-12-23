# Suite de build_filles.py : robe polo rayée, ensemble camouflage (haut court et pantalon large), claquettes et sandales tressées.
import pickle
from PIL import ImageDraw, ImageFont
FB[:] = FT_; LIS = {b: lisse(b) for b in FT_}
def police(n):
    f = [p for p in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in p and 'Sans' in p and 'Oblique' not in p]; return ImageFont.truetype(sorted(f, key=len)[0], n)
class Vet(Garment):
    """Comme Garment, mais le dessin (rayures, bandes, marque, côtes) est posé au pixel, à partir de la position dans l'espace."""
    def fini(s, S, dessin, weave=.04, reduit=None):
        pt = s.done(S, weave); P, F = pt.raw[0]['F1'], pt.raw[1]; n = 0; num = []
        for x in s.p: num.append(np.full(len(x[0]['F1']), len(num))); 
        num = np.concatenate(num); a = arm(np.concatenate([x[2] for x in s.p])); q = np.asarray(Image.open(f'{OUT}/{s.name}.png').convert('RGB')).astype(float) / 255
        m = raster(pt.uv, pt.idx, np.concatenate([P[pt.src], a[pt.src][:, None], num[pt.src][:, None], pt.bd[pt.src][:, None], vnormals(P, F)[pt.src]], 1)[pt.idx], S); sh, z, h = q[..., 0], np.round(q[..., 1] * 3), np.zeros((S, S)); sh, z, h = dessin(sh, z, h, m[..., :3], m[..., 3], np.round(m[..., 4]).astype(int), m[..., 5], m[..., 6:9], S)
        Image.fromarray((np.stack([sh, z / 3, sh * 0], -1).clip(0, 1) * 255).round().astype(np.uint8)).save(f'{OUT}/{s.name}.png', optimize=True)
        rr = np.random.default_rng(3); h = gaussian_filter(h + rr.normal(size=(S, S)) * weave * .6, .7); gy, gx = np.gradient(h); nm = np.stack([-gx * 1.6, gy * 1.6, np.ones_like(h)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); im = Image.fromarray(((nm * .5 + .5) * 255).round().astype(np.uint8)); im = im.resize((reduit, reduit), Image.LANCZOS) if reduit else im; im.save(f'{OUT}/{s.name}_n.webp', quality=84, method=6); return pt
def ourlet(bd): return -np.exp(-((bd - .13) / .022) ** 2) * .5 + ss(.13, .10, bd) * .35

# ================================================================ robe polo : maille côtelée, rayures doubles, col et bas de manche unis
def anneaux(b, ys, na, serre=.10, ts=None):
    """Tours du corps, resserrés en douceur : le tissu épouse les hanches puis revient sur les cuisses."""
    ts = ts or tree(LIS[b], TORSO); R = np.stack([np.hypot(*(ring(BODY[b], y, na, 0, ts=ts) - [0, y, .25])[:, [0, 2]].T) for y in ys]); n = len(ys)
    for j in range(1, n): R[j] = np.maximum(R[j], R[j - 1] - serre)
    for _ in range(3): R[1:-1] = np.maximum(R[1:-1], (R[:-2] + R[2:]) / 2); R[1:-1] = (R[:-2] + R[1:-1] * 2 + R[2:]) / 4
    return (R + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 3
def grille(ys, R, na, ex=0): a = np.arange(na) / na * 2 * np.pi; return np.concatenate([np.stack([np.sin(a) * (r + ex), np.full(na, y), .25 + np.cos(a) * (r + ex)], 1) for y, r in zip(ys, R)])
def robe_polo():
    g = Vet('F_robe_polo', FT_); hem, yt = -1.95, YW + .06; P, F, W = bodice('F1', lambda x: 4.72 + 1.55 * x, lambda x: 5.55 + .25 * x, lambda x, z: YW - .32 + x * 0, .52, 1, .062, 34, {b: [tree(LIS[b], BODYTRI)] for b in FT_}); g.add(P, F, W, 1, sides(P['F1'], F, W, lambda c: np.full(len(c), .2)))
    na, ys = 112, np.linspace(yt, hem, 40); Fj = gridF(na, 41); R = {}
    for b in FT_:
        r = anneaux(b, ys, na) + .078; r[0] -= .03; r = np.concatenate([r, r[-1:] - .045]); R[b] = grille(np.r_[ys, hem + .03], r, na)     # bord replié
    g.add(R, Fj, skirtW(R['F1'], 'F1', YW), 1, half(R['F1'], Fj))
    C, Fc = collar(FT_, P, F, .40, .60, .20, fold=True, ends=.10, lean=.0); g.add(C, Fc, np.tile(np.eye(len(BONES))[BI['neck']] * .35 + np.eye(len(BONES))[BI['chest']] * .65, (len(C['F1']), 1)), 1, 0)
    J = J0['F1']; ax = [((J[BI['farm' + s]] - J[BI['uarm' + s]]), J[BI['uarm' + s]]) for s in 'LR']
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y = P[..., 0], P[..., 1]; av = np.where(x > 0, *(((P - o) @ (d / np.linalg.norm(d))) for d, o in ax)); br = a > .5; c = np.where(br, av * .98 + .12, y - .10); pas = .60; t = (c + 40 * pas) % pas - pas / 2; d_ = np.abs(np.abs(t) - .060)
        L = d_ < .032; L &= (k < 2) & ~((k == 0) & br & (av > .98)) & ~((k == 1) & (y < hem + .16)); an = np.arctan2(P[..., 0], P[..., 2] - .25); u = np.where(br, np.arctan2(P[..., 2] - ax[0][1][2], y - 0) * 14, an * 34 / 6.283 * 6.283); cote = np.cos(u * 2)
        tresse = np.sin((np.where(br, P[..., 2] * 6, an * 9)) * 9 + np.sign(t) * 1.2); sh = np.where(L, .70 + .05 * tresse, sh * (1 + .055 * cote)); h = h + .55 * cote * (k < 2) * ~L + L * (1.0 + .5 * tresse) + ourlet(bd) * (k < 2) + (k == 2) * .4 * np.cos(an * 70); z = np.where(L, 3, 1); return sh, z, h
    return g.fini(1024, dessin, reduit=768)

# ================================================================ ensemble camouflage
def ceinture(bs, tw, na=96, plis=36, ep=0.):
    """Taille élastique froncée, bord replié."""
    rows = [(-.46, .06), (-.42, .10), (-.32, .125), (-.22, .13), (-.12, .125), (-.02, .10), (.005, .07), (-.01, .03), (-.10, -.01)]; a_ = np.arange(na) / na * 2 * np.pi; Fc = gridF(na, len(rows))[:, ::-1]; C = {}
    for b in bs:
        r = anneaux(b, [tw + d for d, _ in rows], na); r = np.maximum(r, r.mean(0)[None] - .02); C[b] = np.concatenate([np.stack([np.sin(a_) * (q + o + ep + np.sin(a_ * plis + 2 * np.sin(a_ * 5)) * (.016 if -.45 < d < 0 else 0)), np.full(na, tw + d), .25 + np.cos(a_) * (q + o + ep + np.sin(a_ * plis + 2 * np.sin(a_ * 5)) * (.016 if -.45 < d < 0 else 0))], 1) for q, (d, o) in zip(r, rows)])
    m = C[bs[0]][Fc]; n = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); c = m.mean(1) - [0, 0, .25]; e = (Fc // na >= 1).all(1) & (Fc // na <= 5).all(1)
    if (n * c * [1, 0, 1]).sum(1)[e].sum() < 0: Fc = Fc[:, ::-1]
    return C, Fc
def cordons(bs, surfs, tw, L=((-1, 2.35), (1, 2.10)), r0=.036):
    seg, sd = 16, 6; R = {}; F = []
    for b in bs:
        PP_ = []
        for sx, l in L:
            path = []
            for s in range(seg + 1): v = s / seg; q = surf(surfs[b], sx * (.055 + .045 * math.sin(v * 3.1)), tw - .12 - l * v); path.append(q[0] + [0, 0, .04 + .02 * math.sin(v * math.pi)] if q is not None else path[-1] + [0, -l / seg, 0])
            for s, q in enumerate(path):
                for i in range(sd): an = i / sd * 2 * math.pi; r = r0 * (1.6 if s >= seg - 1 else 1); PP_.append(q + [math.cos(an) * r, 0, math.sin(an) * r])
        for x_ in (-1, 1):      # boucle du nœud
            q = surf(surfs[b], .0, tw - .20)[0] + [0, 0, .05]
            for s in range(seg + 1):
                t = s / seg * 2 * math.pi; c = q + np.array([x_ * (.16 - .16 * math.cos(t)), -.10 * (1 - math.cos(t)) * .5 + .07 * math.sin(t), .02])
                for i in range(sd): an = i / sd * 2 * math.pi; PP_.append(c + [math.cos(an) * r0 * .5, math.cos(an) * r0 * .8, math.sin(an) * r0])
        R[b] = np.array(PP_)
    for k in range(4): F += [t for s in range(seg) for i in range(sd) for A_, B_, i2 in ((k * (seg + 1) * sd + s * sd, k * (seg + 1) * sd + (s + 1) * sd, (i + 1) % sd),) for t in ((A_ + i, B_ + i, B_ + i2), (A_ + i, B_ + i2, A_ + i2))]
    F = np.array(F); n = vnormals(R[bs[0]], F); m = (np.arange(len(n)) % sd == 1) & (np.arange(len(n)) < 2 * (seg + 1) * sd); 
    if n[m][:, 2].sum() < 0: F = F[:, ::-1]
    return R, F
def camo():
    g = Vet('F_camo', FT_); tw, bas = 2.10, -7.93; J = J0['F1']; bas_h = lambda x, z: np.where(z > .2, 2.62 + .70 * np.clip(np.abs(x) / 1.25, 0, 1) ** 1.6, 3.18 + x * 0)
    P, F, W = bodice('F1', lambda x: 4.50 + 2.1 * x, lambda x: 5.55 + .25 * x, bas_h, .50, 1, lambda P: .062 + .05 * ss(3.6, 2.7, P[:, 1]), 34, {b: [tree(LIS[b], BODYTRI)] for b in FT_}); g.add(P, F, W, 1, sides(P['F1'], F, W, lambda c: np.full(len(c), .2)))
    C, Fc = collar(FT_, P, F, .42, .74, .30, fold=True, ends=.10, lean=.0); g.add(C, Fc, np.tile(np.eye(len(BONES))[BI['neck']] * .3 + np.eye(len(BONES))[BI['chest']] * .7, (len(C['F1']), 1)), 3, 0)
    # pantalon : coupé sur le corps, élargi en tube autour de chaque jambe, puis plissé
    fn = lambda P, W: np.minimum(np.minimum(P[:, 1] - bas, tw - .26 - P[:, 1]), (.4 - arm(W)) * 6); A, Fp = cut(BQ, fn, 1, 'F1'); Q = A @ BODY['F1']; ent = np.exp(-(Q[:, 0] / .5) ** 2) * ss(tw - .8, tw - 1.8, Q[:, 1]); R = {}; Wp = A @ WB; nb = adj(Fp, len(Q)); e = np.unique(border(Fp, len(Q)))
    for _ in range(6): Wp = nb @ Wp * .6 + Wp * .4
    for b in FT_:
        j = J0[b]; p_ = fit(A @ BODY[b], Fp, [tree(LIS[b], BODYTRI)], .13 + .08 * ss(tw - .3, tw - 1.6, Q[:, 1]) + .16 * ent, 18); sg = np.where(Q[:, 0] >= 0, 1, -1.); Y = [-j[BI[k]][1] for k in ('thighL', 'shinL', 'footL')]
        ax = lambda y, i: np.interp(-y, Y, [j[BI[k]][i] for k in ('thighL', 'shinL', 'footL')]); hy = j[BI['thighL']][1]; y = p_[:, 1]; cx, cz = ax(y, 0), ax(y, 2) - .05; dx, dz = sg * p_[:, 0] - cx, p_[:, 2] - cz; an = np.arctan2(dx, dz); r = np.hypot(dx, dz)
        k = ss(hy - .3, hy - 3.0, y); ou = np.where(dx > 0, 1.20 + .16 * k, np.minimum(1.2, cx - .07)); fb = 1.16 + .16 * k; but = 1 / np.sqrt((np.sin(an) / ou) ** 2 + (np.cos(an) / fb) ** 2); r2 = r + (np.maximum(but, r) - r) * k
        # plis : tombé droit, vagues qui grandissent vers le bas, cassure sur le pied
        f = np.sin(an * 4 + sg * .8 + .5 * np.sin(y * 1.1)) * .055 * ss(hy - .8, hy - 4, y) + np.sin(an * 7 - y * .5 + sg) * .028 * ss(hy - 1.5, hy - 5, y); f = f + .055 * np.sin(y * 6.5 + 2.0 * np.sin(an + sg * .7)) * ss(bas + 2.6, bas + .7, y) * ss(bas + .02, bas + .35, y) + .035 * np.sin(y * 4.2 - 1.8 * np.cos(an) + sg) * np.exp(-((y - j[BI['shinL']][1]) / 1.1) ** 2) + .035 * np.sin((y + np.abs(dx) * 1.2) * 6) * np.exp(-((y - hy + .4) / .7) ** 2) * (dz > 0)
        r2 = r2 + f * np.minimum(1, 1.2 * np.maximum(k, .35)) * np.where(dx < -.4, .35, 1); p_ = np.where((k > 0)[:, None], np.stack([sg * (cx + np.sin(an) * r2), y, cz + np.cos(an) * r2], 1), p_ + vnormals(p_, Fp) * f[:, None])
        for _ in range(3): q = nb @ p_; q[e] = p_[e]; p_ = p_ * .5 + q * .5
        R[b] = p_
    g.add(R, Fp, Wp, 2, sides(R['F1'], Fp, Wp, lambda c: np.full(len(c), .05)) + 2 * (R['F1'][Fp].mean(1)[:, 0] > 0))
    B, Fb = ceinture(FT_, tw); g.add(B, Fb, bodyW(B['F1'], 'F1'), 2, half(B['F1'], Fb)); K, Fk = cordons(FT_, {b: Multi([tree(B[b], Fb), tree(R[b], Fp)]) for b in FT_}, tw); g.add(K, Fk, bodyW(K['F1'], 'F1'), 3, 0)
    Y = [-J[BI[k]][1] for k in ('thighL', 'shinL', 'footL')]
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y, zz = P[..., 0], P[..., 1], P[..., 2]; T_ = k == 0; cote = T_ & (a < .35) & (np.abs(zz - .22 - .10 * (3.9 - y)) < .24 + .14 * ss(4.2, 3.2, y)) & (y < 4.35); liseret = T_ & (zz > .2) & (y > 4.2) & (bd < .075) & (np.abs(x) < .75); z = np.where(cote | liseret, 3, z); sh = np.where(cote | liseret, np.maximum(sh, .62) , sh)
        l_ = Image.new('L', (400, 200)); d = ImageDraw.Draw(l_); d.text((200, 100), 'EJ', font=police(190), fill=255, anchor='mm'); l_ = np.asarray(l_).astype(float) / 255; u, v = (x - .55) / .86 * 400, (5.16 - y) / .50 * 200; ok = T_ & (zz > .2) & (a < .4) & (u > 0) & (u < 399) & (v > 0) & (v < 199); mk = ok & (map_coordinates(l_, [np.where(ok, v, 0), np.where(ok, u, 0)], order=1) > .5); mk2 = mk | (k == 4); z = np.where(mk2, 3, z); sh = np.where(mk2, .74, sh)
        J_ = k == 2; li = np.interp(-y, Y, [J[BI[q]][2] for q in ('thighL', 'shinL', 'footL')]) + .02 + .25 * ss(-.6, 1.6, y); ex = np.abs(x) > np.interp(-y, Y, [J[BI[q]][0] for q in ('thighL', 'shinL', 'footL')]) + .2; bn = J_ & ex & (np.abs(np.abs(zz - li) - .135) < .060) & (y < tw - .35); z = np.where(bn, 1, z); sh = np.where(bn, .52 + (sh - .5) * .4, sh)
        sg = np.where(J_, np.sin((x * 60 + y * 60)) * .02, 0); h = h + ourlet(bd) + sg + bn * .5 + mk * .5; return sh, z, h
    return g.fini(1024, dessin, .05, reduit=512)

# ================================================================ chaussures plates : semelle au contour du pied, bride large ou deux brides tressées et une fleur
def semelles(bs, marge=.07, n=30):
    R = {}; prof = ((.02, 0, .0), (.93, 0, .0), (1, 0, -.05), (1.0, 1, .07), (.96, 1, .0), (.02, 1, .0))
    for b in bs:
        V = BODY[b][:13380]; f0 = V[:, 1].min(); g0 = GY[b]; out = []
        for sg in (1, -1):
            p = V[(V[:, 1] < f0 + .35) & (V[:, 0] * sg > 0)]; c = (p.max(0) + p.min(0)) / 2; a = np.arange(n) / n * 2 * np.pi; d = np.stack([np.sin(a), np.cos(a)], 1); q = p[:, [0, 2]] - c[[0, 2]]; sup = (q @ d.T).max(0); pts = np.array([min(sup[k] / max(d[i] @ d[k], 1e-3) for k in range(n) if d[i] @ d[k] > .25) for i in range(n)]); xz = d * (pts + marge)[:, None]
            for s_, bas, dy in prof: out.append(np.stack([c[0] + xz[:, 0] * s_, np.full(n, (g0 if bas else f0 - .015) + dy), c[2] + xz[:, 1] * s_], 1))
        R[b] = np.concatenate(out)
    f = gridF(n, len(prof)); F = np.concatenate([f, f + n * len(prof)]); m = R[bs[0]][F]; fn_ = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); ct = np.array([np.sign(x) * J0[bs[0]][BI['footL']][0] for x in m.mean(1)[:, 0]]); bord_ = (F // n % len(prof) >= 2).all(1) & (F // n % len(prof) <= 3).all(1)
    if (fn_[:, 0] * (m.mean(1)[:, 0] - ct))[bord_].sum() < 0: F = F[:, ::-1]
    W = np.zeros((len(R[bs[0]]), len(BONES))); P = R[bs[0]]; z0, z1 = P[:, 2].min(), P[:, 2].max()
    for sg, s in ((1, 'L'), (-1, 'R')): h = P[:, 0] * sg > 0; k = ss(z0 + (z1 - z0) * .60, z0 + (z1 - z0) * .74, P[:, 2]); W[h, BI['foot' + s]] = (1 - k)[h]; W[h, BI['toe' + s]] = k[h]
    return R, F, W, np.tile(np.repeat([2, 2, 2, 2, 2], n * 2), 2), np.tile(np.repeat([0, 0, 1, 2, 2], n * 2), 2) + np.repeat([0, 3], n * 10), z0, z1
def chaussure(nom, brides, ep, fleur):
    R, F, W, z, ch, z0, z1 = semelles(FT_); g = Vet(nom, FT_); g.add(R, F, W, z, ch); L = z1 - z0; V1 = BODY['F1']; pied = lambda W: W[:, [BI[x + s] for s in 'LR' for x in ('foot', 'toe')]].sum(1); f0 = V1[:13380, 1].min(); xf = J0['F1'][BI['footL']][0]
    for q0, q1, pn in brides:
        fn = lambda P, W: np.minimum(np.minimum(P[:, 2] - (z0 + L * q0 + pn * (P[:, 1] - f0)), z0 + L * q1 + pn * (P[:, 1] - f0) - P[:, 2]), np.minimum(P[:, 1] - f0 - .03, (pied(W) - .5) * 2)); A, Fb = cut(BQ, fn, 1, 'F1'); P = {b: fit(A @ LIS[b], Fb, [tree(BODY[b], BODYTRI)], ep, 10, .4, .3) for b in FT_}; g.add(P, Fb, A @ WB, 1, (P['F1'][Fb].mean(1)[:, 0] > 0).astype(int))
    if fleur:
        RF = {b: [] for b in FT_}; Ff = []; nu, nv = 8, 5
        for b in FT_:
            t = tree(BODY[b], BODYTRI); zf = BODY[b][:13380][BODY[b][:13380, 1] < BODY[b][:13380, 1].min() + .35][:, 2]; zc = zf.min() + np.ptp(zf) * fleur
            for sg in (1, -1):
                h = t.ray_cast(Vector((sg * J0[b][BI['footL']][0] * 1.06, -5.5, zc)), Vector((0, -1, 0)), 4); c, nn = np.array(h[0]), np.array(h[1]); x = np.cross([0, 0, 1.], nn); x /= np.linalg.norm(x); y = np.cross(nn, x)
                for p_ in range(8):
                    a = p_ / 6 * 2 * math.pi; dd = x * math.cos(a) + y * math.sin(a); d2 = np.cross(nn, dd); o = c + nn * .10 + (dd * .15 if p_ < 6 else nn * .05); l, w_, e_ = (.17, .085, .045) if p_ < 6 else (.075, .075, .07)
                    for j in range(nv + 1):
                        for i in range(nu): u_, v_ = i / nu * 2 * math.pi, j / nv * math.pi; RF[b].append(o + dd * math.cos(v_) * l + (d2 * math.cos(u_) * w_ + nn * math.sin(u_) * e_) * math.sin(v_) + nn * (.05 * math.cos(v_) if p_ < 6 else 0))
            RF[b] = np.array(RF[b])
        for q in range(16):
            o = q * nu * (nv + 1)
            for j in range(nv):
                for i in range(nu): i2 = (i + 1) % nu; Ff += [(o + j * nu + i, o + (j + 1) * nu + i, o + (j + 1) * nu + i2), (o + j * nu + i, o + (j + 1) * nu + i2, o + j * nu + i2)]
        Ff = np.array(Ff); P = RF['F1']; n_ = np.cross(P[Ff[:, 1]] - P[Ff[:, 0]], P[Ff[:, 2]] - P[Ff[:, 0]]); c_ = np.repeat(P.reshape(16, -1, 3).mean(1), nu * nv * 2, 0)
        if (n_ * (P[Ff].mean(1) - c_)).sum() < 0: Ff = Ff[:, ::-1]
        Wf = np.zeros((len(P), len(BONES))); Wf[P[:, 0] > 0, BI['footL']] = .6; Wf[P[:, 0] > 0, BI['toeL']] = .4; Wf[P[:, 0] <= 0, BI['footR']] = .6; Wf[P[:, 0] <= 0, BI['toeR']] = .4; g.add(RF, Ff, Wf, 3, np.repeat(np.arange(16), nu * nv * 2))
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y, zz = np.abs(P[..., 0]) - xf, P[..., 1], P[..., 2]; b = (k > 0) & (k <= len(brides))
        if fleur: an = np.arctan2(x, y - f0 - .1); t = np.sin(an * 26 + np.sign(np.sin(zz * 62)) * 1.4) * np.abs(np.sin(zz * 62)); sh = np.where(b, sh * (.80 + .30 * np.abs(t)), sh); h = h + b * np.abs(t) * 1.2; sh = np.where(k > len(brides), sh * (.92 + .10 * np.sin(np.arctan2(x, zz) * 40)), sh)
        else: r_ = b & (np.abs(y - f0 - .62 + (zz - z0 - L * .7) * .5) < .025) & (x > .05); sh = np.where(r_, sh * .35, sh); h = h + ourlet(bd) * b * .6
        return sh, z, h
    return g.fini(256, dessin, .02)

JF = {'robe_polo': robe_polo, 'camo': camo, 'claquettes': lambda: chaussure('S_claquettes', [(.50, .80, -.12)], .065, 0), 'tresse': lambda: chaussure('S_tresse', [(.52, .62, -.10), (.68, .765, .06)], .055, .67)}
if os.environ.get('PIECE'):     # une tâche par processus
    k = os.environ['PIECE']; q = JF[k](); pickle.dump((q.name, q.src, q.idx, q.uv, q.W, q.bd, q.raw), open(f'{CACHE}/f_{k}.pkl', 'wb')); print(k, 'cousu', len(q.src), len(q.idx)); sys.exit()
A_FAIRE = [k for k in JF if not os.path.exists(f'{CACHE}/f_{k}.pkl') or k in os.environ.get('REFAIS', '').split(',')]
for r in [subprocess.Popen([sys.executable] + sys.argv, env={**os.environ, 'PIECE': k, 'SANS': 'filles_visages'}) for k in A_FAIRE]: assert r.wait() == 0
for k in JF:
    n, src, idx, uv, W, bd, raw = pickle.load(open(f'{CACHE}/f_{k}.pkl', 'rb')); q = Part.__new__(Part); q.name, q.src, q.idx, q.uv, q.W, q.bd, q.raw, q.emo, q.posf, q.delv = n, src, idx, uv, W, bd, raw, None, None, np.zeros(NV, bool); q.pos = lambda b, q=q: (q.raw[0][b][q.src], vnormals(q.raw[0][b], q.raw[1])[q.src]); add(q)
    e = H['parts'][n] = {'n': len(src), 'uv': put(np.round(np.clip(uv, 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(idx.astype(np.uint16))}; peaux(e, W); [pose(e, b, *q.pos(b)) for b in FT_]

# ================================================================ peau visible sous ces tenues : mêmes triangles que le lot commun, et une bande de ventre pour le haut court
anyv = np.zeros(len(btr), bool)
for m in masks.values(): anyv |= m
for n in ('robe_polo', 'camo'):
    d = body_hidden('F_' + n); m = ~d[btr].any(1); hid = torso & (V0[:, 1] > (-1.0 if n == 'robe_polo' else -9)); m &= ~hid[btr].any(1); H['masks'][f'F_{n}_sandales'] = put(np.packbits(m[anyv], bitorder='little'))
    for s_ in ('baskets', 'cuir'): H['masks'][f'F_{n}_{s_}'] = put(np.packbits((m & ~PARTS['S_' + s_].delv[btr].any(1))[anyv], bitorder='little'))
V = BODY['F1']; c = V[btr]; sel = (c[..., 1].max(1) < 3.75) & (c[..., 1].min(1) > 1.85) & (arm(WB)[btr] < .3).all(1) & (leg(WB)[btr] < .7).all(1); k_, iv = np.unique(np.stack([btr[sel].reshape(-1), btu[sel].reshape(-1)], 1), axis=0, return_inverse=True); vs = k_[:, 0]
e = H['parts']['F_ventre'] = {'n': len(vs), 'uv': put(np.round(np.clip(UV[k_[:, 1]], 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(iv.reshape(-1).astype(np.uint16))}; peaux(e, WB[vs]); [pose(e, b, BODY[b][vs], vnormals(BODY[b], BODYTRI)[vs]) for b in FT_]; print('ventre', len(vs), sel.sum())
