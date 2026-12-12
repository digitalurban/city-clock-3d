"""Sound for the showcase film: an ambience bed and sound effects, plus a music track if there is one.

    python3 tools/soundtrack.py [music-file]     -> media/showcase.mp4 (video + sound)

Reads media/showcase-video.mp4 and the cue logs that tools/record.mjs writes (media/showcase-sfx.json for
the sound cues and media/showcase-shots.json for the shot moods). The ambience is synthesised here (crowd murmur,
birdsong, footsteps, wind, train chuffs, the clock chime) with numpy only; the effects are the app's own
sounds in sfx/. Music is optional: pass a file, or drop one in media/ named music.* (mp3, wav, m4a, aac, flac).
"""
import json, os, subprocess, sys, glob, wave
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MEDIA, SFX = os.path.join(ROOT, 'media'), os.path.join(ROOT, 'sfx')
SR = 44100
rng = np.random.default_rng(11)

def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True, check=True).stdout
    return float(out.strip())

def band(x, lo, hi):
    """Band-pass a signal with a soft FFT mask."""
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * m, len(x))

def env(n, a, r):
    e = np.ones(n); a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e

video = os.path.join(MEDIA, 'showcase-video.mp4')
DUR = duration(video); N = int(DUR * SR)
out = np.zeros((N, 2))
def add(sig, t0, gain=1.0, pan=0.0):
    if sig.ndim == 1: sig = np.stack([sig * np.cos((pan + 1) * np.pi / 4), sig * np.sin((pan + 1) * np.pi / 4)], 1) * 1.4142
    i = int(t0 * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig, i = sig[-i:], 0
    sig = sig[: N - i]; out[i:i + len(sig)] += sig * gain

shots = json.load(open(os.path.join(MEDIA, 'showcase-shots.json'))) if os.path.exists(os.path.join(MEDIA, 'showcase-shots.json')) else []
cues = json.load(open(os.path.join(MEDIA, 'showcase-sfx.json'))) if os.path.exists(os.path.join(MEDIA, 'showcase-sfx.json')) else []

# ---- ambience, shot by shot, cross-faded at each cut
def crowd(n, k=1.0):
    x = band(rng.standard_normal(n), 250, 2600)
    mod = band(rng.standard_normal(n), 0.3, 4)   # syllable-rate wobble
    x *= 0.7 + 0.6 * mod / (np.abs(mod).max() + 1e-9)
    return x / (np.abs(x).max() + 1e-9) * 0.16 * k
def birds(n, k=1.0):
    y = np.zeros(n); t = 0.3
    while t < n / SR - 0.5:
        f0 = rng.uniform(2600, 4800); m = rng.integers(2, 6)
        for j in range(m):
            L = int(rng.uniform(0.05, 0.12) * SR); tt = np.arange(L) / SR
            f = f0 * (1 + rng.uniform(-0.25, 0.3) * tt / tt[-1])
            c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) ** 2
            i = int((t + j * 0.13) * SR)
            if i + L < n: y[i:i + L] += c
        t += rng.uniform(0.6, 2.2)
    return y * 0.05 * k
def wind(n, k=1.0):
    x = band(rng.standard_normal(n), 80, 700); g = band(rng.standard_normal(n), 0.05, 0.6)
    x *= 0.6 + 0.8 * np.abs(g) / (np.abs(g).max() + 1e-9)
    return x / (np.abs(x).max() + 1e-9) * 0.2 * k
def rumble(n, k=1.0):
    x = band(rng.standard_normal(n), 30, 220); return x / (np.abs(x).max() + 1e-9) * 0.18 * k
def chuffs(n, rate=3.2):
    y = np.zeros(n); burst = band(rng.standard_normal(int(0.16 * SR)), 300, 3500) * np.exp(-np.linspace(0, 6, int(0.16 * SR)))
    for t in np.arange(0.1, n / SR, 1 / rate): i = int(t * SR); y[i:i + len(burst)] += burst[: max(0, n - i)] * (0.8 + 0.4 * rng.random())
    clack = np.zeros(n)
    for t in np.arange(0.4, n / SR, 0.9):
        for d in (0, 0.11):
            i = int((t + d) * SR); L = int(0.03 * SR)
            if i + L < n: clack[i:i + L] += band(rng.standard_normal(L), 900, 4000) * np.exp(-np.linspace(0, 8, L))
    return (y / (np.abs(y).max() + 1e-9)) * 0.22 + clack * 0.3
def steps(n):
    y = np.zeros(n); L = int(0.09 * SR)
    for t in np.arange(0.2, n / SR, 0.52):
        i = int(t * SR)
        if i + L < n: y[i:i + L] += band(rng.standard_normal(L), 120, 1800) * np.exp(-np.linspace(0, 9, L)) * (0.8 + 0.3 * rng.random())
    return y * 0.6
def quiet(n): return band(rng.standard_normal(n), 60, 400) * 0.02

for s in shots:
    t0, t1, mood = max(0, s['t0'] - 0.3), min(DUR, s['t1'] + 0.3), s['mood']
    n = int((t1 - t0) * SR)
    if n <= 0: continue
    if mood in ('open', 'end'): bed = wind(n, 0.35) + birds(n, 0.5)
    elif mood in ('plaza', 'market'): bed = crowd(n, 1.0 if mood == 'market' else 0.8) + birds(n)
    elif mood == 'party': bed = crowd(n, 1.3)
    elif mood == 'snow': bed = wind(n, 1.0) + crowd(n, 0.25)
    elif mood == 'street': bed = rumble(n, 1.0) + crowd(n, 0.35)
    elif mood == 'train': bed = chuffs(n) + rumble(n, 0.7)
    elif mood == 'walk': bed = crowd(n, 1.1) + steps(n) + birds(n, 0.6)
    elif mood == 'night': bed = crowd(n, 0.35) + quiet(n)
    else: bed = crowd(n, 0.5)
    add(bed * env(n, 0.3, 0.3), t0, 1.0, pan=0)

# ---- the clock chime as the people clock forms (12:00 strikes about 14 s in)
def bell(f, dur=4.0):
    tt = np.arange(int(dur * SR)) / SR; y = np.zeros_like(tt)
    for p, a, d in ((0.5, 0.5, 1.2), (1, 1, 2.2), (1.19, 0.5, 3), (1.5, 0.35, 3.5), (2.0, 0.3, 4), (2.74, 0.15, 6)):
        y += a * np.sin(2 * np.pi * f * p * tt) * np.exp(-tt * d)
    return y * 0.12 * env(len(tt), 0.004, 0.2)
for i, f in enumerate((659.3, 523.3, 587.3, 392.0)): add(bell(f), 14.0 + i * 0.7, 1.0, pan=-0.2)

# ---- soft whoosh into each cut
for s in shots[1:]:
    L = int(0.7 * SR); w = band(rng.standard_normal(L), 300, 5000) * np.sin(np.linspace(0, np.pi, L)) ** 2
    add(w * 0.05, s['t0'] - 0.45)

# ---- the app's own sound effects at their cues
names = {'train': 'sfx-train.mp3', 'siren': 'sfx-siren.mp3', 'icecream': 'sfx-icecream.mp3', 'thunder': 'sfx-thunder.mp3', 'alarm': 'alarm.mp3'}
cache = {}
for c in cues:
    f = os.path.join(SFX, names.get(c['k'], ''))
    if not os.path.exists(f): continue
    if f not in cache: cache[f] = decode(f)
    clip = cache[f]
    end = next((s['t1'] for s in shots if s['t0'] <= c['t'] < s['t1']), DUR)
    if c.get('loop'):   # loop to the end of the shot
        reps = int(np.ceil((end - c['t']) * SR / len(clip))) + 1; clip = np.tile(clip, (reps, 1))
    L = min(len(clip), int((end + 0.3 - c['t']) * SR)); clip = clip[:L] * env(L, 0.05, min(0.6, L / SR / 3))[:, None]
    add(clip, c['t'], c['v'])

# ---- music
music = sys.argv[1] if len(sys.argv) > 1 else next(iter(sorted(glob.glob(os.path.join(MEDIA, 'music.*')))), None)
mix = out * 0.9
if music and os.path.exists(music):
    m = decode(music)[:N]
    if len(m) < N: m = np.vstack([m, np.zeros((N - len(m), 2))])
    m /= (np.sqrt(np.mean(m ** 2)) + 1e-9); m *= 0.12                  # about -18 dBFS RMS
    m *= env(N, 0.8, 3.0)[:, None]
    # dip the music a little under the loud effects so they read
    loud = np.convolve(np.abs(out).max(1), np.ones(SR // 10) / (SR // 10), 'same')
    duck = 1 - 0.35 * np.clip(loud / 0.25, 0, 1)
    mix = m * duck[:, None] + out * 0.75
    print('music:', os.path.basename(music))
else:
    print('no music file: ambience and effects only (drop one in media/music.mp3 and run again)')
mix *= env(N, 0.5, 1.5)[:, None]
peak = np.abs(mix).max(); mix *= min(1.0, 0.89 / (peak + 1e-9))
wav = os.path.join(MEDIA, 'showcase-sound.wav')
with wave.open(wav, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', os.path.join(MEDIA, 'showcase.mp4')], check=True)
print('wrote media/showcase.mp4')
