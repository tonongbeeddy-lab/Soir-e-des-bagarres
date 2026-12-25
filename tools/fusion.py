"""Ajoute (ou remplace) les modèles d'un paquet dans un autre : python3 tools/fusion.py <source sans extension> <paquet sans extension>"""
import json, sys
S, D = sys.argv[1:3]; hs, hd = [json.load(open(p + '.json')) for p in (S, D)]; bs, bd = [bytearray(open(p + '.bin', 'rb').read()) for p in (S, D)]
T = {'uint16': 2, 'uint32': 4, 'int16': 2, 'uint8': 1, 'int8': 1}; out = bytearray(); H = {}
def copie(e, b):
    e = dict(e)
    for k, v in e.items():
        if isinstance(v, list) and len(v) == 3 and v[2] in T if isinstance(v, list) and len(v) == 3 and isinstance(v[2], str) else False:
            while len(out) % 4: out.append(0)
            o = len(out); out.extend(b[v[0]:v[0] + v[1] * T[v[2]]]); e[k] = [o, v[1], v[2]]
    return e
for k, e in hd.items():
    if k[0] != '_' and k not in hs: H[k] = copie(e, bd)
for k, e in hs.items():
    if k[0] != '_': H[k] = copie(e, bs)
H = {'_base': [len(out)], **H}
json.dump(H, open(D + '.json', 'w'), separators=(',', ':')); open(D + '.bin', 'wb').write(out); print(len(H), 'modèles', len(out))
