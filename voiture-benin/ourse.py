# Ours polaire : corps en champs de distance, squelette, poids calculés, pelage en brins. Avant = -Y.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
def cone(X, Y, Z, a, b, ra, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; h = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt((X - a[0] - h * d[0]) ** 2 + (Y - a[1] - h * d[1]) ** 2 + (Z - a[2] - h * d[2]) ** 2) - (ra + (rb - ra) * h)
def ell(X, Y, Z, c, r, rx=0.):
    y, z = Y - c[1], Z - c[2]; y, z = y * math.cos(rx) + z * math.sin(rx), -y * math.sin(rx) + z * math.cos(rx); k = np.sqrt(((X - c[0]) / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); return (k - 1) * min(r)
# articulations (x, y, z)
J = dict(bassin=(0, .72, .98), dos=(0, .10, .98), garrot=(0, -.48, 1.02), cou=(0, -.98, 1.13), tete=(0, -1.27, 1.19), nez=(0, -1.72, 1.02))
for s, k in ((1, 'g'), (-1, 'd')): J.update({'ep_' + k: (s * .24, -.50, .92), 'co_' + k: (s * .27, -.42, .55), 'po_' + k: (s * .27, -.50, .17), 'do_' + k: (s * .27, -.70, .07), 'ha_' + k: (s * .22, .72, .88), 'ge_' + k: (s * .28, .52, .52), 'ch_' + k: (s * .27, .80, .23), 'or_' + k: (s * .27, .56, .07)})
OS = [('bassin', 'bassin', 'dos', None), ('dos', 'dos', 'garrot', 'bassin'), ('cou', 'garrot', 'cou', 'dos'), ('tete', 'cou', 'nez', 'cou')] + [(n + k, a + k, b + k, p + k if p.endswith('_') else p) for k in 'gd' for n, a, b, p in (('bras_', 'ep_', 'co_', 'dos'), ('avant_', 'co_', 'po_', 'bras_'), ('patte_', 'po_', 'do_', 'avant_'), ('cuisse_', 'ha_', 'ge_', 'bassin'), ('jambe_', 'ge_', 'ch_', 'cuisse_'), ('pied_', 'ch_', 'or_', 'jambe_'))]
def champ(X, Y, Z):
    ax = np.abs(X); f = cone(X, Y, Z, (0, .66, .92), (0, .05, .88), .43, .455); f = smin(f, cone(X, Y, Z, (0, .05, .88), (0, -.46, .95), .455, .40), .15); f = smin(f, cone(X, Y, Z, (0, -.40, 1.04), (0, -1.02, 1.13), .33, .215), .16)
    f = smin(f, ell(X, Y, Z, (0, -1.25, 1.19), (.165, .23, .165), .15), .09); f = smin(f, cone(ax, Y, Z, (.06, -1.22, 1.12), (.035, -1.40, 1.09), .105, .08), .07); f = smin(f, cone(X, Y, Z, (0, -1.36, 1.135), (0, -1.655, 1.055), .098, .064), .055); f = smin(f, ell(X, Y, Z, (0, -1.60, 1.01), (.052, .10, .035), .22), .03)
    f = smin(f, np.abs(ell(ax, Y, Z, (.128, -1.155, 1.345), (.052, .030, .056))) - .008, .03); f = smax(f, -ell(ax, Y, Z, (.078, -1.452, 1.205), (.022, .022, .020)), .014)      # oreilles, orbites
    a = cone(ax, Y, Z, (.22, -.48, .95), (.265, -.42, .55), .235, .150); a = smin(a, cone(ax, Y, Z, (.265, -.42, .55), (.27, -.49, .17), .150, .118), .07); a = smin(a, ell(ax, Y, Z, (.27, -.615, .085), (.132, .205, .088)), .07)
    b = cone(ax, Y, Z, (.19, .70, .88), (.27, .52, .52), .335, .190); b = smin(b, cone(ax, Y, Z, (.27, .52, .52), (.27, .78, .22), .185, .112), .09); b = smin(b, ell(ax, Y, Z, (.27, .635, .085), (.128, .235, .085)), .07); f = smin(f, smin(a, b, .02), .10)
    f = smin(f, ell(X, Y, Z, (0, 1.07, .98), (.07, .09, .10)), .06); return smax(f, -Z + .002, .02)
def bosses(V, q, amp): return sum(np.sin(V @ np.array(d) * q * m + p) for d, m, p in (((1, .3, .5), 1, 0), ((-.4, 1, .2), 1.3, 1), ((.2, -.5, 1), 1.7, 2), ((.7, .7, -.4), 2.1, 4))) * amp / 4
def pelage(o, V, T, N, L, den, m, n):
    """brins peignés vers l'arrière et vers le bas, accrochés à la peau (ils suivent le squelette)"""
    g = np.random.default_rng(5); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; nf = np.cross(b - a, c - a); A = np.linalg.norm(nf, axis=1) * den[T].min(1); t = g.choice(len(T), n, p=A / A.sum()); u, v = g.random(n), g.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    B = np.c_[1 - u - v, u, v]; P = (V[T[t]] * B[:, :, None]).sum(1); Q = (N[T[t]] * B[:, :, None]).sum(1); Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-9
    if (Q * (P - [0, 0, .8])).sum(1).mean() < 0: Q = -Q
    D = np.stack([.10 * np.sin(P[:, 1] * 5 + P[:, 2] * 4), np.full(n, 1.), -.55 - .8 * lisse(1.0, .5, P[:, 2])], 1); D[:, 0] += .35 * np.sign(P[:, 0]) * lisse(.1, .4, np.abs(P[:, 0]))
    meche = np.floor(P / .030); h = np.sin(meche @ np.array([12.99, 78.23, 37.72])) * 43758.5; h2 = np.sin(meche @ np.array([39.3, 11.1, 83.2])) * 24634.6; h, h2 = h - np.floor(h) - .5, h2 - np.floor(h2) - .5
    D += np.stack([h * .75, h2 * .4, (h + h2) * .5], 1) + g.normal(0, .16, (n, 3)); D -= (D * Q).sum(1)[:, None] * Q; D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; l = (L[T[t]] * B).sum(1) * .088 * g.uniform(.65, 1.2, n) * (1 + h * .3); lev = (.42 + h2 * .35)[:, None]
    K = 5; X = np.zeros((n, K, 3)); s = np.linspace(0, 1, K)
    for k in range(K): X[:, k] = P - Q * .002 + l[:, None] * (D * s[k] ** 1.15 + Q * lev * (s[k] - .55 * s[k] ** 2)) + g.normal(0, .0016, (n, 3)) * s[k] + np.array([0, 0, -.10]) * l[:, None] * s[k] ** 2
    # atlas : un petit triangle UV par face, pour l'accrochage à la surface
    me = o.data; R = int(np.ceil(np.sqrt(len(T)))); ij = np.stack([np.arange(len(T)) % R, np.arange(len(T)) // R], 1); co = np.array([[.1, .1], [.8, .1], [.1, .8]]); uv = me.uv_layers.new(name='attache'); uv.data.foreach_set('uv', ((ij[:, None] + co[None]) / R).astype(np.float32).ravel()); me.attributes.new('rest_position', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V.astype(np.float32).ravel())
    cu = bpy.data.hair_curves.new('pelage'); cu.add_curves([K] * n); cu.attributes['position'].data.foreach_set('vector', X.astype(np.float32).ravel()); r = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.tile(.00052 * (1 - s ** 1.6 * .85), n).astype(np.float32))
    cu.surface = o; cu.surface_uv_map = 'attache'; cu.attributes.new('surface_uv_coordinate', 'FLOAT2', 'CURVE').data.foreach_set('vector', ((ij[t] + (co[None] * B[:, :, None]).sum(1)) / R).astype(np.float32).ravel()); cu.materials.append(m); h_ = bpy.data.objects.new('pelage', cu); bpy.context.scene.collection.objects.link(h_); h_.parent = o
    G = bpy.data.node_groups.new('suivre', 'GeometryNodeTree'); G.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); G.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); i, d_, q = G.nodes.new('NodeGroupInput'), G.nodes.new('GeometryNodeDeformCurvesOnSurface'), G.nodes.new('NodeGroupOutput'); G.links.new(i.outputs[0], d_.inputs[0]); G.links.new(d_.outputs[0], q.inputs[0]); h_.modifiers.new('suivre', 'NODES').node_group = G
def poser(ar, rot, bas=0., tangage=0.):
    """rot : {os: (rx, ry, rz)} autour des axes du corps"""
    from mathutils import Euler
    for pb in ar.pose.bones: B = pb.bone.matrix_local.to_3x3(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (B.inverted() @ Euler(rot.get(pb.name, (0, 0, 0))).to_matrix() @ B).to_quaternion()
    b = ar.pose.bones['bassin']; b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, bas))
def allure(ph, galop=0.):
    """marche (galop=0) ou course (galop=1) ; ph = nombre de foulées"""
    R = {}; w = 2 * math.pi; amp = .36 + .34 * galop
    for k, d1, d2 in (('g', .0, .25), ('d', .5, .75)):
        a, b = ph + (d1 * (1 - galop) + galop * (.0 if k == 'g' else .12)), ph + (d2 * (1 - galop) + galop * (.5 if k == 'g' else .62)); sw = lambda p: max(0, math.cos(w * p))
        c = amp * math.sin(w * a); R['cuisse_' + k] = (-c, 0, 0); R['jambe_' + k] = ((.62 + .3 * galop) * sw(a) + .05, 0, 0); R['pied_' + k] = (-.45 * sw(a) + .2 * c, 0, 0); c = amp * math.sin(w * b); R['bras_' + k] = (-c, 0, 0); R['avant_' + k] = (-(.72 + .4 * galop) * sw(b), 0, 0); R['patte_' + k] = (.75 * sw(b) + .15 * c, 0, 0)
    t = galop * .16 * math.sin(w * ph); R['bassin'] = (t * .7, 0, .035 * math.sin(w * ph)); R['dos'] = (-t * 1.4, 0, -.05 * math.sin(w * ph)); R['cou'] = (.06 * math.sin(2 * w * ph) - t * .5 + .06, 0, .03 * math.sin(w * ph)); R['tete'] = (-.06 * math.sin(2 * w * ph + .6), 0, 0); return R, .015 * math.sin(2 * w * ph) * (1 - galop) + galop * .07 * math.sin(w * ph + 1)
def construire(poils=True, rendu=330000):
    cache = os.path.join(CACHE, 'ourse.npz')
    if not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(__file__):
        pas = .014; x, y, z = np.arange(-.62, .625, pas), np.arange(-1.85, 1.25, pas), np.arange(-.04, 1.52, pas); f = champ(*np.meshgrid(x.astype(np.float32), y.astype(np.float32), z.astype(np.float32), indexing='ij', sparse=True)); V, T, N = cubes(f, (x[0], y[0], z[0]), pas); D = {}
        for n, a, b, p in OS:      # poids : proximité de chaque os, limitée au bon côté
            a, b = np.array(J[a]), np.array(J[b]); d = b - a; h = np.clip((V - a) @ d / (d @ d), 0, 1); r = np.linalg.norm(V - a - h[:, None] * d, axis=1); w = 1 / (r + .02) ** 6
            if n[-2:] in ('_g', '_d'): s = 1 if n[-1] == 'g' else -1; w = w * lisse(-.02, .10, V[:, 0] * s) * (lisse(1.0, .72, V[:, 2]) if n.startswith(('bras', 'cuisse')) else 1)
            D[n] = w
        t = sum(D.values()); np.savez(cache, V=V, T=T, N=N, **{'w_' + k: w / t for k, w in D.items()})
    d = np.load(cache); V, N = d['V'], d['N']
    peau = mat('ours_peau', (.42, .37, .30), .8); o = objet('ours', V, d['T'], peau, None); ax = np.abs(V[:, 0])
    m = bpy.data.materials.new('pelage'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Subsurface Weight'].default_value = 0; h = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.40, .34, .25, 1); r.color_ramp.elements[1].color = (.88, .85, .77, 1); r.color_ramp.elements[1].position = .55; v = nt.nodes.new('ShaderNodeHueSaturation'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .78; mr.inputs['To Max'].default_value = 1.12; nt.links.new(h.outputs['Intercept'], r.inputs[0]); nt.links.new(h.outputs['Random'], mr.inputs[0]); nt.links.new(mr.outputs[0], v.inputs['Value']); nt.links.new(r.outputs[0], v.inputs['Color']); nt.links.new(v.outputs[0], b.inputs['Base Color']); o.data.materials.append(m)
    A = bpy.data.armatures.new('ours_os'); ar = bpy.data.objects.new('ours_os', A); bpy.context.scene.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode='EDIT')
    for n, a, c, p in OS: e = A.edit_bones.new(n); e.head, e.tail = J[a], J[c]; e.roll = 0; e.parent = A.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for n, *_ in OS:
        g = o.vertex_groups.new(name=n); w = d['w_' + n]
        for q in np.unique(np.round(w[w > .02], 2)): g.add(np.nonzero(np.round(w, 2) == q)[0].tolist(), float(q), 'REPLACE')
    # longueur du poil : courte sur le museau et les pattes, longue sous le cou, le ventre et l'arrière
    vis = lisse(-1.05, -1.30, V[:, 1]); L = .55 + .25 * lisse(.9, .5, V[:, 2]) - .42 * vis - .10 * lisse(-1.42, -1.58, V[:, 1]); L = np.where(V[:, 2] < .16, .28, L) + bosses(V, 9, .12); den = 1 + 2.2 * vis; q = V[:, 1] < -1.60; den[(np.hypot(V[:, 0] / .042, (V[:, 2] - 1.075) / .034) < 1) & (V[:, 1] < -1.655)] = 0; den[np.linalg.norm(np.c_[ax - .078, V[:, 1] + 1.452, V[:, 2] - 1.205], axis=1) < .020] = 0; den[V[:, 2] < .02] = 0
    for nom, w in (('poil_long', np.clip(L, .20 + .12 * lisse(-1.62, -1.40, V[:, 1]), 1)), ('poil_dens', den)):
        g = o.vertex_groups.new(name=nom); w = np.round(np.clip(w, 0, 1), 2); [g.add(np.nonzero(w == q)[0].tolist(), float(q), 'REPLACE') for q in np.unique(w)]
    mo = o.modifiers.new('os', 'ARMATURE'); mo.object = ar; o.parent = ar
    if poils: pelage(o, V, d['T'], N, L, den, m, int(rendu))
    # yeux, truffe, bouche, griffes : attachés aux os
    oeil, tr = mat('oeil', (.006, .004, .003), .04, spec=1., coat=1), mat('truffe', (.010, .009, .010), .32, spec=.7)
    def fixe(q, os_): mw = q.matrix_basis.copy(); q.parent = ar; q.parent_type = 'BONE'; q.parent_bone = os_; bo = A.bones[os_]; q.matrix_parent_inverse = (bo.matrix_local @ Matrix.Translation((0, bo.length, 0))).inverted(); return q
    def boule(nom, c, r, m_, os_, rx=0): bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, location=c, rotation=(rx, 0, 0)); q = bpy.context.object; q.name = nom; q.scale = r; q.data.materials.append(m_); [setattr(p, 'use_smooth', True) for p in q.data.polygons]; bpy.context.view_layer.update(); return fixe(q, os_)
    for s, k in ((1, 'g'), (-1, 'd')):
        boule('ours_oeil', (s * .075, -1.443, 1.204), (.0150, .0150, .0140), oeil, 'tete'); boule('ours_narine', (s * .017, -1.728, 1.078), (.009, .008, .012), mat('narine', (.001, .001, .001), .9, spec=0), 'tete')
        for i in range(5):
            for (px, py, os_) in ((s * (.27 + (i - 2) * .046), -.80 + abs(i - 2) * .018, 'patte_' + k), (s * (.27 + (i - 2) * .044), .425 + abs(i - 2) * .018, 'pied_' + k)): boule('griffe', (px, py, .045), (.009, .034, .012), mat('griffe', (.02, .017, .014), .35), os_, .35)
    boule('ours_truffe', (0, -1.695, 1.080), (.041, .036, .031), tr, 'tete', .2); boule('ours_bouche', (0, -1.625, 1.018), (.050, .085, .006), mat('bouche', (.012, .008, .008), .6), 'tete', .24)
    return ar, o
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); ar, o = construire(rendu=200000)
    if os.environ.get('POSE'): r, b = allure(float(os.environ['POSE']), float(os.environ.get('GALOP', 0))); poser(ar, r, b)
    apercu(sys.argv[-1], [((2.6, -4.3, 1.1), (0, -.35, .78), 55), ((.55, -3.6, 1.15), (0, -1.3, 1.08), 95), ((5.2, -.2, 1.0), (0, -.25, .75), 50)])
