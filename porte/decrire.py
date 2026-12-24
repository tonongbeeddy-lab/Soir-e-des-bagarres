# plans.py -> plans.json (minutage, caméra, points projetés à l'écran), lu par monter.py
from plans import *; import json
def proj(p, q):
    d = (Vector(p.cible) - Vector(p.cam)).to_track_quat('-Z', 'Y').to_matrix(); v = d.transposed() @ (Vector(q) - Vector(p.cam)); f = p.foc / 24 * 1920; return [960 + f * v.x / -v.z, 540 - f * v.y / -v.z, f / -v.z]
json.dump([dict(nom=p.nom, a=p.a, b=p.b, fond=p.fond, haut=p.haut, heure=p.lieu[1], lieu=p.lieu[0], jeu=bool(p.jeu), feu=proj(p, (0, -.2, .08)) if p.nom in ('camp1', 'camp2', 'eteint') else None) for p in P], open('plans.json', 'w'), indent=0)
