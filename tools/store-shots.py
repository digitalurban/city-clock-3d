"""App Store screenshots: ten scenes, framed with a headline, at the exact sizes App Store Connect asks for.

    python3 tools/store-shots.py                      -> app/screens/store/{iphone,ipad,mac}-1..10.jpg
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
 ('clock', 'The city tells the time', 'Every minute, 140 residents walk out and spell it', 0, '2027,5,12,9,24,30', 'clear', '',
  "cityFx.holdClock(true);__step(900,false);snapClock();__step(2,false);", "look(126,78,74*k,-0.28,0.84)"),
 ('farm', 'Farms that follow the seasons', 'Ploughing, sowing, lambs and harvest, month by month', 0, '2027,7,17,16,20,0', 'clear', '',
  "__step(500,false);window.__m=cityClock.farmMachines.filter(m=>m.F).sort((a,b)=>/wheat|barley|corn/.test(b.F.crop)-/wheat|barley|corn/.test(a.F.crop))[0];", "{const m=window.__m;look(m.x+2,m.z-4,34*k,0.45,1.14,1)}"),
 ('mill', 'A windmill that turns to the wind', 'It grinds the corn, and lorries take the flour to the bakery', 0, '2027,6,20,15,30,0', 'clear', '',
  "__step(700,false);", "look(cityClock.MILL.x+3,cityClock.MILL.z+7,58*k,-0.4,1.3,7.5)"),
 ('fete', 'Something for every season', 'A summer fête, maypole dancing and a ploughing match', 0, '2027,6,17,14,20,0', 'clear', '',
  "__step(700,false);" + area('event'), "{const e=cityClock.EVENTS.fete;look(e.x+6,e.z-2,(k>1.1?60:54)*k,0.32,1.02,1)}"),
 ('night', 'Warm windows after dark', 'Real sun and moon, lamplight and candlelit cafés', 1, '2026,9,17,20,24,30', 'clear', '',
  "cityFx.holdClock(true);__step(900,false);snapClock();__step(2,false);", "look(126,76,82*k,0.26,0.9)"),
 ('inside', 'Look through the windows', 'Stocked shops, staff at work and people at home', 0, '2027,5,12,12,30,0', 'clear', '',
  "__step(700,false);window.__cine=()=>{};", "{const V=cityClock.VENUES.find(v=>v.name==='Flowers'),d=k>1.1?5.9:k<.9?4.3:5.2;look(V.x+.1,V.z-1.5,d,Math.PI-.14,1.43,1.42)}"),
 ('fire', 'Every street has a story', 'The fire engine turns out to real calls, and shops open on time', 0, '2027,4,12,11,10,0', 'clear', '',
  "cityFire();__step(88,false);",
  "{const F=cityClock.SHOPS.fire;look(F.x+F.out.x*1.5,F.z+F.out.z*1.5,24*k,Math.atan2(F.out.x,F.out.z)-.5,1.05,1.8)}"),
 ('snow', 'Your weather, in miniature', 'Live local conditions, with snow that settles on every roof', 0, '2027,0,19,11,59,30', 'heavysnow', '',
  "cityFx.snowU.value=.9;cityFx.holdClock(true);__step(900,false);snapClock();cityFx.snowU.value=.9;__step(2,false);", "look(125,76,84*k,-0.3,0.86)"),
 ('party', 'Wake up to a street party', 'Set an alarm and the bandstand rises in the square', 0, '2027,5,13,7,29,30', 'clear', '',
  "__step(300,false);cityParty(true);{const a=document.getElementById('alarmText');if(a)a.textContent='Alarm · 07:30'}__step(700,false);",
  "look(126,68,27*k,0.3,1.13,1.6)"),
 ('train', 'Steam trains all day long', 'Ride in the cab, follow anyone, or just let it run', 0, '2027,5,12,17,35,0', 'clear', '',
  "__step(600,false);for(let i=0;i<900;i++){const t=cityClock.trains.find(t=>t.kind!=='goods'&&t.state==='run'&&t.v>4&&t.cars[0].z>150&&t.cars[0].x>60&&t.cars[0].x<150);if(t){window.__t=t;break}__step(5,false)}",
  "{const t=window.__t||cityClock.trains[0],q=t.cars[0],l=t.cars[Math.min(2,t.cars.length-1)];look((q.x+l.x)/2,(q.z+l.z)/2-3,27*k,0.5,1.2,1.5)}"),
]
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
    devs = [a for a in args if a in DEVICES] or list(DEVICES); nums = [int(a) for a in args if a.isdigit()] or range(1, len(SCENES) + 1)
    out = '/tmp/store-draft' if draft else os.path.join(ROOT, 'app/screens/store'); os.makedirs(out, exist_ok=True)
    st = Stage()
    for i in nums:
        name, title, sub, night, date, wx, q, do, cam = SCENES[i - 1]
        g = st.open(date, DEVICES[devs[0]][1], 1 if draft else 2, q, wx)
        g.evaluate(do)
        for d in devs:
            size, page, r = DEVICES[d]
            g.set_viewport_size({'width': page[0], 'height': page[1]}); g.evaluate("dispatchEvent(new Event('resize'));__step(2,false)")
            if cam: g.evaluate(f"(k=>{{{cam}}})({STAND_BACK[d]})")
            g.evaluate("__step(1,true)")
            if cam: g.evaluate(f"(k=>{{{cam}}})({STAND_BACK[d]});__step(1,true)")
            raw = g.screenshot(type='jpeg', quality=95, timeout=300000)
            f = st.b.new_page(viewport={'width': size[0], 'height': size[1]}); f.set_content(card(raw, title, sub, night, size, r)); f.wait_for_timeout(200)
            f.screenshot(path=f'{out}/{d}-{i}.jpg', type='jpeg', quality=70 if draft else 90, timeout=300000); f.close()
            print(d, i, name, g.errs, flush=True)
            if g.errs: raise SystemExit('that picture is not to be trusted')
        g.close()
    st.close()
