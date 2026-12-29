"""Sound for the release films and the previews: the song, with the city's own sounds quietly underneath.

    python3 tools/film-score.py "Model City.mp3"      -> /tmp/cityfilm/film.wav, news.wav and preview.wav

"Model City" is not in the repository. The cuts in tools/film.py sit on its bars, so another song needs BAR0, BAR and LENGTH there changing.
"""
import os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
SEASIDE = False
SR, SONG = 48000, sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Downloads/Model City.mp3')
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
    def surf(s, d, rough=.3): n = int(d * SR); t = np.arange(n) / SR; x = bp(120, 1500 + 2500 * rough, s.rng.standard_normal(n)); return x * (.45 + .55 * (.5 + .5 * np.sin(t * (.9 + rough) + 1)) ** 2)
    def gulls(s, d):
        x = np.zeros(int(d * SR)); t0 = .6
        while t0 < d - 1.2:
            for j in range(s.rng.integers(2, 5)):
                t = sec(.24); f = 1250 + 500 * np.sin(np.pi * t / t[-1]); c = np.sin(2 * np.pi * np.cumsum(f) / SR); c = (c + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / t[-1]) ** 1.5 * .8 ** j; i = int((t0 + j * .3) * SR); x[i:i + len(c)] += c[:max(0, len(x) - i)]
            t0 += s.rng.uniform(1.6, 3.2)
        return x
    def chuff(s): t = sec(.22); return bp(280, 3200, s.rng.standard_normal(len(t))) * np.exp(-t * 17)

def load(path): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
def sfx(name): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{film.ROOT}/sfx/{name}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)

def score(plan, path):
    cuts, t = [], 0
    for shot, f0, n in plan: cuts.append((shot, t, t + n / film.FPS)); t += n / film.FPS
    M = Mix(t); song = load(SONG)[:M.n]; song = np.vstack([song, np.zeros((M.n - len(song), 2))]); song *= .15 / np.sqrt(np.mean(song ** 2))
    # ---- the city underneath
    def bed(x, a, b, g, pan=0): n = len(x); e = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.35 * SR)); M.add(x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * e, a - .15, g, pan, .1)
    for shot, a, b in cuts:
        d = b - a + .3
        if shot in ('open', 'dawn', 'mill', 'harvest', 'sheep', 'spring', 'summer', 'station', 'fete', 'birds', 'path', 'square'): bed(M.birds(d), a, b, .010, .3)
        if shot in ('open', 'dawn', 'mill', 'winter', 'snow', 'end', 'finale'): bed(M.wind(d), a, b, .014)
        if shot in ('clock', 'people', 'end', 'school', 'shops', 'clocks', 'pizza', 'fete', 'dusk', 'home', 'inn', 'board', 'snow', 'square', 'sun'): bed(M.crowd(d), a, b, .016 if shot == 'fete' else .009)
        if shot in ('tide', 'boats', 'coast', 'light', 'open', 'sunset', 'isle', 'path', 'flock', 'yacht', 'inn', 'launch', 'rescue', 'mirror', 'aurora', 'folk') and SEASIDE: bed(M.surf(d), a, b, .016 if shot == 'coast' else .010)
        if shot in ('tide', 'boats', 'coast', 'isle', 'sunset', 'path', 'yacht', 'launch', 'mirror', 'folk') and SEASIDE: bed(M.gulls(d), a, b, .008, -.3)
        if shot == 'launch':   # she takes the water a little over halfway through
            x = bp(250, 4200, M.rng.standard_normal(int(2.4 * SR))); k = np.arange(len(x)) / SR; M.add(x * np.minimum(1, k / .1) * np.exp(-k * 1.7), a + d * .62, .16, -.1, .35)
        if shot == 'rescue':
            x = bp(60, 420, M.rng.standard_normal(int(d * SR))); k = np.arange(len(x)) / SR; bed(x * (.35 + .65 * np.clip(np.sin(k * 2 * np.pi * 11), 0, 1) ** 2), a, b, .10, .1)
        if shot == 'balloon':
            x = bp(120, 1400, M.rng.standard_normal(int(1.3 * SR))); k = np.arange(len(x)) / SR; M.add(x * np.minimum(1, k / .12) * np.minimum(1, (1.3 - k) / .3), a + 1.1, .05, -.2, .3)
        if shot == 'storm': bed(M.surf(d, 1), a, b, .035); bed(M.wind(d), a, b, .03, .3)
        if shot == 'rain': x = bp(900, 7000, M.rng.standard_normal(int(d * SR))); bed(x, a, b, .02)
        if shot == 'clearing':   # the rain dies away as the sun comes out
            x = bp(900, 7000, M.rng.standard_normal(int(d * SR))); k = np.arange(len(x)) / len(x); bed(x * np.clip(1.3 - k * 2.6, 0, 1) ** 1.5, a, b, .02); bed(M.birds(d) * np.clip(k[:int(d * SR)] * 3 - 1.4, 0, 1), a, b, .010, .3)
        if shot == 'paper': bed(M.crowd(d), a, b, .009)
        if shot in ('bus', 'cars'): bed(M.engine(d, 52), a, b, .013, .2)
        if shot in ('harvest', 'autumn'): bed(M.engine(d, 41), a, b, .022, -.2)
        if shot == 'fire':
            x = sfx('sfx-siren.mp3')[:int((d - .6) * SR)]; x = x * np.minimum(1, np.arange(len(x))[::-1] / (.9 * SR)); M.add(x, a + .6, .1, .2, .2); bed(M.engine(d, 47), a, b, .02, .1)
        if shot == 'coach':
            for i in range(int(d / .3)): M.add(M.chuff(), a + i * .3, .1 if i % 2 == 0 else .06, .5 - .6 * i * .3 / d, .3)
        if shot == 'train':
            for i in range(int(d / .3)): M.add(M.chuff(), a + i * .3, .22 if i % 2 == 0 else .14, -.4 + .8 * i * .3 / d, .15)
            M.add(sfx('sfx-train.mp3')[:int(d * SR)] * np.linspace(1, .2, min(int(d * SR), len(sfx('sfx-train.mp3')))), a + .3, .12, -.2, .3)
    n = int(2.2 * SR); e = np.exp(-np.arange(n) / SR * 2.9); r = np.random.default_rng(9); L, R = (sosfilt(butter(1, [180, 6500], 'bp', fs=SR, output='sos'), r.standard_normal(n)) * e for _ in 'LR'); L /= np.sqrt((L ** 2).sum()); R /= np.sqrt((R ** 2).sum())
    w = M.wet; rev = np.stack([fftconvolve(w[:, 0], L)[:M.n], fftconvolve(w[:, 1], R)[:M.n]], 1)
    x = M.dry + rev * .8; tt = np.arange(M.n) / SR
    x = song + x * .8; out = .9 if path.endswith('preview.wav') else .25   # the preview stops part way through the song, so it fades
    x *= (np.clip(tt / .02, 0, 1) * np.clip((t - tt) / out, 0, 1))[:, None]
    pk = np.abs(x).max(); x = x * min(1, .93 / pk)
    with wave.open(path, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    print(path, round(t, 2), 's, peak', round(float(np.abs(x).max()), 2), [(s, round(float(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2))), 3)) for s, a, b in cuts], [(s, round(a, 2)) for s, a, b in cuts])

if __name__ == '__main__':
    os.makedirs(film.WORK, exist_ok=True); f, p = film.plans(); score(f, f'{film.WORK}/film.wav'); score(p, f'{film.WORK}/preview.wav'); score(film.news(), f'{film.WORK}/news.wav')
