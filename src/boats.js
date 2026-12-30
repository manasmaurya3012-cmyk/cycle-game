// The boats: three small ones and the big yacht, in several colours, moored, at anchor, on their rounds and under the hand of the player. Shapes: boatkit.js, superyacht.js. Every one has decks one can stand on (vessel.js).
// All boats of a kind are drawn as instances, in three levels of detail. The colours of the single boat come with its instance.
import * as THREE from 'three';
import { small, Kit, half, WHITE, BLACK, CHROME, DARK } from './boatkit.js';
import { superyacht, halfY, Y } from './superyacht.js';
import { Hull, rock } from './vessel.js';
import { Pool, kitMaterial, KV } from './pools.js';
import { DOCKS, Frame } from './coast.js';
import { SEA } from './plan.js';
import { ease } from './physics.js';
import { shared } from './materials.js';
const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(), ONE = new THREE.Vector3(1, 1, 1);
// how they go. top: m/s, acc: pull of the engines, turn: how fast they come round, quick: how soon the hull answers, heel: lean in a turn, rise: how the bow lifts; cam: [behind, above, height of what it looks at]; spray, wake: half width of the track
export const KINDS = {
  racer: { n: 'Racer', top: 33, acc: 8.6, turn: 1.02, quick: 2.6, heel: .30, rise: .075, lift: .24, m: 3, cam: [11.5, .20, 1.8], spray: 1.9, wake: 1.7, big: .85, snd: [.50, 'v8', 1.0] },
  arrow: { n: 'Arrow', top: 28, acc: 7.8, turn: 1.12, quick: 2.9, heel: .32, rise: .070, lift: .20, m: 2.2, cam: [10, .20, 1.7], spray: 1.4, wake: 1.45, big: 1, snd: [.62, 'v8', .95] },
  marlin: { n: 'Marlin', top: 21, acc: 5.2, turn: .92, quick: 2.1, heel: .20, rise: .060, lift: .16, m: 2.6, cam: [11.5, .22, 2.0], spray: 1.0, wake: 1.5, big: .9, snd: [.66, 'v6', .85] },
  yacht: { n: 'Yacht', top: 11, acc: 1.05, turn: .17, quick: .55, heel: -.05, rise: .008, lift: 0, m: 60, cam: [47, .30, 6], spray: 1.2, wake: 4.8, big: .22, snd: [.30, 'v8', .9] } };
// colours: hull, trim
const PAL = { racer: [[[.012, .012, .014], [.50, .012, .010]], [[.62, .62, .61], [.50, .012, .010]], [[.012, .030, .085], [.60, .36, .02]], [[.030, .032, .036], [.03, .34, .42]]], arrow: [[[.014, .014, .016], [.80, .16, .012]], [[.60, .60, .58], [.03, .16, .36]], [[.020, .10, .13], [.72, .50, .06]], [[.05, .05, .055], [.42, .52, .04]]], marlin: [[[.30, .56, .62], [.05, .16, .24]], [[.62, .60, .54], [.30, .09, .04]], [[.10, .24, .16], [.62, .60, .50]], [[.46, .52, .58], [.02, .05, .14]]], yacht: [[[.74, .74, .73], [.05, .12, .20]], [[.045, .060, .085], [.52, .40, .20]], [[.60, .57, .51], [.10, .06, .04]]] };
const pack = (c) => c.reduce((s, v) => s * 256 + Math.round(Math.sqrt(v) * 255), 0);
// the kit surface; two marks in the shape become the colours of the boat, and all of it turns to char
const VP = `vK = _k; vI = vec4(0.); { vec2 mk = _k.rg*255.; if (_k.b < .001 && mk.x + mk.y > 2.5 && mk.x + mk.y < 3.5 && mk.x*mk.y < .5) { float q = mk.x > 1. ? _i.x : _i.y; vK.rgb = vec3(floor(q/65536.), floor(mod(q, 65536.)/256.), mod(q, 256.))/255.; } if (_i.z > .01) { float a = .5 + .5*sin(position.x*9. + position.z*5.)*cos(position.y*11. - position.z*7.); vK = vec4(mix(vK.rgb, vec3(.09 + .15*a, .09 + .12*a, .09 + .11*a), min(1., _i.z*3.)), .93); } }`;
const paint = (env, probe, flood) => kitMaterial(env, probe, 'dyn', false, 0, flood, 0, 0, VP);
export class Boats {
  constructor(scene, world, lit, env, probe, glass) {
    this.world = world; this.list = []; this.scene = scene; const mat = paint(env, probe, 0), hall = paint(env, probe, .42), P = (b, m, n, o) => new Pool(scene, b.geo(), m, n, { sea: 'boat', receive: true, ...o }); this.K = {};
    for (const k of ['racer', 'arrow', 'marlin']) { const s = small(k), T = s.T; this.K[k] = { s, k, L: T.L, hx: T.B, near: P(s.near, mat, 7, { shadow: true }), mid: P(small(k, 1), mat, 16, { shadow: true }), far: P(s.far, mat, 60), lit: P(s.lit, lit, 40), glass: P(s.glass, glass, 16, { order: 4 }), shape: [.045, .13, .23, .33, .44, .55, .66, .77, .87, .94].map((t) => [-(T.L - 2 * T.L * t), 0, Math.max(.35, half(T, t) - .04)]), d: s.deck }; }
    { const s = superyacht(); this.K.yacht = { s, k: 'yacht', L: Y.L, hx: Y.B, near: P(s.near, hall, 3, { shadow: true }), room: P(s.room, hall, 2), far: P(s.far, mat, 8), lit: P(s.lit, lit, 8), win: P(s.win, lit, 8), glass: P(s.glass, glass, 4, { order: 4 }), shape: [22.6, 15.5, 9, 2.5, -4, -9, -13, -16.6, -20, -23, -25.4].map((z) => [-z, 0, Math.max(.6, halfY(z) - .1)]), d: s.deck }; }
    this.dark = P(this.K.racer.s.eng, mat, 34, { shadow: true }); this.white = P(this.K.marlin.s.eng, mat, 10, { shadow: true });
    const w = new Kit(); w.paint(DARK, .5).tube(Array.from({ length: 19 }, (_, i) => [Math.cos(i / 18 * 6.2832) * .185, Math.sin(i / 18 * 6.2832) * .185, 0]), .016, 6).paint(CHROME, .25, 1); for (let k = 0; k < 3; k++) { const a = k * 2.0944 + 1.571; w.strut([0, 0, .03], [Math.cos(a) * .18, Math.sin(a) * .18, 0], .011, 5); } w.paint(DARK, .4).cyl(0, 0, .02, .001, .001, 3).pad(-.045, -.045, .01, .045, .045, .05, .02).strut([0, 0, .02], [0, -.02, -.14], .02, 6); this.wheels = P(w, mat, 14);
    // whoever steers the boats on their rounds: a figure in a cap and a life vest, seated, hands on the wheel
    const h = new Kit(1), skin = [.34, .19, .11]; h.paint([.10, .12, .16], .8).pad(-.18, -.10, -.12, .18, .10, .16, .05); for (const s of [-1, 1]) h.strut([s * .10, 0, 0], [s * .12, .02, -.42], .080, 6).strut([s * .12, .02, -.42], [s * .12, -.40, -.36], .060, 6).paint(DARK, .6).pad(s * .12 - .05, -.50, -.52, s * .12 + .05, -.40, -.28, .02).paint([.10, .12, .16], .8); h.paint([.72, .20, .03], .8).pad(-.20, .08, -.13, .20, .58, .13, .06, .92); for (const s of [-1, 1]) h.paint([.62, .62, .60], .8).strut([s * .22, .52, 0], [s * .27, .28, -.20], .052, 6).paint(skin, .7).strut([s * .27, .28, -.20], [s * .16, .36, -.46], .038, 6); h.paint(skin, .7).strut([0, .56, 0], [0, .66, -.01], .052, 6).ball(0, .76, -.02, .105, 8, 1.2).paint([.03, .06, .12], .7).pad(-.115, .79, -.13, .115, .89, .11, .04).box(-.09, .79, -.22, .09, .805, -.10); this.crew = P(h, mat, 12, { shadow: true });
    this.moor();
  }
  // a boat that lies somewhere. c: its colours
  add(kind, x, z, yaw, c = 0, o = {}) {
    const K = this.K[kind], T = KINDS[kind], b = { k: 'boat', kind: 'car', kind2: 'boat', boat: kind, T, Q: K, x, z, yaw, v: 0, y: SEA, wy: SEA, hx: K.hx, hz: K.L, round: .9, w: 0, pt: 0, rl: 0, st: 0, ped: 0, rpm: 0, shape: K.shape, hp: 100, m: T.m, mesh: { visible: true, traverse() {} }, a: pack(PAL[kind][c][0]), b: pack(PAL[kind][c][1]), s: (x * 7.3 + z * 3.1) % 10, c, ...o };
    b.hull = new Hull(K.d, this.world, b); b.home = { x, y: SEA, z, yaw }; b.char = (on) => { b.burnt_ = on ? 1 : 0; }; b.hull.set(x, SEA, z, yaw); this.list.push(b); return b;
  }
  // may something L long lie here? there must be water under all of it
  room(x, z, yaw, L, B, deep) { const s = Math.sin(yaw), c = Math.cos(yaw); for (const a of [-1, -.5, 0, .5, 1]) for (const e of [-1, 0, 1]) if (this.world.base(x + s * a * L + c * e * B, z + c * a * L - s * e * B) > deep) return false; return true; }
  moor() {
    const KIND = ['racer', 'marlin', 'arrow'], n = { racer: 0, arrow: 0, marlin: 0, yacht: 0 }; let i = 0; this.parked = []; const put = (k, x, z, yaw) => { const b = this.add(k, x, z, yaw, n[k]++ % PAL[k].length); this.parked.push(b); return b; };
    DOCKS.forEach((d, q) => { const F = new Frame(d.x, d.y, Math.atan2(d.uy, d.ux)), out = Math.atan2(d.uy, d.ux) - Math.PI / 2, L = d.L;
      // at the end of the dock: the big yacht with its stern to it, or a small boat across
      if (q === 0 || q === 5) { const p = F.pt(L + Y.L + .10, 0); put('yacht', p[0], -p[1], out); } else { const k = KIND[i++ % 3], p = F.pt(L + this.K[k].hx + .42, 0); put(k, p[0], -p[1], out + Math.PI / 2); }
      // along both sides
      for (const a of L > 50 ? [19.5, 35.5] : [15.5, 31.5]) for (const s of [-1, 1]) { if (a + 8 > L) continue; const k = KIND[i++ % 3], B = this.K[k].hx, p = F.pt(a, s * (d.w + B + .46)), z = -p[1]; if (!this.room(p[0], z, out, this.K[k].L, B, -3.05)) { i--; continue; } put(k, p[0], z, out + (s > 0 ? 0 : Math.PI) * ((i & 1) ? 1 : 0)); }
    });
    // at anchor in the two bays
    let r = 5; const R = () => (r = r * 16807 % 2147483647) / 2147483647, bays = [[60, 470, 190, 110, 7], [-560, 1690, 130, 150, 5]]; for (const [x, z, w, h, m] of bays) { const L = []; for (let t = 0; t < 200 && L.length < m; t++) { const p = [x + R() * w, z + R() * h, R() * 6.28]; if (L.some((o) => Math.hypot(o[0] - p[0], o[1] - p[1]) < 20) || !this.room(p[0], p[1], p[2], 8, 3, -3.1)) continue; L.push(p); put(KIND[i++ % 3], ...p); } }
  }
  // whatever lies still rocks a little; far away it does not even do that
  move(dt, cx, cz, mine) { this.turn_ = (this.turn_ || 0) + 1; for (const b of this.parked) { if (b.hull.off = !b.mesh.visible) { for (const r of this.world.riders) if (r.on === b.hull) r.on = null; continue; } if (Math.abs(b.hull.x - b.x) + Math.abs(b.hull.z - b.z) > 3 && b !== mine) { this.ride(b, 0, true); continue; } if (b === mine) continue; const d = Math.hypot(b.x - cx, b.z - cz); if (d < 80 || d < 240 && ((this.turn_ + (b.s * 97 | 0)) % 3 === 0)) this.ride(b, d < 80 ? dt : dt * 3); } }
  // how it lies in the water. A fast boat lifts its bow and rides on the crests, a heavy one hardly moves
  ride(b, dt, jump) {
    const T = b.T, sp = Math.abs(b.v), u = Math.min(1, sp / T.top), [y, p, r] = rock(b.x, b.z, b.yaw, b.hz, b.hx, T.big), k = dt ? 1 - Math.exp(-dt * (T.big < .5 ? 1.6 : 5)) : 1, plane = Math.min(1, sp / (T.top * .32)), slap = sp > 12 && T.lift ? Math.sin(shared.uTime.value * (7 + sp * .12) + b.s) * .008 * u : 0;
    const wy = y + plane * T.lift * (.35 + .65 * u), pt = p * (1 - .55 * plane) + T.rise * plane * (1.25 - .75 * u) + (b.acc_ || 0) * .006 * (T.big > .5 ? 1 : .15) + slap, rl = r * (1 - .3 * plane) + b.w * Math.min(1, sp / (T.top * .35)) * T.heel; b.wy += (wy - b.wy) * k; b.pt += (pt - b.pt) * k; b.rl += (rl - b.rl) * k; if (jump) { b.wy = wy; b.pt = pt; b.rl = rl; }
    b.hull.set(b.x, b.wy - (b.sink || 0), b.z, b.yaw, b.pt - (b.sink || 0) * .10, b.rl + (b.burnt_ ? .10 : 0), jump);
  }
  // seen from (x, z): only what is near is drawn, the nearest with all their detail
  draw(cam, dt, k, night, glow, me, inside) {
    const cx = cam.position.x, cy = cam.position.y, cz = cam.position.z, N = Object.values(this.K), ALL = this.pools ||= [...N.flatMap((q) => [q.near, q.mid, q.far, q.room, q.lit, q.win, q.glass]), this.dark, this.white, this.wheels, this.crew].filter(Boolean); for (const p of ALL) p.begin(); const L = this.L ||= []; L.length = 0;
    for (const b of this.list) { if (!b.mesh.visible) continue; b.far = Math.hypot(b.x - cx, b.z - cz, Math.max(0, cy - 12)); if (b.far < (b.boat === 'yacht' ? 1700 : 800)) L.push(b); } L.sort((p, q) => p.far - q.far); const cnt = { racer: 0, arrow: 0, marlin: 0, yacht: 0 }, midc = { ...cnt };
    for (const b of L) {
      const K = b.Q, e = b.hull.m.elements, d = b.far - K.L * .6, i = [b.a, b.b, b.burnt_ || 0, 0], big = b.boat === 'yacht', mine = b === me; const near = d < (big ? 75 : 17) * k && cnt[b.boat] < (big ? 3 : 5) || mine, mid = !near && !big && d < 60 * k && midc[b.boat] < 16;
      if (near) { cnt[b.boat]++; K.near.put(e, 0, ...i); } else if (mid) { midc[b.boat]++; K.mid.put(e, 0, ...i); } else K.far.put(e, 0, ...i); if ((near || mid) && !b.burnt_) K.glass.put(e, 0, ...i); if (big && near && d < 45 * k + 12) K.room.put(e, 0, ...i); if (!b.burnt_ && (night > .1 || big) && d < 500) { K.lit.put(e, 0, ...i); if (big) { const p = d < 0 ? b.hull.in(cx, cy, cz) : null; if (!p || Math.abs(p[0]) > 3.8 || p[2] < -7.4 || p[2] > 10.4 || p[1] < 2 || p[1] > 8.2) K.win.put(e, 0, ...i); } }      // lit windows as they are seen from outside: from the rooms one looks out through the glass
      if (near && !big) { const T = K.s.T, P = b.boat === 'marlin' ? this.white : this.dark, st = b.es = ease(b.es || 0, Math.max(-.5, Math.min(.5, -(b.st || 0) * .5)), 6, dt), tr = b.tr = ease(b.tr || 0, (b.idle ? .42 : .02 + .08 * Math.min(1, Math.abs(b.v) / 15)), 1.6, dt), sh = b.ped > .02 ? Math.sin(shared.uTime.value * 61 + b.s) * .004 : 0; for (const [x, y, z] of K.s.engs) { M.compose(V.set(x, y + sh, z), Q.setFromEuler(E.set(-tr, st, 0, 'YXZ')), ONE).premultiply(b.hull.m); P.put(M.elements, 0, ...i); } }
      if (near && !mine && !b.burnt_) this.wheel(b, i); if (b.crew && (near || mid)) { const h = K.s.helm; M.makeTranslation(h.x, h.y + h.seat + .10, h.z).premultiply(b.hull.m); this.crew.put(M.elements, 0, 0, 0, 0, 0); }
      if (night > .15 && !b.burnt_) { const p = (x, y, z, ...c) => { const q = b.hull.out(x, y, z); glow.put(q[0], q[1], q[2], ...c); }; if (big) { p(0, 14.6, 4.6, 2, 1.9, 1.6, 1.8); if (d < 420) for (const [x, y, z, ...c] of LAMPS) p(x, y, z, ...c); } else if (d < 260) { const h = K.s.T.fy + 2.5; p(0, h, 0, 1.6, 1.5, 1.2, .8); p(-K.hx * .5, 1.2, -K.L * .8, 1.6, .1, .06, .5); p(K.hx * .5, 1.2, -K.L * .8, .1, 1.2, .4, .5); } }
    } for (const p of ALL) p.end();
  }
  wheel(b, i, turn = 0) { const w = b.Q.s.wheel; M.compose(V.set(...w), Q.setFromEuler(E.set(-.50, 0, (b.st || 0) * 1.5, 'XYZ')), ONE).premultiply(b.hull.m); this.wheels.put(M.elements, 0, ...i); }
  // what one can do on board: take the wheel of a boat of one's own, sit down, fish
  near(me) {
    const H = me.on, b = H?.own; if (!H || !H.seats) return null; const p = H.in(me.x, me.y, me.z), s = H.seats, free = b && !b.crew && b.hp > 0 && this.list.includes(b); if (free) { const h = b.Q.s.helm, d = Math.hypot(p[0] - h.x, p[2] - h.z); if (Math.abs(p[1] - h.y) < .8 && d < (b.boat === 'yacht' ? 1.7 : 1.55) && !(b.boat === 'marlin' && p[2] > 2)) return b; }
    if (free && b.Q.s.T?.fish && Math.abs(b.v) < 1) { const f = b.Q.s.T.fish; if (Math.hypot(p[0] - f.x, p[2] - f.z) < 1.15) return { act: 'Fish', fish: b }; }
    let best = null, q = 1.0; for (const o of s) { if (Math.abs(p[1] - o.s.y) > .6) continue; const d = Math.hypot(p[0] - o.s.x, p[2] - o.s.z); if (d < q) { q = d; best = o; } } if (best) { best.bench = 1; return best; }
    if (free && b.boat !== 'yacht') { const e = this.shore(b, me); if (e) return { act: 'Get off', step: e }; } return null;
  }
  // firm ground beside a small boat: the dock, or another deck
  shore(b, me) { const W = this.world, s = Math.sin(b.yaw), c = Math.cos(b.yaw); let best = null, bd = 3.4; for (const q of [-1, 1]) for (let f = -b.hz * .7; f <= b.hz * .7; f += .8) for (const a of [.75, 1.25]) { const x = b.x + c * q * (b.hx + a) + s * f, z = b.z - s * q * (b.hx + a) + c * f, d = me ? Math.hypot(x - me.x, z - me.z) : Math.abs(f - b.Q.s.helm.z) * .5 + a; if (d >= bd) continue; const h = W.height(x, z, SEA + 1.3); if (W.under === b.hull || h < SEA + .05 || W.hit(x, z, .3, { y: h })) continue; best = [x, z, h]; bd = d; } return best; }
}
// lamps of the yacht after dark: what they throw round them
const LAMPS = [[0, 5.0, 13.8, 1.7, 1.2, .6, 2.6], [0, 7.8, 11, 1.7, 1.2, .6, 2.4], [0, 10.4, 4, 1.6, 1.15, .6, 2.2], [-4, 5.0, 0, 1.2, .85, .42, 1.6], [4, 5.0, 0, 1.2, .85, .42, 1.6], ...[-1, 1].flatMap((s) => [[s * 3, .2, 28.2, .16, .75, 2.4, 5.5], ...[[5.6, 20], [5.8, 13], [5.8, 6], [5.7, -1], [5.2, -8], [4.0, -14]].map(([x, z]) => [s * x, .2, z, .14, .66, 2.2, 5])])];
