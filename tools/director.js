// Showcase director: camera moves, captions, cuts and scripted events for the ~80-second film.
// Injected into the page by tools/record.mjs once the city has loaded. `T` is film time in seconds.
// It also logs sound cues (window.__sfxLog) and shot moods (window.__shotLog) for tools/soundtrack.py.
(() => {
  const C = window.cityClock, FX = window.cityFx, cam = C.camera, ctl = C.controls, V = cam.position.constructor;
  const PCX = 124.8, PCZ = 78;
  const TREE = { x: PCX - 19.9, z: PCZ - 8.8 }, MAYPOLE = { x: PCX - 19.9, z: PCZ + 8.8 };
  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const easeIO = t => t < 0 ? 0 : t > 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * t);
  const lerp = (a, b, t) => a + (b - a) * t;
  const L3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const orbit = (cx, cz, r, h, th, ty = 0) => ({ p: [cx + r * Math.sin(th), h, cz + r * Math.cos(th)], t: [cx, ty, cz] });
  let T = 0;
  window.__sfxLog = []; window.__shotLog = [];
  const sfx = (k, v = 1, loop = 0) => window.__sfxLog.push({ t: +T.toFixed(3), k, v, loop });

  // plaza life on for the whole film (the van is a summer visitor; the busker and market would be out anyway)
  window.lifeTest = { market: 1, busker: 1, van: 1, news: 1, bikes: 1 };
  window.decoPref = 'christmas';

  // ---- overlay: captions, scrims, fades
  const css = document.createElement('style');
  css.textContent = `
  body.cine > *:not(#c):not(#cine) { opacity: var(--ui, 0) !important; }
  #cine { position: fixed; inset: 0; pointer-events: none; z-index: 9999; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", "Helvetica Neue", sans-serif; color: #fff; }
  #cine .scrim { position: absolute; left: 0; right: 0; bottom: 0; height: 42%; background: linear-gradient(to top, rgba(20,18,16,.62), rgba(20,18,16,0)); }
  #cine .cap { position: absolute; left: 96px; bottom: 92px; max-width: 1150px; }
  #cine .kick { font-size: 22px; font-weight: 700; letter-spacing: .32em; color: #E8A33D; text-shadow: 0 2px 12px rgba(0,0,0,.35); }
  #cine .title { font-size: 58px; font-weight: 800; letter-spacing: -.01em; line-height: 1.08; margin-top: 14px; text-shadow: 0 4px 24px rgba(0,0,0,.45); }
  #cine .title:empty { display: none; }
  #cine .sub { font-size: 26px; font-weight: 500; opacity: .92; margin-top: 14px; text-shadow: 0 2px 14px rgba(0,0,0,.45); }
  #cine .bar { width: 72px; height: 5px; background: #E8A33D; border-radius: 3px; margin-bottom: 22px; }
  #cine .card { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
  #cine .card .big { font-size: 128px; font-weight: 900; letter-spacing: -.03em; text-shadow: 0 8px 40px rgba(0,0,0,.35); }
  #cine .card .big span { color: #E8A33D; }
  #cine .card .tag { font-size: 34px; font-weight: 500; margin-top: 10px; text-shadow: 0 3px 18px rgba(0,0,0,.4); }
  #cine .card .url { font-size: 26px; font-weight: 700; margin-top: 30px; padding: 14px 30px; border-radius: 40px; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.35); backdrop-filter: blur(10px); }
  #cine .card .plat { display: flex; gap: 16px; margin-top: 28px; font-size: 22px; }
  #cine .card .plat b { padding: 8px 20px; border-radius: 12px; background: rgba(0,0,0,.28); border: 1px solid rgba(255,255,255,.25); font-weight: 600; }
  #cine .vig { position: absolute; inset: 0; background: radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.28) 100%); }
  #cine .fade { position: absolute; inset: 0; background: #0d0c0b; }
  #cine .cardbg { position: absolute; inset: 0; background: rgba(16,14,12,.38); }`;
  document.head.appendChild(css);
  const root = document.createElement('div'); root.id = 'cine';
  root.innerHTML = `<div class="vig"></div><div class="scrim"></div><div class="cardbg"></div>
    <div class="cap"><div class="bar"></div><div class="kick"></div><div class="title"></div><div class="sub"></div></div>
    <div class="card"><div class="big">City Clock <span>3D</span></div><div class="tag"></div><div class="plat"></div><div class="url"></div></div>
    <div class="fade"></div>`;
  document.body.appendChild(root); document.body.classList.add('cine');
  const $ = s => root.querySelector(s);
  const capEl = $('.cap'), scrim = $('.scrim'), card = $('.card'), cardbg = $('.cardbg'), fade = $('.fade');

  // ---- cameras that follow things
  let ref = null;
  function chaseCam(dt) {
    if (!ref || !ref.active) ref = window.cityService('fire') || window.cityService('police');
    if (!ref) return { p: [PCX, 60, PCZ + 60], t: [PCX, 0, PCZ] };
    const fx = Math.cos(ref.rot), fz = -Math.sin(ref.rot);
    return { p: [ref.x - fx * 9.5 + fz * 1.6, 5.2, ref.z - fz * 9.5 - fx * 1.6], t: [ref.x + fx * 6, 0.6, ref.z + fz * 6], k: 1 - Math.exp(-dt * 3.5) };
  }
  let train = null, cabYaw = null;
  function cabCam(dt) {
    if (!train) train = C.trains.filter(t => t.kind !== 'goods').sort((a, b) => (b.state === 'run') - (a.state === 'run') || b.v - a.v)[0] || C.trains[0];
    const P = FX.driverPose({ kind: 'train', ref: train });
    if (cabYaw == null) cabYaw = P.rot; let dy = P.rot - cabYaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); cabYaw += dy * Math.min(1, dt * 6);
    const fx = Math.cos(cabYaw), fz = -Math.sin(cabYaw), sd = P.side, y = FX.heightAt(P.x, P.z) + P.h;
    return { p: [P.x + fx * P.fwd - fz * sd, y, P.z + fz * P.fwd + fx * sd], t: [P.x + fx * 30 - fz * sd, y - 1.2, P.z + fz * 30 + fx * sd], near: true };
  }
  let trk = null, trkSide = 0;
  function trackCam(dt, u) {   // travel alongside a steam train, the town behind it
    if (!trk) { trk = C.trains.filter(t => t.kind !== 'goods').sort((a, b) => (b.state === 'run') - (a.state === 'run') || b.v - a.v)[0] || C.trains[0]; trkSide = 0; }
    const P = FX.driverPose({ kind: 'train', ref: trk }), fx = Math.cos(P.rot), fz = -Math.sin(P.rot), rx = -fz, rz = fx;
    if (!trkSide) trkSide = Math.sign(rx * (P.x - PCX) + rz * (P.z - PCZ)) || 1;   // stand on the side away from the town
    const D = lerp(30, 22, easeIO(u)), H = lerp(15, 10, easeIO(u)), y = FX.heightAt(P.x, P.z);
    return { p: [P.x + rx * trkSide * D - fx * 6, y + H, P.z + rz * trkSide * D - fz * 6], t: [P.x + fx * 7 - rx * trkSide * 9, y + 1.5, P.z + fz * 7 - rz * trkSide * 9], k: 1 - Math.exp(-dt * 2.5) };
  }
  function walkCam(u) {   // a stroll north between the market stalls towards the people clock
    const z = lerp(PCZ + 20, PCZ + 6.5, easeIO(u) * 0.85 + u * 0.15), x = PCX - 1.6, bob = Math.sin(u * 7 * 2 * Math.PI) * 0.025;
    const look = Math.sin(u * Math.PI * 1.3) * 0.35;
    return { p: [x, 0.22 + 0.8 + bob, z], t: [x - Math.sin(look) * 20, 0.6, z - Math.cos(look) * 20], near: true, fov: 66 };
  }

  // ---- shots: the city and the time first, the events as a short interlude
  function snapClock() {   // anyone still on their way to a lit slot steps straight into it (used while the camera is far away)
    for (const p of C.peds.slice(0, 140)) if (p.slotLit && p.cst !== 'stand') {
      if (p.seat) { p.seat.occ = -1; p.seat = null; }
      p.x = p.slot.x; p.z = p.slot.z; p.path = null; p.state = 'stand'; p.cst = 'stand'; p.heading = -Math.PI / 2;
    }
  }
  const shots = [
    { t0: 0, t1: 9, mood: 'open', cam(u) { const e = easeIO(u); return { p: L3([PCX - 150, 118, PCZ + 390], [PCX - 96, 96, PCZ + 196], e), t: L3([PCX, 26, PCZ - 60], [PCX, 0, PCZ], e) }; } },
    { t0: 9, t1: 14, mood: 'city', cap: ['A LIVING CITY', 'A whole town on its daily rounds', 'Trains, buses, shops and cafés, all keeping time'], cam(u) { const e = easeIO(u); return { p: L3([PCX + 150, 34, PCZ + 92], [PCX + 64, 40, PCZ + 50], e), t: L3([PCX + 40, 4, PCZ + 10], [PCX, 0, PCZ], e) }; } },
    { t0: 14, t1: 28, mood: 'plaza', clock: true, cap: ['THE PEOPLE CLOCK', 'At every minute, the people spell the time', 'Hours and minutes in giant digits, made of 140 citizens'], cam(u) { const e = easeIO(u); return { p: L3([PCX + 16, 84, PCZ + 88], [PCX + 4, 46, PCZ + 46], e), t: L3([PCX, 0, PCZ + 9], [PCX, 0, PCZ + 6.5], e) }; } },
    { t0: 28, t1: 34, mood: 'plaza', clock: true, cap: ['TWELVE O’CLOCK', '', 'They walk out, stand in line, then drift back to their day'], cam(u) { const e = easeIO(u); return { p: L3([PCX - 30, 3.4, PCZ + 13], [PCX - 12, 3.0, PCZ + 12], e), t: L3([PCX - 8, 0.6, PCZ + 1], [PCX + 10, 0.6, PCZ], e) }; } },
    { t0: 34, t1: 42, mood: 'train', track: true, clock: true, cap: ['STEAM TRAINS, COMMUTERS, DELIVERIES AND BUSY CAFÉS', 'Leave it on and watch the town live', ''], cam(u) { const e = easeIO(u); return orbit(PCX, PCZ, lerp(175, 140, e), lerp(92, 70, e), lerp(0.55, 1.45, e), 0); } },
    { t0: 42, t1: 48, mood: 'snow', snow: true, clock: true, cap: ['LIVE WEATHER', '', 'Your local weather, from drizzle and thunder to heavy snow'], cam(u) { const e = easeIO(u); return orbit(PCX, PCZ + 3, lerp(66, 56, e), lerp(42, 34, e), lerp(0.62, 0.12, e), 0); } },
    { t0: 48, t1: 54, mood: 'plaza', clock: true, cap: ['SEASONAL EVENTS', 'Christmas, May Day, Halloween and more', 'Festivals through the year, and bunting every weekend'], cam(u) { const e = easeIO(u); return orbit(TREE.x, TREE.z, lerp(15, 11, e), lerp(7.5, 5.5, e), lerp(0.2, 1.15, e), 2.4); } },
    { t0: 54, t1: 60, mood: 'party', ui: true, party: true, cap: ['SET AN ALARM', 'Wake up to a street party', 'The bandstand rises and the whole plaza dances'], cam(u) { const e = easeIO(u); return { p: L3([PCX + 7, 8.5, PCZ + 6], [PCX + 2, 6.2, PCZ + 1], e), t: L3([PCX, 1.6, PCZ - 9], [PCX, 1.8, PCZ - 10], e) }; } },
    { t0: 60, t1: 71, mood: 'night', night: true, clock: true, cap: ['DAY AND NIGHT', 'Real sunlight for the real time', 'Lamplit evenings, and the clock never stops'], cam(u) { const e = easeIO(u); return orbit(PCX, PCZ + 4, lerp(185, 58, e), lerp(96, 38, e), lerp(-1.45, -0.18, e), 0); } },
    { t0: 71, t1: 79, mood: 'end', card: true, clock: true, cam(u) { const e = easeIO(u); return { p: L3([PCX + 26, 44, PCZ + 46], [PCX + 230, 140, PCZ + 400], e), t: L3([PCX, 0, PCZ], [PCX, 30, PCZ - 60], e) }; } },
  ];
  shots.sort((a, b) => a.t0 - b.t0);
  const END = shots[shots.length - 1].t1;
  window.__cineLength = END;
  const cuts = shots.slice(1).map(s => s.t0);
  window.__noCloudShadow = true;

  let smoothP = null, smoothT = null, lastShot = -1;
  const v = (a) => new V(a[0], a[1], a[2]);
  function enter(S, prev) {
    window.__shotLog.push({ t0: S.t0, t1: S.t1, mood: S.mood });
    if (prev && prev.snow) { FX.setWeather('clear'); FX.snowU.value = 0; }
    if (prev && prev.party) window.cityParty(false);
    if (S.deco) window.decoPref = S.deco;
    if (S.snow) FX.setWeather('heavysnow');
    if (S.party) { window.cityParty(true); const at = document.getElementById('alarmText'); if (at) at.textContent = '⏰ Alarm · 12:00'; sfx('alarm', 0.5, 1); }
    if (S.chase) { ref = null; sfx('siren', 0.7); }
    if (S.cab) { train = null; cabYaw = null; sfx('train', 0.8); }
    if (S.track) { trk = null; sfx('train', 0.6); }
    if (S.night && window.__jumpTime) window.__jumpTime(6.5 * 3600e3);
    FX.holdClock(!!S.clock);
  }

  window.__cine = (dt) => {
    T += dt;
    let si = shots.findIndex(s => T >= s.t0 && T < s.t1); if (si < 0) si = shots.length - 1;
    const S = shots[si], u = Math.min(1, (T - S.t0) / (S.t1 - S.t0));
    if (si !== lastShot) { enter(S, shots[lastShot]); lastShot = si; smoothP = null; }
    if (S.mood === 'plaza' && T >= 48 && T > S.t1 - 2.5 && !S._party) { S._party = 1; FX.holdClock(false); window.cityParty(true); }
    if (S.night && T - S.t0 > 4.5 && !S._snap) { S._snap = 1; snapClock(); }
    if (S.snow) FX.snowU.value = Math.min(0.9, 0.15 + u * 0.95);
    const target = S.track ? trackCam(dt, u) : S.chase ? chaseCam(dt) : S.cab ? cabCam(dt) : S.walk ? walkCam(u) : S.cam(u);
    if (target.k !== undefined && smoothP) { smoothP.lerp(v(target.p), target.k); smoothT.lerp(v(target.t), target.k); }
    else { smoothP = v(target.p); smoothT = v(target.t); }
    const near = target.near ? 0.05 : 1.5, fov = target.fov || (target.near ? 62 : 35);
    if (cam.near !== near || cam.fov !== fov) { cam.near = near; cam.fov = fov; cam.updateProjectionMatrix(); }
    cam.position.copy(smoothP); ctl.target.copy(smoothT); cam.lookAt(smoothT);

    // overlay
    document.body.style.setProperty('--ui', S.ui ? String(ease((T - S.t0 - 0.3) / 0.8) * ease((S.t1 - T - 0.2) / 0.6)) : '0');
    const ci = ease((T - S.t0 - 0.7) / 0.7) * ease((S.t1 - T - 0.45) / 0.45);
    if (S.cap) { const [k, t, sub] = S.cap; if ($('.kick').textContent !== k) { $('.kick').textContent = k; $('.title').textContent = t; $('.sub').textContent = sub; } }
    capEl.style.opacity = S.cap ? ci : 0; capEl.style.transform = `translateY(${(1 - ci) * 18}px)`;
    scrim.style.opacity = S.cap ? Math.min(1, ci * 1.4) : 0;
    let cardA = 0;
    if (si === 0) { cardA = ease((T - 1.0) / 1.0) * ease((S.t1 - T - 0.6) / 0.8); $('.tag').textContent = 'A living city that tells the time'; $('.plat').innerHTML = ''; $('.url').style.display = 'none'; }
    if (S.card) { cardA = ease((T - S.t0 - 2.4) / 1.2); $('.tag').textContent = 'A living city that tells the time'; $('.plat').innerHTML = '<b>iPhone</b><b>iPad</b><b>Mac</b><b>Web</b>'; $('.url').style.display = ''; $('.url').textContent = 'digitalurban.org/city-clock-3d'; }
    card.style.opacity = cardA; card.style.transform = `scale(${0.97 + 0.03 * cardA})`; cardbg.style.opacity = cardA * (si === 0 ? 0.6 : 1);
    let f = Math.max(0, 1 - T / 0.9, (T - (END - 0.8)) / 0.8);
    for (const c of cuts) f = Math.max(f, 1 - Math.abs(T - c) / 0.28);
    fade.style.opacity = Math.min(1, f);
  };
  window.__cineTime = () => T;
})();
