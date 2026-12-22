# Bande-son : voix d'enfant + musique angoissante + bruitages -> mix.wav / mix.mp3
import os, sys, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'monstre'))
import audio as A
SR = A.SR; DUR = 75.0
tt, band, nrm, fade, noise, place, pad, boomy = A.tt, A.band, A.nrm, A.fade, A.noise, A.place, A.pad, A.boomy
def mbox(n, d=1.8):   # boîte à musique
    t = tt(d); f = A.note_hz(n); return fade((np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 4.1 * t)) * np.exp(-t * 2.2), .002, .2)
def knock():
    x = boomy(.18, 180) * .6; place(x, band(noise(.05), 600, 3000) * np.exp(-tt(.05) / .01), 0); return nrm(x)
def cicadas(d):
    t = tt(d); return band(noise(d), 4000, 7500) * (.55 + .45 * np.sin(2 * np.pi * 37 * t)) * (.7 + .3 * np.sin(2 * np.pi * .3 * t))
def wind(d): return band(noise(d), 150, 900) * (.6 + .4 * np.sin(2 * np.pi * .13 * tt(d)))
def engine(d): t = tt(d); return band(noise(d), 40, 220) * (.8 + .2 * np.sin(2 * np.pi * 9 * t)) + .3 * np.sin(2 * np.pi * 52 * t)
def sting(): x = pad([45, 46, 52, 57, 58], 3.0, 2500); place(x, boomy(2.0, 38) * .8, 0); return nrm(x)
def music():
    m = np.zeros(int(DUR * SR))
    place(m, pad([33, 40, 45, 48], 13.2, 600), 0, .5)
    for i, n in enumerate([69, 72, 76, 75, 72, 69, 68, 64] * 2): place(m, mbox(n + 12), .3 + i * .8, .22)
    place(m, fade(cicadas(12.8), 1, 1.2), 13.1, .22)
    place(m, pad([45, 52, 57, 60], 12.6, 900), 13.1, .28)
    for i, n in enumerate([76, 72, 69, 72, 74, 71, 67, 71]): place(m, mbox(n, 1.4), 13.4 + i * .9, .12)
    place(m, pad([34, 41, 46], 6.0, 500), 18.4, .5)
    place(m, sting(), 7.85, .6); place(m, sting(), 27.2, .85); place(m, sting(), 11.15, .35)
    place(m, fade(wind(19.0), 1, 1), 30.3, .35)
    place(m, pad([31, 38, 44], 19.0, 450), 30.3, .45)
    place(m, sting(), 41.1, .4); place(m, sting(), 45.9, .7); place(m, boomy(1.6, 34), 47.72, .9)
    place(m, fade(engine(10.0), .8, .6), 49.6, .45)
    place(m, sting(), 56.15, .8); place(m, boomy(1.2, 40), 59.25, .7)
    place(m, pad([40, 47, 52, 55], 10.0, 700), 59.9, .3)
    place(m, A.heartbeat(5, 90), 67.0, .55)
    place(m, sting(), 70.05, .9); place(m, pad([33, 39, 45], 5.0, 500), 70.05, .5); place(m, boomy(2.5, 32), 73.4, .8)
    return m
def main():
    n = int(DUR * SR)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'voix.mp3'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    vv = np.frombuffer(raw, np.int16).astype(float) / 32768; v = np.zeros(n); v[:min(n, len(vv))] = vv[:n]
    fx = np.zeros(n)
    for tk in [35.9, 36.3, 36.7, 37.1, 52.2, 52.6, 53.0, 63.3, 63.7, 64.1]: place(fx, knock(), tk, .8)
    place(fx, A.whoosh(), 3.5, .3); place(fx, A.whoosh(), 19.85, .4)
    mu = music()
    w = int(.05 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, 'same')); e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
    duck = 1 - .45 * np.clip(e / (np.percentile(e, 90) + 1e-9), 0, 1)
    out = v / np.max(np.abs(v)) * .9 + fx * .45 + mu * .3 * duck
    k = int(1.2 * SR); out[-k:] *= np.linspace(1, 0, k)
    out = np.tanh(out * 1.1) / np.tanh(1.1); out = out / np.max(np.abs(out)) * .95
    wav = os.path.join(HERE, 'mix.wav')
    with wave.open(wav, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-b:a', '160k', os.path.join(HERE, 'mix.mp3')], check=True); print('ok')
if __name__ == '__main__': main()
