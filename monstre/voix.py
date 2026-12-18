# Rend la voix du monstre grave et caverneuse (sans changer le minutage) : python3 voix.py
import subprocess, numpy as np, wave, os
SR = 44100
MONSTRE = [(24.62, 25.92), (42.70, 43.70), (61.22, 63.24), (71.55, 73.12)]   # répliques du monstre dans voix_orig.mp3

def load(p, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, *extra, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768

def save(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

v = load('voix_orig.mp3')
for a, b in MONSTRE:
    i, j = int(a * SR), int(b * SR); save('_seg.wav', v[i:j])
    deep = load('_seg.wav', ['-af', 'rubberband=pitch=0.62:formant=shifted,aecho=0.8:0.6:45|90:0.35|0.2,bass=g=6:f=120'])
    sub = load('_seg.wav', ['-af', 'rubberband=pitch=0.42:formant=shifted,lowpass=f=900'])
    n = j - i; deep = np.pad(deep, (0, max(0, n - len(deep))))[:n]; sub = np.pad(sub, (0, max(0, n - len(sub))))[:n]
    m = deep + 0.45 * sub
    m *= np.sqrt((v[i:j] ** 2).mean()) / (np.sqrt((m ** 2).mean()) + 1e-9) * 1.25
    f = int(0.03 * SR); ramp = np.linspace(0, 1, f)
    m[:f] = v[i:i + f] * (1 - ramp) + m[:f] * ramp; m[-f:] = m[-f:] * (1 - ramp) + v[j - f:j] * ramp
    v[i:j] = m
save('_voix.wav', v / max(1, np.abs(v).max() / 0.97))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '_voix.wav', '-c:a', 'libmp3lame', '-b:a', '192k', 'voix.mp3'], check=True)
os.remove('_seg.wav'); os.remove('_voix.wav'); print('ok voix.mp3')
