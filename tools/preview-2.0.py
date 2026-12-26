"""The Version 2 App Store previews, cut from the frames of tools/day-film.py (13 bars, 29.7 s; the store allows 30).

    python3 tools/preview-2.0.py sound SONG.mp3 | check | cut [iphone ipad mac]
"""
import html, importlib.util, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def mod(name, f): sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
argv = sys.argv; sys.argv = argv[:1]; day = mod('day', 'day-film.py'); import film; from stage import Stage; sys.argv = argv
FPS, WORK, r = film.FPS, film.WORK, film.ramp
# shot, where to start in it (0 to 1), bars
CUTS = [('open', .35, 1), ('clock', .75, 2), ('tide', .5, 2), ('mill', .3, 1.5), ('sun', .5, .5), ('rain', .5, .5), ('fog', .5, .5), ('snow', .5, .5), ('storm', .6, 1), ('pizza', .5, 1), ('dusk', .8, 1), ('end', 1, 1.5)]
T = film.timeline([(a, c) for a, _, c in CUTS]); PLAN = [(a, round(b * (day.N[a] - T[a][1])), T[a][1]) for a, b, _ in CUTS]; TOTAL = sum(p[2] for p in PLAN)
# size, scale of the captions' cards, scale of the top bar
SIZES = {'iphone': (1920, 886, .82, .98), 'ipad': (1600, 1200, .9, .98), 'mac': (1920, 1080, 1, 1)}

def cut(name, path, only=None):
    W, H, kc, kb = SIZES[name]; st = Stage(); keep = day.Readouts().keep; memo = {}; Q, QUICK = film.FADE, day.QUICK
    caps = {s[0]: film.overlay(st, W, H, f'<div class=s></div><div class=c><p class=k>{s[7]}</p><h2>{html.escape(s[8])}</h2><p>{html.escape(s[9])}</p></div>') for s in day.S if s[8] and s[0] in T}
    title, end = (film.overlay(st, W, H, f'<div class=m><h1>City Clock <b>3D</b></h1><p>{t}</p></div>') for t in ('The time, the tide and the weather, in one living city', 'A living city that tells the time')); st.close()
    def readout(shot, f, card):
        L = keep[shot] if not card or shot in day.LAPSE else keep[shot][:1]; g = max([x for x in L if x <= f], default=L[0]); p = f'{WORK}/desk/{shot}{"-card" if card else ""}-{g:04d}.png'
        if memo.get(card, ('',))[0] != p: memo[card] = (p, day.shade(p, ((1.62 if shot == 'tide' else 1.55) * kc) if card else 1.5 * kb))
        return memo[card][1]
    def raw(shot, f): im = cv2.imread(f'{WORK}/{shot}/{max(0, min(day.N[shot] - 1, f)):04d}.jpg'); y, x = (film.H - H) // 2, (film.W - W) // 2; return im[y:y + H, x:x + W].copy()
    enc = None if only else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{WORK}/preview-2.0.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-preset', 'medium', '-crf', '17', '-maxrate', '11M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    F = 0
    for i, (shot, f0, n) in enumerate(PLAN):
        prv, nxt = PLAN[i - 1] if i else None, PLAN[i + 1] if i + 1 < len(PLAN) else None; q0, q1 = (shot in QUICK and o and o[0] in QUICK for o in (prv, nxt))
        for j in range(n):
            if only and F not in only: F += 1; continue
            im = raw(shot, f0 + j); d = n - j
            if nxt and d <= Q: im = cv2.addWeighted(im, .5 + d / (2 * Q), raw(nxt[0], nxt[1] - d), .5 - d / (2 * Q), 0)
            if prv and j < Q: im = cv2.addWeighted(im, .5 + j / (2 * Q), raw(prv[0], prv[1] + prv[2] + j), .5 - j / (2 * Q), 0)
            if shot in caps: im = film.lay(im, caps[shot], (1 if q0 else r((j - 6) / 11)) * (1 if q1 else r((d - 4) / 10)))
            if shot in ('tide', 'mill'): p = readout(shot, f0 + j, True); e = r((j - 6) / 18); day.stick(im, p, W - (p[1].shape[1] - 80) - round(80 * kc), (H - (p[1].shape[0] - 80)) // 2 + round(40 * (1 - e)), e * r((d - 4) / 10))
            if shot == 'open': im = film.lay(im, title, r((j - 4) / 14) * r((d - 8) / 14))
            elif shot == 'end': im = film.lay(im, end, r((j - 8) / 24))
            else: day.stick(im, readout(shot, f0 + j, False), round(64 * kc), round(54 * kc), (r((j - 4) / 12) if prv[0] == 'open' else 1) * (r((d - 6) / 12) if nxt[0] == 'end' else 1))
            if F > TOTAL - 16: im = cv2.convertScaleAbs(im, alpha=max(0, (TOTAL - 1 - F) / 15))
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
        sys.argv = ['', rest[0]]; m = mod('score', 'film-score.py'); m.SEASIDE = True
        m.score([({'sun': 'clock', 'fog': 'winter'}.get(a, a), b, c) for a, b, c in PLAN], f'{WORK}/preview.wav'); os.replace(f'{WORK}/preview.wav', f'{WORK}/preview-2.0.wav')
    elif what == 'check':
        os.makedirs(f'{WORK}/pcheck', exist_ok=True); a = np.cumsum([0] + [p[2] for p in PLAN])
        for n in rest or SIZES: cut(n, f'{WORK}/pcheck/{n}', {int(x + p[2] * .6) for x, p in zip(a, PLAN)})
    else:
        os.makedirs(f'{WORK}/previews', exist_ok=True)
        for n in rest or SIZES: cut(n, f'{WORK}/previews/city-clock-preview-2.0-{n}.mp4')
