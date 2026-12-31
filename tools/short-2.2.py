"""The YouTube Short for 2.2: 15.5 bars of "Model City", upright, 1080 x 1920.   python3 tools/short-2.2.py stills | render [shot ...] | cut SONG.mp3 OUT.mp4"""
import base64, html, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film; from stage import Stage
W, H, S, FPS, WORK = 405, 720, 1.6, 30, os.environ.get('WORK', '/tmp/sh22'); BAR = film.BAR
FLY = "window.fly=(p,q,a,b,k)=>{const C=cityClock,m=(u,v)=>u.map((x,i)=>x+(v[i]-x)*k),P=m(p,q),T=m(a,b);C.camera.position.set(...P);C.controls.target.set(...T);C.camera.lookAt(...T)};cityClock.scene.traverse(o=>{if(o.isSprite&&o.scale.x>o.scale.y*1.5)o.layers.set(5)});"
HALF = "{const h=cityClock.sun.shadow;h.autoUpdate=false;window.__n=(window.__n||0)+1;if(__n%2)h.needsUpdate=true;const Q=cityClock.REFL;if(Q&&Q.k>0)Q.k=1}"   # shadows redrawn every other frame: a third quicker
TIDE = "window.__tide=cityClock.SEA.tide=cityClock.SEA.goalT=.9;"
AIR = "Object.assign(cityClock.weather,{wind:%s,windX:.8,windZ:-.5});"
# id, bars, date, sky, speed, set-up, camera, caption
SHOTS = [
 ('hook', 2,    '2027,6,14,10,20,0', 'clear', 2.4, AIR % 8 + "(()=>{const b=cityClock.boats[3],B=cityClock.CBR[4];b.s=118;b.dir=-1;b.off=-.95;b.state='cruise';look(199,97,20,0,1.2,1);for(let i=0;i<800;i++){__step(1,false,50);if(B.up>.01)break}})();", "{const z=cityClock.boats[3].s;fly([200.4,8.2,z+15.5],[199.9,6,z+12.5],[198.9,.4,z-6],[198.9,.9,z-8],e)}", 'New in 2.2:<br><b>bridges lift</b>'),
 ('ship', 1.5,  '2027,5,16,10,30,0', 'clear', 3, AIR % 8 + TIDE + "cityClock.PORTSHIPS.set(222-36);look(454,-112,74,-.52,1.15,3);__step(500,false);", TIDE + "look(mix(452,451,e),mix(-128,-124,e),mix(44,38,e),mix(2.5,2.72,e),mix(1.24,1.2,e),6)", 'Ships in<br>from <b>the sea</b>'),
 ('cargo', 1.5, '2027,5,16,10,30,0', 'clear', 1.6, AIR % 8 + TIDE + "cityClock.PORTSHIPS.set(272);look(455,-114,30,2.4,1.1,3);for(let i=0;i<3000;i++){__step(1,false,50);const Q=cityClock.FREIGHT.Q;if(Q.ph==='rise'&&Q.len<7)break}", TIDE + "{const Q=cityClock.FREIGHT.Q,x=Q.x-11.4*Math.sin(Q.ang),z=-113.2-11.4*Math.cos(Q.ang),y=14.8-Q.len-1;window.SX=window.SX==null?x:SX+(x-SX)*.06;window.SZ=window.SZ==null?z:SZ+(z-SZ)*.06;window.SY=window.SY==null?y:SY+(y-SY)*.06;look(SX-1,SZ,24,mix(2.35,2.6,e),1.12,SY*.7)}", 'Cargo<br><b>off the ship</b>'),
 ('road', 1,    '2027,5,16,10,30,0', 'clear', 1, AIR % 8 + "look(300,-44,30,.4,1.2,1);window.LV=cityClock.FREIGHT.LV[0];for(let i=0;i<9000;i++){__step(2,false,50);if(LV.off&&LV.off.s>LV.freight.H.dock&&LV.x<262&&LV.x>150&&LV.freight.crates.length)break}", "{const c=LV;look(c.x-1,c.z,mix(12.5,11,e),mix(-.75,-.5,e),1.02,1.4)}", 'on to<br><b>the lorry</b>'),
 ('mill', 1,    '2027,5,16,10,30,0', 'clear', 1, AIR % 8 + "look(494,195,22,.35,1.1,1);for(let i=0;i<4000;i++){__step(2,false,50);if(cityClock.VALE.lc>36)break}", "look(mix(492.4,493,e),194.6,mix(19,17,e),mix(.3,.48,e),1.18,3)", 'flour from<br><b>the mill</b>'),
 ('shop', 1,    '2027,5,16,11,30,0', 'clear', 1, AIR % 8 + "look(146,56,20,0,1.1,1);for(let i=0;i<9000;i++){__step(3,false,50);const c=cityClock.FREIGHT.LV.find(c=>c.goal==='fr:grocer'&&/Deliv/.test(c.status));if(c&&c.freight.crates.length>1)break}", "look(145.2,53.2,mix(11,10,e),mix(1.25,1.08,e),1.06,1.2)", 'to the<br><b>shop door</b>'),
 ('viaduct', 1, '2027,5,16,18,10,0', 'clear', 1, AIR % 9 + "look(500,165,60,.75,1.42,9);for(let i=0;i<9000;i++){if(cityClock.mainTurn.some(T=>!T.hid&&T.cars.length>3&&Math.abs(T.cars[0].x-503)<5))break;__step(1,false,100)}", "look(mix(499,497,e),164,mix(34,31,e),mix(.95,.85,e),1.5,13)", 'A viaduct<br><b>to cross</b>'),
 ('pit', 1,     '2027,8,14,17,20,0', 'clear', 1.5, AIR % 8 + "look(126,346,80,.42,1.2,5);__step(1500,false);", "look(124,346,mix(60,54,e),mix(.36,.48,e),1.22,12)", 'A pit village<br><b>up the line</b>'),
 ('turn', 1,    '2027,8,18,17,50,0', 'clear', 1.5, AIR % 6 + "look(-30,104,30,.6,1.2,1);(()=>{const Q=SHED47;for(let i=0;i<900;i++){__step(2,false,100);if(Q.job==='turn'&&Q.w>.2&&Q.to===2)break}__step(20,false,100)})();", "look(-33.4,102.5,mix(17,15,e),mix(.62,.82,e),mix(1.2,1.16,e),2.6)", 'Engines<br><b>to turn</b>'),
 ('reach', 1,   '2027,8,14,19,5,0',  'clear', 1, AIR % 3 + "look(-10,368,40,2.72,1.2,1);__step(900,false);", "look(-2,368,mix(21,19,e),mix(2.2,2.34,e),1.24,3)", 'Life on<br><b>the water</b>'),
 ('bins', 1,    '2027,5,16,8,40,0',   'clear', 1, AIR % 5 + "(()=>{const S=cityClock.STREETLIFE;look(130,60,70,.6,.7);for(let i=0;i<900;i++){__step(4,false,50);if(S.loaders.some(m=>m.st==='tip'&&m.t<.6)&&S.Q.tipped>1)break}const c=S.Q.car,e=S.Q.stops[S.Q.i].e;window.BV=[c.x-Math.cos(c.rot)*2.4,c.z+Math.sin(c.rot)*2.4,Math.atan2(-e.l.x*.55-e.d.x*.85,-e.l.z*.55-e.d.z*.85)]})();", "look(BV[0],BV[1],mix(9.5,8.6,e),BV[2]+mix(-.06,.1,e),1.12,1.5)", 'Even<br><b>bin day</b>'),
 ('clocks', 1,  '2027,5,14,14,20,0', 'clear', 1, "__step(300,false);{const q=cityClock.ROOMS.clocks;if(q._build)q._build()};window.Q=cityClock.ROOMS.clocks;Q.g.visible=true;", "Q.tick();{const x=Q.x;fly([x-.4,-298.5,2.6],[x-.2,-298.55,1.9],[x+.6,-298.3,-3],[x+.5,-298.3,-3],e)}", '60 clocks,<br><b>your time</b>'),
 ('end', 1.5,   '2027,5,12,20,52,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(125.2,mix(77,74,e),mix(146,172,e),0,mix(.6,.8,e),0)", None),
]
film.QUERY = os.environ.get('Q', '&hq=1')
film.SHOTS = [s[:7] for s in SHOTS]; film.SHOTS = [(a, b, c, d, v, FLY + p, HALF + q) for a, b, c, d, v, p, q in film.SHOTS]
f, T = 0, {}
for s in SHOTS: g = round(sum(x[1] for x in SHOTS[:SHOTS.index(s) + 1]) * BAR * FPS); T[s[0]] = (f, g - f); f = g
film.FILM = T; TOTAL = f

def render(only, st, which=None, out=WORK):
    for s in film.SHOTS:
        if only and s[0] not in only: continue
        d = f'{out}/{s[0]}'; os.makedirs(d, exist_ok=True); n = T[s[0]][1]; todo = {k for k in (which(n) if which else range(n)) if not os.path.exists(f'{d}/{k:04d}.jpg')}
        if todo: print(s[0], len(todo), flush=True); film.frames(st, s, (W, H), S, todo, d)

CSS = """*{margin:0;box-sizing:border-box}html,body{background:transparent}body{width:1080px;height:1920px;font-family:Inter,sans-serif;color:#fff;position:relative;overflow:hidden;text-align:center}
.g{position:absolute;inset:0 0 auto 0;height:820px;background:linear-gradient(180deg,rgba(10,12,24,.78),rgba(10,12,24,.55) 55%,rgba(10,12,24,0))}h1{position:absolute;left:60px;right:60px;top:236px;font-size:118px;font-weight:900;letter-spacing:-.045em;line-height:1.02;text-shadow:0 6px 34px rgba(0,0,0,.6)}b{color:#ffbf4f;font-weight:900}
.p{position:absolute;left:70px;right:70px;top:560px;font-size:50px;font-weight:700;line-height:1.3;text-shadow:0 3px 20px rgba(0,0,0,.7)}"""
def over(st, body):
    pg = st.b.new_page(viewport={'width': 1080, 'height': 1920}); pg.set_content(f'<style>{CSS}</style>{body}'); pg.wait_for_timeout(300)
    a = cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED); pg.close(); return a[:, :, :3], a[:, :, 3]

def cut(song, path):
    st = Stage(); caps = {s[0]: over(st, f'<div class=g></div><h1>{s[7]}</h1>') for s in SHOTS if s[7]}; caps['end'] = over(st, '<div class=g></div><h1>City Clock <b>3D</b></h1><p class=p style="top:392px">Version 2.2, out now<br>digitalurban.org</p>'); st.close()
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-ss', f'{film.BAR0 + 8 * BAR:.3f}', '-i', song, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', f'afade=t=in:d=0.05,afade=t=out:st={TOTAL / FPS - .9:.2f}:d=0.9,loudnorm=I=-14:TP=-1.2', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for s in SHOTS:
        n = T[s[0]][1]
        for k in range(n):
            im = cv2.resize(cv2.imread(f'{WORK}/{s[0]}/{k:04d}.jpg'), (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
            im = film.lay(im, caps[s[0]], 1 if s[0] == 'hook' and k < n - 8 else film.ramp((k + 1) / 7) * (1 if s[0] == 'end' else film.ramp((n - k) / 6))); enc.stdin.write(im.tobytes())
    enc.stdin.close()
    if enc.wait(): raise SystemExit('ffmpeg failed')
    print(path, round(TOTAL / FPS, 2), 's', round(os.path.getsize(path) / 1e6, 1), 'MB')

if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    if what == 'cut': cut(*rest); raise SystemExit
    st = Stage()
    if what == 'render': render(rest, st)
    else:
        render(rest, st, lambda n: [3, n // 2, n - 3], WORK + '/draft'); names = rest or [s[0] for s in SHOTS]
        cv2.imwrite(f'{WORK}/stills.jpg', np.hstack([np.vstack([cv2.resize(cv2.imread(f'{WORK}/draft/{a}/{k:04d}.jpg'), (270, 480)) for k in (3, T[a][1] // 2, T[a][1] - 3)]) for a in names]))
    st.close()
