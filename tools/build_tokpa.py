"""Tokpa-tokpa (fourgon haut des lignes de Cotonou, apprentis accrochés derrière) et tricycle keke, ajoutés au paquet vehicules.
Usage : python3 tools/build_tokpa.py <sortie>, puis tools/fusion.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SORTIE = sys.argv[1]; os.makedirs(SORTIE, exist_ok=True); sys.argv = [sys.argv[0], SORTIE]
import build_vehicles as V
from build_vehicles import *
ry_ = ry; pi = math.pi
def deux(g, P, F, d, **k):                            # surface mince : dehors et dedans
    P = [np.array(p, float) for p in P]; g.add(P, F, **k); g.add([p - np.array(d) for p in P], [f[::-1] for f in F], **k)
def decor(g, S, B, W_):
    zr, zf = S['z']; H = S['gh']['h']; wt = S['gh']['wt']; W = S['W']
    # rehausse de toit : bourrelet blanc et marquise peinte au-dessus du pare-brise
    g.box((0, 2.16, 1.72), (1.40, .24, .16), .05, 2, col='#e9e6dc', rough=.4); g.text('TOKPA - TOKPA', .16, .012, bold=.004, at=(0, 2.16, 1.806), col='#b3121a', rough=.4)
    # arrière : deux portes, vitres décorées, charnières, plaque, marchepied, échelle
    z = zr - .018
    for s in (1, -1):
        g.box((s * .40, 1.60, z), (.60, .56, .02), .05, 2, col='#101416', rough=.25); g.box((s * .40, 1.60, z - .012), (.53, .49, .015), .04, 2, col='#dfe9ee', rough=.18, metal=.1)
        for q, (rx_, ry__, c) in enumerate(((.23, .15, '#1793b8'), (.17, .10, '#f0f3f2'), (.13, .075, '#d8348c'), (.06, .05, '#123a7a'))): g.add([(s * .40 + rx_ * math.cos(t), 1.62 + ry__ * math.sin(t) * (1 + .35 * math.cos(2 * t)), z - .021 - q * .003) for t in np.linspace(0, 2 * pi, 17)[:-1]], [tuple(range(16))[::-1]], col=c, rough=.3)
        for x in np.linspace(-.18, .18, 5): g.box((s * .40 + x, 1.40, z - .02), (.045, .06, .008), .01, col='#d8348c' if s > 0 else '#1793b8')
        g.box((s * .02, 1.32, z - .004), (.012, 1.62, .02), 0, col='#0a0a0b'); [g.box((s * .77, y, z - .012), (.07, .10, .03), .01, col='#c9ccca', rough=.4, metal=.6) for y in (.80, 1.32, 1.98)]
    g.box((.10, 1.18, z - .03), (.05, .16, .04), .012, col='#1a1b1c'); g.box((0, .46, zr - .20), (1.62, .05, .30), .015, col='#2b2d30', rough=.7, metal=.4); [g.box((s * .55, .46, zr - .05), (.06, .06, .2), 0, col='#1a1b1c') for s in (1, -1)]
    for s in (1, -1): g.tube([(s * .77, .66, z + .03), (s * .77, .74, z - .07), (s * .76, 1.95, z - .07), (s * .75, 2.05, z + .05)], .016, 6, col='#c9ccca', rough=.3, metal=.8)       # poignées des apprentis
    # peinture de flanc : rubans et lettres
    for s in (1, -1): g.text('COTONOU  -  CALAVI', .15, .03, bold=.004, m=ry_(s * pi / 2), at=(s * (W + .008), .93, -1.0), col='#c8261e', rough=.4)
    # galerie, ballots, bâche, régime de feuilles, pneu
    h = H + .10; z0, z1 = zr + .25, 1.3
    for x in (.66, -.66): g.tube([(x, h, z0), (x, h, z1)], .018, 6, col='#1b1c1d'); g.tube([(x, h + .16, z0), (x, h + .16, z1)], .014, 6, col='#1b1c1d'); [g.cyl((x, h - .1, q), (x, h + .16, q), .013, n=5, col='#1b1c1d') for q in np.linspace(z0, z1, 6)]
    for q in np.linspace(z0, z1, 7): g.tube([(-.66, h, q), (.66, h, q)], .013, 5, col='#1b1c1d')
    r = np.random.default_rng(8)
    for i, c in enumerate(['#d9d2be', '#2d5a86', '#8a5a2a', '#d9d2be', '#3f6b45', '#b98a2e', '#7a2f24', '#27384f', '#d9d2be']): d = r.uniform(.34, .62, 3); g.join(Geo().box((0, d[1] / 2, 0), (d[0] * 1.25, d[1] * .8, d[2] * 1.15), .09, 2, col=c, rough=.95), ry_(r.uniform(-.4, .4)), (r.uniform(-.28, .28), h + .02, z0 + .3 + i * .36))
    g.join(Geo().lathe([(-.09, .20), (-.09, .30), (0, .34), (.09, .30), (.09, .20)], 20, 'y', col='#17181a', rough=.95), None, (.2, h + .52, -.6)); g.join(Geo().box((0, 0, 0), (1.0, .10, 1.1), .05, 2, col='#1f6a9a', rough=.7), rx(.06), (-.05, h + .46, -1.7))
SPEC.clear()
SPEC['tokpa'] = dict(z=(-2.72, 2.42), W=.93, wheel=.33, ww=.20, axles=[1.52, -1.55], sill=.30, belt=[(-2.72, 1.14), (1.4, 1.14), (2.42, .98)], crown=.02, nose=.09, round=.22, gh=dict(z=(2.22, 1.62, -2.62, -2.70), h=2.32, wt=.78, crown=.03), pillars=[.70, -.36, -1.42, -2.3], door=(.74, 1.80), seams=[1.80, .74, -.40], handles=[.88, .62], seats=[1.10, .1, -.8, -1.7], rim='acier', band='#e9e6dc', rearglass=False, extra=decor,
    front=dict(lamp='rect', ly=.76, size=(.26, .17), lx=.74, ang=.06, grille=(.86, .16), bars=4), rear=dict(size=(.13, .34), y=.84, x=.90), bump='noir', bumper=.42, ply=.16)
def keke():       # tricycle jaune et noir
    g = Geo(); PT = dict(col='#ffffff', rough=.35, tint=1); N = dict(col='#16171a', rough=.6); K = dict(col='#6b6e72', rough=.4, metal=.7)
    g.box((0, .34, -.25), (1.10, .08, 1.95), .03, **N); g.box((0, .62, -1.12), (1.22, .62, .55), .10, 2, **PT)
    for s in (1, -1): g.box((s * .59, .62, -.62), (.07, .52, .95), .03, 2, **PT); g.box((s * .60, .36, .15), (.06, .12, .75), .03, **PT)
    # tablier avant bombé, pare-brise, phare, garde-boue
    n = 10; P = []
    for i in range(n + 1): a = -1.15 + 2.3 * i / n; x, z = .60 * math.sin(a) / math.sin(1.15), .62 + .36 * (math.cos(a) - math.cos(1.15)) / (1 - math.cos(1.15)); P += [(x, .34, z), (x * .97, 1.02, z - .06), (x * .93, 1.62, z - .26)]
    F = [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1) for i in range(n)]; deux(g, P, F, (0, 0, .015), **PT); g.tube([P[3 * i + 1] for i in range(n + 1)], .02, 5, **N); g.tube([P[3 * i + 2] for i in range(n + 1)], .022, 5, **N); [g.tube([P[i], P[i + 1]], .022, 5, **N) for i in (1, 3 * n + 1)]
    gl = Geo(); F2 = [(3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2) for i in range(n)]; gl.add(P, F2, col='#0c1418', rough=.06, metal=.2)
    g.join(Geo().lathe([(0, .10), (.03, .08), (.04, .001)], 16, 'z', col='#fff6de', rough=.12, em=1), None, (0, .78, .985)); g.lathe([(.95, .12), (.99, .12)], 16, 'z', **K) if False else None; [g.box((s * .40, .80, .80), (.10, .07, .05), .02, col='#ff9a2a', rough=.2) for s in (1, -1)]
    g.join(Geo().lathe([(-.09, .02), (-.09, .30), (.09, .30), (.09, .02)], 16, 'x', **PT), None, (0, .42, 1.02)); g.cyl((0, .25, .98), (0, 1.0, .62), .035, n=8, **K); g.tube([(-.32, 1.02, .52), (0, 1.05, .60), (.32, 1.02, .52)], .02, 6, **N)
    # capote noire
    C = [(-.62, 1.52), (-.56, 1.68), (-.3, 1.76), (.3, 1.76), (.56, 1.68), (.62, 1.52)]; Z = [(.72, 0), (.1, .03), (-.6, .02), (-1.3, -.06)]; V_ = [(x, y + d, z) for z, d in Z for x, y in C]; F = [(6 * j + i, 6 * j + i + 1, 6 * j + i + 7, 6 * j + i + 6) for j in range(3) for i in range(5)]; deux(g, V_, F, (0, .02, 0), col='#1d1e21', rough=.9)
    g.box((0, 1.22, -1.36), (1.18, .60, .03), .02, col='#1d1e21', rough=.9); g.box((0, 1.30, -1.38), (.62, .24, .02), .02, col='#9fb4be', rough=.2); [g.box((s * .60, 1.18, -1.02), (.03, .70, .70), .01, col='#1d1e21', rough=.9) for s in (1, -1)]; [g.cyl((s * .60, .50, .02), (s * .60, 1.55, .02), .018, n=6, **N) for s in (1, -1)]
    # banquettes, feux, plaque
    g.box((0, .66, -.72), (1.06, .14, .46), .05, 2, col='#5a1f1a', rough=.7); g.box((0, .98, -.98), (1.06, .50, .10), .05, 2, col='#5a1f1a', rough=.7); g.box((0, .64, .12), (.48, .13, .36), .05, 2, col='#1d1e21', rough=.7)
    [g.box((s * .50, .62, -1.41), (.12, .20, .04), .02, col='#a90f12', rough=.18, em=2) for s in (1, -1)]; g.box((0, .50, -1.41), (.42, .11, .02), 0, col='#e2b32c', rough=.5); g.text('ESPOIR', .15, .01, bold=.004, m=ry_(pi), at=(0, .74, -1.41), col='#16171a', rough=.5)
    pk.mesh('keke', g, ao=22, dist=.9, floor=.45); pk.mesh('keke_vitre', gl); pk.mesh('keke_roue', wheel(.25, .12, 'acier'))
    pk.h['keke']['meta'] = {'axles': [.98, -1.0], 'track': .52, 'trackF': .001, 'r': .25, 'hinge': None, 'len': [-1.42, 1.25], 'w': .62, 'h': 1.76, 'seat': [0, .74, .02], 'seat2': [.24, .76, -.78]}
car('tokpa', SPEC['tokpa']); keke(); pk.save(SORTIE + '/vehicules')
