# Rendu de la pub Club Jass : python3 render.py [club_jass.mp4] [--stills 3,10,18]
# 1) charge index.html#render dans Chromium headless (1080x1920) ;
# 2) si voix.mp3 est présent, étire la frise pour finir 1,5 s après la voix ;
# 3) synthétise sfx.wav, le normalise (-16 LUFS), applique le ducking sous la voix et mixe ;
# 4) capture chaque image (JPEG 92) et l'envoie à ffmpeg (H.264 CRF 23, AAC 128 kb/s).
import json, os, re, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright
import sfx

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else 'club_jass.mp4'
STILLS = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--stills=')), None)
FPS = 30
CHROME = '/opt/pw-browsers/chromium'

def dur_of(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)

def pcm(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sfx.SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768

def lufs(p):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None)
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.on('pageerror', lambda e: print('ERREUR PAGE', e))
    pg.goto('file://' + os.path.join(HERE, 'index.html') + '#render')
    pg.wait_for_function('window.__ready', timeout=120000)
    base = pg.evaluate('window.__SCENES[window.__SCENES.length-1].b')
    voice = os.path.exists('voix.mp3')
    if voice:
        vd = dur_of('voix.mp3'); k = (vd + 1.5) / base
        pg.evaluate(f'window.__setK({k})'); print(f'voix {vd:.2f} s -> étirement x{k:.4f}')
    DUR = pg.evaluate('window.__DUR'); N = int(round(DUR * FPS))

    if STILLS:                                    # contrôle qualité : images fixes
        os.makedirs('stills', exist_ok=True)
        for s in STILLS.split(','):
            pg.evaluate('t=>window.__render(t)', float(s))
            pg.screenshot(path=f'stills/{float(s):05.1f}.jpg', type='jpeg', quality=88)
        print('images fixes dans stills/'); b.close(); sys.exit()

    # ---- son
    ev = pg.evaluate('window.__sfx()')
    fx = sfx.build(ev, DUR); sfx.write('sfx_raw.wav', fx)
    m = json.loads(re.findall(r'\{[^{}]*\}', subprocess.run(['ffmpeg', '-hide_banner', '-i', 'sfx_raw.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'sfx_raw.wav', '-af',
        f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
        '-ar', str(sfx.SR), '-ac', '1', 'sfx.wav'], check=True)
    os.remove('sfx_raw.wav')
    if voice:
        v = pcm('voix.mp3'); f = pcm('sfx.wav'); n = len(f)
        v = np.pad(v, (0, max(0, n - len(v))))[:n]
        hop = 441; rms = np.sqrt(np.convolve(v ** 2, np.ones(hop * 4) / (hop * 4), 'same'))
        talk = (rms > 0.012).astype(float)
        a = np.exp(-1 / (0.06 * sfx.SR)); g = np.empty(n); s = 0.0
        for i in range(0, n, hop):                # ducking -6 dB lissé pendant que la voix parle
            target = talk[i]; s = target + (s - target) * a ** hop; g[i:i + hop] = s
        duck = 10 ** (-6 * g / 20)
        # voix à 0 dB ; effets placés 10 dB sous la voix (ils sont normalisés à -16 LUFS dans sfx.wav)
        fx_gain = 10 ** ((lufs('voix.mp3') - 10 - (-16)) / 20)
        sfx.write('_mix_sfx.wav', f * duck * fx_gain)
        audio = ['-i', 'voix.mp3', '-i', '_mix_sfx.wav']
        afilt = '[1:a]aformat=channel_layouts=stereo[v];[2:a]aformat=channel_layouts=stereo[f];[v][f]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]'
    else:
        audio = ['-i', 'sfx.wav']; afilt = '[1:a]aformat=channel_layouts=stereo[a]'

    # ---- image
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', *audio,
        '-filter_complex', afilt, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '23', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '128k', '-t', f'{DUR:.3f}', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        pg.evaluate('t=>window.__render(t)', i / FPS)
        ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        if i % 300 == 0: print(f'{i}/{N}', flush=True)
    ff.stdin.close(); ff.wait(); b.close()
if os.path.exists('_mix_sfx.wav'): os.remove('_mix_sfx.wav')
print('ok', OUT, f'{os.path.getsize(OUT) / 1e6:.1f} Mo')
