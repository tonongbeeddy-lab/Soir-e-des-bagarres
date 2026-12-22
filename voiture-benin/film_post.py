# Finitions d'une image 3D : brume, halos des lampadaires, agrandissement, bourrasque du plan 5, léger grain. python film_post.py <dossier> <sortie> <image...|tout>
import sys, os, json, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import blanc
W, H = 1080, 1920
def traiter(d, f, L=W, HH=H):
    n = f'{d}/{f:04d}'; im = Image.open(n + '.png').convert('RGB'); a = np.asarray(im.resize((L, HH), Image.LANCZOS)).astype(np.float32) / 255; b = nd.gaussian_filter(a, (1.1, 1.1, 0)); a = a + (a - b) * .55; t = f / 30; h = HH / 1920
    if os.path.exists(n + '_z.png'):
        z = np.asarray(Image.open(n + '_z.png')).astype(np.float32) / 65535 * 80; z = nd.gaussian_filter(nd.median_filter(z, 3), .8); z = np.asarray(Image.fromarray(z).resize((L, HH), Image.BILINEAR)); q = json.load(open(n + '.json')); y, x = np.mgrid[0:HH, 0:L].astype(np.float32); y /= HH; x = x / L * 9 / 16; hor = .46
        ciel = z > 79; k = 1 - np.exp(-.021 * np.minimum(z, 60)); k = np.where(ciel, .62 * np.exp(-np.clip(hor + .03 - y, 0, 1) / .16), k); k = nd.gaussian_filter(k, .9 * h)[..., None]; a = a * (1 - k) + np.array([.215, .165, .150], np.float32) * k; S = np.zeros_like(a)
        for px, py, pz, e in q['lampes']:
            if pz < .8 or pz > 60 or (e == 2 and t >= 7.8): continue   # la lumière d'appoint n'est visible qu'au plan 2
            cx, cy = px * 9 / 16, 1 - py; r = np.hypot(x - cx, y - cy); taille = 1 / pz; dd = np.clip((z - pz) / 1.2 + .5, 0, 1); dd = nd.gaussian_filter(dd, 1.2 * h) if dd.min() < 1 else dd
            if e == 1: ang = np.arctan2(x - cx, y - cy + .15 * taille); cone = np.exp(-(ang / .62) ** 2) * (y > cy) * np.exp(-r / (2.6 * taille)); g = .42 * nd.gaussian_filter(cone, 4 * h) + .42 * np.exp(-(r / (.42 * taille)) ** 1.1); S += (g * dd)[..., None] * np.array([1, .56, .20])
            elif e > 0: g = .60 * np.exp(-(r / (2.0 * taille)) ** 1.0) + .30 * np.exp(-r / (6 * taille)); S += (g * np.clip(dd, .12, 1))[..., None] * np.array([1, .66, .32])
            else: g = .22 * np.exp(-r / (1.6 * taille)); S += (g * dd)[..., None] * np.array([.55, .72, 1])
        a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(S, 0, .95)); br = np.clip(a - .72, 0, 1); a = a + nd.gaussian_filter(br, (22 * h, 22 * h, 0)) * .9
    if 11.80 < t < 12.75: a = blanc.couvrir(np.clip(a, 0, 1), min(1.05, (t - 11.80) / .85), t)
    if 12.74 <= t < 13.25: a = a + (1 - a) * (1 - (t - 12.75) / .5) ** 1.5
    a = a + np.random.default_rng(f).normal(0, .010, a.shape[:2])[..., None]; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    d, o = sys.argv[1:3]; os.makedirs(o, exist_ok=True); F = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(d + '/[0-9][0-9][0-9][0-9].png')) if sys.argv[3] == 'tout' else map(int, sys.argv[3:]); e = float(os.environ.get('TAILLE', 1)); i, n = map(int, os.environ.get('PART', '0/1').split('/'))
    for f in list(F)[i::n]:
        s = f'{o}/{f:04d}.jpg'
        if not os.path.exists(s) or os.path.getmtime(s) < os.path.getmtime(f'{d}/{f:04d}.png'): traiter(d, f, int(W * e), int(H * e)).save(s, quality=95)
