// A ship or a boat as something real to stand on: floors and walls that travel, turn and rock with it. physics.js asks every hull near the player;
// whoever stands on one (the player, a helicopter) is carried along by set(), exactly as far as the planks under the feet have moved.
// Everything here is in the space of the hull: x right, y up from the water line, z back (forward is -z), metres.
//   floors: { x0, z0, x1, z1, h } or { ..., at(x, z), m: middle height }. at gives undefined where there is a hole or no deck; foot(x, z): the treads of a staircase
//   walls: { b: [x0, z0, x1, z1] } box, { p: [[x, z] ...] } outline, { s: [x0, z0, x1, z1], r } rail, { c: [x, z], r } post; each with lo and hi. out: 1 the skin of the hull, which only boats and swimmers meet. kind: 'wall' or 'rail'
//   seats: { x, y, z, yaw, seat }, helm: { x, y, z }
import * as THREE from 'three';
import { SEA } from './plan.js';
import { wave } from './sea.js';
import { shared } from './materials.js';
const E = new THREE.Euler(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), OLD = new THREE.Matrix4();
export const chain = (pts, o) => pts.slice(1).map((q, i) => ({ s: [pts[i][0], pts[i][1], q[0], q[1]], r: .06, kind: 'rail', ...o }));
class Wall { constructor(d, hull) { this.hull = hull; this.kind = d.kind || 'wall'; this.out = d.out; this.r = d.r; this.l = d.lo; this.t = d.hi; this.mid = (Math.max(-1, d.lo) + d.hi) / 2;
  if (d.p) { let a = 0, p = d.p; p.forEach((v, i) => { const q = p[(i + 1) % p.length]; a += v[0] * q[1] - q[0] * v[1]; }); if (a < 0) p = p.slice().reverse(); this.E_ = p.map((v, i) => { const q = p[(i + 1) % p.length], l = Math.hypot(q[0] - v[0], q[1] - v[1]) || 1; return [v[0], v[1], (q[0] - v[0]) / l, (q[1] - v[1]) / l, l]; }); }
  const X = d.b ? [d.b[0], d.b[2]] : d.p ? d.p.map((v) => v[0]) : d.s ? [d.s[0] - d.r, d.s[2] - d.r, d.s[0] + d.r, d.s[2] + d.r] : [d.c[0] - d.r, d.c[0] + d.r], Z = d.b ? [d.b[1], d.b[3]] : d.p ? d.p.map((v) => v[1]) : d.s ? [d.s[1] - d.r, d.s[3] - d.r, d.s[1] + d.r, d.s[3] + d.r] : [d.c[1] - d.r, d.c[1] + d.r]; this.B = [Math.min(...X), Math.min(...Z), Math.max(...X), Math.max(...Z)]; this.box = d.b; this.seg = d.s; this.dot = d.c; }
  get lo() { return this.hull.y + this.l; } get hi() { return this.hull.y + this.t; } }
export class Hull {
  constructor(d, world, own = null) { this.d = d; this.tight = d.tight; this.R = d.R; this.world = world; this.own = own; this.floors = d.floors; this.low = Math.min(...d.floors.map((f) => f.m ?? f.h)); this.walls = d.walls.map((w) => new Wall(w, this)); this.seats = (d.seats || []).map((s) => ({ s, x: 0, y: 0, z: 0, yaw: 0, seat: s.seat || .45, hull: this })); this.m = new THREE.Matrix4(); this.x = this.z = this.yaw = 0; this.y = SEA; this.v = 0; this.live = false; world.hulls.push(this); }
  // puts the hull somewhere else and takes along whoever stands on it. far: it has jumped (brought back to its berth), nobody comes along
  set(x, y, z, yaw, pitch = 0, roll = 0, far) {
    const M = this.m, go = this.live && !far; if (go) OLD.copy(M); M.compose(P.set(x, y, z), Q.setFromEuler(E.set(pitch, yaw, roll, 'YXZ')), ONE); const dy = yaw - this.yaw; this.x = x; this.y = y; this.z = z; this.yaw = yaw; this.live = true;
    if (this.world.near.includes(this)) for (const s of this.seats) { const e = M.elements, a = s.s; s.x = e[0] * a.x + e[4] * a.y + e[8] * a.z + e[12]; s.y = e[1] * a.x + e[5] * a.y + e[9] * a.z + e[13]; s.z = e[2] * a.x + e[6] * a.y + e[10] * a.z + e[14]; s.yaw = yaw + (a.yaw || 0); }
    if (go) for (const r of this.world.riders) if (r.on === this) this.carry(r, OLD.elements, M.elements, dy);
  }
  carry(r, a, b, dy) {
    const f = (o, kx, ky, kz, more) => { const X = o[kx] - a[12], Y = o[ky] - a[13], Z = o[kz] - a[14], u = X * a[0] + Y * a[1] + Z * a[2], v = X * a[4] + Y * a[5] + Z * a[6], w = X * a[8] + Y * a[9] + Z * a[10]; o[kx] = b[0] * u + b[4] * v + b[8] * w + b[12]; const h = b[1] * u + b[5] * v + b[9] * w + b[13] - o[ky]; o[ky] += h; o[kz] = b[2] * u + b[6] * v + b[10] * w + b[14]; if (more) o[more] += h; };
    f(r, 'x', 'y', 'z', r.gy === undefined ? null : 'gy'); r.yaw += dy; if (r.cy !== undefined) r.cy += dy; if (r.vx !== undefined) { const c = Math.cos(dy), s = Math.sin(dy), x = r.vx; r.vx = x * c + r.vz * s; r.vz = r.vz * c - x * s; }
    if (r.gx !== undefined) { const o = { x: r.gx, y: r.y, z: r.gz }; f(o, 'x', 'y', 'z'); r.gx = o.x; r.gz = o.z; } const q = r.seq; if (q?.k === 'vault') { f(q, 'x', 'y', 'z'); f(q.l, 'x', 'y', 'z', 'top'); } if (q?.k === 'sit' && !(q.t > 2 && !q.up)) { const o = { x: q.from[0], y: q.from[1], z: q.from[2] }; f(o, 'x', 'y', 'z'); q.from = [o.x, o.y, o.z, q.from[3] + dy]; }
  }
  // where a point of the hull is in the world, and the other way round
  out(x, y, z) { const e = this.m.elements; return [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]]; }
  in(x, y, z) { const a = this.m.elements, X = x - a[12], Y = y - a[13], Z = z - a[14]; return [X * a[0] + Y * a[1] + Z * a[2], X * a[4] + Y * a[5] + Z * a[6], X * a[8] + Y * a[9] + Z * a[10]]; }
  // the highest floor under a point that is not above st, or undefined
  floor(x, z, st, foot) {
    const dx = x - this.x, dz = z - this.z; if (dx * dx + dz * dz > this.R * this.R) return undefined; const e = this.m.elements, u0 = dx * e[0] + dz * e[2], w0 = dx * e[8] + dz * e[10]; let best;
    for (const f of this.floors) { const m = f.m ?? f.h, u = u0 + m * e[1], w = w0 + m * e[9]; if (u < f.x0 || u > f.x1 || w < f.z0 || w > f.z1) continue; const h = foot && f.foot ? f.foot(u, w) : f.at ? f.at(u, w) : f.h; if (h === undefined) continue; const y = e[13] + e[1] * u + e[5] * h + e[9] * w; if (y <= st && (best === undefined || y > best)) best = y; } return best;
  }
  // every wall that somebody with the feet at y meets near a point
  each(x, z, r, y, skip, fn) {      // y -1e6: whatever the height, for aircraft
    const dx = x - this.x, dz = z - this.z, q = this.R + r; if (dx * dx + dz * dz > q * q) return; const e = this.m.elements, wet = y <= SEA + .001, own = skip && skip.on === this, u = dx * e[0] + dz * e[2], w = dx * e[8] + dz * e[10], v = y - e[13] - e[1] * u - e[9] * w; r += .35;
    for (const s of this.walls) { const B = s.B; if (u < B[0] - r || u > B[2] + r || w < B[1] - r || w > B[3] + r) continue; if (y > -1e5 && (s.out ? own || !(wet || v < s.t - .12) : !(v + 1.7 > s.l && v < s.t - .12))) continue; fn(s); }
  }
  // how high a camera may stand that has to stay under the roof of a boat
  lid(x, z, y, h) { const p = this.in(x, y, z); if (this.roofs ||= this.walls.filter((s) => s.kind === 'roof')) for (const s of this.roofs) if (p[1] < s.l && p[0] > s.B[0] - .2 && p[0] < s.B[2] + .2 && p[2] > s.B[1] - .3 && p[2] < s.B[3] + .3) h = Math.min(h, y + s.l - p[1] - .22); return h; }
  // gap between a circle in the world and one wall, and the way out
  gap(s, x, z, r, o) {
    const e = this.m.elements, dx = x - this.x, dz = z - this.z, u = dx * e[0] + dz * e[2] + s.mid * e[1], w = dx * e[8] + dz * e[10] + s.mid * e[9]; let g, a, b;
    if (s.box) { const B = s.box, k = {}; g = this.world.box(u - (B[0] + B[2]) / 2, w - (B[1] + B[3]) / 2, (B[2] - B[0]) / 2, (B[3] - B[1]) / 2, k) - r; a = k.nx; b = k.nz; }
    else if (s.seg) { const [x0, z0, x1, z1] = s.seg, X = x1 - x0, Z = z1 - z0, t = Math.max(0, Math.min(1, ((u - x0) * X + (w - z0) * Z) / (X * X + Z * Z || 1))), p = u - x0 - X * t, q = w - z0 - Z * t, d = Math.hypot(p, q) || 1e-6; a = p / d; b = q / d; g = d - r - s.r; }
    else if (s.dot) { const p = u - s.dot[0], q = w - s.dot[1], d = Math.hypot(p, q) || 1e-6; a = p / d; b = q / d; g = d - r - s.r; }
    else { const k = {}; g = this.world.gap({ E: s.E_ }, u, w, r, k); a = k.nx; b = k.nz; }
    const c = Math.cos(this.yaw), n = Math.sin(this.yaw); o.nx = a * c + b * n; o.nz = -a * n + b * c; return g;
  }
  gone() { const L = this.world.hulls, i = L.indexOf(this); if (i >= 0) L.splice(i, 1); this.world.near = this.world.near.filter((h) => h !== this); for (const r of this.world.riders) if (r.on === this) r.on = null; }
}
// how the waves lift, pitch and roll something L long and B wide (half); big: heavy things hardly move
export function rock(x, z, yaw, L, B, big = 1) { const s = Math.sin(yaw), c = Math.cos(yaw), f = L * .7, a = wave(x - s * f, z - c * f), b = wave(x + s * f, z + c * f), p = wave(x + c * B, z - s * B), q = wave(x - c * B, z + s * B), w = shared.uTime.value; return [((a + b + p + q) / 4 - SEA) * big + SEA, Math.atan((a - b) / 2 / f) * big, Math.atan((p - q) / 2 / B) * .5 * big + Math.sin(w * .9 + x * .13) * .006 * big]; }
