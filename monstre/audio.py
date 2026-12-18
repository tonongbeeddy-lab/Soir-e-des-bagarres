# Bande-son du « Monstre de la Nuit » : bruitages synthétisés + musique + voix -> mix.wav / mix.mp3
# Les instants des bruitages viennent de index.html (window.__sfx), exportés par `node render.js --sfx`.
import json, subprocess, sys, wave, os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'club-jass'))
import sfx as cj  # pop, coin, ding, chaching, kick, thump, whoosh...

SR = cj.SR
DUR = 108.5
rng = np.random.default_rng(11)
HERE = os.path.dirname(os.path.abspath(__file__))


def tt(d): return np.arange(int(d * SR)) / SR


def band(x, lo, hi):
    """Filtre passe-bande rapide dans le domaine fréquentiel."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.clip((f - lo * .7) / (lo * .3 + 1e-9), 0, 1) if lo > 0 else np.ones_like(f)
    g *= np.clip((hi * 1.3 - f) / (hi * .3), 0, 1)
    return np.fft.irfft(X * g, len(x))


def nrm(x, p=1.0):
    m = np.max(np.abs(x)) or 1; return x / m * p


def fade(x, a=.01, r=.05):
    n = len(x); e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e


def noise(d): return rng.standard_normal(int(d * SR))


# ---------- bruitages ----------
def wind():
    d = 14; t = tt(d); y = band(cj.pink(len(t)), 150, 900) * (0.6 + 0.4 * np.sin(t * 0.7) * np.sin(t * 0.31 + 1))
    return fade(nrm(y), 1.5, 4)

def whoosh(): return cj.whoosh(.4, 250, 2600)
def whoosh_low(): return nrm(cj.mix(cj.whoosh(1.2, 90, 700), cj.kick(.8) * .4))

def boomy(d, f0=42):
    t = tt(d); f = f0 + 70 * np.exp(-t / .05); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t / (d / 3)) + .35 * band(noise(d), 30, 250) * np.exp(-t / (d / 5))
    return fade(nrm(y), .001, .1)

def impact(): return nrm(cj.mix(boomy(1.2, 45), cj.thump() * .6))
def thud(): return nrm(cj.mix(boomy(.7, 38), band(noise(.15), 80, 600) * np.exp(-tt(.15) / .03) * .5))
def boom(): return nrm(cj.mix(boomy(3.0, 32), band(noise(3), 20, 400) * np.exp(-tt(3) / .8) * .6, cj.whoosh(1.0, 1500, 200) * .3))

def tick():
    y = np.zeros(int(.8 * SR))
    for i, f in enumerate((2600, 2000)):
        c = cj.tick(f) * 1.0; s = int(i * .38 * SR); y[s:s + len(c)] += c
    return y

def bell(f=196):
    t = tt(5); y = 0
    for r, a, d in ((.5, .6, 4), (1, 1, 3), (1.19, .5, 2), (1.56, .35, 1.6), (2, .45, 1.2), (2.51, .25, .9), (3.01, .2, .6)):
        y = y + a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t / d)
    return fade(nrm(y * np.minimum(1, t / .003)), .001, .3)

def rumble():
    t = tt(4); y = band(noise(4), 25, 140) * np.sin(np.pi * t / 4) ** .8
    return nrm(y)

def sting():
    t = tt(2.4); y = 0
    for f in (110, 116.5, 164.8, 220, 233):
        y = y + np.sign(np.sin(2 * np.pi * f * t)) * .3 + np.sin(2 * np.pi * f * t)
    y = band(y, 60, 2200) * np.exp(-t / .9) * np.minimum(1, t / .02)
    return fade(nrm(y), .001, .3)

def snap():
    y = band(noise(.06), 1800, 6000) * np.exp(-tt(.06) / .008)
    c = cj.tick(3200) * .8; y[:len(c)] += c
    return nrm(y)

def magic():
    t = tt(1.6); y = 0
    for k in range(8):
        f = 600 * 2 ** (k / 4); s = k * .1
        e = np.clip((t - s) * 30, 0, 1) * np.exp(-np.clip(t - s, 0, None) / .4)
        y = y + np.sin(2 * np.pi * f * t) * e
    y = y + .4 * band(noise(1.6), 4000, 12000) * np.sin(np.pi * t / 1.6)
    return fade(nrm(y), .005, .2)

def shimmer():
    t = tt(2.0); y = 0
    for k in range(14):
        f = rng.uniform(1800, 5200); s = rng.uniform(0, 1.2)
        y = y + np.sin(2 * np.pi * f * t) * (t > s) * np.exp(-np.clip(t - s, 0, None) / .25)
    y = y + .5 * np.sin(2 * np.pi * 880 * t * (1 + .3 * t)) * np.sin(np.pi * t / 2)
    return fade(nrm(y), .01, .3)

def heartbeat(n, bpm):
    per = 60 / bpm; y = np.zeros(int((n * per + .6) * SR))
    for i in range(n):
        for o, a in ((0, 1), (.16, .7)):
            b = boomy(.25, 50) * a; s = int((i * per + o) * SR); y[s:s + len(b)] += b
    return nrm(y)

def heart(): return heartbeat(4, 66)
def heartfast(): return heartbeat(9, 140)

def ring():
    t = tt(2.6); on = ((t % 1.3) < .9)
    y = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t))) * on
    return fade(nrm(band(y, 300, 3000)), .005, .05)

def siren():
    d = 6.0; t = tt(d); f = 750 + 350 * np.sin(2 * np.pi * t / 1.1)
    ph = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(ph) + .3 * np.sin(2 * ph) + .15 * np.sin(3 * ph)
    return fade(nrm(y) * np.clip(t / 2.5, 0, 1) ** 1.5 * np.clip((d - t) / 1.5, 0, 1), .01, .1)

def beep():
    t = tt(.11); return fade(np.sin(2 * np.pi * 1000 * t), .003, .01)

def flat():
    t = tt(2.2); return fade(np.sin(2 * np.pi * 1000 * t) * .9, .003, .4)

def pop(): return cj.pop()

def bellding():
    t = tt(1.4); y = np.sin(2 * np.pi * 1568 * t) + .5 * np.sin(2 * np.pi * 2350 * t) + .2 * np.sin(2 * np.pi * 3920 * t)
    return fade(nrm(y * np.exp(-t / .35)), .002, .2)

BANK = dict(wind=wind, whoosh=whoosh, whoosh_low=whoosh_low, impact=impact, thud=thud, boom=boom, tick=tick, bell=bell,
            rumble=rumble, sting=sting, snap=snap, magic=magic, shimmer=shimmer, heart=heart, heartfast=heartfast,
            ring=ring, siren=siren, beep=beep, flat=flat, pop=pop, bellding=bellding,
            chaching=cj.chaching, ding=cj.ding)


# ---------- musique ----------
def note_hz(n): return 440 * 2 ** ((n - 69) / 12)

def pad(notes, d, bright=900):
    t = tt(d); y = 0
    for n in notes:
        f = note_hz(n)
        for dt in (-.12, .12):
            ph = 2 * np.pi * f * (1 + dt / 100) * t
            y = y + np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)
    y = band(y, 40, bright)
    return fade(nrm(y), min(1.5, d / 3), min(1.5, d / 3))

def pluck(n, d=.5):
    t = tt(d); f = note_hz(n)
    y = (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t / .05)) * np.exp(-t / .18)
    return fade(y * np.minimum(1, t / .002), .001, .05)

def place(buf, x, t0, g=1.0):
    s = int(t0 * SR)
    if s >= len(buf): return
    e = min(len(buf), s + len(x)); buf[s:e] += x[:e - s] * g

def music():
    m = np.zeros(int(DUR * SR))
    # 0–14.4 : mystère (la mineur, grave)
    place(m, pad([45, 52, 57, 60], 15.2, 700), 0, .55)
    # 14.4–23.7 : tension (bourdon + pulsation)
    place(m, pad([33, 40, 46], 9.8, 400), 14.2, .75)
    for b in np.arange(16.0, 23.6, .5):
        place(m, boomy(.3, 55), b, .18)
    # 23.7–58 : malicieux (arpège pincé la mineur pentatonique, 100 bpm)
    seq = [57, 60, 64, 67, 69, 67, 64, 60, 57, 60, 62, 64, 62, 60, 59, 56]
    step = 60 / 100 / 2
    k = 0
    for b in np.arange(23.8, 58.2, step):
        place(m, pluck(seq[k % len(seq)] - (0 if (k // 32) % 2 == 0 else 5)), b, .32); k += 1
    for i, c in enumerate([[45, 52, 57], [41, 48, 53], [43, 50, 55], [40, 47, 52]] * 3):
        place(m, pad(c, 3.0, 900), 23.8 + i * 2.88, .35)
    # 58–73.4 : suspense
    place(m, pad([38, 45, 50, 53], 15.6, 650), 58.0, .55)
    for b in np.arange(63.6, 73.3, .75):
        place(m, pluck(81, .3), b, .12)
    # 73.4–99.8 : drame (ré mineur / si bémol, pouls rapide)
    for i, c in enumerate([[38, 45, 50, 53], [34, 41, 46, 50], [36, 43, 48, 52], [33, 40, 45, 49]] * 2):
        place(m, pad(c, 3.6, 800), 73.4 + i * 3.3, .55)
    place(m, pad([38, 45, 50], 3.6, 500), 99.8 - 3.6, .4)
    # 99.8–105.4 : le rire, thème du méchant
    place(m, pad([33, 39, 45, 48], 5.8, 1200), 99.8, .8)
    for i, n in enumerate([57, 56, 57, 63, 57, 56, 57, 60]):
        place(m, pluck(n, .6), 101.4 + i * .5, .35)
    # 105.4 : outro légère
    for i, n in enumerate([69, 72, 76, 81]):
        place(m, pluck(n, .8), 105.5 + i * .18, .35)
    return m


def load_voice():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'voix.mp3'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def main():
    n = int(DUR * SR)
    v = np.zeros(n); vv = load_voice()[:n]; v[:len(vv)] = vv
    fx = np.zeros(n)
    for t0, name, g in json.load(open(os.path.join(HERE, 'sfx.json'))):
        place(fx, nrm(BANK[name]()), t0, g)
    mu = music()
    # ducking : la musique baisse quand la voix parle
    w = int(.05 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, 'same'))
    e = np.convolve(e, np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
    duck = 1 - .55 * np.clip(e / (np.percentile(e, 90) + 1e-9), 0, 1)
    vpk = np.max(np.abs(v))
    out = v / vpk * .9 + fx * .32 * (0.6 + 0.4 * duck) + mu * .16 * duck
    out = np.tanh(out * 1.1) / np.tanh(1.1)
    out = out / np.max(np.abs(out)) * .95
    wav = os.path.join(HERE, 'mix.wav')
    with wave.open(wav, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-b:a', '160k', os.path.join(HERE, 'mix.mp3')], check=True)
    print('ok', len(out) / SR)


if __name__ == '__main__':
    main()
