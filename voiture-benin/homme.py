# L'homme : corps issu de nos personnages (données MakeHuman CC0), chemise de laine à carreaux bleus ouverte sur un t-shirt blanc.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
SRC = os.path.join(ICI, '..', 'ville', 'web', 'assets')
def M(N, L, op, a, b=None, c=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def carreaux():
    m = bpy.data.materials.new('chemise'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .92; b.inputs['Sheen Weight'].default_value = .5; b.inputs['Sheen Roughness'].default_value = .4; b.inputs['Specular IOR Level'].default_value = .15
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'repos'; s = N.new('ShaderNodeSeparateXYZ'); L.new(a.outputs['Vector'], s.inputs[0]); x, y, z = s.outputs; no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 260; L.new(a.outputs['Vector'], no.inputs[0])
    def bande(c, pas, centre, larg): f = M(N, L, 'FRACT', M(N, L, 'DIVIDE', M(N, L, 'ADD', c, 5.0), pas)); d = M(N, L, 'ABSOLUTE', M(N, L, 'SUBTRACT', f, centre)); return M(N, L, 'SMOOTH_MIN', 1.0, M(N, L, 'MAXIMUM', 0.0, M(N, L, 'MULTIPLY', M(N, L, 'SUBTRACT', larg, d), 60.0)), .001)
    h = M(N, L, 'ADD', x, M(N, L, 'MULTIPLY', y, .35)); P = .115; fin = M(N, L, 'GREATER_THAN', M(N, L, 'FRACT', M(N, L, 'MULTIPLY', M(N, L, 'ADD', M(N, L, 'ADD', x, z), y), 420.0)), .5)
    def mix(f, A, B): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f, n.inputs[0]); [n.inputs[i].__setattr__('default_value', (*v, 1)) if isinstance(v, tuple) else L.new(v, n.inputs[i]) for i, v in ((6, A), (7, B))]; return n.outputs[2]
    c = (.012, .030, .095); c = mix(M(N, L, 'MULTIPLY', bande(h, P, .25, .13), .62), c, (.045, .16, .42)); c = mix(M(N, L, 'MULTIPLY', bande(z, P, .25, .13), .62), c, (.045, .16, .42)); c = mix(M(N, L, 'MULTIPLY', bande(h, P, .72, .085), .75), c, (.72, .72, .68)); c = mix(M(N, L, 'MULTIPLY', bande(z, P, .72, .085), .75), c, (.72, .72, .68)); c = mix(M(N, L, 'MULTIPLY', bande(h, P, .50, .02), .85), c, (.62, .22, .03)); c = mix(M(N, L, 'MULTIPLY', bande(z, P, .50, .02), .85), c, (.62, .22, .03))
    ouv = M(N, L, 'ADD', .030, M(N, L, 'MULTIPLY', M(N, L, 'MAXIMUM', 0.0, M(N, L, 'SUBTRACT', z, 1.0)), .13)); bord = M(N, L, 'SUBTRACT', M(N, L, 'ABSOLUTE', x), ouv); av = M(N, L, 'LESS_THAN', y, 0.02); blanc = M(N, L, 'MULTIPLY', av, M(N, L, 'LESS_THAN', bord, 0.0)); omb = M(N, L, 'MULTIPLY', av, M(N, L, 'MULTIPLY', M(N, L, 'LESS_THAN', bord, 0.0), M(N, L, 'GREATER_THAN', bord, -.012))); c = mix(blanc, c, (.78, .78, .76)); c = mix(M(N, L, 'MULTIPLY', omb, .75), c, (.03, .03, .035)); L.new(c, b.inputs['Base Color'])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .004; w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 22; L.new(a.outputs['Vector'], w.inputs[0]); L.new(M(N, L, 'ADD', M(N, L, 'MULTIPLY', no.outputs[0], .35), M(N, L, 'ADD', M(N, L, 'MULTIPLY', w.outputs[0], 2.0), M(N, L, 'MULTIPLY', bord, 0.0))), bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal']); return m
def tissu(nom, col):
    m = mat(nom, col, .9, spec=.2); N, L = m.node_tree.nodes, m.node_tree.links; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'repos'; n, k = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 3; k.inputs['Scale'].default_value = 600; [L.new(a.outputs['Vector'], q.inputs['Vector']) for q in (n, k)]; s = N.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; s.inputs[1].default_value = .08; L.new(k.outputs[0], s.inputs[0]); L.new(n.outputs[0], s.inputs[2]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .02; L.new(s.outputs[0], b.inputs['Height']); L.new(b.outputs[0], N['Principled BSDF'].inputs['Normal']); return m
def construire(teint='mat', cheveux='meche', haut='veste', bas=(.05, .06, .10), couleur=None, prefixe='homme', chaussures=(.10, .07, .05), fichier='homme'):
    av = set(bpy.data.objects); ac = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, fichier + '.glb')); nv = [o for o in bpy.data.objects if o not in av]; ar = next(o for o in nv if o.type == 'ARMATURE'); ar.name = prefixe; ar.rotation_mode = 'XYZ'; im = bpy.data.images.load(os.path.join(SRC, f'{fichier}_peau_{teint}.jpg')); R = {'os': ar, 'actions': {}, 'objets': []}
    for a in bpy.data.actions:
        if a not in ac: R['actions'][next((k for k in ('marche', 'course', 'repos', 'salut') if k in a.name), a.name)] = a
    if ar.animation_data: [ar.animation_data.nla_tracks.remove(t) for t in list(ar.animation_data.nla_tracks)]; ar.animation_data.action = None
    for o in nv:
        if o.type != 'MESH': continue
        n = o.name.split('.')[0].replace(fichier + '_', ''); g = True
        if n.startswith('coif'): g = n.startswith('coif_' + cheveux)
        elif n == 'tresses': g = cheveux == 'tresses'
        elif n.startswith('haut_'): g = n == 'haut_' + haut
        elif n.startswith('bas_'): g = n == 'bas_jean'
        elif n.startswith('pieds_'): g = n.startswith('pieds_bottes')
        elif n.startswith('acc_'): g = False
        elif n in ('peau_torse', 'peau_bassin', 'peau_jambes'): g = False
        elif n == 'peau_brashaut': g = haut in ('tshirt', 'debardeur')
        elif not n.startswith(('peau', 'yeux', 'l-', 'r-', 'lower', 'upper', 'tongue')): g = False
        if not g: bpy.data.objects.remove(o); continue
        R['objets'].append(o); o['nom'] = n; me = o.data; v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); me.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v); ma = me.materials[0]
        if n == 'haut_veste' and couleur is None: me.materials[0] = carreaux(); continue
        nt = ma.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); tex = next((x for x in nt.nodes if x.type == 'TEX_IMAGE'), None)
        if n.startswith('peau'): tex.image = im; b.inputs['Roughness'].default_value = .46; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.012, .004, .002); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .0006; bu.inputs['Strength'].default_value = .5; q = nt.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 420; nt.links.new(q.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal']); continue
        if n == 'haut_tshirt' and couleur: me.materials[0] = tissu('uni', couleur); continue
        t = {'c': (.022, .013, .008) if cheveux != 'gris' else (.3, .3, .3), 'b': bas, 'p': chaussures, 'h': couleur}.get(n[0] if n[0] != 't' else 'c')
        if t and tex and n[0] in 'cbpht': x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*[min(1, k * 1.5) for k in t], 1); nt.links.new(tex.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    return R
def jouer(R, clip, t):
    """applique une image d'une animation (t en secondes, en boucle)"""
    ar, a = R['os'], R['actions'][clip]; ad = ar.animation_data or ar.animation_data_create(); ad.action = a
    if hasattr(ad, 'action_slot') and a.slots: ad.action_slot = a.slots[0]
    f0, f1 = a.frame_range; f = f0 + (t * 24 * 1.0) % (f1 - f0); s = bpy.context.scene; ar.pose.apply_pose_from_action(a, evaluation_time=f); ad.action = None
def orienter(ar, nom, d):
    """tourne un os vers une direction (repère du personnage : x gauche, -y devant, z haut)"""
    bpy.context.view_layer.update(); p = ar.pose.bones[nom]; c = next((k for k in p.children), None); e = ((c.head if c else p.tail) - p.head).normalized(); q = e.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4(); T = Matrix.Translation(p.head); p.matrix = T @ q @ T.inverted() @ p.matrix
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); R = construire(); print('CLIPS', {k: tuple(a.frame_range) for k, a in R['actions'].items()}, [o['nom'] for o in R['objets']], R['os'].matrix_world); jouer(R, 'course' if os.environ.get('POSE') else 'repos', float(os.environ.get('POSE', .2)))
    apercu(sys.argv[-1], [((1.3, -4.4, 1.3), (0, 0, .92), 60), ((.4, -1.35, 1.62), (0, 0, 1.55), 60)])
