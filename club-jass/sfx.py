# Effets sonores synthétisés (44,1 kHz) pour la pub Club Jass. Aucun son téléchargé.
import numpy as np, wave

SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.002, d=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    if d: e *= np.exp(-t / d)
    return e

def biquad_bp(x, f0, q=1.2):
    """Passe-bande à fréquence variable (f0 : tableau ou scalaire)."""
    f0 = np.broadcast_to(np.asarray(f0, float), x.shape)
    y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
    for i in range(len(x)):
        w = 2 * np.pi * f0[i] / SR; al = np.sin(w) / (2 * q); c = np.cos(w); a0 = 1 + al
        b0, b2 = al / a0, -al / a0; a1, a2 = -2 * c / a0, (1 - al) / a0
        yi = b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, x[i], y1, yi; y[i] = yi
    return y

def hp(x, k=0.95):  # passe-haut simple
    return np.append(x[0], x[1:] - k * x[:-1])

def pink(n):
    w = rng.standard_normal(n); X = np.fft.rfft(w); f = np.arange(len(X)); f[0] = 1
    return np.fft.irfft(X / np.sqrt(f), n)

def mix(*xs):
    n = max(len(x) for x in xs); return sum(np.pad(x, (0, n - len(x))) for x in xs)

def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1; return x / m * peak

def whoosh(dur=.35, f0=300, f1=3000):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    y = biquad_bp(norm(pink(n)), f0 * (f1 / f0) ** t, 1.5)
    return norm(y * np.sin(np.pi * t) ** 1.5)

def whoosh_low(): return mix(whoosh(.6, 120, 900) * .9, kick(.5) * .5)

def whoosh_circ():
    n = int(.6 * SR); t = np.linspace(0, 1, n)
    f = 800 + 600 * np.sin(t * np.pi * 4)
    return norm(biquad_bp(norm(pink(n)), f, 2) * np.sin(np.pi * t))

def swish(): return whoosh(.3, 1200, 5000) * .8

def shhk(): return whoosh(.25, 2500, 7000) * .7

def pop():
    n = int(.06 * SR); t = np.arange(n) / SR
    f = 600 + 300 * t / .06; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, .002) * np.exp(-t / .03)

def coin(d=.4):
    n = int(.6 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2100, 1), (3400, .6), (5200, .35)))
    return norm(y * env(n, .001) * np.exp(-t / (d / 3)))

def ding():
    n = int(.8 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1320 * t) + .4 * np.sin(2 * np.pi * 2640 * t) + .2 * np.sin(2 * np.pi * 3960 * t)
    return norm(y * env(n, .002) * np.exp(-t / .25)) * .8

def noise_burst(dur, f, q=1.0):
    n = int(dur * SR); return norm(biquad_bp(rng.standard_normal(n), f, q)) * env(n, .001) * np.exp(-np.arange(n) / SR / (dur / 4))

def chaching():
    y = np.zeros(int(.7 * SR))
    for o in (0, .09):
        c = coin(.3); i = int(o * SR); y[i:i + len(c)] += c[:len(y) - i]
    nb = noise_burst(.12, 7000, .7) * .5; i = int(.16 * SR); y[i:i + len(nb)] += nb
    return norm(y)

def kick(dur=.25):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 60 + 90 * np.exp(-t / .03); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / (dur / 3)) * env(n, .001)

def thump():
    k = kick(.25); nb = noise_burst(.06, 1500, .6) * .35
    k[:len(nb)] += nb; return norm(k)

def impact(): return norm(thump() * 1.0)

def tick(f=3000):
    n = int(.015 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / .004) * env(n, .0005)

def ticktock(): return tick(2200) * .8

def page():
    y = np.zeros(int(.25 * SR))
    for o in (0, .1):
        b = noise_burst(.1, 2500, .5) * .7; i = int(o * SR); y[i:i + len(b)] += b[:len(y) - i]
    return y

def riser():
    n = int(1.0 * SR); t = np.linspace(0, 1, n)
    f = 200 * 10 ** t; ph = 2 * np.pi * np.cumsum(f) / SR
    y = .5 * np.sin(ph) + .6 * biquad_bp(norm(pink(n)), f * 1.5, 2)
    return norm(y * t ** 2 * (1 - np.exp(-(1 - t) * 60)))

def notif():
    out = []
    for f in (880, 1320):
        n = int(.09 * SR); t = np.arange(n) / SR
        out.append((np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * env(n, .003) * np.minimum(1, (n - np.arange(n)) / (.01 * SR)))
        out.append(np.zeros(int(.02 * SR)))
    return norm(np.concatenate(out)) * .8

def key(): return norm(mix(noise_burst(.03, 4000, .8), tick(1800) * .5)) * .7

def click(): return norm(mix(tick(1500), kick(.08) * .6, noise_burst(.03, 3000) * .4))

def note():
    n = int(.35 * SR); t = np.arange(n) / SR
    return norm((np.sin(2 * np.pi * 1760 * t) + .3 * np.sin(2 * np.pi * 3520 * t)) * env(n, .002) * np.exp(-t / .12)) * .6

def sparkle():
    y = np.zeros(int(1.2 * SR))
    r = np.random.default_rng(3)
    for i in range(14):
        n = int(.25 * SR); t = np.arange(n) / SR; f = 2500 + r.random() * 4500
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / .05) * env(n, .001) * (1 - i / 16)
        o = int(i * .06 * SR); y[o:o + n] += s[:len(y) - o]
    return norm(y) * .6

BANK = dict(whoosh=whoosh, whoosh_low=whoosh_low, whoosh_circ=whoosh_circ, swish=swish, shhk=shhk, pop=pop, coin=coin, ding=ding,
            chaching=chaching, thump=thump, impact=impact, tick=tick, ticktock=ticktock, page=page, riser=riser,
            notif=notif, key=key, click=click, note=note, sparkle=sparkle)

def build(events, dur):
    out = np.zeros(int((dur + 1) * SR)); cache = {}
    for t, name, g in events:
        if name.startswith('tick_up:'):     # 10 ticks à hauteur montante
            i = int(name.split(':')[1]); s = tick(1800 * 2 ** (i / 10)) * 1.2
        else:
            if name not in cache: cache[name] = BANK[name]()
            s = cache[name]
        o = int(t * SR)
        if o >= len(out): continue
        s = s[:len(out) - o]; out[o:o + len(s)] += s * g * .5
    return out[:int(dur * SR)]

def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
