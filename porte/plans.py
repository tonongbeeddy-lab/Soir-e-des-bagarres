# Découpage de « La Grande Porte » : un plan = lieu, caméra, personnages et mise en scène en fonction du temps (secondes de l'audio).
from lieux import *; import acteur as _A; _A.CP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache'); from acteur import *
from bouches import bouche, voix, qui
P = []; Y = pi; PR = ('perchoir', 'soir', dict(banc=False))
class Plan:
    def __init__(s, nom, a, b, lieu, cam, cible, foc, acteurs, jeu, **k):
        s.nom, s.a, s.b, s.lieu, s.cam, s.cible, s.foc, s.acteurs, s.jeu = nom, a, b, lieu, cam, cible, foc, acteurs.split(), jeu
        s.prep = k.get('prep'); s.fond = k.get('fond', nom); s.haut = k.get('haut', 1.); s.net = k.get('net'); s.ouv = k.get('ouv', 2.); s.pas = k.get('pas', 2); s.expo = k.get('expo', 0.); s.face = k.get('face', 1.); s.roul = k.get('roul', 0.); s.ech = k.get('ech', 1.); P.append(s)
def plan(*a, **k): return Plan(*a, **k)
def lier(*O):
    for o in O:
        if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    return O[0]
def ob(nom, me): return lier(bpy.data.objects.new(nom, me))
def M(t, ph=0., **k): m = dict(k); m['cligne'] = max(m.get('cligne', 0), cligne(t, ph)); return m
def parle(n, t, ph=0., **k): m = M(t, ph, **k); [m.__setitem__(a, m.get(a, 0) + v) for a, v in bouche(t, n).items()]; return m
def hoche(t, n, k=1.): v = voix(t, n); return (.05 * v * sin(t * 7.3) * k, .03 * v * sin(t * 4.1) * k, .05 * v * sin(t * 3.3 + 1) * k)      # la tête accompagne la voix
def plus(a, b): return tuple(x + y for x, y in zip(a, b))
def bascule(A, pos, rot):
    """incline tout le corps (chute, suspension) autour du bassin"""
    A.arm.rotation_euler = rot; q = Euler(rot).to_matrix().to_4x4(); c = Vector((0, 0, .98)); A.M = Matrix.Translation(Vector(pos)) @ q @ Matrix.Translation(-c); A.arm.location = A.M.to_translation()
# --- accessoires
def me_crochet():
    V, F = tube([[0, 0, -.16], [0, 0, .02], [0, 0, .10]] + [[.075 - .075 * cos(a), 0, .10 + .085 * sin(a)] for a in np.linspace(.15, 3.7, 16)], lambda t, a: .013 * (1 - .75 * max(0, t - .8) / .2), 10); me = maille('crochet', V, F, mat('fer_c', (.42, .43, .45), .25, 1.)); return me
def crochet(): o = ob('crochet', me_crochet()); m = ob('manche', Tas().cyl((0, 0, -.19), (0, 0, -.03), .024, peint(0), 12).fin('manche', .004, True)); m.parent = o; return o
def canne():
    t = Tas(); t.cyl((0, 0, -1.0), (0, 0, .10), .015, mat('ebene', (.02, .018, .018), .25), 10).rev((0, 0, .10), [(0, .016), (.02, .030), (.05, .036), (.08, .028), (.10, .001)], mat('argent_c', (.75, .76, .78), .2, 1.), 'Z', 16).rev((0, 0, -1.03), [(0, .001), (.02, .010), (.05, .017)], mat('braise', (1, .1, .02), .5, e=3, ec=(1, .05, .01)), 'Z', 10); return ob('canne', t.fin('canne', 0, True))
def epee():
    t = Tas(); a = mat('lame', (.82, .84, .87), .14, 1.); t.box((0, 0, .50), (.048, .010, .86), a).box((0, 0, .95), (.026, .008, .08), a).box((0, 0, .06), (.24, .03, .028), or_()).cyl((0, 0, -.12), (0, 0, .05), .015, bois(1), 10).rev((0, 0, -.15), [(-.02, .001), (0, .026), (.03, .015)], or_(), 'Z', 14); return ob('epee', t.fin('epee', .004))
def tasse(): return ob('tasse', Tas().rev((0, 0, 0), [(0, .001), (0, .030), (.012, .036), (.075, .040), (.076, .036), (.014, .030), (.013, .001)], mat('email', (.16, .46, .46), .25), 'Z', 24).rev((0, 0, .062), [(0, .037), (.001, .001)], mat('the_', (.30, .12, .03), .1), 'Z', 20).fin('tasse', 0, True))
def theiere():
    V, F = tube([[.09, 0, .05], [.16, 0, .09], [.20, 0, .16]], .016, 10); t = Tas().rev((0, 0, 0), [(0, .001), (0, .06), (.03, .095), (.09, .10), (.14, .07), (.15, .045), (.17, .04), (.185, .012), (.21, .014), (.22, .001)], mat('cuivre', (.80, .40, .22), .22, 1.), 'Z', 28); o = ob('theiere', t.fin('theiere', 0, True)); b = ob('bec', maille('bec', V, F, mat('cuivre', (.8, .4, .2), .22, 1.))); b.parent = o; V, F = tube([[-.09, 0, .04], [-.17, 0, .06], [-.17, 0, .14], [-.07, 0, .15]], .010, 8); b = ob('anse', maille('anse', V, F, fer())); b.parent = o; return o
def cheval():
    t = Tas(); m, n = peint(0), peint(4); t.box((0, 0, .20), (.24, .08, .10), m).box((-.12, 0, .30), (.06, .06, .18), m, (0, -.4, 0)).box((-.175, 0, .39), (.13, .055, .06), m, (0, -.3, 0)).box((.14, 0, .22), (.03, .02, .14), n, (0, -.5, 0)); [t.cyl((x, y, .03), (x, y, .17), .014, m, 8) for x in (-.09, .09) for y in (-.03, .03)]; t.box((0, 0, .035), (.32, .12, .02), n); [t.rev((x, y, .025), [(-.01, .001), (-.01, .028), (.01, .028), (.01, .001)], n, 'Y', 14) for x in (-.11, .11) for y in (-.07, .07)]; return ob('cheval', t.fin('cheval', .006))
def flamme():
    """feu de camp : langues lumineuses animées + lumière"""
    L = []; m = bpy.data.materials.new('feu'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (1, .20, .015, 1); b.inputs['Emission Strength'].default_value = 2.6; b.inputs['Alpha'].default_value = .8; m2 = lueur('coeur', (1, .46, .07), 3.6)
    for k in range(11): r = (.10, .075, .05)[k % 3]; o = ob('langue', Tas().rev((0, 0, 0), [(0, .01), (.06, r * .8), (.14, r), (.26, r * .72), (.38, r * .34), (.50, .002)], m2 if k > 7 else m, 'Z', 12).fin('langue', 0, True)); o.visible_shadow = False; L.append(o)
    l = bpy.data.lights.new('feul', 'POINT'); l.color = (1, .48, .16); l.shadow_soft_size = .16; q = lier(bpy.data.objects.new('feul', l)); q.location = (0, -.2, .45); return L, l, q
def bruler(f, t, k=1.):
    L, l, q = f
    for i, o in enumerate(L): a = i * 2.4; r = .12 * (i % 4) / 3; h = (.55 + .45 * sin(t * (7 + i % 5) + i * 2) * .6 + .3 * sin(t * 13 + i)) * k; o.location = (r * cos(a), -.2 + r * sin(a), .10); o.scale = (max(.02, k), max(.02, k), max(.02, .55 + h * .6) * (1.25 if i < 8 else .7) * max(k, .02)); o.rotation_euler = (.18 * sin(t * 5 + i), .18 * sin(t * 6 + 2 * i), t * 3 + i); o.hide_render = True
    l.energy = (95 + 16 * sin(t * 11) + 12 * sin(t * 17 + 1)) * k + 1.2; q.location = (.03 * sin(t * 9), -.2 + .03 * sin(t * 12), .45)
def volee(n=36, seed=1):
    g = R(seed); L = []
    for k in range(n): o = porte(int(g.integers(PORTES))); L.append((o, g.uniform(0, 1), g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(0, 6.28, 3), g.uniform(-1, 1, 3)))
    return L
def voler(L, u, A, B, etal=3., v=.32, courbe=(0, 0, 0)):
    A, B, C = Vector(A), Vector(B), Vector(courbe)
    for o, p, x, z, r, w in L: s = p * 1.25 - .55 + u * v; q = max(0, s); o.hide_render = s <= 0 or s > 1; o.location = A.lerp(B, q) + C * 4 * q * (1 - q) + Vector((x * etal, 0, z * etal * .6)) * (1 - .65 * q); o.rotation_euler = (r[0] * .3 + .5 * sin(u * 2 + r[0]), .5 * sin(u * 1.6 + r[1]), r[2] + w[2] * u * 1.4)
# --- poses propres à l'histoire
def assis_(A, t, tete=(0, 0, 0), buste=(0, 0, 0), ph=0., h=-.44): p = assis(A, t, h, tete, buste, .10, ph); return p
def genou(A, t, tete=(0, 0, 0), buste=(0, 0, 0)):
    p = debout(A, t, tete, buste); a = p[1]; jambe(a, A, 'l', 1.45, 1.50, .06, 0); a['thigh_r'] = (-.10, -.10, -1); a['calf_r'] = (-.04, 1., -.12); a['foot_r'] = (0, .15, -1); p[3] = (0, 0, -.47); return p
def grimpe(A, ph, tete=(0, 0, 0)):
    p = debout(A, 0, tete, (.05, 0, .06 * sin(ph))); a = p[1]; 
    for s, g, q in (('l', 1, sin(ph)), ('r', -1, -sin(ph))): k = .5 + .5 * q; a['upperarm_' + s] = (g * .28, -.75, .15 + .75 * k); a['lowerarm_' + s] = (-g * .05, -.45 + .2 * k, 1.); m = .5 - .5 * q; jambe(a, A, s, .35 + .85 * m, .5 + 1.15 * m, .10, .1)
    doigts(p[2], 1.1); p[3] = (0, 0, 0); return p
def porte_noire_suit(o, x, y, t, z=.0): o.location = (x, y, z + .10 + .04 * sin(t * 2)); o.rotation_euler = (.03 * sin(t * 1.7), .03 * sin(t * 1.3), .06 * sin(t * .9))
JH, JR, JS = ('jour',), ('rose',), ('soir',)
CH = ('chaussee', 'jour', {}); CHR = ('chaussee', 'jour', dict(porte_=None)); PE = ('perchoir', 'soir', {})
NO = dict(prep=lambda: dict(noire=porte(0, True)))
# ============ 1. la ville suspendue, la cité vidée
def j_desc(A, G, t):
    b = A['barreau']; u = t - 2.55; w = .10 * sin(u * 5); p = debout(b, t, (.10, .1 * sin(u * 6), .25 * sin(u * 2)), ph=.1); a = p[1]; a['upperarm_l'] = (.10, -.45, 1.); a['lowerarm_l'] = (-.10, -.25, 1); a['upperarm_r'] = (-.95, -.2, .35 + .25 * sin(u * 7)); a['lowerarm_r'] = (-.6, -.3, .9); jambe(a, b, 'l', .9 + .1 * sin(u * 8), 1.3, .12, .2); jambe(a, b, 'r', .5 + .15 * sin(u * 8 + 1), 1.1, .12, .2); doigts(p[2], 1.2, 'l'); doigts(p[2], .1, 'r'); p[3] = (0, 0, 0); b.pose(p, (0, 0, 0), .35, M(t, .2, sourire=1., ouvre=.55 + .2 * sin(u * 14), dents=.3, leve=.7, plisse=.3), (.2 * sin(u * 3), 0)); bascule(b, (.12 * sin(u * 3), 0, .95 + .06 * sin(u * 9)), (.12 * sin(u * 4), w, .35))
    h = b.main('l'); tenir(G['corde'], h, (-.02, 0, 1)); tenir(G['crochet'], h + Vector((0, 0, .05)), (0, 0, 1))
plan('descente', 0, 2.55, ('facade', 'jour', dict(vide=(), n=30, z0=-46, z1=46)), (3, -30, 0), (0, 0, 0), 22, '', None, haut=3.6)
plan('glisse', 2.55, 4.4, ('facade', 'jour', dict(vide=((0, 0, 3.6, 40),), n=28, z0=-26, z1=26, bas=True)), (.2, -5.2, 1.15), (0, 0, 1.1), 24, 'barreau', j_desc, prep=lambda: dict(corde=ob('corde_', Tas().cyl((0, 0, -9), (0, 0, 9), .016, materiau('chanvre', (.34, .24, .12), (.58, .44, .25), 60, .95, .4, .004, 3), 8).fin('corde_', 0, True)), crochet=crochet()), haut=3.2)
def j_cite(A, G, t): voler(G['v'], t - 4.4, (0, 62, 2.2), (-2.6, -46, 6.), 2.2, .55, (5, 0, .5))
plan('cite', 4.4, 6.37, ('cite', 'jour', {}), (-3, -40, 9), (0, 40, 9), 32, '', j_cite, prep=lambda: dict(v=volee(34, 3)))
def j_sept(A, G, t): u = t - 6.37; h = A['heros']; h.pose(debout(h, t, plus((.02, .03, .22 - .22 * pr(u, .2, .9)), hoche(t, 'heros'))), (-2.95, -21, 0), .08, parle('heros', t, .3, fronce=.75, inquiet=.2, triste=.15), (.25 - .25 * pr(u, .1, .6), .02)); d = A['dixmille']; d.pose(debout(d, t, (.05, 0, .2 * sin(u))), (-1.45, -17.6, 0), .35, M(t)); porte_noire_suit(G['noire'], -4.6, -17.2, t)
plan('sept', 6.37, 8.53, ('cite', 'jour', {}), (-2.75, -22.75, 1.72), (-2.72, -20, 1.66), 36, 'heros dixmille', j_sept, net=-21, ouv=1.2, **NO)
# ============ 2. la chaussée
def j_volee(A, G, t): u = t - 8.53; voler(G['v'], u, (1, -7, 5), (30, 320, 60), 3.4, .22, (0, 0, 26)); h = A['heros']; h.pose(debout(h, t, (-.22 - .05 * sin(u), 0, .12 * sin(u * .9))), (-.75, -1.2, 0), Y - .05, M(t))
plan('volee', 8.53, 11.4, CH, (.15, -4.9, 1.85), (.4, 20, 4.6), 27, 'heros', j_volee, prep=lambda: dict(v=volee(70, 5)), net=60)
def j_grande(A, G, t): voler(G['v'], t - 11.4, (-30, 100, 30), (18, 860, 150), 34, .30, (40, 0, 60)); [setattr(o[0], 'scale', (7, 7, 7)) for o in G['v']]
plan('grande', 11.4, 13.7, CH, (0, -4, 2.2), (0, 60, 17.5), 30, '', j_grande, prep=lambda: dict(v=volee(46, 7)), net=400)
def duo(A, G, t, u, x=(.62, -.62), y=(0, .1), tete=(0, 0, 0), tk=(0, 0, 0), m=None, r=(0, 0), cap=(0, 0), marche_=None):
    h, d = A['heros'], A['dixmille']
    if marche_: ph, dy = marche_; p, q = marche(h, ph, .28, tete), marche(d, ph + .8, .24, tk)
    else: dy = 0; p, q = debout(h, t, tete), debout(d, t, tk, ph=.4)
    h.pose(p, (x[0], y[0] + dy, 0), cap[0], m or M(t, .3), r); d.pose(q, (x[1], y[1] + dy, 0), cap[1], M(t)); return h, d
def j_taille1(A, G, t): u = t - 13.7; duo(A, G, t, u, tete=plus((-.24, 0, .10 * sin(u)), hoche(t, 'heros')), tk=(-.15, 0, -.35 * pr(u, .8, 1.3)), m=parle('heros', t, .3, leve=.7, inquiet=.3), r=(0, .20)); porte_noire_suit(G['noire'], -1.75, 1.1, t)
plan('taille1', 13.7, 15.93, CHR, (.05, -3.7, 1.55), (0, 0, 1.38), 30, 'heros dixmille', j_taille1, net=0, **NO)
def j_taille2(A, G, t): u = t - 15.93; k = pr(u, .1, .6); h, d = duo(A, G, t, u, x=(-.55, .45), tete=(-.05, 0, .55 * k), tk=plus((-.12 * k, .02, -.25 * k), hoche(t, 'dixmille', 1.5)), m=M(t, .3, leve=.35, sourire=.15), r=(.3 * k, .08), cap=(.25, -.15))
plan('taille2', 15.93, 18.3, ('chaussee', 'jour', dict(porte_=None)), (-.1, -2.7, .75), (0, 0, 1.52), 28, 'heros dixmille', j_taille2, net=0)
def j_dos(A, G, t, t0, geste=0.):
    u = t - t0; h, d = duo(A, G, t, u, x=(-.62, .62), y=(-.3, -.3), tete=(-.10, 0, .30 * geste * pr(u, .3, .7)), tk=(-.08, 0, -.12 * sin(u)), cap=(Y, Y), marche_=(u * 5.0, u * .78), m=M(t)); 
def j_taille3(A, G, t): j_dos(A, G, t, 18.3)
plan('taille3', 18.3, 19.93, CH, (0, -4.3, 1.7), (0, 12, 2.9), 28, 'heros dixmille', j_taille3, net=2)
def j_loin(A, G, t): u = t - 19.93; duo(A, G, t, u, x=(-.6, .6), y=(26, 25.6), cap=(Y, Y), marche_=(u * 5.2, u * .95)); porte_noire_suit(G['noire'], 0, 23.6 + u * .95, t)
plan('pontnu', 19.93, 21.3, CH, (26, -4, 5), (-1.5, 27, -3.0), 30, 'heros dixmille', j_loin, net=30, **NO)
def j_suivi(A, G, t): u = t - 21.3; h, d = duo(A, G, t, u, x=(.38, -.72), y=(0, 1.25), tete=plus((.0, .05, -.42 * pr(u, .1, .5) + .30 * pr(u, .7, 1.1)), hoche(t, 'heros')), tk=(0, 0, .10), m=parle('heros', t, .3, leve=.4, fronce=.2), r=(-.35 * (1 - pr(u, .6, .9)), 0), cap=(.05, .1))
plan('suivi', 21.3, 22.87, CHR, (.35, -1.75, 1.66), (.12, 0, 1.60), 30, 'heros dixmille', j_suivi, net=0, ouv=1.6)
def j_kevin(A, G, t):
    u = t - 22.87; k = pr(u, 0, .3); nn = pr(t, 23.6, 23.75) * (1 - pr(t, 24.35, 24.5)) + pr(t, 25.5, 25.65) * (1 - pr(t, 26.25, 26.4)); q = pr(t, 24.55, 24.8) * (1 - pr(t, 25.5, 25.8)); h, d = duo(A, G, t, u, x=(.62, -.60), tete=plus((.02, .10 * q, -.62), hoche(t, 'heros', 1.4)), tk=(.03, 0, .30 + .34 * nn * sin(t * 13)), m=parle('heros', t, .3, leve=.7 * (1 - nn) + .2, sourire=.35 * (1 - nn), triste=.3 * nn), r=(-.35, 0), cap=(-.25, .28)); p = debout(h, t, plus((.02, .10 * q, -.62), hoche(t, 'heros', 1.4))); bras(p, 'r', mele((.20, .02, -1), (.35, -.45, -.85), q), mele((.09, -.16, -1), (.55, -.85, .15 + .1 * sin(t * 6)), q), .2); h.pose(p, (.62, 0, 0), -.25, parle('heros', t, .3, leve=.7 * (1 - nn) + .2, sourire=.35 * (1 - nn), triste=.3 * nn), (-.35, 0))
plan('kevin', 22.87, 26.53, CHR, (0, -3.0, 1.62), (0, 0, 1.44), 31, 'heros dixmille', j_kevin, net=0)
def j_brig(A, G, t): u = t - 26.53; h = A['heros']; k = pr(u, .85, 1.05); h.pose(debout(h, t, plus((-.10 * (1 - k), .14 * (1 - k), -.10 - .42 * k), hoche(t, 'heros'))), (.10, 0, 0), .05, parle('heros', t, .3, plisse=.5 * (1 - k), leve=.9 * k, fronce=.4 * (1 - k), sourire=.5 * k), (.35 * (1 - k) - .35 * k, .25 * (1 - k)))
plan('brigitte', 26.53, 28.0, CHR, (.0, -1.45, 1.68), (0, 0, 1.66), 34, 'heros', j_brig, net=0, ouv=1.4)
def j_brig2(A, G, t):
    u = t - 28.; k = pr(u, .3, .7); h, d = duo(A, G, t, u, x=(.62, -.60), tete=plus((.10, .06, -.55), hoche(t, 'heros')), tk=(.02 + .25 * k, 0, .30 + .5 * k), cap=(-.3, .28)); p = debout(h, t, plus((.10, .06, -.55), hoche(t, 'heros'))); bras(p, 'r', mele((.2, .02, -1), (.95, -.35, -.05), k), mele((.09, -.16, -1), (1., -.12, .18), k), .9); p[2]['index_01_r'] = p[2]['index_02_r'] = p[2]['index_03_r'] = Quaternion((1, 0, 0), .05); h.pose(p, (.62, 0, 0), -.3, parle('heros', t, .3, leve=.5, plisse=.3), (-.4, -.1))
plan('brig2', 28.0, 29.4, CHR, (.05, -3.0, 1.62), (0, 0, 1.44), 31, 'heros dixmille', j_brig2, net=0, fond='kevin')
def j_num(A, G, t):
    u = t - 29.4; d = A['dixmille']; d.pose(debout(d, t, (.28, 0, .55 + .05 * sin(u * 3))), (-.52, 0, 0), .15, M(t)); h = A['heros']; p = debout(h, t, (.2, 0, -.5)); bras(p, 'r', (.98, -.22, -.10), (1., -.02 + .03 * sin(u * 9), .02 + .03 * sin(u * 7)), .9); p[2]['index_01_r'] = p[2]['index_02_r'] = p[2]['index_03_r'] = Quaternion((1, 0, 0), .05); h.pose(p, (.80 - .03 * abs(sin(u * 5)), -.10, 0), -.25, parle('heros', t, .3), (-.4, -.2))
plan('numero', 29.4, 30.9, CHR, (-.12, -1.25, 1.62), (-.22, 0, 1.53), 36, 'heros dixmille', j_num, net=-.1, ouv=1.8)
def j_vapour(A, G, t):
    u = t - 30.9; j_dos(A, G, t, 30.9, 1.); h = A['heros']; k = pr(u, .5, .9) * (1 - pr(u, 1.8, 2.2)); p = marche(h, u * 5, .28, (-.05, 0, .55 * k)); bras(p, 'r', mele((.2, .28 * -sin(u * 5), -1), (.2, .3, -1), 1), mele((.09, -.16, -1), (.1, -.2, -1), 1)); bras(p, 'r', (.2, .1, -1), (.1, -.2, -1)); bras(p, 'l', (.2, .28 * sin(u * 5), -1), (.09, -.2, -1)); 
    c = 'r' if False else 'l'; h.pose(p, (-.52, -.3 + u * .78, 0), Y, parle('heros', t), (.2, 0))
plan('vapour', 30.9, 33.43, CH, (.5, -4.5, 1.6), (.2, 12, 3.2), 28, 'heros dixmille', j_vapour, net=2)
# ============ 3. le champ des portes
CP_ = ('champ', 'jour', {})
def j_champ1(A, G, t): u = t - 33.43; duo(A, G, t, u, x=(-.35, .35), y=(1.4, .4), tk=(.05, 0, .35 * sin(u * 1.3)), tete=(0, 0, -.35 * sin(u * 1.1)), cap=(Y, Y), marche_=(u * 4.7, u * .72), m=M(t))
plan('champ1', 33.43, 36.83, CP_, (-.6, -6.6, 2.3), (1.2, 20, 3.4), 27, 'heros dixmille', j_champ1, net=6)
CT = ('champ', 'jour', dict(vide=lambda x, y: abs(x) < 3.4 and -4.5 < y < 2.6))
def toc(p, k, c='r', z=0.): bras(p, c, (.25, -.62, -.62 + z), (.02, -1., .42 + .16 * k + z), 1.5)
def tapote(t, t0, n=3, d=.24): u = (t - t0) / d; return max(0, sin(u * 2 * pi)) if 0 < u < n else 0.
def j_toque1(A, G, t):
    u = t - 36.83; k = tapote(t, 37.05, 4, .30); d = A['dixmille']; p = debout(d, t, (.22, 0, -.05), (.10, 0, 0)); toc(p, k); d.pose(p, (-.42, -1.02 , 0), Y - .35 - .4, M(t)); G['p'].location = (.25, 0, 0); G['p'].rotation_euler = (0, 0, .15)
plan('toque1', 36.83, 38.7, CT, (1.55, -2.9, 1.50), (-.05, -.4, 1.28), 28, 'dixmille', j_toque1, prep=lambda: dict(p=porte(8)), net=-.5)
def j_salut(A, G, t):
    u = t - 38.7; h, d = A['heros'], A['dixmille']; k = pr(t, 39.35, 39.6) * (1 - pr(t, 40.3, 40.6)); p = debout(h, t, plus((.12 * k, 0, .35), hoche(t, 'heros'))); bras(p, 'r', mele((.2, 0, -1), (.55, -.5, -.6), k), mele((.09, -.16, -1), (.35, -.55 , 1), k), .1); h.pose(p, (-.75, -.2, 0), .30, parle('heros', t, .3, sourire=.45, leve=.4), (.3, 0)); q = pr(t, 40.3, 40.6) * (1 - pr(t, 40.9, 41.1)); d.pose(debout(d, t, (.35 * q, 0, .3), (.38 * q, 0, 0), ph=.3), (.55, .55, 0), .85, M(t)); G['a'].location = (.95, -1.0 + .9, 0) if False else (1.75, .10, 0); G['a'].rotation_euler = (0, 0, -.75); G['b'].location = (-2.0, .7, 0); G['b'].rotation_euler = (0, .02, .45)
plan('salut', 38.7, 41.03, CT, (-.15, -3.4, 1.55), (0, 0, 1.30), 29, 'heros dixmille', j_salut, prep=lambda: dict(a=porte(2), b=porte(6)), net=0)
def j_large(A, G, t):
    u = t - 41.03; h, d = A['heros'], A['dixmille']; k = pr(u, .7, 1.1); h.pose(marche(h, u * 5, .3) if u < .7 else debout(h, t, plus((0, 0, .5 * k), hoche(t, 'heros'))), (.05, 1.6 - min(u, .7) * .9, .06), .0 + 0 * k + (Y - .5) * k * .55, parle('heros', t, .3, fronce=.4), (.3, 0)); d.pose(debout(d, t, (.32 * abs(sin(u * 1.8)), 0, 0), (.32 * abs(sin(u * 1.8)), 0, 0)), (.95, 5.4, .06), -1.0, M(t))
plan('large', 41.03, 43.7, CP_, (.6, -7.5, 4.2), (.3, 7, .6), 28, 'heros dixmille', j_large, net=7)
def j_presse(A, G, t):
    u = t - 43.7; d = A['dixmille']; p = debout(d, t, plus((.10, .0, .10), hoche(t, 'dixmille', 1.8)), (.06, 0, 0)); bras(p, 'l', (.15, -.75, -.50), (.0, -1, .28), .15); d.pose(p, (-.15, -.55, 0), 1.35, M(t)); G['p'].location = (.75, -.45, 0); G['p'].rotation_euler = (0, 0, -1.15)
plan('presse', 43.7, 45.37, CT, (-.7, -2.7, 1.60), (.10, -.4, 1.45), 32, 'dixmille', j_presse, prep=lambda: dict(p=porte(1)), net=-.4)
def j_petite(A, G, t):
    u = t - 45.37; d = A['dixmille']; k = pr(u, .3, 1.1); p = genou(d, t, plus((.35 * k + .1, 0, 0), hoche(t, 'dixmille', 1.5)), (.30 * k, 0, 0)); bras(p, 'r', (.15, -.80 * k, -.75), (.05, -1, -.55 + .10 * tapote(t, 46.3, 2, .3)), .7); d.pose(p, (.85 + .5 * (1 - k), .25, 0), 1.35 - Y, M(t)); G['p'].location = (-.15, .10, 0); G['p'].scale = (.40,) * 3; G['p'].rotation_euler = (0, 0, .35); G['c'].location = (-.52, -.42, 0); G['c'].rotation_euler = (0, 0, .4)
plan('petite', 45.37, 48.4, CT, (-.35, -2.85, .74), (.18, 0, .67), 27, 'dixmille', j_petite, prep=lambda: dict(p=porte(5), c=cheval()), net=0)
def prep_chapeau():
    s = bpy.data.objects.get('chapeau') or next(o for o in bpy.data.objects if o.get('nom') == 'chapeau'); me = s.data.copy(); q = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3); c = (q.max(0) + q.min(0)) / 2; me.vertices.foreach_set('co', (q - c).ravel()); return dict(ch=ob('chapeau_main', me), c=c, sur=s)
def j_chapeau(A, G, t):
    u = t - 48.4; h = A['heros']; k = pr(u, .1, .65); d = pr(u, .75, 1.35); p = debout(h, t, (.04 + .20 * d, 0, .06)); bras(p, 'r', mele(mele((.2, 0, -1), (.85, -.45, .35), k), (.25, -.15, -1), d), mele(mele((.1, -.2, -1), (-.62, -.1, 1.), k), (-.55, -1, .05), d), .7); h.pose(p, (0, 0, 0), .05, M(t, .3, inquiet=.95, triste=.55, serre=.15), (.05, -.12 * d)); w = u > .62; G['sur'].hide_render = w; G['ch'].hide_render = not w; q = h.main('r', .10); tenir(G['ch'], q + Vector((.02, 0, .02 + .04 * (1 - d))), (.3 * d, -.9 * d, 1))
plan('chapeau', 48.4, 50.53, CT, (.05, -1.95, 1.62), (0, 0, 1.52), 32, 'heros', j_chapeau, prep=prep_chapeau, net=0, ouv=1.4)
# ============ 4. la passerelle, la nuit
def zp(x): return -1.6 * (1 - ((x - 8) / 18) ** 2) + .02 * 0
def j_pont(A, G, t):
    u = t - 50.53; h, d, z = A['heros'], A['dixmille'], A['huissier']
    for q, x, ph in ((h, 4.6 + .85 * u, 0), (d, 3.0 + .85 * u, .7)): q.pose(marche(q, u * 5 + ph, .28), (x, 0, zp(x) + .03 * sin(u * 5 + ph)), Y / 2, M(t))
    x = -7.4 + .75 * max(0, u - 1.4); z.pose(marche(z, u * 4, .08), (min(x, -3.8) if False else -9.2 - 2.6 + .75 * max(0, u - 1.3) * 1.1 + 1.0, 0, 0), Y / 2, M(t), ech=1.12); z.arm.hide_render = u < 1.0; [setattr(o, 'hide_render', u < 1.2) for o in z.o.values()]; tenir(G['canne'], z.main('r'), (.1 * sin(u * 4), 0, 1)); G['canne'].hide_render = u < 1.2
plan('pont', 50.53, 54.53, ('pont', 'rose', {}), (-1.5, -20, 2.4), (-1.5, 0, .2), 25, 'heros dixmille huissier', j_pont, expo=-.35, prep=lambda: dict(canne=canne()), net=60, face=.3)
def feu_(): return dict(f=flamme(), noire=porte(0, True))
def tronc(x, y, L=2.0, r=.17): o = ob('tronc_', Tas().cyl((-L / 2, 0, r), (L / 2, 0, r), r, ecorce(), 18).fin('tronc_', .01, True)); o.location = (x, y, 0); return o
def pf(): G = feu_(); G['tr'] = tronc(0, .95); return G
def j_camp1(A, G, t): bruler(G['f'], t); G['noire'].location = (-1.5, 1.7, 0); G['noire'].rotation_euler = (0, 0, .35); h, d = A['heros'], A['dixmille']; p = assis_(h, t, (.2, 0, .1)); h.pose(p, (-.5, .95, -.10), 0, M(t)); d.pose(assis_(d, t, (.15, 0, -.1), ph=.4), (.5, .95, -.10), 0, M(t))
CA = ('camp', 'nuit', {})
plan('camp1', 54.53, 57.43, CA, (-.6, -9.5, 1.5), (2.2, 20, 5.2), 24, 'heros dixmille', j_camp1, prep=pf, net=60, face=.15)
def j_camp2(A, G, t):
    u = t - 57.43; bruler(G['f'], t); G['noire'].location = (-2.1, 1.9, 0); G['noire'].rotation_euler = (0, 0, .5); h, d = A['heros'], A['dixmille']; p = assis_(h, t, (.18, .04, .10 + .25 * sin(u * .8))); [bras(p, c, (.18, -.75, -.7), (.05 * (1 if c == 'l' else 1), -1, .05), .2) for c in 'lr']; h.pose(p, (-.52, .95, -.10), .05, M(t, .3, inquiet=.4, serre=.1), (.1 * sin(u), -.1)); q = assis_(d, t, (.14, 0, -.15 + .2 * sin(u * .7)), ph=.4); bras(q, 'r', (.2, -.6, -.8), (-.1, -1, .25 + .06 * sin(u * 3)), .5); d.pose(q, (.55, .95, -.10), -.05, M(t))
plan('camp2', 57.43, 60.27, CA, (.0, -2.9, 1.15), (0, 1, .86), 24, 'heros dixmille', j_camp2, prep=pf, net=1, face=.25)
def j_noire1(A, G, t): u = t - 60.27; bruler(G['f'], t); G['f'][2].location = (-1.6, .2, .5); [setattr(o, 'hide_render', True) for o in G['f'][0]]; G['noire'].location = (.35, 1.9, 0); G['noire'].rotation_euler = (0, 0, .12); h = A['heros']; p = assis(h, t, -.62, plus((-.10, 0, -.10), hoche(t, 'heros')), (.12, 0, 0), .16); h.pose(p, (-.15, .55, 0), Y + .1, parle('heros', t)); G['j'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2 + 9 * pr(u, 1.9, 2.8)
def pn(): G = pf(); G['j'] = judas(G['noire']); G['tr'].location = (0, .55, -.06); return G
plan('noire1', 60.27, 63.17, CA, (-.75, -1.9, 1.25), (.10, 1.6, 1.15), 24, 'heros', j_noire1, prep=pn, net=.8, face=.5)
def prai():
    l = bpy.data.lights.new('rai', 'SPOT'); l.energy = 34; l.color = (1, .62, .24); l.spot_size = .12; l.spot_blend = .35; l.shadow_soft_size = .004; return dict(l=lier(bpy.data.objects.new('rai', l)), q=l)
def j_rai(A, G, t): u = t - 63.17; h = A['heros']; k = pr(u, .1, .6); h.pose(debout(h, t, plus((.02, 0, -.12), hoche(t, 'heros')), ph=.2), (0, 0, 0), .55, parle('heros', t, .3, grands=.75 * k, inquiet=.5, leve=.3 * k), (-.35, .0)); e = h.M @ (h.W['oeil_r'].to_translation()); G['l'].location = e + Vector((-1.6, -.95, -.02)); G['l'].rotation_euler = (e + Vector((0, 0, .0)) - G['l'].location).to_track_quat('-Z', 'Y').to_euler(); G['q'].energy = 420 * k
plan('rai', 63.17, 65.6, CA, (.0, -.98, 1.70), (-.02, 0, 1.685), 36, 'heros', j_rai, prep=prai, net=-.05, ouv=1.8, face=.5)
def pjudas():
    o = ob('gros', Tas().rev((0, 0, 0), [(.02, .62), (-.10, .62), (-.16, .54), (-.17, .47), (-.10, .40), (.0, .36), (.04, .30)], or_(), n=96).fin('gros', 0, True)); mb = bpy.data.materials.new('iris'); mb.use_nodes = True; N, L = mb.node_tree.nodes, mb.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeVectorMath'); g.operation = 'LENGTH'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0, 1); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], g.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .070; e[0].color = (.002, .001, .001, 1); e[1].position = .30; e[1].color = (.30, .27, .22, 1)
    for p, c in ((.078, (1., .62, .12, 1)), (.12, (.80, .34, .04, 1)), (.165, (.45, .14, .02, 1)), (.178, (.02, .01, .005, 1)), (.19, (.42, .38, .32, 1))): q = e.new(p); q.color = c
    L.new(g.outputs['Value'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); L.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9; b.inputs['Roughness'].default_value = .05; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=.36); me = bpy.data.meshes.new('globe'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mb); g_ = ob('globe', me); g_.location = (0, .34, 0); g_.scale = (1, .9, 1); P2 = []
    pm = materiau('paup', (.30, .13, .05), (.42, .20, .09), 9, .5, .3, .01, 5)
    for s in (1, -1):
        V, F = [], []; n, m = 40, 12
        for j in range(m):
            for i in range(n + 1): a = -1.45 + 2.9 * i / n; el = s * (.02 + 1.4 * j / (m - 1)); V.append((.385 * sin(a) * cos(el) if True else 0, -.385 * cos(a) * cos(el), .385 * sin(el)))
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m - 1) for i in range(n)]; q = ob('paup', maille('paup', V, F, pm)); q.location = (0, .34, 0); P2.append(q)
    f = ob('panneau', Tas().box((0, .06, 0), (6, .1, 4), mat('noirporte', (.018, .016, .020), .35)).fin('panneau', 0)); f.location = (0, 0, 0); bpy.data.objects.remove(f); 
    t = Tas(); n = 96; me = maille('panneau', *anneau_plan(.58, 5., n), mat('noirporte', (.018, .016, .020), .35)); f = ob('panneau', me); return dict(g=g_, p=P2)
def anneau_plan(r0, r1, n): V = [(r * cos(2 * pi * i / n), 0, r * sin(2 * pi * i / n)) for r in (r0, r1) for i in range(n)]; return V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
def j_judas(A, G, t): u = t - 65.6; k = pr(u, .1, .5); c = max(0, 1 - abs(u - 1.35) / .11); o = (.50 + .06 * sin(u * 3)) * k * (1 - c) + .06; G['g'].rotation_euler = (.05 * sin(u * 1.3), 0, .22 * sin(u * 2.1) * (1 - pr(u, 1.4, 1.7))); [setattr(q, 'rotation_euler', (-s * o, 0, 0)) for q, s in zip(G['p'], (1, -1))]
plan('judas', 65.6, 68.2, ('serrure', 'nuit', {}), (0, -4.2, 0), (0, 0, 0), 38, '', j_judas, prep=pjudas, net=0, face=.5)
def j_eteint(A, G, t): u = t - 68.2; k = 1 - pr(u, .75, 1.25); bruler(G['f'], t, max(k, 0)); G['noire'].location = (0, 2.1, 0); h, d = A['heros'], A['dixmille']; h.pose(assis(h, t, -.62, (.45, 0, 0), (.25, 0, 0), .16), (0, .95, 0), 0, M(t, .3, triste=.6, inquiet=.6, cligne=.5), (0, -.2)); d.pose(assis_(d, t, (.2, 0, .55), ph=.4), (1.05, 1.15, -.10), .1, M(t))
def pe(): G = pf(); G['tr'].location = (1.0, 1.15, 0); return G
plan('eteint', 68.2, 70.4, CA, (-.2, -3.4, 1.25), (.15, 1, .95), 25, 'heros dixmille', j_eteint, prep=pe, net=1, face=.45)
def pq():
    n = porte(0, True); j = judas(n); n.location = (.55, .75, 0); n.rotation_euler = (0, 0, -.35); l = bpy.data.lights.new('rai', 'AREA'); l.energy = 5; l.size = .3; l.color = (1, .66, .30); q = lier(bpy.data.objects.new('rai', l)); q.location = (.45, .2, 2.25); q.rotation_euler = (.35, .2, 0); return dict(noire=n, j=j)
def j_pourquoi(A, G, t): u = t - 70.4; h = A['heros']; k = pr(u, 2.9, 3.6); h.pose(debout(h, t, plus((-.12, -.05, .50), hoche(t, 'heros')), (0, 0, .1), ph=.2), (0, 0, 0), .15, parle('heros', t, .3, inquiet=1., triste=.45, fronce=.1), (.3, .10)); G['j'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8
plan('pourquoi', 70.4, 74.2, CA, (-.55, -1.55, 1.52), (.12, 0, 1.60), 31, 'heros', j_pourquoi, prep=pq, net=0, ouv=1.4, face=1.3)
def j_ramener(A, G, t): u = t - 74.2; h = A['heros']; h.pose(debout(h, t, plus((.12 - .16 * pr(u, .2, .8), .03, .05), hoche(t, 'heros')), ph=.2), (0, 0, 0), .02, parle('heros', t, .3, inquiet=.6, fronce=.45 * pr(u, .6, 1.4), triste=.2), (.02, -.15 + .2 * pr(u, .2, .8)))
plan('ramener', 74.2, 76.9, CA, (.05, -1.30, 1.66), (.05, 0, 1.64), 33, 'heros', j_ramener, prep=pq, net=0, ouv=1.4, face=1.3)
def roue(r, n, m, e=.08):
    V, F = [], []; N = n * 4; prof = [1., 1., .84, .84]; R_ = [r * prof[i % 4] for i in range(N)]
    for y in (0, -e):
        for i in range(N): a = 2 * pi * (i + (.18 if i % 2 else -.18)) / N; V.append((R_[i] * cos(a), y, R_[i] * sin(a)))
        for i in range(N): a = 2 * pi * i / N; V.append((r * .60 * cos(a), y, r * .60 * sin(a)))
    F = [(2 * N + i, 2 * N + (i + 1) % N, 3 * N + (i + 1) % N, 3 * N + i) for i in range(N)] + [(i, (i + 1) % N, 2 * N + (i + 1) % N, 2 * N + i) for i in range(N)] + [(N + i, N + (i + 1) % N, 3 * N + (i + 1) % N, 3 * N + i) for i in range(N)]; o = ob('roue', maille('roue', V, F, m, False)); t = Tas(); [t.box((0, -e / 2, 0), (r * 1.25, e * .7, r * .11), m, (0, a, 0)) for a in (0, pi / 3, 2 * pi / 3)]; t.rev((0, 0, 0), [(0, r * .2), (-e * 1.4, r * .2), (-e * 1.7, r * .12), (-e * 1.8, .001)], or_(), n=24); q = ob('moyeu', t.fin('moyeu', .004)); q.parent = o; return o
def pserr():
    G = dict(r=[], v=[]); b = mat('bronze', (.62, .36, .16), .28, 1.); 
    for x, z, r, n, m in ((-.55, .72, .44, 14, b), (.16, .88, .30, 10, or_()), (.66, .62, .34, 11, fer())): o = roue(r, n, m); o.location = (x, -.10, z); G['r'].append((o, r))
    for k in range(4): z = -.02 - .30 * k; ob('gache', Tas().box((-.72, -.10, z), (.16, .20, .24), fer()).box((.72, -.10, z), (.16, .20, .24), fer()).fin('gache', .012)); o = ob('verrou', Tas().cyl((-1.02, 0, 0), (1.02, 0, 0), .070, or_(), 24).cyl((.35, 0, 0), (.35, -.17, 0), .035, or_(), 14).rev((.35, -.16, 0), [(0, .05), (-.05, .065), (-.09, .04), (-.10, .001)], or_(), n=18).fin('verrou', .008, True)); o.location = (0, -.12, z); G['v'].append(o)
    for s, x in ((1, -1.0), (-1, 1.0)):       # chaînes
        for k in range(13): tt = Tas(); V, F = tube([[.055 * cos(a), 0, .085 * sin(a)] for a in np.linspace(0, 2 * pi, 17)], .018, 8); o = ob('maillon', maille('maillon', V, F, fer())); q = k / 12; o.location = (x * (1.25 - .55 * q), -.22 - .12 * sin(q * pi), 1.45 - 1.75 * q - .25 * sin(q * pi)); o.rotation_euler = (0, .35 * -s, (k % 2) * pi / 2)
    l = bpy.data.lights.new('eclat', 'POINT'); l.color = (1, .6, .2); l.energy = 0; o = lier(bpy.data.objects.new('eclat', l)); o.location = (.3, -.6, .1); G['l'] = l; return G
def j_serrure(A, G, t): u = t - 76.9; k = pr(u, .45, .75); [setattr(o, 'rotation_euler', (0, (-1) ** i * (u * .5 + 2.2 * k) * .44 / r, 0)) for i, (o, r) in enumerate(G['r'])]; G['v'][0].location.x = 1.05 * k; G['l'].energy = 30 * max(0, 1 - abs(u - .72) / .25)
plan('serrure', 76.9, 78.9, ('serrure', 'nuit', {}), (-.5, -3.1, -.35), (0, 0, .05), 27, '', j_serrure, prep=pserr, net=-.1, face=.4)
def j_nuit10(A, G, t): u = t - 78.9; d = A['dixmille']; p = debout(d, t, (.18, .02, .35 - .45 * pr(u, .4, 1.3)), (.05, 0, .15)); bras(p, 'l', (.25, -.55, -.8), (-.55, -.9, .10), .6); d.pose(p, (-.1, 0, 0), -.55, M(t))
plan('nuit10', 78.9, 80.9, CA, (.10, -2.1, 1.62), (.12, 0, 1.52), 31, 'dixmille', j_nuit10, net=0, ouv=1.6, face=1.2)
def hs(x, y): return -.02 * y * y + .11 * x + .25 * mn.noise(Vector((x * .2, y * .2, 0)))
def j_sil(A, G, t, x0=-2.0, v=.62, t0=80.9): u = t - t0; z = A['huissier']; x = x0 + v * u; z.pose(marche(z, u * 3.6, .06), (x, -.4, hs(x, -.4) - .02), Y / 2, M(t), ech=1.10); tenir(G['canne'], z.main('r'), (.18 * sin(u * 3.6), 0, 1))
plan('silhouette', 80.9, 83.43, ('colline', 'nuit', {}), (0, -9.5, .1), (.9, 0, 1.5), 27, 'huissier', j_sil, prep=lambda: dict(canne=canne()), net=60, face=.02)
# ============ 5. au pied de la porte
def j_temps(A, G, t): u = t - 83.43; duo(A, G, t, u, x=(-.62, .62), y=(-1.0, -1.0), cap=(Y, Y), marche_=(u * 6.2, u * 1.15), m=M(t))
plan('temps', 83.43, 88.93, CH, (0, -5.6, 2.1), (0, 20, 4.3), 26, 'heros dixmille', j_temps, net=6)
plan('temps_n', 83.43, 83.43, ('chaussee', 'nuit', {}), (0, -5.6, 2.1), (0, 20, 4.3), 26, '', None, net=6)
plan('temps_r', 83.43, 83.43, ('chaussee', 'rose', {}), (0, -5.6, 2.1), (0, 20, 4.3), 26, '', None, net=6)
QU = ('quai', 'jour', {})
def panier_(): o = ob('panier', me_panier()); t = Tas(); c = materiau('chanvre', (.34, .24, .12), (.58, .44, .25), 60, .95, .4, .004, 3); [t.cyl((.60 * cos(a), .60 * sin(a), .80), (0, 0, 2.75), .014, c, 7) for a in (.6, 2.2, 3.75, 5.3)]; t.cyl((0, 0, 2.7), (0, 0, 14), .02, c, 8); q = ob('suspente', t.fin('suspente', 0, True)); q.parent = o; return o
def j_quai1(A, G, t):
    u = t - 88.93; h = A['heros']; k = pr(t, 90.0, 90.4); p = debout(h, t, plus((-.52 + .40 * k, 0, .12 * sin(u)), hoche(t, 'heros')), (-.08, 0, 0)); bras(p, 'l', mele((.2, 0, -1), (.55, -.40, .35), pr(u, .9, 1.4)), mele((.1, -.2, -1), (.12, -.3, 1), pr(u, .9, 1.4)), .1); h.pose(p, (.35, 0, 0), .10, parle('heros', t, .3, leve=.9, grands=.55, ouvre=.12 * (1 - k)), (0, .25 * (1 - k))); d = A['dixmille']; d.pose(debout(d, t, (-.35, 0, .1), ph=.4), (-1.35, 1.5, 0), .2, M(t)); porte_noire_suit(G['noire'], 2.1, 2.0, t); G['pa'].location = (-2.9, 3.0, .02)
plan('quai1', 88.93, 91.2, QU, (.1, -2.6, .85), (.1, 0, 1.42), 24, 'heros dixmille', j_quai1, prep=lambda: dict(noire=porte(0, True), pa=panier_()), net=0, ouv=3)
plan('leve', 91.2, 93.03, ('facade', 'jour', dict(vide=(), n=30, z0=-46, z1=46)), (3, -30, 0), (0, 0, 0), 22, '', None, haut=3.6, fond='descente')
def lieu_grimpe(h):
    mur_bleu(-16, 16, -6, 74, 1.2, .5, larg=1.1); quartier(-24, -4.6, -2, 44, 22, 1.2, (), 12); quartier(4.6, 24, -2, 44, 22, 1.2, (), 13); bouton_or(0, 1.1, 31, 5.2); [P_(me_echelle(6., 2), (x, .75, -4 + 5.8 * k), (0, 0, 0), (1.35, 1.3, 1.)) for x in (-1.7, 0, 1.7) for k in range(7)]; return eclairer(h)
def j_grimpe(A, G, t):
    u = t - 93.03
    for i, (n, x, z, v) in enumerate((('gens1', -1.7, 2.6, .55), ('gens2', 1.7, 4.0, .45), ('gens1b', 0, 7.4, .5))): 
        a = A[n]; a.pose(grimpe(a, u * 5 + i * 2, (-.35, 0, .2 * sin(u + i))), (x, .22, z + v * u), Y, M(t, i * .3)); 
plan('grimpe', 93.03, 95.7, ('lieu_grimpe', 'jour', {}), (-.3, -3.4, 1.0), (.1, 1.2, 9.6), 20, 'gens1 gens2 gens1b', j_grimpe, net=5)
def j_nacelle(A, G, t): u = t - 95.7; z = 1.0 * pr(u, .5, 2.6) * 1.6; G['a'].location = (-1.35, 1.9, .05 + z); G['a'].rotation_euler = (0, .04 * sin(u * 3), .3); G['b'].location = (1.35, 1.9, 1.75 - z); G['b'].rotation_euler = (0, -.04 * sin(u * 3), 0); h = A['heros']; h.pose(debout(h, t, (.10 + .2 * sin(u), 0, .5 * sin(u * 1.7))), (-1.35, 1.9, .10 + z), .1, M(t, .3, inquiet=.8, leve=.5), (.3 * sin(u * 1.7), -.1)); d = A['dixmille']; d.pose(debout(d, t, (-.2, 0, -.3), ph=.4), (1.35, 1.9, 1.80 - z), 0, M(t))
plan('nacelle', 95.7, 97.8, QU, (0, -3.9, 2.0), (0, 4, 2.45), 23, 'heros dixmille', j_nacelle, prep=lambda: dict(a=panier_(), b=panier_()), net=2, ouv=4)
def j_nacelle2(A, G, t):
    u = t - 97.8; h = A['heros']; w = .06 * sin(u * 4); p = debout(h, t, (.05, 0, .55 * sin(u * 2.4))); [bras(p, c, (.75, -.25, -.55), (.30, -.65, .25), .9) for c in 'lr']; h.pose(p, (0, 0, .05), .1, M(t, .3, grands=.6, leve=.6, sourire=.5, ouvre=.25), (.3 * sin(u * 2.4), .05)); G['a'].location = (0, 0, 0); G['a'].rotation_euler = (0, w, 0)
NV = ('facade', 'jour', dict(vide=((0, 0, 3.8, 40),), n=30, z0=-26, z1=26))
plan('nacelle2', 97.8, 99.5, NV, (.7, -3.9, 2.1), (0, 0, 1.25), 24, 'heros', j_nacelle2, prep=lambda: dict(a=panier_()), haut=3.2, net=3)
def j_marche_(A, G, t):
    u = t - 99.5
    for i, (n, x) in enumerate((('gens1', -.75), ('gens2', .65))): a = A[n]; p = debout(a, t, (0, 0, .3 * sin(u * 2 + i)), ph=i * .3); bras(p, 'r' if i else 'l', (.5, -.5, .3), (.15 + .4 * sin(u * 11 + i), -.3, 1), .1); a.pose(p, (x, -.55, 0), .1, M(t, i * .3, sourire=1, ouvre=.35, leve=.6), (.2, 0))
    h = A['heros']; k = u / 1.1; x, z = 2.05 + .2 * sin(u * 2), .55 + .9 * k; G['a'].location = (x, -2.9, z); G['a'].rotation_euler = (.0, .25 * pr(u, .5, 1.1), 0); p = debout(h, t, (.1, 0, -.6)); [bras(p, c, (.8, -.2, .1), (.6, -.3, .8), .1) for c in 'lr']; h.pose(p, (x, -2.9, z + .05), -.4, M(t, .3, grands=1, ouvre=.5, leve=.8), (-.3, 0))
plan('marche', 99.5, 100.65, ('facade', 'jour', dict(vide=((0, 0, 3.4, 3.),), n=28)), (.7, -6.3, 1.7), (.55, 0, 1.45), 26, 'gens1 gens2 heros', j_marche_, prep=lambda: dict(a=panier_(), s=ob('stand', me_auvent(0, 3.)), p=[setattr(ob('pl', me_plate(4., 2.4, 0)), 'location', (0, 0, 0))]), net=-1)
def j_tombe(A, G, t):
    u = t - 100.65; h = A['heros']; p = debout(h, t, (-.2, .1, .3 * sin(u * 5))); a = p[1]; [bras(p, c, (.95, .2 * sin(u * 13 + i * 2), .35 + .3 * sin(u * 12 + i * 3)), (.7, .2, .7 + .3 * sin(u * 15 + i)), .1) for i, c in enumerate('lr')]; jambe(a, h, 'l', .7 + .3 * sin(u * 12), 1.2, .2, .2); jambe(a, h, 'r', -.1 + .3 * sin(u * 12 + 2), .8, .2, .2); p[3] = (0, 0, 0); h.pose(p, (0, 0, 0), 0, M(t, .3, grands=1, ouvre=1., leve=1), (.1, -.1)); bascule(h, (.15 * sin(u * 3), 0, 1.0 - .25 * u), (-.75 + .35 * u, .30 - .5 * u, .35))
plan('tombe', 100.65, 101.7, ('vide', 'jour', {}), (0, -4.0, 1.7), (0, 0, 1.05), 26, 'heros', j_tombe, net=60)
def j_attrape(A, G, t):
    u = t - 101.7; b, h = A['barreau'], A['heros']; w = .10 * sin(u * 2.6) * (1 - .1 * u); k = pr(u, 0, .22); z = -.35 * (1 - k)
    p = debout(h, t, plus((-.12, 0, -.35 + .1 * sin(u * 2)), (0, 0, 0))); a = p[1]; [bras(p, c, (.55, -.2, -.65), (.35, -.5, .25 + .12 * sin(u * 6 + i)), .3) for i, c in enumerate('lr')]; jambe(a, h, 'l', .45 + .12 * sin(u * 5), .8, .08, .3); jambe(a, h, 'r', .10 + .12 * sin(u * 5 + 2), .5, .08, .3); p[3] = (0, 0, 0); h.pose(p, (0, 0, 0), .2, M(t, .3, grands=1. - .3 * pr(u, .8, 1.5), ouvre=.45 * (1 - pr(u, .5, 1.2)), inquiet=1., leve=.4), (-.35, .15)); bascule(h, (.36 + w, 0, .72 + z), (.06, w * .8, .25))
    p = debout(b, t, plus((-.35, 0, .30), hoche(t, 'barreau', 1.4)), (-.05, 0, 0)); a = p[1]; a['upperarm_r'] = (-.55, -.15, 1.); a['lowerarm_r'] = (-.45, -.10, 1.); a['upperarm_l'] = (.7, -.3, .1); a['lowerarm_l'] = (.3, -.5, .7 + .1 * sin(u * 4)); doigts(p[2], 1.3, 'r'); jambe(a, b, 'l', .25, 1.9, .06, 0); jambe(a, b, 'r', .15, 1.8, .10, 0); p[3] = (0, 0, 0); b.pose(p, (0, 0, 0), 0, parle('barreau', t, .1, sourire=.55, leve=.5, plisse=.2), (.2, -.2)); bascule(b, (-.45 + w * .4, .05, 2.42), (0, pi + .10 + w * .3, 0 + .15)); q = b.main('r'); c = h.M @ (h.W['neck_01'].to_translation() + Vector((0, .10, .02))); tenir(G['c'], q + (c - q) * .25, (q - c)); G['d'].location = (0, 0, 0)
plan('attrape', 101.7, 104.63, NV, (0, -3.7, 1.6), (.0, 0, 1.50), 25, 'barreau heros', j_attrape, prep=lambda: dict(c=crochet(), d=ob('poutre', Tas().cyl((-2.6, .22, 3.05), (1.2, .22, 3.05), .07, bois(0), 14).fin('poutre', .01, True))), net=0, fond='attrape')
# ============ 6. Barreau
OR_ = ('perchoir', 'jour', {})
def j_echelle(A, G, t):
    u = t - 104.63; b, h = A['barreau'], A['heros']; p = grimpe(b, .6 + .12 * sin(u * 2), (.0, 0, 0)); bras(p, 'l', (.45, .1, -.8), (.40, .35, -.2 + .1 * sin(u * 3)), .2); b.pose(p, (-.35, .32, .85), Y - .75, M(t, .1, sourire=.8, leve=.4), (.3, 0)); p = grimpe(h, 2.4, (-.2, 0, .3 * sin(u))); h.pose(p, (.42, .32, .15), Y + .85, parle('heros', t, .3, leve=.6, inquiet=.3), (-.3, .1))
def lieu_ech(h):
    mur_bleu(-18, 18, -12, 22, 1.3, .7, larg=.8, seed=8); quartier(-20, -3.4, -8, 16, 28, 1.3, (), 14); quartier(3.2, 20, -8, 16, 28, 1.3, (), 15); [P_(me_echelle(6.), (x, .78, z), (0, 0, 0), (1.25, 1.3, 1.)) for x in (-.36, .42) for z in (-6, -.2, 5.6)]; cumulus([(-60, 30, 8, 18)]); return eclairer(h)
plan('echelle', 104.63, 107.37, ('lieu_ech', 'jour', {}), (1.0, -3.6, 1.35), (0, .4, 1.75), 26, 'barreau heros', j_echelle, net=.3)
plan('ville', 107.37, 109.87, ('grande_vue', 'jour', {}), (62, -150, 70), (58, 0, 212), 20, '', None)
def grande_vue(h): grande_porte((0, 0, -20), 4.6); mer(120, -40, 8, 900, lambda x, y, s: y > -60 - s * 1.2, 20., 5, -400); return eclairer(h)
def j_main1(A, G, t):
    u = t - 109.87; b = A['barreau']; k = pr(u, .1, .8); p = grimpe(b, 1.4, plus((-.30, .04, -.12), hoche(t, 'barreau'))); bras(p, 'l', (.35, -.55, .85 + .1 * k), (.12, -.42, 1. + .03 * sin(u * 4)), .1); bras(p, 'r', (.25, -.75, .1), (-.1, -.5, 1), 1.1); b.pose(p, (0, .35, .75), 1.05, parle('barreau', t, .1, inquiet=.55, leve=.45, sourire=.2), (-.15, .25))
def lieu_main(h):
    mur_bleu(-16, 16, -10, 18, 1.3, 1., larg=.55, seed=4); bouton_or(1.9, 1.2, 4.9, 1.7); P_(me_echelle(6.), (0, .95, -3.2), (0, 0, 0), (1.2, 1.2, 1.)); cloute([(-2.4, 2.6), (-3.6, 1.4), (3.4, 1.8)], 1.28, .15); quartier(-20, -5, -8, 12, 20, 1.3, (), 14); return eclairer(h)
plan('main1', 109.87, 112.3, ('lieu_main', 'soir', {}), (-.95, -2.0, 1.95), (.10, .3, 2.45), 27, 'barreau', j_main1, net=.2, ouv=2.4)
def j_main2(A, G, t): u = t - 112.3; b = A['barreau']; k = pr(u, .1, 1.7); p = grimpe(b, 1.4, plus((-.45, .04, -.25), hoche(t, 'barreau'))); bras(p, 'l', (.30, -.35, .95), (.10 + .04 * sin(u * 5), -.30, 1.), .05); bras(p, 'r', (.25, -.75, .1), (-.1, -.5, 1), 1.1); b.pose(p, (0, .35, .80 + .12 * k), 1.0, parle('barreau', t, .1, inquiet=.8, leve=.6), (-.2, .35))
plan('main2', 112.3, 114.73, ('lieu_main', 'soir', {}), (-.4, -2.6, 1.7), (.55, .6, 3.15), 25, 'barreau', j_main2, net=.4, ouv=2.4)
XH, XB, XD = -.62, .42, 1.42       # places sur le banc
def banc(A, G, t, h=None, b=None, d=None, tasse_=True):
    """h, b, d = (tête, buste, mime, regard, bras) ; tous assis sur le banc"""
    if 'heros' in A:
        te, bu, m, r, f = h; a = A['heros']; p = assis_(a, t, te, bu); bras(p, 'r', (.22, -.35, -.95), (-.38, -1., .22), .9); bras(p, 'l', (.20, -.25, -1), (-.25, -1, -.12), .4); f and f(p); a.pose(p, (XH, .62, 0), .12, m, r)
        if 'ta' in G: q = a.main('r', .09); tenir(G['ta'], q + Vector((-.0, -.035, -.02)), (0, 0, 1))
    if 'barreau' in A: te, bu, m, r, f = b; a = A['barreau']; p = assis_(a, t, te, bu, ph=.2); bras(p, 'r', (.22, -.20, -1), (-.2, -1, -.15), .5); bras(p, 'l', (.22, -.20, -1), (-.25, -1, -.12), .5); f and f(p); a.pose(p, (XB, .62, 0), -.10, m, r)
    if 'dixmille' in A: te = d or (0, 0, .3 * sin(t * .8)); a = A['dixmille']; a.pose(assis_(a, t, te, ph=.4), (XD, .62, 0), -.2, M(t))
def ps(*q):
    def f():
        G = {}
        if 't' in q: G['ta'] = tasse()
        if 'c' in q: G['cr'] = crochet()
        if 'h' in q: G['th'] = theiere()
        if 'n' in q: G['noire'] = porte(0, True); G['noire'].location = (-2.55, .75, 0); G['noire'].rotation_euler = (0, 0, .30)
        return G
    return f
def j_tasse(A, G, t): u = t - 114.73; banc(A, G, t, h=(plus((-.02, .03, .45), hoche(t, 'heros')), (0, 0, .1), parle('heros', t, .3, leve=.45, inquiet=.25), (.35, .02), None))
plan('tasse', 114.73, 115.9, PE, (-.35, -1.75, 1.10), (-.55, .4, 1.02), 28, 'heros', j_tasse, prep=ps('t', 'n'), net=.4)
def j_the(A, G, t):
    u = t - 115.9; k = pr(u, 0, .35); f = lambda p: bras(p, 'r', (.45, -.75, -.42), (.55, -.85, .15), .9); banc(A, G, t, h=((.22, 0, .25), (0, 0, .1), M(t, .3, leve=.3, sourire=.2), (.2, -.2), None), b=(plus((.12, 0, -.55), hoche(t, 'barreau')), (.05, 0, -.15), parle('barreau', t, .1, fronce=.3), (-.3, -.1), f)); q = A['barreau'].main('r', .13); tenir(G['th'], q + Vector((-.14 + .03 * k, -.0, -.09 - .03 * k)), (-.45 * k, 0, 1), pi)
plan('the', 115.9, 117.25, PE, (.05, -2.0, 1.22), (-.08, .4, 1.05), 26, 'heros barreau', j_the, prep=ps('t', 'h', 'n'), net=.4)
plan('enbas', 117.25, 118.33, ('facade', 'soir', dict(vide=((0, 0, 3.2, 90),), z0=-90, z1=10, n=30)), (-.6, -5.2, 4), (0, -1.6, -60), 22, '', None)
def j_moust(A, G, t): u = t - 118.33; k = pr(u, .1, .4); banc(A, G, t, h=(plus((-.16 * k, .05, .35), hoche(t, 'heros')), (-.10 * k, 0, .1), parle('heros', t, .3, leve=.75, sourire=.55, plisse=.3), (.25, .05), lambda p: bras(p, 'l', (.35, -.30, -.85), (-.72, -.62, .38), .3)))
plan('moustache', 118.33, 119.73, PE, (-.62, -1.35, 1.24), (-.58, .4, 1.14), 29, 'heros', j_moust, prep=ps('t', 'n'), net=.4, ouv=1.8)
def j_trois_(A, G, t): u = t - 119.73; q = .05 * sin(u * 9) * pr(u, .3, .6); banc(A, G, t, h=((.05, 0, .55), (0, 0, .1), M(t, .3, triste=.5 * pr(u, .8, 1.4), inquiet=.5, leve=.2), (.35, 0), None), b=(plus((-.06 + q, 0, -.45), hoche(t, 'barreau')), (q, 0, -.1), parle('barreau', t, .1, sourire=.7, leve=.6), (-.3, 0), lambda p: bras(p, 'r', (.35, -.6, -.6), (.10, -.8, .75), .1)))
plan('trois', 119.73, 121.97, PE, (.35, -3.1, 1.32), (.35, .4, 1.06), 26, 'heros barreau dixmille', j_trois_, prep=ps('t', 'n'), net=.4)
def j_lui(A, G, t): u = t - 121.97; k = pr(u, 0, .5); banc(A, G, t, b=(plus((.10 * k, .02, -.18 + .08 * sin(u * .9)), hoche(t, 'barreau')), (.10 * k, 0, 0), parle('barreau', t, .1, fronce=.75, inquiet=.35, plisse=.15), (-.12, .0), None))
plan('lui', 121.97, 125.47, PE, (.30, -1.15, 1.24), (.41, .4, 1.17), 28, 'barreau', j_lui, net=.4, ouv=1.8)
def j_toque(A, G, t): u = t - 125.47; k = tapote(t, 125.75, 3, .22); no = pr(t, 126.5, 126.7); banc(A, G, t, b=(plus((.06, 0, -.25 + .30 * sin((t - 126.5) * 8) * no * (1 - pr(t, 127.1, 127.3))), hoche(t, 'barreau')), (.06, 0, 0), parle('barreau', t, .1, fronce=.5, leve=.3, grands=.3), (-.2, .0), lambda p: bras(p, 'r', (.55, -.55, -.35), (.15, -.55 - .22 * k, 1.), 1.5)))
plan('toque', 125.47, 127.37, PE, (.10, -1.75, 1.22), (.36, .4, 1.10), 27, 'barreau', j_toque, net=.4)
def j_repondu(A, G, t): u = t - 127.37; banc(A, G, t, h=(plus((.03, .02, .42), hoche(t, 'heros')), (.05, 0, .1), parle('heros', t, .3, inquiet=.8, leve=.35, grands=.3), (.3, .02), None))
plan('repondu', 127.37, 128.63, PE, (-.35, -1.20, 1.22), (-.56, .4, 1.15), 29, 'heros', j_repondu, prep=ps('t', 'n'), net=.4, ouv=1.8)
def pronde(): o = porte_ronde(); L = [entaille(k, o) for k in (0, 1)]; l = bpy.data.lights.new('br', 'POINT'); l.color = (1, .16, .04); l.shadow_soft_size = .1; q = lier(bpy.data.objects.new('br', l)); return dict(o=o, L=L, l=l, q=q, e=ob('etin', Tas().rev((0, 0, 0), [(0, .001), (-.01, .012), (-.02, .001)], lueur('etin', (1, .7, .3), 60), n=8).fin('etin', 0)))
def ronde_(G, t, ks): o = G['o']; o.location = (0, .55, .02); o.rotation_euler = (-.12, 0, 0); G['q'].location = (0, .1, .75); s = 0; [(setattr(e, 'scale', (1, 1, max(.001, k))), setattr(e, 'location', (0, 0, .92 * (1 - k))), setattr(e, 'hide_render', k < .01)) for (e, m), k in zip(G['L'], ks)]; G['l'].energy = sum(ks) * (3.2 + .6 * sin(t * 9)); [m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].__setattr__('default_value', 1.1 + .3 * sin(t * 7 + i)) for i, (e, m) in enumerate(G['L'])]
def j_deux(A, G, t): ronde_(G, t, (1, 1)); G['e'].hide_render = True
RO = dict(prep=pronde)
plan('deuxfois', 128.63, 130.13, PR, (.05, -1.55, 1.0), (0, .5, .66), 27, '', j_deux, net=.5, **RO)
def j_poli(A, G, t): u = t - 130.13; k = pr(u, .05, .35); banc(A, G, t, b=(plus((-.04, .10 * k, -.22), hoche(t, 'barreau')), (0, 0, 0), parle('barreau', t, .1, leve=.95 * k, sourire=.55, triste=.1), (-.15, .0), lambda p: [bras(p, c, mele((.22, -.20, -1), (.50, -.25, -.75), k), mele((-.22, -1, -.15), (.75, -.65, .28), k), .1) for c in 'lr']))
plan('poli', 130.13, 131.2, PE, (.28, -1.75, 1.24), (.40, .4, 1.10), 26, 'barreau', j_poli, net=.4, fond='toque')
def j_grave(A, G, t): a, b = pr(t, 131.75, 132.35), pr(t, 133.2, 133.9); ronde_(G, t, (a, b)); w = 0 < a < 1 or 0 < b < 1; k = 0 if b <= 0 else 1; q = (a, b)[k]; G['e'].hide_render = not w; G['e'].location = Vector((0, .55, .02)) + Euler((-.12, 0, 0)).to_matrix() @ Vector((-.13 + .17 * k, -.07, .92 - .56 * q)); G['e'].scale = (1 + .5 * sin(t * 50),) * 3
plan('grave', 131.2, 134.97, PR, (-.45, -1.05, 1.05), (0, .5, .68), 27, '', j_grave, net=.5, **RO)
def j_ferme(A, G, t): u = t - 134.97; banc(A, G, t, h=(plus((.03, .02, .52), hoche(t, 'heros')), (.05, 0, .1), parle('heros', t, .3, inquiet=.95, grands=.35, triste=.35 * pr(t, 136.5, 137.2)), (.35, .02), None), b=(plus((.12 + .16 * pr(t, 137.2, 137.8), 0, -.50), hoche(t, 'barreau')), (.06, 0, -.1), parle('barreau', t, .1, fronce=.6, inquiet=.5, serre=.1), (-.3, -.05), None))
plan('ferme', 134.97, 139.47, PE, (-.15, -1.95, 1.24), (-.10, .4, 1.10), 26, 'heros barreau', j_ferme, prep=ps('t', 'n'), net=.4, face=.8)
def rit(t): return .045 * sin(t * 26)
def j_rire_(A, G, t): u = t - 139.47; k = 1 - pr(t, 140.6, 141.); banc(A, G, t, b=(plus((-.28 * k + rit(t) * k, .06 * sin(u * 3), -.22), hoche(t, 'barreau')), (-.10 * k + rit(t) * k, 0, 0), parle('barreau', t, .1, sourire=.95, dents=.25 * k, ouvre=.35 * k, plisse=.6 * k, leve=.5, cligne=.55 * k), (-.2, 0), lambda p: [bras(p, 'l', mele((.45, -.3, -.7), (.35, -.55, -.7), 1 - k), mele((-.75, -.65, -.05), (.35, -1, .2), 1 - k), .3), bras(p, 'r', (.35, -.35, -.8), mele((-.65, -.8, .0), (.75, -.8, .25), 1 - k), .2)]))
plan('rire', 139.47, 141.8, PE, (.28, -1.65, 1.26), (.40, .4, 1.13), 27, 'barreau', j_rire_, net=.4, fond='rire')
def j_rassure(A, G, t): u = t - 141.8; k = pr(u, .1, .7); banc(A, G, t, h=((.10 - .10 * k, .06 * k, .38), (-.04 * k, 0, .1), M(t, .3, sourire=.65 * k, inquiet=.6 * (1 - k), leve=.3), (.3, -.05), None))
plan('rassure', 141.8, 142.9, PE, (-.42, -1.25, 1.22), (-.57, .4, 1.13), 29, 'heros', j_rassure, prep=ps('t', 'n'), net=.4, fond='repondu', ouv=1.8)
def j_doigts(A, G, t):
    u = t - 142.9; b = A['barreau']; k = pr(t, 144.0, 144.7); w = u * 13; te = plus((.22 - .10 * k, 0, -.40), hoche(t, 'barreau'))
    def f(p):
        bras(p, 'r', mele((.30 - .10 * u, -.55, -.80), (.50, -.80, -.10), k), mele((.30 - .30 * u, -.95, -.18), (.12, -.50, .55 + .55 * k), k), 1.5)
        for q, ph in (('index', 0), ('middle', pi)): p[2][f'{q}_01_r'] = Quaternion((1, 0, 0), .35 + .45 * sin(w + ph)); p[2][f'{q}_02_r'] = Quaternion((1, 0, 0), .25); p[2][f'{q}_03_r'] = Quaternion((1, 0, 0), .10)
    banc(A, G, t, b=(te, (.10, 0, -.10), parle('barreau', t, .1, leve=.7, sourire=.55 * k, plisse=.2), (-.25, -.2 + .15 * k), f))
plan('doigts', 142.9, 146.03, PE, (-.25, -1.65, 1.22), (.22, .4, 1.02), 26, 'barreau', j_doigts, net=.15, pas=2)
def j_idee(A, G, t): u = t - 146.03; k = pr(u, .15, .45); banc(A, G, t, h=(plus((-.14 * k, .06, .30), hoche(t, 'heros')), (.0, 0, .1), parle('heros', t, .3, leve=.95 * k, grands=.5 * k, sourire=.2), (.25, .28 * k), None))
plan('idee', 146.03, 147.33, PE, (-.50, -1.25, 1.22), (-.57, .4, 1.14), 29, 'heros', j_idee, prep=ps('t', 'n'), net=.4, fond='repondu', ouv=1.8)
def tient_cr(A, G, t, ax=(0, -.1, 1)): q = A['barreau'].main('l', .09); tenir(G['cr'], q + Vector((0, 0, .06)), ax)
def j_crochet(A, G, t): u = t - 147.33; k = pr(u, .1, .5); banc(A, G, t, b=((.28 * k, 0, .18 * k), (.04, 0, 0), M(t, .1, leve=.7, inquiet=.3), (.1, -.3 * k), lambda p: bras(p, 'l', (.25, -.55, -.75), (-.32, -.80, .62), 1.2))); tient_cr(A, G, t)
plan('crochet', 147.33, 148.43, PE, (.25, -1.45, 1.24), (.42, .4, 1.08), 27, 'barreau', j_crochet, prep=ps('c'), net=.3, fond='crochet')
def j_trou(A, G, t):
    u = t - 148.43; k = pr(u, .1, 1.5); b = A['barreau']; p = debout(b, t, plus((-.45, 0, .15), hoche(t, 'barreau')), (-.05, 0, 0)); bras(p, 'r', (.35, -.45, .80), (.05, -.30, 1.), 1.3); b.pose(p, (1.72, .55, .66 + .34 * k), Y - .35, parle('barreau', t, .1, leve=.8), (0, .3)); q = b.main('r', .09); tenir(G['cr'], q + Vector((0, 0, .10)), (.0, .35, 1))
plan('trou', 148.43, 151.13, PE, (.45, -1.9, 2.35), (1.9, 1.2, 3.12), 26, 'barreau', j_trou, prep=ps('c'), net=1.1)
def j_pense(A, G, t):
    u = t - 151.13; k = pr(u, .8, 1.6); banc(A, G, t, b=(plus((.18 * (1 - k) - .06 * k, .05, -.10 - .12 * k), hoche(t, 'barreau')), (0, 0, 0), parle('barreau', t, .1, leve=.75, inquiet=.75, sourire=.45 * k, grands=.35 * k), (-.05, -.25 * (1 - k) + .15 * k), lambda p: bras(p, 'l', (.25, -.55, -.75), (-.32, -.80, .55), 1.2))); tient_cr(A, G, t)
plan('pense', 151.13, 155.83, PE, (.30, -1.35, 1.25), (.42, .4, 1.11), 28, 'barreau', j_pense, prep=ps('c'), net=.35, fond='crochet')
def j_ensemble(A, G, t): u = t - 155.83; r = rit(t); banc(A, G, t, h=((-.18 + r, 0, .45), (r, 0, .1), M(t, .3, sourire=1, dents=.3, ouvre=.35, plisse=.5, cligne=.4), (.3, 0), None), b=((-.22 - r, 0, -.4), (-r - .05, 0, -.1), M(t, .1, sourire=1, ouvre=.45, plisse=.5, cligne=.4), (-.3, 0), lambda p: bras(p, 'r', (.75, -.35, -.15), (.75, -.45, .3), .2)), d=(-.1 + r * .6, 0, .35))
plan('ensemble', 155.83, 157.37, PE, (.40, -4.6, 1.75), (.45, .8, 1.75), 24, 'heros barreau dixmille', j_ensemble, prep=ps('t', 'n'), net=1)
# ============ 7. le troisième Huissier
def debris(n, seed=3):
    g = R(seed); L = []; M_ = [me_tonneau(), me_caisse(), Tas().box((0, 0, 0), (.16, 1.1, .05), planche()).fin('pl_', .005), Tas().box((0, 0, 0), (.2, .6, .05), peint(0)).fin('pl2', .005)]
    for k in range(n): L.append((ob('debris', M_[int(g.choice([0, 1, 2, 2, 3, 3]))]), g.uniform(-1, 1, 3), g.uniform(-5, 5, 3), g.uniform(0, 1)))
    return L
def j_secousse(A, G, t):
    u = t - 157.37
    for o, x, w, p in G['d']: v = u + p * .8 - .3; o.location = (x[0] * 5.5, -1.6 + x[1], 5.6 + x[2] * 1.5 - 4.9 * max(0, v) ** 2 - 1.2 * v); o.rotation_euler = tuple(w * u); o.scale = (.8,) * 3
    for i, (n, x) in enumerate((('gens1', -.7), ('gens2', .7))): a = A[n]; p = debout(a, t, (-.4, 0, .3 * sin(u * 9 + i)), (.1 * sin(u * 23), .1 * sin(u * 19 + i), 0), ph=i * .3); mainsenlair(p, t * 3, pr(u, .1, .4)); a.pose(p, (x, -.7, 0), .1, M(t, i * .3, grands=1, ouvre=.7, inquiet=1, leve=.6), (0, .3))
plan('secousse', 157.37, 158.5, ('facade', 'soir', dict(vide=((0, 0, 3.4, 3.),), n=28)), (.3, -5.6, 1.5), (.0, 0, 1.75), 25, 'gens1 gens2', j_secousse, prep=lambda: dict(d=debris(34), s=ob('stand', me_auvent(0, 3.)), p=[ob('pl', me_plate(4., 2.4, 0))]), net=-1)
def j_maporte(A, G, t):
    u = t - 158.5; h = A['heros']; k = pr(u, .9, 1.5); p = debout(h, t, plus((.0, 0, -.65 + .75 * k), hoche(t, 'heros')), (0, 0, -.25 + .25 * k)); bras(p, 'r', mele((.75, -.35, -.25), (.35, -.25, -.9), k), mele((.95, -.2, .10), (.15, -.7, -.5), k), .3); h.pose(p, (-.55, -.35, 0), -.10, parle('heros', t, .3, grands=.75, inquiet=.95, leve=.3), (-.35 + .4 * k, 0)); G['noire'].location = (-1.95, .55, 0)
plan('maporte', 158.5, 160.77, PE, (-.55, -2.9, 1.42), (-.80, .2, 1.32), 27, 'heros', j_maporte, prep=ps('n'), net=-.35)
def pied(h):
    t = Tas(); [t.box((x, y, -.3), (1.9, 2.9, .6), pierre_(int(abs(x * 7 + y)) % 2)) for x in np.arange(-11, 12, 2.) for y in np.arange(-24, 104, 3.)]; P_(t.fin('dalles', .04), ombre=True); grande_porte((-6, 112, 0), 1.6); mer(60, -14, 8, 400, lambda x, y, s: abs(x) < 14 + s * 1.7, 8., 5); return eclairer(h)
def j_bas2(A, G, t): u = t - 160.77; z = A['huissier']; z.pose(marche(z, u * 3.6, .06), (1.6, 3 + u * .75, 0), Y, M(t), ech=1.12); tenir(G['canne'], z.main('r'), (0, .15 * sin(u * 3.6), 1))
plan('bas2', 160.77, 163.67, ('pied', 'soir', {}), (4.2, -7.5, .9), (1.5, 112, 33), 17, 'huissier', j_bas2, prep=lambda: dict(canne=canne()), net=20)
PS = ('paroi_sol', 'couchant', {}); PC = dict(prep=lambda: dict(canne=canne()))
def marche_h(A, G, t, u, x, y, cap, ech=1.12, mime=None, tete=(0, 0, 0)): z = A['huissier']; z.pose(marche(z, u * 3.7, .06, tete), (x, y, 0), cap, mime or M(t, .4, fronce=.3, serre=.2), ech=ech); q = z.main('r'); tenir(G['canne'], q, (.0, -.14 * sin(u * 3.7), 1)); return z
def j_monte(A, G, t): u = t - 163.67; marche_h(A, G, t, u, .75, 1.6 - u * .55, .22)
plan('monte', 163.67, 167.0, PS, (-.35, -3.0, .85), (.25, 1.5, 1.45), 24, 'huissier', j_monte, net=1, face=.8, **PC)
def j_fl1(A, G, t): u = t - 167; marche_h(A, G, t, u, .4, 13 - u * .6, 0); duo(A, G, t, u, x=(-.72, 1.02), y=(-.6, .3), cap=(Y - .2, Y), marche_=(u * 5, u * .2) if False else None, m=M(t))
plan('fl1', 167.0, 168.1, CHR, (.1, -3.6, 1.6), (.3, 13, 1.35), 40, 'huissier heros dixmille', j_fl1, net=13, ouv=1.2, **PC)
def j_fl2(A, G, t): u = t - 168.1; marche_h(A, G, t, u, -.2, 9.5 - u * .5, .05)
plan('fl2', 168.1, 169.2, CP_, (.1, -4.5, 1.9), (-.1, 9, 1.3), 36, 'huissier', j_fl2, net=9, ouv=1.2, **PC)
def j_fl3(A, G, t): j_sil(A, G, t, .2, .45, 169.2)
plan('fl3', 169.2, 170.33, ('colline', 'nuit', {}), (.4, -5.0, .55), (.75, 0, 1.45), 30, 'huissier', j_fl3, net=60, face=.02, **PC)
def j_peur(A, G, t): u = t - 170.33; q = .012 * sin(u * 40); banc(A, G, t, h=(plus((.32 + q, 0, .10), hoche(t, 'heros')), (.18, 0, 0), M(t, .3, grands=1., inquiet=1, ouvre=.3, leve=.4), (.05, -.25), None), b=(plus((.28 - q, 0, -.05), hoche(t, 'barreau')), (.18, 0, 0), parle('barreau', t, .1, grands=1., inquiet=1, leve=.5, triste=.4), (-.05, -.25), None))
plan('peur', 170.33, 172.03, PE, (-.10, -2.05, .95), (-.10, .4, 1.10), 26, 'heros barreau', j_peur, prep=ps('n'), net=.4)
def j_epee(A, G, t):
    u = t - 172.03; d = A['dixmille']; k = pr(u, .1, .6); w = pr(u, .75, 1.15); p = debout(d, t, (.05, 0, .2), (.05, 0, .25 - .35 * k), ec=.16); bras(p, 'r', mele((-.25, -.55, -.75), (.75, -.2, .55), k), mele((-.8, -.5, .0), (.15, -.25, 1.), k), 1.5); bras(p, 'l', (.45, -.45, -.65), (.1, -.95, .15), .9); d.pose(p, (-.1, 0, 0), .15, M(t)); q = d.main('r', .09); ax = Vector(mele((.9, .1, -.2), (-.15, -.1, 1.), k)); tenir(G['e'], q, ax); z = A['huissier']; z.pose(marche(z, u * 3.7, .05), (1.28, -1.25 + u * .22, 0), Y + .15, M(t), ech=1.12)
plan('epee', 172.03, 173.67, PS, (.75, -3.4, .95), (.15, 0, 1.42), 24, 'dixmille huissier', j_epee, prep=lambda: dict(e=epee()), net=0, face=.6)
def j_choc(A, G, t):
    u = t - 173.67; d = A['dixmille']; k = pr(u, .08, .7); p = debout(d, t, (-.2, .1, 0), (-.1, 0, 0), ec=.2); [bras(p, c, (.8, -.6 * k, .3), (.4, -.8, .3), .4) for c in 'lr']; jambe(p[1], d, 'l', .8, .5, .15, .2); jambe(p[1], d, 'r', .5, .7, .15, .2); p[3] = (0, 0, 0); d.pose(p, (0, 0, 0), 0, M(t)); bascule(d, (-.75 - .3 * k, .2 + 3.4 * k, 1.05 + .75 * sin(k * pi) - .4 * k), (-.2 - 1.1 * k, .5 * k, 0)); G['e'].location = (.9 * k + .3, 1.6 * k, 1.6 + .9 * k); G['e'].rotation_euler = (3 * u, 9 * u, 0); z = A['huissier']; p = debout(z, t, (.0, 0, 0), ec=.05); bras(p, 'r', (.55, -.75, .15), (.15, -1, .10), .9); z.pose(p, (1.25, -.75, 0), Y + .25, M(t), ech=1.12); tenir(G['canne'], z.main('r'), (-.3, 1., .1))
plan('choc', 173.67, 174.53, PS, (.55, -3.7, 1.25), (.15, 0, 1.40), 22, 'dixmille huissier', j_choc, prep=lambda: dict(e=epee(), canne=canne()), net=0, face=.6, pas=1, fond='choc')
def j_avance(A, G, t):
    u = t - 174.53; marche_h(A, G, t, u, -1.0 + u * .55, 0, Y / 2 + .12)
    for o, x, w, p in G['d']: v = u * 1.0 + p * 1.6 - .7; o.hide_render = v < 0; o.location = (5.0 - 5.2 * v + x[0], x[1] * 1.5 + (.9 if x[1] > 0 else -.9), 2.3 + x[2] * .9 - 1.1 * v * v); o.rotation_euler = tuple(w * u); o.scale = (.7,) * 3
plan('avance', 174.53, 176.1, PS, (.3, -5.0, 1.0), (.2, 0, 1.30), 25, 'huissier', j_avance, prep=lambda: dict(canne=canne(), d=debris(16, 5)), net=0, face=.18)
def j_huis(A, G, t):
    u = t - 176.1; h = A['heros']; k = pr(u, .05, .25); p = debout(h, t, plus((.08, 0, -.1), hoche(t, 'heros')), (.08, 0, -.2 + .3 * k), ec=.18); bras(p, 'l', mele((.6, .2, .5), (.35, -1., .12), k), mele((.2, .1, 1), (.02, -1, .15), k), .02); bras(p, 'r', (.75, .15, -.6), (.5, -.4, -.4), 1.2); h.pose(p, (0, .15, 0), .05, parle('heros', t, .3, fronce=1., ouvre=.35, dents=.35, plisse=.2), (0, -.05)); G['noire'].location = (-1.9, .85, 0)
plan('huisclos', 175.6, 176.93, PE, (.15, -2.4, 1.0), (0, .2, 1.42), 25, 'heros', j_huis, prep=ps('n'), net=0)
P[-1].a = 176.1
def pmurs():
    g = R(9); L = []
    for k in range(26): x = 1.25 + .0 * k; o = ob('pl', Tas().box((0, 0, 1.6), (.10, .30, 3.2 * g.uniform(.75, 1.05)), planche() if k % 3 else bleu(1, 1.)).fin(f'pm{k}', .006)); L.append((o, (k - 13) * .305, g.uniform(0, 1), g.uniform(-1, 1, 3)))
    return dict(canne=canne(), L=L)
def j_murs(A, G, t):
    u = t - 176.93; X = 1.15; x = -1.6 + u * .95; marche_h(A, G, t, u, x, 0, Y / 2 + .12); tb = (X - .45 + 1.6) / .95
    for o, y, p, w in G['L']:
        k = pr(u, .10 + abs(y) * .10 + p * .1, .45 + abs(y) * .10 + p * .1); e = max(0, u - tb - abs(y) * .10) if abs(y) < 1.25 else 0; o.location = (X + 1.5 * e * (1 + p) + 0, y + w[1] * e * .8, -3.4 * (1 - k) + max(-1.2, .9 * e * abs(w[2]) - 2.2 * e * e)); o.rotation_euler = (w[0] * e * 1.5, 1.1 * e + w[1] * e, w[2] * e * 1.2)
plan('murs', 176.93, 180.33, PS, (-.3, -6.4, 1.5), (.45, 0, 1.35), 26, 'huissier', j_murs, prep=pmurs, net=0, face=.18)
def j_stupeur(A, G, t): u = t - 180.33; h = A['heros']; h.pose(debout(h, t, (.10 + .02 * sin(u * 20), 0, .0), (.05, 0, 0)), (0, 0, 0), .04, M(t, .3, grands=1., inquiet=1., ouvre=.30 * pr(u, .3, .8), leve=.5), (0, -.10))
plan('stupeur', 180.33, 181.93, PE, (.05, -1.30, 1.62), (0, 0, 1.66), 31, 'heros', j_stupeur, net=0, ouv=1.4)
def j_sommation(A, G, t): u = t - 181.93; z = A['huissier']; p = debout(z, t, plus((.05, 0, 0), hoche(t, 'huissier', .5))); bras(p, 'r', (.35, -.35, -.85), (.05, -.9, .05), 1.1); z.pose(p, (0, 0, 0), .04, parle('huissier', t, .4, fronce=.55, serre=.1, plisse=.25), (0, 0), ech=1.12); tenir(G['canne'], z.main('r'), (0, 0, 1))
plan('sommation', 181.93, 183.6, PS, (.12, -2.7, 1.35), (.02, 0, 1.70), 27, 'huissier', j_sommation, net=0, face=.75, ouv=1.8, **PC)
def j_leve2(A, G, t): u = t - 183.6; k = pr(u, .3, .9); b = A['barreau']; b.pose(debout(b, t, (.25 - .70 * k, 0, .10 * k), (.05 - .08 * k, 0, 0)), (0, 0, 0), .05, M(t, .1, inquiet=1. - .3 * k, grands=.4, leve=.5 * k, serre=.2, fronce=.4 * k), (.0, -.3 + .65 * k))
plan('leve2', 183.6, 185.13, PE, (.02, -1.45, 1.52), (0, 0, 1.60), 30, 'barreau', j_leve2, net=0, ouv=1.6, fond='stupeur')
def j_saut(A, G, t):
    u = t - 185.13; k = pr(u, .15, .85); b = A['barreau']; p = grimpe(b, 1.2, (-.45, 0, 0)); bras(p, 'r', (.22, -.40, .95), (.05, -.25, 1.), 1.2 if k < .5 else .1); bras(p, 'l', mele((.35, -.6, .3), (.25, -.3, .95), k), mele((.1, -.4, 1), (.05, -.25, 1), k), 1.2); jambe(p[1], b, 'l', .35 - .35 * k, .9 - .5 * k, .1, .3); jambe(p[1], b, 'r', .9 - .7 * k, 1.5 - .9 * k, .1, .3); b.pose(p, (0, 0, 0), 0, parle('barreau', t, .1, fronce=.8, dents=.3, ouvre=.2)); bascule(b, (1.55 + .45 * k, .55, 1.75 + 1.75 * k + .25 * sin(k * pi)), (.05, -.10 * k, Y - .45)); G['cr'].location = (2.05, 1.08, 3.42); G['cr'].rotation_euler = (-.9, 0, 1.57)
plan('saut', 185.13, 186.9, PE, (.2, -3.4, 1.5), (1.95, 1.0, 3.75), 22, 'barreau', j_saut, prep=ps('c'), net=1)
def j_mainor(A, G, t):
    u = t - 186.9; b = A['barreau']; k = pr(u, .05, .4); p = debout(b, t, (-.25, 0, .1), (-.05, 0, 0)); bras(p, 'r', (.30, -.70, .55), (-.02, -.75, .75), .0); bras(p, 'l', (.35, -.5, .6), (.1, -.6, .8), .9); b.pose(p, (.34, 1.27 - .20 * (1 - k), .55), Y - .25, M(t))
plan('mainor', 186.9, 189.07, ('vers_or', 'soir', {}), (-.75, -1.35, 2.45), (.25, 1.6, 2.35), 28, 'barreau', j_mainor, net=.6, ouv=2.4)
def por(): l = bpy.data.lights.new('or', 'AREA'); l.energy = 60; l.size = 1.4; l.color = (1, .74, .32); o = lier(bpy.data.objects.new('or', l)); o.location = (.7, -.8, 2.9); o.rotation_euler = (Vector((0, 0, 1.6)) - o.location).to_track_quat('-Z', 'Y').to_euler(); return dict(l=l)
def j_or(A, G, t): u = t - 189.07; b = A['barreau']; p = debout(b, t, (-.42, .05, .25), (-.08, 0, 0)); bras(p, 'l', (.45, -.55, .55), (.1, -.35, 1.), .2); b.pose(p, (0, 0, 0), .25, M(t, .1, grands=.7, leve=.9, inquiet=.8, sourire=.55, ouvre=.22), (.2, .3)); G['l'].energy = 60 + 60 * pr(u, .2, 1.)
plan('or', 189.07, 190.3, ('vers_or', 'soir', {}), (-.35, -1.75, 1.42), (.12, 0, 1.68), 28, 'barreau', j_or, prep=por, net=0, ouv=2)
def j_chute(A, G, t):
    u = t - 190.3; h = A['heros']; p = debout(h, t, (-.3, 0, .2)); [bras(p, c, (.85, -.5, .45 + .2 * sin(u * 14 + i)), (.35, -.7, .8), .05) for i, c in enumerate('lr')]; jambe(p[1], h, 'l', .9, 1.1, .2, .2); jambe(p[1], h, 'r', .4, .8, .2, .2); p[3] = (0, 0, 0); h.pose(p, (0, 0, 0), 0, M(t, .3, grands=1, ouvre=1, leve=.9, inquiet=1), (0, .2)); bascule(h, (.1 * u, -1.75, 1.6 - 3.2 * u - 3.5 * u * u), (-1.25, .2 + .5 * u, .15))
plan('chute', 190.3, 191.1, ('facade', 'soir', dict(vide=((0, 0, 3.2, 90),), z0=-90, z1=10, n=30)), (-.4, -1.9, 4.2), (0, -1.0, -30), 20, 'heros', j_chute, net=30, pas=1)
P.sort(key=lambda p: (p.a, p.b == p.a))
if __name__ == '__main__':
    q = [p for p in P if p.b > p.a]; [print('TROU', a.nom, a.b, b.nom, b.a) for a, b in zip(q, q[1:]) if abs(a.b - b.a) > .001]; print(len(P), 'plans', len({p.fond for p in P}), 'fonds', sum((round(p.b * 30) - round(p.a * 30)) // p.pas for p in q if p.jeu), 'images de jeu')
