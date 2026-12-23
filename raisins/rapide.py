"""Repère les paires d'images calculées entre lesquelles le geste est trop rapide pour une interpolation propre -> manque.json"""
import os, json, sys, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
def lire(f): q = cv2.imread(f, -1); return cv2.resize(q, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def plan(n):
    d = f'rendu/jeu/{n}'; L = sorted(int(f[:5]) for f in os.listdir(d) if f[:5].isdigit() and f.endswith('.png')); R = []; p = None
    for i in L:
        q = lire(f'{d}/{i:05d}.png')
        if p is not None and i - k == 2:
            a, b = [(x[..., :3].mean(2) * 200 * x[..., 3] + 55 * x[..., 3]).astype(np.uint8) for x in (p, q)]; f = cv2.calcOpticalFlowFarneback(a, b, None, .5, 4, 21, 3, 7, 1.5, 0); y, x = np.mgrid[0:480, 0:270].astype(np.float32)
            h1 = cv2.remap(p, x - f[..., 0] * .5, y - f[..., 1] * .5, 1); h2 = cv2.remap(q, x + f[..., 0] * .5, y + f[..., 1] * .5, 1); e = cv2.blur(np.abs(h1 - h2).max(2), (9, 9)); R.append((float((e > .16).mean() * 1000), k + 1))
        p, k = q, i
    return n, R
if __name__ == '__main__':
    N = sys.argv[1:] or sorted(os.listdir('rendu/jeu'))
    with ProcessPoolExecutor(2) as ex: T = dict(ex.map(plan, N))
    for n, R in T.items(): v = [r[0] for r in R] or [0]; print(n, len(R), 'med %.1f max %.1f' % (np.median(v), max(v)), 'sup3:', sum(x > 3 for x in v), 'sup8:', sum(x > 8 for x in v))
    json.dump(T, open('rendu/rapide.json', 'w'))
