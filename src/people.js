// City crowd: walkers on the pavements, small groups that stand and talk, people on the phone, and in the port and the factories mostly workers with their tools.
// Who somebody is depends on where they turn up. How they are drawn: folk.js
import { gate } from './land.js';
import * as THREE from 'three';
import { rng } from './plan.js';
import { SEC, LOTS } from './yard.js';
import { WORK, COPS, TOWN, gaitOf, idleOf } from './folk.js';
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), ONE = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const JOBS = [['sweep', 'broom'], ['hammer', 'hammer'], ['dig', 'shovel'], ['signal', null], ['text', 'board'], ['rake', 'rake'], ['teach', null], ['sweep', 'broom'], ['wrench', null]], WALKERS = 84, GROUPS = 24;
export class People {
  constructor(scene, folk, P, world, blob) {
    this.world = world; this.blob = blob; this.scene = scene; this.folk = folk; this.count = new Int16Array(folk.kinds.length);
    this.loops = []; const L = (pts) => { if (!gate('walk', [pts], (q) => q, 'way').length) return; const n = pts.length, seg = pts.map((p, i) => { const q = pts[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0], p[1], (q[0] - p[0]) / l, (q[1] - p[1]) / l, l]; }); this.loops.push({ seg, len: seg.reduce((a, s) => a + s[4], 0), x: pts.reduce((a, p) => a + p[0], 0) / n, y: pts.reduce((a, p) => a + p[1], 0) / n, r: Math.max(...pts.map((p) => Math.hypot(p[0] - pts[0][0], p[1] - pts[0][1]))) }); };
    for (const b of P.blocks) if (b.loop) L(b.loop);
    for (const b of P.blocks) if (b.walk && b.x1 - b.x0 > 8) { const i = b.inset || 2.75; L([[b.x0 + i, b.y0 + i], [b.x1 - i, b.y0 + i], [b.x1 - i, b.y1 - i], [b.x0 + i, b.y1 - i]]); }
    L([[-2.9, -70], [2.9, -70], [2.9, -53.5], [-2.9, -53.5]].reverse()); L([[-2.6, -150], [2.6, -150], [2.6, -53.6], [-2.6, -53.6]]); L([[-19.5, -174], [19.5, -174], [19.5, -56], [-19.5, -56]]); L([[-9, -140], [9, -140], [9, -80], [-9, -80]]); L([[-23, 422], [-11, 412], [-11, 529], [-20, 529]]);
    // where work is done: the container yard behind its fence and the floors of the factories
    this.zones = P.blocks.filter((b) => b.zone === 'yard' || b.zone === 'shed').map((b) => [b.x0 - 5, b.y0 - 5, b.x1 + 5, b.y1 + 5]); this.floors = LOTS.map((l) => ({ pts: l.floor, box: box(l.floor) })); { const y = P.blocks.find((b) => b.zone === 'yard'); if (y) { const pts = P.bay?.floor || y.pts; this.floors.push({ pts, box: box(pts), yard: true }); } }
    const R = this.R = rng(9); this.list = []; const S = gate('stand', P.stands, undefined, 'way'); for (const [x, y, yaw] of S) this.list.push({ still: true, x, z: -y, hx: x, hz: -y, yaw, home: true, ...this.who(x, y) });
    // people who stand close together talk to each other, the others wait or look at their telephones
    for (const p of this.list) { if (p.mate) continue; const q = this.list.find((q) => q !== p && !q.mate && Math.hypot(q.x - p.x, q.z - p.z) < 1.7); if (q && Math.abs(wrap(Math.atan2(q.x - p.x, q.z - p.z) - p.yaw)) < 1.5) { p.mate = q; q.mate = p; for (const [a, b, c] of [[p, q, 'talk_a'], [q, p, 'talk_b']]) { a.act = c; a.seed = p.hue; a.yaw = Math.atan2(b.x - a.x, b.z - a.z); } } else if (R() < .25) { p.act = R() < .5 ? 'text' : 'phone2'; p.tool = 'phone'; } }
    this.first = this.list.length; for (let i = 0, g = 0, w = 0; g < GROUPS || w < WALKERS; i++) { if (i % 4 === 3 && g < GROUPS || w >= WALKERS) { g++; const m = []; for (let j = 0; j < 3; j++) { const p = { x: 1e6, z: 0, still: true, post: m, ...this.who(1e6, 0) }; m.push(p); this.list.push(p); } m.i = g; } else { w++; this.list.push({ x: 1e6, z: 0, off: (R() - .5) * .9, ...this.who(1e6, 0) }); } }
    for (const p of this.list) Object.assign(p, { kind: 'person', r: .25, dx: 0, dz: 0, sx: 0, sz: 0, m: p.still ? 0 : 1, shove: (m, v, c) => { p.sx -= c.nx * Math.min(4, 1 + v * .5); p.sz -= c.nz * Math.min(4, 1 + v * .5); p.wait = 1.1; } });
  }
  works(x, y) { return this.zones.some((b) => x > b[0] && x < b[2] && y > b[1] && y < b[3]); }
  // somebody who fits the place, and rather a face that is not about already
  who(x, y, work = this.works(x, y)) {
    const R = this.R, r = R(), from = work ? (r < .90 ? WORK : r < .92 ? COPS : TOWN) : r < .035 ? WORK : r < .055 ? COPS : TOWN; let k = 0, best = 1e9; for (let i = 0; i < 5; i++) { const q = from[R() * from.length | 0], c = this.count[q] + R() * .5; if (c < best) { best = c; k = q; } } const s = R(), [gait, v, bent] = gaitOf(k, s); return { k, hue: R(), ph: R(), t: R() * 20, seed: R(), gait, v, bent, act: idleOf(k, R()), tool: null, load: false, look: 0, sc: .965 + R() * .07 };
  }
  change(p, x, y) { this.count[p.k]--; const o = this.who(x, y); this.count[o.k]++; Object.assign(p, o); }
  at(l, s) { s = ((s % l.len) + l.len) % l.len; for (const g of l.seg) { if (s <= g[4]) return [g[0] + g[2] * s, g[1] + g[3] * s, g[2], g[3]]; s -= g[4]; } const g = l.seg[0]; return [g[0], g[1], g[2], g[3]]; }
  around(cx, cy) { if (!this.close || Math.hypot(cx - this.cx, cy - this.cy) > 25) { this.cx = cx; this.cy = cy; this.close = this.loops.filter((l) => Math.hypot(l.x - cx, l.y - cy) < l.r + 112); this.near = this.floors.filter((f) => cx > f.box[0] - 90 && cx < f.box[2] + 90 && cy > f.box[1] - 90 && cy < f.box[3] + 90); } return this.close; }
  fits(x, y, cx, cy, fx, fy, first) { const d = Math.hypot(x - cx, y - cy); return !(d > 88 || d < (first ? 6 : 24)) && (first || d >= 62 || (x - cx) * fx + (y - cy) * fy <= 0); }
  spawn(p, cx, cy, fx, fy, first) { const R = this.R, C = this.around(cx, cy); if (!C.length) return false; for (let t = 0; t < 14; t++) { const l = C[R() * C.length | 0]; if (Math.hypot(l.x - cx, l.y - cy) > l.r + 85) continue; const s = R() * l.len, [x, y] = this.at(l, s); if (!this.fits(x, y, cx, cy, fx, fy, first)) continue; this.change(p, x, y); p.l = l; p.s = s; p.dir = R() < .5 ? 1 : -1; p.dx = p.dz = 0; if (WORK.includes(p.k) && this.works(x, y) && R() < .3) { p.load = true; p.tool = 'crate'; } return true; } return false; }
  // a group of up to three finds a place: at the edge of a pavement, or in a yard where there is work to do
  settle(m, cx, cy, fx, fy, first) {
    const R = this.R, C = this.around(cx, cy), W = this.world, F = this.near, ok = (x, y) => W.height(x, -y) > .08 && W.room(x, -y, 1.2, null, SOLID) > .42 && !this.list.some((q) => q.still && !m.includes(q) && Math.abs(q.x - x) < 1.6 && Math.abs(q.z + y) < 1.6); for (const p of m) p.gone = true; if (!C.length && !F.length) return false;
    for (let t = 0; t < 10; t++) {
      let x, y, yard = false, tx = 1, ty = 0; if (F.length && R() < .72) { const f = F[R() * F.length | 0], a = R() * 6.283, r = 8 + R() * 72; x = cx + Math.cos(a) * r; y = cy + Math.sin(a) * r; if (!inside(f.pts, x, y) || f.yard && x < SEC.x0 + 62 || W.room(x, -y, 3, null, SOLID) < 1.3) continue; yard = true; } else { if (!C.length) continue; const l = C[R() * C.length | 0], q = this.at(l, R() * l.len), o = (R() < .5 ? -1 : 1) * (.95 + R() * .5); [, , tx, ty] = q; x = q[0] + ty * o; y = q[1] - tx * o; }
      if (!this.fits(x, y, cx, cy, fx, fy, first) || !ok(x, y)) continue; const work = yard || this.works(x, y), n = work ? (R() < .62 ? 1 : 2) : R() < .34 ? 1 : R() < .72 ? 2 : 3, a0 = Math.atan2(ty, tx) + (R() - .5) * .7, set = (p, x, y, yaw) => { this.change(p, x, y); p.gone = false; p.x = p.hx = x; p.z = p.hz = -y; p.yaw = yaw; p.dx = p.dz = 0; p.ry = yaw; p.mv = 0; };
      if (n === 1) { const p = m[0]; set(p, x, y, R() * 6.283); if (WORK.includes(p.k)) { [p.act, p.tool] = JOBS[R() * JOBS.length | 0]; } else { const r = R(); if (r < .30) { p.act = 'phone2'; p.tool = 'phone'; } else if (r < .62) { p.act = 'text'; p.tool = 'phone'; } } return true; }
      const seed = R(), rad = n === 2 ? .50 : .62, spots = Array.from({ length: n }, (_, i) => { const a = a0 + i / n * 6.283; return [x + Math.cos(a) * rad, y + Math.sin(a) * rad]; }); if (!spots.every(([u, v]) => ok(u, v))) continue; spots.forEach(([u, v], i) => { const p = m[i]; set(p, u, v, Math.atan2(x - u, v - y)); p.seed = seed; p.act = i === 0 ? 'talk_a' : i === 1 ? 'talk_b' : R() < .4 ? 'laugh' : p.act; if (n === 2 && i === 0 && R() < .25) p.act = 'teach'; if (i === 1 && WORK.includes(p.k) && R() < .3) { p.act = 'text'; p.tool = 'board'; } }); return true;
    } return false;
  }
  // hands one figure over to somebody who needs a full person
  take(p) { this.off(p); const o = { k: p.k, hue: p.hue, sc: p.sc, x: p.x, z: p.z, yaw: p.ry ?? 0, y: this.world.height(p.x, p.z) }; p.gone = true; if (!p.still) { p.x = 1e6; p.gone = false; } return o; }
  scare(x, z, r, sec = 6) { for (const p of this.list) { const d = Math.hypot(p.x - x, p.z - z); if (d > r || p.gone) continue; p.fear = sec * (.7 + .6 * p.hue); p.fx = x; p.fz = z; } }
  update(dt, me, cam, far, many = 1) {
    const e = cam.matrixWorld.elements, cx = cam.position.x, cz = cam.position.z, fx = -e[8], fz = -e[10], W = this.world, folk = this.folk; const wide = me.wide || .82, sn = Math.sin(me.yaw), cs = Math.cos(me.yaw); const first = this.jump === undefined || Math.hypot(cx - this.jump[0], cz - this.jump[1]) > 60; this.jump = [cx, cz]; let idx = -this.first, tries = first ? 99 : 3; const top = (this.list.length - this.first) * many;
    for (const p of this.list) {
      idx++; let d = Math.hypot(p.x - cx, p.z - cz); if (p.post) { if (p === p.post[0] && (d > 100 || idx > top)) { if (idx > top || tries <= 0) { for (const q of p.post) { this.off(q); q.x = 1e6; } continue; } tries--; for (const q of p.post) { this.off(q); q.x = 1e6; q.fear = 0; } if (!this.settle(p.post, cx, -cz, fx, -fz, first)) continue; d = Math.hypot(p.x - cx, p.z - cz); } if (p.x > 9e4) continue; }
      else if (!p.still && d > 96) { if (idx > top || !this.spawn(p, cx, -cz, fx, -fz, first)) { this.off(p); p.x = 1e6; continue; } p.x = 1e5; p.fear = 0; } else if (d > 130) { this.off(p); if (p.gone) p.gone = false; continue; } if (p.gone || !p.still && !p.l) continue;
      const mx = p.x - me.x, mz = p.z - me.z, md = Math.hypot(mx, mz); let go = p.still ? 0 : p.v, ax = 0, az = 0; if (p.wait > 0) { p.wait -= dt; go = 0; }
      if (p.fear > 0) { p.fear -= dt; const ux = p.x - p.fx, uz = p.z - p.fz, ul = Math.hypot(ux, uz) || 1; if (p.still) { ax = ux / ul * 2.6; az = uz / ul * 2.6; } else { const [, , tx, ty] = this.at(p.l, p.s); if ((tx * ux - ty * uz) * p.dir < -.2 * ul) p.dir = -p.dir; go = p.wait > 0 ? 0 : 3.3; } }
      if (md < 14 && me.v !== undefined) { const along = -(mx * sn + mz * cs), side = mx * cs - mz * sn, sg = side < 0 ? -1 : 1, want = wide - Math.abs(side), run = Math.abs(me.v), ahead = me.v >= 0 ? along : -along; if (want > 0 && run > .5 && ahead > -1 && ahead < 2.2 + run * 1.1) { const k = Math.min(1, want * 2.5) * (me.wide ? 2.6 + run * .22 : 1.8); ax = cs * sg * k; az = -sn * sg * k; if (md < 3) go = 0; } else if (!p.still && md < 1.15 && run < .5) { const [, , tx, ty] = this.at(p.l, p.s); if (-(mx * tx - mz * ty) * p.dir > .1) { ax = ty * p.dir * .9; az = tx * p.dir * .9; go *= .6; } } }
      p.sx *= Math.exp(-dt * 4); p.sz *= Math.exp(-dt * 4); const X0 = p.x, Z0 = p.z; p.sp = (p.sp || 0) + (go - (p.sp || 0)) * Math.min(1, dt * 6); p.dx += (ax + p.sx) * dt; p.dz += (az + p.sz) * dt; if (!ax && !az && !(p.still && Math.hypot(p.dx, p.dz) > 4)) { const q = Math.exp(-dt * .5); p.dx *= q; p.dz *= q; }
      let face = p.yaw; if (p.still) { p.x = p.hx + p.dx; p.z = p.hz + p.dz; } else { p.s += p.dir * p.sp * dt; const [x, y, tx, ty] = this.at(p.l, p.s); p.x = x + ty * p.off * p.dir + p.dx; p.z = -(y - tx * p.off * p.dir) + p.dz; face = Math.atan2(tx * p.dir, -ty * p.dir); }
      if (md < 14 && (p.dx || p.dz || !p.still)) { const m = { x: p.x, z: p.z, yaw: 0 }; if (W.solve(m, C1, null, p, STATIC)) { if (Math.abs(m.x - p.x) + Math.abs(m.z - p.z) > .001) { p.dx += m.x - p.x; p.dz += m.z - p.z; p.x = m.x; p.z = m.z; } } else { p.x = X0; p.z = Z0; } }
      const vx = p.x - X0, vz = p.z - Z0, v = Math.min(5, Math.hypot(vx, vz) / dt); if (v > .35 && v < 4.9) face = Math.atan2(vx, vz); p.mv = X0 > 9e4 ? go : (p.mv || 0) + (v - (p.mv || 0)) * Math.min(1, dt * 8); p.t += dt; if (p.mv > .03) p.ph += p.mv * dt / folk.stride(p, p.k); p.ry = p.ry === undefined || X0 > 9e4 ? face : p.ry + wrap(face - p.ry) * Math.min(1, dt * 7); d = Math.hypot(p.x - cx, p.z - cz);
      if (md < 14) { if (!p.on) { p.on = true; W.add(p); } } else if (p.on) { p.on = false; W.remove(p); }
      if ((p.x - cx) * fx + (p.z - cz) * fz < -2 || d > far) { if (d > 34) folk.leave(p); continue; } const y = W.height(p.x, p.z);
      // whoever stands idle, or walks towards you, looks at you as you come by
      { const q = md < 4.2 && !p.tool && !(p.act === 'talk_a' || p.act === 'talk_b') ? wrap(Math.atan2(-mx, -mz) - p.ry) : 9; p.look += ((Math.abs(q) < 1.5 ? Math.max(-.95, Math.min(.95, q)) : 0) - p.look) * Math.min(1, dt * 4); }
      folk.put(p, p.x, y, p.z, p.ry, d, dt); if (d < 45) { M4.compose(V.set(p.x, y + .012, p.z), Q.setFromAxisAngle(UP, p.ry), ONE.set(.34, 1, .30)); this.blob.put(M4.elements, 0, .42, 0, 0, 0); }
    }
  }
  off(p) { this.folk.leave(p); if (p.on) { p.on = false; this.world.remove(p); } }
}
const box = (P) => [Math.min(...P.map((p) => p[0])), Math.min(...P.map((p) => p[1])), Math.max(...P.map((p) => p[0])), Math.max(...P.map((p) => p[1]))];
const C1 = [[0, 0, .25]], SOLID = (s) => s.kind !== 'person' && s.kind !== 'player', STATIC = (s) => (s.kind !== 'person' || s.actor) && s.kind !== 'player';
