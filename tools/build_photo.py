"""Matières photographiques du jeu (Poly Haven, CC0) : sols, murs et nuages, réunis en quelques images légères.
usage : build_photo.py <dossier des sources> <dossier de sortie>
Sources : <id>_c (couleur), <id>_n (relief), <id>_h (hauteur) des matières ci-dessous, et ciel.png (kloofendal_48d_partly_cloudy_puresky, 8K)."""
import sys, glob
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
SRC, OUT = sys.argv[1], sys.argv[2]
# sol du jeu -> (matière, couleur moyenne à garder, force des contrastes)
SOLS = [('asphalt_04', (84, 82, 80), 1.25), ('dense_sand', (205, 163, 112), 1.3), ('red_dirt_mud_01', (158, 104, 70), .85), ('leafy_grass', (92, 106, 50), .95), ('concrete_pavers', (172, 155, 135), 1.0), ('brick_pavement', (142, 92, 78), 1.15)]
# numéro de couche = code des modèles - 20
MURS = ['red_plaster_weathered', 'rough_plaster_broken', 'concrete_wall_006', 'wood_planks_grey', 'clay_roof_tiles_02', 'rusty_corrugated_iron', 'red_brick_03', 'rock_wall_10', 'motifs', 'palm_tree_bark', 'bark_brown_02', 'worn_mossy_plasterwall']
TEINTE = {'rough_plaster_broken': .85, 'rock_wall_10': .8, 'clay_roof_tiles_02': .3, 'rusty_corrugated_iron': .3, 'red_brick_03': .5, 'motifs': 1}
lire = lambda n, k, s, m='RGB': Image.open(glob.glob(f'{SRC}/{n}_{k}.*')[0]).convert(m).resize((s, s), Image.LANCZOS)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - .055)


def hauteur(n, s):
    im = Image.open(glob.glob(f'{SRC}/{n}_h.*')[0]); a = np.asarray(im).astype(np.float32)
    if a.ndim > 2: a = a[..., 0]
    a = np.asarray(Image.fromarray(a, 'F').resize((s, s), Image.LANCZOS)); lo, hi = np.percentile(a, (1, 99)); return np.clip((a - lo) / (hi - lo + 1e-6), 0, 1)


def motifs(s):
    """Façade du musée vodun : losanges, yeux, chevrons et spirales gravés dans la terre rouge, par bandes verticales."""
    y, x = np.mgrid[0:s, 0:s] / s; h = np.ones((s, s), np.float32); tri = lambda v: np.abs(v % 1 - .5) * 2
    trait = lambda d, e: np.clip(1 - np.abs(d) / e, 0, 1)
    for i in range(4):
        m = (x >= i / 4) & (x < (i + 1) / 4); u = (x * 4) % 1 - .5; g = np.zeros_like(h)
        if i == 0: v = (y * 4) % 1 - .5; d = np.abs(u) * 1.15 + np.abs(v); g = np.maximum.reduce([trait(d - r, .055) for r in (.46, .33, .20)] + [(d < .09) * 1.])
        if i == 1: v = (y * 5) % 1 - .5; r = np.hypot(u * .95, v * 1.15); g = np.maximum.reduce([trait(r - q, .05) for q in (.44, .29)] + [(r < .14) * 1.])
        if i == 2: g = trait(tri(y * 6 + np.abs(u) * 1.6) - .5, .22)
        if i == 3: v = (y * 3) % 1 - .5; r = np.hypot(u, v); a = np.arctan2(v, u) / (2 * np.pi); g = np.maximum(trait(((r * 7 - a) % 1) - .5, .24) * (r < .45), trait(np.abs(u) - .47, .03))
        g = np.maximum(g, np.clip(1 - (.5 - np.abs(u)) / .02, 0, 1)); h = np.where(m, 1 - g, h)
    rng = np.random.default_rng(4); b = np.asarray(Image.fromarray((rng.random((s, s)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))) / 255.; h = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.
    c = np.stack([(.34 + .66 * h) * (1 + (b - .5) * .9)] * 3, -1) * np.array([1, .97, .94]); return c, np.clip(h * .85 + b * .3, 0, 1)


def sols(s=1024):
    C, N = Image.new('RGB', (s * 3, s * 2)), Image.new('RGB', (s * 3, s * 2))
    for i, (n, moy, k) in enumerate(SOLS):
        a = lin(np.asarray(lire(n, 'c', s)) / 255.); m = a.mean((0, 1)); r = np.clip(a / m, 0, 5) ** k; g = r.mean(-1, keepdims=True); r = g + (r - g) * (.8 if n != 'leafy_grass' else 1); r /= r.mean((0, 1)); c = srgb(np.clip(r * lin(np.array(moy) / 255.), 0, 1)); p = (i % 3 * s, i // 3 * s)
        C.paste(Image.fromarray((c * 255).astype(np.uint8)), p); q = np.asarray(lire(n, 'n', s)).astype(np.float32); N.paste(Image.fromarray(q.astype(np.uint8)), p)
    C.save(OUT + '/ph_sols.webp', quality=56, method=6); N.resize((s * 3 // 2, s)).save(OUT + '/ph_sols_n.webp', quality=80, method=6)


def murs(s=512):
    C, H = Image.new('RGB', (s * 4, s * 3)), Image.new('L', (s * 4, s * 3))
    for i, n in enumerate(MURS):
        if n == 'motifs': a, h = motifs(s)
        else: a, h = lin(np.asarray(lire(n, 'c', s)) / 255.), hauteur(n, s)
        r = np.clip(a / a.mean((0, 1)), 0, 4); g = r.mean(-1, keepdims=True); r = g + (r - g) * TEINTE.get(n, .55); C.paste(Image.fromarray((np.sqrt(r / 4) * 255).astype(np.uint8)), (i % 4 * s, i // 4 * s)); H.paste(Image.fromarray((h * 255).astype(np.uint8)), (i % 4 * s, i // 4 * s))
    C.save(OUT + '/ph_murs.webp', quality=78, method=6); H.save(OUT + '/ph_murs_h.webp', quality=78, method=6)


def nuages(w=4096, h=1024):
    im = Image.open(SRC + '/ciel.png').convert('RGB'); a = np.asarray(im.crop((0, 0, im.width, im.height // 2)).resize((w, h), Image.LANCZOS)) / 255.; mx = a.max(-1); sat = (a[..., 2] - a[..., 0]) / (mx + 1e-4)
    p = Image.fromarray((np.clip(sat, 0, 1) * 255).astype(np.uint8)).resize((w // 16, h // 16), Image.BOX); f = np.asarray(p.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(7)).resize((w, h), Image.BICUBIC)) / 255.
    f = np.maximum(f, .16); al = np.clip((1 - sat / f) * 1.45 - .22, 0, 1); al = al * al * (3 - 2 * al); lum = lin(a).mean(-1); y, x = np.mgrid[0:h, 0:w]; soleil = np.hypot((x / w - .5955) * 4, y / h - .435); lum = np.clip(lum / np.percentile(lum[al > .7], 96), 0, 1); k = np.clip(1 - soleil / .42, 0, 1) ** .6; lum = np.where(lum > .62, .62 + (lum - .62) * (1 - k), lum)
    raccord = 48; k = np.linspace(0, .5, raccord)[::-1]
    for t in (al, lum): g, d = t[:, :raccord].copy(), t[:, -raccord:].copy(); t[:, :raccord] = g * (1 - k) + d[:, ::-1] * k; t[:, -raccord:] = d * (1 - k[::-1]) + g[:, ::-1] * k[::-1]
    o = np.concatenate([al, np.where(al > .03, srgb(lum), .8)]); Image.fromarray((o * 255).astype(np.uint8), 'L').save(OUT + '/ph_ciel.webp', quality=74, method=6)


for f in (sols, murs, nuages):
    if len(sys.argv) < 4 or f.__name__ in sys.argv[3:]: f()
