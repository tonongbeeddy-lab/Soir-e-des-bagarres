"""Textures des personnages : peau teintable, tissus neutres sans aucune marque, reliefs.
Usage : python tools/build_textures.py <makehuman-data/package> <sortie>"""
import sys, glob
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, median_filter, distance_transform_edt, zoom
P, OUT = sys.argv[1] + '/public/data/', sys.argv[2]
rng = np.random.default_rng(7)
def load(f): return np.asarray(Image.open(glob.glob(P + f)[0]).convert('RGBA')).astype(float) / 255
def save(a, n, q=88):
    Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).save(f'{OUT}/{n}.webp', quality=q, method=6)
lum = lambda a: a[..., :3] @ np.array([.3, .59, .11])

# --- peau : rapport à la teinte moyenne, pour choisir la couleur dans le jeu
for s, f in (('M', 'young_african_male'), ('F', 'young_african_female')):
    a = load(f'skins/{f}/textures/*.png')[..., :3]
    y, x = np.mgrid[0:512, 0:512] / 512
    ref = np.median(a[60:180, 120:260].reshape(-1, 3), 0)
    body = (x < .62) & (y < .80)
    sm = np.stack([gf(a[..., k], 14) for k in range(3)], -1)
    a = np.where(body[..., None], sm * .6 + ref * .4, a)          # corps lissé
    a[(x > .955) & (y > .74)] = ref
    big = np.stack([np.asarray(Image.fromarray((a[..., k] * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)).astype(float) / 255 for k in range(3)], -1)
    soft = np.stack([gf(big[..., k], 2.2) for k in range(3)], -1)
    big = np.clip(big + (big - soft) * .9, 0, 1)                  # netteté des lèvres, narines, paupières
    n = rng.normal(size=(1024, 1024)); pores = gf(n, .8) - gf(n, 2.2); mott = gf(rng.normal(size=(1024, 1024)), 9)
    big *= (1 + pores * .07 + mott * .18)[..., None]
    save(big / ref * .5, f'peau_{s}', 90)
    h = lum(big); h = gf(h, 1) * .8 + pores * .035
    gy, gx = np.gradient(h); nm = np.stack([-gx * 5, gy * 5, np.ones_like(h)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
    save(nm[::2, ::2] * .5 + .5, f'peau_{s}_n', 88)

# --- vêtements : R = ombrage du tissu, V = zone (haut / bas / accent)
def zones(n, a):
    y, x = np.mgrid[0:512, 0:512]; L = lum(a); sat = a[..., :3].max(-1) - a[..., :3].min(-1)
    z = np.ones((512, 512), int)
    if n == 'M_tee': z[y > 205] = 2
    if n == 'M_chemise': z[(x > 178) & (x < 366)] = 2
    if n == 'M_raye': z[(y < 303) & (x < 412) & (x > np.where(y > 130, 62, 28))] = 2
    if n == 'M_salopette': z[:] = np.where(gf((sat > .12).astype(float), 2) > .4, 2, 1)
    if n == 'M_veste':
        z[(y > 280) & (x < 312)] = 2
        z[(gf((a[..., 0] - a[..., 1]).clip(0), 6) > .03) & (z == 1)] = 3
    if n == 'F_tee': z[(y > 218) & (x < 385)] = 2
    if n == 'F_tailleur': z[(y < 283) & (x < 396)] = 2
    if n == 'F_short': z[(y > 204) & (x < 372)] = 2; z[(x > 384) & (x < 422) & (y > 204) & (y < 236)] = 3
    if n == 'M_pull': z[(y > 208) & (x < 378)] = 2
    return z
SRC = {'M_pull': 'male_casualsuit02', 'M_tee': 'male_casualsuit04', 'M_chemise': 'male_casualsuit01', 'M_raye': 'male_casualsuit03', 'M_salopette': 'male_worksuit01',
       'M_veste': 'male_casualsuit05', 'F_tee': 'female_casualsuit01', 'F_tailleur': 'female_elegantsuit01', 'F_short': 'female_casualsuit02'}
for n, f in SRC.items():
    a = load(f'proxies/clothes/{f}/textures/{f}_diffuse.png'); L = lum(a); z = zones(n, a)
    ao = lum(load(f'proxies/clothes/{f}/textures/{f}_ao.png'))
    nm = load(f'proxies/clothes/{f}/textures/{f}_normal.png')[..., :3]
    sh = np.zeros_like(L)
    for k in (1, 2, 3):
        m = z == k
        if not m.any(): continue
        if k == 2 and n != 'F_tailleur':       # denim : on garde délavage et coutures
            v = gf(np.where(m, L, 0), .4) / np.maximum(gf(m.astype(float), .4), 1e-3); v = v / np.percentile(v[m], 80)
        else:                                    # haut : tissu uni, plis tirés du relief, aucun logo
            plis = (nm[..., 1] - .5) * .55 + (nm[..., 0] - .5) * .25
            v = .92 + plis + (rng.normal(size=L.shape) * .5) * .05
        sh[m] = v[m]
    sh = np.clip(sh, .12, 1.25) * (.45 + .55 * ao / max(np.percentile(ao, 90), .1))
    save(np.stack([sh * .75, z / 3, np.zeros_like(sh)], -1), n, 94)
    Image.fromarray((np.stack([sh * .75, z / 3, sh * 0], -1).clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{n}.png', optimize=True)
    import os; os.remove(f'{OUT}/{n}.webp')
    save(nm, n + '_n', 86)

# --- costume : veste, pantalon, chemise ; la cravate prend la couleur du pantalon
a = load('proxies/clothes/male_elegantsuit01/textures/male_elegantsuit01_diffuse.png'); L = lum(a); y, x = np.mgrid[0:512, 0:512]
bl = gf((a[..., 2] - a[..., 0]).clip(0), 1); z = np.ones((512, 512), int); z[(y > 243) & (x < 376)] = 2; ch = L > .42; z[ch] = 3; cv = (x > 185) & (x < 232) & (y > 38) & (y < 96) & (gf(bl, 2) > .035); z[cv] = 2
ref = np.where(z == 3, .95, .165); sh = np.clip(L / ref, .35, 1.2); sh[cv] = .75 + (L[cv] > .6) * .45; sh *= 1 + rng.normal(size=L.shape) * .03
Image.fromarray((np.stack([sh * .75, z / 3, sh * 0], -1).clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/M_costume.png', optimize=True)
h = gf(np.clip(L / ref, 0, 1.3), .8); gy, gx = np.gradient(h); nm = np.stack([-gx * 1.6, gy * 1.6, np.ones_like(h)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True); save(nm * .5 + .5, 'M_costume_n', 84)

# --- chaussures sans marque : volumes seulement
for n, f in (('S_baskets', 'shoes06'), ('S_cuir', 'shoes01')):
    a = load(f'proxies/clothes/{f}/textures/{f}_diffuse.png'); L = lum(a)
    y, x = np.mgrid[0:512, 0:512]
    if n == 'S_baskets':
        up = y > 140
        L2 = median_filter(L, 41); detail = L - gf(L, 3); tongue = gf((L > .55).astype(float), 5) * (y < 320) * (abs(x - 260) < 130)
        v = .62 + gf(L2, 8) * .12 + np.clip(detail, -.12, .12) * .5 * (np.hypot(x - 260, y - 300) < 120)
        z = np.where(up, 1, 2); z[(up) & (tongue > .5)] = 3
    else:
        v = np.clip(L / np.percentile(L, 85), 0, 1.2); z = np.where(y < 148, 2, 1)
    Image.fromarray((np.stack([v * .75, z / 3, v * 0], -1).clip(0, 1) * 255).astype(np.uint8)).resize((256, 256)).save(f'{OUT}/{n}.png', optimize=True)

def bleed(a):
    m = a[..., 3] > .1; i = distance_transform_edt(~m, return_distances=False, return_indices=True)
    b = a.copy(); b[..., :3] = a[..., :3][i[0], i[1]]; return b
def png(a, n, s):
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).resize((s, s), Image.LANCZOS).save(f'{OUT}/{n}.webp', quality=86, method=6)
e = load('proxies/eyes/Low-Poly/textures/brown_eye.png'); e[..., :3] = e[..., :3] ** 1.15 * [.82, .79, .76]; e[..., 3] = 1
r = (e[..., 0] - e[..., 2]) > .12; e[r, :3] *= [.5, .52, .75]
png(e, 'yeux', 256)
b = bleed(load('proxies/eyebrows/eyebrow001/textures/*.png')); b[..., 3] = np.clip(b[..., 3] * 1.6, 0, 1); b[..., :3] *= .5; png(b, 'sourcils', 256)
png(bleed(load('proxies/eyelashes/Eyelashes01/textures/*.png')), 'cils', 256)
t = load('proxies/teeth/Teeth_Base/textures/*.png'); png(bleed(t), 'dents', 256)
