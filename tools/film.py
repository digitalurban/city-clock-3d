"""The release film for 1.0.1, and the App Store previews cut from the same frames.

    python3 tools/film.py stills        three stills from every shot, on one sheet: /tmp/cityfilm/stills.jpg
    python3 tools/film.py render        every frame (1920 x 1200, clean); picks up where it left off
    python3 tools/film-score.py         the music and sound: /tmp/cityfilm/film.wav and preview.wav
    python3 tools/film.py cut           media/release-1.0.1.mp4 and app/preview/city-clock-preview-{iphone,ipad,mac}.mp4

Each shot opens the city at its own date and hour. The 1920 x 1200 frames are cropped for each format, and the
captions are laid over afterwards, so one render serves all four films.
"""
import base64, html, json, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Stage, ROOT

FPS, W, H, WORK, FADE = 30, 1920, 1200, os.environ.get('WORK', '/tmp/cityfilm'), 9
EVENT = "window.E=cityClock.EVENTS.%s;__step(60,false);"
SEASON = "look(mix(150,142,u),mix(205,203,u),mix(92,84,u),.34,1.2,2)"
# id, seconds, date, weather, playback speed, set-up, camera (u runs 0..1, e is u eased), caption, line under it
SHOTS = [
 ('open',    4.8, '2027,5,12,7,20,0',   'clear', 1, "__step(400,false);", "look(125,mix(20,62,e),mix(330,205,e),mix(.62,.3,e),mix(1.36,1.12,e),mix(14,2,e))", None, None),
 ('clock',   7.2, '2027,5,12,9,24,38',  'clear', 1.6, "__step(400,false);", "look(126,78,mix(84,70,e),mix(-.42,-.14,e),mix(.8,.92,e))", 'The city tells the time', '140 residents walk out and spell every minute'),
 ('shops',   4.8, '2026,11,12,10,40,0', 'clear', 1, "__step(700,false);window.S=cityClock.SHOPS.post;", "look(S.x+S.ox*1.5+mix(-3,1,e),S.z+S.oz*1.5,mix(21,17,e),Math.atan2(S.ox,S.oz)+mix(-.55,-.15,e),mix(1.0,1.1,e),1.5)", 'Shops that open on time', 'A bakery, a post office, a school and more'),
 ('mill',    6.0, '2027,6,20,15,30,0',  'clear', 1, "__step(700,false);", "look(cityClock.MILL.x+3,cityClock.MILL.z+mix(5,8,e),mix(46,62,e),mix(-.75,-.35,e),mix(1.36,1.26,e),mix(8.5,7,e))", 'The windmill turns to the wind', 'It grinds the corn, and lorries take the flour to the bakery'),
 ('harvest', 4.8, '2027,7,17,16,20,0',  'clear', 1.5, "__step(500,false);window.m=cityClock.farmMachines.filter(m=>m.F).sort((a,b)=>/wheat|barley/.test(b.F.crop)-/wheat|barley/.test(a.F.crop))[0];window.q={x:m.x,z:m.z};", "q.x+=(m.x-q.x)*.06;q.z+=(m.z-q.z)*.06;look(q.x+1,q.z-2,mix(27,33,e),mix(.75,.35,e),1.16,1)", 'Farms that follow the year', 'Ploughing, sowing, lambs and harvest'),
 ('winter',  1.8, '2027,0,16,12,0,0',   'snow', 1, "__step(400,false);", "cityFx.snowU.value=.85;u=u*.25;" + SEASON, None, None),
 ('spring',  1.8, '2027,4,15,12,0,0',   'clear', 1, "__step(400,false);", "u=.25+u*.25;" + SEASON, None, None),
 ('summer',  1.8, '2027,7,14,12,0,0',   'clear', 1, "__step(400,false);", "u=.5+u*.25;" + SEASON, None, None),
 ('autumn',  1.8, '2027,9,23,12,0,0',   'clear', 1, "__step(400,false);", "u=.75+u*.25;" + SEASON, None, None),
 ('fire',    3.6, '2027,4,12,11,10,0',  'clear', 1, "cityFire();__step(38,false);window.F=cityClock.SHOPS.fire;", "look(F.x+F.out.x*1.5,F.z+F.out.z*1.5,mix(21,25,e),Math.atan2(F.out.x,F.out.z)+mix(-.75,-.4,e),1.1,1.8)", 'Every street has a story', 'The fire engine turns out to real calls'),
 ('hose',    3.6, '2027,4,12,11,10,0',  'clear', 1, "cityFire();for(let i=0;i<900&&!/Putting|Rescuing/.test(cityClock.engine.status);i++)__step(5,false);__step(50,false);{const n=cityClock.engine,k=n.engine.call;window.P=[(n.x+k.x)/2,(n.z+k.z)/2,Math.atan2(n.x-k.x,n.z-k.z)]}", "look(P[0],P[1],mix(24,20,e),P[2]+mix(.75,.5,e),mix(.8,.88,e),2)", 'Every street has a story', 'The fire engine turns out to real calls'),
 ('train',   4.8, '2027,5,12,17,35,0',  'clear', 1, "__step(600,false);for(let i=0;i<1500;i++){const t=cityClock.trains.find(t=>t.kind!=='goods'&&t.state==='run'&&t.v>4&&t.cars[0].z>150&&t.cars[0].x>40&&t.cars[0].x<190);if(t){window.t=t;break}__step(5,false)}window.t=window.t||cityClock.trains[0];window.D=0;window.x0=t.cars[0].x;__step(3,false);D=Math.sign(t.cars[0].x-x0)||1;", "{const c=t.cars[0];look(c.x-D*mix(3,6,e),c.z-2,mix(20,26,e),mix(.7,.25,e)*D,1.24,1.7)}", 'Steam trains all day long', 'Ride in the cab, or follow anyone you like'),
 ('fete',    4.8, '2027,6,17,14,20,0',  'clear', 1, "__step(700,false);" + EVENT % 'fete', "look(E.x+mix(4,6,e),E.z-1,mix(52,45,e),mix(.5,.15,e),mix(1.05,1.12,e),1.5)", 'Events through the year', 'May Day, the summer fête and the ploughing match'),
 ('snow',    4.8, '2026,11,19,11,59,30', 'heavysnow', 1, "cityFx.snowU.value=.9;cityFx.holdClock(true);__step(900,false);snapClock();", "cityFx.snowU.value=.9;look(125,76,mix(70,86,e),mix(-.42,-.16,e),.9)", 'Your own weather', 'Live conditions, with snow that settles on every roof'),
 ('carols',  6.0, '2026,11,19,17,40,0', 'clear', 1, "__step(700,false);" + EVENT % 'carols', "look(E.x+mix(.5,1.5,e),E.z+mix(0,-1,e),mix(22,30,e),mix(1.25,.85,e),mix(1.2,1.08,e),mix(1.8,1.4,e))", 'Carols around the tree', 'From the 10th to the 24th of December'),
 ('end',     8.4, '2026,11,19,20,24,30', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(mix(126,125,e),mix(77,50,e),mix(76,250,e),mix(-.2,.34,e),mix(.88,1.24,e),mix(0,6,e))", None, None),
]
SEASONS = {'winter': 'Winter', 'spring': 'Spring', 'summer': 'Summer', 'autumn': 'Autumn'}
n_frames = lambda s: round(s[1] * FPS)
# the previews (28.8 s; cuts stay on the beat, 0.6 s): shot, from, seconds
PREVIEW = [('open', .9, 2.4), ('clock', 2.4, 4.8), ('mill', 1.2, 3.6), ('harvest', .9, 2.4), ('winter', .3, 1.2), ('spring', .3, 1.2), ('summer', .3, 1.2), ('autumn', .3, 1.2),
           ('fire', 0, 3.6), ('snow', .6, 2.4), ('carols', .6, 2.4), ('end', 6, 2.4)]
JS = "(([f,n])=>{let u=n>1?f/(n-1):0;const mix=(a,b,t)=>a+(b-a)*t,e=.5-.5*Math.cos(Math.PI*u);%s})"

def frames(st, s, size, dsf, which, out, draft=False):
    name, sec, date, wx, speed, setup, cam = s[:7]; n = n_frames(s)
    g = st.open(date, size, dsf, '', wx, film=True); g.evaluate(setup); ms = 1000 / FPS * speed
    g.evaluate("([js])=>{window.__cam=eval(js)}", [JS % cam])
    shoot = "([f,n,ms])=>{__cam([f,n]);__step(1,true,ms);return document.getElementById('c').toDataURL('image/jpeg',.96)}"
    for f in range(n):
        if f not in which: g.evaluate("([f,n,ms])=>{__cam([f,n]);__step(1,false,ms)}", [f, n, ms]); continue
        path = f'{out}/{f:04d}.jpg'
        d = g.evaluate(shoot, [f, n, ms])
        open(path + '.part', 'wb').write(base64.b64decode(d.split(',')[1])); os.replace(path + '.part', path)
        if g.errs: raise RuntimeError(name, g.errs)
    g.close()

def render(only):
    st = Stage()
    for s in SHOTS:
        out = f'{WORK}/{s[0]}'; os.makedirs(out, exist_ok=True)
        todo = {f for f in range(n_frames(s)) if not os.path.exists(f'{out}/{f:04d}.jpg')}
        if (only and s[0] not in only) or not todo: continue
        print(s[0], len(todo), 'frames', flush=True); frames(st, s, (W, H), 1, todo, out)
    st.close()

def stills(only):
    st = Stage(); rows = []
    for s in SHOTS:
        if only and s[0] not in only: continue
        out = f'{WORK}/draft/{s[0]}'; os.makedirs(out, exist_ok=True); n = n_frames(s); w = [2, n // 2, n - 3]
        frames(st, s, (W // 2, H // 2), 1, set(w), out)
        rows.append(np.hstack([cv2.resize(cv2.imread(f'{out}/{f:04d}.jpg'), (480, 300), interpolation=cv2.INTER_AREA) for f in w])); print(s[0], flush=True)
    st.close()
    if len(rows) % 2: rows.append(rows[-1] * 0)
    cv2.imwrite(f'{WORK}/stills.jpg', np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]))

# ---------------------------------------------------------------- captions and the final cut
CSS = """*{margin:0;box-sizing:border-box}html,body{background:transparent}body{width:%dpx;height:%dpx;font-family:Inter,'Inter Display',-apple-system,sans-serif;color:#fff;overflow:hidden;position:relative}
.s{position:absolute;inset:auto 0 0 0;height:46%%;background:linear-gradient(to top,rgba(14,11,8,.72),rgba(14,11,8,0))}.c{position:absolute;left:%dpx;bottom:%dpx}
h2{font-size:%dpx;font-weight:800;letter-spacing:-.03em;line-height:1.05;text-shadow:0 3px 22px rgba(0,0,0,.45)}p{font-size:%dpx;font-weight:550;margin-top:14px;text-shadow:0 2px 14px rgba(0,0,0,.5)}
.m{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:rgba(10,12,22,.34)}
.m h1{font-size:%dpx;font-weight:900;letter-spacing:-.045em;line-height:1;text-shadow:0 6px 40px rgba(0,0,0,.45)}.m h1 b{color:#f2b04a}.m p{font-size:%dpx;margin-top:22px}.m small{font-size:%dpx;font-weight:650;margin-top:34px;color:#f7d9a4}"""
def overlay(st, w, h, body):
    k = min(w / 1920, h / 1000)
    pg = st.b.new_page(viewport={'width': w, 'height': h})
    pg.set_content('<style>' + CSS % (w, h, 96 * k, 84 * k, 74 * k, 39 * k, 154 * k, 48 * k, 38 * k) + '</style>' + body); pg.wait_for_timeout(150)
    a = cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED); pg.close()
    return a[:, :, :3], a[:, :, 3]
def lay(img, ov, a):
    """Lay a caption over a frame at strength a (0..1), all in 8 bits."""
    if a <= 0: return img
    col, al = ov; m = cv2.cvtColor(cv2.convertScaleAbs(al, alpha=a), cv2.COLOR_GRAY2BGR)
    return cv2.add(cv2.multiply(img, 255 - m, scale=1 / 255), cv2.multiply(col, m, scale=1 / 255))
ramp = lambda x: 0 if x < 0 else 1 if x > 1 else x * x * (3 - 2 * x)

def cut(name, w, h, plan, wav, path, st, only=None):
    """plan: (shot, first frame, frames). Neighbouring shots dissolve over FADE frames, the seasons a little quicker."""
    by = {s[0]: s for s in SHOTS}; total = sum(p[2] for p in plan)
    def frame(shot, f):
        im = cv2.imread(f'{WORK}/{shot}/{max(0, min(n_frames(by[shot]) - 1, f)):04d}.jpg'); y, x = (H - h) // 2, (W - w) // 2
        return im[y:y + h, x:x + w]
    caps = {}
    for s in SHOTS:
        if s[7]: caps[s[0]] = overlay(st, w, h, f'<div class=s></div><div class=c><h2>{html.escape(s[7])}</h2><p>{html.escape(s[8])}</p></div>')
        if s[0] in SEASONS: caps[s[0]] = overlay(st, w, h, f'<div class=s></div><div class=c><h2>{SEASONS[s[0]]}</h2><p>The fields change with the calendar</p></div>')
    title = overlay(st, w, h, '<div class=m><h1>City Clock <b>3D</b></h1><p>A living city that tells the time</p></div>')
    end = overlay(st, w, h, '<div class=m><h1>City Clock <b>3D</b></h1><p>A living city that tells the time</p><small>iPhone, iPad and Mac</small></div>')
    out = None if only else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-preset', 'slow', '-crf', '20' if name == 'film' else '17', '-maxrate', '6M' if name == 'film' else '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{total / FPS:.3f}', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    F = 0
    for i, (shot, f0, n) in enumerate(plan):
        nxt = plan[i + 1] if i + 1 < len(plan) else None; prv = plan[i - 1] if i else None
        same = lambda o: o and ((o[0] in SEASONS and shot in SEASONS) or (o[0], shot) in (('fire', 'hose'), ('hose', 'fire')))
        for j in range(n):
            if only and F not in only: F += 1; continue
            im = frame(shot, f0 + j); d = n - j
            if nxt and d <= FADE: im = cv2.addWeighted(im, .5 + d / (2 * FADE), frame(nxt[0], nxt[1] - d), .5 - d / (2 * FADE), 0)
            if prv and j < FADE: im = cv2.addWeighted(im, .5 + j / (2 * FADE), frame(prv[0], prv[1] + prv[2] + j), .5 - j / (2 * FADE), 0)
            if shot in caps:
                a = (1 if same(prv) and shot == 'hose' else ramp((j - (0 if same(prv) else 10)) / (7 if shot in SEASONS else 14))) * (1 if same(nxt) and shot == 'fire' else ramp((d - (0 if same(nxt) else 6)) / (7 if shot in SEASONS else 12)))
                im = lay(im, caps[shot], a)
            if shot == 'open': im = lay(im, title, ramp((j - 12) / 24) * ramp((d - 8) / 20))
            if shot == 'end': im = lay(im, end, ramp((j - (n - 105 if n > 120 else 8)) / 26))
            if F < 12 and name == 'film': im = cv2.convertScaleAbs(im, alpha=F / 12)
            if F > total - 16: im = cv2.convertScaleAbs(im, alpha=max(0, (total - 1 - F) / 15))
            if only: cv2.imwrite(f'{path}-{F:04d}.jpg', im)
            else: out.stdin.write(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).tobytes())
            F += 1
    if out:
        out.stdin.close()
        if out.wait(): raise SystemExit('ffmpeg failed')
        print(path, round(total / FPS, 2), 's', round(os.path.getsize(path) / 1e6, 1), 'MB', flush=True)

def plans():
    return [(s[0], 0, n_frames(s)) for s in SHOTS], [(a, round(b * FPS), round(c * FPS)) for a, b, c in PREVIEW]

if __name__ == '__main__':
    what, only = (sys.argv[1] if len(sys.argv) > 1 else 'stills'), sys.argv[2:]; os.makedirs(WORK, exist_ok=True)
    if what == 'render': render(only)
    elif what == 'stills': stills(only)
    elif what in ('cut', 'check'):
        film, prev = plans(); st = Stage(); P = os.path.join(ROOT, 'app/preview')
        for name, w, h, plan, wav, path in (('film', 1920, 1080, film, 'film.wav', os.path.join(ROOT, 'media/release-1.0.1.mp4')), ('iphone', 1920, 886, prev, 'preview.wav', f'{P}/city-clock-preview-iphone.mp4'),
                                            ('ipad', 1600, 1200, prev, 'preview.wav', f'{P}/city-clock-preview-ipad.mp4'), ('mac', 1920, 1080, prev, 'preview.wav', f'{P}/city-clock-preview-mac.mp4')):
            if what == 'check': cut(name, w, h, plan, '', f'{WORK}/check-{name}', st, set(range(45, sum(p[2] for p in plan), 90)))
            elif not only or name in only: cut(name, w, h, plan, f'{WORK}/{wav}', path, st)
        st.close()
