# Montage : fond (décor + brume selon la profondeur, rayons) + acteurs, images intermédiaires, travelling, sous-titres, incrustations -> vidéo 1080x1920
#   python3 monter.py <sortie.mp4> [début fin]      (python du système : cv2, PIL, numpy)
import sys, os, json, math, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); os.chdir(ICI); W, H, FPS = 1080, 1920, 30; cv2.setNumThreads(1)
import re
src = open('plans.py').read(); PL = []
for m in re.finditer(r"^plan\('(\w+)', ([\d.]+), ([\d.]+), '(\w+)'(.*)$", src, re.M):
    n, a, b, d, r = m.groups(); g = lambda k, v: (lambda q: eval(q.group(1)) if q else v)(re.search(k + r"=(\([^()]*\)|'[^']*'|[\d.]+)", r)); PL.append(dict(nom=n, a=float(a), b=float(b), decor=d, fond=g('fond', n), zoom=g('zoom', (1.03, 1.10)), dep=g('dep', None)))
POL = 'polices/LilitaOne.ttf'; F_ = {}
def pol(t): return F_.setdefault(t, ImageFont.truetype(POL, t))
sm = lambda x: x * x * (3 - 2 * x)
BRUME = {'village': ((.70, .80, .72), .55), 'epave': ((.72, .82, .76), .5), 'sentier': ((.64, .78, .66), .62), 'fourche': ((.64, .78, .66), .62), 'vigne': ((.64, .78, .66), .58), 'canopee': ((.74, .85, .93), .55)}
_f, _j = {}, {}
def lire_fond(p):
    k = p['fond']
    if k in _f: return _f[k]
    im = cv2.imread(f'rendu/fond/{k}.png').astype(np.float32) / 255; b = BRUME.get(p['decor'])
    if b:
        z = np.load(f'rendu/fond/{k}.npy').astype(np.float32); z = cv2.resize(z, (im.shape[1], im.shape[0])); a = b[1] * (1 - np.exp(-np.clip(z, 0, 1) * (2.2 if p['decor'] != 'canopee' else 1.1)))[..., None]; im = im * (1 - a) + np.array(b[0][::-1], np.float32) * a
        if p['decor'] != 'canopee':      # rayons de soleil dans la brume
            h, w = z.shape; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = (X * .94 - Y * .34) / w; g = np.zeros_like(z); rng = np.random.default_rng(len(k) * 7)
            for _ in range(7): c, l = rng.uniform(-.5, 1.0), rng.uniform(.02, .07); g += np.exp(-((u - c - .12 * Y / h) / l) ** 2) * rng.uniform(.4, 1)
            g *= np.clip(1.15 - Y / h * 1.5, 0, 1) * np.clip(z * 6, 0, 1); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - .20 * np.clip(g, 0, 1)[..., None] * np.array([.70, .93, 1.], np.float32))
    im = cv2.resize(im, (W + 0, H), interpolation=cv2.INTER_CUBIC); _f.clear(); _f[k] = np.clip(im, 0, 1); return _f[k]
def lire_jeu(p, i):
    k = (p['nom'], i)
    if k not in _j:
        if len(_j) > 6: _j.pop(next(iter(_j)))
        q = cv2.imread(f"rendu/jeu/{p['nom']}/{i:05d}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; q[..., :3] *= q[..., 3:]; _j[k] = q
    return _j[k]
_l, _flot = {}, {}
def liste(p):
    if p['nom'] not in _l: _l[p['nom']] = sorted(int(os.path.basename(x)[:5]) for x in glob.glob(f"rendu/jeu/{p['nom']}/[0-9]*.png"))
    return _l[p['nom']]
def acteurs(p, i):
    L = liste(p)
    if not L: return None
    if i in L or len(L) == 1: return lire_jeu(p, i if i in L else L[0])
    a = max([x for x in L if x < i], default=L[0]); b = min([x for x in L if x > i], default=L[-1])
    if a == b: return lire_jeu(p, a)
    A, B = lire_jeu(p, a), lire_jeu(p, b); k = (i - a) / (b - a); key = (p['nom'], a)
    if key not in _flot:
        _flot.clear(); g = [cv2.cvtColor((np.clip(q[..., :3] + .35 * (1 - q[..., 3:]), 0, 1) ** .6 * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for q in (A, B)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _flot[key] = (d.calc(g[0], g[1], None), d.calc(g[1], g[0], None))
    f, r = _flot[key]; h, w = f.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); Aw = cv2.remap(A, X - f[..., 0] * k, Y - f[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Bw = cv2.remap(B, X - r[..., 0] * (1 - k), Y - r[..., 1] * (1 - k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return Aw * (1 - k) + Bw * k
def texte(im, s, cx, y, t, mots_jaunes=(), ech=1., alpha=1., coul=(255, 255, 255)):
    """texte épais à contour noir, mots clés en jaune"""
    f = pol(int(t * ech)); d = ImageDraw.Draw(im); w = d.textlength(s, font=f); x = cx - w / 2; l = Image.new('RGBA', im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(l); k = max(4, int(t * ech * .13))
    for ox, oy, c in ((0, int(t * .06), (0, 0, 0)), (0, 0, None)):
        px = x
        for m in re.findall(r'\S+\s*', s): e.text((px + ox, y + oy), m, font=f, fill=(255, 214, 32) + (255,) if m.strip(' .,!?:…').lower() in mots_jaunes else coul + (255,), stroke_width=k, stroke_fill=(0, 0, 0, 255), anchor='lm'); px += d.textlength(m, font=f)
    if alpha < 1: l.putalpha(l.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(l)
ST = json.load(open('sous_titres.json')); JAUNES = {'sénégalais', 'français', 'américain', 'amazonienne', '100', 'cent', 'fruits', 'mangé', 'manger', 'raisins', 'raisin', 'liker', "t'abonner", 'rire', 'noix', 'coco', "l'américain", 'liberté', 'chance', 'céleste', 'chef', 'forêt', 'lances', 'fesses', '95…', '96…', '97…', '98…', '99…', '95', '96', '97', '98', '99'}
def sous_titre(im, t):
    for a, b, s in ST:
        if a <= t < b:
            k = min(1, (t - a) / .11); e = .72 + .28 * (1 + .9 * (k - 1) ** 3 + 1.9 * (k - 1) ** 2 * 0) if k < 1 else 1.; e = 1.0 if k >= 1 else .70 + .36 * k; L = [s]; f = pol(82)
            if ImageDraw.Draw(im).textlength(s, font=f) > 930:
                m = s.split(' '); best = min(range(1, len(m)), key=lambda i: abs(len(' '.join(m[:i])) - len(' '.join(m[i:])))); L = [' '.join(m[:best]), ' '.join(m[best:])]
            for j, l in enumerate(L): texte(im, l.upper(), W / 2, 1440 + (j - (len(L) - 1) / 2) * 98, 82, JAUNES, e)
def drapeau(n, w=150, h=100):
    im = Image.new('RGBA', (w * 3, h * 3)); d = ImageDraw.Draw(im); c = {'sen': ((0, 133, 63), (253, 239, 66), (227, 27, 35)), 'fra': ((0, 38, 84), (255, 255, 255), (206, 17, 38))}.get(n)
    def etoile(x, y, r, col): d.polygon([(x + r * (1 if k % 2 == 0 else .382) * math.sin(k * math.pi / 5), y - r * (1 if k % 2 == 0 else .382) * math.cos(k * math.pi / 5)) for k in range(10)], fill=col)
    if c: [d.rectangle((w * k, 0, w * (k + 1), h * 3), fill=c[k]) for k in range(3)]
    if n == 'sen': etoile(w * 1.5, h * 1.5, h * .55, (0, 133, 63))
    if n == 'ame':
        for k in range(13): d.rectangle((0, h * 3 * k / 13, w * 3, h * 3 * (k + 1) / 13), fill=(178, 34, 52) if k % 2 == 0 else (255, 255, 255))
        d.rectangle((0, 0, w * 1.2, h * 3 * 7 / 13), fill=(60, 59, 110)); [etoile(w * 1.2 * (i + 1) / (12), h * 3 * 7 / 13 * (j + 1) / 10, 9, (255, 255, 255)) for j in range(9) for i in range(11) if (i + j) % 2 == 0]
    im = im.resize((w, h), Image.LANCZOS); q = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); o = ImageDraw.Draw(q); o.rounded_rectangle((26, 32, w + 34, h + 40), 12, fill=(0, 0, 0, 150)); q = q.filter(ImageFilter.GaussianBlur(8)); ImageDraw.Draw(q).rounded_rectangle((24, 24, w + 35, h + 35), 12, fill=(255, 255, 255, 255)); q.paste(im, (30, 30)); return q
def pop(u, d=.30): u = max(0, min(1, u / d)); return 1 + 2.3 * (u - 1) ** 3 + 1.3 * (u - 1) ** 2 if u < 1 else 1.
def colle(im, q, cx, cy, e=1., rot=0., al=1.):
    if e <= .02: return
    q = q.resize((max(1, int(q.width * e)), max(1, int(q.height * e))), Image.LANCZOS)
    if rot: q = q.rotate(rot, expand=True, resample=Image.BICUBIC)
    if al < 1: q = q.copy(); q.putalpha(q.getchannel('A').point(lambda v: int(v * al)))
    im.alpha_composite(q, (int(cx - q.width / 2), int(cy - q.height / 2))) if cx - q.width / 2 >= 0 and cy - q.height / 2 >= 0 else im.paste(q, (int(cx - q.width / 2), int(cy - q.height / 2)), q)
def pancarte(l1, l2=None, col=(255, 214, 32), t=104):
    f, g = pol(t), pol(int(t * .52)); d = ImageDraw.Draw(Image.new('RGB', (9, 9))); w = int(max(d.textlength(l1, font=f), d.textlength(l2, font=g) if l2 else 0)) + 110; h = int(t * 1.62 + (t * .62 if l2 else 0)); q = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); e = ImageDraw.Draw(q); e.rounded_rectangle((30, 40, w + 30, h + 40), 34, fill=(0, 0, 0, 150)); q = q.filter(ImageFilter.GaussianBlur(10)); e = ImageDraw.Draw(q); e.rounded_rectangle((30, 28, w + 30, h + 28), 34, fill=(28, 20, 14, 240), outline=col + (255,), width=8); e.text((w / 2 + 30, 28 + t * .80), l1, font=f, fill=col, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    if l2: e.text((w / 2 + 30, 28 + t * 1.62), l2, font=g, fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
    return q
def pouce():
    q = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.ellipse((60, 60, 840, 840), fill=(24, 119, 242), outline=(255, 255, 255), width=34); d.rounded_rectangle((250, 420, 340, 680), 22, fill=(255, 255, 255)); d.rounded_rectangle((365, 420, 660, 680), 60, fill=(255, 255, 255)); d.polygon([(365, 470), (470, 250), (490, 205), (545, 215), (560, 270), (535, 420), (610, 430), (365, 560)], fill=(255, 255, 255)); d.ellipse((474, 196, 566, 300), fill=(255, 255, 255)); [d.rounded_rectangle((560, 420 + k * 66, 690 - k * 14, 480 + k * 66), 30, fill=(255, 255, 255)) for k in range(4)]; return q.resize((300, 300), Image.LANCZOS)
def bouton(s, col):
    q = Image.new('RGBA', (560, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rounded_rectangle((14, 20, 546, 160), 34, fill=(0, 0, 0, 120)); q = q.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(q); d.rounded_rectangle((14, 10, 546, 146), 34, fill=col, outline=(255, 255, 255), width=6); d.text((280, 79), s, font=pol(76), fill=(255, 255, 255), anchor='mm'); return q
def fumee(im, i, x, y, dx, dy, ech, n=46, col=.07):
    """traînée de fumée : bouffées qui grossissent et se dissipent"""
    h, w = im.shape[:2]; rng = np.random.default_rng(5); T = i / FPS
    for k in range(n):
        ph = rng.random(); v = (T * .9 + ph) % 1; a0, a1, r0 = rng.normal(0, 1, 3); cx = x + dx * v * ech + a0 * 40 * v * ech ** .5 * .5; cy = y + dy * v * ech + a1 * 50 * v; r = (18 + 130 * v) * (1 + .2 * r0) * (.5 + ech * .5); x0, x1, y0, y1 = int(max(0, cx - r)), int(min(w, cx + r)), int(max(0, cy - r)), int(min(h, cy + r))
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot(X - cx, Y - cy) / r; q = np.clip(1 - d, 0, 1) ** 1.3 * (.75 + .25 * np.sin(X * .06 + k) * np.cos(Y * .05 + k * 2)); al = (q * (1 - v) ** .8 * .85)[..., None]; c = np.array([col, col, col * 1.1], np.float32) * (1 + 3 * v); 
        if v < .05: c = np.array([.05, .35, 1.], np.float32)
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - al) + c * al
CEL = (567, 600)
FUMEE = json.load(open('fumee.json')) if os.path.exists('fumee.json') else {}
def noir(t): 
    if 11.35 <= t < 13.0: return 1 - sm(min(1, max(0, (t - 11.35) / .25))) if t < 12.2 else sm(min(1, (t - 12.35) / .6)) if t > 12.35 else 0.
    return 1.
def image(i):
    t = i / FPS; p = next((q for q in PL if q['a'] <= t < q['b']), None) or max((q for q in PL if q['a'] <= t), key=lambda q: q['a']); u = min(1, (t - p['a']) / (p['b'] - p['a'])); im = lire_fond(p).copy(); q = acteurs(p, min(i, round(p['b'] * FPS) - 1))
    sen = p['nom']
    if q is not None:
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(q, (0, 0), 1.6); q[..., :3] = np.clip(q[..., :3] + .32 * (q[..., :3] - b[..., :3]) * q[..., 3:], 0, None); a = np.clip(q[..., 3:], 0, 1); im = im * (1 - a) + np.clip(q[..., :3], 0, 1)
    if sen in FUMEE: x, y, dx, dy, e = [float(np.interp(u, [0, 1], v)) for v in FUMEE[sen]]; fumee(im, i, x, y, dx, dy, e)
    if sen == 'celeste':            # visage noyé de lumière
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((X - CEL[0]) / 1.0, Y - CEL[1]); g = (np.exp(-(d / 150) ** 2) * 1.15 + np.exp(-(d / 420) ** 1.3) * .55) * (1 + .05 * math.sin(t * 2.5)); an = np.arctan2(Y - CEL[1], X - CEL[0]); g = g + np.exp(-d / 620) * .16 * (.5 + .5 * np.sin(an * 14 + t * .5)) ** 3; im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g, 0, 1)[..., None] * np.array([.86, .97, 1.], np.float32))
    # travelling
    z0, z1 = p['zoom']; z = z0 + (z1 - z0) * (u if z1 / z0 < 1.3 else u ** 2.2); jx = jy = 0.
    if sen in ('chute', 'moteur', 'fuite2'): f = {'chute': 26, 'moteur': 7, 'fuite2': 9}[sen]; jx, jy = f * math.sin(i * 2.1) + f * .5 * math.sin(i * 3.7), f * math.cos(i * 1.7) + f * .5 * math.sin(i * 4.3); z += f * .0030
    cy = {'abonne': .42}.get(sen, .42); Mx = np.float32([[z, 0, W / 2 - z * W / 2 + jx], [0, z, H * cy - z * H * cy + jy]])
    if sen == 'chute': r = .22 * math.sin(u * 3); c, s = math.cos(r) * z, math.sin(r) * z; Mx = np.float32([[c, -s, W / 2 - c * W / 2 + s * H / 2 + jx], [s, c, H / 2 - s * W / 2 - c * H / 2 + jy]])
    im = cv2.warpAffine(im, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if sen == 'chute' and u > .3:       # flou de vitesse
        a = im
        for k in (1.02, 1.04, 1.07): a = a + cv2.warpAffine(im, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H))
        im = a / 4
    # étalonnage : halo, chaleur, contraste, vignette
    g = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(np.clip(g - .62, 0, 1), (0, 0), 9), (W, H)); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(g * (1.1 if p['decor'] == 'cieux' else .6), 0, 1)); l = im.mean(2, keepdims=True); im = l + (im - l) * 1.13; im = np.clip(im, 0, 1); im = im + .10 * (im * im * (3 - 2 * im) - im); im = im * np.array([.97, 1.0, 1.03], np.float32); im = im * _VIG
    im = im * noir(t)
    if 120.25 <= t < 121.5: k = sm(min(1, max(0, (t - 120.25) / .25))) * (1 - sm(min(1, max(0, (t - 120.9) / .6)))); im = im * (1 - k) + np.array([.90, .97, 1.], np.float32) * k
    if t > 139.4 and sen == 'cocos': pass
    n = np.random.default_rng(i).normal(0, .009, (H // 2, W // 2, 1)).astype(np.float32); im = im + cv2.resize(n, (W, H))[..., None]
    x = Image.fromarray((np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8)).convert('RGBA')
    # incrustations
    if sen == 'cabine':
        for n, cx, d in (('sen', 215, .85), ('fra', 540, 1.8), ('ame', 865, 2.4)):
            if t > d: zz = z; colle(x, _DR[n], W / 2 + (cx - W / 2) * zz, 500 + 6 * math.sin(t * 3 + cx) - 20 * (zz - 1) * 10, pop(t - d) * 1.12, 2.5 * math.sin(t * 2 + cx))
    if 34.85 < t < 39.3: colle(x, _P('100 FRUITS', 'IDENTIQUES' if t > 35.5 else None), 540, 270, pop(t - 34.85))
    if 61.45 < t < 63.55: n = int(min(100, 1 + 99 * sm(min(1, (t - 61.5) / 1.6)))); colle(x, _P(f'{n}/100', 'RAISINS', (120, 230, 90) if n == 100 else (255, 214, 32)), 540, 270, pop(t - 61.45))
    if 94.3 < t < 117.8:
        n = int(np.interp(t, [94.3, 95.6, 96.8, 98.6], [1, 25, 50, 94])) if t < 98.9 else 95 + sum(t > q for q in COMPTE[1:]); d = max([0] + [q for q in (94.3,) + tuple(COMPTE) if q <= t]); colle(x, _P(f'{n}/100', None, (255, 214, 32) if n < 95 else (255, 84, 60)), 540, 270, 1 + .16 * max(0, 1 - (t - d) / .3) if t > 94.6 else pop(t - 94.3))
    if sen == 'abonne':
        v = t - 68.1; colle(x, _PO, 800, 420 + 8 * math.sin(t * 5), pop(v - 1.9) * (1 + .12 * max(0, 1 - abs(v - 2.7) / .15)), -8 + 6 * math.sin(t * 6)) if v > 1.9 else None
        if v > 3.0: colle(x, _B1 if v < 4.05 else _B2, 720, 700, pop(v - 3.0) * (1 - .10 * max(0, 1 - abs(v - 4.05) / .12)))
    if sen == 'cocos': colle(x, _P('100/100', 'NOIX DE COCO', (120, 230, 90)), 540, 290, pop(t - 139.6))
    if t < 143: sous_titre(x, t)
    if t > 142.75: x = Image.blend(x, Image.new('RGBA', x.size, (0, 0, 0, 255)), min(1, (t - 142.75) / .45))
    return np.asarray(x.convert('RGB'))
COMPTE = json.load(open('compte.json')); _pc = {}
def _P(*a):
    if a not in _pc: _pc[a] = pancarte(*a)
    return _pc[a]
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); _VIG = (1 - .30 * np.clip(np.hypot((_x / W - .5) * 1.0, (_y / H - .48) * 1.15) - .32, 0, 1) ** 1.2 * 1.6)[..., None]
_DR = {n: drapeau(n) for n in ('sen', 'fra', 'ame')}; _PO = pouce(); _B1, _B2 = bouton("S'ABONNER", (226, 26, 40)), bouton('ABONNÉ ✓' if False else 'ABONNÉ !', (90, 92, 98))
def bloc(a):
    k, i0, i1 = a; f = f'rendu/bloc_{i0:04d}_{i1:04d}.mp4'; g = f + '.part'
    if os.path.exists(f): return f
    e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-threads', '1', '-pix_fmt', 'yuv420p', '-f', 'mp4', g], stdin=subprocess.PIPE)
    for i in range(i0, i1): e.stdin.write(image(i).tobytes())
    e.stdin.close(); assert e.wait() == 0; os.replace(g, f); return f
if __name__ == '__main__':
    if sys.argv[1] == 'image':
        for s in sys.argv[2:]: Image.fromarray(image(int(float(s) * FPS))).save(f'rendu/v_{s}.jpg', quality=92)
        sys.exit()
    a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, 143.25); i0, i1 = int(a * FPS), int(b * FPS); c = [i0] + sorted(round(p['a'] * FPS) for p in PL if i0 < round(p['a'] * FPS) < i1) + [i1]
    with ProcessPoolExecutor(int(os.environ.get('NP', 4))) as ex: L = list(ex.map(bloc, [(k, c[k], c[k + 1]) for k in range(len(c) - 1)]))
    open('rendu/l.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'rendu/l.txt', '-ss', str(a), '-t', str(b - a), '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', sys.argv[1]], check=True)
