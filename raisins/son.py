# Voix d'enfant : la voix séparée est transformée par rôle (hauteur + timbre), lissée, puis remixée avec le fond d'origine -> mix.wav
import subprocess, numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
v, sr = sf.read('sep/voix.flac'); v = v.mean(1) if v.ndim > 1 else v; f, _ = sf.read('sep/fond.flac')
#        début  fin    timbre hauteur étendue   (narrateur = enfant clair ; chef = plus grave ; voix céleste = grosse voix)
ROLES = [(0, 26.86, 1.24, 280, 1.1), (26.86, 39.32, 1.12, 222, 1.15), (39.32, 77.9, 1.24, 280, 1.1), (77.9, 86.75, 1.12, 222, 1.15), (86.75, 129.15, 1.24, 280, 1.1), (129.15, 133.6, 1.06, 200, 1.1), (133.6, 136.45, 1.24, 280, 1.1), (136.45, 144, 1.27, 295, 1.2)]
# coupe au point le plus calme près de chaque frontière
env = np.convolve(v ** 2, np.ones(882) / 882, 'same'); B = [0]
for r in ROLES[1:]: a = int((r[0] - .22) * sr); B.append(a + int(np.argmin(env[a:a + int(.44 * sr)])))
B.append(len(v)); out = np.zeros(len(v) + sr); M = 441
for (a, b, fo, hz, et), i, j in zip(ROLES, B[:-1], B[1:]):
    s = call(parselmouth.Sound(np.pad(v[i:j], 2205), sr), 'Change gender', 70, 480, fo, hz, et, 1.0).values[0]; s = s[2205:2205 + j - i]; w = np.ones(len(s)); w[:M] = np.linspace(0, 1, M); w[-M:] = np.linspace(1, 0, M); s = s * w
    if hz == 200:                              # écho céleste
        for d, g in ((.11, .34), (.23, .22), (.37, .13), (.55, .07)): out[i + int(d * sr):i + int(d * sr) + len(s)] += s * g
    out[i:i + len(s)] += s
sf.write('cache/v0.wav', out[:len(v)], sr)
af = 'highpass=f=110,lowpass=f=11500,afftdn=nr=9:nf=-46:tn=1,deesser=i=0.35:m=0.5:f=0.5,equalizer=f=300:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.4:g=1.5,equalizer=f=7500:t=q:w=2:g=-2,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,loudnorm=I=-16:TP=-1.5:LRA=9'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'cache/v0.wav', '-af', af, '-ar', '44100', 'voix.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voix.wav', '-i', 'sep/fond.flac', '-filter_complex', '[0:a]aformat=channel_layouts=stereo[a];[1:a]volume=0.9[f];[a][f]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '44100', 'mix.wav'], check=True)
x, _ = sf.read('voix.wav'); p = parselmouth.Sound(x, 44100).to_pitch(None, 75, 600); q, t = p.selected_array['frequency'], p.xs()
for r in ROLES: k = q[(t > r[0]) & (t < r[1]) & (q > 0)]; print(r[:2], 'hauteur médiane', int(np.median(k)))
