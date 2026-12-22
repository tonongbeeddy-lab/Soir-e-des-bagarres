# Voix d'enfant : sépare-t-on déjà la voix (sep/*_voix.flac) ; ici, changement de timbre (formants) et de hauteur
# avec Praat (« Change gender »), puis lissage/nettoyage avec ffmpeg, et remixage avec le fond d'origine.
import sys, subprocess, parselmouth, numpy as np
from parselmouth.praat import call
FORMANT, PITCH, RANGE = 1.27, 285, 1.15
def convert(src, dst):
    s = parselmouth.Sound(src).convert_to_mono()
    s = call(s, 'Resample', 44100, 50)
    out = call(s, 'Change gender', 75, 500, FORMANT, PITCH, RANGE, 1.0)
    out.save(dst, 'WAV')
for k in sys.argv[1:]:
    convert(f'sep/{k}_voix.flac', f'{k}_enfant_brut.wav')
    # lissage : coupe le grave et l'aigu parasites, débruitage léger, adoucit les « s », compresse doucement, égalise
    af = ('highpass=f=120,lowpass=f=10500,afftdn=nr=10:nf=-45:tn=1,deesser=i=0.35:m=0.5:f=0.5,'
          'equalizer=f=320:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.4:g=1.5,equalizer=f=7500:t=q:w=2:g=-2,'
          'acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,'
          'agate=threshold=-48dB:ratio=2:attack=5:release=150,loudnorm=I=-16:TP=-1.5:LRA=9')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{k}_enfant_brut.wav', '-af', af, '-ar', '44100', f'{k}_voix_enfant.wav'], check=True)
    # remixage avec le fond (musique, bruitages) d'origine
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{k}_voix_enfant.wav', '-i', f'sep/{k}_fond.flac', '-filter_complex',
        '[1:a]aformat=channel_layouts=mono,volume=0.8[f];[0:a][f]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1:LRA=11',
        '-ar', '44100', '-b:a', '192k', f'{k}_complet_enfant.mp3'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{k}_voix_enfant.wav', '-b:a', '192k', f'{k}_voix_enfant.mp3'], check=True)
    p = parselmouth.Sound(f'{k}_voix_enfant.wav').to_pitch(); v = p.selected_array['frequency']; v = v[v > 0]
    print(k, 'F0 médiane', round(float(np.median(v))), 'Hz')
