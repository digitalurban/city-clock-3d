"""App Store screenshots: ten scenes, framed with a headline, at the exact sizes App Store Connect asks for.

    python3 tools/store-shots.py                      -> app/screens/store-2.2/{iphone,ipad,mac}-1..10.jpg
    python3 tools/store-shots.py --draft ipad 3 5     -> quick half-size drafts of just those, in /tmp/store-draft
"""
import base64, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Stage, ROOT

# device: final size, page size for the city (CSS px) at 2x, frame corner radius
DEVICES = {'iphone': ((2868, 1320), (1130, 520), 46), 'ipad': ((2752, 2064), (1120, 840), 40), 'mac': ((2880, 1800), (1200, 750), 26)}
area = lambda a: f"""document.querySelector('#areas [data-a="{a}"]').click();__step(60,false);"""
# name, headline, line under it, night frame?, date, weather, query, what to do, camera (k is how far to stand back on this device)
SCENES = [
 ('clock', 'The city tells the time', 'Every minute, 140 residents walk out and spell it', 0, '2027,5,12,9,24,30', 'clear', (16, 12, 240),
  "cityFx.holdClock(true);__step(900,false);snapClock();__step(2,false);", "look(126,78,74*k,-0.28,0.84)", ''),
 ('tide', 'Your coast’s own tides', 'The sea goes out past the pier, then comes back', 0, '2027,6,17,14,54,0', 'clear', (20, 12, 230),
  "__step(900,false);", "look(k<.95?96:k>1.1?116:108,-108,(k>1.1?104:88)*k,-0.4,1.14,1)", 'tide'),
 ('station', 'Your own weather station', 'Or the local forecast: live wind turns the sails', 0, '2027,6,20,15,30,0', 'cloudy', (17.4, 27, 225),
  "__step(900,false);", "look(cityClock.MILL.x-(k<.95?13:8),cityClock.MILL.z+3,(k>1.1?50:46)*k,-.5,1.3,7)", 'wx'),
 ('light', 'A light to guide boats home', 'The beam sweeps the sea from dusk until dawn', 1, '2027,6,10,21,34,0', 'clear', (14, 9, 240),
  "__step(500,false);window.__cine=()=>{};for(let i=0;i<700;i++){const t=performance.now()/1000%30;if(t>16.2&&t<16.4)break;__step(1,false)}", "look(271,-126,(k>1.1?64:62)*k,-0.72,1.4,14)", ''),
 ('snow', 'Whatever your sky is doing', 'Your weather is our weather: sun, rain, fog and snow', 0, '2027,0,19,11,59,30', 'heavysnow', (-1, 15, 40),
  "cityFx.snowU.value=.9;cityFx.holdClock(true);__step(900,false);snapClock();cityFx.snowU.value=.9;__step(2,false);", "look(125,76,84*k,-0.3,0.86)", ''),
 ('folk', 'Everyone has a trade', 'Meet the miller, the bakers and the fishermen on the quay', 0, '2027,8,17,15,20,0', 'clear', (19, 12, 240),
  "window.__cine=()=>{};__step(700,false);{const R=n=>cityClock.REGULARS.find(h=>h.name.startsWith(n)),at=(n,i,x,z,t)=>{const h=R(n);h.i=i;h.x=x??h.stops[i][0];h.z=z??h.stops[i][1];h.t=t};at('Jory',0,null,null,60);R('Isolde').stops[3][0]=26.5;R('Isolde').stops[3][4]=3.7;at('Isolde',3,26.5,null,60);at('Silas',0,null,null,60);at('Bess',3,27.9,-113.5,1)}__step(12,false);",
  "look(26.2,-107.6,5.6*k,-.756,1.4,1.25)", ''),
 ('inside', 'Someone behind every counter', 'Shops and kiosks open, serve and close on time', 0, '2027,5,14,12,40,0', 'clear', (18, 12, 240),
  "__step(700,false);window.__cine=()=>{};", "{const V=cityClock.VENUES.find(v=>v.name==='Pizzeria');look(V.x+2.2,V.z+.1,k>1.1?8.2:k<.9?6.2:7.2,Math.PI/2-.3,1.36,1.42)}", ''),
 ('paper', 'News from your own city', 'The City Chronicle, written from what really happened', 0, '2027,6,17,14,20,0', 'clear', (22, 10, 240),
  "__step(780,false);document.getElementById('newsBtn').click();__step(30,true);", "look(126,76,62*k,.35,1.02,1)", ''),
 ('night', 'Night falls when yours does', 'Real sun and moon, lamplight and candlelit cafés', 1, '2026,9,17,20,24,30', 'clear', (13, 7, 240),
  "cityFx.holdClock(true);__step(900,false);snapClock();__step(2,false);", "look(126,76,82*k,0.26,0.9)", ''),
 ('farm', 'Farms that follow the seasons', 'Ploughing, sowing, lambs and harvest, month by month', 0, '2027,7,17,16,20,0', 'clear', (23, 11, 240),
  "__step(500,false);window.__m=cityClock.farmMachines.filter(m=>m.F).sort((a,b)=>/wheat|barley|corn/.test(b.F.crop)-/wheat|barley|corn/.test(a.F.crop))[0];", "{const m=window.__m;look(m.x+2,m.z-4,34*k,0.45,1.14,1)}", ''),
 # new in 2.2
 ('viaduct', 'Country beyond the city', 'Steam trains cross the viaduct at Withy Vale', 0, '2027,5,16,11,20,0', 'clear', (18, 9, 240),
  "window.__cine=()=>{};look(500,165,60,.75,1.42,9);for(let i=0;i<9000;i++){if(cityClock.mainTurn.some(T=>!T.hid&&T.cars.length>3&&Math.abs(T.cars[0].x-500)<6))break;__step(1,false,100)}", "look(k<.95?497:k>1.1?491:498,165,(k>1.1?56:60)*k,.75,1.42,9)", ''),
 ('port', 'Ships in from the sea', 'Over the horizon, round the breakwater and alongside', 0, '2027,6,17,10,20,0', 'clear', (20, 10, 240),
  "window.__cine=()=>{};look(454,-112,74,-.52,1.15,3);__step(900,false);", "look(k<.95?451:452,-117,(k>1.1?50:52)*k,2.72,1.2,3)", ''),
 ('colliery', 'A pit village up the line', 'Coal leaves by rail and by canal', 0, '2027,8,14,17,20,0', 'clear', (17, 8, 240),
  "window.__cine=()=>{};look(126,346,80,.42,1.2,5);__step(1500,false);", "look(k>1.1?124:127,k>1.1?350:344,(k>1.1?72:76)*k,.42,1.22,5)", ''),
 ('reach', 'Life on the water', 'Houseboats, woodsmoke and a fire on the bank', 1, '2027,8,14,19,5,0', 'clear', (13, 3, 240),
  "window.__cine=()=>{};look(-10,368,40,2.72,1.2,1);__step(900,false);", "look(k<.95?-3:-2,368,(k>1.1?20:22)*k,2.3,1.25,1)", ''),
 ('lido', 'A day at the lido', 'Swimming, bowls and crazy golf along the front', 0, '2027,6,17,11,30,0', 'clear', (23, 7, 240),
  "window.__cine=()=>{};look(192,-88,40,2.75,1.1);__step(900,false);", "look(k<.95?189:191,-88,(k>1.1?33:35)*k,2.75,1.12,1)", ''),
]
# the set for 2.2, in the order they appear in the App Store (the first three show in search results)
ORDER = ['clock', 'viaduct', 'tide', 'port', 'snow', 'colliery', 'reach', 'lido', 'station', 'night']
# the readings on show are examples: high water 10:24, low water 16:36, a 6.4 m range, and each scene's own temperature and wind
TIDE = "window.__range=6.4;window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=(()=>{const d=new Date(),h=d.getHours()+d.getMinutes()/60;return Math.cos(Math.PI*(h-10.4)/6.2)})();"
READINGS = """([t,w,d,open])=>{const C=cityClock,X=__x,D=new Date(),day=new Date(D.getFullYear(),D.getMonth(),D.getDate()).getTime(),H=3600e3;
  X.place(open=='wx'?'Your garden':'Your coast');C.SEA.hist=[...Array(60)].map((_,i)=>({t:day+(i-10)*H,v:3.2*Math.cos(Math.PI*(i-10-10.4)/6.2)}));C.SEA.range=6.4;C.SEA.wave=.6;C.SEA.temp=17;X.prefs.seaAt={key:'51.51,-0.13',at:[51.51,-.13]};
  const hm=t=>{const q=new Date(Math.round(t/6e4)*6e4);return String(q.getHours()).padStart(2,'0')+':'+String(q.getMinutes()).padStart(2,'0')};C.SEA.tides=[-1,0,1,2,3,4,5].map(i=>{const t=day+(10.4+6.2*i)*H;return{t,hi:i%2==0,at:hm(t)}});
  const now=Date.now(),L=[...Array(100)].map((_,i)=>({t:now-(99-i)*9e5,temp:t-5+5*Math.sin(i/99*1.7),wind:w*.7+5*Math.sin(i/7),gust:w*1.3+7*Math.sin(i/7),pres:1016-i*.04,rain:0}));
  Object.assign(C.weather,{live:true,temp:t,wind:w,gust:w*1.6,windDeg:d});if(open=='wx'){C.weather.obs={src:'station',at:now-3e4,temp:t,feels:t-1.2,dew:t-6,hum:64,wind:w,gust:w*1.5,gustMax:w*1.9,dir:d,pres:1012.1,trend:-.9,rate:0,rain:1.8,uv:4,solar:412,cloud:55,hi:t+1.1,lo:t-6.3,today:true,hist:L};X.prefs.pws={id:'MYGARDEN1',key:'x'}}
  if(open)X.open(open=='wx'?true:'tide');X.draw()}"""
STAND_BACK = {'iphone': 0.88, 'ipad': 1.12, 'mac': 1.0}

def card(shot, title, sub, night, size, radius):
    W, H = size; pad = round(H * 0.045); u = min(W / 2880, H / 1500)
    bg, ink, soft, edge = (('linear-gradient(180deg,#0f1730,#1b2440)', '#fff', '#f0c069', 'rgba(255,255,255,.28)') if night
                           else ('linear-gradient(180deg,#fdf6e9,#ecd9bd)', '#17120c', '#7a4c08', '#17120c'))
    return f"""<!doctype html><meta charset=utf-8><style>*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;background:{bg};font-family:Inter,'Inter Display',-apple-system,sans-serif;display:flex;flex-direction:column;align-items:center;overflow:hidden}}
    h1{{font-size:{104*u:.0f}px;font-weight:800;letter-spacing:-.032em;line-height:1.05;color:{ink};margin-top:{pad}px}}p{{font-size:{46*u:.0f}px;font-weight:600;letter-spacing:-.01em;color:{soft};margin:{pad*.28:.0f}px 0 {pad*.6:.0f}px}}
    .f{{flex:1;min-height:0;margin-bottom:{pad}px;border-radius:{radius*u*1.5:.0f}px;overflow:hidden;border:{5*u:.0f}px solid {edge};box-shadow:0 {26*u:.0f}px {70*u:.0f}px rgba(0,0,0,.34)}}img{{height:100%;display:block}}</style>
    <h1>{html.escape(title)}</h1><p>{html.escape(sub)}</p><div class=f><img src="data:image/jpeg;base64,{base64.b64encode(shot).decode()}"></div>"""

if __name__ == '__main__':
    args = sys.argv[1:]; draft = '--draft' in args
    devs = [a for a in args if a in DEVICES] or list(DEVICES); nums = [int(a) for a in args if a.isdigit()] or range(1, len(ORDER) + 1)
    out = '/tmp/store-draft' if draft else os.path.join(ROOT, 'app/screens/store-2.2'); os.makedirs(out, exist_ok=True)
    st = Stage()
    for i in nums:
        name, title, sub, night, date, wx, (temp, wind, wdir), do, cam, panel = next(q for q in SCENES if q[0] == ORDER[i - 1])
        g = st.open(date, DEVICES[devs[0]][1], 1 if draft else 2, '', wx)
        g.add_style_tag(content='#mini,#mini *,#wxp,#wxp *{transition:none!important}.pclose{display:none!important}')
        g.evaluate(TIDE + f'Object.assign(cityClock.weather,{{temp:{temp},wind:{wind},gust:{wind}*1.6,windDeg:{wdir},windX:-Math.sin({wdir}*Math.PI/180),windZ:Math.cos({wdir}*Math.PI/180)}});' + do + TIDE)
        for d in devs:
            size, page, r = DEVICES[d]
            g.set_viewport_size({'width': page[0], 'height': page[1]}); g.evaluate("dispatchEvent(new Event('resize'));__step(2,false)")
            if cam: g.evaluate(f"(k=>{{window.__cine=()=>{{}};{cam}}})({STAND_BACK[d]})")
            g.evaluate("__step(1,true);__step(1,true)")
            if cam: g.evaluate(f"(k=>{{window.__cine=()=>{{}};{cam}}})({STAND_BACK[d]});__step(1,true)")
            g.evaluate(READINGS, [temp, wind, wdir, panel])
            raw = g.screenshot(type='jpeg', quality=95, timeout=300000)
            f = st.b.new_page(viewport={'width': size[0], 'height': size[1]}); f.set_content(card(raw, title, sub, night, size, r)); f.wait_for_timeout(200)
            f.screenshot(path=f'{out}/{d}-{i}.jpg', type='jpeg', quality=70 if draft else 90, timeout=300000); f.close()
            print(d, i, name, g.errs, flush=True)
            if g.errs: raise SystemExit('that picture is not to be trusted')
        g.close()
    st.close()
