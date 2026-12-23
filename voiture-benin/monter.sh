#!/bin/bash
# Montage final : finitions des images 3D, citation du plan 8, motion design, son -> ours.mp4. PY = python avec numpy, scipy, Pillow
cd "$(dirname "$0")"; set -e; mkdir -p rendu/ffin rendu/cit
for i in 0 1 2; do PART=$i/3 $PY film_post.py rendu/f3d rendu/ffin tout & done; wait
node capture.js rendu/cit sur film 567 653 0 1
$PY - <<'P'
import os, numpy as np
from PIL import Image
COUPES = [159, 234, 299, 383, 449, 561, 653]; os.makedirs('rendu/film', exist_ok=True); L = lambda f: f'rendu/ffin/{f:04d}.jpg'; manque = melange = 0; c = max(COUPES)
for f in range(653):
    if os.path.exists(L(f)): a = Image.open(L(f)).convert('RGB')
    else:   # image pas encore calculée : moyenne des voisines du même plan
        deb = max([0] + [k for k in COUPES if k <= f]); fin = min(k for k in COUPES if k > f); p = next((k for k in range(f - 1, max(deb, f - 3) - 1, -1) if os.path.exists(L(k))), None); s = next((k for k in range(f + 1, min(fin, f + 4)) if os.path.exists(L(k))), None); v = [k for k in (p, s) if k is not None]
        if not v: manque += 1; print('manque', f); continue
        a = Image.fromarray(np.mean([np.asarray(Image.open(L(k)).convert('RGB'), float) for k in v], 0).astype(np.uint8)); melange += 1
    q = f'rendu/cit/{f:04d}.png'
    if os.path.exists(q): a = a.convert('RGBA'); a.alpha_composite(Image.open(q).convert('RGBA')); a = a.convert('RGB')
    a.save(f'rendu/film/{f:04d}.jpg', quality=95)
for f in range(653, 1248):
    if not os.path.exists(f'rendu/film/{f:04d}.jpg'): os.link(f'rendu/fmd/{f:04d}.jpg', f'rendu/film/{f:04d}.jpg')
print('images interpolées', melange, 'manquantes', manque)
P
ffmpeg -v error -y -framerate 30 -i rendu/film/%04d.jpg -i rendu/son.wav -c:v libx264 -crf 24 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -t 41.6 -movflags +faststart ours.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact ours.mp4
