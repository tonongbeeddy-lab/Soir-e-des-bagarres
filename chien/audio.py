# Bande-son : voix + musique douce (piano, nappes) + quelques bruitages -> mix.wav / mix.mp3
import os, sys, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'monstre'))
import audio as A           # outils de synthèse du projet « Monstre » (pad, pluck, band, bruitages…)
SR = A.SR; DUR = 143.6
tt, band, nrm, fade, noise, place, pad, boomy = A.tt, A.band, A.nrm, A.fade, A.noise, A.place, A.pad, A.boomy

def piano(n, d=1.6):
    t = tt(d); f = A.note_hz(n); y = 0
    for k, a in ((1, 1), (2, .45), (3, .2), (4, .1)): y = y + a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + k * .9))
    return fade(y * np.minimum(1, t / .004), .001, .2)
def crash():   # vase qui se brise
    x = band(noise(.9), 1800, 9000) * np.exp(-tt(.9) / .12)
    for i in range(7): place(x, band(noise(.08), 2500, 8000) * np.exp(-tt(.08) / .015) * .8, .05 + i * .07)
    place(x, boomy(.3, 120) * .3, 0); return nrm(x)
def slam():
    x = boomy(.6, 70); place(x, band(noise(.25), 200, 2500) * np.exp(-tt(.25) / .04) * .7, 0); return nrm(x)
def creak():
    t = tt(1.0); f = 380 + 120 * np.sin(t * 7) + 60 * np.sin(t * 23)
    return fade(nrm(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(t * 40)) * np.exp(-((t - .5) / .3) ** 2)), .05, .2)
def step(): return nrm(band(noise(.12), 80, 900) * np.exp(-tt(.12) / .025))

def music():
    m = np.zeros(int(DUR * SR))
    # thème doux et triste (la mineur, 72 bpm), du début jusqu'au bureau
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    beat = 60 / 72
    for i in range(int(59.5 / (4 * beat))):
        c = prog[i % 4]; t0 = i * 4 * beat
        place(m, pad([c[0] - 12] + c, 4 * beat + .3, 900), t0, .30)
        for j, n in enumerate([c[0], c[1], c[2], c[1] + 12, c[2], c[1], c[2] + 12, c[1]]):
            place(m, piano(n + 12, 1.4), t0 + j * beat / 2, .16 if (i < 3 or i > 5) else .12)
    place(m, A.shimmer(), 12.9, .5)                 # le bébé ouvre les yeux
    # bureau : nappe grave, tension qui monte pendant la dispute
    place(m, pad([45, 52, 57], 38.0, 600), 60.0, .32)
    for b in np.arange(84.4, 98.6, beat): place(m, boomy(.35, 55), b, .2)
    place(m, pad([41, 48, 53], 10.5, 500), 102.5, .34)
    for i, n in enumerate([69, 67, 64, 62, 60, 57]): place(m, piano(n, 2.0), 103.0 + i * 1.6, .12)
    # couloir : suspense, puis cœur qui bat
    place(m, pad([38, 45, 51], 17.0, 450), 112.6, .4)
    for b in np.arange(113.0, 129.4, 1.2): place(m, piano(81, .8), b, .05)
    place(m, pad([33, 39, 45], 14.5, 700), 129.3, .5)
    place(m, A.heartbeat(14, 78), 129.6, .55)
    place(m, boomy(2.5, 34), 141.2, .9)
    return m

def main():
    n = int(DUR * SR)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'voix.mp3'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    vv = np.frombuffer(raw, np.int16).astype(float) / 32768; v = np.zeros(n); v[:min(n, len(vv))] = vv[:n]
    fx = np.zeros(n)
    place(fx, crash(), 54.0, .9)
    place(fx, creak(), 60.2, .35); place(fx, slam(), 62.1, .35)
    place(fx, creak(), 100.4, .35); place(fx, slam(), 101.15, 1.0)
    for i, t0 in enumerate(np.arange(113.0, 119.3, .55)): place(fx, step(), t0, .25)
    place(fx, A.whoosh(), 6.25, .25); place(fx, A.whoosh(), 112.5, .25)
    mu = music()
    w = int(.05 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, 'same'))
    e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
    duck = 1 - .5 * np.clip(e / (np.percentile(e, 90) + 1e-9), 0, 1)
    out = v / np.max(np.abs(v)) * .9 + fx * .35 + mu * .22 * duck
    out = np.tanh(out * 1.1) / np.tanh(1.1); out = out / np.max(np.abs(out)) * .95
    wav = os.path.join(HERE, 'mix.wav')
    with wave.open(wav, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-b:a', '160k', os.path.join(HERE, 'mix.mp3')], check=True)
    print('ok', len(out) / SR)

if __name__ == '__main__': main()
