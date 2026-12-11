// Showcase director: drives the camera, captions and fades for the 80-second film.
// Injected into the page by tools/record.mjs once the city has loaded. Time `T` is film time in seconds.
(() => {
  const C = window.cityClock, cam = C.camera, ctl = C.controls, V = cam.position.constructor;
  const PCX = 124.8, PCZ = 78, CANAL_CX = 199.2;
  const tower = (() => { let v = null; C.scene.traverse(o => { if (o.isGroup && o.position.y > 30 && o.position.y < 32) v = o; }); return v ? { x: v.position.x, z: v.position.z } : { x: 173.5, z: 62.6 }; })();
  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const easeIO = t => t < 0 ? 0 : t > 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * t);
  const lerp = (a, b, t) => a + (b - a) * t;
  const L3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
  const orbit = (cx, cz, r, h, th, ty = 0) => ({ p: [cx + r * Math.sin(th), h, cz + r * Math.cos(th)], t: [cx, ty, cz] });

  // ---- overlay: captions, scrims, fades
  const css = document.createElement('style');
  css.textContent = `
  body.cine > *:not(#c):not(#cine) { opacity: var(--ui, 0) !important; }
  #cine { position: fixed; inset: 0; pointer-events: none; z-index: 9999; font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif; color: #fff; }
  #cine .scrim { position: absolute; left: 0; right: 0; bottom: 0; height: 42%; background: linear-gradient(to top, rgba(20,18,16,.62), rgba(20,18,16,0)); }
  #cine .cap { position: absolute; left: 96px; bottom: 92px; max-width: 1100px; }
  #cine .kick { font-size: 22px; font-weight: 700; letter-spacing: .32em; color: #E8A33D; text-shadow: 0 2px 12px rgba(0,0,0,.35); }
  #cine .title { font-size: 58px; font-weight: 800; letter-spacing: -.01em; line-height: 1.08; margin-top: 14px; text-shadow: 0 4px 24px rgba(0,0,0,.45); }
  #cine .sub { font-size: 26px; font-weight: 500; opacity: .92; margin-top: 14px; text-shadow: 0 2px 14px rgba(0,0,0,.45); }
  #cine .bar { width: 72px; height: 5px; background: #E8A33D; border-radius: 3px; margin-bottom: 22px; }
  #cine .card { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
  #cine .card .big { font-size: 128px; font-weight: 900; letter-spacing: -.03em; text-shadow: 0 8px 40px rgba(0,0,0,.35); }
  #cine .card .big span { color: #E8A33D; }
  #cine .card .tag { font-size: 34px; font-weight: 500; margin-top: 10px; text-shadow: 0 3px 18px rgba(0,0,0,.4); }
  #cine .card .url { font-size: 26px; font-weight: 700; margin-top: 34px; padding: 14px 30px; border-radius: 40px; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.35); backdrop-filter: blur(10px); }
  #cine .vig { position: absolute; inset: 0; background: radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.28) 100%); }
  #cine .fade { position: absolute; inset: 0; background: #0d0c0b; }
  #cine .cardbg { position: absolute; inset: 0; background: rgba(16,14,12,.38); }`;
  document.head.appendChild(css);
  const root = document.createElement('div'); root.id = 'cine';
  root.innerHTML = `<div class="vig"></div><div class="scrim"></div><div class="cardbg"></div>
    <div class="cap"><div class="bar"></div><div class="kick"></div><div class="title"></div><div class="sub"></div></div>
    <div class="card"><div class="big">City Clock <span>3D</span></div><div class="tag"></div><div class="url"></div></div>
    <div class="fade"></div>`;
  document.body.appendChild(root); document.body.classList.add('cine');
  const $ = s => root.querySelector(s);
  const capEl = $('.cap'), scrim = $('.scrim'), card = $('.card'), cardbg = $('.cardbg'), fade = $('.fade');

  // ---- shots
  const shots = [
    { t0: 0, t1: 9, cap: null, cam(u) { const e = easeIO(u); return { p: L3([PCX - 150, 118, PCZ + 390], [PCX - 92, 96, PCZ + 196], e), t: L3([PCX, 26, PCZ - 60], [PCX, 0, PCZ], e) }; } },
    { t0: 9, t1: 18, cap: ['THE OLD TOWN', 'Streets radiate from a central square', 'Every street, junction and courtyard is generated in code'], cam(u) { const e = easeIO(u); return orbit(PCX, PCZ, lerp(160, 132, e), lerp(98, 78, e), lerp(0.95, 1.75, e)); } },
    { t0: 18, t1: 33, cap: ['THE PEOPLE CLOCK', 'Every minute, 140 citizens spell the time', 'Hours and minutes in seven-segment digits made of people'], cam(u) { const e = easeIO(u); return { p: L3([PCX + 14, 78, PCZ + 88], [PCX + 5, 47, PCZ + 50], e), t: L3([PCX, 0, PCZ + 6], [PCX, 0, PCZ + 2], e) }; } },
    { t0: 33, t1: 43, cap: ['THE CATHEDRAL', 'A live clock and a wind-driven weather vane', 'Every clock face in the city keeps real time'], cam(u) { const e = easeIO(u); return orbit(tower.x, tower.z, lerp(50, 40, e), lerp(26, 31, e), lerp(2.25, 3.35, e), lerp(14, 18, e)); } },
    { t0: 43, t1: 54, cap: ['THE CITY LOOP', 'Steam trains circle the town', 'Three stations, working coupling rods and smoke that puffs with the pace'], train: true },
    { t0: 54, t1: 63, cap: ['THE CANAL', 'Narrowboats, mills and working wharves', 'Cranes, crates and barrels line the quays'], boat: true },
    { t0: 63, t1: 72, cap: ['THE SIMULATION', '340 residents live out their day', 'Click anyone to follow them: commutes, coffee, lunch and home'], ui: true, follow: true },
    { t0: 72, t1: 80, cap: null, card: true, cam(u) { const e = easeIO(u); return { p: L3([PCX + 40, 66, PCZ + 84], [PCX + 250, 150, PCZ + 430], e), t: L3([PCX, 0, PCZ], [PCX, 34, PCZ - 70], e) }; } },
  ];
  const cuts = shots.slice(1).map(s => s.t0);
  window.__noCloudShadow = true;

  let T = 0, smoothP = null, smoothT = null, trainRef = null, followRef = null, lastShot = -1;
  const v = (a) => new V(a[0], a[1], a[2]);
  function trainCam(dt) {
    if (!trainRef) {
      const ts = C.trains.slice().sort((a, b) => (b.state === 'run') - (a.state === 'run') || (b.kind === 'goods') - (a.kind === 'goods') || b.v - a.v);
      trainRef = ts.find(t => t.state === 'run' && t.name !== 'Iron Duchess') || ts[0];
    }
    const c0 = trainRef.cars[0], c1 = trainRef.cars[1] || c0;
    let dx = c0.x - c1.x, dz = c0.z - c1.z; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
    let sx = -dz, sz = dx; if ((c0.x + sx - PCX) ** 2 + (c0.z + sz - PCZ) ** 2 < (c0.x - PCX) ** 2 + (c0.z - PCZ) ** 2) { sx = -sx; sz = -sz; }
    const p = [c0.x + dx * 6 + sx * 17, 7, c0.z + dz * 6 + sz * 17], t = [c0.x - dx * 4, 1.2, c0.z - dz * 4];
    return { p, t, k: 1 - Math.exp(-dt * 6) };
  }
  let boatRef = null;
  function boatCam(dt, u) {
    if (!boatRef) { const run = b => b.dir > 0 ? 150 - b.z : b.z; boatRef = C.boats.filter(b => b.state === 'cruise').sort((a, b) => run(b) - run(a))[0] || C.boats[0]; }
    const b = boatRef, d = b.dir || 1;
    const p = [CANAL_CX, lerp(9, 6.5, u), b.z - d * lerp(17, 12, u)], t = [CANAL_CX, 0, b.z + d * 12];
    return { p, t, k: 1 - Math.exp(-dt * 5) };
  }
  function followCam(dt) {
    if (!followRef) {
      const cand = C.peds.filter(p => !p.hidden && p.state === 'walk' && p.kind !== 'clock' && Math.hypot(p.x - PCX, p.z - PCZ) < 70);
      followRef = cand[Math.floor(cand.length / 2)] || C.peds.find(p => !p.hidden);
      C.select({ kind: 'ped', ref: followRef }, false);
    }
    const x = followRef.x, z = followRef.z;
    return { p: [x + 26, 30, z + 34], t: [x, 0, z], k: 1 - Math.exp(-dt * 1.6) };
  }

  window.__cine = (dt) => {
    T += dt;
    const si = Math.max(0, shots.findIndex(s => T >= s.t0 && T < s.t1)), S = shots[si === -1 ? shots.length - 1 : si];
    const u = (T - S.t0) / (S.t1 - S.t0);
    if (si !== lastShot) { lastShot = si; smoothP = null; }
    let target;
    if (S.train) target = trainCam(dt); else if (S.boat) target = boatCam(dt, u); else if (S.follow) target = followCam(dt); else target = S.cam(u);
    if (target.k !== undefined && smoothP) { smoothP.lerp(v(target.p), target.k); smoothT.lerp(v(target.t), target.k); }
    else { smoothP = v(target.p); smoothT = v(target.t); }
    cam.position.copy(smoothP); ctl.target.copy(smoothT);
    if (!S.follow && followRef) { C.select(null, false); followRef = null; }

    // overlay
    document.body.style.setProperty('--ui', S.ui ? String(ease((T - S.t0 - 0.3) / 0.8) * ease((S.t1 - T - 0.2) / 0.6)) : '0');
    const ci = ease((T - S.t0 - 0.7) / 0.7) * ease((S.t1 - T - 0.45) / 0.45);
    if (S.cap) { const [k, t, sub] = S.cap; if ($('.kick').textContent !== k) { $('.kick').textContent = k; $('.title').textContent = t; $('.sub').textContent = sub; } }
    capEl.style.opacity = S.cap ? ci : 0; capEl.style.transform = `translateY(${(1 - ci) * 18}px)`;
    scrim.style.opacity = S.cap ? Math.min(1, ci * 1.4) : 0;
    // title on the opening shot, end card on the last
    let cardA = 0;
    if (si === 0) { cardA = ease((T - 1.0) / 1.0) * ease((S.t1 - T - 0.6) / 0.8); $('.tag').textContent = 'A living city that tells the time'; $('.url').textContent = 'Three.js · one HTML file · built entirely in code'; }
    if (S.card) { cardA = ease((T - S.t0 - 3.4) / 1.2); $('.tag').textContent = 'A living city that tells the time'; $('.url').textContent = 'github.com/digitalurban/city-clock-3d'; }
    card.style.opacity = cardA; card.style.transform = `scale(${0.97 + 0.03 * cardA})`; cardbg.style.opacity = cardA * (si === 0 ? 0.6 : 1);
    // dips between shots, fade in at the start and out at the end
    let f = Math.max(0, 1 - T / 0.9, (T - 79.2) / 0.8);
    for (const c of cuts) f = Math.max(f, 1 - Math.abs(T - c) / 0.28);
    fade.style.opacity = Math.min(1, f);
  };
  window.__cineTime = () => T;
})();
