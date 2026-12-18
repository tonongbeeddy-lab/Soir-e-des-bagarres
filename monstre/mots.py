# Minutage des lignes et des mots (sous-titres) : phrases recalées sur les silences de la voix.
import re, subprocess, json
e = subprocess.run(['ffmpeg', '-i', 'voix_orig.mp3', '-af', 'silencedetect=n=-32dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
segs = []; prev = 0
for s, t in zip(st, en):
    if s - prev > 0.1: segs.append((prev, s))
    prev = t
END = 106.62
if END - prev > .1: segs.append((prev, END))
L = [l.rstrip('\n') for l in open('texte.txt', encoding='utf-8') if l.strip()]
lines = [(l.split('|')[0] if '|' in l else 'N', l.split('|')[-1]) for l in L]
txt = ' '.join(t for _, t in lines); n = len(txt); speech = sum(b - a for a, b in segs)
def at(frac):
    s = frac * speech
    for a, b in segs:
        if s <= b - a: return a + s
        s -= b - a
    return segs[-1][1]
starts = [s for s, _ in segs]
pos = 0; T = []
for who, t in lines:
    est = at(pos / n); c = min(starts, key=lambda s: abs(s - est))
    T.append(c if abs(c - est) < 1.0 else est); pos += len(t) + 1
# recalage vérifié à la main (durées des phrases contre les blocs de parole)
FIX = {"Ils ont immédiatement": 78.64, "Mais ce qu'ils": 80.66, "Nous avons": 83.59, "Après plusieurs": 85.77,
       "J'avais fait": 90.49, "Quelques heures": 94.68, "Mais mon ex, elle": 97.08, "C'était mon plan": 101.36}
LAUGH = (99.83, 101.24)   # rire démoniaque (pas de sous-titre)
for i, (who, t) in enumerate(lines):
    for k, v in FIX.items():
        if t.startswith(k): T[i] = v
for i in range(1, len(T)):
    if T[i] <= T[i - 1]: T[i] = T[i - 1] + 0.3
def speech_between(a, b):
    out = []
    for x, y in segs:
        x, y = max(x, a), min(y, b)
        if y > x: out.append((x, y))
    return out or [(a, b)]
W = []; LN = []
for i, (who, t) in enumerate(lines):
    a = T[i]; b = T[i + 1] if i + 1 < len(lines) else END
    if a < LAUGH[0] < b: b = LAUGH[0]
    sp = speech_between(a, b); tot = sum(y - x for x, y in sp)
    ws = t.split(' '); ch = [len(w) + 1 for w in ws]; acc = 0; s = sum(ch)
    for w, c in zip(ws, ch):
        f = acc / s * tot
        for x, y in sp:
            if f <= y - x: tt = x + f; break
            f -= y - x
        else: tt = sp[-1][1]
        W.append([round(tt, 2), w]); acc += c
    LN.append([round(a, 2), who, t])
open('mots.js', 'w', encoding='utf-8').write('// généré par mots.py\nconst LINES=' + json.dumps(LN, ensure_ascii=False) + ';\nconst WORDS=' + json.dumps(W, ensure_ascii=False) + ';\n')
for a, who, t in LN: print(f'{a:6.2f} {who} {t[:60]}')
