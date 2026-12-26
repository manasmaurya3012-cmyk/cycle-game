// The bridges as pure numbers. One description per bridge gives the road surface, the railings, the lanes and the way over it, and everybody asks the same one:
// the wheels (physics.js), the picture (spans.js), traffic, the map, the police. So what is seen and what is driven on are the same surface, without a joint anywhere.
// s runs from p to q along the straight line between the two ends, t is the distance to the right of the middle of the road. Metres; plan x east, y north; z = -y.
const PI = Math.PI, cl = (t) => t < 0 ? 0 : t > 1 ? 1 : t, sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); }, wv = (t) => t <= 0 || t >= 1 ? 0 : Math.sin(PI * t) ** 2;
// top: height of the road in the middle; g: how steep; sag, crest: metres over which the slope grows and ends. bow: how far the bridge swings out to the side; mid: half width of the strip in the middle;
// wide: half width further out; eye: how far the two halves of the road part
export const FORM = {
  jyoti: { kind: 'viaduct', top: 26, g: .085, sag: 60, crest: 140, bow: -46, mid: 1.3, wide: 9.2 },
  motia: { kind: 'truss', top: 13, g: .09, sag: 45, crest: 90 },
  sunehri: { kind: 'suspension', top: 12.4, g: .095, sag: 45, crest: 90 },
  udaan: { kind: 'pylon', top: 10.8, g: .096, sag: 45, crest: 75 },
  rangoli: { kind: 'arches', top: 9.4, g: .096, sag: 40, crest: 60, eye: 8.4 },
  nilam: { kind: 'suspension', top: 11.6, g: .096, sag: 45, crest: 75 },
};
export const RAIL = { t: .34, h: 1.12 };      // how thick the railing is and how high
export class Span {
  constructor([id, p, q, w], name) {
    const L = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / L, uy = (q[1] - p[1]) / L, f = FORM[id];
    Object.assign(this, { id, name, x: p[0], y: p[1], ux: Math.abs(ux) < 1e-3 ? 0 : ux, uy: Math.abs(uy) < 1e-3 ? 0 : uy, L, w, yaw: Math.atan2(uy, ux), ...f });
    this.ramp = f.top / f.g + (f.sag + f.crest) / 2; if (this.ramp > L / 2) throw Error(id + ': the ramps do not fit');
    this.s0 = Math.sqrt(.34 * f.sag / f.g);      // here the road is 17 cm up, higher than the pavement beside it: the railings begin
    this.a = 32; this.need = w - .27;
    this.len = 0; let a = this.at(0, 0); for (let i = 1; i <= 200; i++) { const b = this.at(L * i / 200, 0); this.len += Math.hypot(b[0] - a[0], b[1] - a[1]); a = b; }
  }
  // height of the road. Straight slopes with a parabola at the foot and one at the top
  h(s) { const { g, sag, crest, ramp, top } = this, u = Math.min(s, this.L - s); return u <= 0 ? 0 : u < sag ? g * u * u / (2 * sag) : u < ramp - crest ? g * (u - sag / 2) : u < ramp ? top - g * (ramp - u) ** 2 / (2 * crest) : top; }
  rise(s) { const { g, sag, crest, ramp } = this, u = Math.min(s, this.L - s), d = u <= 0 ? 0 : u < sag ? g * u / sag : u < ramp - crest ? g : u < ramp ? g * (ramp - u) / crest : 0; return s < this.L / 2 ? d : -d; }
  // how far the middle of the road lies to the right of the straight line
  c(s) { return this.bow ? -this.bow * wv(s / this.L) : 0; }
  loop(s) { return this.eye ? this.eye * wv((s - this.a) / (this.L - 2 * this.a)) : 0; }
  // the inner face of the outer railing. At both ends it stands in line with the kerb, so that nobody runs into the end of it
  edge(s) { const u = Math.min(s, this.L - s), k = this.wide ? (this.wide - this.need) * sm((u - this.s0) / 45) : 0; return this.need + k + this.loop(s) + (u < this.s0 + 17 ? .3 * (1 - sm((u - this.s0) / 17)) : 0); }
  // the middle: a strip with the masts in it, or the open eyes between two roads. Below zero there is none; it begins as a long thin wedge
  inner(s) { const u = Math.min(s, this.L - s); if (this.mid) return -.7 + (this.mid + .7) * sm((u - 34) / 55); if (this.eye) return this.loop(s) * sm((Math.abs(s - this.L / 2) - 7) / 40) - .7; return -99; }
  // the middle of the right-hand lane; dir -1 has the same on the other side
  lane(s) { const u = Math.min(s, this.L - s), to = this.mid ? 5.4 : this.eye ? 3.7 : 2.9; return 2.1 + (to - 2.1) * sm((u - 4) / (this.mid || this.eye ? 100 : 62)) + this.loop(s); }
  d(f, s) { return (this[f](s + .05) - this[f](s - .05)) / .1; }
  along(x, y) { const X = x - this.x, Y = y - this.y, s = X * this.ux + Y * this.uy; return [s, X * this.uy - Y * this.ux - this.c(s)]; }
  // slope to the side of the way a vehicle takes at (s, t), and how fast it changes
  lean(s, t) { return this.d('c', s) + (this.eye || this.mid ? Math.max(-1.3, Math.min(1.3, t / this.lane(s))) * this.d('lane', s) : 0); }
  // plan position of a point, and which way the road runs there: for the game (0 = north, against the clock)
  at(s, t = 0) { const k = this.c(s) + t; return [this.x + this.ux * s + this.uy * k, this.y + this.uy * s - this.ux * k, this.head(s, t)]; }
  head(s, t) { const m = this.lean(s, t); return Math.atan2(-(this.ux + this.uy * m), this.uy - this.ux * m); }
  bend(s, t) { const e = .5, m = this.lean(s, t); return -(this.lean(s + e, t) - this.lean(s - e, t)) / (2 * e) / (1 + m * m) ** 1.5; }
  on(x, y, m = 0) { const [s, t] = this.along(x, y); return s > -2 - m && s < this.L + 2 + m && Math.abs(t) < this.edge(s) + RAIL.t + m; }
  // the way across for one direction as a line of points, from s0 to s1
  line(s0, s1, dir = Math.sign(s1 - s0) || 1, off = 1) { const n = Math.max(1, Math.ceil(Math.abs(s1 - s0) / (this.bow || this.eye ? 8 : 40))), o = []; for (let i = 0; i <= n; i++) { const s = s0 + (s1 - s0) * i / n; o.push(this.at(s, dir * this.lane(s) * off).slice(0, 2)); } return o; }
  // ---------------------------------------------------------------- physics
  // a wall along the line t = f(s) on one side: distance of a circle to it, and which way it pushes. thick: half of it, 0 for a solid middle
  wall(f, side, thick, s0 = -1e9, s1 = 1e9) {
    return (x, z, r, o) => {
      const X = x - this.x, Y = -z - this.y, s = X * this.ux + Y * this.uy, t = X * this.uy - Y * this.ux - this.c(s); let ls, lt, d;
      if (s < s0 || s > s1) { const e = s < s0 ? s0 : s1; ls = s - e; lt = t - side * f(e); const l = Math.hypot(ls, lt) || 1e-6; ls /= l; lt /= l; d = l - thick - r; }
      else { const sd = side || (t < 0 ? -1 : 1), m = this.d('c', s) + sd * (f(s + .05) - f(s - .05)) / .1, k = 1 / Math.hypot(1, m), g = (t - sd * f(s)) * k, q = thick ? (g < 0 ? -1 : 1) : sd; d = (thick ? Math.abs(g) - thick : g * sd) - r; ls = -m * k * q; lt = k * q; }
      o.nx = this.ux * ls + this.uy * lt; o.nz = -(this.uy * ls - this.ux * lt); return d;
    };
  }
  // the solid part under the ramps where there is still land: a box that follows the road, from s0 to s1
  // c..d: the piece of it that this shape stands for, because each piece ends at the height of its own bit of road
  block(s0, s1, c = s0, d_ = s1) {
    return (x, z, r, o) => { const X = x - this.x, Y = -z - this.y, s = X * this.ux + Y * this.uy; if (s < c - .6 && c > s0 || s > d_ + .6 && d_ < s1) { o.nx = 0; o.nz = 1; return 9; } const t = X * this.uy - Y * this.ux - this.c(s), W = this.edge(Math.max(s0, Math.min(s1, s))) + RAIL.t, a = Math.abs(t) - W, b = Math.max(s0 - s, s - s1), sa = t < 0 ? -1 : 1, sb = s < s0 ? -1 : 1; let ls = 0, lt = 0, d; if (a > 0 && b > 0) { d = Math.hypot(a, b); lt = sa * a / d; ls = sb * b / d; } else if (a > b) { d = a; lt = sa; } else { d = b; ls = sb; } o.nx = this.ux * ls + this.uy * lt; o.nz = -(this.uy * ls - this.ux * lt); return d - r; };
  }
  // the outline of a stretch of the bridge in the world: x0, z0, x1, z1
  box(s0, s1, t0, t1) { const X = [], Z = []; for (const s of [s0, (s0 + s1) / 2, s1]) for (const t of [t0, t1]) { const p = this.at(s, t); X.push(p[0]); Z.push(-p[1]); } return [Math.min(...X) - .1, Math.min(...Z) - .1, Math.max(...X) + .1, Math.max(...Z) + .1]; }
  // the ramps end well below the road: a long bus on the slope is in the middle lower than at its front. Lower down the railings, which reach 1.4 m below the road, keep people out
  // puts road, railings and ramps into the world. land: [from the start, from the end] how far the ramps are solid
  lay(W, land) {
    const put = (s, x0, z0, x1, z1) => W.put({ ...s, x0, z0, x1, z1 }, x0, z0, x1, z1), L = this.L, T = RAIL.t, at = (x, z) => { const [s, t] = this.along(x, -z); if (s < 0 || s > L) return undefined; const a = Math.abs(t), u = Math.min(s, L - s); if (a > (u < this.s0 ? this.w : this.edge(s) + T) || this.eye && a < this.inner(s) - T) return undefined; return this.h(s); };
    for (let s = 0; s < L; s += 16) { const e = Math.min(L, s + 16), w = Math.max(this.edge(s), this.edge(e), this.edge((s + e) / 2)) + T, b = this.box(s, e, -w, w); W.deck({ x0: b[0], z0: b[1], x1: b[2], z1: b[3], at }); }
    const E = (s) => this.edge(s) + T / 2, run = (f, side, thick, s0, s1, up, kind = 'rail') => { const n = Math.ceil((s1 - s0) / 6), g = this.wall(f, side, thick, thick && side ? s0 : -1e9, thick && side ? s1 : 1e9); for (let i = 0; i < n; i++) { const a = s0 + (s1 - s0) * i / n, b = s0 + (s1 - s0) * (i + 1) / n, m = (a + b) / 2, h = [this.h(a), this.h(m), this.h(b)], q = Math.max(f(a), f(b), f(m), .1) + .3, p = Math.min(f(a), f(b), f(m)) - .3, B = side ? this.box(a, b, side * p, side * q) : this.box(a, b, -q, q); put({ rim: g, kind, lo: Math.min(...h) - 1.4, hi: Math.max(...h) + up }, ...B); } };
    for (const q of [-1, 1]) run(E, q, T / 2, this.s0, L - this.s0, RAIL.h);
    if (this.mid || this.eye) { let a = null; for (let s = 0; s <= L + 1; s += 1) { const on = s <= L && this.inner(s) > (this.eye ? T : 0); if (on && a === null) a = s; if (!on && a !== null) { run((s) => this.inner(s) - (this.eye ? T / 2 : 0), 0, this.eye ? T / 2 : 0, a - 1, s, RAIL.h); a = null; } } }
    this.land = land; for (const [a, b] of [[this.s0, land[0]], [L - land[1], L - this.s0]]) { const n = Math.max(1, Math.round((b - a) / 4)); for (let i = 0; i < n; i++) { const c = a + (b - a) * i / n, d = a + (b - a) * (i + 1) / n, g = this.block(a, b, c, d), w = Math.max(this.edge(c), this.edge(d)) + T, m = Math.min(this.h(c), this.h(d)); if (m > 1.3) put({ rim: g, kind: 'wall', lo: -30, hi: m - .9 }, ...this.box(c, d, -w, w)); } }
  }
}
