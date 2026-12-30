// What every station of the metro has in common, always at the same place, so that the physics and the people know it: two balconies with gates, two banks of escalators with stairs between them,
// the platform, shops, benches, clocks, maps. Colours and stuff come from the station (halls.js). Nothing in here is drawn twice: one mesh per station.
import { Mk, V3, clamp, mul } from './mkit.js';
import { HALL, FLOOR, BED, TR, HU, SU, PW, WW, PL, TOP, BOT } from './line.js';
export const RUN = TOP - BOT, DROP = HALL - FLOOR, LANES = [[.5, 1.4, 1], [2.9, 3.8, -1]];       // moving stairs: from, to (v times q), 1 down, -1 up
// height of the stairs of bank q at u (times q)
export const ramp = (u) => u <= BOT ? FLOOR : u >= TOP ? HALL : FLOOR + (u - BOT) / RUN * DROP;
export const NS = 54, NU = 26;      // steps of the stairs inside and of those from the street
// the tread at u, v (times q); nothing on the moving stairs, they are never still
export const tread = (u, v) => v < 1.55 || v > 2.75 ? undefined : u <= BOT ? FLOOR : u >= TOP ? HALL : FLOOR + DROP * (Math.floor((u - BOT) / RUN * NS) + 1) / NS;
export const treadUp = (u) => u <= HU ? HALL : u >= SU ? .15 : .15 - (.15 - HALL) * (Math.floor((SU - u) / (SU - HU) * NU) + 1) / NU;
export const GATE = 15.2, KIOSK = [21, 25.2, 1.7], SEATS = [13.7, 17.4], POSTS = [[11.4, 4.35], [19, 4.35], [27, 4.35]];
const SW = { u: 'U', U: 'u', v: 'V', V: 'v', y: 'y', Y: 'Y' }, turn = (s, q) => q > 0 ? s : [...s].map((c) => SW[c]).join('');
export class Hall {
  constructor(T, s) { this.T = T; this.s = s; this.g = new Mk(40000); this.up = new Mk(3000); this.gl = new Mk(2000); this.S = []; this.led = []; this.maps = []; this.L = []; }
  // a box of one half of the station; the other half is the same turned round
  B(q, u0, v0, y0, u1, v1, y1, skip = '', g = this.g) { g.b(q * u0, q * v0, y0, q * u1, q * v1, y1, turn(skip, q)); return this; }
  sign(q, o, L = this.S) { L.push({ ...o, u: q * o.u, v: q * o.v, f: turn(o.f, q) }); }
  lamp(u, v, y, c, k = 1, R = 6, len = 0, anim = 0) { this.L.push([u, v, y, ...(anim ? [k, 0, 0] : mul(c, k)), R, len, anim]); }
  * build() {
    const { T, g, up, gl, s } = this, W = T.warm || [1, .90, .74], m = T.metal || ['metal', [.52, .53, .54]], A = T.accent; yield;
    // ---- track beds, rails, the platform
    for (const q of [-1, 1]) {
      g.S = 2.4; g.as('conc', [.10, .095, .09]); this.B(q, -30, PW, BED - .3, 30, WW, BED, 'yuUvV'); g.as('conc', [.2, .2, .19]); this.B(q, -PL, PW - .1, BED, PL, PW - .09, FLOOR - .2, 'yYuUv'); g.S = 0; rails(g, q * TR, -30, 30); g.S = 1.5;
      g.as('dots', T.edge || [.70, .48, .06]); this.B(q, -PL, 5.36, FLOOR - .02, PL, 5.84, FLOOR, 'yuUvV'); g.as('step', [.55, .55, .53]); this.B(q, -PL, 5.84, FLOOR - .24, PL, PW, FLOOR, 'uUv'); g.S = 0; g.as(T.run || 'glow', mul(A, .8)); this.B(q, -PL, PW, FLOOR - .15, PL, PW + .012, FLOOR - .07, 'yYuUv');
    }
    g.S = 1.25; g.as(...T.plat); if (T.platCut) T.platCut(g, this); else g.b(-PL, -5.36, FLOOR - .02, PL, 5.36, FLOOR, 'yuUvV'); yield;
    // ---- balconies
    for (const q of [-1, 1]) {
      g.S = 1.25; g.as(...T.floor); this.B(q, TOP, -WW, HALL - .02, HU, WW, HALL, 'yuUvV'); g.S = 1.6; g.as(...T.soffit); if (!T.noSoffit) this.B(q, TOP, -WW, HALL - .5, 30, WW, HALL - .48, 'YuUvV'); g.as(...T.fascia || T.wall); this.B(q, TOP - .05, -WW, HALL - .52, TOP, WW, HALL + .03, 'yYUvV'); g.S = 0; g.as(T.run || 'glow', A); this.B(q, TOP - .07, -WW, HALL - .20, TOP - .05, WW, HALL - .14, 'yYUvV');
      // wall behind, round the way out to the street
      const lo = s.w - 1.85, hi = s.w - .25, top = T.roofAt, P = []; g.S = 1.4; g.as(...T.back || T.wall); for (let v = -WW; v < WW - .01;) { const e = [lo, hi, WW].find((x) => x > v + .01), n = Math.max(1, Math.round((e - v) / 1.3)), d = (e - v) / n; for (let k = 0; k < n; k++) P.push([v + d * k, v + d * (k + 1), v > lo - .01 && v < hi - .01]); v = e; }
      for (const [a, b, open] of P) { const y0 = open ? -1 : HALL, ya = Math.max(y0, top(q * a) + .9), yb = Math.max(y0, top(q * b) + .9); /* a little higher than the vault, so that no gap shows */ g.quad([q * HU, q * a, y0], [q * HU, q * b, y0], [q * HU, q * b, yb], [q * HU, q * a, ya]); }
      g.S = 0; g.as(T.run || 'glow', mul(A, 1.1)); for (const e of [lo - .10, hi + .02]) this.B(q, HU - .03, e, HALL, HU, e + .08, -.9, 'yU'); this.B(q, HU - .03, lo - .10, -1, HU, hi + .10, -.92, 'U'); this.sign(q, { u: HU - .04, v: (lo + hi) / 2, y: -.68, w: 1.7, h: .30, f: 'u', row: 17 });
      // the end of the platform, and the tunnels
      g.S = 1.4; g.as(...T.back || T.wall); if (T.end) T.end(g, this, q); else if (!(s.i === 6 && q > 0)) this.B(q, PL, -4.95, FLOOR - .02, PL + .02, 4.95, HALL - .5, 'yYUvV'); else { this.B(q, PL, -4.95, FLOOR - .02, PL + .02, -.62, HALL - .5, 'yYUvV'); this.B(q, PL, .62, FLOOR - .02, PL + .02, 4.95, HALL - .5, 'yYUvV'); this.B(q, PL, -.62, FLOOR + 2.15, PL + .02, .62, HALL - .5, 'yYUvV'); }
      for (const e of [-1, 1]) { const cy = FLOOR + .75, R = 2.6, x0 = 4.95, x1 = WW, y0 = BED - .3, y1 = HALL - .5; g.S = 0; g.as(...T.back || T.wall); g.surf((a, t) => { const w = a * Math.PI * 2, c = Math.cos(w), n = Math.sin(w), kx = Math.abs(c) < 1e-6 ? 1e9 : ((c > 0 ? x1 : x0) - TR) / c, ky = Math.abs(n) < 1e-6 ? 1e9 : ((n > 0 ? y1 : y0) - cy) / n, k = R + (Math.max(R, Math.min(kx, ky)) - R) * t; return [q * 30, e * (TR + c * k), cy + n * k]; }, 40, 4, q * e > 0); g.as(T.run || 'glow', A); g.surf((a, t) => { const w = -.62 + a * 4.38, k = R + .02 + t * .10; return [q * 29.96, e * (TR + Math.cos(w) * k), cy + Math.sin(w) * k]; }, 30, 1, q * e > 0); }
      this.sign(q, { u: PL - .03, v: s.i === 6 && q > 0 ? 2.8 : 0, y: FLOOR + 3.1, w: 4.2, h: .46, f: 'u', row: -1 }); if (s.i === 6 && q > 0) this.sign(q, { u: PL - .03, v: -2.6, y: FLOOR + 2.6, w: 1.7, h: .34, f: 'u', row: 22 });
      // side fences and a balustrade of glass
      gl.as('flat'); this.B(q, TOP + .04, -WW, HALL, TOP + .05, .35, HALL + 1.12, 'uvVyY', gl); this.B(q, TOP + .04, 3.95, HALL, TOP + .05, WW, HALL + 1.12, 'uvVyY', gl); g.as(...m); for (const [a, b] of [[-WW, .35], [3.95, WW]]) g.bar([q * (TOP + .045), q * a, HALL + 1.14], [q * (TOP + .045), q * b, HALL + 1.14], .032, 7);
    } yield;
    // ---- escalators and stairs
    for (const q of [-1, 1]) { this.bank(q); yield; }
    // ---- gates, machines, shops, benches
    for (const q of [-1, 1]) this.things(q); yield;
    // ---- what makes this station this one
    for (const x of T.make(g, this) || []) { void x; yield; } yield;
    if (!T.dark) for (const q of [-1, 1]) for (const e of [-1, 1]) { g.S = 0; g.as(T.lampKind || 'glow', W); g.b(q * 10.4, e * 2.55 - .06, HALL - .60, q * 29, e * 2.55 + .06, HALL - .54, 'Y'); this.lamp(q * 19.7, e * 2.55, HALL - .7, W, (T.lampK ?? .85)*1.3, 5.6, 9.3); }
  }
  bank(q) {
    const { g, gl, T } = this, m = T.metal || ['metal', [.52, .53, .54]], A = T.accent, S = T.skirt || ['gloss', [.20, .20, .21]], n = 10, d = RUN / n, sl = DROP / RUN;
    // stairs in the middle
    const N = NS; g.S = 0; for (let k = 0; k < N; k++) { const u0 = BOT + RUN * k / N, u1 = BOT + RUN * (k + 1) / N, y = FLOOR + DROP * (k + 1) / N; g.as(...T.stair || ['step', [.36, .36, .35]]); this.B(q, u0, 1.6, y - .02, u1, 2.7, y, 'yuUvV'); g.as('step', mul((T.stair || [0, [.36, .36, .35]])[1], .55)); this.B(q, u0, 1.6, y - DROP / N, u0 + .01, 2.7, y, 'yYUvV'); if (T.stairGlow) { g.as(T.run || 'glow', mul(A, .7)); this.B(q, u0 - .004, 1.6, y - .05, u0, 2.7, y - .03, 'yYUvV'); } }
    // skirts, sides and what hangs below: one long slanting body
    g.S = 1.2; for (const [v0, v1] of [[.35, .5], [1.4, 1.6], [2.7, 2.9], [3.8, 3.95]]) { const side = v0 === .35 ? -1 : v0 === 3.8 ? 1 : 0; for (let k = 0; k < n; k++) { const u0 = BOT + d * k, u1 = u0 + d, a = ramp(u0), b = ramp(u1), low = u1 < -.85 && side, P = (u, v, y) => [q * u, q * v, y], h = .16; g.as(...S); const bot = (y, u) => low ? FLOOR : y - .62;
        for (const [v, o] of [[v0, -1], [v1, 1]]) { const c = [P(u0, v, side * o > 0 ? bot(a, u0) : a - .1), P(u1, v, side * o > 0 ? bot(b, u1) : b - .1), P(u1, v, b + h), P(u0, v, a + h)]; if (o < 0) c.reverse(); g.quad(...c); } g.quad(P(u0, v1, a + h), P(u1, v1, b + h), P(u1, v0, b + h), P(u0, v0, a + h)); }
      g.S = 0; g.as(T.run || 'glow', A); const o = side < 0 ? v0 - .004 : side > 0 ? v1 + .004 : 0; if (side) for (let k = 0; k < n; k++) { const u0 = BOT + d * k, u1 = u0 + d, c = [[q * u0, q * o, ramp(u0) - .02], [q * u1, q * o, ramp(u1) - .02], [q * u1, q * o, ramp(u1) + .04], [q * u0, q * o, ramp(u0) + .04]]; if (side < 0) c.reverse(); g.quad(...c); } g.S = 1.2;
      const v = (v0 + v1) / 2, e = .55, H = .98, Q = [[BOT - e, FLOOR + H - .25], [BOT - e, FLOOR + H - .06], [BOT - e + .12, FLOOR + H], [BOT, FLOOR + H], [TOP, HALL + H], [TOP + e - .12, HALL + H], [TOP + e, HALL + H - .06], [TOP + e, HALL + H - .25]]; g.as('dark', T.rail || [.03, .03, .035]).tube(Q.map(([u, y]) => [q * u, q * v, y]), .042, 6);
      gl.S = 0; gl.quad([q * BOT, q * v, FLOOR + h()], [q * TOP, q * v, HALL + h()], [q * TOP, q * v, HALL + H], [q * BOT, q * v, FLOOR + H]); g.as(...S); g.S = 0; for (const [a, b, y] of [[BOT - e, BOT, FLOOR], [TOP, TOP + e, HALL]]) { this.B(q, a, v0, y, b, v1, y + .16, 'y'); gl.quad([q * a, q * v, y + .16], [q * b, q * v, y + .16], [q * b, q * v, y + H], [q * a, q * v, y + H]); } g.S = 1.2; }
    g.S = 1.5; g.as(...T.under || S); g.quad([q * TOP, q * .35, HALL - .62], [q * TOP, q * 3.95, HALL - .62], [q * -.9, q * 3.95, ramp(-.9) - .62], [q * -.9, q * .35, ramp(-.9) - .62]); this.B(q, -.92, .35, FLOOR, -.9, 3.95, ramp(-.9) - .3, 'yYuvV'); g.S = 0;
    // landings and lit combs
    for (const [v0, v1, w] of LANES) { g.as('metal', [.5, .5, .5]); this.B(q, BOT - .75, v0, FLOOR, BOT + .02, v1, FLOOR + .006, 'yuUvV'); this.B(q, TOP - .02, v0, HALL, TOP + .75, v1, HALL + .006, 'yuUvV'); g.as('glow', w > 0 ? [.05, .9, .25] : [.95, .05, .03]); this.B(q, TOP + .48, v0 - .06, HALL + .4, TOP + .50, v0 - .02, HALL + .5); g.as('glow', w > 0 ? [.95, .05, .03] : [.05, .9, .25]); this.B(q, BOT - .50, v0 - .06, FLOOR + .4, BOT - .48, v0 - .02, FLOOR + .5); } void V3; void sl; void clamp;
    function h() { return .16; }
  }
  things(q) {
    const { g, gl, T } = this, m = T.metal || ['metal', [.52, .53, .54]], A = T.accent, F = T.box || ['gloss', [.12, .13, .14]], B = (...a) => this.B(q, ...a); g.S = 0;
    // gates: the middle at v = 3
    for (let k = 0; k <= 5; k++) { const v = k + .5; g.as(...F); B(GATE - .75, v - .11, HALL, GATE + .75, v + .11, HALL + .92, 'y'); g.as(...m); B(GATE - .78, v - .13, HALL + .92, GATE + .78, v + .13, HALL + .97, 'y'); g.as('glow', [.06, .75, .28]); for (const e of [-1, 1]) B(GATE + e * .62 - .08, v - .06, HALL + .97, GATE + e * .62 + .08, v + .06, HALL + .976, 'y'); g.as(T.run || 'glow', A); for (const e of [-.112, .112]) B(GATE - .7, v + e - .003, HALL + .10, GATE + .7, v + e + .003, HALL + .15, 'yYuU'); }
    gl.S = 0; gl.b(q * GATE - .01, q * -WW, HALL, q * GATE + .01, q * .39, HALL + 1.25, 'yYvVu').b(q * GATE - .01, q * 5.61, HALL, q * GATE + .01, q * WW, HALL + 1.25, 'yYvVu'); g.as(...m); for (const [a, b] of [[-WW, .39], [5.61, WW]]) g.bar([q * GATE, q * a, HALL + 1.27], [q * GATE, q * b, HALL + 1.27], .03, 6);
    // ticket machines on the wall
    for (let k = 0; k < 4; k++) { const v = 1.9 - k * 1.25; g.as(...F); B(HU - .5, v - .45, HALL, HU, v + .45, HALL + 1.9, 'yU'); g.as('screen', mul(A, .6)); B(HU - .512, v - .32, HALL + 1.05, HU - .5, v + .32, HALL + 1.62, 'yYUvV'); g.as('glow', mul(A, .7)); B(HU - .53, v - .45, HALL + 1.90, HU, v + .45, HALL + 1.94, 'yU'); g.as('dark', [.02, .02, .02]); B(HU - .55, v - .2, HALL + .70, HU - .5, v + .2, HALL + .86, 'U'); } this.sign(q, { u: HU - .06, v: .02, y: HALL + 2.25, w: 3.4, h: .36, f: 'u', row: 15 });
    // the shop on the balcony
    this.shop(q, 16.6, -WW + .1, HU - .05, -WW + 3.0, HALL, T.shops[0], 'V');
    // the map beside the way in, name and clock over the gates
    const mv = T.mapV || WW; g.as(...F); B(16.3, mv - .10, HALL + .75, 19.6, mv, HALL + 2.55, T.mapV ? '' : 'V'); if (T.mapV) for (const u of [16.6, 19.2]) B(u, mv - .08, HALL, u + .1, mv - .02, HALL + .75, ''); this.sign(q, { u: 17.95, v: mv - .115, y: HALL + 1.65, w: 3.1, h: 1.6, f: 'v', row: 0 }, this.maps); g.as('glow', mul(A, .9)); B(16.3, mv - .12, HALL + 2.56, 19.6, mv, HALL + 2.60, T.mapV ? '' : 'V');
    const hy = Math.min(HALL + 3.0, T.roofAt(0) - 1); g.as(...F); B(GATE - .09, .3, hy - .30, GATE + .09, 5.7, hy + .30); for (const f of ['u', 'U']) { this.sign(q, { u: GATE + (f === 'U' ? .095 : -.095), v: 2.4, y: hy, w: 3.9, h: .46, f, row: f === 'U' ? 12 : 17 }); this.sign(q, { u: GATE + (f === 'U' ? .095 : -.095), v: 5.05, y: hy, w: 1.15, h: .46, f, row: 2, x0: .28, x1: .72 }, this.led); } g.as(...m); for (const v of [.6, 5.4]) g.bar([q * GATE, q * v, hy + .3], [q * GATE, q * v, Math.max(hy + .4, T.roofAt(q * v) + .1)], .025, 5);
    // ---- platform: a shop with maps on its ends, benches, bins, boards
    const [a, b, w] = KIOSK; this.shop(q, a, -w, b, w, FLOOR, T.shops[1], 'vV'); g.as(...F); B(a - .06, -1.5, FLOOR + .55, a, 1.5, FLOOR + 2.25, 'U'); this.sign(q, { u: a - .075, v: 0, y: FLOOR + 1.42, w: 2.8, h: 1.45, f: 'u', row: 0 }, this.maps);
    for (const u of SEATS) this.bench(q, u); g.as(...m); for (const u of [12.1, 26.3]) g.lathe(q * u, 0, FLOOR, [[.20, 0], [.22, .02], [.22, .82], [.16, .86], [.14, .80]], 10);
    for (const u of [10.6, 19.4, 27.6]) for (const e of [-1, 1]) { g.as(...F); g.b(q * u - .07, e * 4.6 - .95, HALL - 1.55, q * u + .07, e * 4.6 + .95, HALL - .92); g.as(T.run || 'glow', A); g.b(q * u - .075, e * 4.6 - .95, HALL - .94, q * u + .075, e * 4.6 + .95, HALL - .91, 'y'); g.as(...m); for (const v of [-.7, .7]) g.bar([q * u, e * 4.6 + v, HALL - .92], [q * u, e * 4.6 + v, HALL - .5], .015, 4); for (const f of ['u', 'U']) { const d = f === 'U' ? .075 : -.075; this.S.push({ u: q * u + d, v: e * 4.6, y: HALL - 1.09, w: 1.8, h: .24, f, row: e > 0 ? 13 : 14, x0: .2, x1: .8 }); this.led.push({ u: q * u + d, v: e * 4.6, y: HALL - 1.37, w: 1.8, h: .24, f, row: e > 0 ? 0 : 1 }); } }
    // clocks: one hangs where one comes off the escalator
    g.as(...F); B(6.2, -5.05, FLOOR + 2.86, 6.34, -4.15, FLOOR + 3.24); g.as(...m); g.bar([q * 6.27, q * -4.6, FLOOR + 3.24], [q * 6.27, q * -4.6, HALL - .3], .02, 5); g.bar([q * 6.27, q * -4.6, HALL - .3], [q * TOP, q * -4.6, HALL - .3], .02, 5); for (const f of ['u', 'U']) this.sign(q, { u: 6.27 + (f === 'U' ? .075 : -.075), v: -4.6, y: FLOOR + 3.05, w: .82, h: .32, f, row: 2, x0: .28, x1: .72 }, this.led);
    // name along the wall behind the trains
    for (const u of [4.5, 14, 24]) this.sign(q, { u, v: WW - (T.nameV || .06), y: FLOOR + 2.55, w: 4.4, h: .54, f: 'v', row: -1 });
  }
  bench(q, u) {
    const { g, T } = this, c = T.seat || ['wood', [.42, .22, .09]], A = T.accent; g.S = 0; for (const e of [-1, 1]) { g.as(...c); for (let k = 0; k < 4; k++) g.b(q * u - 1.25, e * (.10 + k * .115), FLOOR + .41, q * u + 1.25, e * (.20 + k * .115), FLOOR + .45); for (let k = 0; k < 3; k++) g.b(q * u - 1.25, e * (.055 + k * .005), FLOOR + .56 + k * .15, q * u + 1.25, e * (.095 + k * .005), FLOOR + .67 + k * .15); } g.as('metal', [.36, .37, .38]); for (const k of [-1.05, 0, 1.05]) { g.b(q * u + k - .03, -.50, FLOOR, q * u + k + .03, .50, FLOOR + .05); g.b(q * u + k - .03, -.07, FLOOR, q * u + k + .03, .07, FLOOR + .98); g.b(q * u + k - .03, -.50, FLOOR + .34, q * u + k + .03, .50, FLOOR + .40); } g.as(T.run || 'glow', mul(A, .8)).b(q * u - 1.2, -.46, FLOOR + .36, q * u + 1.2, .46, FLOOR + .38, 'Y'); this.lamp(q * u, 0, FLOOR + .2, A, .35, 1.6, 1);
  }
  // a small lit shop: shelves with goods behind a counter. f: open sides
  shop(q, u0, v0, u1, v1, y, [row, c, goods], f) {
    const { g, gl, T } = this, H = 2.75, B = (...a) => this.B(q, ...a), W = [1, .84, .60], um = (u0 + u1) / 2, vm = (v0 + v1) / 2; g.S = 1.3; g.as(...T.shopBody || ['gloss', mul(c, .55)]); B(u0, v0, y + H, u1, v1, y + H + .35, ''); B(u0, v0, y, u0 + .12, v1, y + H, 'yY'); B(u1 - .12, v0, y, u1, v1, y + H, 'yY'); if (f === 'V') B(u0, v0, y, u1, v0 + .1, y + H, 'yY'); g.S = 0;
    for (const e of f) { const s = e === 'V' ? 1 : -1, v = e === 'V' ? v1 : v0; g.as('wood', mul(c, .9)); B(u0 + .12, v - s * .05, y, u1 - .12, v - s * .45, y + 1.02, 'y'); g.as('marble', [.6, .58, .54]); B(u0 + .12, v + s * .04, y + 1.02, u1 - .12, v - s * .5, y + 1.06); g.as('glow', mul(c, .9)); B(u0 + .12, v, y + .06, u1 - .12, v + s * .004, y + .11, e === 'V' ? 'yYuUv' : 'yYuUV'); this.sign(q, { u: um, v: v + s * .015, y: y + H + .175, w: Math.min(3.0, u1 - u0 - .2), h: .29, f: e === 'V' ? 'V' : 'v', row }); g.as('gloss', c); for (let k = 0; k < 8; k++) { const a = u0 + (u1 - u0) * k / 8, b = u0 + (u1 - u0) * (k + 1) / 8; if (k & 1) g.as('gloss', [.82, .80, .74]); else g.as('gloss', c); const P = [[q * a, q * v, y + H], [q * b, q * v, y + H], [q * b, q * (v + s * .55), y + H - .28], [q * a, q * (v + s * .55), y + H - .28]]; g.quad(...P, true); } }
    // shelves
    const sv = f === 'V' ? v0 + .28 : vm; for (let j = 0; j < 4; j++) { const h = y + .55 + j * .5; g.as('wood', [.34, .20, .10]); B(u0 + .14, sv - .16, h, u1 - .14, sv + .16, h + .03); for (let u = u0 + .22, k = j * 3; u < u1 - .3; k++) { const G = goods[k % goods.length], r = ((k * 37 + j * 11) % 10) / 10, w = .10 + r * .13; g.as('gloss', G); if (k % 3) B(u, sv - .10, h + .03, u + w, sv + .10, h + .16 + r * .16, 'y'); else g.lathe(q * (u + w / 2), q * sv, h + .03, [[w * .45, 0], [w * .5, .02], [w * .5, .15], [w * .2, .22], [w * .2, .27], [.001, .27]], 7); u += w + .035; } }
    g.as('glow', W).b(q * (u0 + .3), q * vm - .05, y + H - .06, q * (u1 - .3), q * vm + .05, y + H - .02, 'Y'); this.lamp(q * um, q * vm, y + H - .4, W, 1.5, 3.4, (u1 - u0) / 2 - .5); void gl;
  }
  // down from the street: seen from above as well
  street(q) {
    const { up, T, s } = this, a = s.w - 1.85, b = s.w - .25, n = NU, L = SU - HU, H = .15 - HALL, wall = T.stairWall || T.wall, B = (...x) => this.B(q, ...x, up), m = T.metal || ['metal', [.52, .53, .54]]; up.S = 0;
    for (let k = 0; k < n; k++) { const u1 = SU - L * k / n, u0 = SU - L * (k + 1) / n, y1 = .15 - H * k / n, y0 = y1 - H / n; up.as('step', [.42, .42, .40]); this.B(q, u0, a, y0 - .02, u1, b, y0, 'yvVuU', up); up.as('step', [.26, .26, .26]); this.B(q, u1 - .001, a, y0, u1 + .02, b, y1, 'yYvVU', up); up.as('dots', [.72, .50, .08]); this.B(q, u0, a, y0, u0 + .05, b, y0 + .004, 'yvVuU', up); }
    up.S = 1.1; for (const [v, o] of [[a, -1], [b, 1]]) { up.as(...wall); this.B(q, HU, v, HALL - .1, SU, v + o * .18, .12, 'yYuU' + (o > 0 ? 'V' : 'v'), up); up.S = 0; const y = (u) => .15 - (SU - u) * H / L; up.as(...m); up.bar([q * 27.5, q * (v - o * .09), y(27.5) + .92], [q * HU, q * (v - o * .09), y(HU) + .92], .026, 6); for (const u of [27.4, 25, 22.6, 20.3]) up.bar([q * u, q * (v - o * .09), y(u) + .9], [q * u, q * v, y(u) + .82], .012, 4); up.as(T.run || 'glow', mul(T.accent, .9)); up.quad(...[[q * HU, q * (v - o * .006), y(HU) + .10], [q * SU, q * (v - o * .006), y(SU) + .10], [q * SU, q * (v - o * .006), y(SU) + .17], [q * HU, q * (v - o * .006), y(HU) + .17]][o > 0 ? 'slice' : 'reverse']()); up.S = 1.1; }
    up.as(...wall); this.B(q, HU, a, -1.0, HU + .18, b, .12, 'YyvVu', up); up.S = 0; void B;
    for (const u of [22, 26]) this.L.push([q * u, q * s.v, -.6, 1, .92, .80, 3.4, 0, 0]); this.sign(q, { u: HU + .19, v: s.v, y: -.42, w: 1.5, h: .26, f: 'U', row: -1 });
  }
}
export function rails(g, v, u0, u1) { g.as('conc', [.13, .10, .08]); const n = Math.round((u1 - u0) / 1.5); for (let k = 0; k < n; k++) { const u = u0 + (k + .5) * (u1 - u0) / n; g.b(u - .16, v - 1.2, BED, u + .16, v + 1.2, BED + .06, 'yvV'); } g.as('metal', [.46, .44, .42]); for (const s of [-1, 1]) g.b(u0, v + s * .72 - .035, BED + .06, u1, v + s * .72 + .035, BED + .20, 'yuU'); }
// the moving steps of all stations: every step knows its place in the row; the shader lets them run
export function stepsGeo() {
  const g = new Mk(4000); g.S = 0; const N = 42; for (const q of [-1, 1]) for (const [v0, v1, w] of LANES) for (let k = 0; k < N; k++) for (const [y0, y1, c, f] of [[-.02, 0, [.34, .35, .36], 'yuUvV'], [-.30, 0, [.14, .145, .15], 'yYU']]) { const n0 = g.n; g.as('step', c); g.b(q * .001, q * v0, y0, q * .4, q * v1, y1, turn(f, q)); if (c[0] > .3) { g.as('dots', [.75, .55, .05]); g.b(q * .002, q * v0, .001, q * .035, q * v1, .003, turn('yuUvV', q)); } g.tag ||= []; for (let i = n0; i < g.n; i++) g.tag[i] = [k, q, w]; }
  return g;
}
