# mots_whisper.json (transcription minutée) -> data.js : lignes et morceaux de sous-titres (2-3 mots, mot clé en rouge)
import json, re
W = json.load(open('mots_whisper.json'))
FIX = {'effacé.': 'effacée.', 'nawal.': 'NAWAL.'}
KEY = {'MEXIQUE', 'CROIX', 'NUIT', 'PATTES', 'NAWAL', 'JOUR', 'VILLAGE', 'JAMBES', 'FEU', 'CHIEN', 'BLESSE', 'BLESSURE', 'ONCLE', 'SOURIT', 'BESOIN',
       'GRIFFES', 'VOISINS', 'ARRÊTENT', 'FEU', 'HURLEMENT', 'SANG', 'ÉPAULE', 'LONGUES', 'AOÛT', 'GRIMACE', 'DORMIR', 'HEURES', 'GRINCE', 'BRAISES',
       'SEULES', 'CHAMBRE', 'RENIFLE', 'COU', 'BRUIT', 'DIX', 'SOIR', 'PLUIE', 'EFFACÉE', 'PORTE', 'CONNAIS', 'GRAND', 'OUBLIÉ'}
words = []
for x in W:
    w = FIX.get(x['w'], x['w'])
    if (w.startswith('-') or w.startswith("'")) and words: words[-1]['w'] += w; words[-1]['e'] = x['e']; continue
    words.append({'w': w, 's': x['s'], 'e': x['e']})
chunks = []; cur = None
for i, x in enumerate(words):
    gap = i and x['s'] - words[i - 1]['e'] > .25
    endp = cur and re.search(r'[.,?!:]$', cur['ws'][-1])
    if not cur or len(cur['ws']) >= 3 or gap or endp or len(' '.join(cur['ws'] + [x['w']])) > 18:
        cur = {'ws': [], 's': x['s']}; chunks.append(cur)
    cur['ws'].append(x['w']); cur['e'] = x['e']
for i, c in enumerate(chunks):
    n = chunks[i + 1] if i + 1 < len(chunks) else None
    c['e2'] = round(min(n['s'], c['e'] + .45) if n else c['e'] + .6, 3)
    up = [re.sub(r"[^\wÀ-ÿŒœ'-]", '', w.upper()) for w in c['ws']]
    c['k'] = next((j for j, u in enumerate(up) if u in KEY or u.split("'")[-1] in KEY), -1)
    c['t'] = ' '.join(c['ws']).upper()
import subprocess, numpy as np
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voix.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
hop = 16000 // 30; n = len(pcm) // hop
db = np.array([20 * np.log10(np.sqrt(np.mean(pcm[i * hop:(i + 2) * hop] ** 2)) + 1e-9) for i in range(n)])
lip = [round(float(x), 2) for x in np.convolve(np.clip((db + 40) / 24, 0, 1), [.25, .5, .25], 'same')]
open('data.js', 'w', encoding='utf-8').write('window.D=' + json.dumps({'lip': lip, 'chunks': [{'t': c['t'], 'ws': [w.upper() for w in c['ws']], 'k': c['k'], 's': c['s'], 'e2': c['e2']} for c in chunks]}, ensure_ascii=False) + ';\n')
print(len(chunks)); [print(round(c['s'], 2), c['t'], c['k']) for c in chunks[:12]]
