"""The App Store previews for 2.0, cut from the frames of tools/film-2.0-weather.py: 13.5 bars, 28.9 seconds (the store allows 15 to 30).

    WORK=/tmp/film91 python3 tools/preview-2.0-weather.py sound SONG.mp3 | check | cut [iphone ipad mac]
"""
import html, importlib.util, os, subprocess, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def mod(name, f): sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
argv = sys.argv; sys.argv = argv[:1]; W2 = mod('weather', 'film-2.0-weather.py'); import film; from stage import Stage; sys.argv = argv
N = dict((p[0], p[2]) for p in W2.PLAN); FPS, WORK, r, Q = film.FPS, film.WORK, film.ramp, film.FADE
# shot, where to start in it (0 to 1), bars
CUTS = [('open', .6, 1), ('clock', .9, 2), ('station', .55, 1.5), ('rain', .5, 1), ('snow', .5, 1), ('tide', .4, 1.25), ('storm', .5, .75), ('folk', .12, 1), ('sunset', .75, 1), ('stars', .8, 1), ('end', .9, 2)]
T = film.timeline([(a, c) for a, _, c in CUTS]); PLAN = [(a, round(b * max(0, N[a] - T[a][1])), T[a][1]) for a, b, _ in CUTS]; TOTAL = sum(p[2] for p in PLAN)
SIZES = {'iphone': (1920, 886, .82), 'ipad': (1600, 1200, .9), 'mac': (1920, 1080, 1)}   # size, scale of the weather card
PAIR = {('rain', 'snow')}   # these share one caption

def cut(name, path, only=None):
    W, H, kc = SIZES[name]; st = Stage(); lay = W2._overlay
    caps = {s[0]: lay(st, W, H, f'<div class=s></div><div class=c><p class=k>{s[7]}</p><h2>{html.escape(s[8])}</h2><p>{html.escape(s[9])}</p></div>') for s in W2.S if s[8] and s[0] in T}
    title, end = (lay(st, W, H, f'<div class=m><h1>City Clock <b>3D</b></h1><p>{t}</p></div>') for t in ('A living city, driven by real world data', 'Version 2 for iPhone, iPad and Mac')); st.close()
    a = cv2.imread(f'{WORK}/station-card.png', cv2.IMREAD_UNCHANGED)[:1420]; k = min(.95, 860 / a.shape[0]) * kc * (.92 if name == 'iphone' else 1); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    def raw(shot, f):
        im = cv2.imread(f'{WORK}/{shot}/{max(0, min(N[shot] - 1, f)):04d}.jpg')
        if H > 1080: z = H / 1080; im = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4)
        y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; return im[y:y + H, x:x + W].copy()
    enc = None if only else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{WORK}/preview-2.0.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-preset', 'slow', '-crf', '17', '-maxrate', '11M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2', '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    F = 0
    for i, (shot, f0, n) in enumerate(PLAN):
        prv, nxt = PLAN[i - 1] if i else None, PLAN[i + 1] if i + 1 < len(PLAN) else None
        for j in range(n):
            if only and F not in only: F += 1; continue
            im = raw(shot, f0 + j); d = n - j
            if nxt and d <= Q: im = cv2.addWeighted(im, .5 + d / (2 * Q), raw(nxt[0], nxt[1] - d), .5 - d / (2 * Q), 0)
            if prv and j < Q: im = cv2.addWeighted(im, .5 + j / (2 * Q), raw(prv[0], prv[1] + prv[2] + j), .5 - j / (2 * Q), 0)
            if shot == 'station':
                o = r((j - 6) / 18) * r((d - 4) / 10); h, w = a.shape[:2]; y, x = (H - h) // 2 + round(40 * (1 - r((j - 6) / 18))), W - w - round(60 * kc); y1 = min(H, y + h)
                if o > 0: im[y:y1, x:x + w] = film.lay(im[y:y1, x:x + w], (a[:y1 - y, :, :3], a[:y1 - y, :, 3]), o)
            if shot in caps: im = film.lay(im, caps[shot], (1 if prv and (prv[0], shot) in PAIR else r((j - 5) / 10)) * (1 if nxt and (shot, nxt[0]) in PAIR else r((d - 4) / 10)))
            if shot == 'open': im = film.lay(im, title, r((j - 4) / 14) * r((d - 6) / 12))
            elif shot == 'end': im = film.lay(im, end, r((j - 40) / 24))
            if F > TOTAL - 14: im = cv2.convertScaleAbs(im, alpha=max(0, (TOTAL - 1 - F) / 13))
            if only: cv2.imwrite(f'{path}-{F:04d}.jpg', im)
            else: enc.stdin.write(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).tobytes())
            F += 1
    if enc:
        enc.stdin.close()
        if enc.wait(): raise SystemExit('ffmpeg failed')
        print(path, round(TOTAL / FPS, 2), 's', round(os.path.getsize(path) / 1e6, 1), 'MB', flush=True)

if __name__ == '__main__':
    what, rest = argv[1], argv[2:]
    if what == 'sound':
        sys.argv = ['', rest[0]]; m = mod('score', 'film-score.py'); m.SEASIDE = True; m.score(PLAN, f'{WORK}/preview-2.0.wav')
    elif what == 'check':
        os.makedirs(f'{WORK}/pcheck', exist_ok=True); mid, f = set(), 0
        for p in PLAN: mid.add(f + int(p[2] * .6)); f += p[2]
        for n in rest or SIZES: cut(n, f'{WORK}/pcheck/{n}', mid)
    else:
        for n in rest or SIZES: cut(n, os.path.join(HERE, '..', 'app/preview', f'city-clock-preview-2.0-{n}.mp4'))
