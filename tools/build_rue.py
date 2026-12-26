"""Objets de rue que les voitures renversent (js/physique.js) : cône, caisse, carton, poubelle, chaise, bidon, table d'essence, pneu, et les morceaux : planche, tôle, bouteille.
Modelés dans Blender, unités en mètres, posés sur y = 0. Usage : python3 tools/build_rue.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbt import *
pi = math.pi; rnd = np.random.default_rng(5); BOIS = ['#b98a56', '#a97b49', '#c49a66', '#9c7040']
def cone():
    g = Geo(); O = dict(col='#f0541a', rough=.5); B = dict(col='#f2efe8', rough=.35)
    g.box((0, .02, 0), (.36, .04, .36), .012, col='#1c1d20', rough=.8)
    for a, b, k in ((.04, .20, O), (.20, .31, B), (.31, .42, O), (.42, .50, B), (.50, .68, O)):
        r = lambda y: .135 - (y - .04) * .158; g.cyl((0, a, 0), (0, b, 0), r(a), r(b), 16, True, **k)
    return g
def caisse():
    g = Geo(); W, H, D = .62, .42, .44
    for s in (1, -1):
        for i in range(3):
            y = .07 + i * .135; g.box((0, y, s * D / 2), (W, .115, .018), .004, col=BOIS[(i + s) % 4], rough=.85); g.box((s * W / 2, y, 0), (.018, .115, D), .004, col=BOIS[(i + 2) % 4], rough=.85)
        for t in (1, -1): g.box((s * (W / 2 - .025), H / 2, t * (D / 2 - .025)), (.035, H, .035), .004, col='#8a6236', rough=.9)
    for i in range(4): g.box((0, .012, -D / 2 + .06 + i * .107), (W - .02, .016, .095), .003, col=BOIS[i], rough=.88)
    for i in range(26): x, z = rnd.uniform(-.24, .24), rnd.uniform(-.15, .15); q = .33 + rnd.uniform(0, .10); g.lathe([(-.045, .001), (-.032, .032), (0, .046), (.032, .032), (.045, .001)], 9, 'y', at=(x, q, z), col=['#f08a18', '#e9a21c', '#d9701a', '#8aa02a'][i % 4], rough=.45)
    return g
def carton():
    g = Geo(); C = dict(col='#b88a56', rough=.92); g.box((0, .19, 0), (.52, .38, .38), .006, **C)
    g.box((0, .383, 0), (.05, .004, .384), 0, col='#d8c49a', rough=.35); g.box((0, .33, .1925), (.05, .10, .003), 0, col='#d8c49a', rough=.35)
    for s in (1, -1): g.box((0, .386, s * .097), (.518, .005, .186), .001, col='#c4965f', rough=.92)
    g.text('BÉNIN', .10, .002, at=(-.02, .14, .1905), col='#5a2f1a', rough=.8); g.text('FRAGILE', .06, .002, at=(0, .07, .1905), col='#a02a1a', rough=.8); return g
def poubelle():
    g = Geo(); V = dict(col='#ffffff', tint=1, rough=.55)
    for y0, y1, w0, w1 in ((.08, .95, .80, 1.0),):
        P = [(sx * .28 * w, y, sz * .30 * w - .01) for y, w in ((y0, w0), (y1, w1)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g.add(P, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (3, 0, 1, 2)], **V)
    g.box((0, .955, 0), (.61, .05, .65), .015, **V); g.box((0, 1.0, .01), (.60, .05, .66), .02, **V); g.box((0, 1.04, .02), (.44, .03, .46), .012, **V); g.cyl((-.24, .98, -.36), (.24, .98, -.36), .018, None, 8, col='#1c1d20', rough=.6)
    for s in (1, -1): g.cyl((s * .24, .10, -.24), (s * .30, .10, -.24), .10, None, 14, col='#17181b', rough=.8); g.cyl((s * .30, .10, -.24), (s * .305, .10, -.24), .045, None, 10, col='#8d9094', rough=.4)
    for x in (-.14, 0, .14): g.box((x, .5, .283), (.03, .55, .02), .006, m=rx(-.065), **V)
    return g
def chaise():
    g = Geo(); K = dict(col='#ffffff', tint=1, rough=.4); n = 9
    for i in range(n): x = -.19 + i * .38 / (n - 1); g.box((x, .415 + .012 * abs(x) / .19, 0), (.034, .016, .40), .004, **K)
    g.box((0, .405, .20), (.43, .035, .03), .008, **K); g.box((0, .405, -.19), (.41, .035, .03), .008, **K)
    for s in (1, -1):
        g.box((s * .20, .405, 0), (.03, .035, .40), .008, **K); g.cyl((s * .235, 0, .225), (s * .20, .42, .185), .020, .017, 7, **K); g.cyl((s * .225, 0, -.25), (s * .195, .42, -.185), .020, .017, 7, **K); g.cyl((s * .195, .42, -.185), (s * .185, .82, -.285), .018, .014, 7, **K)
        g.cyl((s * .20, .42, .185), (s * .225, .64, .13), .016, None, 7, **K); g.box((s * .225, .645, -.03), (.05, .022, .36), .008, **K)
    for i in range(6): x = -.14 + i * .056; g.box((x, .63, -.243), (.030, .36, .012), .004, m=None, **K)
    g.box((0, .83, -.285), (.39, .06, .022), .01, **K); return g
def bidon():
    g = Geo(); J = dict(col='#ffffff', tint=1, rough=.38); g.box((0, .16, 0), (.17, .32, .25), .03, 3, **J)
    for y in (.09, .16, .23): g.box((0, y, 0), (.178, .012, .20), .005, **J)
    g.tube([(0, .315, -.08), (0, .365, -.06), (0, .37, .02), (0, .32, .04)], .014, 7, **J); g.cyl((0, .31, .085), (0, .365, .085), .027, None, 12, col='#1f4f9a', rough=.45); return g
def bouteille(g, x, y, z, c, h=.30, r=.045): g.lathe([(0, .001), (.004, r), (h * .55, r), (h * .72, r * .42), (h * .94, r * .36), (h * .95, .001)], 8, 'y', at=(x, y, z), col=c, rough=.08, metal=.15); g.cyl((x, y + h * .94, z), (x, y + h, z), r * .42, None, 8, col='#d8d2c4', rough=.6)
def kpayo():
    g = Geo()
    for i in range(6): g.box((0, .74, -.25 + i * .10), (1.25, .026, .094), .004, col=BOIS[i % 4], rough=.88)
    for s in (1, -1):
        for t in (1, -1): g.box((s * .55, .365, t * .22), (.05, .73, .05), .005, col='#7d5830', rough=.9)
        g.box((s * .55, .30, 0), (.03, .05, .44), .004, col='#8a6236', rough=.9); g.box((0, .68, s * .22), (1.1, .07, .022), .004, col='#8a6236', rough=.9)
    for i in range(9):
        for j in range(3): bouteille(g, -.52 + i * .13, .753, -.18 + j * .17, ['#d99a1c', '#c4500f', '#e0b02a'][(i * 2 + j) % 3], .29 + .03 * ((i + j) % 2))
    g.box((.0, 1.18, -.27), (.62, .26, .02), .004, col='#f2efe8', rough=.6); g.text('ESSENCE', .125, .003, at=(0, 1.215, -.259), col='#b3261e', rough=.6); g.text('650 F / LITRE', .062, .003, at=(0, 1.105, -.259), col='#17181b', rough=.6)
    for s in (1, -1): g.box((s * .27, .97, -.285), (.03, .46, .02), .003, col='#7d5830', rough=.9)
    return g
def pneu():
    g = Geo(); g.lathe([(-.09, .19), (-.10, .24), (-.095, .30), (-.075, .33), (.075, .33), (.095, .30), (.10, .24), (.09, .19), (-.09, .19)], 22, 'y', at=(0, .10, 0), col='#191a1c', rough=.92)
    for i in range(22): a = i / 22 * 2 * pi; g.box((.328 * math.cos(a), .10, .328 * math.sin(a)), (.016, .13, .05), 0, m=None, col='#232426', rough=.95)
    return g
def planche():
    g = Geo(); g.box((0, .012, 0), (.09, .018, .50), .003, col='#b98a56', rough=.88); g.add([(-.045, .003, .25), (.045, .003, .25), (.01, .003, .33), (-.045, .021, .25), (.045, .021, .25), (.01, .021, .33)], [(3, 4, 5), (0, 2, 1), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], col='#d2ab78', rough=.95); return g
def tole():
    g = Geo(); P = []; F = []; n = 7
    for i in range(n):
        for j in range(5): P.append(((i / (n - 1) - .5) * .42, .03 + .035 * math.sin(i * 1.9 + j) + .02 * math.cos(j * 2.3), (j / 4 - .5) * .30 * (1 - .25 * (i % 2))))
    for i in range(n - 1):
        for j in range(4): a = i * 5 + j; F += [(a, a + 1, a + 6, a + 5), (a + 5, a + 6, a + 1, a)]
    g.add(P, F, col='#ffffff', tint=1, rough=.35, metal=.4); return g
def verre_(): g = Geo(); bouteille(g, 0, 0, 0, '#d99a1c', .30); return g
if __name__ == '__main__':
    pk = Pack()
    for k, f, ao, d in (('ru_cone', cone, 0, 1), ('ru_caisse', caisse, 14, .5), ('ru_carton', carton, 0, 1), ('ru_poubelle', poubelle, 10, .6), ('ru_chaise', chaise, 10, .5), ('ru_bidon', bidon, 0, 1), ('ru_kpayo', kpayo, 14, .6), ('ru_pneu', pneu, 10, .3), ('ru_planche', planche, 0, 1), ('ru_tole', tole, 0, 1), ('ru_bouteille', verre_, 0, 1)):
        q = f(); pk.mesh(k, q, ao=ao, dist=d, floor=.5); print(k, q.tris())
    pk.save(sys.argv[1] + '/rue')
