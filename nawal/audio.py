# Bande-son : voix d'enfant + musique angoissante + bruitages -> mix.wav / mix.mp3
import os, sys, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'monstre'))
import audio as A
SR = A.SR; DUR = 76.0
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
def scratch():
    x = band(noise(.35), 1500, 6000) * np.abs(np.sin(np.pi * tt(.35) / .35)) ** .5; return nrm(x)
def creak(d=1.2):
    t = tt(d); f = 180 + 120 * np.sin(2 * np.pi * .7 * t) + 40 * np.sin(2 * np.pi * 13 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(np.pi * t / d) ** 2); return nrm(band(x + .3 * np.sign(x), 200, 3000))
def growl(d=1.5):
    t = tt(d); x = band(noise(d), 60, 400) * (.6 + .4 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d); return nrm(x)
def howl(d=2.6):
    t = tt(d); f = 380 + 260 * np.sin(np.pi * t / d) ** .7
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR); x += band(noise(d), 400, 2500) * .25
    return nrm(fade(x * np.sin(np.pi * t / d), .05, .4))
def gunshot():
    x = band(noise(1.2), 80, 6000) * np.exp(-tt(1.2) / .09); place(x, boomy(1.0, 50) * .8, 0); return nrm(x)
def sniff():
    x = np.zeros(int(.9 * SR))
    for i in range(3): place(x, band(noise(.18), 800, 4000) * np.sin(np.pi * tt(.18) / .18), i * .26)
    return nrm(x)
def rain(d): return band(noise(d), 1200, 9000) * .6 + band(noise(d), 200, 900) * .3
def music():
    m = np.zeros(int(DUR * SR))
    # nappe grave continue + guitare/boîte à musique mineure (fond effrayant)
    for t0, d, ch in [(0, 19.2, [38, 45, 50, 53]), (19.1, 7.1, [40, 47, 52, 55]), (26.1, 19.3, [34, 41, 46, 49]), (45.3, 15.9, [33, 40, 45, 48]), (61.1, 15.0, [36, 43, 48, 51])]:
        place(m, fade(pad(ch, d + .5, 650), 1.2, 1.5), t0, .5)
    mel = [74, 77, 76, 74, 70, 69, 70, 72]
    for i in range(80):
        tt0 = .4 + i * .95
        if tt0 > 72: break
        n = mel[i % 8] - (0 if tt0 < 26 else 5 if tt0 < 61 else 2)
        place(m, mbox(n, 1.6), tt0, .16 if 19 < tt0 < 26 else .11)
    for t0 in [7.45, 13.0, 27.9, 33.6, 44.2, 50.0, 55.4, 66.8, 71.8]: place(m, sting(), t0, .55)
    place(m, fade(wind(35.0), 2, 2), 26.1, .3); place(m, fade(wind(15.0), 2, 2), 61.1, .25)
    place(m, boomy(2.0, 36), 70.65, .9); place(m, boomy(2.5, 32), 73.0, .8)
    place(m, A.heartbeat(8, 70), 57.7, .5); place(m, A.heartbeat(6, 110), 67.0, .5)
    return m
def main():
    n = int(DUR * SR)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'voix.mp3'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    vv = np.frombuffer(raw, np.int16).astype(float) / 32768; v = np.zeros(n); v[:min(n, len(vv))] = vv[:n]
    fx = np.zeros(n)
    place(fx, creak(1.4), 5.3, .5); place(fx, growl(), 6.2, .6); place(fx, growl(2.0), 7.6, .5)
    place(fx, fade(A.cj.whoosh(1.0, 300, 1800), .05, .3) if hasattr(A, 'cj') else A.whoosh(), 13.2, .4)
    place(fx, gunshot(), 15.35, .7); place(fx, howl(1.6), 15.5, .5)
    for i in range(6): place(fx, scratch(), 26.9 + i * .55, .5)
    for i in range(5): place(fx, scratch(), 28.2 + i * .45, .45)
    place(fx, sniff(), 30.5, .5)
    place(fx, gunshot(), 32.95, 1.0); place(fx, howl(), 33.6, .8)
    place(fx, creak(1.8), 48.3, .7); place(fx, creak(1.6), 54.3, .6); place(fx, growl(2.5), 56.4, .4)
    place(fx, sniff(), 58.0, .6); place(fx, sniff(), 59.0, .6)
    place(fx, fade(rain(12.0), 1.0, 1.5), 64.0, .35)
    for i in range(6): place(fx, scratch(), 67.4 + i * .4, .6)
    place(fx, fade(band(noise(2.0), 2000, 7000) * .6, .3, .5), 45.4, .1)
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
