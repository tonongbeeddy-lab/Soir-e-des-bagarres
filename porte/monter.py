# Montage 16:9 : décor + brume, acteurs, images intermédiaires, mouvements de caméra, feu, lumières, étalonnage, sous-titres, son d'origine
#   monter.py image t1 t2…  |  monter.py <sortie.mp4> [début fin]        (python du système : cv2, PIL, numpy)
import sys, os, json, math, glob, subprocess, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont; from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); os.chdir(ICI); W, H, FPS = 1920, 1080, 30; cv2.setNumThreads(1); FIN = 191.09
PL = json.load(open('plans.json')); VP = [p for p in PL if p['b'] > p['a']]; ST = json.load(open('sous_titres.json')); JEU = os.environ.get('JEU', 'rendu/jeu'); FOND = os.environ.get('FOND', 'rendu/fond')
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x))); pr = lambda t, a, b: sm((t - a) / (b - a)); F_ = {}
def pol(t): return F_.setdefault(t, ImageFont.truetype('../raisins/polices/LilitaOne.ttf', t))
BR = dict(jour=((.66, .80, .95), .50), rose=((1., .66, .60), .42), nuit=((.09, .15, .34), .35), soir=((.98, .70, .52), .40), couchant=((1., .62, .36), .55)); _f, _j, _l, _flot, _o = {}, {}, {}, {}, {}
def lire_fond(k, h):
    if k in _f: return _f[k]
    im = cv2.imread(f'{FOND}/{k}.png').astype(np.float32) / 255; f = f'{FOND}/{k}.npy'
    if os.path.exists(f): z = np.load(f).astype(np.float32); z = cv2.resize(z, (im.shape[1], im.shape[0])); c, a = BR[h]; q = a * (1 - np.exp(-np.clip(z, 0, 1) * 1.7)) * np.clip((.995 - z) * 40, 0, 1); q = cv2.GaussianBlur(q, (0, 0), 3); im = im * (1 - q[..., None]) + np.array(c[::-1], np.float32) * q[..., None]
    im = cv2.resize(im, (W, round(im.shape[0] * W / im.shape[1])), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(im, (0, 0), 1.4); im = np.clip(im + .35 * (im - b), 0, 1)
    if h == 'nuit' and k in ('pourquoi', 'ramener', 'serrure', 'rai', 'camp2', 'nuit10'):       # étoiles floues granuleuses
        q = (np.clip(im, 0, 1) * 255).astype(np.uint8); q = cv2.GaussianBlur(cv2.medianBlur(q, 25).astype(np.float32) / 255, (0, 0), 3); s = cv2.GaussianBlur(((q[..., 0] > 1.7 * q[..., 2]) & (q[..., 0] > .08)).astype(np.float32), (0, 0), 4)[..., None]; im = im * (1 - s) + q * s
    if len(_f) > 3: _f.pop(next(iter(_f)))
    _f[k] = im; return im
def lire_jeu(p, i):
    k = (p['nom'], i)
    if k not in _j:
        if len(_j) > 5: _j.pop(next(iter(_j)))
        q = cv2.imread(f"{JEU}/{p['nom']}/{i:05d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; q[..., :3] *= q[..., 3:]; _j[k] = q
    return _j[k]
def ombre(p, i):
    n = 'o' + p['nom']
    if n not in _l: _l[n] = sorted(int(os.path.basename(x)[1:6]) for x in glob.glob(f"{JEU}/{p['nom']}/o*.png"))
    L = _l[n]
    if not L: return None
    a = max([x for x in L if x <= i], default=L[0]); b = min([x for x in L if x >= i], default=L[-1])
    def f(x):
        if (n, x) not in _o:
            if len(_o) > 3: _o.pop(next(iter(_o)))
            _o[(n, x)] = cv2.resize(cv2.imread(f"{JEU}/{p['nom']}/o{x:05d}.png", cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LINEAR)
        return _o[(n, x)]
    k = (i - a) / max(1, b - a); return (f(a) * (1 - k) + f(b) * k)[..., None]
def acteurs(p, i):
    n = p['nom']
    if n not in _l: _l[n] = sorted(int(os.path.basename(x)[:5]) for x in glob.glob(f"{JEU}/{n}/[0-9]*.png"))
    L = _l[n]
    if not L: return None
    if i in L or len(L) == 1: return lire_jeu(p, i if i in L else L[0])
    a = max([x for x in L if x < i], default=L[0]); b = min([x for x in L if x > i], default=L[-1])
    if a == b: return lire_jeu(p, a)
    A, B = lire_jeu(p, a), lire_jeu(p, b); k = (i - a) / (b - a)
    if (n, a) not in _flot:
        _flot.clear(); g = [cv2.cvtColor((np.clip(q[..., :3] + .35 * (1 - q[..., 3:]), 0, 1) ** .6 * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for q in (A, B)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _flot[(n, a)] = (d.calc(g[0], g[1], None), d.calc(g[1], g[0], None))
    f, r = _flot[(n, a)]; h, w = f.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); w_ = lambda Q, v, s: cv2.remap(Q, X - v[..., 0] * s, Y - v[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return w_(A, f, k) * (1 - k) + w_(B, r, 1 - k) * k
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); _VIG = (1 - .34 * np.clip(np.hypot(_x / W - .5, (_y / H - .48) * .85) - .33, 0, 1) ** 1.2 * 1.7)[..., None]; _B = cv2.GaussianBlur(np.pad(np.random.default_rng(3).random((512, 512)).astype(np.float32), 32, 'wrap'), (0, 0), 5)[32:-32, 32:-32]; _B = (_B - _B.min()) / (_B.max() - _B.min())
def halo(im, x, y, r, c, k): d = np.hypot(_x - x, _y - y); g = (np.exp(-(d / r) ** 2) * .7 + np.exp(-(d / (r * 3.2)) ** 1.3) * .5) * k; return 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g, 0, 1)[..., None] * np.array(c[::-1], np.float32))
def feu(im, t, x, y, m, k):
    """flammes : bruit qui monte, découpé en langues ; m = pixels par mètre"""
    if k <= .02: return im
    h, w = int(m * .95), int(m * .62); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = (X / w - .5) * 2; v = 1 - Y / h; s = 512 / m
    b = cv2.remap(_B, (X * s * .55 + 30 * math.sin(t * 1.3)) % 512, (Y * s * .34 + t * 330) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); b2 = cv2.remap(_B, (X * s * 1.3 + 200) % 512, (Y * s * .8 + t * 560) % 512, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n = b * .65 + b2 * .35 - .5; u = u + n * 1.3 * v
    g = (1 - np.abs(u) / np.clip(.62 * (1 - v) ** .75 + .02, .02, 1)) + n * 1.5 - v * .55 / max(k, .05) + .30; g = np.clip(g * 1.25, 0, 1) * np.clip(v * 14, 0, 1) * np.clip((1 - np.abs(X / w - .5) * 2) * 5, 0, 1); c = np.stack([np.clip(g * 1.5 - 1.05, 0, 1) * .75, np.clip(g * 1.35 - .28, 0, 1) * .95, np.clip(g * 1.9, 0, 1)], -1); a = np.clip(g * 1.6, 0, 1)[..., None] * .95
    x0, y0 = int(x - w / 2), int(y - h); y1, x1 = min(H, y0 + h), min(W, x0 + w); ya, xa = max(0, y0), max(0, x0); q = im[ya:y1, xa:x1]; c, a = [z[ya - y0:y1 - y0, xa - x0:x1 - x0] for z in (c, a)]; im[ya:y1, xa:x1] = q * (1 - a) + c * a
    for j in range(16):      # braises
        r = np.random.default_rng(j); z = (t * r.uniform(.3, .6) + r.random()) % 1; px, py = x + m * (r.normal(0, .12) + .12 * math.sin(t * 3 + j) * z), y - m * (.35 + 1.5 * z); cv2.circle(im, (int(px), int(py)), max(1, int(m * .006)), (.15, .55 * (1 - z), 1. * (1 - z)), -1, cv2.LINE_AA) if 0 < px < W and py > 0 else None
    return halo(im, x, y - m * .25, m * .38, (1., .42, .10), (.42 + .05 * math.sin(t * 11)) * k)
ZO = dict(sept=(1.02, 1.12), volee=(1.12, 1.02), grande=(1.02, 1.14), brigitte=(1.02, 1.10), numero=(1.0, 1.08), champ1=(1.10, 1.02), large=(1.14, 1.03), petite=(1.02, 1.12), chapeau=(1.02, 1.12), pont=(1.10, 1.02), camp1=(1.0, 1.10), rai=(1.0, 1.14), judas=(1.0, 1.28), eteint=(1.0, 1.05), pourquoi=(1.02, 1.12), ramener=(1.02, 1.12), silhouette=(1.0, 1.08), temps=(1.0, 1.16), quai1=(1.12, 1.0), grimpe=(1.0, 1.12), ville=(1.14, 1.0), lui=(1.0, 1.22), deuxfois=(1.35, 1.02), grave=(1.02, 1.16), ferme=(1.0, 1.16), pense=(1.0, 1.16), ensemble=(1.30, 1.0), bas2=(1.16, 1.0), monte=(1., 1.05), fl1=(1.04, 1.10), fl2=(1.04, 1.12), fl3=(1.0, 1.06), stupeur=(1.0, 1.16), sommation=(1.0, 1.14), leve2=(1.0, 1.12), main2=(1.0, 1.12), mainor=(1.0, 1.14)); ALT = [(1.02, 1.07), (1.08, 1.02)]
LEVE = dict(eteint=1., pourquoi=.95, ramener=1., serrure=.35, nuit10=.4, noire1=.35)
TREM = dict(glisse=5, tombe=9, secousse=16, epee=4, choc=14, avance=4, murs=6, saut=5, chute=14, peur=3, descente=4, leve=4)
def panoramique(p, t, u):
    """position verticale (0 = haut, 1 = bas) dans un décor plus haut que l'écran"""
    n = p['nom']; return {'descente': .02 + .96 * u ** 1.6, 'leve': .98 - .96 * (1 - (1 - u) ** 2.2), 'glisse': .06 + .88 * u, 'nacelle2': .72 - .50 * u, 'attrape': .5}.get(n, .5)
def cadre(p, t):
    u = min(1, max(0, (t - p['a']) / (p['b'] - p['a']))); n = p['nom']; h = p['heure']; im = lire_fond(p['fond'], h)
    if im.shape[0] > H + 2:
        m = im.shape[0] - H; f = lambda v: cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, -m * min(1, max(0, v))]]), (W, H), flags=cv2.INTER_LINEAR); y = panoramique(p, t, u); d = panoramique(p, t, min(1, u + .6 / FPS / (p['b'] - p['a']))) - y; k = min(9, int(abs(d) * m / 5) + 1); im = sum(f(y + d * j / k) for j in range(k)) / k
    else: im = im[:H].copy() if im.shape[0] >= H else cv2.resize(im, (W, H))
    if n == 'temps':
        a, b = pr(t, 84.5, 86.4), pr(t, 86.0, 88.0); im = lire_fond('temps_n', 'nuit')[:H] * (1 - a) + (lire_fond('temps_r', 'rose')[:H] * (1 - b) + im * b) * a
    return im, u
def image(i):
    t = i / FPS; p = next((q for q in VP if round(q['a'] * FPS) <= i < round(q['b'] * FPS)), VP[-1]); im, u = cadre(p, t); n = p['nom']; h = p['heure']; q = acteurs(p, min(i, round(p['b'] * FPS) - 1)) if p['jeu'] else None
    if h == 'couchant': im = halo(im, *{'monte': (610, 610), 'avance': (915, 470), 'murs': (820, 480)}.get(n, (900, 560)), 190, (1, .62, .26), .55)
    if q is not None:
        o = ombre(p, min(i, round(p['b'] * FPS) - 1)); im = im * (1 - o) if o is not None else im
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(q, (0, 0), 1.6); c = np.clip(q[..., :3] + .38 * (q[..., :3] - b[..., :3]) * q[..., 3:], 0, 1); a = np.clip(q[..., 3:], 0, 1)
        if n == 'temps': k = pr(t, 84.5, 86.4); m = pr(t, 86.0, 88.0); c = c * ((1 - k) * np.array([.42, .26, .20], np.float32) + k * ((1 - m) * np.array([.70, .68, .95], np.float32) + m))
        if n in LEVE:       # débouche les visages dans la nuit
            k = LEVE[n] * (pr(t, 68.95, 69.5) if n == 'eteint' else 1); u_ = c / np.maximum(a, .02); l = u_.max(2, keepdims=True); v = np.maximum(l, .004) ** (1 - .42 * k) * (1 + .12 * k); u_ = u_ * v / np.maximum(l, .004); g = u_.mean(2, keepdims=True); c = np.clip(g + (u_ - g) * (1 - .42 * k), 0, 1) * a
        im = im * (1 - a) + c
    if p['feu']: x, y, m = p['feu']; im = feu(im, t, x, y, m, 1 - pr(t, 68.95, 69.45) if n == 'eteint' else 1.)
    if n == 'eteint' and t > 69.1:      # filet de fumée
        x, y, m = p['feu']; v = t - 69.1; g = np.zeros((H, W), np.float32)
        for j in range(9): z = v * .55 - j * .10; g += np.exp(-((_x - x - m * .10 * math.sin(z * 5 + j)) ** 2 + (_y - y + m * (.2 + z)) ** 2) / (m * (.04 + .06 * z)) ** 2) * .22 if z > 0 else 0
        im = im * (1 - g[..., None].clip(0, .5)) + np.array([.42, .36, .32], np.float32) * g[..., None].clip(0, .5)
    if n == 'rai':                       # le rai de lumière venu du judas
        k = pr(t, 63.27, 63.8); d = _y - 416 - (_x - 1165) * .02; g = (np.exp(-(d / 11) ** 2) * .55 + np.exp(-(d / 40) ** 2) * .22) * np.clip((1172 - _x) / 14, 0, 1) * (.8 + .2 * np.sin(_x * .02 + t * 4)) * k; im = 1 - (1 - np.clip(im, 0, 1)) * (1 - g[..., None] * np.array([.30, .68, 1.], np.float32)); im = halo(im, 1165, 416, 90, (1, .66, .30), .22 * k)
    if n == 'judas': im = halo(im, 960, 540, 330, (1, .60, .18), .14 + .10 * u)
    if n == 'numero' or n == 'serrure' and False: pass
    if n in ('deuxfois', 'grave'): r = np.clip((im[..., 2] - im[..., 1] - .12) * 5, 0, 1) * np.clip((im[..., 2] - .90) * 14, 0, 1) * np.clip((im[..., 0] - .22) * 8, 0, 1) * (np.abs(_x - 960) < 420); g = cv2.GaussianBlur(cv2.resize(r, (W // 4, H // 4)), (0, 0), 9); g = cv2.resize(g, (W, H)); im = 1 - (1 - im) * (1 - np.clip(g[..., None] * 1.1 * np.array([.04, .14, 1.], np.float32), 0, 1)); im = im * (1 - r[..., None] * np.array([.86, .78, .04], np.float32))
    if n in ('mainor', 'or', 'saut'): im = halo(im, {'mainor': 700, 'or': 700, 'saut': 1500}[n], {'mainor': 260, 'or': 200, 'saut': 260}[n], 420, (1, .70, .26), {'mainor': .22, 'or': .22 + .35 * u, 'saut': .14}[n]); im = im * np.array([.80, .97, 1.05], np.float32)
    if n == 'temps': k = 1 - abs(2 * pr(t, 85.2, 88.2) - 1); im = halo(im, 1500 - 700 * pr(t, 85, 88.4), 900 - 640 * pr(t, 85, 88.4), 260, (1, .74, .44), .55 * k)
    # caméra
    z0, z1 = ZO.get(n, ALT[len(n) % 2]); z = z0 + (z1 - z0) * (u if abs(z1 - z0) < .2 else sm(u)); f = TREM.get(n, 1.2); w = 1. if f > 2 else .35; f = f * (1 - .5 * u) if n in ('secousse', 'choc') else f; jx, jy = [f * (math.sin(i * a * w) + .5 * math.sin(i * b * w)) for a, b in ((2.1, 3.7), (1.7, 4.3))]; z = max(z, 1 + f * .0032); r = {'monte': math.pi / 2 * (1 - pr(t, 164.0, 165.5)), 'tombe': .20 * math.sin(u * 2.5), 'chute': .5 * u, 'choc': -.05}.get(n, .0)
    if r: z *= abs(math.cos(r)) + abs(math.sin(r)) * W / H
    cx, cy = W * .5, H * {'lui': .40, 'champ1': .02, 'volee': .3, 'stupeur': .42, 'ensemble': .72, 'bas2': .72, 'petite': .62, 'camp1': .8}.get(n, .46); c, s = z * math.cos(r), z * math.sin(r); im = cv2.warpAffine(im, np.float32([[c, -s, cx - c * cx + s * cy + jx], [s, c, cy - s * cx - c * cy + jy]]), (W, H), flags=cv2.INTER_CUBIC if z < 1.4 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if n in ('chute', 'tombe') or n == 'deuxfois' and u < .2: a = im; K = (1.015, 1.03, 1.05); im = (sum(cv2.warpAffine(a, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H)) for k in K) + a) / 4
    # lampe soufflée, souvenirs
    if n == 'ferme': k = pr(t, 137.75, 137.95); im = im * (1 - k * np.array([.52, .66, .76], np.float32))
    if n == 'huisclos': k = max(0, 1 - abs(t - 176.2) / .14); im = im + k * .25 * np.array([.5, .8, 1.], np.float32)
    im = np.clip(im, 0, 1); g = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(np.clip(g - .66, 0, 1), (0, 0), 9), (W, H)); im = 1 - (1 - im) * (1 - np.clip(g * .55, 0, 1)); l = im.mean(2, keepdims=True); im = l + (im - l) * (1.16 if not n.startswith('fl') or n == 'fl3' else .62); im = np.clip(im, 0, 1); im = im + .30 * (im * im * (3 - 2 * im) - im); im = im * dict(jour=np.float32([.97, 1., 1.03]), rose=np.float32([.95, .96, 1.04]), nuit=np.float32([1.06, 1., .97]), soir=np.float32([.93, .99, 1.04]), couchant=np.float32([.92, .98, 1.05]))[h] * _VIG
    if n.startswith('fl') and n != 'fl3' or n == 'fl3': im = im + max(0, 1 - (t - p['a']) / .13) * .6
    im = im * min(1, t / .25) * (1 - pr(t, 190.85, 191.05)); im = im + cv2.resize(np.random.default_rng(i).normal(0, .010, (H // 2, W // 2, 1)).astype(np.float32), (W, H))[..., None]; x = Image.fromarray((np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8)).convert('RGBA'); sous_titre(x, t); return np.asarray(x.convert('RGB'))
OR_ = {'porte', 'pouvoir', 'huissiers', 'huissier', 'sept', 'jours', 'grande', 'dix-mille', 'dix', 'mille', 'bonjour', 'poignée', 'barreau', 'crochet', 'ville', 'rouge', 'mur', 'sommation', 'jamais', 'échelle', 'quatre', 'toujours'}
def sous_titre(im, t):
    for a, b, s in ST:
        if a <= t < b:
            k = min(1, (t - a) / .10); e = .82 + .18 * sm(k); T = int(68 * e); f = pol(T); d = ImageDraw.Draw(im); w = d.textlength(s, font=f); x = (W - w) / 2; y = 962
            for oy, o in ((5, True), (0, False)):
                px = x
                for m in s.split(' '): c = (12, 12, 16, 255) if o else (255, 208, 70, 255) if m.strip(" .,!?:…").lower().split("'")[-1] in OR_ else (255, 255, 255, 255); d.text((px, y + oy), m, font=f, fill=c, stroke_width=max(3, int(T * .10)), stroke_fill=(12, 12, 16, 255), anchor='lm'); px += d.textlength(m + ' ', font=f)
def bloc(a):
    i0, i1 = a; f = f'rendu/bloc_{i0:04d}_{i1:04d}.mp4'; g = f + '.part'
    if os.path.exists(f): return f
    e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-threads', '1', '-pix_fmt', 'yuv420p', '-f', 'mp4', g], stdin=subprocess.PIPE); [e.stdin.write(image(i).tobytes()) for i in range(i0, i1)]; e.stdin.close(); assert e.wait() == 0; os.replace(g, f); return f
if __name__ == '__main__':
    if sys.argv[1] == 'image': [Image.fromarray(image(int(float(s) * FPS))).save(f'rendu/v_{float(s):06.2f}.jpg', quality=92) for s in sys.argv[2:]]; sys.exit()
    a, b = map(float, sys.argv[2:4]) if len(sys.argv) > 3 else (0, FIN); i0, i1 = int(a * FPS), int(b * FPS); c = [i0] + [q for q in (round(p['a'] * FPS) for p in VP) if i0 < q < i1] + [i1]; B = list(zip(c, c[1:]))
    with ProcessPoolExecutor(int(os.environ.get('NP', 4))) as ex: R = dict(zip(sorted(B, key=lambda q: q[0] - q[1]), ex.map(bloc, sorted(B, key=lambda q: q[0] - q[1]))))
    open('rendu/l.txt', 'w').write(''.join(f"file '{os.path.basename(R[k])}'\n" for k in B)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'rendu/l.txt', '-ss', str(a), '-t', str(b - a), '-i', 'orig.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sys.argv[1]], check=True)
