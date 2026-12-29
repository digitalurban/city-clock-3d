"""The YouTube Short for 2.0: 9 bars of "Model City", upright, 1080 x 1920.   python3 tools/short-2.0.py stills | render [shot ...] | cut SONG.mp3 OUT.mp4"""
import base64, html, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film; from stage import Stage
W, H, S, FPS, WORK = 405, 720, 1.6, 30, os.environ.get('WORK', '/tmp/sh'); BAR = film.BAR
FLY = "window.fly=(p,q,a,b,k)=>{const C=cityClock,m=(u,v)=>u.map((x,i)=>x+(v[i]-x)*k),P=m(p,q),T=m(a,b);C.camera.position.set(...P);C.controls.target.set(...T);C.camera.lookAt(...T)};cityClock.scene.traverse(o=>{if(o.isSprite&&o.scale.x>o.scale.y*1.5)o.layers.set(5)});"
HALF = "{const h=cityClock.sun.shadow;h.autoUpdate=false;window.__n=(window.__n||0)+1;if(__n%2)h.needsUpdate=true;const Q=cityClock.REFL;if(Q&&Q.k>0)Q.k=1}"   # shadows redrawn every other frame: a third quicker
SEA = "window.__range=5;window.__tide=%s;"
# id, bars, date, sky, speed, set-up, camera, caption
SHOTS = [
 ('hook', 2,   '2027,5,12,9,24,38', 'clear', 2.4, "__step(400,false);", "{const k=ramp((u-.04)/.72);look(mix(140,125.2,k),mix(80,77,k),mix(20,152,k),mix(-.7,0,k),mix(1.36,.62,k),mix(2,0,k))}", 'This clock is<br><b>made of people</b>'),
 ('snow', 1,   '2027,0,19,16,24,30', 'heavysnow', 1, "cityFx.snowU.value=.9;cityFx.holdClock(true);__step(900,false);snapClock();", "cityFx.snowU.value=.9;look(125,74,mix(138,152,e),mix(-.12,-.04,e),mix(.95,.88,e),0)", 'Your weather<br>is <b>its weather</b>'),
 ('train', 1,  '2027,5,12,15,20,0', 'clear', 1, "window.X=cityClock.trains[3];(()=>{for(let i=0;i<9000&&!(X.dir>0&&!X.hid&&!X.called&&X.nextD<6.5);i++)__step(1,false,50)})();", "fly([160,9,192],[154,6.5,188],[136,3,168],[139,2.6,170],e)", 'Trains to<br><b>catch</b>'),
 ('light', 1,  '2027,6,10,21,34,0', 'clear', 1.6, SEA % .5 + "__step(500,false);(()=>{for(let i=0;i<700;i++){const t=performance.now()/1000%30;if(t>14.4&&t<14.6)break;__step(1,false)}})();", "look(271,-126,mix(70,60,e),mix(-.8,-.66,e),1.41,mix(9,12,e))", 'Lamps lit at<br><b>your sunset</b>'),
 ('aurora', 1, '2027,1,8,22,10,0', 'clear', 1.6, "cityClock.camera.fov=62;cityClock.camera.updateProjectionMatrix();cityClock.SKYSHOW.try='aurora';__step(1000,false);", "fly([194,20,-38],[201,23,-50],[236,37,-126],[239,40,-126],e)", 'Your real<br><b>night sky</b>'),
 ('party', 1.5,'2027,5,13,7,29,30', 'clear', 1, "__step(300,false);cityParty(true);__step(700,false);", "look(124.8,mix(70,71,e),mix(24,33,e),mix(.32,.1,e),mix(1.22,1.1,e),2)", 'Set an alarm?<br><b>Street party</b>'),
 ('end', 1.5,  '2027,5,12,22,24,34', 'clear', 1, "cityFx.holdClock(true);__step(900,false);snapClock();", "look(125.2,mix(77,74,e),mix(146,178,e),0,mix(.6,.82,e),0)", None),
]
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
    st = Stage(); caps = {s[0]: over(st, f'<div class=g></div><h1>{s[7]}</h1>') for s in SHOTS if s[7]}; caps['end'] = over(st, '<div class=g></div><h1>City Clock <b>3D</b></h1><p class=p style="top:392px">Free in your browser<br>digitalurban.org</p>'); st.close()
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
