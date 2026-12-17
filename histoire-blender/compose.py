# Débruite les images Blender, les agrandit en 1080x1920, superpose le calque texte et la voix originale.
# python3 compose.py frames overlay.mov ../histoire/voix.mp3 histoire-blender.mp4
import cv2, os, sys, subprocess
src, ov, voice, out = sys.argv[1:5]
dn = src.rstrip('/') + '_dn'; os.makedirs(dn, exist_ok=True)
files = sorted(f for f in os.listdir(src) if f.endswith('.png'))
for i, f in enumerate(files):
    o = os.path.join(dn, f)
    if not os.path.exists(o):
        cv2.imwrite(o, cv2.fastNlMeansDenoisingColored(cv2.imread(os.path.join(src, f)), None, 5, 5, 5, 15))
n = int(files[-1][:5]) + 1
assert len(files) == n, f"images manquantes : {len(files)}/{n}"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '12', '-i', os.path.join(dn, '%05d.png'), '-i', ov, '-i', voice,
    '-filter_complex', '[0]scale=1080:1920:flags=lanczos,fps=24,eq=saturation=1.06[b];[b][1]overlay=format=auto,format=yuv420p[v]',
    '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-t', '138.6', out], check=True)
print('ok', out)
