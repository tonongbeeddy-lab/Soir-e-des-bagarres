# Extrait le logo de l'affiche : séparation des encres rouge et verte du fond jaune, agrandi et lissé, un calque par pièce.
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web', 'logo'); os.makedirs(D, exist_ok=True)
x0, y0, x1, y1 = 134, 182, 566, 300; c = im[y0:y1, x0:x1]; fond = np.median(np.r_[c[:3].reshape(-1, 3), c[-3:].reshape(-1, 3)], 0); R, V = np.array([140, 3, 3.]), np.array([8, 92, 10.]); M = np.stack([(R - fond)[:2], (V - fond)[:2]], 1); ab = ((c - fond)[..., :2]) @ np.linalg.inv(M).T; k = 10
rg, ve = [nd.gaussian_filter(nd.zoom(np.clip(ab[..., i], 0, 1), k, order=3), 3.2) for i in (0, 1)]
net = lambda a: np.clip((a - .5) * 7 + .5, 0, 1)
tot = np.clip(rg + ve, 0, 1); A = net(tot); estrouge = rg > ve; lab, n = nd.label(tot > .5); H, W = tot.shape; pieces = {}
def sauve(nom, a, col): Image.fromarray(np.dstack([np.full((H, W), col[i], np.uint8) for i in range(3)] + [(a * 255).astype(np.uint8)])).save(f'{D}/{nom}.png')
RO, VE = (140, 4, 6), (0, 90, 14); xx = np.arange(W)[None] / k; droite = xx > 160
def famille(m):
    """garde les composantes utiles d'un masque"""
    l, n = nd.label(m); t = nd.sum(m, l, range(1, n + 1)); return [(l == i + 1, t[i], nd.center_of_mass(l == i + 1)) for i in np.argsort(-np.array(t)) if t[i] > 700]
ds = nd.gaussian_filter
g = famille((ve > .5) & (ve > rg) & ~droite); r = famille((rg > .5) & (rg >= ve) & ~droite)
for i, (m, t, cm) in enumerate(g): print('vert', i, int(t), [round(q / k) for q in cm])
for i, (m, t, cm) in enumerate(r): print('rouge', i, int(t), [round(q / k) for q in cm])
def adoucir(m): return np.clip((ds(m.astype(float), 1.6) - .5) * 3 + .5, 0, 1)
croissant_r = min((q for q in r if q[1] > 40000), key=lambda q: q[2][1])[0]; auto = np.zeros((H, W), bool)
for m, t, cm in r:
    if m is not croissant_r and cm[1] > 330: auto |= m
croissant_v = g[0][0]; roue = np.zeros((H, W), bool)
for m, t, cm in g[1:]:
    if cm[1] > 700 and t > 5000: roue |= m
sauve('arc_rouge', adoucir(croissant_r), RO); sauve('arc_vert', adoucir(croissant_v), VE); sauve('auto', adoucir(auto), RO); sauve('roue', adoucir(roue), VE); sauve('mot_voiture', net(tot) * (droite & (xx < 306.5)), VE); sauve('mot_benin', net(tot) * (droite & (xx >= 306.5)), RO)
f = Image.new('RGBA', (W, H), (250, 193, 5, 255)); [f.alpha_composite(Image.open(f'{D}/{n}.png')) for n in ('arc_rouge', 'arc_vert', 'auto', 'roue', 'mot_voiture', 'mot_benin')]; f.convert('RGB').resize((W // 3, H // 3)).save(sys.argv[2]); print(W, H)
