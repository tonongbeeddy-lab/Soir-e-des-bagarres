"""Le Baron, sculpté dans Blender : colosse (corps M4), grosse barbe bouclée, bandana, casque audio, débardeur côtelé, ceinture de force et tatouages.

Usage : python tools/build_baron.py <dossier makehuman-data/package> <sortie> <image de référence des tatouages>
Reprend la sculpture du héros (tools/build_heros.py) avec une autre carrure ; ses pièces sont dans baron_pieces.py. Écrit baron.json / baron.bin et leurs textures.
"""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
HS = open(_d + '/build_heros.py').read()
def bout(a, b, *subs):
    """Exécute un passage de build_heros.py, avec quelques remplacements vérifiés."""
    s = HS[HS.index(a):HS.index(b)]
    for x, y in subs: assert x in s, x; s = s.replace(x, y)
    exec(compile(s, 'build_heros.py', 'exec'), globals())
bout('import sys, os', 'def both(n)')
def both(n): return T('armslegs/l-' + n) + T('armslegs/r-' + n)
def yeux2(**k): return sum((w * (T('eyes/l-eye-' + n.replace('_', '-')) + T('eyes/r-eye-' + n.replace('_', '-'))) for n, w in k.items()), np.zeros((NV, 3)))

# ================================================================ carrure : épaules, bras et cou énormes, visage large
V = V0 + macro('male', 'young', 'max', 'average') * .62 + macro('male', 'young', 'max', 'max') * .38
V = V + T('torso/torso-vshape-more') * .85 + T('torso/torso-muscle-pectoral-incr') * 1.0 + T('torso/torso-muscle-dorsi-incr') * 1.0 + T('torso/torso-scale-horiz-incr') * .35 + T('stomach/stomach-tone-incr') * .7 + T('stomach/stomach-pregnant-decr') * .5 + T('neck/neck-scale-horiz-more') * .7 + T('neck/neck-scale-vert-less') * .35 \
      + both('upperarm-muscle-incr') * 1.35 + both('upperarm-shoulder-muscle-incr') * 1.25 + both('upperarm-scale-horiz-incr') * .35 + both('upperarm-scale-depth-incr') * .3 + both('lowerarm-muscle-incr') * 1.25 + both('lowerarm-scale-horiz-incr') * .35 + both('lowerarm-scale-depth-incr') * .3 + both('hand-scale-incr') * .3 + both('upperleg-muscle-incr') * .4 + both('lowerleg-muscle-incr') * .15
VISAGE = Fv(cheek_volume_inflate=.6, cheek_bones_out=.35, chin_width_max=.45, nose_scale_horiz_incr=.42, nose_flaring_incr=.45, nose_volume_potato=.3, nose_scale_vert_decr=.1, mouth_lowerlip_volume_inflate=.32, mouth_upperlip_volume_inflate=.22, mouth_scale_horiz_incr=.15, head_square=.15, head_round=.35) \
         + E(eyebrows_LR_down=.22, eye_LR_slit=-.14, mouth_corner_puller=-.16) + yeux2(size_big=.12, corner2_up=-.1)
V = V + CALME + VISAGE
def ampleur(V, tete, haut, bas):
    """Tête un peu plus grande, bras épaissis autour de leur os."""
    J = joints(V); w = np.clip(WB[:, [BI[k] for k in ('head', 'eyeL', 'eyeR')]].sum(1), 0, 1)[:, None]; P = V + (V - (J[BI['head']] + [0, -.15, .05])) * w * tete
    for s in 'LR':
        for o, f, k in (('uarm', 'farm', haut), ('farm', 'hand', bas)):
            a, e = J[BI[o + s]], J[BI[f + s]]; ax = (e - a) / np.linalg.norm(e - a); t = np.clip((V - a) @ ax / np.linalg.norm(e - a), 0, 1); q = V - a - np.outer((V - a) @ ax, ax); P += q * (WB[:, BI[o + s]] * k * np.interp(t, [0, .25, .6, .9, 1], [.35, 1, 1, .8, .45]))[:, None]
    return P
V = ampleur(V, .09, .20, .16); VB = V.copy()
exec(HS[HS.index('V = V0 + macro('):HS.index('J = joints(V); BQ4')]); VREF, V = V, VB          # visage du héros : sert de repère pour placer la barbe
bout('J = joints(V); BQ4', '# triangles du corps cachés', ("a, e = J[BI['uarmL']], J[BI['farmL']]", "a, e = J[BI['uarmR']], J[BI['farmR']]"), ('o *= np.sign(o[0]); q = P - a; return', 'o *= -np.sign(o[0]); q = P - a; return'), ("WB[BQ4][..., BI['uarmL']] > .45", "WB[BQ4][..., BI['uarmR']] > .45"))
exec(compile(open(_d + '/baron_pieces.py').read(), 'baron_pieces.py', 'exec'))
