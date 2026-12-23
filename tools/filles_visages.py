# Suite de build_filles.py : tresses collées de la vendeuse (tracé), peau du visage de chacune, crâne natté.
VIS = (.752, .383, .262)                                             # découpe du visage dans l'image MakeHuman (v vers le bas)
CRA = (.62, .16, .38, .74)                                           # découpe de la tête entière
IMP = np.asarray(Image.open(_d + '/../assets/peau_F.webp').convert('RGB')).astype(float) / 255
def bruit(S, s): n = gaussian_filter(rng.normal(size=(S, S) if np.isscalar(S) else S), s); return n / n.std()
def cible(n): return np.abs(T(n)).sum(1)

# ---- tracé des tresses collées : de la racine du front et des tempes vers l'arrière du crâne
RANGS = np.radians(np.linspace(-81, 81, 18)); PSI_AR = -14
def tete_(V): hd, c, top = scalp(V); return c + np.array([0, 0, .02]), tree(V, btr[np.isin(btr, hd).all(1)])
def devant(phi): a = abs(np.degrees(phi)); return np.interp(a, [0, 25, 45, 60, 72, 80], [52, 52, 50, 46, 39, 29])     # racine des cheveux, en degrés d'avant en arrière
def dirs(phi, psi): return np.array([math.sin(phi), math.cos(phi) * math.cos(psi), math.cos(phi) * math.sin(psi)])
def bas_(V):
    """Centre abaissé : les rangs du côté passent juste au-dessus de l'oreille."""
    c = tete_(V)[0] - [0, .34, 0]; m = (WB[btr][..., BI['head']].min(1) > .6) & ~np.isin(btr, OREIL).any(1); return c, tree(V, btr[m])
OREIL = np.where(np.abs(T('ears/l-ear-trans-vert-down')).sum(1) + np.abs(T('ears/r-ear-trans-vert-down')).sum(1) > .02)[0]
def rang(V, phi, n=26, h=.0):
    """Une tresse collée : points posés sur le crâne et normales."""
    c, t = bas_(V); R = []
    for k in range(n):
        u = k / (n - 1); f = math.radians(devant(phi) * (1 - u) + PSI_AR * u); ph = phi * (1 - .06 * u) + .035 * math.sin(u * 5 + phi * 9); d = dirs(ph, f); q = t.ray_cast(Vector(c + d * 3), Vector(-d), 3)
        R.append((np.array(q[0]) + np.array(q[1]) * h, np.array(q[1])) if q[0] is not None else (c + d, d))
    return np.array([r[0] for r in R]), np.array([r[1] for r in R])

def carte(V, x0, y0, tx, ty, Sx, Sy):
    """Position, normale et coordonnées d'origine de chaque point de peau d'une découpe de l'image."""
    uv = np.stack([(UV[btu][..., 0] - x0) / tx, 1 - ((1 - UV[btu][..., 1]) - y0) / ty], -1); m = ((uv > -.12) & (uv < 1.12)).all(-1).any(1) & (WB[btr][..., [BI['head'], BI['neck']]].sum(-1).mean(1) > .05); tr = btr[m]; u = uv[m]; N = vnormals(V, btr)
    S = max(Sx, Sy); k = np.array([Sx / S, Sy / S]); u = np.stack([u[..., 0] * k[0], 1 - (1 - u[..., 1]) * k[1]], -1); return raster(u.reshape(-1, 2), np.arange(len(tr) * 3).reshape(-1, 3), np.concatenate([V, N, WB[:, [BI['head']]], LEV[:, None]], 1)[tr], S)[:Sy, :Sx]
l_ = cible('mouth/mouth-lowerlip-volume-inflate') + cible('mouth/mouth-upperlip-volume-inflate'); LEV = np.clip(l_ / np.percentile(l_[l_ > 0], 70), 0, 1)
def dedans(x0, y0, tx, ty, Sx, Sy):
    """Points réellement couverts par la tête (le reste de l'image appartient aux bras et au cou)."""
    from PIL import ImageDraw
    uv = np.stack([(UV[btu][..., 0] - x0) / tx * Sx, ((1 - UV[btu][..., 1]) - y0) / ty * Sy], -1)[WB[btr][..., [BI['head'], BI['neck']]].sum(-1).min(1) > .05]; im = Image.new('L', (Sx, Sy)); d = ImageDraw.Draw(im); [d.polygon([tuple(p) for p in t], fill=255, outline=255) for t in uv if t.max() > 0 and t.min() < max(Sx, Sy)]; return np.asarray(im) > 0
def sourcils(P, V, S):
    """Sourcils fins dessinés poil à poil : arc doux, épais au départ, effilé vers la tempe."""
    e = joints(V)[BI['eyeL']]; x = (np.abs(P[..., 0]) - e[0]); y = P[..., 1] - e[1]; t = (x + .20) / .47; ax = np.interp(t, np.linspace(-.1, 1.1, 13), [.178, .188, .200, .213, .227, .241, .252, .257, .254, .240, .216, .186, .150]); ep = np.interp(t, [0, .12, .55, 1], [.036, .056, .048, .012])
    n = sens2(rng.normal(size=S), .7, 2.2); n /= n.std(); k = st(1.55, .35, np.abs(y - ax) / np.maximum(ep, .008)) * st(-.08, .22, t) * st(1.06, .80, t) * (P[..., 2] > .5); return np.clip(k * (.80 + n * .16) , 0, 1)
sens2 = lambda a, sx, sy: gaussian_filter(a, (sy, sx))
def base_(x0, y0, tx, ty, Sx, Sy):
    y, x = np.mgrid[0:Sy, 0:Sx]; u, v = x0 + (x + .5) / Sx * tx, y0 + (y + .5) / Sy * ty; return np.stack([map_coordinates(IMP[..., k], [v * 1024 - .5, u * 1024 - .5], order=3, mode='nearest') for k in range(3)], -1)
def cheveux(P, V):
    """0 : peau, 1 : cheveux. Raies nettes entre les tresses collées, puis cheveux pleins derrière."""
    c = bas_(V)[0]; q = P - c; r = np.linalg.norm(q, axis=-1); d = q / np.maximum(r, 1e-6)[..., None]; phi = np.arcsin(np.clip(d[..., 0], -1, 1)); psi = np.degrees(np.arctan2(d[..., 2], d[..., 1])); a = np.degrees(np.abs(phi))
    L = np.concatenate([rang(V, f, 60)[0] for f in RANGS]); D = cKDTree(L).query(P.reshape(-1, 3))[0].reshape(P.shape[:2]); fr = devant(phi); zone = st(fr + 3, fr - 3, psi) * st(84, 79, a) * st(c[1] - .40, c[1] - .24, P[..., 1])
    tr_ = st(.052, .032, D + bruit(P.shape[:2], 1.0) * .006); arr = st(PSI_AR + 6, PSI_AR - 4, psi) * st(c[1] - .40, c[1] - .24, P[..., 1] + bruit(P.shape[:2], 1.5) * .02); duvet = zone * .20 + st(fr + 9, fr, psi) * st(88, 80, a) * .08
    return np.clip(np.maximum.reduce([tr_ * zone, arr, duvet * (1 + bruit(P.shape[:2], 1.1) * .25)]), 0, 1)
def yeux_(b): p = PARTS['cils']; return cKDTree(p.posf(BODY[b])[np.unique(p.tris0)])
SOINS = {'F3': dict(levre=(1.07, .74, 1.0), joue=(1.04, .93, .90), ombre=.30), 'F4': dict(levre=(.92, .62, .88), joue=(1.05, .92, .88), ombre=.24)}
def peau_visage(b, x0, y0, tx, ty, Sx, Sy, nom, q=90, nm=True):
    V = BODY[b]; A = carte(V, x0, y0, tx, ty, Sx, Sy); P, N, wh, lv = A[..., :3], A[..., 3:6], A[..., 6], A[..., 7]; im = base_(x0, y0, tx, ty, Sx, Sy); g = (im @ [.3, .59, .11])[..., None]; o = SOINS[b]
    # peau : on garde les ombres fines de la photo d'origine, sans son bleu ni ses cheveux ras
    y, x = np.mgrid[0:Sy, 0:Sx]; u = x0 + (x + .5) / Sx * tx; doux = np.stack([gaussian_filter(im[..., k], .012 / tx * Sx) for k in range(3)], -1); gd = (doux @ [.3, .59, .11])[..., None]; c = tete_(V)[0]; d = P - c; psi = np.degrees(np.arctan2(d[..., 2], d[..., 1])); phi = np.arcsin(np.clip(d[..., 0] / np.maximum(np.linalg.norm(d, axis=-1), 1e-6), -1, 1)); a = np.degrees(np.abs(phi))
    crane = np.maximum(st(66, 58, psi) * st(86, 78, a), st(66, 40, psi) * st(75, 70, a)) * (wh > .4); crane = np.where(psi < 5, np.maximum(crane, st(-1.0, -.6, P[..., 1] - c[1])), crane); crane = gaussian_filter(crane, Sx * .008)[..., None]
    gl = np.clip(g, .22, .80); lf = gaussian_filter(gl, (.018 / ty * Sy, .018 / tx * Sx, 0)); garde = (st(.45, .8, P[..., 2]) * st(60, 50, psi))[..., None]; peau = .5 + ((gl - lf) * .85 + np.clip(lf - .5, -.09, .05) * .45) * garde; lis = np.array([1.02, 1.0, .965]); col = peau * lis * (1 - crane) + .5 * lis * crane; col = col * (1 + bruit((Sy, Sx), .6)[..., None] * .010 + bruit((Sy, Sx), 5)[..., None] * np.array([.012, .016, .018]))
    X, Y, Z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; f = Z > .4
    # lèvres teintées, bords fondus ; joues chaudes ; paupières et ras de cils
    L_ = (st(.50, .85, lv) * f)[..., None]; bas = V[LEVm]; ym = bas[:, 1].mean(); lig = (peau * .5 + .25); col = col * (1 - L_) + lig * np.array(o['levre']) * (1 - .30 * st(-.015, .03, Y - ym - .0)[..., None]) * L_; brill = bosse(Y - (ym - .13), .045) * st(.34, .1, X) * L_[..., 0]; col = col * (1 + brill[..., None] * .16)
    jo = V[cible('cheek/l-cheek-volume-inflate') > .06].mean(0); jb = np.exp(-((X - jo[0]) / .34) ** 2 - ((Y - jo[1]) / .28) ** 2) * f; col = col * (1 + (np.array(o['joue']) - 1) * jb[..., None])
    D, _ = yeux_(b).query(P.reshape(-1, 3)); D = D.reshape(P.shape[:2]); pa = (st(.17, .02, D) * o['ombre'] + st(.035, .012, D) * .45) * f; col = col * (1 - pa[..., None] * np.array([.75, .9, .95]))
    so = sourcils(P, V, P.shape[:2])[..., None] * .95; col = col * (1 - so) + np.array([.115, .095, .085]) * so
    if b == 'F4': ch = cheveux(P, V)[..., None]; col = col * (1 - ch) + np.array([.085, .078, .075]) * (1 + bruit((Sy, Sx), .7)[..., None] * .25) * ch
    else: ch = (crane * st(64, 52, psi)[..., None]); col = col * (1 - ch * .8) + np.array([.10, .09, .085]) * ch * .8   # nuque et tempes sous le bonnet
    if nom[0] == 'c': m_ = dedans(x0, y0, tx, ty, Sx, Sy)[..., None]; col = np.where(m_, col, im)
    Image.fromarray((np.clip(col, 0, 1) * 255).round().astype(np.uint8)).save(f'{OUT}/{nom}.webp', quality=q, method=6)
    if nm:
        pores = bruit((Sy, Sx), .8) - bruit((Sy, Sx), 1.9) * .6; h = gaussian_filter(g[..., 0], 1.0) * 1.2 * garde[..., 0] + pores * .012 + L_[..., 0] * np.sin(X * 95 + bruit((Sy, Sx), 6) * .6) * .02; gy_, gx_ = np.gradient(h); v = np.stack([-gx_ * 4, gy_ * 4, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).round().astype(np.uint8)).save(f'{OUT}/{nom}_n.webp', quality=72, method=6)
for b in FILLES: peau_visage(b, VIS[0], VIS[1], VIS[2], VIS[2], 512, 512, 'visage_' + b)
peau_visage('F4', *CRA, 388, 758, 'crane_F4', 86, False)
