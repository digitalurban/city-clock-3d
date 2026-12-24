"""Music and sound for the release film and the previews, made from scratch (no samples, royalty-free).

    python3 tools/film-score.py        -> /tmp/cityfilm/film.wav and /tmp/cityfilm/preview.wav

100 beats a minute, so every cut in tools/film.py (all multiples of 0.6 s) falls on a beat. Each shot has its own
orchestration; the carols shot plays Good King Wenceslas (traditional). Sound effects sit underneath.
"""
import os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
SR, BEAT = 48000, 0.6
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
sec = lambda d: np.arange(int(d * SR)) / SR
bp = lambda lo, hi, x: sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos'), x)

class Mix:
    def __init__(s, dur): s.n = int(dur * SR); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2)); s.rng = np.random.default_rng(5)
    def add(s, x, t, g=1.0, pan=0.0, send=0.35):
        i = int(t * SR)
        if i < 0: x, i = x[-i:], 0
        x = x[:max(0, s.n - i)]
        if not len(x): return
        st = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414 * g
        s.dry[i:i + len(x)] += st; s.wet[i:i + len(x)] += st * send
    # instruments
    def pluck(s, m, d=1.1): t = sec(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 2.4 * k)) for k, a in ((1, 1), (2, .55), (3, .3), (4, .16), (5, .08))) * np.minimum(1, t / .003)
    def glock(s, m, d=2.2): t = sec(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + .14 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 11)) * np.minimum(1, t / .002)
    def reed(s, m, d):   # a soft clarinet: odd harmonics, a breath of vibrato
        t = sec(d + .12); f = hz(m); ph = 2 * np.pi * f * t + .06 * np.minimum(1, t / .4) * np.sin(2 * np.pi * 5.1 * t) * 3
        return sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .08), (3, .34), (5, .13), (7, .05))) * np.clip(t / .05, 0, 1) * np.clip((d + .12 - t) / .12, 0, 1) * .75
    def horn(s, m, d): t = sec(d + .1); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 for k in range(1, 8)) * np.clip(t / .035, 0, 1) * np.clip((d + .1 - t) / .1, 0, 1) * (.6 + .4 * np.exp(-t * 6)) * .6
    def strings(s, m, d):
        t = sec(d + .9); x = np.zeros(len(t))
        for det in (-.07, 0, .06):
            f = hz(m + det); ph = s.rng.uniform(0, 6)
            for k in range(1, 9): x += np.sin(2 * np.pi * f * k * t + ph * k + .05 * k * np.sin(2 * np.pi * 5 * t + ph)) / k ** 1.5
        return x * np.clip(t / .7, 0, 1) * np.clip((d + .9 - t) / .9, 0, 1) / 3
    def bass(s, m, d=.55): t = sec(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)) * np.minimum(1, t / .006) * np.exp(-t * 3.2) * np.clip((d - t) / .06, 0, 1)
    def tick(s, hi): t = sec(.05); return np.sin(2 * np.pi * (2350 if hi else 1750) * t) * np.exp(-t * 130)
    def shaker(s): t = sec(.07); return sosfilt(butter(2, 6500, 'hp', fs=SR, output='sos'), s.rng.standard_normal(len(t))) * np.sin(np.pi * t / .07) ** 2
    def drum(s): t = sec(.4); return np.sin(2 * np.pi * np.cumsum(58 + 60 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)
    def bell(s, m, d=5): t = sec(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * q) for p, a, q in ((.5, .5, .7), (1, 1, 1.1), (1.19, .5, 1.6), (1.5, .3, 2), (2, .45, 2.4), (2.51, .2, 3.2), (3.01, .12, 4))) * np.minimum(1, t / .002)
    # city sound
    def birds(s, d):
        x = np.zeros(int(d * SR)); t0 = .2
        while t0 < d - .8:
            f0 = s.rng.uniform(2700, 4600)
            for j in range(s.rng.integers(2, 6)):
                t = sec(s.rng.uniform(.05, .11)); c = np.sin(2 * np.pi * f0 * (1 + s.rng.uniform(-.2, .25) * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) ** 2; i = int((t0 + j * .13) * SR); x[i:i + len(c)] += c[:max(0, len(x) - i)]
            t0 += s.rng.uniform(.5, 1.7)
        return x
    def crowd(s, d): n = int(d * SR); x = bp(260, 2400, s.rng.standard_normal(n)); m = np.abs(bp(1.5, 5, s.rng.standard_normal(n))); return x * (.6 + .8 * m / (m.max() + 1e-9))
    def wind(s, d): n = int(d * SR); x = bp(90, 650, s.rng.standard_normal(n)); return x * (.7 + .3 * np.sin(np.arange(n) / SR * 1.3))
    def engine(s, d, f=38): t = sec(d); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(4 * np.pi * f * t + 1)) * (.75 + .25 * np.sin(2 * np.pi * f / 2 * t)) + .35 * bp(80, 400, s.rng.standard_normal(len(t)))
    def chuff(s): t = sec(.22); return bp(280, 3200, s.rng.standard_normal(len(t))) * np.exp(-t * 17)

def sfx(name): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{film.ROOT}/sfx/{name}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)

# D major. One chord a bar (4 beats); the tune is one note list per bar: (beat, note, length)
D, G, A, Bm, Em, Fm = [38, 62, 66, 69], [43, 62, 67, 71], [45, 61, 64, 69], [47, 62, 66, 71], [40, 64, 67, 71], [42, 61, 66, 69]
CH = [D, Bm, G, A, D, Fm, G, A, Bm, G, Em, A]
TUNE = [[(0, 78, 1), (1, 81, .5), (1.5, 78, .5), (2, 74, 1.5), (3.5, 76, .5)], [(0, 78, 1), (1, 76, .5), (1.5, 74, .5), (2, 71, 2)], [(0, 74, 1), (1, 79, .5), (1.5, 78, .5), (2, 74, 1), (3, 71, 1)], [(0, 73, 1.5), (1.5, 74, .5), (2, 76, 2)],
        [(0, 78, 1), (1, 81, .5), (1.5, 83, .5), (2, 86, 1.5), (3.5, 85, .5)], [(0, 81, 1), (1, 78, .5), (1.5, 76, .5), (2, 73, 2)], [(0, 74, .5), (.5, 76, .5), (1, 79, 1), (2, 83, 1), (3, 79, 1)], [(0, 81, 1), (1, 79, .5), (1.5, 76, .5), (2, 73, 2)],
        [(0, 74, 1), (1, 78, .5), (1.5, 81, .5), (2, 83, 2)], [(0, 79, 1), (1, 83, .5), (1.5, 81, .5), (2, 79, 1), (3, 74, 1)], [(0, 76, 1), (1, 79, 1), (2, 78, 1), (3, 76, 1)], [(0, 73, 1), (1, 76, 1), (2, 81, 2)]]
LAYERS = {  # what plays in each shot
 'open': 'pad harp', 'clock': 'pad tick glock bass', 'shops': 'pad pizz bass reed shaker', 'mill': 'pad pizz bass reed shaker', 'harvest': 'pad pizz bass reed glock drum shaker',
 'winter': 'pad harp glock', 'spring': 'pad harp glock bass', 'summer': 'pad pizz glock bass drum', 'autumn': 'pad pizz reed bass drum shaker', 'fire': 'pad drive bass drum shaker', 'hose': 'pad drive bass drum shaker reed',
 'train': 'pad drive bass drum reed shaker', 'fete': 'oompah brass drum glock', 'snow': 'pad harp glock', 'carols': 'carol', 'end': 'pad harp bass'}
KING = [(74, 1)] * 3 + [(76, 1), (74, 1), (74, 1), (69, 2), (71, 1), (69, 1), (71, 1), (73, 1), (74, 2), (74, 2)]

def score(plan, path):
    cuts, t = [], 0
    for shot, f0, n in plan: cuts.append((shot, t, t + n / film.FPS)); t += n / film.FPS
    M = Mix(t); last = cuts[-1]; at = lambda x: next((c for c in cuts if c[1] <= x + 1e-6 < c[2]), last)
    music_end = next((c[1] for c in cuts if c[0] == 'carols'), last[1])
    for bar in range(int(np.ceil(music_end / (4 * BEAT)))):
        t0 = bar * 4 * BEAT; c = CH[bar % len(CH)]
        d = min(4 * BEAT, music_end - t0)
        if 'pad' in LAYERS[at(t0)[0]] or 'pad' in LAYERS[at(t0 + 2 * BEAT)[0]]:
            for k, m in enumerate(c[1:]): M.add(M.strings(m, d), t0, .042, (-.5, 0, .5)[k], .6)
            M.add(M.strings(c[0] + 12, d), t0, .04, 0, .4)
        for h in range(8):
            x = t0 + h * BEAT / 2
            if x >= music_end - 1e-6: break
            L = LAYERS[at(x)[0]].split(); up = c[1:]
            if 'harp' in L:
                for q in (0, .5): M.add(M.pluck((up + [up[0] + 12, up[1] + 12, up[2] + 12])[(h * 2 + int(q * 2)) % 6] + 12, 1.4), x + q * BEAT / 2, .085, -.4 + .13 * h, .6)
            if 'pizz' in L: M.add(M.pluck(up[(0, 2, 1, 2)[h % 4]] + (12 if h % 4 == 2 else 0), .7), x, .13, .35, .3)
            if 'drive' in L: M.add(M.pluck(up[(0, 1, 2, 1)[h % 4]], .4), x, .15, -.3, .2); M.add(M.pluck(up[(2, 0, 2, 0)[h % 4]] + 12, .3), x + BEAT / 4, .08, .3, .2)
            if 'tick' in L: M.add(M.tick(h % 2 == 0), x, .12, .2, .15)
            if 'shaker' in L: M.add(M.shaker(), x, .035 if h % 2 else .018, .4, .1)
            if 'drum' in L and h % 4 == 0: M.add(M.drum(), x, .26, 0, .08)
            if 'bass' in L and h % 2 == 0: M.add(M.bass((c[0] if h % 4 == 0 else (c[0] + 7 if c[0] < 45 else c[0] - 5))), x, .19, 0, .08)
            if 'oompah' in L:
                if h % 2 == 0: M.add(M.horn(c[0] + (0 if h % 4 == 0 else 7), .26), x, .15, -.2, .25)
                else: [M.add(M.horn(m, .14), x, .07, .25, .25) for m in up]
        for b, m, d in TUNE[bar % len(TUNE)]:
            x = t0 + b * BEAT
            if x >= music_end - .1: continue
            L = LAYERS[at(x)[0]].split()
            if 'reed' in L: M.add(M.reed(m - 12 + (12 if m < 76 else 0), d * BEAT * .92), x, .062, -.15, .5)
            if 'glock' in L: M.add(M.glock(m + 12), x, .05, .25, .7)
            if 'brass' in L: M.add(M.horn(m - 12, d * BEAT * .85), x, .12, .05, .35)
    for shot, a, b in cuts:
        d = b - a; q = d / 16 if d > 5 else BEAT
        if shot == 'carols':   # Good King Wenceslas, one line, with quiet voices beneath
            x = a
            for m, n in KING:
                if x > b - .05: break
                M.add(M.glock(m + 12, 2), x, .085, .1, .8); M.add(M.reed(m, n * q * .95), x, .05, -.2, .8); M.add(M.reed(m - 12, n * q * .95), x, .045, .2, .8)
                M.add(M.strings(m - (3 if m in (74, 69) else 4), n * q * .8), x, .02, 0, .8); x += n * q
            for k, m in enumerate((50, 57)): M.add(M.strings(m, d), a, .035, (-.4, .4)[k], .7)
        if shot == 'end':
            for y, c in ((a, G), (a + min(2.4, d * .3), A), (a + min(4.8, d * .5), D)):
                nx = a + d + .5 if c is D else y + 2.4
                for k, m in enumerate(c[1:]): M.add(M.strings(m, min(nx, a + d) - y), y, .05, (-.5, 0, .5)[k], .7)
                M.add(M.bass(c[0], 2.2), y, .3, 0, .1)
                for h in range(8 if d > 5 else 4): M.add(M.pluck((c[1:] + [c[1] + 12])[h % 4] + 12, 1.6), y + h * BEAT / 2, .08 * (1 - h / 12), .3 - .1 * h, .7)
            M.add(M.glock(86, 3), a + min(4.8, d * .5), .09, .1, .9); M.add(M.glock(90, 3), a + min(4.8, d * .5) + BEAT, .06, -.1, .9)
    music = M.dry.copy(); wetm = M.wet.copy(); M.dry[:] = 0; M.wet[:] = 0
    # ---- the city underneath
    def bed(x, a, b, g, pan=0): n = len(x); e = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.35 * SR)); M.add(x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * e, a - .15, g, pan, .1)
    for shot, a, b in cuts:
        d = b - a + .3
        if shot in ('open', 'mill', 'harvest', 'spring', 'summer', 'fete'): bed(M.birds(d), a, b, .010, .3)
        if shot in ('open', 'mill', 'winter', 'snow', 'end'): bed(M.wind(d), a, b, .014)
        if shot in ('clock', 'shops', 'fete', 'carols', 'snow'): bed(M.crowd(d), a, b, .016 if shot == 'fete' else .009)
        if shot in ('harvest', 'autumn'): bed(M.engine(d, 41), a, b, .022, -.2)
        if shot == 'clock': [M.add(M.bell(m), a + i * BEAT * 1.0 + BEAT * 4, .035, -.4, .8) for i, m in enumerate((76, 72, 74, 67)) if d > 5.5]
        if shot == 'fire':
            for i in range(6): M.add(M.bell(88, .5), a + i * .15, .05, .2, .3)
            x = sfx('sfx-siren.mp3')[:int((d - .6) * SR)]; x = x * np.minimum(1, np.arange(len(x))[::-1] / (.9 * SR)); M.add(x, a + .6, .1, .2, .2); bed(M.engine(d, 47), a, b, .02, .1)
        if shot == 'hose': bed(bp(900, 6000, M.rng.standard_normal(int(d * SR))), a, b, .016, -.1); bed(M.engine(d, 33), a, b, .018)
        if shot == 'train':
            for i in range(int(d / .3)): M.add(M.chuff(), a + i * .3, .22 if i % 2 == 0 else .14, -.4 + .8 * i * .3 / d, .15)
            M.add(sfx('sfx-train.mp3')[:int(d * SR)] * np.linspace(1, .2, min(int(d * SR), len(sfx('sfx-train.mp3')))), a + .3, .12, -.2, .3)
        if shot == 'carols': [M.add(M.glock(98 + (i % 3), .3), a + i * .3, .008, .5, .3) for i in range(int(d / .3))]
    n = int(2.2 * SR); e = np.exp(-np.arange(n) / SR * 2.9); r = np.random.default_rng(9); L, R = (sosfilt(butter(1, [180, 6500], 'bp', fs=SR, output='sos'), r.standard_normal(n)) * e for _ in 'LR'); L /= np.sqrt((L ** 2).sum()); R /= np.sqrt((R ** 2).sum())
    w = wetm + M.wet; rev = np.stack([fftconvolve(w[:, 0], L)[:M.n], fftconvolve(w[:, 1], R)[:M.n]], 1)
    x = music + M.dry + rev * .8; tt = np.arange(M.n) / SR
    x *= (np.clip(tt / .4, 0, 1) * np.clip((t - tt) / 1.6, 0, 1))[:, None]
    x *= .11 / np.sqrt(np.mean(x ** 2)); x = np.tanh(x * 1.15) / np.tanh(1.15) * .92
    with wave.open(path, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    print(path, round(t, 2), 's, peak', round(float(np.abs(x).max()), 2), [(s, round(float(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2))), 3)) for s, a, b in cuts], [(s, round(a, 2)) for s, a, b in cuts])

if __name__ == '__main__':
    os.makedirs(film.WORK, exist_ok=True); f, p = film.plans(); score(f, f'{film.WORK}/film.wav'); score(p, f'{film.WORK}/preview.wav')
