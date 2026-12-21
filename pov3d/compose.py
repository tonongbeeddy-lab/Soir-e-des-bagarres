# Débruitage des images Cycles + montage final (1080x1920, 30 i/s) avec le son de la vidéo de référence.
import cv2, glob, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'frames'); DN = os.path.join(HERE, 'frames_dn'); os.makedirs(DN, exist_ok=True)

def dn(p):
    q = os.path.join(DN, os.path.basename(p))
    if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(p): return
    im = cv2.imread(p)
    im = cv2.fastNlMeansDenoisingColored(im, None, 5, 6, 5, 17)
    im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(q, im)

if __name__ == '__main__':
    fs = sorted(glob.glob(os.path.join(SRC, '*.png')))
    with ProcessPoolExecutor(4) as ex: list(ex.map(dn, fs))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pov_realiste.mp4')
    son = os.path.join(HERE, '..', 'pov', 'son.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', os.path.join(DN, '%04d.png'), '-i', son,
                    '-vf', 'fade=t=out:st=7.9:d=0.4', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print('ok', out)
