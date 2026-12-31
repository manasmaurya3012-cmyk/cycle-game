// The travellers in the terminal. Each of them is on the way somewhere: in through the door, in line for a counter, in line for security, to a shop, something to eat, a seat,
// and to the gate when the flight is boarding; others come from the baggage belts and go home. Nobody walks through anybody, a line moves up one by one.
import { DOORS, OUTS } from './airport.js';
import { GATES, PORT, BR0, FL, bridgeAt } from './airfield.js';
import { idleOf } from './folk.js';
import { EYE } from './unseen.js';
import { Way, FIRM } from './way.js';
const R = Math.random, U = (a, b) => a + R() * (b - a), hyp = Math.hypot, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), pick = (a) => a[R() * a.length | 0], STEP = .95;
// a line of people: places one behind the other; at: where the first is served (several counters), t: how long that takes
class Line {
  constructor(slots, at, t, face) { this.slots = slots; this.at = at.map((p) => ({ x: p[0], y: p[1], who: null })); this.t = t; this.face = face; this.q = []; }
  get full() { return this.q.length >= this.slots.length; }
  off(m) { const i = this.q.indexOf(m); if (i >= 0) this.q.splice(i, 1); for (const a of this.at) if (a.who === m) a.who = null; }
}
export class Trips {
  constructor(hall, { DESKS, LANES, ARCH, SHOPS, FOODS, CAR }) {
    this.H = hall; this.W = hall.W; this.G = hall.G; this.way = new Way(this.W); this.maps = new Map(); this.L = []; this.budget = 0;
    // counters: one line between the ribbons for each block of them, whoever is first goes to the next free one
    this.desks = DESKS.map(([x0, n]) => { const at = hall.jobs.filter((j) => j.job === 'desk' && j.x > x0 && j.x < x0 + n * 3.3 && Math.abs(j.y - 1401.08) < .1).map((j) => [j.x, 1399.45]).slice(0, 2), e = x0 + n * 3.3 - 1.6, l = new Line(Array.from({ length: 8 }, (_, i) => [x0 + 1.3 + i * STEP, 1397.1]), at, [13, 27], Math.PI); l.into = [e, 1397.1]; l.lead = [[x0 - .1, 1397.2], [x0 - .1, 1398.75]]; l.away = (a) => a.x > x0 + n * 1.65 ? [[a.x + .5, 1398.75], [e, 1398.7], [e + .6, 1396]] : [[a.x - .5, 1398.75], [x0 - .5, 1398.7], [x0 - .9, 1396]]; return l; });
    this.gates_ = LANES.map((y, i) => { const l = new Line(Array.from({ length: 7 }, (_, k) => [555.6 - k * STEP, y + .85]), [[558.6, y + .85]], [5, 9.5], Math.PI / 2); l.on = i === 1 || i === 2; l.lead = []; l.away = () => [[ARCH, y + .85], [563.6, y + .85]]; l.into = [548, y + .85]; return l; });
    this.fly = GATES.map((g, i) => { const X = g + PORT; return new Line(Array.from({ length: 6 }, (_, k) => [X - 4.6, 1425.4 - k * STEP]), [[X - 4.6, 1426.35]], [2, 4], Math.PI); }); this.fly.forEach((l) => { l.lead = []; l.away = () => []; });
    this.eat = FOODS.map(([a, b]) => { const x = (a + b) / 2 - 1.8; const l = new Line(Array.from({ length: 3 }, (_, k) => [x + 1.15 + k * STEP, 1402.85]), [[x, 1402.75]], [7, 14], 0); l.lead = []; l.away = () => [[x - 1, 1403.1]]; return l; });
    this.lines = [...this.desks, ...this.gates_, ...this.fly, ...this.eat]; this.shops = SHOPS.flatMap(([a, b]) => [[(a + b) / 2 - 2.2, 1405.4], [(a + b) / 2 + 1.2, 1405.6]]).map(([x, y]) => ({ x, y, who: null })); this.belts = CAR.flatMap(([x, y]) => [-1, 1].flatMap((s) => [-6, -2.5, 1, 4.5].map((d) => ({ x: x + s * 3.3, y: y + d, yaw: -s * Math.PI / 2, who: null })))); this.view = [648, 712, 780].map((x) => ({ x, y: 1428.9, yaw: Math.PI, who: null }));
  }
  // ---------- who starts where
  fill(n) {
    const H = this.H, add = (o = {}) => { const m = H.person(0, 0, 0, o); m.trip = this; m.b = { k: 'out', t: 0 }; H.folk.push(m); this.L.push(m); return m; }, set = (m, x, y) => { m.x = x; m.z = -y; m.y = FL; };
    for (let i = 0; i < n; i++) {
      const m = add(), r = i / n; if (r < .33) { const s = this.seat(); if (s) { this.sit(m, s); m.b.t = U(5, 80); m.seen_ = 1; } } else if (r < .55) { const l = this.desks[i % 2]; this.join(m, l, true); m.st = 'counter'; } else if (r < .70) { const l = this.gates_[1 + i % 2]; this.join(m, l, true); m.st = 'sec'; } else if (r < .77) { const l = pick(this.eat); if (!l.full) { this.join(m, l, true); m.st = 'eat'; } } else if (r < .84) { const s = pick(this.belts.filter((s) => !s.who)); set(m, s.x, s.y); this.spot(m, s, U(4, 20), 'belt'); m.st = 'arr'; m.yaw = s.yaw; m.b = m.b.then; } else { const x = U(585, 840); set(m, x, U(1409, 1415)); m.st = 'wait'; this.next(m); }
    }
  }
  seat(x) { const S = this.H.seats.filter((s) => !s.who && s !== this.H.taken && -s.z > 1400 && (x === undefined || Math.abs(s.x - x) < 60)); for (let i = 0; i < 5 && S.length; i++) { const s = pick(S); if (this.front(s)) return s; } return null; }
  front(s) {      // where one stands before sitting down; at a table that is beside or behind the stool
    if (s.f_ === undefined) { s.f_ = null; for (const [a, r] of [[0, .62], [Math.PI, .62], [1.57, .66], [-1.57, .66], [Math.PI, .8]]) { const x = s.x - Math.sin(s.yaw + a) * r, z = s.z - Math.cos(s.yaw + a) * r; if (!this.W.hit(x, z, .27, { y: FL }, FIRM)) { s.f_ = [x, -z]; break; } } } return s.f_; }
  sit(m, s) { s.who = m; m.place = s; m.seat = s; m.x = s.x; m.z = s.z; m.y = FL; m.yaw = s.yaw + Math.PI; m.p.mv = 0; m.p.act = pick(['sit', 'sit_p', 'sit_p', 'sit_o', 'sit_t']); m.p.tool = m.p.act === 'sit_p' ? 'phone' : null; m.b = { k: 'sit', t: U(35, 110) }; }
  spot(m, s, t, act) { s.who = m; m.place = s; m.b = { k: 'to', to: [[s.x, s.y]], then: { k: 'spot', t, act, yaw: s.yaw ?? 0 } }; }
  free(m) { if (m.place) { if (m.place.who === m) m.place.who = null; m.place = null; } if (m.line) { m.line.off(m); m.line = null; } m.path = null; }
  // joins a line; now: he already stands in it
  join(m, l, now) { if (l.full) return false; m.line = l; l.q.push(m); m.b = { k: 'line', w: 0, d: U(.1, .7) }; if (now) { const s = l.slots[l.q.length - 1]; m.x = s[0]; m.z = -s[1]; m.y = FL; m.b.in = 1; m.yaw = this.facing(l, l.q.length - 1); } return true; }
  facing(l, i) { const a = l.slots[i], b = i ? l.slots[i - 1] : [2 * a[0] - l.slots[1][0], 2 * a[1] - l.slots[1][1]]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); }
  // ---------- what comes next
  next(m) {
    this.free(m); m.p.act = m.idle ||= /^sit/.test(m.p.act) ? idleOf(m.p.k, R()) : m.p.act; m.p.tool = m.p.up = null; const y = -m.z, least = (L) => L.reduce((a, b) => b.q.length < a.q.length ? b : a); let s;
    if (m.st === 'door') { m.st = 'counter'; const l = least(this.desks.slice(0, 2)); if (R() < .9 && this.join(m, l)) return; m.st = 'sec'; }
    if (m.st === 'counter') m.st = 'sec'; if (m.st === 'sec' && m.x < 561) { const l = least(this.gates_.filter((g) => g.on)); if (this.join(m, l)) return; m.b = { k: 'to', to: [[U(500, 545), U(1408, 1424)]], then: { k: 'spot', t: U(5, 12), act: 'text' } }; return; }
    if (m.st === 'arr') { const x = pick(OUTS); m.b = { k: 'to', to: [[x, 1381], [x, 1374], [x + U(-1, 1), 1364.5], [x + (R() < .5 ? -1 : 1) * U(20, 34), 1361]], then: { k: 'gone' } }; return; }
    if (m.st === 'board') { const g = this.fly.indexOf(m.was); const X = GATES[g] + PORT; if (this.open?.[g]) { m.b = { k: 'to', to: [[X, 1427.6], [X, BR0 + 3], [X, BR0 + 13]], then: { k: 'gone' }, up: g }; return; } }
    if (m.st === 'wait' && (m.n = (m.n || 0) + 1) > 2 && this.hidden(m.x, -m.z)) { m.n = 0; m.hide = true; m.b = { k: 'out', t: U(.5, 4) }; return; }
    m.st = 'wait'; const g = GATES.findIndex((_, i) => this.open?.[i]); if (g >= 0 && R() < .5 && this.fly[g].q.length < 5) { m.st = 'board'; m.was = this.fly[g]; if (this.join(m, m.was)) return; m.st = 'wait'; }
    const r = R(); void y; if (r < .22 && (s = this.shops.filter((s) => !s.who)).length) { this.spot(m, pick(s), U(8, 20), 'look'); return; } if (r < .44) { const l = least(this.eat); if (l.q.length < 3 && this.join(m, l)) return; } if (r < .52 && (s = this.view.filter((s) => !s.who)).length) { this.spot(m, pick(s), U(10, 24), 'look'); return; }
    if ((s = this.seat(R() < .8 ? m.x : undefined))) { s.who = m; m.place = s; m.b = { k: 'to', to: [this.front(s)], then: { k: 'down' } }; return; } m.b = { k: 'to', to: [[U(590, 840), U(1409, 1416)]], then: { k: 'spot', t: U(4, 9), act: 'text' } };
  }
  hidden(x, y) { const e = this.cam.matrixWorld.elements, a = x - this.cam.position.x, b = -y - this.cam.position.z, d = hyp(a, b); return d > this.far + 1 || d > 7 && a * -e[8] + b * -e[10] < d * .3 || d > 30 && EYE.gone(x, -y, 1, 2.6); }
  // ---------- one step
  begin(cam, far, open) { this.cam = cam; this.far = far; this.open = open; this.budget = 1; this.way.left = 2; this.need = 0; if (hyp(cam.position.x - 510, cam.position.z + 1395) < 75) { let n = 0; for (const m of this.L) if (m.b.k === 'out' || m.st === 'door' || m.st === 'counter' || m.st === 'sec') n++; this.need = this.L.length * .45 - n; } const me = this.G.me; this.me = me && !me.cabin && Math.abs((me.y || 0) - FL) < 1.5 ? me : null; for (const l of this.lines) for (const m of l.q) if (m.gone || m.line !== l) { l.off(m); break; } }
  step(m, dt) {
    const b = m.b, p = m.p; if (m.gone) return false; m.hide = false;
    if (b.k === 'out') { m.hide = true; if ((b.t -= dt) > 0) return false; if (R() < .72) { const x = pick(DOORS) + U(-1, 1); let q = null; for (let i = 0; i < 6 && !q; i++) { const c = i ? [x + (R() < .5 ? -1 : 1) * U(12, 38), U(1360, 1364)] : [x, 1364.5]; if (c[0] > 440 && c[0] < 620 && this.hidden(...c) && !this.close(...c)) q = c; } if (!q) { b.t = 1.5; return false; } m.x = q[0]; m.z = -q[1]; m.y = FL; m.st = 'door'; m.yaw = 0; m.b = { k: 'to', to: [[x, 1366], [x, 1374], [x + U(-1, 1), 1384]], then: { k: 'next' } }; } else { const S = this.belts.filter((s) => !s.who && this.hidden(s.x, s.y) && !this.close(s.x, s.y)); if (!S.length) { b.t = 2; return false; } const s = pick(S); m.x = s.x; m.z = -s.y; m.y = FL; m.st = 'arr'; this.spot(m, s, U(6, 22), 'belt'); } return true; }
    if (b.k === 'to') { const q = b.to[0]; if (q && q !== b.q) { b.q = q; b.T = 14 + hyp(q[0] - m.x, q[1] + m.z) * 2; } if (q && (b.T -= dt) < 0) { b.to.shift(); m.path = null; return true; } if (!q) { m.b = b.then; m.b.t0 = 0; return true; } if (this.walk(m, q[0], q[1], dt, b.to.length > 1 || b.then.k === 'next' ? .5 : .16)) b.to.shift(); if (b.up !== undefined) m.y = -m.z > BR0 ? bridgeAt(GATES[b.up], m.x, -m.z) : FL; return true; }
    if (m.st === 'wait' && this.need > 0 && (m.seat || b.k === 'spot' || b.k === 'to') && b.up === undefined && hyp(m.x - this.cam.position.x, m.z - this.cam.position.z) > this.far + 3) { this.need--; this.free(m); m.seat = null; m.n = 0; m.hide = true; m.p.act = m.idle ||= idleOf(m.p.k, R()); m.p.tool = null; m.b = { k: 'out', t: U(0, 7) }; return false; }
    if (b.k === 'next') { this.next(m); return true; }
    if (b.k === 'gone') { this.halt(m, dt); if (this.hidden(m.x, -m.z) || b.t0 === undefined || m.y > .6) { this.free(m); m.y = FL; m.b = { k: 'out', t: U(3, 18) }; m.hide = true; return false; } const s = R() < .5 ? -1 : 1; m.b = { k: 'to', to: [[Math.max(440, Math.min(920, m.x + s * 16)), 1361]], then: { k: 'gone' } }; return true; }
    if (b.k === 'spot') { if (b.act === 'text') { p.act = 'text'; p.tool = 'phone'; } else p.act = m.idle || p.act; this.halt(m, dt, b.yaw); if ((b.t -= dt) < 0) { if (m.st === 'arr' || m.st === 'wait' || m.st === 'sec') this.next(m); else { m.st = 'wait'; this.next(m); } } return true; }
    if (b.k === 'down') { const s = m.place; if (!s || this.H.taken === s) { this.next(m); return true; } this.halt(m, dt, s.yaw + Math.PI); if (Math.abs(wrap(s.yaw + Math.PI - m.yaw)) > .15) return true; b.u = (b.u || 0) + dt / .8; if (b.u0 === undefined) { b.u0 = [m.x, m.z]; p.act = 'sit'; } const k = Math.min(1, b.u), e = k * k * (3 - 2 * k); m.x = b.u0[0] + (s.x - b.u0[0]) * e; m.z = b.u0[1] + (s.z - b.u0[1]) * e; if (k >= 1) this.sit(m, s); return true; }
    if (b.k === 'sit') { p.mv = 0; if ((b.t -= dt) > 0) return true; const s = m.place, f = this.front(s); if (this.close(f[0], f[1], m, .5)) { b.t = 1; return true; } m.seat = null; p.act = m.idle ||= idleOf(p.k, R()); p.tool = null; m.b = { k: 'rise', u: 0, a: [m.x, m.z], f }; return true; }
    if (b.k === 'rise') { b.u += dt / .8; const k = Math.min(1, b.u); m.x = b.a[0] + (b.f[0] - b.a[0]) * k; m.z = b.a[1] + (-b.f[1] - b.a[1]) * k; if (k >= 1) this.next(m); return true; }
    if (b.k === 'line') {
      const l = m.line; if (!l) { this.next(m); return true; } const i = l.q.indexOf(m); if (b.at) {      // being served
        if (b.lead.length) { if (this.walk(m, ...b.lead[0], dt, .35)) b.lead.shift(); return true; } if (!b.here) { if (this.walk(m, b.at.x, b.at.y, dt, .14)) b.here = 1; return true; } this.halt(m, dt, l.face); p.act = R() < dt * .2 ? pick(['talk_a', 'signal', m.idle || 'stand']) : p.act; if ((b.t -= dt) < 0) { b.at.who = null; const w = l.away(b.at); m.line = null; m.was = l; if (this.fly.includes(l)) m.st = 'board'; p.act = m.idle || 'stand'; m.b = { k: 'to', to: w.slice(), then: { k: 'next' } }; } return true;
      }
      const s = l.slots[i]; if (l.into && !b.in) { const e = l.slots[Math.max(0, l.q.length - 1)]; if (Math.abs(-m.z - l.into[1]) < .8 && (l.into[0] - m.x) * Math.sign(l.into[0] - e[0]) > -.6 && Math.abs(m.x - l.into[0]) < 2 || this.walk(m, l.into[0], l.into[1], dt, .5)) b.in = 1; return true; }
      const d = hyp(s[0] - m.x, s[1] + m.z); if (d > .3 && !b.go) { if ((b.w += dt) > b.d) { b.go = 1; b.w = 0; } } if (b.go || d > 2) { if (this.walk(m, s[0], s[1], dt, .1, d < 2.5 ? .75 : 0)) b.go = 0; } else { this.halt(m, dt, this.facing(l, i)); if (R() < dt * .06) { if (R() < .5) { p.act = 'text'; p.tool = 'phone'; } else { p.act = m.idle || 'stand'; p.tool = null; } } }
      if (i === 0 && d < .5) { const a = l.at.filter((a) => !a.who); if (a.length && (b.r = (b.r ?? U(.4, 1.1)) - dt) < 0) { const c = pick(a); c.who = m; l.q.shift(); p.tool = null; p.act = m.idle || 'stand'; b.at = c; b.lead = l.lead.map((q) => q.slice()); if (l.lead.length) b.lead.push([c.x, 1398.75]); b.t = U(...l.t); } } return true;
    }
    this.next(m); return true;
  }
  close(x, y, me, r = 1) { for (const q of this.H.folk) if (q !== me && !q.gone && !q.hide && Math.abs(q.x - x) < r && Math.abs(q.z + y) < r) return true; const m = this.me; return !!m && Math.abs(m.x - x) < r && Math.abs(m.z + y) < r; }
  halt(m, dt, yaw) { m.v = Math.max(0, (m.v || 0) - 4 * dt); m.p.mv = m.v < .05 ? 0 : m.v; if (yaw !== undefined) m.yaw += wrap(yaw - m.yaw) * Math.min(1, dt * 5); const e = this.me; if (e && !m.seat && Math.abs(e.v || 0) > .4) { const a = m.x - e.x, b = m.z - e.z, fx = -Math.sin(e.yaw), fz = -Math.cos(e.yaw), f = a * fx + b * fz, s = a * -fz + b * fx; if (f > 0 && f < 1.5 && Math.abs(s) < .75) { const g = s < 0 ? -1 : 1, X = m.x, Z = m.z; m.x += -fz * g * 1.5 * dt; m.z += fx * g * 1.5 * dt; this.push(m, dt); m.p.mv = Math.min(1.2, hyp(m.x - X, m.z - Z) / dt); m.p.ph += m.p.mv * dt / Math.max(.4, this.G.folk.stride(m.p, m.p.k)); } } }
  // the way over many metres: one map for each corner of the building one wants to go to
  map(x, y) { const N = this.H.fray.feet; if (!N.ready) return null; const k = Math.round(x / 5) + ',' + Math.round(y / 5); let D = this.maps.get(k); if (D) { this.maps.delete(k); this.maps.set(k, D); return D; } if (this.budget <= 0) return null; this.budget--; D = N.field([[x, y]]); if (!D) return null; if (this.maps.size > 26) this.maps.delete(this.maps.keys().next().value); this.maps.set(k, D); return D; }
  // walks to (x, y); true: there
  walk(m, x, y, dt, near = .16, v0 = 0) {
    const p = m.p, dx = x - m.x, dz = -y - m.z, d = hyp(dx, dz); if (d < near) { m.path = null; return true; } let tx = x, tz = -y;
    if (d > 1.2) { let q = m.path; if (!q || q.x !== x || q.y !== y || (q.t -= dt) < 0) { if (d < 9.5) { if (this.way.left > 0) { const L = this.way.find(m.x, m.z, x, -y, m, this.still(m), .26); q = m.path = { x, y, t: 2.6, L: L || [[x, -y]], i: 0 }; } } else { const D = this.map(x, y), s = D && this.H.fray.feet.step(D, m.x, -m.z, 4); if (s) q = m.path = { x, y, t: .7, L: [[s[0] + (m.p.hue - .5) * .5, -s[1]]], i: 0 }; else if (D) q = m.path = { x, y, t: 1.5, L: [[x, -y]], i: 0 }; else if (!q) { this.halt(m, dt); return false; } else q.t = .3; } } if (q) { while (q.i < q.L.length - 1 && hyp(q.L[q.i][0] - m.x, q.L[q.i][1] - m.z) < .4) q.i++; tx = q.L[q.i][0]; tz = q.L[q.i][1]; if (q.i === q.L.length - 1 && hyp(tx - m.x, tz - m.z) < .3 && d > .5) q.t = 0; } }
    let ax = tx - m.x, az = tz - m.z, l = hyp(ax, az) || 1, v = v0 || p.sp || 1.2; ax /= l; az /= l; if (d < 1.2) v = Math.min(v, .25 + d * 1.5);
    // others on the way: to the right past those who come, slower behind those who go the same way
    let sx = 0, sz = 0; const see = (qx, qz, mv, yaw) => { const a = qx - m.x, b = qz - m.z; if (a > 1.7 || a < -1.7 || b > 1.7 || b < -1.7) return; const f = a * ax + b * az, s = a * -az + b * ax; if (f < .05 || f > 1.7 || s > .62 || s < -.62) return; const with_ = mv > .3 && Math.sin(yaw) * ax + Math.cos(yaw) * az > .5; if (with_) { if (f < .95) v = Math.min(v, Math.max(.15, mv * .9 - (.95 - f))); return; } const w = (s > .06 ? 1 : -1) * (1 - f / 1.8) * 1.3; sx += az * w; sz += -ax * w; if (f < .62 && Math.abs(s) < .4) v = Math.min(v, .25); };
    for (const q of this.H.folk) if (q !== m && !q.gone && !q.hide) see(q.x, q.z, q.p.mv, q.yaw); if (this.me) see(this.me.x, this.me.z, 0, 0); ax += sx; az += sz; l = hyp(ax, az) || 1; ax /= l; az /= l;
    const e = wrap(Math.atan2(ax, az) - m.yaw); m.yaw += e * Math.min(1, dt * 6); v *= Math.abs(e) > 1.2 ? .15 : Math.abs(e) > .5 ? .6 : 1; m.v = (m.v || 0) + (v - (m.v || 0)) * Math.min(1, dt * 5); const nx = m.x + Math.sin(m.yaw) * m.v * dt, nz = m.z + Math.cos(m.yaw) * m.v * dt, X = m.x, Z = m.z; m.x = nx; m.z = nz; this.push(m, dt); const g = hyp(m.x - X, m.z - Z) / dt; p.mv += (g - p.mv) * Math.min(1, dt * 8); p.ph += g * dt / Math.max(.4, this.G.folk.stride(p, p.k));
    // hardly moved for two seconds: another way, and in the end another plan
    if ((m.kt = (m.kt ?? 2) - dt) < 0) { const far = hyp(m.x - (m.kx ?? 1e9), m.z - (m.kz ?? 1e9)); m.kt = 2; m.kx = m.x; m.kz = m.z; if (far < .4 && d > .6) { m.path = null; m.tries = (m.tries || 0) + 1; if (m.tries > 3) { m.tries = 0; if (!m.line) { m.st = m.st === 'arr' ? 'arr' : m.x < 560 ? 'sec' : 'wait'; this.next(m); } else { m.line.off(m); m.line = null; m.b = { k: 'next' }; } } } else m.tries = 0; } return false;
  }
  still(m) { return this.H.folk.filter((q) => q !== m && !q.gone && !q.hide && !q.seat && q.p.mv < .3 && Math.abs(q.x - m.x) < 11 && Math.abs(q.z - m.z) < 11).concat(this.me ? [this.me] : []); }
  // no two in one place, nobody in a wall
  push(m, dt) { for (const q of this.H.folk) { const a = m.x - q.x; if (q === m || a > .44 || a < -.44 || q.gone || q.hide || q.seat) continue; const b = m.z - q.z, l = hyp(a, b); if (l > .44 || l < 1e-4) continue; const k = Math.min(.44 - l, 1.4 * dt); m.x += a / l * k; m.z += b / l * k; } const e = this.me; if (e) { const a = m.x - e.x, b = m.z - e.z, l = hyp(a, b); if (l < .55 && l > 1e-4) { const k = Math.min(.55 - l, 2.2 * dt); m.x += a / l * k; m.z += b / l * k; } } const h = this.W.hit(m.x, m.z, .2, { y: m.y }, (s) => FIRM(s) && !s.door); if (h) { m.x += h.nx * Math.min(-h.g, 3 * dt); m.z += h.nz * Math.min(-h.g, 3 * dt); } }
}
