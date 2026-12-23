# Découpage : un plan = décor, caméra fixe (le travelling est ajouté au montage), acteurs et mise en scène en fonction du temps.
from acteur import *
from math import asin, atan2; from levres import bouche
P = []
class Plan:
    def __init__(s, nom, a, b, decor, cam, cible, foc, distrib, jeu, **k):
        s.nom, s.a, s.b, s.decor, s.cam, s.cible, s.foc, s.distrib, s.jeu = nom, a, b, decor, cam, cible, foc * k.get('f', 1.28 if decor not in ('canopee', 'cieux') else 1.), distrib, jeu; s.zoom = k.get('zoom', (1.03, 1.10)); s.pan = k.get('pan', ((0, 0), (0, 0))); s.net = k.get('net'); s.ouv = k.get('ouv', 2.8); s.sol = k.get('sol', False); s.expo = k.get('expo', 0.); s.props = k.get('props'); s.devant = k.get('devant', ()); s.dep = k.get('dep'); s.fond = k.get('fond', nom); s.brume = k.get('brume', 1.); s.pas = k.get('pas', 2); P.append(s)
def plan(*a, **k): return Plan(*a, **k)
def M(t, ph=0., **k): m = dict(k); m['cligne'] = max(m.get('cligne', 0), cligne(t, ph)); return m
def parle(t, ph=0., **k): m = M(t, ph, **k); [m.__setitem__(a, m.get(a, 0) + v) for a, v in bouche(t).items()]; return m
Y = pi  # demi-tour
# --- 1. voyage
def j_cabine(A, G, t):
    s, a, f = A['sen'], A['ame'], A['fra']
    for h, x, ph, d in ((s, -.62, 0., .8), (f, 0., .3, 1.8), (a, .62, .6, 2.4)):
        k = pr(t, d, d + .3) * (1 - pr(t, d + 1.3, d + 1.8)); p = assis(h, t, -.325, (-.02 - .05 * k, .05 * sin(t + ph * 5), .10 * sin(t * .8 + ph * 9)), ph=ph)
        if h is a: b = .10 * sin(t * 14) * k; bras(p, 'l', mele((.22, -.30, -1), (.62, -.5, -.25), k), mele((-.02, -1, -.22), (.25 + b, -.35, 1), k), .3 - .2 * k)
        if h is f: bras(p, 'r', (.20, -.35, -1), mele((-.02, -1, -.22), (-.30, -.95, .30 + .1 * sin(t * 7)), k))
        h.pose(p, (x, -.02, 0), 0, M(t, ph, sourire=.35 + .5 * k, leve=.5 * k, ouvre=.12 * k), (.10 * sin(t * .9 + ph * 7), 0))
def j_reveil(A, G, t):
    for n, x, y, c, ph in (('sen', -.70, .45, .10, .0), ('fra', 0., -.05, 0., .4), ('ame', .72, .45, -.12, .7)):
        u = t - 12.5; k = pr(u, .3 + ph * .5, .9 + ph * .5); p = mainsenlair(debout(A[n], t, (-.10 * k, .06 * sin(t * 2 + ph * 9), .14 * sin(t * 1.3 + ph * 7)), ph=ph), t + ph, k * .95); A[n].pose(p, (x, y, 0), c, M(t, ph, inquiet=.4 * (1 - k), leve=.8 * k, sourire=.95 * k, ouvre=.42 * k + .1 * sin(t * 9 + ph) * k, dents=.25 * k), (.1 * sin(t * 2 + ph), 0))
def j_marche(A, G, t):
    u = t - 15.5
    for n, x, y, ph in (('ame', -.56, .6, .5), ('fra', .02, 0., 0.), ('sen', .60, .5, 2.2)): A[n].pose(marche(A[n], u * 2 * pi * .82 + ph, .26, (.02, 0, .38 * sin(u * 1.5 + ph))), (x + .02 * sin(u * 5), y, 0), 0, M(t, ph, inquiet=.8, leve=.2, triste=.35), (.30 * sin(u * 1.5 + ph + .4), 0))
GARDES = (('g1', 1.75, 0, .0), ('g2', 1.75, 2.1, .3), ('g3', 1.75, 4.2, .6))
def j_encercle(A, G, t):
    u = t - 18.
    for i, (n, x, y, c) in enumerate((('ame', -.42, .15, .5), ('fra', .10, -.22, 0.), ('sen', .55, .22, -.55))): k = pr(u, .35 + .15 * i, .85 + .15 * i); A[n].pose(mainsenlair(debout(A[n], t, (.0, 0, .5 * sin(u * 2.2 + i * 2) * (1 - .5 * k)), ph=i * .3), t + i, k), (x, y, 0), c, M(t, i * .3, grands=.9 * k, inquiet=1., leve=.5, ouvre=.35 * k, rond=.3 * k), (.3 * sin(u * 2.2 + i), 0))
    for i, (n, x0, y0, x, y) in enumerate((('g1', -3.2, -1.0, -1.42, -.62), ('g2', 3.4, -.6, 1.50, -.30), ('g3', .6, 4.2, .30, 1.65))):
        k = pr(u, 0, 1.1); px, py = x0 + (x - x0) * k, y0 + (y - y0) * k; c = math.atan2(-px, py) if False else math.atan2(0 - px, -(0 - py)); p = marche(A[n], k * 7 + i, .1) if k < 1 else debout(A[n], t, ph=i * .3, ec=.12); b = .05 * sin(u * 6 + i); bras(p, 'r', (.35, .35, -.9), (-.10, -1., .12), 1.2); bras(p, 'l', (.10, -.75, -.7), (-.75, -.75, .05), 1.2); A[n].pose(p, (px, py, 0), c, M(t, i * .4, fronce=1., serre=.4, plisse=.3)); d = Vector((-px, -py, 0)).normalized(); tenir(G['lances'][i], A[n].main('r') + d * (.45 + b), d + Vector((0, 0, .10)))
def j_conduits(A, G, t):
    u = t - 21.4
    for i, (n, x, y) in enumerate((('ame', -.50, .5), ('fra', .05, 0), ('sen', .58, .42))): p = marche(A[n], u * 5 + i, 0, (.1, 0, .3 * sin(u * 2 + i))); mainsenlair(p, t + i, 1.); A[n].pose(p, (x, y - u * .55 + .5, 0), 0, M(t, i * .3, inquiet=1., grands=.5, triste=.6, ouvre=.1), (.25 * sin(u * 2 + i), -.05))
    for i, (n, x, y) in enumerate((('g1', -1.05, 1.15), ('g2', 1.12, 1.05))): p = marche(A[n], u * 5 + i + 1, .1); bras(p, 'r', (.30, -.1, -1), (.05, -1, .25), 1.2); A[n].pose(p, (x, y - u * .55 + .5, 0), 0, M(t, i * .4, fronce=.9, serre=.3)); tenir(G['lances'][i], A[n].main('r') + Vector((0, 0, .15)), (.02, -.12, 1))
# --- 2. le chef
TR = (0, 4.72, 0)
def chef_assis(A, G, t, geste=0., pointe=0., mime=None, tete=(0, 0, 0), regard=(0, 0), buste=0., rire=0.):
    c = A['chef']; q = .03 * sin(t * 13) * rire; p = assis(c, t, .062, (tete[0] + q, tete[1], tete[2]), (buste + q, 0, 0), ec=.20); bras(p, 'r', (.42, -.35, -.85), (.16, -1, .10), 1.25); bras(p, 'l', mele(mele((.42, -.25, -.9), (.50, -.75, -.45), geste), (.12, -1., -.12), pointe), mele(mele((.10, -1, -.05), (.30 + .25 * sin(t * 4.2), -.8, .55 + .2 * sin(t * 5.3)), geste), (-.02, -1, -.05), pointe), .35 * (1 - pointe) + .2)
    if pointe > .5: doigts(p[2], 1.3, 'l'); [p[2].__setitem__(f'index_0{j}_l', Quaternion((1, 0, 0), 0.)) for j in (1, 2, 3)]
    c.pose(p, TR, 0, mime or M(t), regard); tenir(G['baton'], c.main('r') + Vector((0, 0, .0)), (-.10, -.06, 1))
def j_chef_observe(A, G, t): u = t - 23.6; chef_assis(A, G, t, tete=(.06, .05 * sin(u), .32 * sin(u * 1.5 - .6)), regard=(.35 * sin(u * 1.5), .05), mime=M(t, 0, fronce=1., plisse=.55, serre=.3, triste=.3))
def j_chef_chance(A, G, t): u = t - 26.8; k = pr(u, 1.5, 1.9); chef_assis(A, G, t, geste=1 - .5 * k, tete=(-.04, .08 * sin(u * 2), .10 * sin(u * 1.4)), mime=parle(t, 0, leve=.6, sourire=.55, plisse=.2 * k), rire=.6 * k)
def j_chef_fruits(A, G, t): u = t - 32; k = pr(t, 34.9, 35.3) * (1 - pr(t, 36.3, 36.6)); chef_assis(A, G, t, geste=1 - .3 * k, tete=(0, .05 * sin(u * 1.7), .16 * sin(u * 1.2)), mime=parle(t, 0, leve=.5 * k, fronce=.35 * (1 - k)))
def j_chef_menace(A, G, t): u = t - 36.4; chef_assis(A, G, t, pointe=pr(u, .1, .5), buste=.12, tete=(.06, .03 * sin(u * 3), .05 * sin(u * 2)), mime=parle(t, 0, fronce=1., plisse=.35, nez=.5))
def trois(A, t, f, ecart=.54, y=0., z=0., lac=(0, 0, 0)):
    for i, (n, x, dy) in enumerate((('ame', -1, .22), ('fra', 0, 0), ('sen', 1, .22))): p, m, r = f(i, n); A[n].pose(p, (x * ecart, y + dy, z), (-.10, 0, .10)[i] * -x + lac[i], m, r)
def j_trois_reac(A, G, t):
    u = t - 29.2
    def f(i, n): k = pr(u, .5 + .2 * i, .9 + .2 * i); return debout(A[n], t, (-.04 + .10 * sin(u * 5) * k, 0, .28 * (i - 1) * -sin(u * 1.4)), ph=i * .3), M(t, i * .33, inquiet=1 - .6 * k, leve=.3 + .5 * k, grands=.3, sourire=.65 * k, triste=.4 * (1 - k), ouvre=.10 * k), (.2 * sin(u * 1.8 + i), -.04)
    trois(A, t, f)
def j_fuite(A, G, t):
    u = t - 39.35; r = pr(u, 1.75, 2.0)
    for i, (n, x, y) in enumerate((('fra', .25, 0.), ('sen', .95, .12))): k = pr(u, 2.2, 2.6); A[n].pose(debout(A[n], t, (0, 0, (-.95 if i == 0 else -.85) * k), ph=i * .4), (x, y, 0), 2.75 + .1 * i, M(t, i * .4, grands=k, leve=k, ouvre=.35 * k, inquiet=.6), (-.3 * k, 0))
    a = A['ame']; v = max(0, u - 1.9)
    if v <= 0: a.pose(debout(a, t, (0, 0, .7 * sin(u * 4.5)), ph=.7), (-.45, .10, 0), 2.7, M(t, .2, grands=.7, inquiet=1), (.5 * sin(u * 4.5), 0))
    else: d = 3.5 * v + .4 * v * v; a.pose(course(a, v * 2 * pi * 1.75), (-.45 - d * .72, .10 + d * .70, .03 * abs(sin(v * 11))), 2.7 - pr(v, 0, .3) * .30 - .23, M(t, .2, grands=1, ouvre=.5, inquiet=1))
    g = A['g1']; k = pr(u, 2.3, 2.8); p = debout(g, t, (0, 0, .5 * k), ph=.2, ec=.10); bras(p, 'r', (.35, -.2, -.95), (.1, -1, .3), 1.2); g.pose(p, (2.05, 2.1, 0), .45, M(t, .5, fronce=1)); tenir(G['lances'][0], g.main('r') + Vector((0, 0, .1)), (0, -.04, 1))
def j_fuite2(A, G, t):
    """l'Américain court vers la caméra, deux gardes derrière lui"""
    u = t - 42.0; a = A['ame']; y = 2.0 - 3.4 * u; a.pose(course(a, u * 2 * pi * 1.75), (.10 * sin(u * 3), y, .03 * abs(sin(u * 11))), 0, M(t, .2, grands=1, ouvre=.75, inquiet=1, large=.4), (0, 0))
    for i, (n, x) in enumerate((('g2', -.95), ('g3', 1.0))): p = course(A[n], u * 2 * pi * 1.8 + 1.5 * i); bras(p, 'r', (.6, .2, .30), (.1, -.5, .9), 1.2); A[n].pose(p, (x, y + 2.3 + .4 * i - .25 * u, .03 * abs(sin(u * 11 + i))), 0, M(t, .3, fronce=1, ouvre=.5, dents=.4)); tenir(G['lances'][i], A[n].main('r'), (0, -1, .10))
def j_choc(A, G, t):
    u = t - 43.8; k = pr(u, .5, .8) * (1 - pr(u, 2.6, 3.2))
    for i, (n, x, c) in enumerate((('fra', -.27, .12), ('sen', .29, -.12))): q = .02 * sin(t * 31 + i) * k; p = debout(A[n], t, (.02 - .06 * k + q, q, (.10 if i else -.10)), (-.05 * k, 0, 0), ph=i * .4); bras(p, 'l' if i else 'r', mele((.2, 0, -1), (.30, -.6, -.75), k), mele((.09, -.16, -1), (-.55, -.45, .95), k), .5); A[n].pose(p, (x, .1 * i, 0), c, M(t, i * .4, cligne=.95 * pr(u, .75, .85) * (1 - pr(u, 1.3, 1.5)), grands=.9 * k, inquiet=1., leve=.5 * k, ouvre=.40 * k, dents=.55 * k, triste=.6 * (1 - k)), (.08 * sin(u * 3), 0))
def j_fourche(A, G, t):
    u = t - 48.5
    for i, (n, sg) in enumerate((('sen', -1), ('fra', 1))):
        A0 = 1.0; v = max(0, u - A0); d = 1.02 * v; p = debout(A[n], t, (0, 0, -sg * .6 * (1 - pr(u, .7, 1.0))), ph=i * .4) if v <= 0 else marche(A[n], v * 2 * pi * .78 + i * 1.3, .28, (0, 0, -sg * .7 * pr(u, 2.6, 3.0) * (1 - pr(u, 3.5, 3.9)))); yy = -1.0 + d; x = sg * (.36 + .62 * max(0, yy) ** .95 * .92); c = pi + sg * -1 * math.atan(.62) * pr(yy, -.6, .5) * -1; A[n].pose(p, (x, yy, haut_sol(x, yy) * .1), c, M(t, i * .4, inquiet=1., triste=.5))
# --- 3. les raisins
def j_cherche(A, G, t): u = t - 54.1; s = A['sen']; k = pr(u, 1.6, 1.95); s.pose(marche(s, u * 2 * pi * .80, .25, (-.02, 0, .55 * sin(u * 2.1) * (1 - k) + .35 * k)), (0, 0, 0), 0, M(t, 0, inquiet=.8 * (1 - k), leve=.4 + .6 * k, grands=k, ouvre=.35 * k, sourire=.5 * k), (.45 * sin(u * 2.1 + .5) * (1 - k) + .3 * k, 0))
def j_decouvre(A, G, t): u = t - 56.1; s = A['sen']; k = pr(u, .2, .8); p = debout(s, t, (-.05, 0, -.25), ph=.1); bras(p, 'r', mele((.2, 0, -1), (.10, -1., .12), k), mele((.09, -.16, -1), (.0, -1, .30), k), .25); s.pose(p, (-.12, .55, 0), 1.75, M(t, 0, sourire=1, leve=.8, ouvre=.3))
def j_panier(A, G, t):
    u = t - 58.0; s = A['sen']; p = accroupi(s, t, (.42 + .05 * sin(u * 3), 0, .05 * sin(u * 2)))
    for c, g, f in (('l', 1, 0.), ('r', -1, 1.7)): q = .10 * sin(u * 6 + f); bras(p, c, (.12, -.85, -.80), (-.18 + q, -.85, -.62 + q), .55)
    s.pose(p, (0, 0, 0), 0, M(t, 0, sourire=.9, leve=.4, ouvre=.12), (0, .25)); G['panier'].location = (0, -.62, .015); G['panier'].scale = (.35 + .75 * pr(u, .2, 2.4),) * 3
def accroupi(A, t, tete):
    p = debout(A, t, tete, (.50, 0, 0)); jambe(p[1], A, 'l', 1.75, 2.30, .22, .0); jambe(p[1], A, 'r', .55, 2.05, .10, .75); return p
def j_cueille(A, G, t):
    u = t - 61.3; s = A['sen']; c = (u * 1.9) % 1; k = sin(pi * c) ** .8; p = debout(s, t, (-.12 + .30 * (1 - k), 0, -.12), (0, 0, -.10 * k), ph=.1); bras(p, 'r', mele((.25, -.6, -.8), (.15, -1., .55), k), mele((-.35, -.9, .0), (-.02, -.75, .75), k), .3 + .5 * (1 - k)); bras(p, 'l', (.16, -.30, -1), (-.45, -1, -.02), .5)
    s.pose(p, (-.02, .50, 0), 1.60, M(t, 0, sourire=.9, leve=.4)); G['panier'].location = s.main('l', .05) + Vector((.04, .05, .02)); n = int(min(100, 100 * pr(u, 0, 2.4) + 1)); [setattr(o, 'hide_render', i >= n) for i, o in enumerate(G['grains'])]
def j_retour(A, G, t):
    u = t - 63.6; s = A['sen']; p = marche(s, u * 2 * pi * .85, 0, (.04, .05 * sin(u * 5), 0)); [bras(p, c, (.14, -.32, -1), (-.42, -1, .10), .5) for c in 'lr']; s.pose(p, (0, 0, 0), 0, M(t, 0, sourire=1, leve=.6, ouvre=.22, dents=.25), (0, 0)); G['panier'].location = (s.main('l', .05) + s.main('r', .05)) / 2 + Vector((0, -.02, .0))
def tient_panier(s, G, p, m, pos, cap, reg=(0, 0)): [bras(p, c, (.14, -.32, -1), (-.42, -1, .06), .5) for c in 'lr']; s.pose(p, pos, cap, m, reg); G['panier'].location = (s.main('l', .05) + s.main('r', .05)) / 2 + Vector((0, 0, .0))
def j_devant(A, G, t):
    u = t - 65.1; chef_assis(A, G, t, tete=(.10, 0, .05), mime=M(t, .4, plisse=.7, fronce=.6, sourire=.75 * pr(u, .8, 1.6)), regard=(0, .1)); s = A['sen']; tient_panier(s, G, debout(s, t, (-.05, 0, 0), ph=.1), M(t), (-.46, 2.55, 0), pi - .15)
def j_sourire(A, G, t): u = t - 66.9; chef_assis(A, G, t, tete=(.10, .10 * pr(u, 0, .8), -.12), mime=M(t, .9, plisse=.75, fronce=.7, sourire=1.0 * pr(u, 0, .7), leve=.2), regard=(.12, .04))
def j_abonne(A, G, t):
    u = t - 68.1; s = A['sen']; k = pr(u, 1.0, 1.4) * (1 - pr(u, 2.7, 3.0)); q = pr(u, 3.0, 3.4); p = debout(s, t, (-.03, .06 * sin(u * 2.4), -.08 * sin(u * 1.3)), ph=.1); bras(p, 'l', mele((.2, 0, -1), (.28, -.55, -.85), k), mele((.09, -.16, -1), (-.10, -.75, .85 + .06 * sin(u * 9)), k), 1.35 * k + .3 * (1 - k)); [p[2].__setitem__(f'thumb_0{j}_l', Quaternion((1, 0, 0), -.25 * k)) for j in (1, 2, 3)]
    bras(p, 'r', mele((.2, 0, -1), (.32, -.60, -.75), q), mele((.09, -.16, -1), (.12, -.95, .35 + .08 * sin(u * 8)), q), .5); s.pose(p, (0, 0, 0), .06, parle(t, .1, sourire=.6, leve=.45 + .3 * sin(u * 2)), (0, 0)); chef_assis(A, G, t, mime=M(t, .4, fronce=.8))
def j_annonce(A, G, t):
    u = t - 73.9; chef_assis(A, G, t, geste=pr(u, .8, 1.3), tete=(.1, 0, .05 * sin(u * 2)), mime=M(t, .4, leve=.5, ouvre=.2 + .2 * sin(u * 11) * (u > .9)), regard=(0, .1)); s = A['sen']; k = pr(u, .4, .8); tient_panier(s, G, debout(s, t, (-.06, 0, 0), ph=.1), M(t, 0, grands=k, leve=k, ouvre=.3 * k), (-.25, 2.3, 0), pi - .06)
    for i, (n, x, y, c) in enumerate((('g1', -1.75, 3.2, .5), ('g2', 1.75, 3.2, -.5))): p = debout(A[n], t, (0, 0, 0), ph=.3 * i, ec=.1); bras(p, 'r', (.35, -.2, -.95), (.1, -1, .3), 1.2); A[n].pose(p, (x, y, 0), c, M(t, .3 * i, fronce=.8)); tenir(G['lances'][i], A[n].main('r') + Vector((0, 0, .1)), (0, -.03, 1))
def j_chef_epreuve(A, G, t): u = t - 77.9; k = pr(u, 1.2, 1.7); chef_assis(A, G, t, geste=1 - k * .8, pointe=k * (1 - pr(u, 3.0, 3.4)), tete=(.02, .06 * sin(u * 2.2), .08 * sin(u * 1.6)), mime=parle(t, 0, fronce=.6, leve=.4 * sin(u * 2) ** 2, plisse=.25))
def j_sen_choc(A, G, t): u = t - 81.35; s = A['sen']; k = pr(u, .1, .4); q = .012 * sin(t * 37) * k; s.pose(debout(s, t, (-.05 * k + q, .05 * k, q), ph=.1), (0, 0, 0), .05, M(t, .15, grands=1.1 * k, inquiet=1., leve=.7, ouvre=.45 * k * (1 - pr(u, 1.6, 2.2)), rond=.35 * k, triste=.6 * pr(u, 1.6, 2.2)), (.06 * sin(u * 5), 0))
def j_chef_manger(A, G, t): u = t - 84.45; chef_assis(A, G, t, pointe=1, buste=.16, tete=(.05, 0, .04 * sin(u * 4)), mime=parle(t, 0, fronce=1.1, plisse=.3, nez=.7, dents=.15))
def j_regarde(A, G, t): u = t - 86.8; s = A['sen']; k = pr(u, .3, .8) * (1 - pr(u, 1.9, 2.3)); tient_panier(s, G, debout(s, t, (-.02 + .50 * k, 0, 0), ph=.1), M(t, .5, inquiet=1.1, triste=.8, leve=.3, serre=.2), (0, 0, 0), .05, (0, .35 * k))
def j_chef_fixe(A, G, t): u = t - 89.2; chef_assis(A, G, t, buste=.05, tete=(.10, 0, .02), mime=M(t, .7, fronce=1.1, plisse=.4, triste=.5, serre=.2))
def j_pas_choix(A, G, t): u = t - 90.8; s = A['sen']; k = pr(u, .5, 1.1); s.pose(debout(s, t, (.10 * k + .06, 0, .14 * sin(u * 2.6) * (1 - k * .5)), ph=.1), (0, 0, 0), .04, M(t, 0, cligne=pr(u, .7, .9) * (1 - pr(u, 1.4, 1.6)), inquiet=1.1, triste=.8, serre=.3, ouvre=.06), (0, .1))
def j_epreuve(A, G, t):
    """plan large de dos des gardes : l'épreuve reste suggérée, derrière un paravent de feuilles"""
    u = t - 92.4; s = A['sen']; q = .02 * sin(u * 9); s.pose(debout(s, t, (.05, q, .15 * sin(u * 2)), (.10, 0, 0), ph=.1), (0, .15, 0), 0, M(t, 0, dents=.9, cligne=1, fronce=.8, inquiet=.4))
    for i, (n, x, y, c) in enumerate((('g1', -1.0, -1.75, pi - .5), ('g2', 1.05, -1.65, pi + .55))): p = debout(A[n], t, (0, 0, 0), ph=.3 * i, ec=.1); bras(p, 'r', (.35, -.2, -.95), (.1, -1, .3), 1.2); A[n].pose(p, (x, y, 0), c, M(t)); tenir(G['lances'][i], A[n].main('r') + Vector((0, 0, .1)), (0, .03, 1))
def effort(A, t, f=1., ph=0., oeil=1., tete=(0, 0, 0)):
    s = A['sen']; q = .010 * sin(t * 41) * f + .008 * sin(t * 29); b = max(0, sin(t * 2.1 + ph)) ** 3; p = debout(s, t, (-.06 + q + tete[0] - .10 * b, q * 2 + tete[1], tete[2] + q), (.05, 0, 0), ph=.1); [bras(p, c, (.24, .05, -1), (.05, -.42 - .05 * b, -.9), 1.4) for c in 'lr']; s.pose(p, (0, 0, .004 * sin(t * 33) * f), .03, M(t, 0, cligne=oeil, fronce=.6 + .4 * b, inquiet=.8, dents=(.75 + .35 * b) * f, large=.3 * b, nez=.5 * b, plisse=.4))
def j_effort1(A, G, t): effort(A, t, .8, 0)
def j_effort2(A, G, t): effort(A, t, .9, 1.4, tete=(-.12, .10, .14))
def j_effort3(A, G, t): effort(A, t, 1.1, .7, tete=(.06, -.10, -.10))
def j_effort4(A, G, t): effort(A, t, 1.2, 2.2, tete=(-.05, .05, .05))
def j_garde_grimace(A, G, t): g = A['g2']; q = .01 * sin(t * 30); p = debout(g, t, (.05 + q, .10, .05), ph=.2, ec=.1); bras(p, 'r', (.35, -.2, -.95), (.1, -1, .3), 1.2); g.pose(p, (0, 0, 0), 0, M(t, .3, inquiet=1.1, leve=.5, dents=.8, plisse=.5), (0, .1)); tenir(G['lances'][0], g.main('r') + Vector((0, 0, .1)), (0, -.02, 1))
def j_chef_compte(A, G, t): u = t - 100.6; chef_assis(A, G, t, buste=.10, tete=(.04, 0, 0), mime=M(t, .2, leve=1., grands=.6, ouvre=.32, rond=.55))
def j_dernier(A, G, t): G['panier'].location = (0, 0, .015); [setattr(o, 'hide_render', i > 0) for i, o in enumerate(G['grains'])]
def j_reste(A, G, t): effort(A, t, .9, .4, tete=(-.03, 0, 0))
def j_ouvre(A, G, t):
    u = t - 111.6; s = A['sen']; o = 1 - pr(u, 1.35, 1.5); k = pr(u, 2.3, 2.8); q = .008 * sin(t * 37) * o; s.pose(debout(s, t, (-.03 + q, 0, .75 * k), (0, 0, .15 * k), ph=.1), (0, 0, 0), .03, M(t, 0, cligne=o, dents=.8 * o, fronce=.7 * o, inquiet=.6 * o, grands=1.1 * (1 - o), leve=.9 * (1 - o), rond=.3 * (1 - o), sourire=.6 * pr(u, 2.9, 3.4)), (.45 * k, 0))
def j_rire(A, G, t):
    u = t - 114.9; s = A['sen']; h = sin(t * 17); k = pr(u, 0, .25); p = debout(s, t, (-.22 + .06 * h + .3 * sin(u * 1.9) ** 2, .10 * sin(u * 3), .25), (.16 + .035 * h + .18 * sin(u * 1.9) ** 2, .05 * sin(u * 3), .1), ph=.1); bras(p, 'r', (.22, -.25, -.95), (-.75, -.70, .05), .5); bras(p, 'l', mele((.3, -.3, -.8), (.45, -.85, -.2), k), mele((.2, -1, 0), (.25, -.9, .25 + .1 * h), k), .3); s.pose(p, (0, 0, .008 * h), .05, M(t, 0, cligne=.75, sourire=1.15, ouvre=.62 + .22 * h, dents=.35, leve=.7, plisse=.7))
def j_promesse(A, G, t): u = t - 117.9; chef_assis(A, G, t, buste=.05 + .12 * pr(u, .8, 2), tete=(.12, 0, .10 * sin(u * 3.4) * (1 - pr(u, .9, 1.4))), mime=M(t, .7, fronce=1.2, plisse=.5, triste=.7, serre=.3))
# --- 4. le ciel
def j_nuages(A, G, t): u = t - 121; s = A['sen']; k = pr(u, .9, 2.4); s.pose(debout(s, t, (-.10, 0, .65 * sin(u * 1.35)), (0, 0, .12 * sin(u * 1.35)), ph=.1), (0, 0, 0), .02, M(t, .2, grands=.7, leve=.8, inquiet=.7, ouvre=.25, rond=.3), (.35 * sin(u * 1.35 + .5), -.10))
def j_celeste(A, G, t):
    u = t - 125; s = A['sen']; s.pose(debout(s, t, (-.42 * pr(u, .3, 1.2), 0, 0), (-.08, 0, 0), ph=.1), (-1.0, 0, 0), pi - .1, M(t)); c = A['ciel']; p = debout(c, t * .5, (.32, 0, .04 * sin(u)), (.06, 0, 0)); [bras(p, k, (.45, -.35, -.7), (.35, -.95, .12), .1) for k in 'lr']; c.pose(p, (1.55, 15, -1.2), 0, M(t), ech=7.4)
def j_question(A, G, t): u = t - 129.2; s = A['sen']; s.pose(debout(s, t, (-.34, .03 * sin(u * 2), .05 * sin(u * 1.3)), ph=.1), (0, 0, 0), .03, M(t, .3, grands=.5, inquiet=1.2, triste=.7, serre=.3 + .3 * (sin(u * 3) > .6)), (.04 * sin(u * 2), -.18))
def j_baisse(A, G, t): u = t - 133.6; s = A['sen']; k = pr(u, .4, 1.1) * (1 - pr(u, 2.5, 2.85)); p = debout(s, t, (.42 * k, 0, .05 * k), (.05 * k, 0, 0), ph=.1); bras(p, 'r', mele((.2, 0, -1), (.85, -.10, .28), k), mele((.09, -.16, -1), (-.50, .38, .75), k), .5); s.pose(p, (0, 0, 0), .02, M(t, .2, inquiet=1.1, triste=.5 * (1 - k), sourire=.35 * k), (0, .3 * k))
def j_repond(A, G, t):
    u = t - 136.5; s = A['sen']; h = .02 * sin(t * 16) * pr(u, 1.2, 1.8); p = debout(s, t, (-.05 + h, .06 * sin(u * 2.3), .06 * sin(u * 1.7)), ph=.1); q = pr(u, .3, .7); [bras(p, c, mele((.2, 0, -1), (.30, -.45, -.85), q), mele((.09, -.16, -1), (.42 + .08 * sin(u * 5), -.95, .38 + .08 * sin(u * 6.3)), q), .15) for c in 'lr']; s.pose(p, (0, 0, 0), .03, parle(t, .1, leve=.7, inquiet=.4, sourire=.35 + .4 * pr(u, 1.2, 1.8)), (0, 0))
def j_cocos(A, G, t):
    u = t - 139.5; f = A['fra']; v = .72; x = 1.35 - v * u; c, R_ = G['charrette']; [setattr(w, 'rotation_euler', (0, -v * u / .37, 0)) for w in R_]; p = marche(f, u * 2 * pi * .55, 0, (-.05, .05 * sin(u * 4), .62), .34, .13); [bras(p, k, (.10, -.55, -.85), (.0, -1, -.28), 1.3) for k in 'lr']; f.pose(p, (x + .62, 0, 0), -pi / 2, M(t, .1, inquiet=1, sourire=.75, dents=.45, ouvre=.12, leve=.5), (.3, 0))
    m = (f.main('r') + f.main('l')) / 2; hz = min(1.12, m.z - .02); r0 = (1.56 ** 2 + .745 ** 2) ** .5; th = asin(hz / r0) - atan2(.745, 1.56); c.location = (m.x - r0 * cos(th + atan2(.745, 1.56)), 0, 0); c.rotation_euler = (0, -th, 0)      # les mains tiennent le brancard
    if abs(u - 1.5) < .02: print('BRANCARD', tuple(round(q, 2) for q in m), round(th, 3), flush=True)
    for i, (n, xx, cc) in enumerate((('g1', -1.25, .10), ('g3', 1.0, -.1))): g = A[n]; p = debout(g, t, (.05, .06 * i, (.4 - .3 * u * .4) * (1 if i else -1) * .5), ph=.3 * i, ec=.1); bras(p, 'r', (.35, -.2, -.95), (.1, -1, .3), 1.2); g.pose(p, (xx, 1.75, 0), cc, M(t, .4 * i, leve=1, grands=.8, ouvre=.25)); tenir(G['lances'][i], g.main('r') + Vector((0, 0, .1)), (0, -.03, 1))
def rien(A, G, t): pass
T3 = ('ame', 'fra', 'sen')
#     nom          début  fin    décor      caméra                cible               focale acteurs
plan('ciel1', 0., 0.72, 'canopee', (-11, -36, 9), (0, 18, 15.5), 32, (), rien, zoom=(1.02, 1.08), dep='avion1', sol=False)
plan('cabine', 0.72, 5.0, 'cabine', (0, -3.5, 1.30), (0, 0, 1.08), 35, T3, j_cabine, zoom=(1.0, 1.10), pan=((0, 0), (0, .01)))
plan('ciel2', 5.0, 7.15, 'canopee', (26, -34, 24), (2, 20, 12), 36, (), rien, dep='avion2', fond='ciel2')
plan('moteur', 7.15, 9.1, 'canopee', (-13.5, -9, 23.5), (1.6, 9, 22.8), 40, (), rien, dep='avion3', fond='moteur')
plan('chute', 9.1, 11.6, 'canopee', (0, -26, 13), (0, 40, -4), 30, (), rien, dep='chute', zoom=(1.0, 2.2))
plan('indemnes', 12.45, 15.5, 'epave', (0, -3.9, 1.45), (0, .1, 1.42), 36, T3, j_reveil, net='fra', zoom=(1.0, 1.10))
plan('marche', 15.5, 18.0, 'sentier', (.1, -3.4, 1.45), (.02, 0, 1.36), 40, T3, j_marche, net='fra')
plan('encercles', 18.0, 21.4, 'sentier', (1.3, -5.0, 2.2), (.05, .1, 1.05), 33, T3 + ('g1', 'g2', 'g3'), j_encercle, sol=True, props='lances', zoom=(1.0, 1.07), fond='encercles')
plan('conduits', 21.4, 23.6, 'village', (.2, -4.1, 1.5), (.05, 0, 1.30), 36, T3 + ('g1', 'g2'), j_conduits, props='lances', net='fra')
plan('observe', 23.6, 26.75, 'village', (.25, .95, 1.42), (0, 4.6, 1.66), 40, ('chef',), j_chef_observe, props='baton', net='chef', zoom=(1.0, 1.22))
plan('chance', 26.75, 29.2, 'village', (.75, 2.35, 1.22), (.0, 4.6, 1.70), 48, ('chef',), j_chef_chance, props='baton', net='chef')
plan('reaction', 29.2, 31.9, 'village', (.0, -3.0, 1.52), (.0, 0, 1.44), 42, T3, j_trois_reac, net='fra')
plan('fruits', 31.9, 36.45, 'village', (-.75, 2.2, 1.26), (.0, 4.6, 1.66), 46, ('chef',), j_chef_fruits, props='baton', net='chef', zoom=(1.0, 1.14))
plan('menace', 36.45, 39.35, 'village', (.10, 2.65, 1.55), (.0, 4.6, 1.60), 56, ('chef',), j_chef_menace, props='baton', net='chef', zoom=(1.0, 1.16))
plan('fuite', 39.35, 42.0, 'village', (.35, -4.6, 1.75), (.05, 1.2, 1.12), 36, T3 + ('g1',), j_fuite, sol=True, props='lances', net='fra', zoom=(1.0, 1.05))
plan('fuite2', 42.0, 43.75, 'village', (.35, -5.6, .95), (0, 0, 1.12), 34, ('ame', 'g2', 'g3'), j_fuite2, sol=True, props='lances', zoom=(1.0, 1.05), pas=1)
plan('choc', 43.75, 48.5, 'village', (0, -2.5, 1.60), (0, 0, 1.50), 42, ('fra', 'sen'), j_choc, net='fra', zoom=(1.0, 1.14), fond='choc')
plan('fourche', 48.5, 54.05, 'fourche', (0, -4.6, 2.55), (0, 1.4, .85), 32, ('sen', 'fra'), j_fourche, sol=True, zoom=(1.0, 1.10))
plan('cherche', 54.05, 56.1, 'sentier', (.12, -2.2, 1.62), (.0, 0, 1.52), 46, ('sen',), j_cherche, net='sen', fond='cherche')
plan('decouvre', 56.1, 58.0, 'vigne', (-.35, -1.75, 1.55), (.22, .8, 1.42), 34, ('sen',), j_decouvre, net=1.0, zoom=(1.0, 1.14))
plan('panier', 58.0, 61.3, 'sentier', (.75, -2.35, .85), (.0, -.15, .60), 36, ('sen',), j_panier, sol=True, props='panier', net='sen', fond='panier')
plan('cueille', 61.3, 63.55, 'vigne', (.35, -2.0, 1.42), (.20, .6, 1.36), 36, ('sen',), j_cueille, props='panier', net='sen', pas=1)
plan('retour', 63.55, 65.1, 'sentier', (.1, -2.45, 1.35), (0, 0, 1.28), 42, ('sen',), j_retour, props='panier', net='sen', fond='retour')
plan('devant', 65.1, 66.9, 'village', (.28, .1, 1.88), (.0, 4.4, 1.40), 32, ('chef', 'sen'), j_devant, props='baton panier', net='chef')
plan('sourire', 66.9, 68.1, 'village', (.25, 3.0, 1.58), (0, 4.6, 1.64), 62, ('chef',), j_sourire, props='baton', net='chef')
plan('abonne', 68.1, 73.85, 'village', (.42, -2.0, 1.60), (.20, 0, 1.45), 40, ('sen', 'chef'), j_abonne, props='baton', net='sen', zoom=(1.0, 1.06))
plan('annonce', 73.85, 77.9, 'village', (1.35, -.75, 2.25), (0, 3.9, 1.15), 36, ('sen', 'chef', 'g1', 'g2'), j_annonce, sol=True, props='baton panier lances', net='chef')
plan('epreuve2', 77.9, 81.35, 'village', (.70, 2.45, 1.16), (.0, 4.6, 1.72), 50, ('chef',), j_chef_epreuve, props='baton', net='chef')
plan('senchoc', 81.35, 84.45, 'village', (.0, -1.45, 1.64), (.0, 0, 1.61), 50, ('sen',), j_sen_choc, net='sen', zoom=(1.0, 1.20), fond='gros_sen')
plan('manger', 84.45, 86.8, 'village', (-.12, 2.85, 1.56), (.0, 4.6, 1.58), 56, ('chef',), j_chef_manger, props='baton', net='chef', zoom=(1.0, 1.2))
plan('regarde', 86.8, 89.2, 'village', (.35, -1.75, 1.72), (.0, 0, 1.42), 42, ('sen',), j_regarde, props='panier', net='sen')
plan('fixe', 89.2, 90.75, 'village', (.0, 2.95, 1.60), (.0, 4.6, 1.62), 60, ('chef',), j_chef_fixe, props='baton', net='chef', zoom=(1.0, 1.15))
plan('paschoix', 90.75, 92.4, 'village', (-.18, -1.55, 1.64), (.0, 0, 1.58), 48, ('sen',), j_pas_choix, net='sen')
plan('epreuve', 92.4, 94.2, 'village', (.0, -5.1, 2.75), (0, .3, 1.05), 40, ('sen', 'g1', 'g2'), j_epreuve, sol=True, props='lances paravent', net='sen')
plan('effort1', 94.2, 96.1, 'village', (.0, -1.45, 1.64), (.0, 0, 1.61), 50, ('sen',), j_effort1, net='sen', fond='gros_sen')
plan('grimace', 96.1, 97.3, 'village', (-.2, -1.75, 1.60), (.0, 0, 1.62), 46, ('g2',), j_garde_grimace, props='lances', net='g2')
plan('effort2', 97.3, 100.55, 'village', (.38, -1.32, 1.56), (.0, 0, 1.62), 46, ('sen',), j_effort2, net='sen', zoom=(1.0, 1.14))
plan('compte', 100.55, 102.5, 'village', (.0, 3.05, 1.60), (.0, 4.6, 1.63), 58, ('chef',), j_chef_compte, props='baton', net='chef', zoom=(1.0, 1.18), fond='fixe')
plan('effort3', 102.5, 106.0, 'village', (-.42, -1.30, 1.60), (.0, 0, 1.62), 46, ('sen',), j_effort3, net='sen', zoom=(1.0, 1.18))
plan('dernier', 106.0, 108.85, 'village', (.10, -.62, .52), (.0, .01, .05), 42, (), j_dernier, sol=True, props='panier', net=.0, zoom=(1.0, 1.25), pas=99)
plan('reste', 108.85, 111.6, 'village', (.12, -1.85, 1.62), (.0, 0, 1.50), 44, ('sen',), j_reste, net='sen', zoom=(1.0, 1.10))
plan('ouvre', 111.6, 114.85, 'village', (.0, -1.30, 1.64), (.0, 0, 1.62), 48, ('sen',), j_ouvre, net='sen', zoom=(1.0, 1.08))
plan('rire', 114.85, 117.85, 'village', (.2, -2.6, 1.42), (.0, 0, 1.30), 42, ('sen',), j_rire, net='sen', zoom=(1.0, 1.08))
plan('promesse', 117.85, 120.35, 'village', (.0, 2.75, 1.36), (.0, 4.6, 1.64), 52, ('chef',), j_promesse, props='baton', net='chef', zoom=(1.0, 1.35))
plan('nuages', 120.9, 125.0, 'cieux', (.15, -2.7, 1.35), (.0, 0, 1.28), 42, ('sen',), j_nuages, net='sen', expo=.3, zoom=(1.14, 1.0))
plan('celeste', 125.0, 129.2, 'cieux', (-.75, -3.7, 1.0), (.30, 6, 3.25), 26, ('sen', 'ciel'), j_celeste, expo=.3, zoom=(1.10, 1.0), ouv=8)
plan('question', 129.2, 133.6, 'cieux', (.10, -1.55, 1.92), (.0, 0, 1.56), 44, ('sen',), j_question, net='sen', expo=.3, zoom=(1.0, 1.14))
plan('baisse', 133.6, 136.5, 'cieux', (.0, -2.1, 1.55), (.0, 0, 1.42), 44, ('sen',), j_baisse, net='sen', expo=.3)
plan('repond', 136.5, 139.45, 'cieux', (-.12, -1.75, 1.58), (.0, 0, 1.50), 44, ('sen',), j_repond, net='sen', expo=.3, zoom=(1.0, 1.08))
plan('cocos', 139.45, 143.25, 'village', (-.15, -5.0, 1.45), (.05, .4, 1.02), 40, ('fra', 'g1', 'g3'), j_cocos, sol=True, props='charrette lances', net='fra', zoom=(1.0, 1.05), pas=1)
