"""The second showcase film for 1.1 (Build 51 on): the time, the tide, the weather and the living city, with the app's own
top bar, tide card and weather instruments laid over it. Cut to "Model City", like the others.

    python3 tools/day-film.py stills [shot ...]   three stills from each shot: /tmp/dayfilm/stills.jpg
    python3 tools/day-film.py render [shot ...]   every frame; picks up where it left off
    python3 tools/day-film.py desk                the bar and the cards, photographed from the app itself
    python3 tools/day-film.py sound SONG          the song with the city's and the sea's sounds under it
    python3 tools/day-film.py check | cut OUT     stills from the finished cut, or the film
"""
import importlib.util, json, math, os, shutil, subprocess, sys
os.environ.setdefault('WORK', '/tmp/dayfilm')
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film, showcase, stage
from stage import Stage, ROOT
FPS, WORK = film.FPS, film.WORK
HIGH, HALF = 10.4, 6.2                       # high water 10:24, low water 16:36, on every day of the film
OLD = {s[0]: s for s in film.SHOTS}; import runpy; F0 = {s[0]: s for s in runpy.run_path(os.path.join(HERE, 'film.py'))['SHOTS']}
TIDE = "window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=(()=>{const d=new Date(),h=d.getHours()+d.getMinutes()/60+d.getSeconds()/3600;return Math.cos(Math.PI*(h-10.4)/6.2)})();"
WIND = "Object.assign(cityClock.weather,{temp:%s,wind:%s,gust:%s*1.6,windDeg:%s,windX:-Math.sin(%s*Math.PI/180),windZ:Math.cos(%s*Math.PI/180)});"
SKY = "look(mix(141,139,u),mix(60,62,u),mix(43,36,u),mix(-.66,-.5,u),mix(1.1,1.13,u),3)"
K = ('The time', 'The tide', 'The weather', 'The living city')
# id, bars, date, sky, speed, set-up, camera, part, caption, line under it, temperature, wind km/h, from
S = [
 ('open',   2,    '2027,5,12,6,20,0',   'clear', 1, "__step(900,false);", "look(mix(64,116,e),mix(-104,-10,e),mix(96,285,e),Math.PI+mix(-.95,.12,e),mix(1.43,1.15,e),mix(7,0,e))", '', None, None, 11, 9, 250),
 ('clock',  3,    '2027,5,12,9,24,40',  'clear', 1.5, "__step(400,false);", "{const k=ramp((u-.05)/.75);look(mix(147,126,k),mix(80,78,k),mix(27,82,k),mix(-.95,-.3,k),mix(1.33,.86,k),mix(3.2,0,k))}", K[0], 'The people are the clock', '140 residents walk out and spell every minute', 16, 12, 240),
 ('temp',   1.5,  '2027,5,12,14,6,2',   'clear', 1, "{const q=document.querySelector('#sayTempSel');q.value='1';q.onchange({target:q})}__step(780,false);snapClock();__step(20,false);", "look(mix(127,126,e),77,mix(64,72,e),mix(.12,-.08,e),mix(.86,.8,e))", K[0], 'And the thermometer', 'Ask, and they spell out the temperature too', 21, 14, 235),
 ('tide',   4,    '2027,6,10,10,24,0',  'clear', None, showcase.MOOR + "__step(500,false);", TIDE + "look(mix(120,132,e),mix(-104,-112,e),mix(96,104,e),mix(-.5,-.2,e),mix(1.2,1.13,e),1)", K[1], 'Your coast’s own tides', 'The sea goes out past the pier, then comes back', 20, 12, 230),
 ('pools',  1.5,  '2027,6,10,16,28,0',  'clear', 1, "__step(1500,false);", "look(mix(262,270,e),mix(-131,-134,e),mix(34,27,e),Math.PI+mix(.42,.05,e),mix(1.05,1.12,e),.6)", K[1], 'Rock pools at low water', 'Crabs, starfish and people looking for both', 21, 13, 230),
 ('boats',  1.5,  '2027,6,10,11,40,0',  'clear', 1.5, OLD['boats'][5].replace('window.__tide=1;', ''), OLD['boats'][6], K[1], 'Home on the tide', 'The fishing boats wait for enough water', 20, 12, 230),
 ('mill',   2.5,  '2027,6,20,15,30,0',  'cloudy', 1, "__step(900,false);", "look(cityClock.MILL.x+mix(9,11,e),cityClock.MILL.z+mix(3,6,e),mix(50,60,e),mix(-.7,-.35,e),mix(1.36,1.28,e),mix(8,6.5,e))", K[2], 'Your own weather station', 'Live wind turns the sails and shapes the sea', 17.4, 27, 225),
 ('sun',    .75,  '2027,5,16,12,10,0',  'clear', 1, "__step(500,false);", "u=u*.25;" + SKY, K[2], 'Whatever your sky is doing', 'Sun, rain, fog or snow, live from where you are', 22, 11, 240),
 ('rain',   .75,  '2027,9,14,12,10,0',  'heavyrain', 1, "__step(900,false);", "u=.25+u*.25;" + SKY, K[2], 'Whatever your sky is doing', 'Sun, rain, fog or snow, live from where you are', 11, 26, 220),
 ('fog',    .75,  '2027,10,9,12,10,0',  'fog', 1, "__step(900,false);", "u=.5+u*.25;" + SKY, K[2], 'Whatever your sky is doing', 'Sun, rain, fog or snow, live from where you are', 6, 4, 90),
 ('snow',   .75,  '2027,0,19,12,10,0',  'heavysnow', 1, "cityFx.snowU.value=.9;__step(700,false);", "cityFx.snowU.value=.9;u=.75+u*.25;" + SKY, K[2], 'Whatever your sky is doing', 'Sun, rain, fog or snow, live from where you are', -1, 15, 40),
 ('storm',  2,    '2027,9,20,11,10,0',  'thunder', 1, "{const q=document.querySelector('#seaSel');q.value='storm';q.onchange({target:q})}__step(1800,false);", "look(mix(268,274,e),mix(-134,-128,e),mix(84,68,e),mix(-1.0,-.68,e),mix(1.4,1.35,e),mix(8,10,e))", K[2], 'A sea as rough as the real one', 'Waves and wind from today’s forecast', 9, 78, 340),
 ('school', 1.5,  *F0['school'][2:7], K[3], 'A day of its own', 'School bells, playtime and home at quarter past three', 15, 12, 240),
 ('pizza',  1.5,  *F0['pizza'][2:7], K[3], 'Someone behind every counter', 'Shops and kiosks open, serve and close on time', 18, 12, 240),
 ('train',  1.5,  '2027,5,12,17,35,0', *F0['train'][3:7], K[3], 'The 17:35, on time', 'Follow anyone home, or ride in the cab', 19, 12, 240),
 ('ride',   1.5,  '2027,5,12,11,20,0',  'clear', 1, "__step(400,false);window.b=[...cityClock.boats].filter(b=>b.state==='cruise').sort((p,q)=>(p.z-76)*p.dir-(q.z-76)*q.dir)[0];window.y0=b.group.position.y;", "{const f=Math.cos(b.rot),g=-Math.sin(b.rot),d=mix(5.6,8.2,e),h=mix(1.9,3.6,e),C=cityClock;C.camera.position.set(b.x-f*d,y0+h,b.z-g*d);C.controls.target.set(b.x+f*7,0,b.z+g*7);C.camera.lookAt(b.x+f*7,y0+mix(1.5,.9,e),b.z+g*7)}", K[3], 'Climb aboard', 'Ride a narrowboat, a yacht or a steam train', 18, 11, 240),
 ('paper',  1.5,  '2027,6,17,14,20,0',  'clear', 1, "__step(900,false);", "look(mix(126,122,e),mix(70,74,e),mix(46,40,e),mix(.5,.3,e),1.1,1)", K[3], 'All the local news', 'The City Chronicle, written from what really happened', 22, 10, 240),
 ('home',   1.5,  '2027,9,20,19,20,0', 'clear', 1, "__step(500,false);window.q=cityClock.cellPos(cityClock.facades.find(f=>f.i===700),16);", "{const o=mix(3.9,6.6,e),k=mix(.7,1.5,e),C=cityClock;C.camera.position.set(q.x+q.ox*o+q.oz*k,q.y+mix(.7,1.2,e),q.z+q.oz*o-q.ox*k);C.controls.target.set(q.x,0,q.z);C.camera.lookAt(q.x+q.oz*.5*e,q.y-mix(.35,.9,e),q.z-q.ox*.5*e)}", K[3], 'And home for the evening', 'Real rooms behind the windows', 13, 9, 240),
 ('dusk',   2,    '2027,5,12,20,10,0',  'clear', None, "__step(700,false);", "look(mix(138,132,e),mix(66,70,e),mix(150,132,e),mix(-.95,-.6,e),mix(1.24,1.16,e),2)", K[0], 'Night falls when yours does', 'The lamps come on, window by window', 15, 8, 240),
 ('end',    0,    '2027,5,12,22,24,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(mix(126,120,e),mix(77,40,e),mix(76,250,e),mix(-.2,-.46,e),mix(.86,1.22,e),0)", '', None, None, 13, 7, 240),
]
LAPSE = {'tide': 6.2 * 3600, 'dusk': 1.95 * 3600}     # seconds of city time that pass in the shot
QUICK = ('sun', 'rain', 'fog', 'snow')
def dress(s):
    """Every shot has the same tide table, a big range, and the wind and temperature that its top bar shows."""
    t, w, d = s[10:13]; return "window.__range=6.4;" + TIDE + WIND % (t, w, w, d, d, d) + s[5]
T = film.timeline([s[:2] for s in S]); PLAN = [(s[0], 0, T[s[0]][1]) for s in S]; N = {s[0]: T[s[0]][1] for s in S}
film.SHOTS = [(s[0], s[1], s[2], s[3], s[4] or LAPSE[s[0]] * FPS / (N[s[0]] - 1), dress(s), ('' if s[0] == 'tide' else TIDE) + s[6], None, None) for s in S]
film.FILM, film.OWN = T, set()

# the time each shot really starts at, after its set-up has run, so that the bar matches the clocks and the people
_open = Stage.open
def noted(self, date, size, dsf=1, query='', weather='clear', film=False):
    g = _open(self, date, size, dsf, query, weather, film)
    if film:
        shot = next(s[0] for s in S if s[2] == date and s[3] == weather); ev = g.evaluate
        def wrap(js, *a):
            r = ev(js, *a)
            if js.startswith('([js])'): json.dump(ev('Date.now()'), open(f'{WORK}/{shot}.t0', 'w'))
            return r
        g.evaluate = wrap
    return g
Stage.open = noted

# ---------------------------------------------------------------- the bar and the cards, from the app itself
def desk(only=()):
    root = '/tmp/dayfilm-root'; shutil.rmtree(root, ignore_errors=True); os.makedirs(root)
    for f in os.listdir(ROOT):
        if f not in ('index.html', '.git'): os.symlink(f'{ROOT}/{f}', f'{root}/{f}')
    src = open(f'{ROOT}/index.html').read(); a = "$('tideBtn').onclick = () => openWx('tide');"; assert src.count(a) == 1
    open(f'{root}/index.html', 'w').write(src.replace(a, a + "window.__x={prefs,PWS,open:openWx,draw(){renderWxMenu();renderTideBar();renderWx()},place(n){placeName=n}};"))
    stage.ROOT = root; st = Stage(); out = f'{WORK}/desk'; os.makedirs(out, exist_ok=True)
    for s, F in zip(S, film.SHOTS):
        shot = s[0]
        if only and shot not in only: continue
        t0 = json.load(open(f'{WORK}/{shot}.t0')); ms = 1000 / FPS * F[4]; n = N[shot]; g = _open(st, str(int(t0)), (1500, 900), 2, '', s[3])
        g.add_style_tag(content="html,body{background:transparent!important}body>*:not(#mini):not(#wxp){visibility:hidden!important}#mini,#wxp{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;box-shadow:none!important;background:rgba(250,246,240,.93)!important}body.night #mini,body.night #wxp{background:rgba(24,27,38,.93)!important}#wxp{max-height:606px!important;overflow:hidden!important}.pclose,#wxp .say,#wxp .say+.src{display:none!important}" + ('' if shot in LAPSE else '#mini,#mini *,#wxp,#wxp *{transition:none!important}'))
        g.evaluate("""([t,w,d,sky])=>{const C=cityClock,X=__x,D=new Date(),day=new Date(D.getFullYear(),D.getMonth(),D.getDate()).getTime(),H=3600e3;document.getElementById('c').style.display='none';
          X.place(sky=='mill'?'Your garden':'Your coast');C.SEA.hist=[...Array(60)].map((_,i)=>({t:day+(i-10)*H,v:3.2*Math.cos(Math.PI*(i-10-10.4)/6.2)}));C.SEA.range=6.4;C.SEA.wave=.6;C.SEA.temp=17;X.prefs.seaAt={key:'51.51,-0.13',at:[51.51,-.13]};
          const hm=t=>{const q=new Date(Math.round(t/6e4)*6e4);return String(q.getHours()).padStart(2,'0')+':'+String(q.getMinutes()).padStart(2,'0')};C.SEA.tides=[-1,0,1,2,3,4,5].map(i=>{const t=day+(10.4+6.2*i)*H;return{t,hi:i%2==0,at:hm(t)}});
          const now=Date.now(),L=[...Array(100)].map((_,i)=>({t:now-(99-i)*9e5,temp:t-5+5*Math.sin(i/99*1.7),wind:w*.7+5*Math.sin(i/7),gust:w*1.3+7*Math.sin(i/7),pres:1016-i*.04,rain:0}));
          Object.assign(C.weather,{live:true,temp:t,wind:w,gust:w*1.6,windDeg:d});C.weather.obs={src:'station',at:now-3e4,temp:t,feels:t-1.2,dew:t-6,hum:64,wind:w,gust:w*1.5,gustMax:w*1.9,dir:d,pres:1012.1,trend:-.9,rate:0,rain:1.8,uv:4,solar:412,cloud:55,hi:t+1.1,lo:t-6.3,today:true,hist:L};X.prefs.pws={id:'IGARDEN51',key:'x'};X.draw()}""", [s[10], s[11], s[12], shot])
        card = {'tide': "'tide'", 'mill': 'true'}.get(shot); keep, last = [], None
        if card: g.evaluate(f"__x.open({card})")
        for f in range(n):
            g.evaluate("([ms])=>{__step(1,false,ms)}", [ms])
            if f % 30 and shot not in LAPSE and shot != 'mill' and keep and int((t0 + (f + 1) * ms) / 1000) == last: continue
            sec = int((t0 + (f + 1) * ms) / 1000)
            if shot in LAPSE and f % 2: continue     # a time-lapse moves on every other frame
            if shot not in LAPSE and sec == last: continue
            last = sec; g.evaluate("cityClock.weather.live=true;__x.draw();{const c=document.getElementById('clock');if(c.textContent.includes('--')){const d=new Date();c.innerHTML=[d.getHours(),d.getMinutes(),d.getSeconds()].map(v=>String(v).padStart(2,'0')).join(':')+'<small>'+d.toLocaleDateString('en-GB',{weekday:'short'})+'</small>'}}")
            g.locator('#mini').screenshot(path=f'{out}/{shot}-{f:04d}.png', omit_background=True)
            if card and (shot in LAPSE or not keep): g.locator('#wxp').screenshot(path=f'{out}/{shot}-card-{f:04d}.png', omit_background=True)
            keep.append(f)
        json.dump(keep, open(f'{out}/{shot}.json', 'w')); print(shot, len(keep), g.errs, flush=True); g.close()
    st.close()

# ---------------------------------------------------------------- the cut
def shade(p, k):
    """A picture from the app, scaled, on a soft shadow."""
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED); a = cv2.cvtColor(a, cv2.COLOR_BGR2BGRA) if a.shape[2] == 3 else a; a = cv2.resize(a, None, fx=k / 2, fy=k / 2, interpolation=cv2.INTER_AREA if k < 2 else cv2.INTER_LINEAR); m = 40
    a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); sh = cv2.GaussianBlur(np.roll(a[:, :, 3], 8, 0), (0, 0), 13).astype(np.float32) * .42; al = a[:, :, 3].astype(np.float32) / 255
    oa = al + sh / 255 * (1 - al); col = a[:, :, :3].astype(np.float32) * (al / np.maximum(oa, 1e-4))[:, :, None]; return col.astype(np.uint8), (oa * 255).astype(np.uint8), m
def stick(im, p, x, y, a):
    if a <= 0: return
    col, al, m = p; x -= m; y -= m; h, w = al.shape; y0, y1 = max(0, y), min(im.shape[0], y + h); x0, x1 = max(0, x), min(im.shape[1], x + w)
    if y1 > y0 and x1 > x0: q = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; im[y0:y1, x0:x1] = film.lay(im[y0:y1, x0:x1], (col[q], al[q]), a)
class Readouts:
    def __init__(s): s.keep = {x[0]: json.load(open(f'{WORK}/desk/{x[0]}.json')) for x in S}; s.have = (None, None)
    def get(s, shot, j, card=False):
        L = s.keep[shot] if not card or shot in LAPSE else s.keep[shot][:1]; f = max([x for x in L if x <= j], default=L[0]); p = f'{WORK}/desk/{shot}{"-card" if card else ""}-{f:04d}.png'
        if card:
            if getattr(s, 'cp', None) != p: s.cp, s.ci = p, shade(p, 1.62 if shot == 'tide' else 1.55)
            return s.ci
        if s.have[0] != p: s.have = (p, shade(p, 1.5))
        return s.have[1]

def cut(path, only=None):
    st = Stage(); W, H, r = 1920, 1080, film.ramp; total = sum(p[2] for p in PLAN); rd = Readouts(); import html
    caps = {s[0]: film.overlay(st, W, H, f'<div class=s></div><div class=c><p class=k>{s[7]}</p><h2>{html.escape(s[8])}</h2><p>{html.escape(s[9])}</p></div>') for s in S if s[8]}
    title = film.overlay(st, W, H, '<div class=m><h1>City Clock <b>3D</b></h1><p>The time, the tide and the weather, in one living city</p></div>')
    end = film.overlay(st, W, H, '<div class=m><h1>City Clock <b>3D</b></h1><p>A living city that tells the time</p><small>Version 2 for iPhone, iPad and Mac</small></div>'); st.close()
    news = cv2.imread(f'{WORK}/news.png', cv2.IMREAD_UNCHANGED); cv2.imwrite(f'{WORK}/news2.png', cv2.resize(news, None, fx=2, fy=2)); news = shade(f'{WORK}/news2.png', 1.0)
    enc = None if only else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{WORK}/day.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '18', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{total / FPS:.3f}', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    def raw(shot, f): im = cv2.imread(f'{WORK}/{shot}/{max(0, min(N[shot] - 1, f)):04d}.jpg'); y = (film.H - H) // 2; return im[y:y + H].copy()
    F = 0; Q = film.FADE
    for i, (shot, _, n) in enumerate(PLAN):
        nxt = PLAN[i + 1][0] if i + 1 < len(PLAN) else None; prv = PLAN[i - 1][0] if i else None; q0, q1 = shot in QUICK and prv in QUICK, shot in QUICK and nxt in QUICK
        for j in range(n):
            if only and F not in only: F += 1; continue
            im = raw(shot, j); d = n - j
            if nxt and d <= Q: im = cv2.addWeighted(im, .5 + d / (2 * Q), raw(nxt, -d), .5 - d / (2 * Q), 0)
            if prv and j < Q: im = cv2.addWeighted(im, .5 + j / (2 * Q), raw(prv, N[prv] + j), .5 - j / (2 * Q), 0)
            if shot in caps: im = film.lay(im, caps[shot], (1 if q0 else r((j - 8) / 12)) * (1 if q1 else r((d - 5) / 11)))
            if shot in ('tide', 'mill'): p = rd.get(shot, j, True); e = r((j - 12) / 22); stick(im, p, W - (p[1].shape[1] - 80) - 90, (H - (p[1].shape[0] - 80)) // 2 + round(46 * (1 - e)), e * r((d - 5) / 12))
            if shot == 'paper': e = r((j - 6) / 28); stick(im, news, W - (news[1].shape[1] - 80) - 130, round(H + 40 - (H - 30) * e - 22 * j / n), r((d - 5) / 12))
            if shot == 'open': im = film.lay(im, title, r((j - 10) / 22) * r((d - 14) / 18))
            if shot == 'end': im = film.lay(im, end, r((j - 26) / 26))
            if shot not in ('open', 'end'): stick(im, rd.get(shot, j), 72, 60, (r((j - 4) / 12) if prv == 'open' else 1) * (r((d - 6) / 12) if nxt == 'end' else 1))
            if F < 12: im = cv2.convertScaleAbs(im, alpha=F / 12)
            if F > total - 16: im = cv2.convertScaleAbs(im, alpha=max(0, (total - 1 - F) / 15))
            if only: cv2.imwrite(f'{path}/{F:04d}-{shot}.jpg', im)
            else: enc.stdin.write(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).tobytes())
            F += 1
    if enc:
        enc.stdin.close()
        if enc.wait(): raise SystemExit('ffmpeg failed')
        print(path, round(total / FPS, 2), 's', round(os.path.getsize(path) / 1e6, 1), 'MB')

if __name__ == '__main__':
    what, only = (sys.argv[1] if len(sys.argv) > 1 else 'stills'), sys.argv[2:]; os.makedirs(WORK, exist_ok=True)
    if what == 'stills': film.stills(only)
    elif what == 'render': film.render(only)
    elif what == 'desk': desk(only)
    elif what == 'news': showcase.newspaper()
    elif what == 'sound':
        sp = importlib.util.spec_from_file_location('score', os.path.join(HERE, 'film-score.py')); sys.argv = ['', only[0]]; m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.SEASIDE = True
        m.score([({'temp': 'clock', 'pools': 'coast', 'sun': 'clock', 'fog': 'winter', 'dusk': 'open', 'ride': 'boats'}.get(a, a), b, c) for a, b, c in PLAN], f'{WORK}/day.wav')
    elif what == 'check':
        os.makedirs(f'{WORK}/check', exist_ok=True); a = np.cumsum([0] + [p[2] for p in PLAN]); cut(f'{WORK}/check', {int(x + p[2] * k) for x, p in zip(a, PLAN) for k in ((.5,) if p[2] < 80 else (.35, .75))})
    elif what == 'cut': cut(only[0])
