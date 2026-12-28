"""Makes one self-contained page that films the shots of film-2.0-weather.py on a computer with a graphics chip, in High quality.

    python3 tools/film-page.py OUT.html [shot,shot]      needs esbuild on the path (or ESBUILD set)

Open it in Chrome, on a computer set to London time. It films every shot frame by frame and saves city-film.h264 (24 frames a second, no sound) in Downloads.
"""
import importlib.util, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
q = importlib.util.spec_from_file_location('fw', os.path.join(HERE, 'film-2.0-weather.py')); fw = importlib.util.module_from_spec(q); q.loader.exec_module(fw)
import film, stage
h = open(os.path.join(ROOT, 'index.html')).read().replace('composer.render(dt); }', 'window.__skip||composer.render(dt); }').replace('location.search', '"?gfx=high&hq=1"')
assert h.count('function watchPace(ms) {') == 1; h = h.replace('function watchPace(ms) {', 'function watchPace(ms) { return;')   # full quality throughout, however slow
for a, b in (('window.cityClock = { ', 'window.cityClock = { clouds, '), ('gl_PointSize = sz * pm;', 'gl_PointSize = sz * pm * 1.3;'), ('* a * k * 0.42, 1.0)', '* a * k * 0.8, 1.0)')): assert h.count(a) == 1, a; h = h.replace(a, b)   # stars a touch bolder, to last through video compression
m = re.search(r'<script type="importmap">.*?</script>\s*', h, re.S); imp = json.loads(re.search(r'\{.*\}', m.group(0), re.S).group(0))['imports']; h = h.replace(m.group(0), '')
i = h.index('<script type="module">'); j = h.index('</script>', i); src = h[i + 22:j]
with tempfile.TemporaryDirectory(dir=ROOT) as d:
    for k, v in sorted(imp.items(), key=lambda e: -len(e[0])):
        src = re.sub(r"from '" + re.escape(k) + (r"([^']*)'" if k.endswith('/') else "()'"), lambda e: f"from '{ROOT}/{v[2:]}{e.group(1)}'", src)
    src = src.replace("from './vendor", f"from '{ROOT}/vendor"); open(d + '/a.mjs', 'w').write(src)
    al = [f"--alias:three={ROOT}/{imp['three'][2:]}"]
    js = subprocess.run([os.environ.get('ESBUILD', 'esbuild'), d + '/a.mjs', '--bundle', '--format=esm', '--minify-whitespace', '--charset=utf8', *al], capture_output=True, text=True); assert js.returncode == 0, js.stderr[:2000]
esc = lambda s: s.replace('</script', '<\\/script')
SHIM = r"""(()=>{let s=7;Math.random=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const RD=Date,B0=new RD(...__DATE__).getTime();let clk=0,cb=null;class FD extends RD{constructor(...a){a.length?super(...a):super(B0+clk)}static now(){return B0+clk}}window.Date=FD;performance.now=()=>clk;window.requestAnimationFrame=f=>{cb=f;window.__f=f;return 1};
window.__step=(n,draw,ms=50)=>{for(let i=0;i<n;i++){clk+=ms;window.__skip=!(draw&&i===n-1);cb(clk)}};
const mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>k in mem?mem[k]:null,setItem:(k,v)=>{mem[k]=String(v)},removeItem:k=>{delete mem[k]}}});
Object.defineProperty(window,'devicePixelRatio',{value:1});window.fetch=()=>Promise.reject(new Error('offline'));
window.__errs=[];addEventListener('error',e=>__errs.push(e.message));addEventListener('unhandledrejection',e=>{const t=String(e.reason);if(!/offline/.test(t))__errs.push(t)});
const ce=console.error;console.error=(...a)=>{const t=a.join(' ');if(/THREE.WebGLProgram|Shader Error/.test(t))__errs.push(t.slice(0,600));ce(...a)}})()"""
page = h[:i] + '<script type="module">' + esc(js.stdout) + h[j:]; k = page.index('<head>') + 6; page = page[:k] + '<script>' + SHIM + '</script>' + page[k:]
shots = [dict(id=s[0], n=film.n_frames(s), date=s[2], wx=s[3], ms=1000 / film.FPS * s[4], setup=s[5], cam=film.JS % s[6]) for s in film.SHOTS if len(sys.argv) < 3 or s[0] in sys.argv[2].split(',')]
HELP = stage.HELPERS
RUN = r"""<!doctype html><meta charset=utf-8><title>City Clock 3D: film maker</title><style>body{margin:0;background:#12151d;color:#fff;font:600 17px -apple-system,Inter,sans-serif;overflow:hidden}#v{position:absolute;left:0;top:0;transform-origin:0 0}iframe{border:0;display:block}#p{position:fixed;left:0;right:0;bottom:0;padding:18px 26px 22px;background:rgba(18,21,29,.92)}#b{height:8px;border-radius:4px;background:#2b3142;margin-top:12px}#b i{display:block;height:8px;border-radius:4px;background:#f2b04a;width:0}small{color:#aab;font-weight:500}</style>
<div id=v></div><div id=p><div id=t>Getting ready</div><small>Leave this window open and in front. The film saves itself to Downloads when it is done.</small><div id=b><i id=i></i></div></div>
<script id=city type="text/plain">__PAGE__</script><script>
const SHOTS=__SHOTS__,HELP=__HELP__,TEST=location.hash.startsWith('#test'),W=TEST?640:1920,H=TEST?360:1080,FPS=24,$=k=>document.getElementById(k),say=t=>{$('t').textContent=t},nap=ms=>new Promise(r=>setTimeout(r,ms)),fit=()=>{const k=Math.min(innerWidth/W,innerHeight/H);$('v').style.transform=`scale(${k})`};fit();addEventListener('resize',fit);
const tick=()=>new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>r();c.port2.postMessage(0)});
(async()=>{try{
  if(!window.VideoEncoder)throw Error('This browser cannot save video. Please open this page in Google Chrome.');
  const html=$('city').textContent.replaceAll('<\\/script','</'+'script'),cfg={codec:'avc1.640032',width:W,height:H,bitrate:34e6,framerate:FPS,avc:{format:'annexb'},latencyMode:'quality'};
  if(!(await VideoEncoder.isConfigSupported(cfg)).supported)throw Error('This browser cannot encode the film. Please open this page in Google Chrome.');
  const out=[];let bad=null;const enc=new VideoEncoder({output:c=>{const b=new Uint8Array(c.byteLength);c.copyTo(b);out.push(b)},error:e=>{bad=e}});enc.configure(cfg);
  const list=TEST?SHOTS.map(s=>({...s,n0:s.n,n:3})):SHOTS,total=list.reduce((a,s)=>a+s.n,0);let F=0,T0=performance.now();window.LOG=[];
  for(const s of list){say(`Setting up scene ${list.indexOf(s)+1} of ${list.length}`);await nap(50);const f=document.createElement('iframe');f.width=W;f.height=H;f.srcdoc=html.replace('__DATE__','['+s.date+']');$('v').replaceChildren(f);
    let w=null;for(let i=0;i<1200;i++){await nap(100);w=f.contentWindow;if(w.__errs&&w.__errs.length)throw Error(s.id+': '+w.__errs[0]);if(w.cityClock&&w.__f)break}
    w.eval(HELP+`cityFx.setWeather('${s.wx}');document.getElementById('hint').style.display='none';window.__cine=()=>{};{const st=document.createElement('style');st.textContent='body>*:not(#c){visibility:hidden!important}';document.head.append(st)}`);await nap(50);
    w.eval(s.setup);w.__cam=w.eval(s.cam);const c=w.document.getElementById('c'),flat=document.createElement('canvas');flat.width=W;flat.height=H;const qx=flat.getContext('2d',{alpha:false});qx.imageSmoothingQuality='high';
    for(let k=0;k<s.n;k++){const u=TEST?Math.round(k/2*(s.n0-1)):k;if(TEST&&k)for(let q=Math.round((k-1)/2*(s.n0-1))+1;q<u;q++){w.__cam([q,s.n0]);w.__step(1,false,s.ms)}
      w.__cam([u,s.n0||s.n]);w.__step(1,true,s.ms);qx.drawImage(c,0,0,W,H);const v=new VideoFrame(flat,{timestamp:Math.round(F*1e6/FPS),duration:Math.round(1e6/FPS),alpha:'discard'});enc.encode(v,{keyFrame:k===0||F%48===0});v.close();F++;
      if(bad)throw bad;if(w.__errs.length)throw Error(s.id+': '+w.__errs[0]);while(enc.encodeQueueSize>3)await nap(4);await tick();
      if(F%6===0){const e=(performance.now()-T0)/F*(total-F)/6e4;$('i').style.width=F/total*100+'%';say(`Scene ${list.indexOf(s)+1} of ${list.length}, about ${e<1?'a minute':Math.ceil(e)+' minutes'} left`)}}
    f.remove()}
  await enc.flush();const B=new Blob(out,{type:'application/octet-stream'}),a=document.createElement('a');a.href=URL.createObjectURL(B);a.download=TEST?'city-film-test.h264':'__FILE__';document.body.append(a);a.click();window.DONE=B;$('i').style.width='100%';say(`Done: ${total} frames, ${Math.round(B.size/1e6)} MB, saved to Downloads. You can close this window.`)
}catch(e){window.FAIL=String(e);say('It stopped: '+e.message)}})();
</script>"""
open(sys.argv[1], 'w').write(RUN.replace('__FILE__', 'city-film.h264' if len(sys.argv) < 3 else 'city-film-' + sys.argv[2].replace(',', '-') + '.h264').replace('__SHOTS__', esc(json.dumps(shots))).replace('__HELP__', esc(json.dumps(HELP))).replace('__PAGE__', page.replace('<\\/script', '<\\\\/script').replace('</script', '<\\/script')))
print(sum(s['n'] for s in shots), 'frames,', round(os.path.getsize(sys.argv[1]) / 1e6, 1), 'MB')
