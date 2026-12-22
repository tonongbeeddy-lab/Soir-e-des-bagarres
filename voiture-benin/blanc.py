# Plan 5 : une bourrasque de neige recouvre l'écran. couvrir(image, u, t) avec u de 0 à 1.
import numpy as np
from scipy import ndimage as nd
from PIL import Image
def nappe(h, w, e, g): return nd.zoom(g.random((h // e + 4, w // e + 4)), e, order=3)[:h, :w]
def couvrir(im, u, t):
    h, w = im.shape[:2]; k = w / 1080; g = np.random.default_rng(7); H = h * 2; n = sum(a * nappe(H, w, max(2, int(e * k)), g) for e, a in ((420, .5), (160, .3), (50, .13), (22, .03))); d = int(t * 900 * k) % h; n = n[h - d:2 * h - d]; y = np.linspace(0, 1, h)[:, None]; m = np.clip((n + u * 1.75 - 1.02 + .30 * (np.abs(y - .5) * 2 - .5) * (1 - u)) * 3.2, 0, 1); m = m * m * (3 - 2 * m)
    F = np.zeros((h, w)); c = int(520 * u) 
    for r, nb in ((5, c), (14, c // 5), (38, c // 22)):
        L = np.zeros((h, w)); X, Y = g.integers(0, w, nb), (g.integers(0, h, nb) + t * (900 + 25 * r) * k).astype(int) % h; L[Y, X] = 1; F = np.maximum(F, np.clip(nd.gaussian_filter(L, (r * k * 1.5, r * k * .6)) * (r * k) ** 2 * 7, 0, 1) * .85)
    a = np.maximum(m, F)[..., None]; b = np.array([.93, .95, .98]) - .10 * (1 - n[..., None]) * (1 - u); return im * (1 - a) + b * a
if __name__ == '__main__':
    import sys; a = np.asarray(Image.open(sys.argv[1]).convert('RGB')) / 255.; Image.fromarray((np.clip(couvrir(a, float(sys.argv[3]), .4), 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
