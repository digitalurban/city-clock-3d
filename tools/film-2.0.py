"""The showcase film for Version 2 (Build 83), filmed in High quality, cut to the longer "Model City" (1:18).

    python3 tools/film-2.0.py stills [shot ...]   three stills from each shot: /tmp/film84/stills.jpg
    python3 tools/film-2.0.py render [shot ...]   every frame; picks up where it left off
    python3 tools/film-2.0.py card                the weather station's readings, laid over its shot
    python3 tools/film-2.0.py sound SONG          the song with the city's and the sea's sounds under it
    python3 tools/film-2.0.py check | cut OUT     stills from the finished cut, or the film

The song: a beat lasts 0.5322 s and four make a bar; bar 0 falls at 0.19 s. It changes at bars 8, 12, 14, 16, 20, 22, 25, 27 and 32, and so does the film.
"""
import importlib.util, os, sys, runpy
os.environ.setdefault('WORK', '/tmp/film84')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film
from stage import Stage
F0 = {s[0]: s for s in film.SHOTS}
film.QUERY = '&hq=1'; film.FPS = 24   # as at the cinema
film.BAR0, film.BAR, film.LENGTH, film.H = .19, 2.1288, 78.36, 1080
# fly(from, to, looking from, looking to, how far through): a straight, eased move
FLY = "window.k0=(u,a)=>{const o=(window.__k0=window.__k0||{});if(u>=a&&!o[a]){o[a]=1;return true}return false};window.fly=(p,q,a,b,k)=>{const C=cityClock,m=(u,v)=>u.map((x,i)=>x+(v[i]-x)*k),P=m(p,q),T=m(a,b);C.camera.position.set(...P);C.controls.target.set(...T);C.camera.lookAt(...T)};cityClock.scene.traverse(o=>{if(o.isSprite&&o.scale.x>o.scale.y*1.5)o.layers.set(5)});"   # and no place names
SKY = "look(mix(141,139,u),mix(60,62,u),mix(43,36,u),mix(-.66,-.5,u),mix(1.1,1.13,u),3)"
SEA = "window.__range=5;window.__tide=%s;"
RUN = "for(let i=0;i<2500;i++){const t=cityClock.trains.find(t=>(t.kind!=='goods')&&t.state==='run'&&t.v>4&&%s);if(t){window.t=t;break}__step(4,false)}window.t=window.t||cityClock.trains[0];{const q=t.cars[0],A=q.g.rotation.y,s=[-Math.sin(A),-Math.cos(A)];window.K=Math.hypot(q.x+s[0]-128,q.z+s[1]-80)<Math.hypot(q.x-s[0]-128,q.z-s[1]-80)?1:-1}"
# beside a train: along it, up, and out to the side of the car
BESIDE = "{const q=t.cars[%d],A=q.g.rotation.y,f=[Math.cos(A),-Math.sin(A)],s=[f[1],-f[0]],P=(l,h,o)=>[q.x+f[0]*l+s[0]*K*o,h,q.z+f[1]*l+s[1]*K*o];fly(P(%s),P(%s),P(%s),P(%s),e)}"
RIDE = "{const c=C0,f=[Math.cos(c.rot),-Math.sin(c.rot)],s=[-f[1],f[0]],P=(l,h,o)=>[c.x+f[0]*l+s[0]*o,h,c.z+f[1]*l+s[1]*o];fly(P(%s),P(%s),P(%s),P(%s),e)}"
# id, bars, date, sky, speed, set-up, camera, part, caption, line under it
S = [
 ('open',    2,   '2027,5,12,6,20,0',   'clear', 1, SEA % .6 + "__step(900,false);", "look(mix(70,118,e),mix(-268,-20,e),mix(84,290,e),Math.PI+mix(-.6,.12,e),mix(1.42,1.15,e),mix(5,0,e))", '', None, None),
 ('clock',   3,   '2027,5,12,9,24,40',  'clear', 1.5, "__step(400,false);", "{const k=ramp((u-.05)/.75);look(mix(147,126,k),mix(80,78,k),mix(27,82,k),mix(-.95,-.3,k),mix(1.33,.86,k),mix(3.2,0,k))}", 'The idea', 'The people are the clock', '140 residents walk out and spell every minute'),
 ('tide',    3,   '2027,6,10,10,24,0',  'clear', 6.2 * 3600, "window.__range=6.4;__step(500,false);", "window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=(()=>{const d=new Date(),h=d.getHours()+d.getMinutes()/60+d.getSeconds()/3600;return Math.cos(Math.PI*(h-10.4)/6.2)})();look(mix(120,132,e),mix(-104,-112,e),mix(96,104,e),mix(-.5,-.2,e),mix(1.2,1.13,e),1)", 'The coast', 'Your own local tides', 'The sea goes out past the pier and comes back'),
 ('launch',  2,   '2027,5,12,11,20,0',  'clear', 1.15, SEA % .6 + "__step(300,false);cityClock.rescueCall('dinghy','film');(()=>{const R=cityClock.RESCUE;for(let i=0;i<900&&R.st!=='slip';i++)__step(1,false,50);__step(92,false,33)})();", "{const b=cityClock.RESCUE.boat;fly([190,6.4,-131],[194.5,2.7,-150],[212,b.y+1,b.z-1],[211,b.y+.7,b.z-2],e)}", 'The coast', 'The lifeboat launches', 'When the tide and the weather allow'),
 ('rescue',  2,   '2027,10,12,20,3,0',  'cloudy', 1, SEA % .6 + "__step(200,false);cityClock.rescueCall('yacht','film');(()=>{const R=cityClock.RESCUE,H=cityClock.HELI;R.call.x=150;R.call.z=-214;if(!H.job){R.call.air=true;cityClock.heliJob('rescue')}for(let i=0;i<3000&&!(H.st==='hover'&&H.w>.5);i++)__step(1,false,50)})();", "fly([130,3.0,-238],[133,4.0,-234],[150,6.1,-214],[150,5.6,-214],e)", 'The coast', 'A rescue after dark', 'With the coastguard helicopter overhead'),
 ('train',   2,   '2027,5,12,15,20,0',  'clear', 1, "window.X=cityClock.trains[3];(()=>{for(let i=0;i<9000&&!(X.dir>0&&!X.hid&&!X.called&&X.nextD<11);i++)__step(1,false,50)})();", "fly([164,8.5,190],[157.5,5.6,186],[132,2.5,170],[138,2.2,171],e)", 'Around the city', 'A grand Central Station', 'Two platforms, a footbridge and an express to catch'),
 ('mill',    1,   '2027,5,20,15,30,0',  'clear', 1, "__step(900,false);", "fly([57,5,-23],[48,9.5,-19],[39,2.2,-42],[36,5,-42],e)", 'The countryside', 'A windmill at work', 'It turns to the live wind and grinds the corn'),
 ('harvest', 1,   *F0['harvest'][2:7], 'The countryside', 'Fields that follow the year', 'Lambs in spring, combines in August'),
 ('village', 2,   '2027,5,12,18,20,0',  'clear', 1, "__step(900,false);", "fly([-181,25,-92],[-163,15,-70],[-116,3,0],[-112,4,8],e)", 'The countryside', 'A village up the river', 'Sixteen houses, an inn and a round-towered church'),
 ('inside',  1,   '2027,5,14,14,20,0',  'clear', 1, "__step(300,false);window.Q=cityClock.ROOMS.clocks;Q.g.visible=true;", "Q.tick();{const x=Q.x;fly([x+.2,-298.72,2.5],[x-.5,-298.7,1.5],[x,-298.5,-3],[x+.1,-298.55,-3],e)}", 'Explore on foot', 'Now step inside', 'The pub, the shops, the pier and the lighthouse'),
 ('mirror',  1,   '2027,5,12,20,14,0',  'clear', 1, SEA % .8 + "__step(900,false);window.__dof=.55;", "window.__focus=26;fly([-12.5,3.4,-133.5],[-8,3.9,-131.5],[6,1.2,-109.8],[7.5,1.2,-109.4],e)", 'How it looks', 'True reflections', 'In High quality, on the Mac'),
 ('deck',    1,   '2027,5,14,12,40,0',  'clear', 1.3, "__step(600,false);{let b=null;for(let i=0;i<1500&&!b;i++){b=cityClock.buses.find(c=>c.active&&c.v>2.4&&!c.turn&&c.s<9);__step(2,false,50)}window.B=b;delete window.__cine;cityClock.startDriving({kind:'car',ref:b},0);__step(16,false,50)}", "", 'Around the city', 'Ride on the top deck', 'The best seat in town'),
 ('storm',   1,   '2027,9,20,11,10,0',  'thunder', 1, SEA % .35 + "{const q=document.querySelector('#seaSel');q.value='storm';q.onchange({target:q})}cityClock.SEA.set=false;__step(900,false);", "fly([16,9,-322],[24,7,-316],[58,1,-296],[58,1,-296],e)", 'The coast', 'Seas that follow the forecast', 'Waves, wind and spray, live from your own coast'),
 ('sun',    .75,  '2027,5,16,12,10,0',  'clear', 1, "__step(500,false);", "u=u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('rain',   .75,  '2027,9,14,12,10,0',  'heavyrain', 1, "__step(900,false);", "u=.25+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('fog',    .75,  '2027,10,9,12,10,0',  'fog', 1, "__step(900,false);", "u=.5+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('snow',   .75,  '2027,0,19,12,10,0',  'heavysnow', 1, "cityFx.snowU.value=.9;__step(700,false);", "cityFx.snowU.value=.9;u=.75+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('station', 2,   '2027,5,20,15,30,0',  'cloudy', 1, "Object.assign(cityClock.weather,{temp:17.4,wind:27,gust:41,windDeg:225,windX:.707,windZ:-.707});__step(900,false);", "fly([133.5,2.7,232],[131.6,2.3,230.4],[126.2,1.5,223.6],[126.2,1.5,223.6],e)", 'The weather', 'Your own weather station', 'Connect it, and the city lives in your garden’s weather'),
 ('bow',     1,   '2027,5,12,19,10,0',  'clear', 1, "cityClock.camera.fov=58;cityClock.camera.updateProjectionMatrix();cityClock.SKYSHOW.try='bow';__step(900,false);", "fly([-36,26,34],[-28,31,40],[60,23,70],[60,24,70],e)", 'The sky', 'Rainbows after rain', 'Always opposite the real sun'),
 ('balloon', 2,   '2027,5,12,20,22,0',  'clear', 1.2, "cityClock.camera.fov=46;cityClock.camera.updateProjectionMatrix();cityClock.SKYSHOW.try='balloon';__step(1100,false);{const L=cityClock.BALLOONS.L;[[1,34,39,-14],[2,96,46,40],[3,70,34,66],[4,150,52,90]].forEach(([i,x,y,z])=>{const b=L[i];b.st='fly';b.k=1;b.x=x;b.y=y;b.z=z;b.alt=y;b.gone=false})}__step(20,false);", "fly([-14,38,-66],[-2,44,-50],[80,33,28],[86,37,34],e)", 'The sky', 'Balloons on calm evenings', 'Ride one over the town'),
 ('flock',   1, '2027,0,22,16,22,0',  'clear', 1, SEA % .3 + "__step(900,false);", "fly([160,6,-68],[152,7,-64],[108,22,-170],[108,24,-170],e)", 'Wildlife', 'Starlings at dusk', 'They gather over the pier before dark'),
 ('inn',     1,   '2027,8,17,19,24,0',  'clear', 1, SEA % .8 + "__step(4500,false,50);", "fly([74.5,1.9,-273.2],[76.8,1.8,-275.6],[80.6,1.9,-284],[80.6,1.8,-284],e)", 'After dark', 'An evening on the island', 'Take the ferry to the Tern Inn'),
 ('stars',   1.5, '2026,10,16,18,30,0',   'clear', 1, "cityClock.camera.fov=60;cityClock.camera.updateProjectionMatrix();__step(700,false);", "if(k0(u,.12)||k0(u,.55)||k0(u,.72))cityClock.meteor({ra:58,de:22});cityClock.prefs.lines=u>.42;fly([118,13,-24],[120,16,-16],[112,31,60],[108,46,60],e)", 'The sky', 'The real stars', 'And the real moon, planets and meteor showers'),
 ('aurora',  1.5, '2027,1,8,22,10,0',   'clear', 1.6, "cityClock.camera.fov=52;cityClock.camera.updateProjectionMatrix();cityClock.SKYSHOW.try='aurora';__step(1000,false);", "fly([194,20,-38],[203,25,-54],[236,33,-126],[240,37,-126],e)", 'The sky', 'Northern lights', 'When they are really forecast where you are'),
 ('end',     0,   '2027,5,12,22,24,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(mix(126,120,e),mix(77,40,e),mix(76,250,e),mix(-.2,-.46,e),mix(.86,1.22,e),0)", '', None, None),
]
T = film.timeline([s[:2] for s in S]); PLAN = [(s[0], 0, T[s[0]][1]) for s in S]
HALF = "{const h=cityClock.sun.shadow;h.autoUpdate=false;window.__n=(window.__n||0)+1;if(__n%2)h.needsUpdate=true;const Q=cityClock.REFL;if(Q&&Q.k>0)Q.k=1}"   # shadows are redrawn every other frame: a third quicker, and it does not show
film.SHOTS = [(s[0], s[1], s[2], s[3], s[4] if s[4] < 100 else s[4] * film.FPS / (T[s[0]][1] - 1), FLY + s[5], HALF + s[6], None, None) for s in S]
film.FILM, film.OWN = T, set()
film.SEASONS = {k: '' for k in ('sun', 'rain', 'fog', 'snow')}                 # these four share one caption and quicker fades
WORDS = [(s[0], s[7], s[8], s[9]) for s in S]; SMALL = 'Version 2 for iPhone, iPad and Mac'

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
