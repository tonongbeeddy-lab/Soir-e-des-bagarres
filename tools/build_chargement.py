"""Pistolet et balle de l'écran de chargement, rendus de profil dans Blender (Cycles) sur fond transparent.  python3 tools/build_chargement.py SORTIE"""
import bpy, math, sys, bmesh
from mathutils import Vector
OUT = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def mat(n, c, m, r, grain=0):
    M = bpy.data.materials.new(n); M.use_nodes = True; N = M.node_tree.nodes; L = M.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r
    if grain: t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 900; k = N.new('ShaderNodeBump'); k.inputs['Strength'].default_value = grain; k.inputs['Distance'].default_value = .0006; L.new(t.outputs[0], k.inputs['Height']); L.new(k.outputs[0], b.inputs['Normal'])
    return M
acier, noir, poly, or_, cuivre, laiton = mat('acier', (.055, .057, .066), 1, .33, .05), mat('noir', (.02, .02, .023), 1, .38), mat('poly', (.006, .006, .007), 0, .5, .25), mat('or', (1, .62, .16), 1, .2), mat('cuivre', (.82, .36, .16), 1, .2), mat('laiton', (.86, .55, .18), 1, .22)
def prisme(nom, P, e, m, y=0, bev=.0016, seg=4):  # contour (x, z) épaissi en y
    me = bpy.data.meshes.new(nom); b = bmesh.new(); f = b.faces.new([b.verts.new((x, y - e / 2, z)) for x, z in P]); r = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0, e, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me)
    o = bpy.data.objects.new(nom, me); S.collection.objects.link(o); me.materials.append(m)
    if bev: d = o.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = seg; d.limit_method = 'ANGLE'; d.angle_limit = math.radians(28)
    for p in me.polygons: p.use_smooth = True
    n = o.modifiers.new('n', 'WEIGHTED_NORMAL'); n.keep_sharp = True; return o
def cyl(nom, r, l, p, m, axe='X', v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l, location=p, vertices=v, rotation=(0, math.pi / 2, 0) if axe == 'X' else (math.pi / 2, 0, 0)); o = bpy.context.object; o.name = nom; o.data.materials.append(m); d = o.modifiers.new('b', 'BEVEL'); d.width = min(r, l) * .12; d.segments = 3; d.limit_method = 'ANGLE'
    for q in o.data.polygons: q.use_smooth = True
    return o
def coupe(o, outil): d = o.modifiers.new('c', 'BOOLEAN'); d.operation = 'DIFFERENCE'; d.object = outil; d.solver = 'EXACT'; o.modifiers.move(len(o.modifiers) - 1, 0); outil.hide_render = True
def arc(cx, cz, r, a, b, n=10): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cz + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
# culasse
cu = prisme('culasse', [(-.098, .001), (.098, .001), (.1, .004), (.1, .021), (.094, .027), (-.09, .027), (-.098, .021)], .027, acier, bev=.003)
for i in range(8): x = -.088 + i * .0058; q = prisme(f's{i}', [(x, .003), (x + .0026, .003), (x + .0056, .0235), (x + .003, .0235)], .005, noir, y=-.0135, bev=0); coupe(cu, q)
for i in range(5): x = .064 + i * .0058; q = prisme(f'sa{i}', [(x, .003), (x + .0026, .003), (x + .0056, .0235), (x + .003, .0235)], .005, noir, y=-.0135, bev=0); coupe(cu, q)
coupe(cu, prisme('fen', [(.004, .0135), (.043, .0135), (.043, .04), (.004, .04)], .05, noir, y=-.02, bev=0))
cyl('canon_fen', .0088, .046, (.0235, 0, .0155), or_); cyl('canon', .0074, .05, (.0785, 0, .0135), or_); cyl('ame', .0045, .002, (.1034, 0, .0135), noir)
prisme('mire', [(.083, .026), (.092, .026), (.088, .0318), (.084, .0318)], .0035, noir, bev=.0005); prisme('hausse', [(-.09, .026), (-.076, .026), (-.079, .0325), (-.088, .0325)], .017, noir, bev=.0007)
# carcasse, pontet, crosse
car = prisme('carcasse', [(-.099, .0005), (.093, .0005), (.093, -.013), (.088, -.0165), (.032, -.0185), (.0, -.021), (-.028, -.023), (-.035, -.034), (-.052, -.104), (-.057, -.112), (-.098, -.112), (-.101, -.105), (-.087, -.046), (-.0905, -.026), (-.104, -.0125), (-.112, -.004), (-.109, .0005)], .0255, poly, bev=.0045, seg=6)
ext = [(.034, -.0165)] + arc(.022, -.040, .0125, 20, -90) + arc(-.012, -.0405, .012, -90, -150, 5) + [(-.033, -.030), (-.031, -.0225)]; inn = [(-.026, -.0225), (-.024, -.034)] + arc(-.011, -.038, .0095, -150, -90, 5) + arc(.0205, -.038, .0095, -90, 15) + [(.0285, -.0165)]
prisme('pontet', ext + inn, .010, poly, bev=.0016); prisme('detente', [(.004, -.018), (.011, -.018), (.0095, -.027), (.0045, -.0372), (.0012, -.0365), (.0035, -.028)], .0065, or_, bev=.0012)
prisme('rail', [(.046, -.0155), (.086, -.0150), (.086, -.0195), (.046, -.0205)], .017, poly, bev=.0008)
for i in range(4): coupe(bpy.data.objects['rail'], prisme(f'r{i}', [(.051 + i * .0088, -.017), (.0545 + i * .0088, -.017), (.0545 + i * .0088, -.03), (.051 + i * .0088, -.03)], .1, noir, bev=0))
pl = prisme('plaquette', [(-.0405, -.031), (-.056, -.099), (-.0935, -.099), (-.080, -.045), (-.082, -.031)], .0305, noir, bev=.003)
for i in range(9): z = -.040 - i * .0064; x = -.044 - i * .00148; q = prisme(f'g{i}', [(x, z), (x - .036, z - .0015), (x - .036, z - .0040), (x, z - .0025)], .0315, poly, bev=.0006)
prisme('chargeur', [(-.055, -.111), (-.0995, -.111), (-.102, -.1185), (-.056, -.1185)], .027, noir, bev=.0025)
prisme('arretoir', [(-.022, -.0035), (.012, -.0035), (.013, -.0068), (-.021, -.0078)], .0285, acier, bev=.0008); cyl('axe', .0032, .0278, (.020, 0, -.0095), acier, 'Y', 32); prisme('chien', [(-.099, .004), (-.108, .017), (-.1035, .0195), (-.096, .012)], .008, acier, bev=.001)
cyl('poussoir', .0036, .0285, (-.0365, 0, -.0265), acier, 'Y', 32)
arme = [o for o in S.objects]
# balle : ogive en cuivre
P = [(0, 0), (.0, .0040), (.0008, .0045), (.0095, .0045)] + [(.0095 + .0085 * t, .0045 * math.sqrt(max(0, 1 - t ** 2.1))) for t in [i / 14 for i in range(1, 15)]]
me = bpy.data.meshes.new('balle'); b = bmesh.new(); V = [b.verts.new((x, 0, r)) for x, r in P]; E = [b.edges.new((V[i], V[i + 1])) for i in range(len(V) - 1)]; bmesh.ops.spin(b, geom=V + E, cent=(0, 0, 0), axis=(1, 0, 0), dvec=(0, 0, 0), angle=math.tau, steps=64); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); ba = bpy.data.objects.new('balle', me); S.collection.objects.link(ba); me.materials.append(cuivre)
for p in me.polygons: p.use_smooth = True
# lumière : studio, avec le ciel violet et orange du logo dans les reflets
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .035, .07, 1)
def lampe(p, c, e, t, t2=None):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = c; L.shape = 'RECTANGLE'; L.size = t; L.size_y = t2 or t; o = bpy.data.objects.new('l', L); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
lampe((.05, -.35, .42), (1, .93, .82), 6, .5, .12); lampe((-.45, -.25, .1), (1, .45, .75), 5, .25); lampe((.5, -.2, -.05), (1, .62, .2), 6, .3); lampe((0, .3, .35), (.6, .45, 1), 8, .5); lampe((0, -.6, -.1), (1, .9, .85), .7, .8)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; co = bpy.data.objects.new('c', c); co.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(co); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = False; S.render.film_transparent = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35; S.render.image_settings.color_mode = 'RGBA'
def rendu(n, cx, cz, larg, W, H, montre):
    for o in S.objects:
        if o.type == 'MESH' and not o.name.startswith(('s', 'r', 'fen')) or o.name in ('rail',): o.hide_render = o not in montre
    co.location = (cx, -1, cz); c.ortho_scale = larg; S.render.resolution_x = W; S.render.resolution_y = H; S.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
rendu('pistolet', -.004, -.0425, .226, 904, 640, arme); rendu('balle', .009, 0, .0216, 300, 160, [ba])
