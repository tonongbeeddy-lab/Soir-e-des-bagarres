"""Véhicules originaux de « Gangster in Benin », modelés dans Blender. Repère : x gauche, y haut, z avant.
Usage : python tools/build_vehicles.py <sortie>"""
import sys, math, os
sys.path.insert(0, os.path.dirname(__file__))
from gbt import *
OUT = sys.argv[1]; pk = Pack()
DARK = '#101114'; RUB = '#17181a'; CHR = '#c9ccd0'
PAINT = dict(col='#ffffff', rough=.27, metal=.35, tint=1)

def lerpk(K, z):
    """Interpolation lisse (cubique monotone) entre points clés [(z, valeur)...]."""
    x = np.array([k[0] for k in K]); y = np.array([k[1] for k in K])
    if len(x) == 1: return y[0]
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    if z <= x[0]: return y[0]
    if z >= x[-1]: return y[-1]
    i = int(np.searchsorted(x, z) - 1); t = (z - x[i]) / h[i]
    return (2 * t**3 - 3 * t**2 + 1) * y[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i] + (-2 * t**3 + 3 * t**2) * y[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]

def wheel(r, w, style, moto=False):
    g = Geo(); hw = w / 2
    g.lathe([(-hw * .75, r * .68), (-hw, r * .80), (-hw * .96, r * .95), (-hw * .6, r), (hw * .6, r), (hw * .96, r * .95), (hw, r * .80), (hw * .75, r * .68)], 28, 'x', col=RUB, rough=.92)
    if moto:
        g.lathe([(-.02, r * .70), (-.02, r * .62), (.02, r * .62), (.02, r * .70)], 24, 'x', col=CHR, rough=.3, metal=1)
        for i in range(18): a = i / 18 * 6.283; g.cyl((.03 * (-1) ** i, math.cos(a) * .03, math.sin(a) * .03), (0, math.cos(a + .25) * r * .66, math.sin(a + .25) * r * .66), .0035, n=4, caps=False, col=CHR, rough=.35, metal=1)
        g.cyl((-.05, 0, 0), (.05, 0, 0), .05, n=12, col='#555', rough=.5, metal=.8) if False else g.cyl((-.05, 0, 0), (.05, 0, 0), .05, n=12, col='#55585c', rough=.5, metal=.8)
        return g
    RC = '#8e9094' if style == 'acier' else '#26282c' if style == 'noir' else '#b9bcc1'
    g.lathe([(-hw * .7, r * .68), (-hw * .5, r * .62), (hw * .35, r * .60), (hw * .85, r * .66), (hw * .8, r * .70)], 28, 'x', col=RC, rough=.32, metal=.9)
    g.lathe([(hw * .1, r * .60), (hw * .1, .001)], 20, 'x', col='#26282b', rough=.6, metal=.5)
    if style == 'plein':
        g.lathe([(hw * .84, r * .66), (hw * .98, r * .5), (hw * .9, r * .2), (hw * .96, .001)], 32, 'x', col='#d9dbde', rough=.16, metal=1); g.lathe([(hw * .97, r * .56), (hw * 1.02, r * .54), (hw * .97, r * .52)], 32, 'x', col='#1b1d20', rough=.4)
    elif style == 'acier':
        g.lathe([(hw * .55, r * .60), (hw * .3, r * .48), (hw * .62, r * .3), (hw * .7, r * .2), (hw * .7, .001)], 24, 'x', col=RC, rough=.45, metal=.7)
        for i in range(8): a = i / 8 * 6.283; g.cyl((hw * .42, math.cos(a) * r * .46, math.sin(a) * r * .46), (hw * .47, math.cos(a) * r * .46, math.sin(a) * r * .46), r * .05, n=6, col=DARK)
    else:
        n = 5 if style == 'cinq' else 10
        for i in range(n):
            a = i / n * 6.283; b = Geo(); b.box((hw * .55, r * .36, 0), (hw * .35, r * .54, r * (.17 if n == 5 else .07)), .012, col=RC, rough=.28, metal=.95); g.join(b, rx(a))
        g.cyl((hw * .3, 0, 0), (hw * .82, 0, 0), r * .15, n=14, col=RC, rough=.3, metal=.9)
    return g

def car(name, S):
    """Carrosserie par sections : largeur, ceinture, capot, habitacle, passages de roue, portière séparée."""
    zr, zf = S['z']; W = S['W']; R = S['wheel']; wz = S['axles']; arch = R + S.get('archgap', .055)
    zs = set(np.linspace(zr, zf, 34)) | {zr + .03, zr + .08, zf - .03, zf - .08}
    for a in wz: zs |= {a + arch * math.sin(t) for t in np.linspace(-math.pi / 2, math.pi / 2, 13)} | {a - arch - .002, a + arch + .002}
    gh = S['gh']; zs |= set(gh['z']) | set(S['pillars']) | {p + .05 for p in S['pillars']}
    bed = S.get('bed')
    if bed: zs |= set(bed)
    zs = sorted(zs); zz = [zs[0]]
    for z in zs[1:]:
        if z - zz[-1] > .012: zz.append(z)
    zs = zz
    def Wz(z):
        d = min(z - zr, zf - z); r = S.get('round', .32); k = 1 - max(0, 1 - d / r) ** 2.6 * S.get('nose', .16); return lerpk(S['Wk'], z) * k if 'Wk' in S else W * k
    def Bz(z):
        d = min(z - zr, zf - z); return lerpk(S['belt'], z) - max(0, 1 - d / .12) ** 2 * .05
    def Tz(z): return Bz(z) + S.get('crown', .035)
    def Sz(z):
        d = min(z - zr, zf - z); s = S['sill'] + max(0, 1 - d / .25) ** 2 * .05
        for a in wz:
            if abs(z - a) < arch: s = max(s, R + math.sqrt(max(0, arch**2 - (z - a) ** 2)))
        return s
    g = Geo(); door = Geo(); glass = Geo(); dglass = Geo()
    dz = S['door']; nr = 13
    def ring(z):
        w, b, s, t = Wz(z), Bz(z), Sz(z), Tz(z); flare = 0
        for a in wz:
            q = math.hypot(z - a, 0); flare = max(flare, max(0, 1 - q / (arch * 1.35)) * S.get('flare', .035))
        P = []
        lo = S['sill']
        for v in (0, .16, .34, .52, .70, .84, .93):
            y = s + (b - .03 - s) * v; hh = np.clip((y - lo) / (b - lo), 0, 1)
            x = w * (.955 + .05 * math.sin(min(hh * 1.5, 1) * math.pi / 2) - .035 * max(0, hh - .62) / .38) + flare * (1 - hh) ** .7
            if S.get('crease') and .55 < hh < .75: x += .012
            P.append((x, y))
        P += [(w * .957, b - .012), (w * .925, b + .004)]
        for u in (.78, .52, .26, 0): P.append((w * u, b + (t - b) * (1 - u * u)))
        return P
    G = [ring(z) for z in zs]
    zfb, zft, zrt, zrb = gh['z']; H = gh['h']; inG = lambda z: zrb <= z <= zfb
    def side(gg, pts, sg): return [(sg * x, y, z) for x, y, z in pts]
    for sg in (1, -1):
        P = []; 
        for z, r in zip(zs, G): P += [(sg * x, y, z) for x, y in r]
        for i in range(len(zs) - 1):
            zm = (zs[i] + zs[i + 1]) / 2
            for j in range(nr - 1):
                if j >= 8 and zrb + .02 < zm < zfb - .02 and not (bed and zm < bed[1]): continue
                if bed and j >= 8 and bed[0] < zm < bed[1]: continue
                f = (i * nr + j, i * nr + j + 1, (i + 1) * nr + j + 1, (i + 1) * nr + j); f = f if sg > 0 else f[::-1]
                tgt = door if sg > 0 and dz[0] < zm < dz[1] and j < 8 and j >= 0 else g
                k = PAINT
                if S.get('two') and j < 3: k = dict(PAINT, col=S['two'], tint=0)
                if S.get('band') and j in (4, 5): k = dict(PAINT, col=S['band'], tint=0)
                tgt.add([P[q] for q in f], [(0, 1, 2, 3)], **k)
        # habitacle
        hz = [z for z in zs if zrb - 1e-6 <= z <= zfb + 1e-6]
        if hz[0] > zrb + .001: hz = [zrb] + hz
        def Hz(z):
            if z >= zft: t = (zfb - z) / (zfb - zft); return Bz(z) + (H - Bz(z)) * (t if t < .9 else .9 + .1 * math.sin((t - .9) / .1 * math.pi / 2))
            if z <= zrt: t = (z - zrb) / max(zrt - zrb, 1e-6); return Bz(z) + (H - Bz(z)) * (t if t < .85 else .85 + .15 * math.sin((t - .85) / .15 * math.pi / 2))
            m = (z - zrt) / (zft - zrt); return H + math.sin(m * math.pi) * gh.get('crown', .03)
        nv = 6; Q = []
        for z in hz:
            wb = Wz(z) * .93; h = Hz(z); b = Bz(z); wt = gh['wt'] * (1 if True else 1)
            k = np.clip((h - b) / (H - b), 0, 1); wtop = wb + (wt - wb) * k
            rowp = []
            for v in (0, .10, .50, .84, .95): y = b + (h - b) * v; x = wb + (wtop - wb) * (v ** 1.25); rowp.append((x, y))
            for u in (.90, .6, .3, 0): rowp.append((wtop * u, h + .035 * k * (1 - u * u)))
            Q.append([(sg * x, y, z) for x, y in rowp])
        for i in range(len(hz) - 1):
            if S.get('open') and hz[i] < zft - .001: continue
            zm = (hz[i] + hz[i + 1]) / 2; pil = any(p - .001 < zm < p + .051 for p in S['pillars']); isd = sg > 0 and dz[0] < zm < dz[1]
            for j in range(8):
                f = [Q[i][j], Q[i][j + 1], Q[i + 1][j + 1], Q[i + 1][j]]
                sideg = j in (1, 2) and not pil and Hz(zm) - Bz(zm) > .10 and not (S.get('van') and zm < S['van'])
                ws = zm > zft + .02 and j >= 4 and zm < zfb - .03; rw = zm < zrt - .01 and j >= 4 and zm > zrb + .02 and S.get('rearglass', True)
                if ws and j == 4 or rw and j == 4: ws = rw = False
                if sideg or ws or rw: (dglass if isd and sideg else glass).add(f, [(0, 1, 2, 3) if sg > 0 else (0, 3, 2, 1)], col='#0c1418', rough=.06, metal=.2)
                else: (door if isd and j < 4 else g).add(f, [(0, 1, 2, 3) if sg > 0 else (0, 3, 2, 1)], **(dict(PAINT, col='#1b1d20', tint=0) if gh.get('black') and j < 4 else PAINT))
        # joints de portes
        for z in sorted({dz[0], dz[1], *S['pillars']} & {z for z in S.get('seams', [*dz])} | set(S.get('seams', dz))):
            r = ring(z); pts = [(sg * (x + .003), y) for x, y in r[1:9]]
            P2 = [(x, y, z + o) for x, y in pts for o in (-.005, .005)]
            g.add(P2, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg > 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)) for i in range(len(pts) - 1)], col='#060606', rough=.9)
        # lèvres d'ailes noires + puits de roue
        for a in wz:
            wa = Wz(a); path = [(sg * (wa * .957 + S.get('flare', .035) - .004), R + arch * math.cos(t) * .995, a + arch * math.sin(t) * .995) for t in np.linspace(-1.5, 1.5, 15)]
            g.tube(path, .016, 5, **(dict(col=RUB, rough=.85) if S.get('lips') else dict(col='#0a0a0b', rough=.8)))
            c = [(sg * wa * .93, R + arch * 1.03 * math.cos(t), a + arch * 1.03 * math.sin(t)) for t in np.linspace(-S.get('puits', 1.9), S.get('puits', 1.9), 13)]; c2 = [(sg * wa * .52, y, z) for _, y, z in c]
            g.add(c + c2, [((i, i + 1, i + 14, i + 13) if sg < 0 else (i, i + 13, i + 14, i + 1)) for i in range(12)] , col='#08080a', rough=.95)
        for hzd in S.get('handles', [dz[0] + .14]):
            y = Bz(hzd) - .13; (door if sg > 0 and dz[0] < hzd < dz[1] else g).box((sg * (Wz(hzd) * .975 + .012), y, hzd), (.03, .03, .15), .01, col=S.get('trim', CHR), rough=.3, metal=.8)
        zm = dz[1] + .02; md = door if sg > 0 and False else g
        md.box((sg * (W * .93 + .13), Bz(zm) + .11, zm), (.17, .13, .09), .03, 2, **(PAINT if not S.get('lips') else dict(col=RUB, rough=.6)))
        md.add([(sg * (W * .93 + .06), Bz(zm) + .06, zm - .048), (sg * (W * .93 + .2), Bz(zm) + .06, zm - .048), (sg * (W * .93 + .2), Bz(zm) + .16, zm - .048), (sg * (W * .93 + .06), Bz(zm) + .16, zm - .048)], [(0, 1, 2, 3)] if sg < 0 else [(3, 2, 1, 0)], col='#9fb0bb', rough=.08, metal=1)
        if S.get('mold'):
            pts = [z for z in zs if wz[1] + arch + .05 < z < wz[0] - arch - .05]
            for i in range(len(pts) - 1): zc = (pts[i] + pts[i + 1]) / 2; (door if sg > 0 and dz[0] < zc < dz[1] else g).box((sg * Wz(zc) * 1.005, S['sill'] + .22, zc), (.03, .07, pts[i + 1] - pts[i] + .001), 0, col=RUB, rough=.75)
    # faces avant et arrière
    for i, z, sgn in ((0, zr, -1), (len(zs) - 1, zf, 1)):
        r = G[i]; pol = [(x, y, z) for x, y in r] + [(-x, y, z) for x, y in r[::-1][1:]]
        g.add(pol, [tuple(range(len(pol)))[::sgn * -1 if False else (1 if sgn > 0 else -1)]], **PAINT)
    # plancher, habitacle intérieur
    wi = W * .84; fl = S['sill'] + .06
    g.box((0, fl, (zr + zf) / 2), (W * 1.0, .1, zf - zr - .3), 0, col='#0b0b0c', rough=.95)
    seatc = S.get('seat', '#3a332c')
    ds = np.diag([1, S.get('sh', 1), 1])
    for zc in S['seats']:
        for x in ((.36, -.36) if W > .72 else (.3, -.3)):
            g.box((x, fl + .24, zc), (.50, .16, .52), .05, 2, col=seatc, rough=.85); g.join(Geo().box((0, .30, 0), (.48, .62, .14), .05, 2, col=seatc, rough=.85).box((0, .70, -.01), (.26, .16, .10), .04, 2, col=seatc, rough=.85), rx(-.2) @ ds, (x, fl + .26, zc - .26))
    zd = min(zfb - .12, S['seats'][0] + .92)
    g.box((0, Bz(zd) - .10, zd), (W * 1.72, .24, .34), .06, 2, col='#1d1e21', rough=.8)
    sw = (.36, Bz(zd) + .02, zd - .27); ring3 = [np.array([.17 * math.cos(t), .17 * math.sin(t), 0]) @ rx(-.5).T + sw for t in np.linspace(0, 6.283, 18)[:-1]]
    g.tube(ring3, .014, 6, closed=True, col='#0e0e10', rough=.6); g.cyl(sw, (.36, Bz(zd) - .06, zd), .03, n=6, col='#0e0e10')
    for t in (0, 2.1, 4.2): g.cyl(sw, np.array([.17 * math.cos(t - .52), .17 * math.sin(t - .52), 0]) @ rx(-.5).T + sw, .012, n=4, col='#0e0e10')
    # face avant
    F = S['front']; yb = S['sill']; wf = Wz(zf); hy = F['ly']
    for sg in (1, -1):
        lx = wf * F.get('lx', .72); 
        if F['lamp'] == 'fin': pass
        elif F['lamp'] == 'rond':
            g.cyl((sg * lx, hy, zf - .06), (sg * lx, hy, zf + .035), F['r'] * 1.15, n=20, col=CHR, rough=.2, metal=1); g.lathe([(zf + .036, F['r']), (zf + .055, F['r'] * .7), (zf + .062, .001)], 18, 'z', col='#fff6de', rough=.1, em=1) if False else g.join(Geo().lathe([(0, F['r']), (.022, F['r'] * .72), (.03, .001)], 18, 'z', col='#fff6de', rough=.12, em=1), None, (sg * lx, hy, zf + .036))
        else:
            lw, lh = F['size']; g.join(Geo().box((0, 0, 0), (lw + .03, lh + .03, .10), .02, col='#151618', rough=.35, metal=.3).box((0, 0, .028), (lw, lh, .07), .025, 2, col='#fff6de', rough=.12, em=1), ry(sg * F.get('ang', .22)), (sg * lx, hy, zf - .012 - F.get('in', 0)))
        if F['lamp'] != 'fin': g.box((sg * lx * 1.0, yb + .20, zf + .045), (.13, .06, .05), .015, col='#ff9a2a', rough=.2, em=0)
        r = S['rear']; wr = Wz(zr); rw_, rh = r['size']
        g.join(Geo().box((0, 0, 0), (rw_, rh, .08), .018, col='#a90f12', rough=.18, em=2).box((0, -rh * .33, -.012), (rw_ * .8, rh * .2, .07), .01, col='#f0c9a0', rough=.2), ry(-sg * .12), (sg * wr * r.get('x', .78), r['y'], zr - .005))
        g.cyl((sg * W * .5, yb + .02, zr - .06), (sg * W * .5, yb + .02, zr + .3), .032, n=10, col='#6b6e72', rough=.35, metal=1) if sg > 0 else None
    gw, ghh = F['grille']; g.box((0, hy + F.get('gy', 0), zf - .01), (gw, ghh, .07), min(.02, ghh * .3), col='#0b0c0d', rough=.5)
    nb = F.get('bars', 4)
    for i in range(nb): g.box((0, hy + F.get('gy', 0) - ghh / 2 + (i + .5) * ghh / nb, zf + .03), (gw * .96, ghh / nb * .28, .02), 0, col=F.get('bc', CHR), rough=.3, metal=.9)
    for z, d in ((zf, 1), (zr, -1)):
        w0 = Wz(z); by = S.get('bumper', yb + .10)
        pts = [(x, by, z + d * (.075 - .10 * (abs(x) / w0) ** 3)) for x in np.linspace(-w0 * 1.0, w0 * 1.0, 13)]
        prof = [(-.095, -.03), (-.06, .02), (.05, .028), (.085, -.01), (.085, -.10), (-.095, -.10)]; P = []; F2 = []
        for (x, y, zz_) in pts:
            for (a, b) in prof: P.append((x, y + a, zz_ + d * b))
        for i in range(12):
            for j in range(6): j2 = (j + 1) % 6; f = (i * 6 + j, i * 6 + j2, (i + 1) * 6 + j2, (i + 1) * 6 + j); F2.append(f if d < 0 else f[::-1])
        F2 += [tuple(range(6))[::d], tuple(range(72, 78))[::-d]]
        g.add(P, F2, **(PAINT if S.get('bump') == 'peint' else dict(col=RUB, rough=.6) if S.get('bump') == 'noir' else dict(col=CHR, rough=.2, metal=1)))
        g.box((0, by + (.0 if d > 0 else S.get('ply', .18)), z + d * (.115 if d > 0 else .045)), (.46, .11, .012), .004, col='#e9e6dc', rough=.5); 
        for k in range(7): g.box(((k - 3) * .055, by + (.0 if d > 0 else S.get('ply', .18)), z + d * (.123 if d > 0 else .053)), (.03 if k != 2 else .008, .06, .004), 0, col='#15171a')
    for x in (.18, -.35): g.tube([(x, Bz(zfb) + .055, zfb - .02), (x + .32, Bz(zfb) + .12 + .05, zfb - .10)], .008, 4, col=DARK)
    if bed:
        z0, z1 = bed; b = Bz((z0 + z1) / 2); w = W * .925; yb2 = S['sill'] + .28
        for sg in (1, -1): g.add([(sg * w, b, z0), (sg * w, b, z1), (sg * (w - .06), b, z0), (sg * (w - .06), b, z1), (sg * (w - .06), yb2, z0), (sg * (w - .06), yb2, z1)], [(0, 1, 3, 2), (2, 3, 5, 4)] if sg < 0 else [(2, 3, 1, 0), (4, 5, 3, 2)], **PAINT)
        g.box((0, yb2, (z0 + z1) / 2), (w * 2, .04, z1 - z0), 0, col='#2a2b2d', rough=.8); g.box((0, (yb2 + b) / 2, z0 + .03), (w * 2, b - yb2, .06), .01, **PAINT); g.box((0, (yb2 + b) / 2, z1 - .02), (w * 2, b - yb2, .05), 0, **PAINT)
        g.box((0, gh['h'] * .5 + b * .5, zrb + .02), (gh['wt'] * 1.9, (gh['h'] - b) * .92, .05), .01, **PAINT)
        if S.get('cargo'): S['cargo'](g, z0, z1, yb2, b, w)
    if 'extra' in S: S['extra'](g, S, Bz, Wz, *([door] if S['extra'] is patrouille else []))
    hinge = (Wz(dz[1]) * .95, 0, dz[1]); occ = Geo().join(g)
    if door.n: occ.join(door)
    if __name__ != '__main__':  # fond des passages de roue (voitures de luxe)
        q = W - S['ww'] - .06; [g.cyl((-q, R + .02, z), (q, R + .02, z), R + .035, n=20, col='#0b0b0c', rough=1) for z in wz]
    pk.mesh(name, g, ao=26, dist=1.1, occ=door if door.n else None)
    if door.n:
        # panneau intérieur de portière
        inn = Geo(); inn.box((Wz(dz[0] + .3) * .90, (Bz(dz[0] + .3) + S['sill']) / 2, (dz[0] + dz[1]) / 2), (.03, (Bz(dz[0]) - S['sill']) * .85, (dz[1] - dz[0]) * .94), .01, col='#26231f', rough=.85); door.join(inn)
        d2 = Geo().join(door, None, [-h for h in hinge]); pk.mesh(name + '_porte', d2); d3 = Geo().join(dglass, None, [-h for h in hinge]); pk.mesh(name + '_porte_vitre', d3)
    pk.mesh(name + '_vitre', glass); pk.mesh(name + '_roue', wheel(R, S['ww'], S['rim']))
    pk.h[name]['meta'] = {'axles': wz, 'track': S.get('track', W - S['ww'] / 2 - .01), 'r': R, 'hinge': hinge if door.n else None, 'len': [zr, zf], 'w': W, 'h': gh['h'], 'seat': [.36, min(fl + .30, gh['h'] - .97), S['seats'][0] - .02 - (.10 if gh['h'] < 1.25 else 0)], 'sw': [float(v) for v in sw]}

only = sys.argv[2:] 
SPEC = {}
SPEC['berline'] = dict(z=(-2.25, 2.2), W=.86, wheel=.31, ww=.20, axles=[1.33, -1.32], sill=.24, belt=[(-2.25, .90), (-1.4, .955), (0, .93), (1.0, .90), (2.2, .74)], crown=.04, gh=dict(z=(1.05, .32, -.95, -1.55), h=1.40, wt=.60), pillars=[-.22, -.98], door=(-.18, .88), seams=[.88, -.18, -1.0], handles=[-.04, -.86], seats=[.12, -.75], mold=1, rim='acier',
    front=dict(lamp='rect', ly=.62, size=(.34, .15), grille=(.72, .13), bars=5), rear=dict(size=(.32, .20), y=.72), bump='noir', bumper=.40, ply=.24)
SPEC['coupe'] = dict(z=(-2.35, 2.35), W=.95, wheel=.35, ww=.27, axles=[1.45, -1.38], sill=.21, belt=[(-2.35, .90), (-1.5, .93), (-.6, .87), (.8, .86), (2.35, .70)], crown=.07, crease=1, flare=.06, nose=.13, gh=dict(z=(.95, .12, -.75, -2.0), h=1.27, wt=.60), pillars=[-.42], door=(-.40, .80), seats=[-.02, -.85], rim='cinq', seat='#54211a',
    front=dict(lamp='rond', r=.085, ly=.60, lx=.76, grille=(1.02, .16), bars=3, bc='#3a3c3f'), rear=dict(size=(.46, .11), y=.74, x=.62), bumper=.36, ply=.20)
def rack(g, S, B, W_):
    h = S['gh']['h'] + .10; z0, z1 = S['gh']['z'][2] + .15, S['gh']['z'][1] - .1
    for x in (.62, -.62): g.tube([(x, h, z0), (x, h, z1)], .016, 6, col=RUB)
    for z in np.linspace(z0, z1, 6): g.tube([(-.62, h, z), (.62, h, z)], .013, 5, col=RUB)
    for x in (.6, -.6):
        for z in (z0, z1): g.cyl((x, h - .1, z), (x, h, z), .015, n=5, col=RUB)
    g.cyl((0, .98, S['z'][0] - .04), (0, .98, S['z'][0] - .27), .36, n=26, col=RUB, rough=.9); g.cyl((0, .98, S['z'][0] - .20), (0, .98, S['z'][0] - .285), .24, n=20, **PAINT)
SPEC['quatre'] = dict(z=(-2.2, 2.15), W=.92, wheel=.39, ww=.25, axles=[1.35, -1.30], sill=.44, belt=[(-2.2, 1.14), (0, 1.14), (1.0, 1.13), (2.15, 1.06)], crown=.03, nose=.07, round=.2, flare=.06, lips=1, gh=dict(z=(1.0, .62, -1.98, -2.15), h=1.84, wt=.74, crown=.02), pillars=[-.22, -1.12], door=(-.18, .86), seams=[.86, -.18, -1.1], handles=[-.04, -.98], seats=[.08, -.80], rim='dix', extra=rack,
    front=dict(lamp='rect', ly=.88, size=(.24, .20), lx=.78, ang=.05, grille=(.86, .20), bars=6, bc='#2b2d30'), rear=dict(size=(.13, .34), y=.95, x=.86), bump='noir', bumper=.60, ply=.02)
def sacks(g, z0, z1, y, b, w):
    r = np.random.default_rng(2)
    for i in range(12): g.join(Geo().box((0, 0, 0), (.62, .22, .40), .09, 2, col=['#d8cdb0', '#c7b690', '#e6dfc9'][i % 3], rough=.95), ry(r.uniform(-.3, .3)), (r.uniform(-.45, .45), y + .13 + (i // 5) * .2, z0 + .3 + (i % 5) * (z1 - z0 - .5) / 4))
SPEC['pickup'] = dict(z=(-2.6, 2.4), W=.90, wheel=.37, ww=.24, axles=[1.55, -1.50], sill=.42, belt=[(-2.6, 1.06), (-.7, 1.08), (1.1, 1.08), (2.4, .98)], crown=.05, nose=.09, flare=.05, lips=1, gh=dict(z=(1.28, .70, -.45, -.62), h=1.73, wt=.68), pillars=[-.50], door=(-.36, 1.0), seats=[.12], rim='acier', bed=(-2.52, -.66), cargo=sacks, rearglass=False,
    front=dict(lamp='rect', ly=.82, size=(.28, .20), grille=(.88, .20), bars=3), rear=dict(size=(.13, .30), y=.86, x=.88), bumper=.55, ply=.0)
def roofload(g, S, B, W_):
    rack(g, dict(S, z=(-90, 0)), B, W_); r = np.random.default_rng(5); h = S['gh']['h'] + .12
    for i, c in enumerate(['#7a2f24', '#2d5a86', '#c79a3a', '#3f6b45', '#d9d2be', '#84472e', '#27384f']): d = r.uniform(.3, .6, 3); g.join(Geo().box((0, d[1] / 2, 0), (d[0] * 1.3, d[1], d[2] * 1.2), .06, 2, col=c, rough=.9), ry(r.uniform(-.4, .4)), (r.uniform(-.35, .35), h, -1.9 + i * .38))
SPEC['minibus'] = dict(z=(-2.45, 2.3), W=.88, wheel=.32, ww=.20, axles=[1.42, -1.38], sill=.30, belt=[(-2.45, 1.08), (1.4, 1.08), (2.3, 1.00)], crown=.02, nose=.08, round=.22, gh=dict(z=(2.16, 1.50, -2.22, -2.42), h=1.95, wt=.72, crown=.02), pillars=[.62, -.30, -1.22, -2.1], door=(.66, 1.72), seams=[1.72, .66, -.34], handles=[.80, .5], seats=[1.05, .1, -.8, -1.6], rim='acier', band='#f3efe2', extra=roofload,
    front=dict(lamp='rond', r=.10, ly=.74, lx=.72, grille=(.60, .10), bars=3), rear=dict(size=(.12, .30), y=.86, x=.86), bump='noir', bumper=.42, ply=.12)
def tarp(g, z0, z1, y, b, w):
    P = []; F = []; n = 15; zs = np.linspace(z0 + .03, z1 - .03, 22)
    for k, z in enumerate(zs):
        for i in range(n):
            a = i / (n - 1) * math.pi; x = -math.cos(a) * (w + .02); q = abs(math.cos(a)); yy = b - .05 + (2.62 - b) * min(1, math.sin(a) ** .28) + .03 * math.sin(k * 1.9 + i) * (1 - q)
            P.append((x * (1 + .012 * math.sin(k * 2.1)), yy if i not in (0, n - 1) else b - .15, z))
    for k in range(21):
        for i in range(n - 1): a = k * n + i; F.append((a, a + n, a + n + 1, a + 1))
    F += [tuple(range(n)), tuple(range(21 * n, 22 * n))[::-1]]; g.add(P, F, col='#a98a55', rough=.95)
    for z in np.linspace(z0 + .3, z1 - .3, 5):
        for sg in (1, -1): g.cyl((sg * (w + .03), b - .2, z), (sg * (w + .03), b + .25, z), .012, n=4, col='#d9cfb4')
SPEC['camion'] = dict(z=(-3.6, 2.7), W=1.08, wheel=.46, ww=.30, axles=[1.75, -2.1], sill=.62, belt=[(-3.6, 1.35), (1, 1.35), (2.7, 1.28)], crown=.02, nose=.06, round=.2, lips=1, flare=.03, gh=dict(z=(2.52, 2.05, .95, .84), h=2.35, wt=.90, crown=.02), pillars=[.98], door=(1.05, 2.0), seats=[1.42], rim='acier', bed=(-3.5, .80), cargo=tarp, rearglass=False,
    front=dict(lamp='rond', r=.11, ly=.98, lx=.80, grille=(1.10, .30), bars=6), rear=dict(size=(.16, .22), y=1.0, x=.88), bump='noir', bumper=.68, ply=.1)
BLEU_P = '#1f3f86'
def benne_police(g, z0, z1, y, b, w):
    """Benne de patrouille : bancs de bois, arceaux bleus, bâche noire tendue."""
    h = 1.93; Z = np.linspace(z0 + .05, z1 - .06, 4); T = dict(col=BLEU_P, rough=.4, metal=.35)
    for z in Z:
        for sg in (1, -1): g.box((sg * (w - .03), (b + h) / 2, z), (.045, h - b, .045), .006, **T)
        g.box((0, h, z), (2 * w, .04, .04), .006, **T)
    for sg in (1, -1):
        for yy in (b + .24, b + .46, h - .02): g.box((sg * (w - .03), yy, (z0 + z1) / 2), (.035, .035, z1 - z0 - .1), .006, **T)
        g.box((sg * (w - .20), y + .43, (z0 + z1) / 2), (.34, .05, z1 - z0 - .25), .01, col='#8a623c', rough=.8); g.box((sg * (w - .07), b + .12, (z0 + z1) / 2), (.03, .17, z1 - z0 - .2), .008, col='#94693f', rough=.8)
        for z in Z[1:3]: g.box((sg * (w - .20), y + .2, z), (.05, .42, .05), 0, **T)
    n = 12; m = 15; P = []; F = []; X = lambda i: (i / (n - 1) * 2 - 1)          # toile : creuse entre les arceaux, bords roulés
    for j in range(m):
        t = j / (m - 1); z = z0 - .10 + (z1 - z0 + .22) * t; cr = abs(math.sin(t * math.pi * 3)) * .035
        for i in range(n): u = X(i); q = abs(u) ** 6; P.append((u * (w + .06), h + .075 - cr * (1 - u * u) - q * .17 + .012 * math.sin(j * 2.3 + i), z))
    for j in range(m - 1):
        for i in range(n - 1): a = j * n + i; F += [(a, a + n, a + n + 1, a + 1), (a + 1, a + n + 1, a + n, a)]
    g.add(P, F, col='#1b1c1f', rough=.9)
    for sg in (1, -1): g.tube([(sg * (w + .05), h - .09 + .018 * math.sin(k * 1.7), z0 - .1 + (z1 - z0 + .22) * k / 10) for k in range(11)], .05, 7, col='#141517', rough=.92)
def patrouille(g, S, B, W_, porte=None):
    h = S['gh']['h']; g.cyl((0, h, .06), (0, h + .05, .06), .11, n=16, col='#15161a'); g.join(Geo().lathe([(0, .095), (.09, .088), (.14, .055), (.155, .001)], 16, 'y', col='#1d5be0', rough=.12, em=3), None, (0, h + .05, .06))
    zf = S['z'][1]; [g.box((sg * .30, .66, zf + .05), (.16, .05, .05), .012, col='#1d5be0' if sg > 0 else '#d61f1f', rough=.15, em=3 if sg > 0 else 4) for sg in (1, -1)]
    for sg in (1, -1):
        g.tube([(sg * (S['W'] + .09), .40, .98), (sg * (S['W'] + .11), .38, .85), (sg * (S['W'] + .11), .38, -.75), (sg * (S['W'] + .09), .40, -.88)], .045, 8, col='#d5d8db', rough=.22, metal=1)
        g.box((sg * (S['W'] + .15), 1.20, .92), (.20, .17, .10), .04, 2, col='#131416', rough=.5); g.cyl((sg * (S['W'] - .03), 1.10, .92), (sg * (S['W'] + .1), 1.15, .92), .02, n=6, col='#131416')
        d = porte if sg > 0 and porte is not None and porte.n else g; M = ry(sg * math.pi / 2); x = lambda z: sg * (W_(z) + .012)
        d.join(Geo().text('POLICE', .245, .05, bold=.006, col='#f4f6fa', rough=.45), M, (x(.30), .93, .30)); d.join(Geo().text('RÉPUBLICAINE', .135, .05, bold=.004, col='#f4f6fa', rough=.45), M, (x(.30), .735, .30))
        g.join(Geo().text('4x4', .15, .04, bold=.004, col='#c4202a', rough=.5), M, (sg * (S['W'] * .985), .90, -2.32))
    g.join(Geo().text('POLICE', .17, .04, bold=.005, col='#f4f6fa', rough=.45), ry(math.pi), (0, .90, S['z'][0] - .035))
SPEC['police'] = dict(SPEC['pickup'], z=(-2.65, 2.45), cargo=benne_police, bed=(-2.57, -.66), extra=patrouille, wheel=.39, ww=.26, rim='dix', bump='noir',
    front=dict(lamp='rect', ly=.86, size=(.34, .22), lx=.74, ang=.24, grille=(.80, .20), bars=3, bc='#c9ccd0'))

def moto():
    g = Geo(); fk = Geo(); R = .29; zf, zr = .64, -.62
    P2 = dict(col='#ffffff', rough=.22, metal=.35, tint=1)
    def loft(gg, secs, n=14, **k):
        P = []; F = []
        for z, y, hw, hh, e in secs:
            for i in range(n): a = i / n * 6.283; c, s = math.cos(a), math.sin(a); P.append((hw * np.sign(c) * abs(c) ** e, y + hh * np.sign(s) * abs(s) ** e, z))
        for j in range(len(secs) - 1):
            for i in range(n): i2 = (i + 1) % n; F.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
        F += [tuple(range(n))[::-1], tuple(range((len(secs) - 1) * n, len(secs) * n))]; gg.add(P, F, **k)
    loft(g, [(-.10, .80, .07, .05, .8), (-.02, .83, .11, .085, .8), (.12, .86, .135, .115, .8), (.26, .885, .125, .11, .8), (.34, .89, .07, .06, .8)], **P2)
    loft(g, [(-.78, .80, .06, .025, .7), (-.70, .805, .11, .045, .7), (-.40, .80, .125, .05, .7), (-.18, .785, .11, .05, .7), (-.06, .80, .07, .04, .7)], col='#141314', rough=.75)
    loft(g, [(-.84, .72, .03, .02, .8), (-.70, .73, .10, .045, .8), (-.40, .71, .115, .05, .8), (-.20, .68, .07, .06, .8)], **P2)
    for sg in (1, -1):
        g.box((sg * .115, .62, -.20), (.03, .16, .24), .03, 2, **P2); g.tube([(sg * .05, .80, .36), (sg * .07, .55, .30), (sg * .09, .30, .16), (sg * .09, .27, -.18), (sg * .09, .45, -.28), (sg * .08, .72, -.30)], .016, 6, col='#1a1b1d', metal=.5, rough=.5)
        g.tube([(sg * .10, R, zr), (sg * .10, .72, -.46)], .022, 8, col=CHR, rough=.25, metal=1)
        for i in range(8): yy = .40 + i * .035; g.join(Geo().lathe([(-.006, .038), (.006, .038)], 10, 'y', col='#1b1b1d', metal=.4), None, (sg * .10, yy, zr + (yy - R) / (.72 - R) * .16))
        g.tube([(sg * .09, .33, -.10), (sg * .09, R, zr)], .018, 6, col='#2a2b2e', metal=.6, rough=.5); g.cyl((sg * .08, .30, .05), (sg * .24, .29, .05), .014, n=6, col='#111')
        g.cyl((sg * .10, .28, -.50), (sg * .2, .28, -.50), .012, n=5, col='#111')
    g.box((0, .42, .03), (.19, .22, .30), .05, 2, col='#6e7176', rough=.45, metal=.75)
    for i in range(6): g.box((0, .53 + i * .022, .13), (.17, .009, .17), 0, col='#8a8d92', rough=.45, metal=.8)
    g.tube([(-.05, .60, .22), (-.09, .45, .32), (-.12, .28, .20), (-.13, .25, -.1), (-.14, .27, -.30)], .02, 8, col=CHR, rough=.18, metal=1); g.tube([(-.14, .27, -.30), (-.145, .31, -.55), (-.15, .36, -.86)], [.03, .045, .045], 10, col=CHR, rough=.15, metal=1)
    g.box((0, .74, -.82), (.12, .06, .05), .02, col='#c01015', rough=.2, em=2); g.join(Geo().box((0, 0, 0), (.20, .13, .01), 0, col='#e9e6dc'), rx(-.25), (0, .60, -.90))
    loft(g, [(-.98, .52, .06, .012, .8), (-.92, .62, .065, .02, .8), (-.80, .665, .065, .02, .8), (-.55, .66, .06, .02, .8)], col='#17181a', rough=.5)
    for i in range(4): g.tube([((-1) ** i * .12, .84, -.66 - (i // 2) * .16), ((-1) ** i * .12, .84, -.75 - (i // 2) * .16)], .009, 5, col=CHR, metal=1, rough=.3)
    # fourche orientable (origine à la colonne)
    O = np.array([0, .86, .38])
    for sg in (1, -1):
        fk.tube([np.array((sg * .085, .90, .37)) - O, np.array((sg * .085, .55, .52)) - O, np.array((sg * .085, R, zf)) - O], .021, 8, col=CHR, rough=.2, metal=1); fk.tube([np.array((sg * .085, .58, .505)) - O, np.array((sg * .085, R, zf)) - O], .029, 8, col='#3a3c40', metal=.7, rough=.4)
        fk.tube([np.array(p) - O for p in ((sg * .02, .94, .36), (sg * .12, 1.0, .34), (sg * .25, 1.02, .27), (sg * .36, 1.0, .20))], .012, 6, col=CHR, metal=1, rough=.25); fk.cyl(np.array((sg * .27, 1.017, .26)) - O, np.array((sg * .37, .998, .193)) - O, .019, n=8, col='#111', rough=.9)
        fk.tube([np.array(p) - O for p in ((sg * .22, 1.02, .28), (sg * .27, 1.14, .27))], .006, 4, col='#111'); fk.join(Geo().lathe([(0, .055), (.018, .05), (.02, .001)], 14, 'z', col='#1a1a1c'), None, np.array((sg * .28, 1.18, .27)) - O); fk.box(np.array((sg * .14, .90, .44)) - O, (.05, .04, .06), .015, col='#ff9a2a', rough=.2)
    fk.join(Geo().lathe([(-.10, .03), (-.05, .085), (.02, .095), (.03, .09)], 20, 'z', **P2).lathe([(.03, .088), (.045, .06), (.05, .001)], 18, 'z', col='#fff6de', rough=.1, em=1), None, np.array((0, .86, .47)) - O)
    fk.box(np.array((0, .98, .40)) - O, (.16, .05, .08), .02, col='#17181a'); fw = Geo()
    loft(fw, [(.36, .56, .05, .012, .8), (.50, .615, .06, .02, .8), (.64, .625, .06, .02, .8), (.80, .58, .058, .02, .8), (.88, .50, .05, .012, .8)], **P2); fk.join(fw, None, -O)
    pk.mesh('zem', g, ao=26, dist=.6); pk.mesh('zem_fourche', fk); pk.mesh('zem_roue', wheel(R, .09, '', True))
    pk.h['zem']['meta'] = {'axles': [zf, zr], 'r': R, 'steer': O.tolist(), 'len': [-.95, .92], 'w': .36, 'h': 1.1, 'seat': [0, .90, -.18], 'seat2': [0, .92, -.52], 'moto': 1}

def pirogue():
    g = Geo(); n = 26; L = 3.6; P = []; F = []; sec = 9
    for i in range(n):
        t = i / (n - 1) * 2 - 1; w = .52 * (1 - abs(t) ** 3.2) + .03; k = .34 * abs(t) ** 3; y0 = -.14 + k * .8; y1 = .30 + k
        for j in range(sec): a = j / (sec - 1) * math.pi; x = -math.cos(a) * w; yy = y1 + (y0 - y1) * math.sin(a) ** .55; P.append((x, yy, t * L))
        for j in range(sec): a = j / (sec - 1) * math.pi; x = -math.cos(a) * (w - .035); yy = y1 + (y0 + .05 - y1) * math.sin(a) ** .6; P.append((x, yy, t * L))
    for i in range(n - 1):
        a, b = i * sec * 2, (i + 1) * sec * 2
        for j in range(sec - 1): F.append((a + j, a + j + 1, b + j + 1, b + j)); F.append((a + sec + j, b + sec + j, b + sec + j + 1, a + sec + j + 1))
        for j in (0, sec - 1): f = (a + j, b + j, b + sec + j, a + sec + j); F.append(f if j == 0 else f[::-1])
    for i, f in enumerate(F): g.add([P[q] for q in f], [(0, 1, 2, 3)], col=np.array([.42, .29, .17]) * (.8 + .35 * rnd.random()), rough=.85)
    for z in (-2.2, -.8, .7, 2.1): g.box((0, .22, z), (.98 if abs(z) < 1 else .86, .035, .26), .008, col='#8a6236', rough=.8)
    pk.mesh('pirogue', g, ao=30, dist=.8, ground=False); pd = Geo(); pd.cyl((0, -.75, 0), (0, .75, 0), .018, n=7, col='#7a5631'); pd.box((0, -.95, 0), (.18, .46, .025), .012, col='#7a5631'); pk.mesh('pagaie', pd)
    pk.h['pirogue']['meta'] = {'len': [-3.6, 3.6], 'w': .55, 'h': .5, 'seat': [0, .30, -2.15], 'seat2': [0, .30, .7], 'boat': 1}

def armes():
    B = dict(col='#1c1d20', rough=.42, metal=.75); W_ = dict(col='#6d4323', rough=.6)
    # origine : poignée ; canon vers +z ; formes génériques inventées
    p = Geo(); p.box((0, .055, .055), (.028, .038, .20), .006, 2, **B); p.join(Geo().box((0, -.02, 0), (.026, .11, .048), .008, 2, col='#26262a', rough=.8), rx(.22)); p.cyl((0, .055, .15), (0, .055, .165), .008, n=8, col='#050505'); p.tube([(0, .032, .035), (0, .005, .045), (0, .002, .07), (0, .034, .085)], .0035, 5, **B); pk.mesh('a_pistolet', p)
    m = Geo(); m.box((0, .06, .08), (.045, .065, .30), .008, 2, **B); m.box((0, -.03, 0), (.03, .12, .045), .008, 2, col='#26262a', rough=.8); m.join(Geo().box((0, -.10, 0), (.026, .20, .04), .006, **B), rx(-.12), (0, .03, .13)); m.cyl((0, .065, .22), (0, .065, .36), .011, n=8, **B); m.tube([(0, .07, -.07), (0, .07, -.28), (0, -.01, -.30)], .009, 6, **B); pk.mesh('a_mitraillette', m)
    f = Geo(); f.cyl((0, .06, .10), (0, .06, .72), .013, n=10, **B); f.cyl((0, .033, .10), (0, .033, .60), .012, n=10, **B); f.box((0, .045, .03), (.042, .07, .20), .01, 2, **B); f.join(Geo().box((0, 0, 0), (.038, .042, .16), .014, 2, **W_), None, (0, .032, .36)); f.join(Geo().box((0, 0, -.17), (.036, .085, .32), .02, 2, **W_), rx(-.24), (0, .01, -.04)); pk.mesh('a_pompe', f)
    c = Geo(); c.box((0, 0, 0), (.026, .034, .13), .008, 2, **W_); pr = [(.06, -.015), (.30, -.022), (.42, -.03), (.50, .0), (.44, .035), (.30, .022), (.06, .015)]
    c.add([(sx * .002, y, z) for sx in (-1, 1) for z, y in pr], [tuple(range(7)), tuple(range(7, 14))[::-1]] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], col='#aeb4ba', rough=.25, metal=1); pk.mesh('a_coupe', c)
    s = Geo(); s.box((0, .16, 0), (.42, .30, .26), .05, 2, col='#3b3a2a', rough=.95); s.tube([(-.12, .30, 0), (-.08, .40, 0), (.08, .40, 0), (.12, .30, 0)], .014, 6, col='#1c1b14'); pk.mesh('colis', s, ao=16, dist=.4)

if __name__ == '__main__':
    for n, S in SPEC.items():
        if not only or n in only: car(n, S)
    if not only: moto(); pirogue(); armes()
    pk.save(OUT + '/vehicules')
