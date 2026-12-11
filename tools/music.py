"""Original score for the 80-second City Clock 3D showcase, synthesised from scratch (no samples, royalty-free).

    python3 tools/music.py            -> media/showcase-music.wav

Warm pads and a bell-like piano arpeggio in D major, joined by bass and soft percussion as the film builds.
The cathedral bell strikes five as the people clock turns to 17:00, and the piece resolves on the end card.
"""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
import wave, os

SR = 44100
DUR = 80.0
N = int(SR * DUR)
BPM = 100
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gain * l * 1.4142
    R[i:i + len(sig)] += sig * gain * r * 1.4142

def env_adsr(n, a, d, s, r):
    t = np.arange(n) / SR; total = n / SR
    e = np.where(t < a, t / a, np.where(t < a + d, 1 - (1 - s) * (t - a) / d, s))
    return e * np.clip((total - t) / r, 0, 1)

def pad(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for det in (-0.12, 0.0, 0.11):
        f = hz(m) * 2 ** (det / 12)
        for h in range(1, 7):
            out += np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6)) / h ** 1.6
    out *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t)
    return out * env_adsr(n, 1.6, 0.5, 0.85, 1.8) / 3

def keys(m, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    out = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.6 + h * 1.4)) for h, a in ((1, 1), (2, 0.45), (3, 0.22), (4, 0.12), (6, 0.05)))
    return out * np.minimum(1, t / 0.004)

def bass(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    out = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    return out * env_adsr(n, 0.01, 0.3, 0.6, 0.15)

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 52 + 70 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

HP = butter(4, 7000, 'hp', fs=SR, output='sos')
def hat(open_=False):
    n = int((0.22 if open_ else 0.06) * SR); t = np.arange(n) / SR
    return sosfilt(HP, rng.standard_normal(n)) * np.exp(-t * (14 if open_ else 60))

def bell(m, dur=6.5):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    partials = ((0.5, 0.5, 0.6), (1.0, 1.0, 0.9), (1.19, 0.5, 1.3), (1.5, 0.35, 1.6), (2.0, 0.45, 1.9), (2.51, 0.25, 2.6), (3.01, 0.15, 3.2), (4.07, 0.1, 4.2))
    out = sum(a * np.sin(2 * np.pi * f * p * t + p) * np.exp(-t * d) for p, a, d in partials)
    return out * np.minimum(1, t / 0.002)

def swell(t0, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = sosfilt(butter(2, [300, 4000], 'bp', fs=SR, output='sos'), rng.standard_normal(n))
    return noise * (t / dur) ** 2.5 * (t < dur)

# D major: D - A - Bm - G, then a lift through Em - G - A for the finale
D, A, Bm, G, Em = [50, 57, 62, 66], [45, 52, 57, 61, 64], [47, 54, 59, 62, 66], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59]
prog = [D, A, Bm, G]
chords = []
t = 0.0
while t < 72:
    for c in prog:
        if t >= 72: break
        chords.append((t, c)); t += 2 * BAR
chords.append((72.0, Em)); chords.append((74.4, G)); chords.append((75.6, A)); chords.append((76.8, D))

for i, (t0, c) in enumerate(chords):
    dur = (chords[i + 1][0] - t0 if i + 1 < len(chords) else DUR - t0) + 1.6
    for k, m in enumerate(c):
        add(pad(m + 12, dur), t0, 0.055, pan=(-0.5 + k / max(1, len(c) - 1)))

# arpeggiated keys from the old-town shot onwards
for i, (t0, c) in enumerate(chords):
    t1 = chords[i + 1][0] if i + 1 < len(chords) else 79.0
    if t1 <= 9: continue
    notes = sorted(set([m + 24 for m in c[1:]] + [c[1] + 36]))
    step, s, k = BEAT / 2, max(t0, 9.0), 0
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    while s < t1 - 0.05 and s < 78.5:
        m = notes[pattern[k % len(pattern)] % len(notes)]
        vel = 0.75 + 0.25 * ((k % 4) == 0)
        add(keys(m), s, 0.11 * vel * (0.6 if s < 18 else 1.0), pan=0.35 * np.sin(k * 0.9))
        s += step; k += 1

# bass from the people-clock shot
for i, (t0, c) in enumerate(chords):
    t1 = chords[i + 1][0] if i + 1 < len(chords) else 80
    s = max(t0, 18.0)
    while s < t1 - 0.05 and s < 78:
        add(bass(c[0] - 12 if c[0] > 45 else c[0], BEAT * 1.8), s, 0.22)
        s += BEAT * 2

# soft groove through the middle of the film
s = 33.0
while s < 72.0:
    b = round((s - 33.0) / BEAT)
    if b % 4 in (0, 2): add(kick(), s, 0.32)
    add(hat(), s + BEAT / 2, 0.045, pan=0.3)
    if b % 8 == 7: add(hat(True), s + BEAT / 2, 0.04, pan=-0.3)
    s += BEAT

# the cathedral bell strikes five as the clock turns 17:00 (film time ~14 s)
for k in range(5):
    add(bell(62 - 12), 14.0 + k * 1.55, 0.2, pan=-0.15)
# risers into the cuts, and a last bell on the end card
for cut in (9, 18, 33, 43, 54, 63, 72):
    add(swell(cut - 1.6, 1.6), cut - 1.6, 0.05)
add(bell(62), 76.8, 0.14, pan=0.1)

# room: a soft stereo reverb from a decaying-noise impulse response
ir_n = int(2.4 * SR); ti = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-ti * 2.6); irR = rng.standard_normal(ir_n) * np.exp(-ti * 2.6)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wetL, wetR = fftconvolve(L, irL)[:N], fftconvolve(R, irR)[:N]
outL, outR = L + 0.32 * wetL, R + 0.32 * wetR

# master: gentle fade in/out, soft limiting, normalise to -1 dBFS
tt = np.arange(N) / SR
fade = np.clip(tt / 1.2, 0, 1) * np.clip((DUR - tt) / 2.5, 0, 1)
mix = np.stack([outL, outR], 1) * fade[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.3)
mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)

os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'media'), exist_ok=True)
path = os.path.join(os.path.dirname(__file__), '..', 'media', 'showcase-music.wav')
with wave.open(path, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', os.path.normpath(path))
