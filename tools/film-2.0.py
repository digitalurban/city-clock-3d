"""The showcase film for Version 2 (Build 76 on), filmed in High quality, cut to the longer "Model City" (1:18).

    python3 tools/film-2.0.py stills [shot ...]   three stills from each shot: /tmp/film76/stills.jpg
    python3 tools/film-2.0.py render [shot ...]   every frame; picks up where it left off
    python3 tools/film-2.0.py sound SONG          the song with the city's and the sea's sounds under it
    python3 tools/film-2.0.py check | cut OUT     stills from the finished cut, or the film

The song: a beat lasts 0.5322 s and four make a bar; bar 0 falls at 0.19 s. It changes at bars 8, 12, 14, 16, 20, 22, 25, 27 and 32, and so does the film.
"""
import importlib.util, os, sys, runpy
os.environ.setdefault('WORK', '/tmp/film76')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film
from stage import Stage
F0 = {s[0]: s for s in film.SHOTS}
film.QUERY = '&hq=1'
film.BAR0, film.BAR, film.LENGTH, film.H = .19, 2.1288, 78.36, 1080
# fly(from, to, looking from, looking to, how far through): a straight, eased move
FLY = "window.fly=(p,q,a,b,k)=>{const C=cityClock,m=(u,v)=>u.map((x,i)=>x+(v[i]-x)*k),P=m(p,q),T=m(a,b);C.camera.position.set(...P);C.controls.target.set(...T);C.camera.lookAt(...T)};cityClock.scene.traverse(o=>{if(o.isSprite&&o.scale.x>o.scale.y*1.5)o.layers.set(5)});"   # and no place names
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
 ('isle',    2,   '2027,5,12,11,35,37', 'clear', 1.2, SEA % .75 + "__step(700,false);", "fly([74,7,-226],[82,5.5,-231],[74,2,-268],[78,2,-268],e)", 'The coast', 'An island in the bay', 'The ferry calls when the tide and weather allow'),
 ('storm',   2,   '2027,9,20,11,10,0',  'thunder', 1, SEA % .35 + "{const q=document.querySelector('#seaSel');q.value='storm';q.onchange({target:q})}cityClock.SEA.set=false;__step(900,false);", "fly([16,9,-322],[24,7,-316],[58,1,-296],[58,1,-296],e)", 'The coast', 'Seas that follow the forecast', 'Waves, wind and spray, live from your own coast'),
 ('train',   2,   '2027,5,12,15,20,0',  'clear', 1, "window.X=cityClock.trains[3];(()=>{for(let i=0;i<9000&&!(X.dir>0&&!X.hid&&!X.called&&X.nextD<11);i++)__step(1,false,50)})();", "fly([164,8.5,190],[157.5,5.6,186],[132,2.5,170],[138,2.2,171],e)", 'Around the city', 'A grand Central Station', 'Two platforms, a footbridge and an express to catch'),
 ('mill',    2,   '2027,5,20,15,30,0',  'clear', 1, "__step(900,false);", "fly([57,5,-23],[48,9.5,-19],[39,2.2,-42],[36,5,-42],e)", 'The countryside', 'A windmill at work', 'It turns to the live wind and grinds the corn'),
 ('harvest', 1,   *F0['harvest'][2:7], 'The countryside', 'Fields that follow the year', 'Lambs in spring, combines in August'),
 ('board',   1,   '2027,5,16,14,40,20', 'clear', 1.6, "(()=>{for(let i=0;i<7000;i++){const t=cityClock.trains.find(t=>t.kind==='pass'&&t.state==='dwell'&&t.at.key==='central'&&t.doors);if(t&&t.t<18){window.t=t;break}__step(1,false,50)}__step(104,false,50)})();", "{const q=t.cars[4].x;fly([q-7.6,2.5,162.9],[q-6.2,2.2,163.1],[q+3,1.2,164.9],[q+3.6,1.2,165],e)}", 'Around the city', 'All aboard', 'Everyone has somewhere to go'),
 ('inside',  1,   '2027,5,14,14,20,0',  'clear', 1, "__step(300,false);window.Q=cityClock.ROOMS.clocks;Q.g.visible=true;", "Q.tick();{const x=Q.x;fly([x+.2,-298.72,2.5],[x-.5,-298.7,1.5],[x,-298.5,-3],[x+.1,-298.55,-3],e)}", 'Explore on foot', 'Now step inside', 'The pub, the shops, the pier and the lighthouse'),
 ('yacht',   1,   '2027,5,5,11,10,0',   'clear', 1, SEA % .7 + "__step(900,false,50);window.Y=null;for(let i=0;i<2600&&!Y;i++){__step(1,false,50);Y=cityClock.fleet.find(b=>b.rigY&&b.rigY.kiteK>.99&&b.at==='out')}window.Y=Y||cityClock.fleet[0];", "{const c=Math.cos(Y.hd),s=Math.sin(Y.hd),P=(l,h,o)=>[Y.x+c*l+s*o,h,Y.z-s*l+c*o];fly(P(9,3.2,11.5),P(6.5,2.6,10.5),P(.4,2.9,0),P(.4,2.8,0),e)}", 'The coast', 'Sails that feel the wind', 'Every yacht trims to the live breeze'),
 ('bus',     1,   '2027,5,14,8,50,0',   'clear', 1, "__step(900,false);{let b=null;for(let i=0;i<900&&!b;i++){b=cityClock.buses.find(c=>c.active&&c.v>2&&c.bus.seats.filter(Boolean).length>3);__step(4,false)}window.C0=b||cityClock.buses[0]}", RIDE % ('9.5,2.6,1.9', '7.6,2.9,2.5', '0,1.35,.2', '-.6,1.35,.2'), 'Around the city', 'Buses to catch', 'With stops, queues and a timetable'),
 ('deck',    1,   '2027,5,14,12,40,0',  'clear', 1.3, "__step(600,false);{let b=null;for(let i=0;i<1500&&!b;i++){b=cityClock.buses.find(c=>c.active&&c.v>2.4&&!c.turn&&c.s<9);__step(2,false,50)}window.B=b;delete window.__cine;cityClock.startDriving({kind:'car',ref:b},0);__step(16,false,50)}", "", 'Around the city', 'Ride on the top deck', 'The best seat in town'),
 ('sun',    .75,  '2027,5,16,12,10,0',  'clear', 1, "__step(500,false);", "u=u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('rain',   .75,  '2027,9,14,12,10,0',  'heavyrain', 1, "__step(900,false);", "u=.25+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('fog',    .75,  '2027,10,9,12,10,0',  'fog', 1, "__step(900,false);", "u=.5+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('snow',   .75,  '2027,0,19,12,10,0',  'heavysnow', 1, "cityFx.snowU.value=.9;__step(700,false);", "cityFx.snowU.value=.9;u=.75+u*.25;" + SKY, 'The weather', 'Your sky, live', 'Sun, rain, fog or snow, from where you are'),
 ('station', 2,   '2027,5,20,15,30,0',  'cloudy', 1, "Object.assign(cityClock.weather,{temp:17.4,wind:27,gust:41,windDeg:225,windX:.707,windZ:-.707});__step(900,false);", "fly([133.5,2.7,232],[131.6,2.3,230.4],[126.2,1.5,223.6],[126.2,1.5,223.6],e)", 'The weather', 'Your own weather station', 'Connect it, and the city lives in your garden’s weather'),
 ('flock',   1.5, '2027,0,22,16,22,0',  'clear', 1, SEA % .3 + "__step(900,false);", "fly([160,6,-68],[152,7,-64],[108,22,-170],[108,24,-170],e)", 'Wildlife', 'Starlings at dusk', 'They gather over the pier before dark'),
 ('inn',     1,   '2027,8,17,19,24,0',  'clear', 1, SEA % .8 + "__step(4500,false,50);", "fly([74.5,1.9,-273.2],[76.8,1.8,-275.6],[80.6,1.9,-284],[80.6,1.8,-284],e)", 'After dark', 'An evening on the island', 'Take the ferry to the Tern Inn'),
 ('coach',   1,   '2027,9,20,19,50,0',  'clear', 1, "__step(600,false);" + RUN % "t.cars[0].z>150&&t.cars[0].x>60&&t.cars[0].x<190", BESIDE % (2, '3.6,2.6,5.6', '2.4,2.7,6.2', '0,1.7,0', '0,1.7,0'), 'After dark', 'The last train home', 'Lamplit, with a seat by the window'),
 ('light',   1.5, '2027,6,10,22,10,0',  'clear', 1, SEA % .4 + "__step(500,false);for(let i=0;i<700;i++){const t=performance.now()/1000%30;if(t>7.7&&t<7.9)break;__step(1,false)}", "look(mix(268,274,e),-126,mix(70,58,e),mix(-.86,-.62,e),1.4,14)", 'After dark', 'A light to guide them in', 'It sweeps the bay until dawn'),
 ('end',     0,   '2027,5,12,22,24,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(mix(126,120,e),mix(77,40,e),mix(76,250,e),mix(-.2,-.46,e),mix(.86,1.22,e),0)", '', None, None),
]
T = film.timeline([s[:2] for s in S]); PLAN = [(s[0], 0, T[s[0]][1]) for s in S]
HALF = "{const h=cityClock.sun.shadow;h.autoUpdate=false;window.__n=(window.__n||0)+1;if(__n%2)h.needsUpdate=true}"   # shadows are redrawn every other frame: a third quicker, and it does not show
film.SHOTS = [(s[0], s[1], s[2], s[3], s[4] if s[4] < 100 else s[4] * film.FPS / (T[s[0]][1] - 1), FLY + s[5], HALF + s[6], None, None) for s in S]
film.FILM, film.OWN = T, set()
film.SEASONS = {k: '' for k in ('sun', 'rain', 'fog', 'snow')}                 # these four share one caption and quicker fades
WORDS = [(s[0], s[7], s[8], s[9]) for s in S]; SMALL = 'Version 2 for iPhone, iPad and Mac'

if __name__ == '__main__':
    what, args = (sys.argv[1] if len(sys.argv) > 1 else 'stills'), sys.argv[2:]; os.makedirs(film.WORK, exist_ok=True)
    if what == 'stills': film.stills(args)
    elif what == 'render': film.render(args)
    elif what == 'sound':
        sys.argv = [sys.argv[0], args[0]]; q = importlib.util.spec_from_file_location('score', os.path.join(HERE, 'film-score.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m)
        m.SEASIDE = True; m.score(PLAN, f'{film.WORK}/film.wav')
    elif what in ('check', 'cut'):
        st = Stage(); total = sum(p[2] for p in PLAN); mid = set(); f = 0
        for p in PLAN: mid.add(f + p[2] // 2); f += p[2]
        if what == 'check': film.cut('showcase', 1920, 1080, PLAN, '', f'{film.WORK}/check', st, mid | {20, total - 60}, words=WORDS, small=SMALL)
        else: film.cut('showcase', 1920, 1080, PLAN, f'{film.WORK}/film.wav', args[0], st, words=WORDS, small=SMALL)
        st.close()
