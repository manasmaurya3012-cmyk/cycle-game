// pictures for assets/ui straight out of the game, in its own colours. node photo.cjs outdir jobs.json     PORT=8123
// a job: { n, w, h, hour, js }. js places things and the camera. It gives back nothing: one picture n.png; or the parts of a person: n_bg.png without them and n_0.png, n_1.png with nothing but them on black and on white (lay.py puts them together)
const { chromium } = require('playwright'), fs = require('fs'), [, , out, jobs] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 900, height: 500 }, deviceScaleFactor: 1 }); p.setDefaultTimeout(110000); p.on('console', (m) => m.type() === 'log' && console.log('LOG', m.text().slice(0, 400))); p.on('pageerror', (e) => console.log('ERR', e.message));
  await p.goto(`http://localhost:${process.env.PORT || 8123}/index.html?dev&scale=.3&gfx=high`); await p.waitForSelector('#start', { state: 'hidden' });
  await p.evaluate(async () => {
    const g = window.game, T = await import(new URL('vendor/three.module.js', location.href)), W = await import(new URL('src/wardrobe.js', location.href)); g.S.auto = g.S.cycle = g.S.autoWeather = false; const st = document.createElement('style'); st.textContent = '#hud{display:none!important}'; document.head.append(st); const wait = (ms) => new Promise((r) => setTimeout(r, ms)), H = window.H = { T, W, wait };
    H.hour = (h) => { g.S.hour = h; g.sky.set(h); g.apply(); };
    // the camera: from, to, angle of view
    H.cam = (x, y, h, X, Y, Z, f) => { const c = g.cam(); g.game.view = [x, h, -y, X, Z, -Y, f]; g.step(.001); c.position.set(x, h, -y); c.up.set(0, 1, 0); c.lookAt(X, Z, -Y); c.fov = f; c.updateProjectionMatrix(); c.updateMatrixWorld(true); };
    // the camera flies there first, so that everything near it is loaded and drawn in full
    H.fly = async (x, y, h, X, Y, Z, f) => { const d = Math.hypot(X - x, Y - y); g.game.view = null; g.fly = { p: [x, h, -y], yaw: Math.atan2(x - X, Y - y), el: Math.atan2(h - Z, d), fov: f }; g.me.x = x; g.me.z = -y; if (g.mode !== 'fly') g.setMode('fly'); for (let i = 0; i < 8; i++) g.step(.04); await wait(900); for (let i = 0; i < 30; i++) g.step(.05); g.sky.set(g.S.hour); g.step(.01); g.stuff.update(g.cam(), 1, true, true); const c = g.cam(); c.fov = f; c.updateProjectionMatrix(); };
    // somebody in their first clothes, or others, standing at x, y
    H.be = async (id, look, x, y, a) => { g.game.view = null; if (g.mode !== 'walk') g.setMode('walk'); g.game.s.who = id; g.game.s.looks[id] = { ...W.lookOf(id), ...look }; g.game.dress(); for (let k = 0; k < 100; k++) { await wait(100); if (!g.G.cast.want && !g.G.cast.sad) break; } g.go(x, y, a); g.game.hold = true; for (let k = 0; k < 40; k++) { g.step(.03); if (k % 4 === 0) await wait(50); } };
    H.head = () => { const B = g.me.hero.b.head; B.updateWorldMatrix(true, false); const e = B.matrixWorld.elements; return [e[12], -e[14], e[13]]; };
    H.clear = (x, y, r) => { for (const c of [...g.cars.list]) if (Math.hypot(c.x - x, -c.z - y) < r) g.cars.drop(c); for (const c of [...g.motos.list]) if (Math.hypot(c.x - x, -c.z - y) < r) g.motos.list.splice(g.motos.list.indexOf(c), 1); };
    H.car = (k, x, y, a, t) => { const c = g.cars.add(k, x, y, a, t || [1, 1, 1]); if (t) c.dyed = t; c.state = 9; return c; };
    H.run = async (n) => { for (let i = 0; i < n; i++) { g.step(1 / 30); if (i % 8 === 0) await wait(30); } };
    H.shot = (w, h, keep) => {
      const sc = g.root, R = g.renderer, u = g.post.fin.uniforms, K = new Set(), save = [], o = []; for (const k of keep || []) k.traverse?.((q) => K.add(q)); const only = (f) => sc.traverse((q) => { if ((q.isMesh || q.isPoints || q.isSprite || q.isLine) && f(q)) { save.push([q, q.layers.mask]); q.layers.mask = 0; } }), back = () => { for (const [q, l] of save) q.layers.mask = l; save.length = 0; }, old = ['vig', 'grain', 'bloom'].map((k) => [k, u[k].value]);
      u.vig.value = u.grain.value = 0; R.setSize(w, h, false); g.post.size(w, h); const c = g.cam(); c.aspect = w / h; c.updateProjectionMatrix(); const take = () => { g.post.render(sc, c); o.push(document.getElementById('c').toDataURL('image/png')); };
      if (keep) { only((q) => K.has(q)); take(); back(); u.bloom.value = 0; only((q) => !K.has(q)); for (const v of [0, 60]) { R.setClearColor(new T.Color(v, v, v), 1); take(); } back(); } else take(); for (const [k, v] of old) u[k].value = v; return o;
    };
  });
  for (const j of JSON.parse(fs.readFileSync(jobs))) { const t = Date.now(), r = await p.evaluate(async (j) => { try { window.H.hour(j.hour || 16.7); const keep = await new Function('g', 'j', 'H', 'return (async()=>{' + j.js + '})()')(window.game, j, window.H); return window.H.shot(j.w, j.h, keep); } catch (e) { return 'EV ' + e.stack; } }, j); if (typeof r === 'string') { console.log(j.n, r.slice(0, 500)); continue; } r.forEach((d, i) => fs.writeFileSync(`${out}/${j.n}${r.length > 1 ? ['_bg', '_0', '_1'][i] : ''}.png`, Buffer.from(d.split(',')[1], 'base64'))); console.log(j.n, Date.now() - t); }
  await b.close();
})();
