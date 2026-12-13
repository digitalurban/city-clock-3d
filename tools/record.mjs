// Renders the 80-second showcase film frame by frame with a virtual clock, so every frame is perfectly smooth
// regardless of machine speed. Uses headless Google Chrome over the DevTools protocol (no extra packages).
//
//   python3 -m http.server 5180            (in the repo root, in another terminal)
//   node tools/record.mjs                  -> media/showcase.mp4
//   node tools/record.mjs --preview        -> a contact sheet of stills every 2.5 s, for checking shots quickly
//   W=1920 H=886 KEEP=0-5.5,15-25 CUT=out.mp4 node tools/record.mjs
//                                          -> a silent cut of just those seconds of the film at another size
//                                             (used for the App Store previews: see tools/make-app-preview.sh)
//
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), PREVIEW = args.includes('--preview');
const FPS = 30, W = Number(process.env.W || 1920), H = Number(process.env.H || 1080),
  KEEP = process.env.KEEP ? process.env.KEEP.split(',').map(r => r.split('-').map(Number)) : null,
  SECONDS = Number(process.env.SECONDS || (KEEP ? Math.max(...KEEP.map(r => r[1])) : 79)), DSF = Number(process.env.DSF || (PREVIEW || process.env.ONLY ? 1 : 2));
const URL = process.env.URL || 'http://localhost:5180/';
const START = new Date(2026, 11, 19, 11, 59, 30).getTime();  // a December Saturday: Christmas decorations, the market, and the clock strikes 12:00 at ~14 s
const WARMUP = 16;                                             // seconds of simulation before filming starts
const OUT = join(ROOT, 'media'), FRAMES = join(process.env.TMPDIR || '/tmp', 'cityclock-frames');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

const timeShim = `(() => {
  const RD = Date; let vt = ${START}, vp = 1000; const q = [];
  class VDate extends RD { constructor(...a) { a.length ? super(...a) : super(vt); } static now() { return vt; } }
  window.Date = VDate; performance.now = () => vp;
  window.requestAnimationFrame = cb => (q.push(cb), q.length); window.cancelAnimationFrame = () => {};
  window.__jumpTime = ms => { vt += ms; };   // jump the wall clock (day to night) without disturbing animation time
  window.__step = ms => { vt += ms; vp += ms; const l = q.splice(0); for (const cb of l) cb(vp); };
})();`;

const port = 9333, profile = join(process.env.TMPDIR || '/tmp', 'cityclock-chrome');
rmSync(profile, { recursive: true, force: true });
// GPU flags for a Mac by default; on a Linux box without a GPU set GL=swiftshader (slower, same result)
const GL = process.env.GL === 'swiftshader' ? ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] : ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'];
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, `--window-size=${W},${H}`,
  ...GL, '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let wsUrl;
for (let i = 0; i < 50 && !wsUrl; i++) { await sleep(200); try { const l = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); wsUrl = l.find(t => t.type === 'page')?.webSocketDebuggerUrl; } catch {} }
if (!wsUrl) throw new Error('Chrome did not start');
const ws = new WebSocket(wsUrl); await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map(), events = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); } else events.push(d); };
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, d => d.error ? rej(new Error(method + ': ' + d.error.message)) : res(d.result)); ws.send(JSON.stringify({ id: i, method, params })); });
const evaluate = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };

try {
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: DSF, mobile: false });
  await send('Page.addScriptToEvaluateOnNewDocument', { source: timeShim });
  await send('Page.navigate', { url: URL });
  for (let i = 0; i < 100; i++) { await sleep(200); if (await evaluate('!!window.cityClock').catch(() => false)) break; }
  console.log('GPU:', await evaluate(`(() => { const g = document.createElement('canvas').getContext('webgl2'); const e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown'; })()`));
  await evaluate(`document.querySelector('#wxMenu .mi[data-w="clear"]')?.click(); document.querySelector('#lightBtn, [aria-label^="Lighting"]') && 0; 'ok'`);
  await evaluate(`(() => { for (let i = 0; i < ${WARMUP * FPS}; i++) __step(${1000 / FPS}); })()`);
  await evaluate(readFileSync(join(ROOT, 'tools', 'director.js'), 'utf8'));

  rmSync(FRAMES, { recursive: true, force: true }); mkdirSync(FRAMES, { recursive: true }); mkdirSync(OUT, { recursive: true });
  const total = FPS * SECONDS, t0 = Date.now(); let saved = 0;
  const ONLY = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;   // ONLY=20,47 renders stills at those seconds
  for (let f = 0; f < total; f++) {
    await evaluate(`__step(${1000 / FPS})`);
    if (f % 150 === 0) console.log(`frame ${f}/${total}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    const keep = KEEP ? KEEP.some(([a, b]) => f >= Math.round(a * FPS) && f < Math.round(b * FPS)) : ONLY ? ONLY.some(t => Math.round(t * FPS) === f) : PREVIEW ? f % (FPS * 2.5) === Math.round(FPS * 1.25) : true;
    if (!keep) continue;
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 94, optimizeForSpeed: false });
    writeFileSync(join(FRAMES, `${String(PREVIEW || KEEP ? saved : f).padStart(5, '0')}.jpg`), Buffer.from(shot.data, 'base64')); saved++;
  }
  if (KEEP) {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', join(FRAMES, '%05d.jpg'),
      '-vf', `scale=${W}:${H}:flags=lanczos`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', process.env.CUT || join(OUT, 'cut.mp4')]);
    console.log('wrote', process.env.CUT || join(OUT, 'cut.mp4'), saved, 'frames');
  } else {
  writeFileSync(join(OUT, 'showcase-sfx.json'), JSON.stringify(await evaluate('window.__sfxLog || []')));
  writeFileSync(join(OUT, 'showcase-shots.json'), JSON.stringify(await evaluate('window.__shotLog || []')));
  if (ONLY) { console.log('stills in', FRAMES); }
  else if (PREVIEW) {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', join(FRAMES, '%05d.jpg'), '-vf', 'scale=480:-1,tile=4x11', '-frames:v', '1', join(OUT, 'preview-sheet.jpg')]);
    console.log('wrote media/preview-sheet.jpg');
  } else {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', join(FRAMES, '%05d.jpg'),
      '-vf', `scale=${W}:${H}:flags=lanczos`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', join(OUT, 'showcase-video.mp4')]);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-ss', '26', '-i', join(OUT, 'showcase-video.mp4'), '-frames:v', '1', '-q:v', '3', join(OUT, 'showcase-poster.jpg')]);
    console.log('wrote media/showcase-video.mp4 (silent); run python3 tools/soundtrack.py to add the sound');
  }
  }
} finally { ws.close(); chrome.kill(); }
