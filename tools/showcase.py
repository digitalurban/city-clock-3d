"""The showcase film for 1.1: the whole city, now that it has a coast, a river and a tide. Cut to "Model City", like the others.

    python3 tools/showcase.py stills [shot ...]   three stills from each shot: /tmp/showcase/stills.jpg
    python3 tools/showcase.py render [shot ...]   every frame; picks up where it left off
    python3 tools/showcase.py sound SONG          the song with the city's and the sea's sounds under it
    python3 tools/showcase.py check               stills from the finished cut, captions and readouts included
    python3 tools/showcase.py cut                 media/showcase-1.1.mp4
    python3 tools/showcase.py previews            app/preview/city-clock-preview-{iphone,ipad,mac}.mp4, 29.7 s from the same frames
"""
import importlib.util, math, os, sys
os.environ.setdefault('WORK', '/tmp/showcase')
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film
from stage import Stage, ROOT
HIGH, LOW = 10 + 24 / 60, 16 + 36 / 60     # the tide in the time-lapse: high water 10:24, low water 16:36
TIDE = "{const h=mix(10.4,16.6,u);window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=Math.cos(Math.PI*(h-10.4)/6.2)}"
MOOR = "cityClock.RIVER.boats.forEach(b=>{b.at='in';b.way=null;b.to=null;[b.x,b.z]=b.berth;b.hd=Math.PI/2;b.wait=1e9});"
# id, bars, date, weather, playback speed, set-up, camera, small line, caption, line under it
S = [
 ('open',    4,   '2027,5,12,6,40,0',   'clear', 1, "window.__tide=.7;__step(1200,false);", "look(mix(30,112,e),mix(-74,18,e),mix(92,300,e),Math.PI+mix(-.8,.16,e),mix(1.42,1.13,e),mix(5,0,e))", '', None, None),
 ('clock',   4,   '2027,5,12,9,24,34',  'clear', 1.35, "__step(400,false);", "look(126,78,mix(86,68,e),mix(-.42,-.1,e),mix(.8,.93,e))", 'The people clock', 'The city tells the time', '140 residents walk out and spell every minute'),
 ('tide',    5,   '2027,6,10,10,24,0',  'clear', 1981, "window.__tide=1;__step(500,false);" + MOOR + "__step(40,false);", TIDE + "look(mix(4,1,e),mix(-55,-58,e),mix(90,78,e),mix(-.86,-.6,e),mix(1.17,1.08,e),1)", 'Live local tides', 'A river that rises and falls', 'The mudflats appear, and the fishing boats settle and wait'),
 ('boats',   2.5, '2027,6,10,11,40,0',  'clear', 1.5, "window.__tide=1;__step(300,false);" + MOOR + "{const [a,b,c]=cityClock.RIVER.boats;a.at='hold';a.x=-1;a.z=-73;a.hd=-1.4;a.wait=0;c.land=6;for(let i=0;i<900&&!(a.way&&a.z>-66.5);i++)__step(1,false)}", "look(mix(6,8,e),mix(-61,-57,e),mix(27,33,e),mix(-1.25,-.85,e),mix(1.3,1.18,e),1.2)", 'Mill Quay', 'Home on the tide', 'Three fishing boats, and a catch to carry ashore'),
 ('coast',   3,   '2027,6,17,14,10,0',  'clear', 1, "window.__tide=.1;__step(900,false);", "look(mix(150,112,e),mix(-94,-106,e),mix(50,72,e),mix(.75,.35,e),mix(1.3,1.2,e),2)", 'Down to the sea', 'A day at the beach', 'Yachts, a pier, and bathers when it is warm enough'),
 ('storm',   2.5, '2027,9,20,15,30,0',  'thunder', 1, "{const q=document.querySelector('#seaSel');q.value='storm';q.onchange({target:q})}window.__tide=.6;__step(1800,false);", "look(mix(262,270,e),mix(-136,-128,e),mix(74,64,e),mix(-.95,-.6,e),mix(1.4,1.36,e),mix(9,11,e))", 'Live sea state', 'As rough as the real thing', 'Waves and wind from today’s live forecast'),
 ('harvest', 2,   '2027,7,17,16,20,0',  'clear', 1.5, next(s for s in film.SHOTS if s[0] == 'harvest')[5], next(s for s in film.SHOTS if s[0] == 'harvest')[6], 'Through the year', 'Farms that follow the seasons', 'Lambs in spring, combines in August, ploughing in autumn'),
 ('train',   2,   '2027,5,12,17,35,0',  'clear', 1, next(s for s in film.SHOTS if s[0] == 'train')[5], next(s for s in film.SHOTS if s[0] == 'train')[6], 'All day long', 'Steam trains and daily rounds', 'Follow anyone, or ride in the cab'),
 ('paper',   2,   '2027,6,17,14,20,0',  'clear', 1, "__step(900,false);", "look(mix(126,122,e),mix(70,74,e),mix(48,42,e),mix(.5,.3,e),1.1,1)", 'The City Chronicle', 'News from your own city', 'With the weather, the tides and what’s on'),
 ('snow',    2,   '2027,0,19,11,59,30', 'heavysnow', 1, next(s for s in film.SHOTS if s[0] == 'snow')[5], next(s for s in film.SHOTS if s[0] == 'snow')[6], 'Live weather', 'Your own sky overhead', 'Snow that settles, rain that floods, frost that whitens'),
 ('light',   2.5, '2027,6,10,21,36,0',  'clear', 1, "window.__tide=.4;__step(500,false);for(let i=0;i<700;i++){const t=performance.now()/1000%30;if(t>7.7&&t<7.9)break;__step(1,false)}", "look(mix(268,274,e),-126,mix(70,58,e),mix(-.86,-.62,e),1.4,14)", 'After dark', 'A light to guide them home', 'It sweeps the bay from dusk until dawn'),
 ('end',     0,   '2027,5,12,22,24,34', 'clear', 1, "window.__tide=.8;cityFx.holdClock(true);__step(900,false);snapClock();", "look(mix(126,118,e),mix(77,28,e),mix(74,270,e),mix(-.2,-.5,e),mix(.88,1.2,e),0)", '', None, None),
]
film.SHOTS = [(s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[8], s[9]) for s in S]; film.OWN = set(); film.FILM = film.timeline([s[:2] for s in film.SHOTS])
WORDS = [(s[0], s[7], s[8], s[9]) for s in S]; PLAN = [(s[0], 0, film.n_frames(s)) for s in film.SHOTS]

def font(w, size): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', size)
F1, F2, F3, F4 = font('Bold', 23), font('ExtraBold', 62), font('SemiBold', 27), font('Bold', 27)
hm = lambda h: f'{int(h + 1e-6):02d}:{int((h + 1e-6) % 1 * 60):02d}'
def panel(w, h):
    im = Image.new('RGBA', (w * 2, h * 2)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 52, fill=(16, 24, 38, 190), outline=(255, 255, 255, 60), width=3)
    return im.resize((w, h), Image.LANCZOS)
def tide_panel(h):
    """The tide as the river shows it: the time, whether it is rising or falling, the curve of the day and the next two turns."""
    im = panel(500, 306); d = ImageDraw.Draw(im); gold, soft = (247, 196, 106), (205, 216, 228)
    d.text((30, 24), 'LOCAL TIDE', font=F1, fill=gold); d.text((28, 50), hm(h), font=F2, fill='white')
    d.text((470, 84), 'Low water' if h > LOW - .25 else 'High water' if h < HIGH + .25 else 'Going out', font=F3, fill='white', anchor='ra')
    f = lambda t: 198 - 34 * math.cos(math.pi * (t - HIGH) / 6.2); X = lambda t: 30 + (t - 6) / 16 * 440
    ov = Image.new('RGBA', (1000, 612)); o = ImageDraw.Draw(ov); pts = [(X(6 + i / 10) * 2, f(6 + i / 10) * 2) for i in range(161)]
    o.polygon(pts + [(940, 484), (60, 484)], fill=(70, 160, 190, 90)); o.line(pts, fill=(150, 215, 235, 255), width=7, joint='curve'); x, y = X(h) * 2, f(h) * 2; o.line((x, y, x, 484), fill=(247, 196, 106, 150), width=4); o.ellipse((x - 17, y - 17, x + 17, y + 17), fill=gold, outline='white', width=5)
    im.alpha_composite(ov.resize((500, 306), Image.LANCZOS)); d = ImageDraw.Draw(im)
    d.text((30, 256), 'High', font=F3, fill=soft); d.text((98, 256), hm(HIGH), font=F4, fill='white'); d.text((470, 256), hm(LOW), font=F4, fill='white', anchor='ra'); d.text((390, 256), 'Low', font=F3, fill=soft, anchor='ra')
    return im
def sea_panel():
    im = panel(500, 170); d = ImageDraw.Draw(im); d.text((30, 24), 'SEA STATE', font=F1, fill=(247, 196, 106))
    for x, a, b in ((30, '5.2 m', 'Waves'), (270, '53 mph', 'Wind')): d.text((x, 54), a, font=font('ExtraBold', 48), fill='white'); d.text((x, 116), b, font=F3, fill=(205, 216, 228))
    return im
def put(im, p, x, y, a):
    """Lay an RGBA picture on a frame with its top left at x, y."""
    p = np.asarray(p); h, w = p.shape[:2]; H, W = im.shape[:2]; y0, y1 = max(0, y), min(H, y + h); x0, x1 = max(0, x), min(W, x + w)
    if a <= 0 or y1 <= y0 or x1 <= x0: return im
    q = p[y0 - y:y1 - y, x0 - x:x1 - x]; im = im.copy(); im[y0:y1, x0:x1] = film.lay(im[y0:y1, x0:x1], (cv2.cvtColor(q[:, :, :3], cv2.COLOR_RGB2BGR), q[:, :, 3].copy()), a); return im
PAPER = {}
def extra(shot, j, n, im):
    if shot not in ('tide', 'storm', 'paper'): return im
    H, W = im.shape[:2]; r = film.ramp; a = r((j - 14) / 14) * r((n - j - 6) / 12)
    if shot == 'tide': return put(im, tide_panel(HIGH + (LOW - HIGH) * j / (n - 1)), W - 500 - 90, H - 306 - 84, a)
    if shot == 'storm': return put(im, PAPER.setdefault('sea', sea_panel()), W - 500 - 90, H - 170 - 84, a)
    if 'news' not in PAPER: PAPER['news'] = Image.open(f'{film.WORK}/news.png').convert('RGBA')
    p = PAPER['news']; e = r((j - 8) / 34); return put(im, p, W - p.width - 150, round(H + 30 - (H + 30 - 48) * e - 26 * j / n), r((n - j - 6) / 12))
film.EXTRA = extra; film.TITLE = 158   # the title clears while the city is still rising into view

def newspaper():
    """The Chronicle exactly as the app draws it, for the shot of the newspaper."""
    st = Stage(); g = st.open('2027,6,17,14,20,0', (560, 1500), 1, '', 'clear'); g.evaluate("__step(700,false);cityClock.weather.temp=22;{const f=h=>new Date(2027,6,17,...h).getTime();cityClock.SEA.tides=[{t:f([16,36]),at:'16:36',hi:false},{t:f([22,48]),at:'22:48',hi:true}]}document.getElementById('newsBtn').click();__step(4,true)")
    g.evaluate("{const n=document.querySelector('#news');n.querySelector('.nx').style.display='none';n.style.cssText+=';width:640px;max-width:none;max-height:none;height:auto;left:0;top:0;transform:none;margin:0;zoom:1'}"); g.wait_for_timeout(300)
    g.locator('#news').screenshot(path=f'{film.WORK}/news.png'); print(g.errs, Image.open(f'{film.WORK}/news.png').size); st.close()

# the App Store previews (13 bars; the store allows 30 s): shot, where to start in it, bars
CUTS = [('open', .35, 1), ('clock', .5, 2), ('tide', .25, 2), ('boats', .2, 1), ('coast', .3, 1), ('storm', .3, 1), ('harvest', .2, 1), ('train', .2, .5), ('snow', .2, 1), ('light', .25, 1), ('end', 1, 1.5)]
def preview():
    t = film.timeline([(a, c) for a, b, c in CUTS]); n = dict((a, k) for a, _, k in PLAN); return [(a, round(b * (n[a] - t[a][1])), t[a][1]) for a, b, c in CUTS]

if __name__ == '__main__':
    what, only = (sys.argv[1] if len(sys.argv) > 1 else 'stills'), sys.argv[2:]; os.makedirs(film.WORK, exist_ok=True)
    if what == 'stills': film.stills(only)
    elif what == 'render': film.render(only)
    elif what == 'news': newspaper()
    elif what == 'sound':
        sp = importlib.util.spec_from_file_location('score', os.path.join(HERE, 'film-score.py')); sys.argv = ['', only[0]]; m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.SEASIDE = True; m.score(PLAN, f'{film.WORK}/showcase.wav'); m.score(preview(), f'{film.WORK}/preview.wav')
    elif what == 'previews':
        film.EXTRA = None; film.TITLE = None; st = Stage(); P = os.path.join(ROOT, 'app/preview')
        for name, w, h in (('iphone', 1920, 886), ('ipad', 1600, 1200), ('mac', 1920, 1080)): film.cut(name, w, h, preview(), f'{film.WORK}/preview.wav', f'{P}/city-clock-preview-{name}.mp4', st, words=WORDS)
        st.close()
    else:
        if not os.path.exists(f'{film.WORK}/news.png'): newspaper()
        st = Stage(); a = dict(words=WORDS, small='iPhone, iPad, Mac and the web')
        if what == 'check': film.cut('showcase', 1920, 1080, PLAN, '', f'{film.WORK}/check', st, set(range(45, sum(p[2] for p in PLAN), 68)), **a)
        else: film.cut('showcase', 1920, 1080, PLAN, f'{film.WORK}/showcase.wav', os.path.join(ROOT, 'media/showcase-1.1.mp4'), st, **a)
        st.close()
