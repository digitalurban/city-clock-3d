"""The stage: opens the city in headless Chrome with a virtual clock, so any date, hour and moment can be
filmed or photographed exactly, on any machine. Used by tools/store-shots.py and tools/film.py.

    pip install playwright opencv-python-headless numpy
    Set CHROME to a Chrome binary; set GL=metal on a Mac (the default is software rendering, which works anywhere).
"""
import functools, http.server, os, threading, time
from playwright.sync_api import sync_playwright

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
GL = (['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] if os.environ.get('GL') == 'metal'
      else ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
SHIM = """(()=>{let s=7;Math.random=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let clk=0,cb=null;const RD=Date,B0=new RD(%s).getTime();class FD extends RD{constructor(...a){a.length?super(...a):super(B0+clk)}static now(){return B0+clk}}window.Date=FD;
performance.now=()=>clk;window.requestAnimationFrame=f=>{if(f.name==='frame'){cb=f;window.__f=f}else setTimeout(()=>f(clk),0);return 1};
window.__step=(n,draw,ms=50)=>{for(let i=0;i<n;i++){clk+=ms;window.__skip=!(draw&&i===n-1);cb(clk)}}})()"""
HELPERS = """
  // look(x, z, distance, azimuth, polar, height of the point looked at): the same angles as AREAS in index.html
  window.look=(x,z,d,az,po,y=0)=>{const C=cityClock,s=Math.sin(po)*d;C.controls.target.set(x,y,z);C.camera.position.set(x+Math.sin(az)*s,y+Math.cos(po)*d,z+Math.cos(az)*s);C.camera.lookAt(x,y,z)};
  // anyone still walking to a lit slot in the clock steps straight into it
  window.snapClock=()=>{for(const p of cityClock.peds.slice(0,140))if(p.slotLit&&p.cst!=='stand'){if(p.seat){p.seat.occ=-1;p.seat=null}p.x=p.slot.x;p.z=p.slot.z;p.path=null;p.state='stand';p.cst='stand';p.heading=-Math.PI/2}};
"""

class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

class Stage:
    def __init__(self):
        self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_H, directory=ROOT))
        self.url = f'http://127.0.0.1:{self.srv.server_port}/index.html'
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.pw = sync_playwright().start()
        self.b = self.pw.chromium.launch(executable_path=CHROME, args=GL + ['--no-sandbox', '--hide-scrollbars'])

    def open(self, date, size, dsf=1, query='', weather='clear', film=False):
        """date: 'Y,M0,D,h,m,s' as for JavaScript's Date (January is 0)."""
        g = self.b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=dsf, locale='en-GB')
        g.set_default_timeout(240000); g.errs = []
        g.on('pageerror', lambda e: g.errs.append(str(e)[:400]))
        # losing the graphics context (usually too little memory) also leaves blank or half-black pictures
        g.add_init_script("addEventListener('DOMContentLoaded',()=>document.getElementById('c').addEventListener('webglcontextlost',()=>console.error('Shader Error: graphics context lost')))")
        g.on('crash', lambda *_: g.errs.append('page crashed'))
        g.on('console', lambda m: g.errs.append(m.text[:3000]) if 'THREE.WebGLProgram' in m.text or 'Shader Error' in m.text else None)   # a shader that won't compile just leaves things out
        g.add_init_script(SHIM % date)
        g.route('**/index.html*', lambda r: r.fulfill(content_type='text/html', body=open(os.path.join(ROOT, 'index.html')).read()
                .replace('composer.render(dt); }', 'window.__skip||composer.render(dt); }')
                .replace("$('tideBtn').onclick = () => openWx('tide');", "$('tideBtn').onclick = () => openWx('tide');window.__x={prefs,open:openWx,draw(){renderWxMenu();renderTideBar();renderWx()},place(n){placeName=n}};")))
        g.goto(f'{self.url}?gfx=high{query}')
        for _ in range(400):
            time.sleep(0.5)
            if g.errs or g.evaluate('!!(window.cityClock&&window.__f)'): break
        if g.errs: raise RuntimeError(g.errs)
        g.evaluate(HELPERS + f"cityFx.setWeather('{weather}');document.getElementById('hint').style.display='none';" +
                   ("window.__cine=()=>{};const st=document.createElement('style');st.textContent='body>*:not(#c){visibility:hidden!important}';document.head.append(st);" if film else ''))
        return g

    def close(self):
        self.b.close(); self.pw.stop(); self.srv.shutdown()
