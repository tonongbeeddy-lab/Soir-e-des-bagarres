"""Salon VIP de l'Egidio Club : murs de velours capitonné, bar éclairé, quatre salons, piste ronde, lustre ; et la porte gardée, posée dans la grande salle.
Mètres ; entrée en z = +5, bar au fond (-z). La lumière est cuite dans les couleurs, comme dans build_soiree.py. Le plan part avec le modèle : js/vip.js le lit.
Usage : python tools/build_vip.py <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_soiree import *
import gbt
VX, VZ0, VZ1, VH = 6., -6.5, 5., 3.6
VIO, ROUGE = (.55, .10, 1.), (1., .05, .10); VIO_N, ROU_N, OR_N = '#7a22ff', '#ff1f3c', '#ffb347'
velours = dict(col='#5e0d1c', rough=.92); velours2 = dict(col='#7a1428', rough=.9); laque = dict(col='#0c0a0e', rough=.12, metal=.35); dor = dict(col='#c99a3a', rough=.22, metal=.92)
def capiton(g, w, h, m, at, nx, ny):
    """Panneau matelassé : chaque losange est bombé, un clou doré à chaque coin."""
    q = Geo(); k = 4; V = []; X, Y = nx * k + 1, ny * k + 1
    for j in range(Y):
        for i in range(X): u, v = i / k, j / k; a, b = u + v, u - v; V.append((w * i / (X - 1), h * j / (Y - 1), .075 * (abs(math.sin(pi * a)) * abs(math.sin(pi * b))) ** .55))
    q.add(V, [(j * X + i, j * X + i + 1, (j + 1) * X + i + 1, (j + 1) * X + i) for j in range(Y - 1) for i in range(X - 1)], **velours)
    [q.box((w * i / nx, h * j / ny, .012), (.035, .035, .03), 0, **dor) for i in range(1, nx) for j in range(1, ny)]; g.join(q, m, at)
def pan(g, w, m, at):
    """Un mur : plinthe laquée, capiton, frise de miroir, corniche dorée et rubans de lumière."""
    q = Geo(); B(q, 0, w, 0, .30, -.05, .05, .01, 1, **laque); B(q, 0, w, .30, .335, -.02, .075, 0, **dor); B(q, 0, w, 2.62, 2.66, -.02, .09, 0, **dor); q4(q, (0, 2.66, 0), (w, 2.66, 0), (w, 3.22, 0), (0, 3.22, 0), col='#1a1420', rough=.05, metal=.8); B(q, 0, w, 3.22, 3.6, -.02, .16, .02, 1, **laque); B(q, 0, w, 3.19, 3.22, .04, .13, 0, **neo(VIO_N)); B(q, 0, w, .335, .355, .05, .07, 0, **neo(ROU_N))
    n = max(1, round(w / 1.7))
    for i in range(1, n): B(q, w * i / n - .05, w * i / n + .05, .335, 2.62, -.02, .10, .015, 1, **dor)
    g.join(q, m, at); s = w / n
    for i in range(n): o = np.asarray(m) @ np.array([s * i + .05, .355, 0]) + np.asarray(at); capiton(g, s - .10, 2.265, m, o, max(2, round(s / .42)), 5)
PL_, OB = [], []
def banquette(g, x, z, r, L=2.7):
    """Banquette de velours en U : assise, dossier boudiné, accoudoirs, pieds dorés, filet de lumière dessous."""
    q = Geo(); n = 3; B(q, -L / 2, L / 2, .10, .30, -.42, .40, .03, 1, **laque); B(q, -L / 2 + .02, L / 2 - .02, .075, .10, -.38, .37, 0, **neo(VIO_N))
    for i in range(n): a, b = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n; B(q, a + .01, b - .01, .28, .47, -.28, .42, .055, 3, **velours2); [B(q, a + (b - a) * t / 4 + .006, a + (b - a) * (t + 1) / 4 - .006, .42, .98, -.46, -.24, .05, 2, **velours) for t in range(4)]
    for s in (1, -1): B(q, s * L / 2 - .02, s * L / 2 + .16 * s, .10, .66, -.46, .40, .05, 2, **velours); B(q, s * L / 2 + .02 * s, s * L / 2 + .12 * s, .66, .68, -.40, .34, 0, **dor)
    for s, c in ((-.9, '#c99a3a'), (.95, '#141018')): p = Geo(); coussin(p, 0, 0, 0, .40, .40, .13, None, col=c, rough=.7); q.join(p, m=rx(-.3), at=(s, .66, -.16))
    g.join(q, m=ry(r), at=(x, 0, z))
    for i in range(n): d = -L / 2 + (i + .5) * L / n; v = ry(r) @ np.array([d, 0, .10]); PL_.append([round(float(x + v[0]), 2), .49, round(float(z + v[2]), 2), round(r, 2)])
def seau(g, x, y, z):   # seau à champagne et sa bouteille
    q = Geo(); q.lathe([(0, .01), (0, .085), (.17, .115), (.19, .125), (.185, .105), (.15, .10), (.15, .01)], 18, 'y', col='#d6dade', rough=.15, metal=.95); [q.box((R(-.06, .06), .16, R(-.06, .06)), (.035, .03, .035), .006, m=None, col='#e8f2f8', rough=.1) for i in range(9)]
    b = Geo(); b.cyl((0, 0, 0), (0, .19, 0), .043, n=12, col='#16301c', rough=.1); b.cyl((0, .19, 0), (0, .25, 0), .043, .017, n=12, caps=False, col='#16301c', rough=.1); b.cyl((0, .25, 0), (0, .33, 0), .019, .017, n=10, **dor); b.cyl((0, .06, 0), (0, .13, 0), .045, n=12, caps=False, col='#e9dcae', rough=.5); q.join(b, m=rz(.32), at=(.02, .06, 0)); g.join(q, at=(x, y, z))
def coupe(g, x, y, z): g.lathe([(0, .032), (.004, .030), (.006, .004), (.09, .004), (.10, .012), (.19, .026), (.20, .025)], 10, 'y', at=(x, y, z), col='#f0dca0', rough=.05, em=0)
def table_basse(g, x, z, k):
    q = Geo(); q.cyl((0, .40, 0), (0, .43, 0), .48, n=30, col='#141216', rough=.06, metal=.4); q.tube([(math.cos(a) * .48, .415, math.sin(a) * .48) for a in np.linspace(0, 2 * pi, 30, endpoint=False)], .017, 6, closed=True, **dor); q.lathe([(0, .30), (.02, .30), (.05, .05), (.33, .05), (.40, .20)], 20, 'y', **dor)
    seau(q, -.12, .43, -.05); [coupe(q, math.cos(a) * .30, .43, math.sin(a) * .30) for a in (.3 + k, 1.4 + k, 3.6 + k, 5.0 + k)]; q.cyl((.16, .43, .02), (.16, .47, .02), .035, n=10, col='#2a0d12', rough=.1); q.cyl((.16, .445, .02), (.16, .475, .02), .026, n=8, **neo('#ff9a3c')); g.join(q, at=(x, 0, z)); OB.append([x, z, .50, .50]); lampe(x, .75, z, (1., .55, .2), .30, .4)
def pouf(g, x, z): g.lathe([(.04, .24), (.06, .27), (.20, .29), (.34, .28), (.40, .23), (.42, .10), (.425, .01)], 22, 'y', at=(x, 0, z), **velours2); g.lathe([(0, .24), (.05, .24)], 22, 'y', at=(x, 0, z), **dor); OB.append([x, z, .27, .27])
def salon_vip():
    g = Geo()
    # sol : marbre noir, filets dorés
    for i in range(12):
        for j in range(12):
            x0, x1 = -VX + i * 1., -VX + (i + 1) * 1.; z0, z1 = VZ0 + j * 11.5 / 12, VZ0 + (j + 1) * 11.5 / 12
            for a, b in ((0, .5), (.5, 1)):
                for c, d in ((0, .5), (.5, 1)): q4(g, (x0 + a, 0, z0 + (z1 - z0) * c), (x0 + a, 0, z0 + (z1 - z0) * d), (x0 + b, 0, z0 + (z1 - z0) * d), (x0 + b, 0, z0 + (z1 - z0) * c), col='#1b171d' if (i + j) % 2 else '#231d26', rough=.13, metal=.12)
    for i in range(1, 12): B(g, -VX + i - .008, -VX + i + .008, 0, .003, VZ0, VZ1, 0, **dor)
    B(g, -.85, .85, .003, .012, 1.9, VZ1, .003, 1, col='#7a0f1f', rough=.98); [B(g, s * .85 - .035, s * .85 + .035, .003, .014, 1.9, VZ1, 0, **dor) for s in (1, -1)]
    # piste ronde : anneaux lumineux au sol
    PZ = -.2; g.cyl((0, .0, PZ), (0, .012, PZ), 1.72, n=48, col='#0e0b11', rough=.05, metal=.55)
    for r, c in ((1.72, OR_N), (1.28, VIO_N), (.84, ROU_N), (.40, VIO_N)): g.tube([(math.cos(a) * r, .012, PZ + math.sin(a) * r) for a in np.linspace(0, 2 * pi, 48, endpoint=False)], .020 if r > 1.5 else .014, 5, closed=True, **neo(c))
    # plafond : laque noire, trois couronnes et un ciel de petites lampes
    for i in range(10):
        for j in range(10): plaf(g, -VX + i * 1.2, -VX + (i + 1) * 1.2, VZ0 + j * 1.15, VZ0 + (j + 1) * 1.15, VH, col='#100c13', rough=.16, metal=.3)
    for r, w, c in ((2.5, .06, VIO_N), (3.6, .05, ROU_N)): g.tube([(math.cos(a) * r, VH - .05, PZ + math.sin(a) * r * 1.12) for a in np.linspace(0, 2 * pi, 56, endpoint=False)], w * .5, 6, closed=True, **neo(c))
    for i in range(16): a = i / 16 * 2 * pi; lampe(math.cos(a) * 2.6, VH - .3, PZ + math.sin(a) * 2.9, VIO if i % 2 else ROUGE, .62, .5)
    for i in range(34): a, r = i * 2.399, .95 + .82 * math.sqrt(i); x, z = math.cos(a) * r, PZ + math.sin(a) * r * 1.0; (abs(x) < VX - .4 and VZ0 + .4 < z < VZ1 - .4) and (g.cyl((x, VH, z), (x, VH - .02, z), .035, n=6, **neo('#ffe6b8')), SPOTS.append([round(x, 2), VH - .05, round(z, 2), .42]))
    q = Geo(); f = lustre(); q.join(f, m=np.eye(3) * .62); g.join(q, at=(0, VH, PZ)); lampe(0, VH - 1.0, PZ, CH, 2.4, 1.); SPOTS.append([0, VH - .95, PZ, 1.3])
    # murs
    pan(g, 12, np.eye(3), (-VX, 0, VZ0)); pan(g, 11.5, ry(pi / 2), (-VX, 0, VZ1)); pan(g, 11.5, ry(-pi / 2), (VX, 0, VZ0)); pan(g, 5., ry(pi), (VX, 0, VZ1)); pan(g, 5., ry(pi), (-1., 0, VZ1))
    for (a, b, d) in (((-VX + .12, 3.18, VZ0), (-VX + .12, 3.18, VZ1), (0, -1, 0)), ((VX - .12, 3.18, VZ0), (VX - .12, 3.18, VZ1), (0, -1, 0)), ((-VX, 3.18, VZ0 + .14), (VX, 3.18, VZ0 + .14), (0, -1, 0)), ((-VX, 3.18, VZ1 - .14), (VX, 3.18, VZ1 - .14), (0, -1, 0))): halo('p', a, b, d, 1.5, .75)
    for (a, b, d) in (((-VX + .10, .02, VZ0), (-VX + .10, .02, VZ1), (1, 0, 0)), ((VX - .10, .02, VZ0), (VX - .10, .02, VZ1), (-1, 0, 0))): halo('o2', a, b, d, .9, .55)
    for z in np.arange(VZ0 + .7, VZ1, 1.4): lampe(-VX + .5, 3.0, z, VIO, .75, .5); lampe(VX - .5, 3.0, z, VIO, .75, .5); lampe(-VX + .6, .5, z, ROUGE, .20, .4); lampe(VX - .6, .5, z, ROUGE, .20, .4)
    for x in np.arange(-VX + .8, VX, 1.5): lampe(x, 3.0, VZ1 - .5, VIO, .6, .5)
    # sortie : double porte et rideaux de velours
    B(g, -1.0, 1.0, 2.35, VH, VZ1 - .10, VZ1, 0, **laque); B(g, -.86, .86, 0, 2.3, VZ1 - .07, VZ1 - .02, .015, 1, col='#241018', rough=.18, metal=.2); B(g, -.012, .012, 0, 2.3, VZ1 - .085, VZ1 - .06, 0, **dor); [g.cyl((s * .10, .85, VZ1 - .13), (s * .10, 1.45, VZ1 - .13), .018, n=8, **dor) for s in (1, -1)]; [B(g, s * .93 - .07, s * .93 + .07, 0, 2.42, VZ1 - .14, VZ1, .02, 1, **dor) for s in (1, -1)]; B(g, -1., 1., 2.30, 2.42, VZ1 - .14, VZ1, .02, 1, **dor)
    for s in (1, -1): c = Geo(); rideau(c, -.32, .32, .02, 2.75, 0, 5, col='#6b0f20', rough=.95); g.join(c, m=ry(pi), at=(s * 1.30, 0, VZ1 - .20)); B(g, s * 1.30 - .34, s * 1.30 + .34, 1.0, 1.06, VZ1 - .30, VZ1 - .12, .01, 1, **dor)
    g.text('SORTIE', .15, .015, m=ry(pi), at=(0, 2.62, VZ1 - .12), **neo('#35e08a')); lampe(0, 2.9, VZ1 - .8, CH, .9)
    # bar du fond
    zc = -4.55; B(g, -2.3, 2.3, 0, 1.06, zc - .32, zc + .28, .02, 1, **laque); B(g, -2.42, 2.42, 1.06, 1.11, zc - .40, zc + .42, .015, 1, col='#1d1519', rough=.05, metal=.3)
    for i in range(9): B(g, -2.22 + i * .5, -1.78 + i * .5, .14, .96, zc + .28, zc + .31, .02, 2, **velours2)
    for y, c in ((1.04, OR_N), (.06, ROU_N)): B(g, -2.3, 2.3, y - .015, y + .01, zc + .29, zc + .325, 0, **neo(c))
    halo('o', (-2.3, 1.0, zc + .33), (2.3, 1.0, zc + .33), (0, -1, 0), .9, .55); halo('o2', (-2.4, .02, zc + .32), (2.4, .02, zc + .32), (0, 0, 1), 1.0, .7); OB.append([0, zc, 2.45, .42])
    B(g, -2.4, 2.4, .9, 3.05, VZ0 + .10, VZ0 + .14, 0, col='#241a2c', rough=.05, metal=.85); [B(g, s * 2.4 - .06, s * 2.4 + .06, 0, 3.12, VZ0 + .05, VZ0 + .42, .01, 1, **dor) for s in (1, -1)]; B(g, -2.4, 2.4, 3.05, 3.14, VZ0 + .05, VZ0 + .42, .01, 1, **dor); B(g, -2.4, 2.4, 0, .9, VZ0 + .05, VZ0 + .45, .01, 1, **laque)
    CO = ['#1f5a2c', '#8a4a16', '#d9e0dd', '#6b1518', '#2a3f8a', '#b57a1e', '#16301c']
    for j in range(4):
        y = .95 + j * .50; B(g, -2.34, 2.34, y - .025, y, VZ0 + .12, VZ0 + .40, 0, col='#2c2030', rough=.1); B(g, -2.34, 2.34, y - .035, y - .025, VZ0 + .37, VZ0 + .40, 0, **neo(OR_N if j % 2 else VIO_N))
        for i in range(24): bouteille(g, -2.2 + i * .192, y, VZ0 + .26, CO[(i * 3 + j * 5) % 7], .27 + .035 * ((i * 5 + j) % 4), .034 + .004 * (i * 7 % 3), ['#e8dcb0', '#f2f0e8', '#c9a640'][(i + j) % 3])
    for i in range(6): lampe(-2 + i * .8, 2.0, VZ0 + .8, (1., .62, .30), .7, .5); lampe(-2 + i * .8, 1.5, zc + .8, (1., .45, .16), .35, .4)
    for i in range(5):
        x = -1.9 + i * .95; g.cyl((x, 0, zc + .95), (x, .03, zc + .95), .20, n=18, **dor); g.cyl((x, .03, zc + .95), (x, .74, zc + .95), .024, n=8, **dor); g.lathe([(.74, .19), (.76, .205), (.83, .20), (.85, .15), (.855, .01)], 18, 'y', at=(x, 0, zc + .95), **velours2); i != 2 and OB.append([x, zc + .95, .16, .16])
    for x, k in ((-1.7, 0), (-.9, 1), (1.1, 2), (1.9, 3)): [coupe, seau][k == 3](g, x, 1.11, zc + .1); coupe(g, x + .12, 1.11, zc + .18)
    g.text('VIP', .62, .05, bold=.014, at=(0, 2.62, VZ0 + .47), **neo('#ff2f8a')); lampe(0, 2.7, VZ0 + 1.0, RS, 1.1)
    for s, t in ((1, 'EGIDIO'), (-1, 'CLUB')): g.text(t, .34, .03, bold=.006, at=(-s * 4.15, 2.05, VZ0 + .13), **neo(OR_N)); B(g, -s * 4.15 - .75, -s * 4.15 + .75, 1.72, 1.74, VZ0 + .12, VZ0 + .15, 0, **neo(OR_N)); lampe(-s * 4.15, 2.0, VZ0 + .8, (1., .6, .2), .8, .5)
    # salons
    k = 0
    for s in (1, -1):
        for z in (-2.35, 1.75):
            banquette(g, s * -5.42, z, s * pi / 2); table_basse(g, s * -4.25, z, k); [pouf(g, s * -3.55, z + dz) for dz in (-.95, .95)]; OB.append([s * -5.45, z, .47, 1.55]); k += 1; lampe(s * -4.2, 2.6, z, (1., .55, .45), 1.0, .8)
            g.cyl((s * -4.25, VH, z), (s * -4.25, 2.35, z), .006, n=4, **dor); a = Geo(); a.lathe([(0, .20), (.10, .17), (.22, .06), (.24, .015)], 20, 'y', **dor); a.lathe([(.015, .185), (.012, .01)], 20, 'y', **neo('#ffd9a0')); g.join(a, at=(s * -4.25, 2.13, z)); SPOTS.append([s * -4.25, 2.10, z, .7])
        p = Geo(); plante(p, 1.7); g.join(p, at=(s * 5.45, 0, -5.75)); OB.append([s * 5.45, -5.75, .3, .3]); p = Geo(); plante(p, 1.6); g.join(p, at=(s * 5.45, 0, 4.45)); OB.append([s * 5.45, 4.45, .3, .3])
        PL_.append([round(s * -1.9 / 2, 2), .86, zc + .95, round(pi, 2)])
    return g
def porte_vip():   # posée contre le mur d'entrée du club, face vers +z ici
    g = Geo(); B(g, -.95, .95, 0, 2.42, 0, .10, .02, 1, **dor); B(g, -.84, .84, 0, 2.31, .06, .13, .01, 1, **laque)
    for s in (1, -1):
        for y0, y1 in ((.18, 1.0), (1.18, 2.15)): c = Geo(); capiton(g, .62, y1 - y0, np.eye(3), (s * .42 - .31, y0, .125), 2, 3 if y1 < 2 else 4)
        g.cyl((s * .07, .85, .20), (s * .07, 1.45, .20), .018, n=8, **dor); [g.cyl((s * .07, y, .12), (s * .07, y, .20), .012, n=6, **dor) for y in (.9, 1.4)]
    B(g, -.012, .012, 0, 2.31, .125, .14, 0, **dor); B(g, -.95, .95, 2.44, 2.47, .02, .08, 0, **neo(ROU_N)); [B(g, s * .985 - .012, s * .985 + .012, 0, 2.47, .02, .08, 0, **neo(ROU_N)) for s in (1, -1)]
    B(g, -.62, .62, 2.55, 3.18, 0, .06, .03, 1, **laque); g.text('VIP', .44, .03, bold=.012, at=(0, 2.865, .07), **neo('#ffb01c')); B(g, -.6, .6, .001, .012, .1, 1.25, .003, 1, col='#7a0f1f', rough=.98)
    for s in (1, -1):      # potelets et cordon de velours
        for z in (.45, 1.25): g.cyl((s * .80, 0, z), (s * .80, .03, z), .14, n=18, **dor); g.cyl((s * .80, .03, z), (s * .80, .92, z), .022, n=10, **dor); g.lathe([(0, .03), (.03, .045), (.07, .03), (.09, .005)], 12, 'y', at=(s * .80, .92, z), **dor)
        g.tube([(s * .80, .88 - .20 * math.sin(t * pi), .45 + .80 * t) for t in np.linspace(0, 1, 9)], .020, 7, col='#8a1026', rough=.9)
    return g
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); LAMPES.clear(); SPOTS.clear(); HALOS.clear(); g0 = salon_vip(); pk = Pack(); _b = gbt.bake
    def bake(g, eclaire=0, **k):
        P, N, C, R_, I = _b(g, **k); m = R_[:, 3] != 9
        if eclaire: C[m] = np.clip(C[m] * lin(eclairage(P[m], N[m], .34) * 1.25), 0, 1)
        return P, N, C, R_, I
    gbt.bake = bake; print('brut', g0.tris(), 'lampes', len(LAMPES)); r2 = lambda l: [[round(float(v), 2) for v in b] for b in l]
    pk.mesh('vip_salle', g0, ao=16, dist=1.0, floor=.5, eclaire=1, ground=False, meta=dict(places=PL_, box=r2(OB), halos=HALOS, spots=r2(SPOTS))); pk.mesh('vip_porte', porte_vip(), ao=14, dist=.6, floor=.55, ground=False); pk.save(SORTIE + '/vip')
