// Low, Medium, High: how much the phone has to draw. One place decides it; the shaders read QL (0, 1, 2), everything else reads `tier`.
// ql: how rich the shaders are. min/max: picture size against the screen's own points. msaa: edge smoothing. bloom: rings of glow.
// lod: how near a thing must be for its full shape. shadow: size of the live shadow map (0 off), every: drawn every n-th frame
export const TIERS = {
  low: { k: 'low', n: 'Low', ql: 0, min: .62, max: 1, msaa: 0, bloom: 2, shadow: 0, every: 1, lod: .5, near: .42, cars: 7, people: .4, relief: 0, lite: true },
  med: { k: 'med', n: 'Medium', ql: 1, min: .75, max: 1.25, msaa: 2, bloom: 3, shadow: 512, every: 2, lod: .72, near: .62, cars: 10, people: .7, relief: 24, lite: false },
  high: { k: 'high', n: 'High', ql: 2, min: .9, max: 1.75, msaa: 4, bloom: 3, shadow: 1024, every: 1, lod: 1, near: 1, cars: 14, people: 1, relief: 50, lite: false },
};
// what Auto does with it, in small steps, the least visible first. PIX: what the graphics chip has to paint (px: picture size against the screen's own points). THINGS: how much there is to paint.
// c: how much one sees of the step. Up to 8 nobody notices while playing
const PIX = [
  { ql: 2, px: 1.75, msaa: 4, bloom: 3, shadow: 1024, every: 1, c: 0 }, { px: 1.55, c: 1 }, { px: 1.4, every: 2, c: 2 }, { px: 1.25, msaa: 2, c: 3 },
  { ql: 1, px: 1.25, msaa: 2, bloom: 3, shadow: 512, every: 2, c: 5 }, { px: 1.12, c: 5 }, { px: 1, c: 6 }, { px: .9, c: 7 }, { px: .85, every: 3, bloom: 2, c: 8 },
  { ql: 0, px: 1, msaa: 0, bloom: 2, shadow: 0, every: 1, c: 10 }, { px: .9, c: 10 }, { px: .8, c: 11 }, { px: .72, c: 12 }, { px: .66, c: 13 }, { px: .62, c: 14 }].map((o, i, L) => i ? L[i] = { ...L[i - 1], ...o } : o);
const THINGS = [
  { lod: 1, near: 1, people: 1, cars: 14, relief: 50, lite: false, c: 0 }, { lod: .86, near: .8, people: .85, cars: 12, relief: 36, lite: false, c: 2 }, { lod: .72, near: .62, people: .7, cars: 10, relief: 24, lite: false, c: 4 },
  { lod: .62, near: .52, people: .55, cars: 9, relief: 12, lite: false, c: 7 }, { lod: .5, near: .42, people: .4, cars: 7, relief: 0, lite: true, c: 9 }, { lod: .45, near: .42, people: .32, cars: 6, relief: 0, lite: true, c: 12 }, { lod: .4, near: .42, people: .26, cars: 5, relief: 0, lite: true, c: 14 }];
const FROM = { high: [0, 0], med: [4, 2], low: [9, 4] }, NAME = ['low', 'med', 'high'];
export const quality = { tier: TIERS.high, squeeze: false };      // squeeze: textures packed for the graphics chip of a phone
const mats = new Set();
// every material whose shader asks for QL signs up here
export function rich(m) { m.defines = { ...m.defines, QL: quality.tier.ql }; mats.add(m); m.addEventListener('dispose', () => mats.delete(m)); return m; }
// soft: the shaders are not touched here, Swap changes them bit by bit
export function setTier(k, soft) { const old = quality.tier.ql; quality.tier = typeof k === 'object' ? k : TIERS[k] || TIERS.high; if (old !== quality.tier.ql && !soft) for (const m of mats) { m.defines.QL = quality.tier.ql; m.needsUpdate = true; } return quality.tier; }
// what the graphics chip is called tells roughly what it can do. Unknown phones start in the middle; the first seconds of play correct it
export function guess(gl) {
  let n = ''; try { const e = gl.getExtension('WEBGL_debug_renderer_info'); n = String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { /* the browser keeps it to itself */ }
  const ua = navigator.userAgent, phone = /Android|iPhone|iPad|Mobile/i.test(ua) || navigator.maxTouchPoints > 1 && matchMedia?.('(pointer: coarse)').matches, ram = navigator.deviceMemory || 4, cores = navigator.hardwareConcurrency || 4, num = (r) => +(n.match(r)?.[1] || 0);
  let k = phone ? 'med' : 'high'; const a = num(/Adreno\D*(\d{3})/i), g = num(/Mali-G(\d+)/i);
  const soft = /SwiftShader|llvmpipe|softpipe|Software|Basic Render/i.test(n); if (soft) k = 'low';
  else if (a) k = a >= 740 ? 'high' : a >= 640 && a !== 702 && a !== 710 ? 'med' : a === 710 || a === 720 ? 'med' : 'low';
  else if (g) k = /Immortalis/i.test(n) || g >= 715 && g < 1000 ? 'high' : g >= 610 || g === 76 || g === 77 || g === 78 ? 'med' : 'low';
  else if (/Mali-[T4]/i.test(n) || /PowerVR/i.test(n)) k = 'low'; else if (/Xclipse/i.test(n)) k = num(/Xclipse\s*(\d+)/i) >= 920 ? 'high' : 'med';
  else if (/Apple/i.test(n) && phone) k = cores >= 6 ? 'high' : 'med'; else if (!phone && /Intel/i.test(n) && !/Arc/i.test(n)) k = 'med';
  if (phone && (ram <= 3 || cores <= 4) && k !== 'low') k = k === 'high' ? 'med' : 'low';
  if (phone && k === 'high') k = 'med';      // High on a phone is for the one who asks for it: 45 frames come first
  // where Auto begins: a laptop whose graphics are built into the processor starts with a picture a little smaller
  const from = [...FROM[k]]; if (soft) from[0] = 14; else if (!phone && /Intel/i.test(n) && !/Arc|Iris|Xe/i.test(n)) from[0] = 7;
  return { k, name: n, phone, soft, from, weak: !phone && !soft && k !== 'high' };
}
// Watches the frame rate and keeps it at thirty and more, better near fifty, with as much to see as the machine can bear. One small step at a time; if a step brought nothing, the brake is
// somewhere else: it is taken back and the other list is tried. Up again only after a long time with room to spare, and not a second time where that went wrong before.
// g: { S, set(tier) }. What was found is kept for this machine
const KEY = 'hc-fit', W = 1.2, OK = 45, MUST = 32;
export class Keeper {
  constructor(g) { this.g = g; this.at = [0, 0]; this.top = [0, 0]; this.fast = 0; this.T = []; this.t = this.work = 0; this.fresh(); }
  fresh() { this.rest = 2; this.bad = this.good = this.age = this.calm = 0; this.miss = [0, 0]; this.dead = [0, 0]; this.try_ = null; this.up = null; this.wait = 12; this.no = {}; this.flat = 0; this.span = [75, 75]; }
  // g0: what guess() said. old: level found by an earlier version of the game
  start(g0, old) {
    this.id = g0.name + (g0.phone ? '' : ' ' + (screen.width > 1700 ? 'L' : 'M')); this.top = [...FROM[g0.k]]; this.at = [...g0.from]; this.low = g0.soft ? .5 : .62; let m = null; try { m = JSON.parse(localStorage.getItem(KEY)); } catch { /* nothing kept */ }
    if (m && m.id === this.id && m.at?.every((v, i) => v >= 0 && v < [PIX, THINGS][i].length)) { this.at = m.at.map((v, i) => Math.max(v, this.top[i])); this.no = m.no || {}; if (!(Date.now() - m.when < 3 * 864e5)) this.no = {}; else this.flat = m.flat || 0; }
    else if (FROM[old] && FROM[old][0] > this.at[0]) this.at = [...FROM[old]]; this.fresh_ = !m; return this;
  }
  keep() { try { localStorage.setItem(KEY, JSON.stringify({ id: this.id, at: this.next || this.at, no: this.no, flat: this.flat, when: Date.now() })); } catch { /* private window */ } }
  px(p = this.at[0]) { return Math.min(PIX[p].px, devicePixelRatio || 1); }
  tier() { const [p, s] = this.at, a = PIX[p], k = NAME[a.ql]; return { ...THINGS[s], ...a, k, n: TIERS[k].n, min: this.low, max: Math.max(this.px(FROM[k][0]), a.px) }; }
  // the next place on list a (0 PIX, 1 THINGS) that makes a difference on this screen
  step(a, d) { const L = [PIX, THINGS][a]; let i = this.at[a]; const now = i, same = (x, y) => { for (const k in x) if (k !== 'c' && (k === 'px' ? Math.min(x.px, devicePixelRatio || 1) !== Math.min(y.px, devicePixelRatio || 1) : x[k] !== y[k])) return false; return true; }; do i += d; while (L[i] && same(L[i], L[now])); return L[i] && (d > 0 || i >= this.top[a]) ? i : -1; }
  go(a, i) { this.at[a] = i; this.g.set(this.tier()); this.calm = 0; }
  // raw: seconds since the last picture. work: how much of it our own code took. menu: the menu runs at thirty on purpose
  frame(raw, work = 0, menu = false) {
    if (raw > .5) { this.T.length = this.t = this.work = 0; return 0; } this.T.push(raw); this.t += raw; this.work += Math.min(work, raw); if (this.t < W) return 0;
    const n = this.T.length, f = n / this.t, busy = this.work / this.t; this.T.sort((a, b) => a - b); let q = 0; const m = Math.max(1, Math.floor(n * .88)); for (let i = 0; i < m; i++) q += this.T[i]; const F = m / q; this.T.length = this.t = this.work = 0; this.age += W; this.f = F; this.busy = busy; if (this.rest > 0) { this.rest--; return f; }
    if (this.g.S.gfx === 'auto') this.think(menu ? F > 25.5 ? 48 : F : F, busy, menu); else this.hand_(F); return f;
  }
  think(f, busy, menu) {
    this.calm += W; for (const a of [0, 1]) if (this.dead[a] > 0) this.dead[a] -= W; if (this.calm > 14 && this.calm < 14 + W * 1.01) this.keep();
    // flat: no step brought anything here (a browser held at thirty, or the brake is something this file cannot loosen). Left alone until it gets clearly slower than it was
    if (this.flat) { if (f > this.flat * .8 && f < OK) return; if (f < this.flat * .8 ? ++this.bad < 4 : ++this.bad < 3) return; this.flat = 0; this.bad = 0; this.dead = [0, 0]; }
    // did the last step down help?
    if (this.try_) { const t = this.try_; t.n++; t.f += f; if (t.n < 2 && f > 24) return; this.try_ = null; const a = t.a, g = t.f / t.n / t.f0; if (g < 1.035) { this.miss[a] += t.k; if (this.miss[a] >= 3 && f < OK) { this.dead[a] = this.span[a]; this.span[a] *= 4; this.miss[a] = 0; const b = this.mark[a]; if (b < this.at[a]) { this.go(a, b); this.rest = 1; } if (this.dead[1 - a] > 0 || this.step(1 - a, 1) < 0) { this.flat = t.f0; this.keep(); } return; } } else { this.miss[a] = 0; this.mark[a] = this.at[a]; } }
    if (this.up) { const u = this.up; if (f < OK) { if (++u.bad > 1 || f < 34) { this.up = null; const k = u.a + ':' + u.to; this.no[k] = (this.no[k] || 0) + 1; this.wait = Math.min(240, this.wait * 2.5); this.go(u.a, u.from); this.rest = 1; this.bad = this.good = 0; return; } } else if ((u.n -= 1) < 0) this.up = null; else u.bad = 0; }
    const low = f < MUST; if (f < OK) { this.bad++; this.good = 0; } else { this.bad = 0; this.good = f > 56 && !menu && busy < .6 ? this.good + 1 : 0; }
    if (this.bad >= (this.age < 25 || f < 22 ? 1 : 2)) {
      let b = -1, bc = 1e9; for (const a of [0, 1]) { if (this.dead[a] > 0) continue; const i = this.step(a, 1); if (i < 0) continue; const c = [PIX, THINGS][a][i].c; if (!low && c > 8) continue; const v = c - (a ? busy > .6 ? 6 : 0 : busy < .35 ? 3 : 0); if (v < bc) { bc = v; b = a; } }
      if (b < 0) return; this.bad = 0; this.mark ||= [...this.at]; if (!this.miss[b]) this.mark[b] = this.at[b]; let k = f < 17 ? 3 : f < 25 ? 2 : 1, i = this.at[b]; const z = i; for (let n = 0; n < k; n++) { const j = this.step(b, 1); if (j < 0 || !low && [PIX, THINGS][b][j].c > 8) break; this.at[b] = i = j; } this.at[b] = z; k = i - z; if (!k) return;
      this.try_ = { a: b, k, f0: f, f: 0, n: 0 }; this.up = null; this.go(b, i); this.rest = 1;
    } else if (this.good * W >= this.wait) {
      let b = -1, bc = 0; for (const a of [0, 1]) { const i = this.step(a, -1); if (i < 0 || (this.no[a + ':' + i] || 0) > 0) continue; const c = [PIX, THINGS][a][this.at[a]].c; if (c > bc) { bc = c; b = a; } } this.good = 0; if (b < 0) return; const i = this.step(b, -1);
      if (!b && PIX[i].shadow && !this.g.lit()) { this.next = [i, this.at[1]]; this.keep(); this.top[0] = this.at[0]; return; }      // live shadows need other shaders all at once: from the next start on
      this.up = { a: b, from: this.at[b], to: i, n: 75, bad: 0 }; this.wait = Math.min(240, this.wait * 1.5); this.go(b, i); this.rest = 1;
    }
  }
  // Low, Medium and High by hand: only the size of the picture gives way, inside what belongs to the level
  hand_(f) { const S = this.g.S, T = quality.tier, top = Math.min(T.max, devicePixelRatio || 1); if (this.fixed) return; if (f < OK) { this.bad++; this.good = 0; } else { this.bad = 0; this.good = f > 56 ? this.good + 1 : 0; } if (this.bad >= 2 && S.scale > T.min + .02) { this.bad = 0; this.rest = 1; this.g.size(Math.max(T.min, S.scale * .92)); this.wait = Math.min(240, this.wait * 1.6); } else if (this.good * W >= this.wait && S.scale < top - .02) { this.good = 0; this.rest = 1; this.g.size(Math.min(top, S.scale * 1.06)); } }
}
// Other shaders for every material in sight without a stop: they are made one at a time beside the game, the browser gets time to finish them, and then the materials change over a few in every picture
export class Swap {
  // o: { renderer, scene, cam, to() }   to: the picture the world is painted into
  constructor(o) { this.o = o; this.L = null; }
  // same: nothing to do any more
  to_(ql) { this.ql = ql; this.L = null; this.k = this.rest = 0; }
  list() { const M = new Map(), P = this.o.renderer.properties; this.o.scene.traverse((o) => { if (!o.material) return; for (const m of Array.isArray(o.material) ? o.material : [o.material]) { if (!mats.has(m) || m.defines.QL === this.ql) continue; let e = M.get(m); if (!e) M.set(m, e = { m, L: [], K: new Set(), live: !!P.get(m).currentProgram }); const k = [o.isInstancedMesh, !!o.instanceColor, o.isSkinnedMesh, o.receiveShadow, !!o.morphTargetInfluences, !!o.geometry?.attributes.color, !!o.geometry?.attributes.uv1].join(); if (!e.K.has(k)) { e.K.add(k); e.L.push(o); } } }); return [...M.values()]; }
  tick() {
    if (this.ql === undefined) return; if (performance.now() < this.rest) return;
    if (!this.L) { this.L = this.list(); for (const e of this.L) if (!e.live) this.turn(e.m); this.L = this.L.filter((e) => e.live); for (const m of mats) if (m.defines.QL !== this.ql && !this.L.some((e) => e.m === m)) this.turn(m); this.k = 0; this.over = 0; return; }
    const r = this.o.renderer;
    if (this.k < this.L.length) { const e = this.L[this.k++], t = performance.now(), was = e.m.defines.QL, a = r.getRenderTarget(); r.setRenderTarget(this.o.to()); e.m.defines.QL = this.ql; e.m.needsUpdate = true; const all = { traverse: (f) => e.L.forEach(f), traverseVisible: () => {} }; try { r.compile(all, this.o.cam, this.o.scene); e.p = r.properties.get(e.m).currentProgram; } catch (x) { console.warn(x); } e.m.defines.QL = was; e.m.needsUpdate = true; r.setRenderTarget(a); this.rest = performance.now() + Math.min(600, (performance.now() - t) * 6); return; }
    if (this.over < this.L.length) { let n = 0; for (const e of this.L) { if (e.done || e.p && !e.p.isReady() && (this.late = (this.late || 0) + 1) < 6000) continue; e.done = true; this.over++; this.turn(e.m); if (++n >= 2) break; } return; }
    this.ql = undefined; this.L = null; this.late = 0;
  }
  turn(m) { m.defines.QL = this.ql; m.needsUpdate = true; }
}
