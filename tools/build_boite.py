"""Tenues de boîte de nuit, coupées pour toutes les femmes du jeu (corps F1 à F4) : haut court et mini-jupe en maille ondulée, haut court et mini-jupe
à strass, robe courte lacée (les ouvertures sont doublées d'un tissu opaque).

Usage : python tools/build_boite.py <dossier makehuman-data/package> <sortie>     puis node tools/build_lod_filles.mjs <sortie> <meshoptimizer> boite
Écrit boite.json / boite.bin et les textures F_ondule, F_strass, F_robe_lacets. Reprend les outils de build_filles.py et filles_habits.py."""
import sys, os
_d2 = os.path.dirname(os.path.abspath(__file__)); _f = open(_d2 + '/build_filles.py').read(); _h = open(_d2 + '/filles_habits.py').read()
__file__ = _d2 + '/build_filles.py'
exec(compile(_f[:_f.index("for b in FILLES:\n    V = BODY[b]; J = J0[b]; C = canon")], 'build_filles.py', 'exec')); exec(compile(_h[:_h.index("# ================================================================ ensemble camouflage")], 'filles_habits.py', 'exec'))
PLAT = {b: [tree(LIS[b], BODYTRI)] for b in FT_}; cen = lambda c: np.full(len(c), .2); JF1 = J0['F1']
AXE = [((JF1[BI['farm' + s]] - JF1[BI['uarm' + s]]), JF1[BI['uarm' + s]]) for s in 'LR']
def jupe(g, yt, hem, na=112, nh=34, zone=2, haut=True):
    """Mini-jupe près du corps ; bords du haut et du bas repliés."""
    ys = np.linspace(yt, hem, nh); R = {}
    for b in FT_:
        r = anneaux(b, ys, na) + .080; r = np.concatenate([r[:1] - .05, r, r[-1:] - .045]); R[b] = grille(np.r_[yt - .03 if haut else yt + .02, ys, hem + .03], r, na)
    F = gridF(na, nh + 2); g.add(R, F, skirtW(R['F1'], 'F1', YW), zone, half(R['F1'], F))
def haut(g, col, dos, bas, manche=None, emm=None, off=.064):
    P, F, W = bodice('F1', col, dos, lambda x, z: np.where(np.abs(x) > 1.85, -6., bas), manche, 1, off, 34, PLAT, arm_c=emm); g.add(P, F, W, 1, sides(P['F1'], F, W, cen)); return P, F
def reperes(P): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return x, y, z, np.arctan2(x, z - .25), np.where(x > 0, *(((P - o) @ (d / np.linalg.norm(d))) for d, o in AXE))

# ================================================================ maille ondulée : côtes verticales au bord festonné, liseré sombre
def ondule():
    g = Vet('F_ondule', FT_); hem = -1.62; haut(g, lambda x: 5.02 + .95 * x, lambda x: 5.35 + .35 * x, 3.0, emm=1.22); jupe(g, 2.42, hem)
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y, zz, an, _ = reperes(P); u = an / 6.2832 * 40; f = np.abs((u + 80) % 1 - .5); fest = .285 + .075 * np.cos(y * 21); cote = ss(fest + .05, fest - .05, f); bord = (bd < .085) | ((k == 1) & ((y > 2.36) | (y < hem + .05)))
        gauf = np.cos(f / np.maximum(fest, .1) * 1.57) * (.75 + .25 * np.cos(y * 21)); sh = np.where(cote > .5, sh * (.90 + .16 * gauf), sh * .92); h = h + cote * 1.5 * gauf + bord * .6; z = np.where(bord | (cote < .5), 3, np.where(k == 1, 2, 1)); return sh, z, h
    return g.fini(1024, dessin, .035, reduit=768)

# ================================================================ haut court à manches longues et col montant, jupe couverte de strass
def pierre(u, v, w=.5, l=.5):
    """Pierre taillée dans la case (u, v) ∈ [-.5, .5] : contour, table claire et facettes."""
    d = np.maximum(np.abs(u) / w, np.abs(v) / l); m = d < 1; t = np.where(np.abs(u) / w > np.abs(v) / l, np.sign(u) * .18, -np.sign(v) * .24); lum = np.where(d < .52, 1.12, .84 + t * 1.2); return m, lum, np.where(m, np.minimum(1, (1 - d) * 2.1), 0)
def strass():
    g = Vet('F_strass', FT_); hem = -1.62; P, F = haut(g, lambda x: 5.75 + x * 0, lambda x: 5.72 + x * 0, 3.0, manche=1.88); jupe(g, 2.42, hem)
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y, zz, an, av = reperes(P); J_ = k == 1; br = (a > .5) & ~J_; r = np.floor((2.30 - y) / .37); v = (2.30 - y) / .37 - r - .5; n = np.where(r % 3 == 1, 40, 26); u = an / 6.2832 * n + (r % 2) * .5 + 80; u = u - np.floor(u) - .5
        m1, l1, h1 = pierre(u, v, .36, np.where(r % 3 == 1, .40, .33)); ok1 = J_ & (y < 2.26) & (y > hem + .12)
        # deux lignes de pierres qui soulignent le buste, un tour de poignet
        cy = 3.62 - .16 * np.cos(np.clip(np.abs(x) / 1.35, 0, 1) * 3.1416 * 2); t = (y - cy) / .24; ux = an / 6.2832 * 46 + 80; ux = ux - np.floor(ux) - .5; m2, l2, h2 = pierre(ux, t, .34, .40); ok2 = (k == 0) & ~br & (zz > .1)
        tp = np.arctan2(zz - AXE[0][1][2], y) ; bm = br & (av > 2.2) & (bd < .62) & (bd > .10); q = (bd - .36) / .26; q = np.where(np.abs(q) <= 1, q / 2, 9.); ub = P[..., 2] / .17 + 80; ub = ub - np.floor(ub) - .5; m3, l3, h3 = pierre(ub, q, .36, .38)
        m = (m1 & ok1) | (m2 & ok2) | (m3 & bm); lum = np.where(ok1, l1, np.where(ok2, l2, l3)); hh = np.where(ok1, h1, np.where(ok2, h2, h3)); eclat = .92 + .16 * np.sin(np.floor(an / 6.2832 * n) * 12.9 + r * 78.2)
        sh = np.where(m, .60 * lum * eclat + .06, sh); z = np.where(m, 3, np.where(J_, 2, 1)); h = h + np.where(m, hh * 3.2, 0) + ourlet(bd) * ~m; return sh, z, h
    return g.fini(1024, dessin, .03, reduit=768)

# ================================================================ robe courte lacée : bandes doublées sur les côtés et le long des manches, lacets croisés
def robe_lacets():
    g = Vet('F_robe_lacets', FT_); hem = -1.62; haut(g, lambda x: 5.30 + .70 * x, lambda x: 5.55 + .25 * x, YW - .32, manche=1.88); jupe(g, YW + .06, hem, zone=1, haut=False)
    def dessin(sh, z, h, P, a, k, bd, N, S):
        x, y, zz, an, av = reperes(P); br = (a > .5) & (k == 0); c = .74 + .26 * np.cos((y - 2.5) * .80); d = (np.abs(an) - c) * 1.35      # la bande suit la taille en sablier
        dm = (zz - (AXE[0][1][2] + .02)); s = np.where(br, dm, d); L = np.where(br, .20, .27); haut_ = np.where(br, (av > .55) & (bd > .30), (y < 3.95) & (y > hem + .42) & (a < .35)); dans = haut_ & (np.abs(s) < L) & np.where(br, N[..., 1] > -.2, True); t = np.where(br, av, y) / .40; w = s / L * .5 + .5
        f1 = np.abs(((t + w * .5 + 80) % 1) - .5); f2 = np.abs(((t - w * .5 + 80) % 1) - .5); lac = dans & ((f1 < .085) | (f2 < .085)); bor = haut_ & (np.abs(np.abs(s) - L) < .035) & np.where(br, N[..., 1] > -.2, True)
        oe = haut_ & (np.hypot(np.abs(s) - L - .045, (np.abs(((t + 80) % 1) - .5) - 0) * .40) < .036); dou = dans & ~lac; tr = np.sin((x + zz) * 70) * np.sin(y * 70) * .03
        z = np.where(dou, 3, 1); sh = np.where(dou, .66 + tr, np.where(lac | bor, .84, sh)); sh = np.where(oe, 1.0, sh); h = h + np.where(dou, -1.0, 0) + lac * 1.2 + bor * .9 + oe * 1.4 + ourlet(bd) * (k == 0); return sh, z, h
    return g.fini(1024, dessin, .035, reduit=768)

JF = {'ondule': ondule, 'strass': strass, 'robe_lacets': robe_lacets}
if os.environ.get('PIECE'): k = os.environ['PIECE']; q = JF[k](); pickle.dump((q.name, q.src, q.idx, q.uv, q.W, q.bd, q.raw), open(f'{CACHE}/f_{k}.pkl', 'wb')); print(k, 'cousu', len(q.src), len(q.idx)); sys.exit()
for r in [subprocess.Popen([sys.executable] + sys.argv, env={**os.environ, 'PIECE': k}) for k in JF if not os.path.exists(f'{CACHE}/f_{k}.pkl') or k in os.environ.get('REFAIS', '').split(',')]: assert r.wait() == 0
blob = bytearray(); H = {'parts': {}, 'masks': {}}; anyv = np.zeros(len(btr), bool)
for m in masks.values(): anyv |= m
for k in JF:
    n, src, idx, uv, W, bd, raw = pickle.load(open(f'{CACHE}/f_{k}.pkl', 'rb')); q = Part.__new__(Part); q.name, q.src, q.idx, q.uv, q.W, q.bd, q.raw, q.emo, q.posf, q.delv = n, src, idx, uv, W, bd, raw, None, None, np.zeros(NV, bool); q.pos = lambda b, q=q: (q.raw[0][b][q.src], vnormals(q.raw[0][b], q.raw[1])[q.src]); add(q)
    e = H['parts'][n] = {'n': len(src), 'uv': put(np.round(np.clip(uv, 0, 1) * 4096).astype(np.int16)), 'pos': {}, 'nrm': {}, 'idx': put(idx.astype(np.uint16))}; peaux(e, W); [pose(e, b, *q.pos(b)) for b in FT_]
    d = body_hidden(n); m = ~d[btr].any(1); m &= ~(torso & (V0[:, 1] > -.72))[btr].any(1); H['masks'][n + '_sandales'] = put(np.packbits(m[anyv], bitorder='little'))
    for s_ in ('baskets', 'cuir'): H['masks'][f'{n}_{s_}'] = put(np.packbits((m & ~PARTS['S_' + s_].delv[btr].any(1))[anyv], bitorder='little'))
open(OUT + '/boite.bin', 'wb').write(bytes(blob)); json.dump(H, open(OUT + '/boite.json', 'w'), separators=(',', ':')); print('octets', len(blob))
