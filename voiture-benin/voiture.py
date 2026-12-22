# Crossover urbain orange à toit noir, modelé par champs de distance (silhouettes de côté, de dessus et de face).
# Avant = -Y. La portière conducteur (+X) est une pièce séparée, charnière à l'avant. Aucun logo de marque.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
AV, AR, RR = -1.22, 1.38, .335
def noeuds(m): return m.node_tree.nodes, m.node_tree.links
def peinture():
    """un seul matériau : peinture, toit noir, vitres, plastique, joints et phares, délimités par des attributs"""
    m = bpy.data.materials.new('carrosserie'); m.use_nodes = True; N, L = noeuds(m); N.clear(); out = N.new('ShaderNodeOutputMaterial')
    def P(col, r, me=0, coat=0, e=0, spec=.5, alpha=1):
        b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .02; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Alpha'].default_value = alpha
        if e: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e
        return b
    def seuil(nom, w=.0015):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nom; r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = w; r.inputs['From Max'].default_value = -w; L.new(a.outputs['Fac'], r.inputs['Value']); return r.outputs[0]
    def mix(f, a, b): x = N.new('ShaderNodeMixShader'); L.new(f, x.inputs[0]); L.new(a, x.inputs[1]); L.new(b, x.inputs[2]); return x.outputs[0]
    o = P((.80, .115, .003), .32, .35, 1); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 900; r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .27; r.inputs['To Max'].default_value = .33; L.new(v.outputs['Color'], r.inputs['Value']); L.new(r.outputs[0], o.inputs['Roughness'])
    s = o.outputs[0]; s = mix(seuil('toit'), s, P((.006, .006, .007), .18, .2, 1).outputs[0]); s = mix(seuil('plastique'), s, P((.018, .018, .019), .55).outputs[0]); s = mix(seuil('argent'), s, P((.55, .55, .56), .35, .8).outputs[0]); s = mix(seuil('grille'), s, P((.006, .006, .006), .35).outputs[0])
    s = mix(seuil('joint', .001), s, P((.003, .003, .003), .8, spec=.1).outputs[0]); s = mix(seuil('phare'), s, P((.10, .11, .12), .08, .5, 1).outputs[0]); s = mix(seuil('drl'), s, P((.9, .95, 1), .2, e=3).outputs[0]); s = mix(seuil('feu'), s, P((.45, .004, .004), .12, coat=1, e=.35).outputs[0]); s = mix(seuil('cadre'), s, P((.006, .006, .007), .25).outputs[0])
    s = mix(seuil('vitre'), s, P((.012, .016, .018), .02, spec=.8, alpha=.16).outputs[0]); L.new(s, out.inputs[0]); return m
def champs():
    pas = .0095; x = np.arange(-.97, .975, pas); y = np.arange(-2.14, 2.15, pas); z = np.arange(.14, 1.64, pas); X, Y, Z = np.meshgrid(x.astype(np.float32), y.astype(np.float32), z.astype(np.float32), indexing='ij', sparse=True)
    return pas, (x[0], y[0], z[0]), X, Y, Z
COTE = spline([(-1.90, .235), (-2.01, .33), (-2.055, .52), (-2.045, .72), (-1.985, .86), (-1.80, .945), (-1.45, 1.005), (-1.03, 1.065), (-.62, 1.27), (-.20, 1.465), (.25, 1.55), (.75, 1.566), (1.30, 1.53), (1.70, 1.465), (1.80, 1.41), (1.93, 1.16), (2.02, .99), (2.05, .78), (2.045, .50), (1.98, .30), (1.80, .24), (0, .215), (-1.2, .215)])
PLAN = spline([(0, -2.075), (.42, -2.05), (.66, -1.96), (.80, -1.80), (.868, -1.50), (.885, -1.1), (.885, 0), (.89, 1.1), (.885, 1.55), (.845, 1.84), (.72, 1.98), (.42, 2.045), (0, 2.065), (-.42, 2.045), (-.72, 1.98), (-.845, 1.84), (-.885, 1.55), (-.89, 1.1), (-.885, 0), (-.885, -1.1), (-.868, -1.50), (-.80, -1.80), (-.66, -1.96), (-.42, -2.05)])
ZW, WW = [.15, .25, .42, .62, .80, .93, 1.02, 1.12, 1.3, 1.45, 1.57, 1.7], [.80, .845, .872, .882, .890, .878, .850, .800, .715, .640, .575, .50]
def largeur(z): from_ = np.interp(z, ZW, WW); return np.convolve(np.pad(from_, 9, 'edge'), np.ones(19) / 19, 'valid') if z.ndim == 1 and len(z) > 40 else from_
def corps(X, Y, Z):
    yz = np.meshgrid(Y.ravel(), Z.ravel(), indexing='ij'); S = poly2d(COTE, *yz)[None].astype(np.float32); xy = np.meshgrid(X.ravel(), Y.ravel(), indexing='ij'); Q = poly2d(PLAN, *xy)[:, :, None].astype(np.float32)
    ax = np.abs(X); W = largeur(Z.ravel())[None, None].astype(np.float32); hanche = .016 * np.exp(-((Y - AR) / .5) ** 2 - ((Z - .92) / .14) ** 2) + .014 * np.exp(-((Y - AV) / .42) ** 2 - ((Z - .86) / .14) ** 2)
    f = smax(smax(S, Q, .09), (ax - W - hanche) * .95, .075)
    lat = lisse(.45, .75, ax); f = f + lat * (.016 * np.exp(-((Z - (.60 + .05 * (Y - .2))) / .10) ** 2) * lisse(-.95, -.6, Y) * lisse(1.1, .75, Y) - .006 * np.exp(-((Z - (.905 + .03 * Y)) / .022) ** 2))     # flancs creusés, arête de ceinture
    f = f - .010 * np.exp(-((ax - (.40 + .10 * (Y + 2))) / .035) ** 2) * lisse(-1.95, -1.7, Y) * lisse(-1.0, -1.15, Y) * (Z > .8)   # nervures du capot
    av, ar = lisse(-1.6, -1.8, Y), lisse(1.75, 1.88, Y)
    g1 = np.maximum(ax - .50, np.abs(Z - .735 - .10 * (ax - .1) * (ax > .1)) - .062); g2 = np.maximum(ax - .60 + .25 * np.abs(Z - .42), np.abs(Z - .425) - .085); f = f + .035 * av * lisse(.004, -.012, np.minimum(g1, g2)) + .02 * ar * lisse(.004, -.012, np.maximum(ax - .33, np.abs(Z - .74) - .09))
    for yc in (AV, AR):
        d = np.sqrt((Y - yc) ** 2 + (Z - RR) ** 2); f = f - .016 * lat * np.exp(-((d - .425) / .035) ** 2); f = np.where(ax > .5, smax(f, .392 - d, .012), f)
    return f, S, Q, W
PORTE = spline([(-.80, .40), (-.845, .62), (-.835, .98), (-.70, 1.13), (-.42, 1.30), (-.13, 1.435), (.12, 1.485), (.36, 1.495), (.392, 1.42), (.395, 1.0), (.395, .62), (.385, .40), (.33, .365), (-.70, .365)], 8)
PORTE2 = spline([(.41, .40), (.405, 1.0), (.405, 1.44), (.46, 1.495), (.80, 1.488), (1.12, 1.44), (1.26, 1.30), (1.24, 1.02), (1.06, .82), (.93, .62), (.90, .42), (.86, .365), (.46, .365)], 8)
def zones(V):
    x, y, z = V.T; ax = np.abs(x); W = np.interp(z, ZW, WW); S = poly2d(COTE, y, z); av = y < -1.45; ar = y > 1.6; lat = ax > W - .13
    A = {}; bel = 1.015 + .035 * (y + .8); vit = np.maximum.reduce([S + .085, bel - z, y - 1.52 + .55 * (z - 1.1), -.74 - y]); pil = np.minimum(np.abs(y - .40) - .038, np.abs(y - 1.235) - .022); v1 = np.where(lat, np.maximum(vit, -pil), 1)
    v2 = np.where((y < .1) & (S > -.075), np.maximum.reduce([ax - (W - .075), 1.10 - z, z - 1.448]), 1); v3 = np.where((y > 1.45) & (S > -.075), np.maximum.reduce([ax - (W - .12), 1.16 - z, z - 1.40]), 1)
    A['vitre'] = np.minimum.reduce([v1, v2, v3]); A['cadre'] = np.minimum.reduce([np.where(lat, vit - .016, 1), v2 - .02, v3 - .02]); A['toit'] = np.minimum(1.468 - z, np.where(lat, np.maximum.reduce([-(S + .085), 1.10 - z, y - 1.30]), 1))
    d = np.minimum(np.hypot(y - AV, z - RR), np.hypot(y - AR, z - RR)); A['plastique'] = np.minimum.reduce([np.where(ax > .5, d - .438, 1), z - .335, np.where(ar, z - .47, 1), np.where(av, np.maximum(z - .53, ax - .66), 1)])
    A['argent'] = np.minimum(np.where(av, np.maximum(np.abs(z - .295) - .04, ax - .50 + (z - .25)), 1), np.where((ax > .7) & (np.abs(y - .05) < .8), np.abs(z - .375 - .02 * y) - .009, 1)); A['argent'] = np.minimum(A['argent'], np.where(ar, np.maximum(np.abs(z - .31) - .035, ax - .45), 1))
    zc = .735 + .10 * np.maximum(ax - .1, 0); A['grille'] = np.where(av, np.minimum(np.maximum(ax - .50, np.abs(z - zc) - .058), np.maximum(ax - .60 + .25 * np.abs(z - .42), np.abs(z - .425) - .082)), 1)
    lo = np.clip((ax - .44) / .36, 0, 1); ph = np.maximum.reduce([.44 - ax, np.abs(z - (.785 + .055 * lo)) - (.045 + .028 * lo), y + 1.66 + .0 * z]); A['phare'] = np.where(av & (S > -.05) | (av & lat), ph, 1); A['drl'] = np.where(av, np.minimum(np.maximum(ph + .006, z - (.755 + .02 * lo)), np.maximum(np.abs(np.hypot((ax - .70) / 1, (z - .47) / 1.35) - .075) - .008, .70 - ax)), 1)
    fe = np.maximum.reduce([.42 - ax, np.abs(z - (.93 + .03 * lo)) - (.05 + .035 * lo), 1.66 - y]); A['feu'] = np.where(ar & (np.maximum(S, poly2d(PLAN, x, y)) > -.03), fe, 1); A['grille'] = np.minimum(A['grille'], 1)
    p1, p2 = np.abs(poly2d(PORTE, y, z)) - .0022, np.abs(poly2d(PORTE2, y, z)) - .0022; j = np.where((ax > .5) & (x < 0), p1, 1); j = np.minimum(j, np.where(ax > .5, p2, 1)); cap = np.where((y < -.98) & (z > .83) & (ax < .86), np.minimum(np.abs(ax - (.775 + .02 * (y + 1.5))) - .0022 + 0 * z, 1), 1); cap = np.minimum(cap, np.where((y < -1.7) & (ax < .78) & (z > .8), np.abs(z - .872 - .02 * ax) - .0022, 1)); hay = np.where((y > 1.6), np.where((z > .58) & (z < 1.42), np.abs(ax - .66 + .14 * np.maximum(z - 1.0, 0)) - .0022, np.where(ax < .66, np.abs(z - .58) - .0022, 1)), 1); A['joint'] = np.where(A['cadre'] > .001, np.minimum.reduce([j, cap, hay]), 1)
    return A
def roue(nom, x, y, parent):
    p = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(p); p.location = (x, y, RR); p.parent = parent; s = 1 if x > 0 else -1; w = .105
    prof = [(-w + .02, .225), (-w, .25), (-w - .004, .285), (-w + .012, .318), (-w + .03, .331)]; bande = []
    for c in (-.062, -.021, .021, .062): bande += [(c - .017, .335), (c - .0165, .335), (c + .0165, .335), (c + .017, .335), (c + .018, .327), (c + .0225, .327)]
    tour(nom + '_pneu', [(a * s, b) for a, b in prof + bande[:-2] + [(-a, b) for a, b in prof[::-1]]], mat('pneu', (.012, .012, .013), .85, spec=.25), parent=p)
    al, no = mat('alu', (.62, .63, .65), .22, 1.), mat('jante_noire', (.015, .015, .016), .3, .3)
    tour(nom + '_jante', [(.09 * s, .232), (.098 * s, .228), (.092 * s, .214), (.03 * s, .205), (-.08 * s, .2)], al, parent=p); tour(nom + '_fond', [(-.02 * s, .0), (-.02 * s, .205)], mat('frein', (.12, .12, .125), .4, .8), parent=p, n=40)
    for i in range(5):
        a = 2 * math.pi * i / 5
        for e in (-1, 1):
            b = a + e * .16; V = []
            for r, l, ep, dx in ((.03, .021, .03, .055), (.12, .014, .024, .07), (.215, .019, .02, .088)):
                an = a + e * (.10 + .95 * r); c = np.array([0, math.cos(an) * r, math.sin(an) * r]); t = np.array([0, -math.sin(an), math.cos(an)])
                V += [c + t * l + [(dx - ep) * s, 0, 0], c - t * l + [(dx - ep) * s, 0, 0], c - t * l * .75 + [dx * s, 0, 0], c + t * l * .75 + [dx * s, 0, 0]]
            F = [[k * 4 + q, k * 4 + (q + 1) % 4, k * 4 + 4 + (q + 1) % 4, k * 4 + 4 + q] for k in range(2) for q in range(4)]; o = objet(nom + '_br', V, F, al); o.parent = p; o.data.materials.append(no); [setattr(f, 'material_index', 1) for i2, f in enumerate(o.data.polygons) if i2 % 4 != 2]; angle(o, .5)
    tour(nom + '_moyeu', [(.078 * s, 0), (.076 * s, .02), (.066 * s, .045), (.02 * s, .05)], no, parent=p, n=32)
def construire():
    R = bpy.data.objects.new('voiture', None); bpy.context.scene.collection.objects.link(R); cache = os.path.join(CACHE, 'voiture.npz')
    if not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(__file__):
        pas, org, X, Y, Z = champs(); f, *_ = corps(X, Y, Z); coque = np.maximum(f, -(f + .055)); yz = np.meshgrid(Y.ravel(), Z.ravel(), indexing='ij'); D = poly2d(PORTE, *yz)[None].astype(np.float32); D = np.maximum(D, .5 - X)
        D1 = {}; 
        for n, g in (('corps', np.maximum(coque, -(D - .0035))), ('porte', np.maximum(coque, D + .0035))):
            V, T, N = cubes(np.asarray(g, np.float32), org, pas); D1.update({n + 'V': V, n + 'T': T, n + 'N': N}); [D1.__setitem__(n + '_' + k, a) for k, a in zones(V).items()]
        np.savez(cache, **D1)
    d = np.load(cache); pm = peinture(); O = {}
    for n in ('corps', 'porte'):
        o = O[n] = objet('voiture_' + n, d[n + 'V'], d[n + 'T'], pm, d[n + 'N']); o.parent = R
        for k in d.files:
            if k.startswith(n + '_'): attribut(o, k[len(n) + 1:], d[k])
    ch = np.array([.84, -.80, 0]); O['porte'].data.transform(Matrix.Translation(-Vector(ch))); O['porte'].location = ch
    P = O['porte']; no, pl, cu, ch_ = mat('noir_brillant', (.006, .006, .007), .15, coat=1), mat('plastique', (.02, .02, .021), .6), mat('siege', (.035, .033, .032), .75), mat('chrome', (.7, .7, .72), .12, 1.)
    def sur(p, *a, **k): o = boite(*a, **k); o.parent = p; o.location = Vector(o.location) - (Vector(ch) if p is P else Vector()); return o
    for s in (1, -1):
        p = P if s > 0 else R
        sur(p, 'retro', (.20, .11, .145), (s * .985, -.66, 1.10), no, .05, (0, 0, s * .12), seg=5); sur(p, 'retro_miroir', (.155, .01, .10), (s * .985, -.602, 1.10), ch_, .004, (0, 0, s * .12)); sur(p, 'retro_pied', (.12, .06, .035), (s * .885, -.665, 1.055), no, .012)
        peint = bpy.data.materials.get('poignee') or mat('poignee', (.80, .115, .003), .3, .35, coat=1); sur(p, 'poignee', (.022, .19, .028), (s * .899, .24, .875), peint, .01); sur(R, 'poignee', (.022, .19, .028), (s * .902, 1.06, .905), peint, .01)
        rail = sur(R, 'rail', (.026, 1.15, .03), (s * .565, .72, 1.545), ch_, .009)
        for y in (AV, AR): roue(f'roue_{"av" if y < 0 else "ar"}_{"g" if s > 0 else "d"}', s * .785, y, R); q = tour('puits', [(s * .50, .0), (s * .50, .40), (s * .84, .398)], mat('puits', (.004, .004, .004), .95, spec=.1), parent=R, n=40); q.location = (0, y, RR); [setattr(v, 'co', (v.co.x, v.co.y, max(v.co.z, -.08))) for v in q.data.vertices]
        # optiques : lentilles derrière la glace du phare
        for k, xx in enumerate((.60, .70)): q = tour('lentille', [(-.02, .034), (-.028, .03), (-.034, .018), (-.036, 0)], mat('lentille', (.8, .9, 1), .05, e=2.2), 'X', 28, R); q.location = (s * xx, -1.93 + k * .075, .806 + k * .012); q.rotation_euler = (0, 0, math.pi / 2 - s * .4)
        # sièges
        for y, dx in ((-.12, .37), (.78, .37)):
            for nom, dm, lo, ro in (('assise', (.50, .52, .16), (s * dx, y, .50), (-.08, 0, 0)), ('dossier', (.48, .15, .66), (s * dx, y + .33, .85), (-.22, 0, 0)), ('tete', (.25, .09, .17), (s * dx, y + .43, 1.26), (-.15, 0, 0))): sur(R, nom, dm, lo, cu, .055, ro, seg=5)
    for i, zc in enumerate((.70, .735, .77)): sur(R, 'lame', (.92, .012, .010), (0, -1.985, zc), ch_ if i == 1 else pl, .003)
    for zc in (.385, .425, .465): sur(R, 'lame', (1.02, .012, .008), (0, -1.985, zc), pl, .003)
    sur(R, 'plancher', (1.5, 2.6, .06), (0, .2, .33), pl, .01); sur(R, 'tableau', (1.42, .34, .24), (0, -.72, .92), pl, .07, seg=5); sur(R, 'ecran', (.24, .02, .13), (0, -.55, 1.0), mat('ecran', (.05, .12, .2), .1, e=.7, ec=(.2, .5, .9)), .008, (-.2, 0, 0)); sur(R, 'console', (.22, .9, .22), (0, -.2, .48), pl, .04)
    v = tour('volant', [(math.cos(a) * .017, .185 + math.sin(a) * .017) for a in np.linspace(0, 2 * np.pi, 13)], mat('cuir', (.015, .015, .015), .5), 'X', 48, R); v.location = (.37, -.47, .95); v.rotation_euler = (0, .42, math.pi / 2); sur(R, 'volant_c', (.30, .035, .07), (.37, -.485, .945), pl, .015, (-.42, 0, 0))
    sur(P, 'garniture', (.05, .98, .50), (.79, -.24, .70), pl, .02); sur(P, 'accoudoir', (.09, .42, .05), (.745, -.12, .82), cu, .02)
    return R, P
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); R, P = construire(); P.rotation_euler = (0, 0, 0)
    apercu(sys.argv[-1], [((4.4, -5.6, 1.5), (0, -.1, .72), 60), ((7.2, 0.1, 1.0), (0, 0, .75), 55), ((3.6, 5.6, 1.9), (0, 0, .72), 60)])
    P.rotation_euler = (0, 0, 1.0); s = bpy.context.scene; s.render.filepath = sys.argv[-1] + '_3.png'; s.camera.location = (5, -2.6, 1.6); s.camera.rotation_euler = (Vector((.3, -.1, .8)) - s.camera.location).to_track_quat('-Z', 'Y').to_euler(); bpy.ops.render.render(write_still=True)
