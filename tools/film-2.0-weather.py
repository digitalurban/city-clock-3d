"""The Version 2 film about time and weather (Build 92): twelve scenes, cut to the longer "Model City" (1:18).

    python3 tools/film-2.0-weather.py stills [shot ...]   three stills from each shot: /tmp/film87/stills.jpg
    python3 tools/film-2.0-weather.py render [shot ...]   every frame; picks up where it left off
    python3 tools/film-2.0-weather.py card                the weather station's readings, laid over its shot
    python3 tools/film-2.0-weather.py sound SONG          the song with the city's and the sea's sounds under it
    python3 tools/film-2.0-weather.py check | cut OUT     stills from the finished cut, or the film

The song: a beat lasts 0.5322 s and four make a bar; bar 0 falls at 0.19 s. It changes at bars 8, 12, 14, 16, 20, 22, 25, 27 and 32, and so does the film.
"""
import importlib.util, os, sys, runpy
os.environ.setdefault('WORK', '/tmp/film87')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film
from stage import Stage
F0 = {s[0]: s for s in film.SHOTS}
film.QUERY = '&hq=1'; film.FPS = 24   # as at the cinema
film.BAR0, film.BAR, film.LENGTH, film.H = .19, 2.1288, 78.36, 1080
# fly(from, to, looking from, looking to, how far through): a straight, eased move
FLY = "window.k0=(u,a)=>{const o=(window.__k0=window.__k0||{});if(u>=a&&!o[a]){o[a]=1;return true}return false};window.fly=(p,q,a,b,k)=>{const C=cityClock,m=(u,v)=>u.map((x,i)=>x+(v[i]-x)*k),P=m(p,q),T=m(a,b);C.camera.position.set(...P);C.controls.target.set(...T);C.camera.lookAt(...T)};cityClock.scene.traverse(o=>{if(o.isSprite&&o.scale.x>o.scale.y*1.5)o.layers.set(5)});"   # and no place names
SKY = "look(mix(141,139,u),mix(60,62,u),mix(43,36,u),mix(-.66,-.5,u),mix(1.1,1.13,u),3)"
NOB = "{const C=cityClock,h=o=>o&&o.traverse&&o.traverse(q=>q.layers.set(5));[...(C.fleet||[]),...(C.RIVER?C.RIVER.boats:[]),C.FERRY].forEach(b=>h(b.g));h(C.FERRY.wk)}"   # in fast time they would leap about
SEA = "window.__range=5;window.__tide=%s;"
RUN = "for(let i=0;i<2500;i++){const t=cityClock.trains.find(t=>(t.kind!=='goods')&&t.state==='run'&&t.v>4&&%s);if(t){window.t=t;break}__step(4,false)}window.t=window.t||cityClock.trains[0];{const q=t.cars[0],A=q.g.rotation.y,s=[-Math.sin(A),-Math.cos(A)];window.K=Math.hypot(q.x+s[0]-128,q.z+s[1]-80)<Math.hypot(q.x-s[0]-128,q.z-s[1]-80)?1:-1}"
# beside a train: along it, up, and out to the side of the car
BESIDE = "{const q=t.cars[%d],A=q.g.rotation.y,f=[Math.cos(A),-Math.sin(A)],s=[f[1],-f[0]],P=(l,h,o)=>[q.x+f[0]*l+s[0]*K*o,h,q.z+f[1]*l+s[1]*K*o];fly(P(%s),P(%s),P(%s),P(%s),e)}"
RIDE = "{const c=C0,f=[Math.cos(c.rot),-Math.sin(c.rot)],s=[-f[1],f[0]],P=(l,h,o)=>[c.x+f[0]*l+s[0]*o,h,c.z+f[1]*l+s[1]*o];fly(P(%s),P(%s),P(%s),P(%s),e)}"
# id, bars, date, sky, speed, set-up, camera, part, caption, line under it
S = [
 ('open',    2,   '2027,5,12,6,20,0',   'clear', 1, SEA % .6 + "__step(900,false);", "look(mix(70,118,e),mix(-268,-20,e),mix(84,290,e),Math.PI+mix(-.6,.12,e),mix(1.42,1.15,e),mix(5,0,e))", '', None, None),
 ('clock',   3,   '2027,5,12,9,24,40',  'clear', 1.5, "__step(400,false);", "{const k=ramp((u-.05)/.75);look(mix(147,126,k),mix(80,78,k),mix(27,82,k),mix(-.95,-.3,k),mix(1.33,.86,k),mix(3.2,0,k))}", 'The idea', 'The people are the clock', '140 residents walk out and spell every minute'),
 ('train',   3,   '2027,5,12,9,50,0',   'clear', 1, RUN % "t.kind==='pass'&&t.cars[0].x<-8&&t.cars[0].z>14&&t.cars[0].z<50", BESIDE % (0, 'mix(15,11,e),mix(2.4,3.2,e),mix(-8,-5.2,e)', 'mix(15,11,e),mix(2.4,3.2,e),mix(-8,-5.2,e)', 'mix(0,-2,e),2.1,0', 'mix(0,-2,e),2.1,0'), 'Around the city', 'Steam trains all day', 'Ride in the cab, or catch the express at Central'),
 ('station', 4,   '2027,5,20,15,30,0',  'cloudy', 1, "Object.assign(cityClock.weather,{temp:17.4,wind:27,gust:41,windDeg:225,windX:.707,windZ:-.707});__step(900,false);", "fly([133.5,2.7,232],[131.6,2.3,230.4],[126.2,1.5,223.6],[126.2,1.5,223.6],e)", 'The weather', 'Live from your own garden', 'Connect a weather station, or use your local forecast'),
 ('rain',    2,   '2027,9,14,17,10,0',  'heavyrain', 1, "__step(1100,false);", "look(mix(129,126,e),mix(80,79,e),mix(17,23,e),mix(-.75,-.5,e),mix(1.24,1.17,e),1.2)", 'The weather', 'The weather you have is the weather here', 'Rain that wets the streets, snow that settles on every roof'),
 ('snow',    2,   '2027,0,19,16,24,30', 'heavysnow', 1, "cityFx.snowU.value=.9;cityFx.holdClock(true);__step(900,false);snapClock();", "cityFx.snowU.value=.9;look(125,77,mix(50,66,e),mix(-.45,-.22,e),mix(.98,.9,e))", 'The weather', 'The weather you have is the weather here', 'Rain that wets the streets, snow that settles on every roof'),
 ('tide',    3,   '2027,6,10,10,24,0',  'clear', 6.2 * 3600, "window.__range=6.4;__step(500,false);NOBOATS;(cityClock.clouds||[]).forEach(c=>c.m.traverse(o=>o.layers.set(5)));", "window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=(()=>{const d=new Date(),h=d.getHours()+d.getMinutes()/60+d.getSeconds()/3600;return Math.cos(Math.PI*(h-10.4)/6.2)})();look(mix(120,132,e),mix(-104,-112,e),mix(96,104,e),mix(-.5,-.2,e),mix(1.2,1.13,e),1)", 'The coast', 'Your own local tides', 'The sea goes out past the pier and comes back'),
 ('storm',   3,   '2027,9,20,11,10,0',  'thunder', 1, SEA % .35 + "{const q=document.querySelector('#seaSel');q.value='storm';q.onchange({target:q})}cityClock.SEA.set=false;__step(900,false);", "fly([16,9,-322],[30,7,-312],[58,1,-296],[60,1,-296],e)", 'The coast', 'Seas that follow the wind', 'Waves and spray from your nearest coast'),
 ('folk',    3,   '2027,8,17,15,20,0',  'clear', 1, SEA % .5 + "__step(700,false);{const R=n=>cityClock.REGULARS.find(h=>h.name.startsWith(n)),at=(n,i,x,z,t)=>{const h=R(n);h.i=i;h.x=x??h.stops[i][0];h.z=z??h.stops[i][1];h.t=t};at('Jory',0,null,null,60);R('Isolde').stops[3][0]=26.5;R('Isolde').stops[3][4]=3.7;at('Isolde',3,26.5,null,60);at('Silas',0,null,null,60);at('Bess',3,27.9,-113.5,1)}__step(12,false);", "fly([23.0,1.8,-103.8],[23.7,2.0,-110.6],[26.4,1.4,-107.4],[26.9,1.3,-114.6],e)", 'The people', 'Everyone has a trade', 'A miller, bakers, fishermen, two lighthouse keepers'),
 ('sunset',  3,   '2027,8,17,18,50,0',  'clear', 72 * 60, SEA % .75 + "Object.defineProperty(cityClock.FERRY,'run',{get:()=>false,set(){}});__step(900,false);", "fly([49,6.5,-139],[43,8.5,-141],[8,2.5,-116],[8,3.5,-114],e)", 'The light', 'Sunset, and the lamps come on', 'At the real time, wherever you are'),
 ('stars',   4,   '2026,10,16,18,30,0', 'clear', 1, "cityClock.camera.fov=60;cityClock.camera.updateProjectionMatrix();__step(700,false);", "if(k0(u,.2)||k0(u,.55)||k0(u,.8))cityClock.meteor({ra:58,de:22});cityClock.prefs.lines=u>.45;fly([118,13,-24],[120,16,-16],[112,31,60],[108,46,60],e)", 'The sky', 'The real stars tonight', 'With the real moon, planets and meteor showers'),
 ('end',     0,   '2027,5,12,22,24,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "{const k=ramp(u*1.02);look(mix(121,122,k),mix(78,52,k),13*Math.pow(17,k),mix(-.5,-.4,k),mix(1.36,1.1,k),mix(.8,0,k))}", '', None, None),
]
T = film.timeline([s[:2] for s in S]); PLAN = [(s[0], 0, T[s[0]][1]) for s in S]
HALF = "{const h=cityClock.sun.shadow;h.autoUpdate=false;window.__n=(window.__n||0)+1;if(__n%2)h.needsUpdate=true;const Q=cityClock.REFL;if(Q&&Q.k>0)Q.k=1}"   # shadows are redrawn every other frame: a third quicker, and it does not show
S = [tuple(q.replace('NOBOATS', NOB) if isinstance(q, str) else q for q in s) for s in S]
film.SHOTS = [(s[0], s[1], s[2], s[3], s[4] if s[4] < 100 else s[4] * film.FPS / (T[s[0]][1] - 1), FLY + s[5], HALF + s[6], None, None) for s in S]
film.FILM, film.OWN = T, set()
film.SEASONS = {k: '' for k in ('rain', 'snow')}                 # these two share one caption
WORDS = [(s[0], s[7], s[8], s[9]) for s in S]; SMALL = 'Version 2 for iPhone, iPad and Mac'
_overlay = film.overlay   # the last title
film.overlay = lambda st, w, h, body: _overlay(st, w, h, body if '<small>' not in body else f'<div class=m><h1 style="font-size:122px;line-height:1.06">A City Driven by<br><b>Real World Data</b></h1><p>City Clock 3D</p><small>{SMALL}</small></div>')

def card():
    """The weather instruments, as a weather station fills them, for the station shot."""
    st = Stage(); s = [x for x in S if x[0] == 'station'][0]; g = st.open(s[2], (1500, 900), 2, '', s[3])
    g.add_style_tag(content="html,body{background:transparent!important}body>*:not(#wxp){visibility:hidden!important}#wxp{backdrop-filter:none!important;-webkit-backdrop-filter:none!important;box-shadow:none!important;background:rgba(250,246,240,.94)!important;max-height:none!important;overflow:hidden!important}.pclose,#wxp .say,#wxp .say+.src{display:none!important}")
    g.evaluate("""()=>{const C=cityClock,X=__x,t=17.4,w=27,now=Date.now();document.getElementById('c').style.display='none';X.place('Your garden');X.prefs.seaAt={key:'x',at:null};
      const L=[...Array(100)].map((_,i)=>({t:now-(99-i)*9e5,temp:t-5+5*Math.sin(i/99*1.7),wind:w*.7+5*Math.sin(i/7),gust:w*1.2+6*Math.sin(i/7),pres:1016-i*.04,rain:0}));
      Object.assign(C.weather,{live:true,temp:t,wind:w,gust:41,windDeg:225});C.weather.obs={src:'station',at:now-3e4,temp:t,feels:t-1.2,dew:t-6,hum:64,wind:w,gust:41,gustMax:52,dir:225,pres:1012.1,trend:-.9,rate:0,rain:1.8,uv:4,solar:412,cloud:55,hi:18.5,lo:11.1,today:true,hist:L};X.prefs.pws={id:'IGARDEN51',key:'x'};X.draw();X.open(true)}""")
    g.evaluate("__step(4,false,50);cityClock.weather.live=true;__x.draw()"); g.locator('#wxp').screenshot(path=f'{film.WORK}/station-card.png', omit_background=True); print(g.errs); st.close()

def extra():
    """Slides that card in beside the station."""
    import cv2, numpy as np
    a = cv2.imread(f'{film.WORK}/station-card.png', cv2.IMREAD_UNCHANGED)[:1420]; r = 28   # the instruments and the sky; the charts below would be too small to read
    c = np.zeros((r, r), np.uint8); cv2.circle(c, (r - 1, 0), r - 1, 255, -1, cv2.LINE_AA); a[-r:, :r, 3] = np.minimum(a[-r:, :r, 3], c); a[-r:, -r:, 3] = np.minimum(a[-r:, -r:, 3], c[:, ::-1]); k = min(.95, 860 / a.shape[0]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); m = 40
    a = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); sh = cv2.GaussianBlur(np.roll(a[:, :, 3], 8, 0), (0, 0), 13).astype(np.float32) * .42; al = a[:, :, 3].astype(np.float32) / 255
    oa = al + sh / 255 * (1 - al); col = (a[:, :, :3].astype(np.float32) * (al / np.maximum(oa, 1e-4))[:, :, None]).astype(np.uint8); oa = (oa * 255).astype(np.uint8); h, w = oa.shape
    def f(shot, j, n, im):
        if shot != 'station': return im
        e = film.ramp((j - 12) / 22); o = e * film.ramp((n - j - 5) / 12)
        if o <= 0: return im
        x, y = 1920 - w - 50, (1080 - h) // 2 + round(46 * (1 - e)); y0, y1 = max(0, y), min(1080, y + h); im[y0:y1, x:x + w] = film.lay(im[y0:y1, x:x + w], (col[y0 - y:y1 - y], oa[y0 - y:y1 - y]), o); return im
    return f

if __name__ == '__main__':
    what, args = (sys.argv[1] if len(sys.argv) > 1 else 'stills'), sys.argv[2:]; os.makedirs(film.WORK, exist_ok=True)
    if what == 'stills': film.stills(args)
    elif what == 'render': film.render(args)
    elif what == 'card': card()
    elif what == 'sound':
        sys.argv = [sys.argv[0], args[0]]; q = importlib.util.spec_from_file_location('score', os.path.join(HERE, 'film-score.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m)
        m.SEASIDE = True; m.score(PLAN, f'{film.WORK}/film.wav')
    elif what in ('check', 'cut'):
        st = Stage(); total = sum(p[2] for p in PLAN); mid = set(); f = 0
        for p in PLAN: mid.add(f + p[2] // 2); f += p[2]
        film.EXTRA = extra()
        if what == 'check': film.cut('showcase', 1920, 1080, PLAN, '', f'{film.WORK}/check', st, mid | {20, total - 60}, words=WORDS, small=SMALL)
        else: film.cut('showcase', 1920, 1080, PLAN, f'{film.WORK}/film.wav', args[0], st, words=WORDS, small=SMALL)
        st.close()
