# Aligne texte.txt sur les mots minutés de la voix (mots_whisper.json) et calcule
# les formes de bouche image par image (lèvres) -> data.js
import json, re, difflib, subprocess, unicodedata
import numpy as np
FPS = 30
def norm(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    return re.sub(r"[^a-z0-9']", '', w)
W = json.load(open('mots_whisper.json'))
L = [l.rstrip('\n').split('|', 1) for l in open('texte.txt', encoding='utf-8') if l.strip()]
toks = []  # (ligne, mot affiché)
for i, (who, t) in enumerate(L):
    for w in t.split():
        toks.append((i, w))
# découpe "Épisode 1 : ..." etc : les jetons sans lettres restent attachés au précédent
a = [norm(w) for _, w in toks]; b = [norm(x['w']) for x in W]
# chiffres : whisper écrit "60", le texte aussi
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
S = [None] * len(a); E = [None] * len(a)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
        for k in range(i2 - i1): S[i1 + k] = W[j1 + k]['s']; E[i1 + k] = W[j1 + k]['e']
    elif tag == 'replace':   # répartit le bloc
        s0, e0 = W[j1]['s'], W[j2 - 1]['e']
        for k in range(i2 - i1):
            S[i1 + k] = s0 + (e0 - s0) * k / (i2 - i1); E[i1 + k] = s0 + (e0 - s0) * (k + 1) / (i2 - i1)
# trous : interpolation
for k in range(len(a)):
    if S[k] is None:
        p = max([j for j in range(k) if E[j] is not None], default=None)
        n = min([j for j in range(k + 1, len(a)) if S[j] is not None], default=None)
        t0 = E[p] if p is not None else 0; t1 = S[n] if n is not None else t0 + .3
        S[k] = t0; E[k] = max(t0 + .05, t1)
miss = sum(1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal')
words = [{'w': w, 's': round(S[k], 3), 'e': round(E[k], 3), 'l': i} for k, (i, w) in enumerate(toks)]
gaps = [W[j]['s'] for j in range(1, len(W)) if W[j]['s'] - W[j - 1]['e'] > .15] + [W[0]['s']]
lines = []
for i, (who, t) in enumerate(L):
    ws = [x for x in words if x['l'] == i]
    st = ws[0]['s']; c = min(gaps, key=lambda g: abs(g - st))
    if abs(c - st) < .6 and c != st:
        sh = c - st; ws[0]['s'] = c
        if ws[0]['e'] < c + .05: ws[0]['e'] = c + .15
    lines.append({'who': who, 't': t, 's': ws[0]['s'], 'e': ws[-1]['e']})
# ---- lèvres : enveloppe de la voix + voyelle du mot en cours
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voix.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                                   capture_output=True).stdout, np.int16).astype(np.float32) / 32768
DUR = len(pcm) / 16000
n = int(DUR * FPS) + 1; hop = 16000 // FPS
rms = np.array([np.sqrt(np.mean(pcm[i * hop:(i + 1) * hop + hop] ** 2) + 1e-9) for i in range(n)])
db = 20 * np.log10(rms + 1e-9); op = np.clip((db + 42) / 26, 0, 1)
op = np.convolve(op, [.25, .5, .25], 'same')
def vis(word, f):
    w = norm(word).replace("'", '') or 'a'
    # groupes phonétiques simplifiés du français
    seq = []
    for m in re.finditer(r"eau|au|ou|oi|on|an|en|in|ai|ei|eu|[a-z]", w):
        g = m.group()
        if g in ('o', 'au', 'eau', 'on', 'ou', 'u', 'eu'): seq.append('O')
        elif g in ('a', 'an', 'en', 'oi'): seq.append('A')
        elif g in ('e', 'i', 'y', 'ai', 'ei', 'in'): seq.append('E')
        elif g in ('m', 'b', 'p'): seq.append('M')
        elif g in ('f', 'v'): seq.append('F')
        else: seq.append('C')
    seq = seq or ['A']
    return seq[min(len(seq) - 1, int(f * len(seq)))]
LIP = []
for i in range(n):
    t = i / FPS; cur = None
    for x in words:
        if x['s'] <= t < x['e']: cur = x; break
    if cur is None or op[i] < .05: LIP.append([0, 'R']); continue
    v = vis(cur['w'], (t - cur['s']) / max(.01, cur['e'] - cur['s']))
    o = op[i] * {'A': 1, 'O': .8, 'E': .6, 'C': .45, 'M': .05, 'F': .15}[v]
    LIP.append([round(float(o), 2), v])
open('data.js', 'w', encoding='utf-8').write('window.D=' + json.dumps({'dur': round(DUR, 3), 'lines': lines, 'words': words, 'lip': LIP}, ensure_ascii=False) + ';\n')
print('écarts', miss, 'durée', DUR)
for l in lines: print(f"{l['who']} {l['s']:7.2f} {l['e']:7.2f}  {l['t']}")
