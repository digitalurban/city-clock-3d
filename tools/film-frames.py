"""Lays out the frames of a clip made by film-page.py for film-2.0-weather.py cut.   python3 tools/film-frames.py CLIP.h264 [shot,shot]"""
import importlib.util, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); q = importlib.util.spec_from_file_location('fw', os.path.join(HERE, 'film-2.0-weather.py')); fw = importlib.util.module_from_spec(q); q.loader.exec_module(fw)
import cv2, film
want = sys.argv[2].split(',') if len(sys.argv) > 2 else None; plan = [(s[0], film.n_frames(s)) for s in film.SHOTS if not want or s[0] in want]
v = cv2.VideoCapture(sys.argv[1])
for shot, n in plan:
    d = f'{film.WORK}/{shot}'; os.makedirs(d, exist_ok=True)
    for f in range(n):
        ok, im = v.read(); assert ok, (shot, f); cv2.imwrite(f'{d}/{f:04d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 97])
print(plan)
