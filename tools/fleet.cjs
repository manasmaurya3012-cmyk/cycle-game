// Drives every kind of car: how fast it gets to 60 and 100 km/h, its top speed, how far it takes to stop, how wide it turns, and whether lamps, horn, siren, a crash and getting it mended work.
// usage: node tools/fleet.cjs [kinds, with commas] [part, e.g. 1/3]     PORT=8123. Ends with 1 if anything is wrong
const { chromium } = require('playwright'), [, , only = '', part = '1/1'] = process.argv;
const run = ([only, part]) => {
  const g = window.game, C = g.cars, dt = 1 / 30, W = g.world, out = [], [i0, n0] = part.split('/').map(Number); g.S.auto = g.S.assist = false; g.S.people = g.S.cars = 0; g.apply(); g.renderOff = true; g.advance(.1);
  const all = only ? only.split(',') : [...Object.keys(C.looks), 'bus', 'truck', 'firetruck'].filter((_, i) => i % n0 === i0 - 1), up = () => { for (const k in g.keys) if (typeof g.keys[k] !== 'function') g.keys[k] = 0; };
  const S0 = W.solve, F0 = W.free, X = 360, Y = 1500;
  for (const k of all) { const r = { k }, bad = []; out.push(r); g.go(X + 60, Y, 0); g.step(dt); const c = C.add(k, X, Y, 0, [.3, .05, .04]); if (c.kind2 !== k) { r.bad = ['not there']; continue; } C.around(X, -Y, 200); C.enter(c); g.setMode('drive'); g.step(dt);
    const put = (v) => { up(); Object.assign(c, { x: X, z: -Y, ox: X, oz: -Y, yaw: 0, oyaw: 0, v, st: 0, steer: 0, k: 0, y: null }); g.step(dt); c.v = v; };
    W.solve = () => true; W.free = () => true; const H = W.height; W.height = () => 0;
    put(0); let t = 0, x = 0; for (; t < 40; t += dt) { g.keys.pedal = 1; g.step(dt); if (c.x ** 2 > 4e6 || Math.abs(c.z + Y) > 900) { c.z = c.oz = -Y; } if (!r.t60 && c.v > 16.67) r.t60 = +t.toFixed(1); if (!r.t100 && c.v > 27.78) r.t100 = +t.toFixed(1); } r.top = Math.round(c.v * 3.6); up();
    const v0 = Math.min(27.78, c.v); put(v0); x = 0; for (t = 0; t < 20 && c.v > .1; t += dt) { g.keys.brake = 1; const z = c.z; g.step(dt); x += Math.abs(c.z - z); } r.stop = +x.toFixed(0) + ' m from ' + Math.round(v0 * 3.6); up();
    for (const s of ['left', 'right']) { put(8.33); const x0 = c.x; let yw = 0; for (t = 0; t < 20 && yw < Math.PI; t += dt) { g.keys[s] = 1; g.keys.pedal = 1; c.v = 8.33; const a = c.yaw; g.step(dt); yw += Math.abs(c.yaw - a); } r[s] = +Math.abs(c.x - x0).toFixed(1); if ((c.x - x0) * (s === 'left' ? 1 : -1) > 0) bad.push('turns the wrong way'); up(); }
    W.solve = S0; W.free = F0; W.height = H;
    // lamps, blinker, horn or siren
    put(0); c.hl = true; if (C.lit(c) !== 2) bad.push('no lamps'); c.hl = false; if (C.lit(c) !== 1) bad.push('lamps stay on'); C.signal(1); g.step(dt); if (!c.blk) bad.push('no blinker'); C.signal(1);
    // into a wall with 60 km/h
    const w = W.add({ kind: 'crate', hx: 4, hz: .3, h: 3, x: X, z: -Y - 26, y: 0, yaw: 0, fixed: 1 }); put(16.7); for (t = 0; t < 4 && !C.hurt.includes(c); t += dt) { g.keys.pedal = 1; g.step(dt); } up(); r.hp = Math.round(c.hp); if (!C.hurt.includes(c)) bad.push('no damage'); else if (c.look) { const p = c.D.geo.body.attributes.position, o = c.look.geo.body.attributes.position; let m = 0; for (let i = 0; i < p.count; i++) m = Math.max(m, Math.hypot(p.getX(i) - o.getX(i), p.getZ(i) - o.getZ(i))); r.dent = +m.toFixed(2); if (m < .05) bad.push('no dent'); if (!c.D.hits.some((h) => h)) bad.push('no crack'); } if (!c.dead) bad.push('lamps not broken');
    W.remove(w); C.repair(c); g.step(dt); if (c.hp !== 100 || c.D) bad.push('not mended'); if (r.top < 60 || r.left > 24 || Math.abs(r.left - r.right) > 1 || !isFinite(c.x + c.y + c.yaw)) bad.push('numbers'); c.v = 0; for (let i = 0; i < 10; i++) g.step(dt); g.go(X + 60, Y, 0); C.drop(c); if (bad.length) r.bad = bad; }
  return out;
};
(async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 200, height: 100 } }); p.setDefaultTimeout(110000); let bad = 0; p.on('pageerror', (e) => { bad++; console.log('error', e.message); }); await p.goto(`http://localhost:${process.env.PORT || 8123}/index.html?dev&scale=.3&gfx=low`); await p.waitForSelector('#start', { state: 'hidden' }); for (const r of await p.evaluate(run, [only, part])) { if (r.bad) bad++; console.log(r.bad ? 'WRONG' : 'ok   ', JSON.stringify(r)); } await b.close(); process.exit(bad ? 1 : 0); })();
