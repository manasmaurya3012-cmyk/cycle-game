// Who may be where at the airport. Runway, apron and the air above them are closed: first a warning, then the police. Their cars, and only theirs, are let in through the barriers;
// here is also the way they take over the airfield, and the guards at the two gates.
import { Build } from './build.js';
import { FENCE } from './isles.js';
import { BARS, HALL, CONC, EAST, BR0, BR1, GATES, PORT, SHUT, RUN, FL } from './airfield.js';
import { DOORS, OUTS } from './airport.js';
import { GUARD } from './folk.js';
import { Nav } from './nav.js';
const R = Math.random, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), hyp = Math.hypot, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), ease = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const FIELD = (() => { const P = []; for (const [a, b] of FENCE) for (const p of [a, b]) if (!P.length || hyp(p[0] - P.at(-1)[0], p[1] - P.at(-1)[1]) > .5) P.push(p); return P; })();
export const fenced = (x, y) => { let c = false; for (let i = 0, j = FIELD.length - 1; i < FIELD.length; j = i++) { const [a, b] = FIELD[i], [d, e] = FIELD[j]; if (b > y !== e > y && x < (d - a) * (y - b) / (e - b) + a) c = !c; } return c; };
const box = (q, x, y) => x > q.x0 && x < q.x1 && y > q.y0 && y < q.y1;
export const terminal = (x, y) => box(HALL, x, y) || box(CONC, x, y) || box(EAST, x, y);
export const onField = (x, y) => fenced(x, y) && !(y < BR0 + .3 && x > HALL.x0 - 1 && x < EAST.x1 + 1) && !(y < 1384 && x > 440 && x < 930);
const GOALS = [[383, 1350], [937, 1350]], SKY = 85, LANE = 3.85, SPAN = 4.5;      // up to which height the air belongs to the airport; middle of a lane beside the booth, length of a boom
export class Guard {
  constructor(F) {
    Object.assign(this, { F, G: F.G }); this.zone = ''; this.alarm = 0; this.w = { t: 0, n: 0, bar: 0, cool: 0, f: 0 }; const W = this.W = F.port.W;
    this.men = BARS.flatMap(([x, y]) => [[x - 5.5, y - 1.5], [x + 5.5, y - 1.5]].map(([a, b]) => { const g = { hx: a, hy: b, x: a, y: b, yaw: 0, p: { k: GUARD[a > x ? 1 : 0], hue: R(), act: 'stand', gait: 'casual', mv: 0, ph: 0, t: R() * 5, seed: 0, sc: 1 } }; g.o = { g, x: a, z: -b, y: .15, on: false, hue: g.p.hue }; return g; }));
    this.crowd = { list: this.men.map((g) => g.o), take: (o) => this.take(o) };
    // the booms: each with its own solid bar that is only out of the way while it stands up
    this.booms = BARS.flatMap(([x, y]) => [-1, 1].map((s) => { const b = new Build(); for (let k = 0; k < 9; k++) b.col(k % 2 ? [.62, .05, .04] : [.60, .605, .60], .5).box(s * k * .5, -.06, -.05, s * (k + 1) * .5, .06, .05); b.col([.60, .605, .60], .5).box(s * 2.2 - .02, -.80, -.02, s * 2.2 + .02, -.04, .02).box(s * -.55, -.12, -.09, s * -.1, .12, .09); const m = b.mesh(F.port.kit); m.matrixAutoUpdate = false; F.scene.add(m); const cx = x + s * LANE, o = { x: x + s * 1.75, cx, y, s, k: 0, m, wall: { x0: cx - 2.65, x1: cx + 2.65, z0: -y - .12, z1: -y + .12, kind: 'barrier', lo: -1, hi: 3 } }; W.put(o.wall, o.wall.x0, o.wall.z0, o.wall.x1, o.wall.z1); this.lift(o); return o; }));
    this.car = new Nav(W, { x0: 88.8, y0: 1250, nx: 232, ny: 97, s: 5, r: 1.7, y: 0, land: true, skip: (q) => q.kind === 'barrier' });
  }
  lift(o) { const k = o.k * o.k * (3 - 2 * o.k); o.m.matrix.makeRotationZ(o.s * k * 1.38).setPosition(o.x, FL + .92, -o.y); o.m.matrixWorldNeedsUpdate = true; o.wall.lo = o.k > .6 ? 1e6 : -1; }
  // where the player is: 'field' out on the airfield, 'sky' in the air above it, 'hall' in the terminal, a bridge or an aeroplane at its gate, 'air' on a flight, '' anywhere else
  where() {
    const G = this.G, me = G.me, b = G.body(), p = me.cabin?.air ? me.cabin.p : null; if (G.ending) return this.zone === 'air' ? 'air' : ''; if (G.mode === 'fly') return ''; if (p) return p.t === null || p.t < -SHUT || p.t > p.J.end + 9 ? 'hall' : 'air'; if (me.cabin) return ''; const x = b.x, y = -b.z, h = b.y || 0; if (h < -2) return '';
    if (b === me && h > .3 && h < 7 && y > BR0 && y < BR1 + 3 && GATES.some((g) => x > g && x < g + PORT + 3)) return 'hall'; if (h < 4 && terminal(x, y)) return 'hall'; if (h < 7 && y >= BR0 - .2 && y < BR0 + 9 && GATES.some((g) => Math.abs(x - g - PORT) < 2)) return 'hall'; if (G.mode === 'heli' && !b.ground) return h < SKY && fenced(x, y) ? 'sky' : ''; return h < 30 && onField(x, y) ? 'field' : '';
  }
  say(t, k = 'cop') { this.G.say(t, 3600, k); this.G.S_.speak?.(t); }
  update(dt) {
    const G = this.G, L = G.law, w = this.w, b = G.body(), me = G.me, foot = b === me, x = b.x, y = -b.z, z = this.zone = this.where(), low = (b.y || 0) < 2.4 && (b.y || 0) > -2, shut = z === 'field' || z === 'sky';
    if (hyp(x - 660, y - 1500) < 700) this.car.tick(1.5);
    // at the barrier: a word first, then a sharp one, then the police
    const near = !z && !me.cabin && low && G.mode !== 'fly' ? BARS.find(([a, c]) => Math.abs(x - a) < 9 && y < c + 1 && y > c - 13) : null;
    if (near && y > near[1] - 9) { const push = y > near[1] - (foot ? 2.1 : 4.2) - (b.hz || 0) * .4; if (!w.said) { w.said = 1; this.say(foot ? 'Staff only. The terminal entrance is over there' : 'Stop! No cars beyond this gate. Please use the parking area'); G.S_.whistle?.([.18, .3]); } if (push) { w.bar += dt; if (w.bar > 2.6 && w.n === 0) { w.n = 1; this.say('Step back from the gate now!'); G.S_.whistle?.([.4]); } else if (w.bar > 7 && w.n === 1) { w.n = 2; this.say('Last warning. The police are being called'); this.alarm = 5; } else if (w.bar > 12 && w.n === 2) { w.n = 3; w.bar = 3; this.wanted(20); setTimeout(() => { w.n = 1; }, 9000); } } } else if (!near) { w.said = 0; w.bar = Math.max(0, w.bar - dt * .5); if (w.bar < .1) w.n = 0; }
    // inside the closed area, on the ground or above it
    if (shut) {
      const run = z === 'field' && Math.abs(y - RUN.y) < RUN.w + 6; w.t += dt; w.out = 0; if (w.t > .3 && !w.f) { w.f = 1; w.at = w.t; this.say(z === 'sky' ? 'Restricted airspace! Turn away from the airport now' : run ? 'You are on the runway! Leave it at once' : 'Restricted area! Leave the airfield now'); G.S_.whistle?.([.2, .2, .5]); this.alarm = 9; }
      if (w.f === 1 && w.t - w.at > (run ? 4 : 6)) { w.f = 2; w.at = w.t; this.wanted(24); this.alarm = 12; } else if (w.f === 2 && w.t - w.at > 18) { w.at = w.t; this.alarm = 9; if (L.heat < 100) this.wanted(16); }
      if (w.f === 2 && L.stars) { L.spot = [b.x, b.z]; L.lost = 0; }      // the tower sees every corner of it
    } else if (w.f) { w.out = (w.out || 0) + dt; if (w.out > (w.f === 2 && L.stars ? 40 : 7)) { w.f = 0; w.t = 0; } }
    if (z === 'hall' && L.stars && this.F.fray.hot > 8.5) { L.spot = [b.x, b.z]; L.lost = 0; }      // so do the cameras in the terminal, for a while
    for (const a of G.actors.list) if (a.role === 'cop' && a.unit) a.keep = L.stars > 0 && (z === 'hall' || z === 'field');      // they come from far off: nobody forgets them on the way
    if (!L.stars) L.sky = false; else if (z === 'sky' && w.f === 2) L.sky = true;
    if (this.alarm > 0) { this.alarm -= dt; if ((w.beat = (w.beat || 0) - dt) < 0) { w.beat = .55; G.S_.blip?.(w.up ? 740 : 990, .4, .05, 'square'); w.up = !w.up; } }
    this.gates(dt); this.guards(dt, x, y, foot, z === 'field' && low, near);
  }
  wanted(n) { const G = this.G, L = G.law, b = G.body(); if (L.off) return; L.add(n, b.x, b.z); if (this.zone) L.next = Math.min(L.next, .2); }
  // a boom goes up for a police car that is on its way in or out and comes down behind it, but never on anybody
  gates(dt) { for (const o of this.booms) { const near = this.G.law.units.some((u) => u.st === 'drive' && u.site && Math.abs(u.c.x - o.cx) < 3.4 && Math.abs(-u.c.z - o.y) < 17 && (Math.abs(Math.cos(u.c.yaw)) > .5 || Math.abs(-u.c.z - o.y) < 3.5)), held = o.k > .2 && !near && this.W.bodies.some((q) => Math.abs(q.x - o.cx) < 2.6 + (q.hx || .2) && Math.abs(q.z + o.y) < .5 + (q.hz || .3) && (q.y || 0) < 3), k = clamp(o.k + (near || held ? dt * 1.25 : -dt * .8)); if (k !== o.k) { o.k = k; this.lift(o); } } }
  // the junction where the police turn off the road: at the gate that is nearer, in the terminal at the doors. null: no business of the airport
  post(b, c) { const z = this.zone; if (z === 'hall') return [clamp(b.x, DOORS[0], OUTS[1]), 1355]; if (z !== 'field' && z !== 'sky') return null; const d = (q) => hyp(q[0] - b.x, q[1] + b.z) + (c ? hyp(q[0] - c.x, q[1] + c.z) : 0), [p, q] = GOALS; return d(p) < d(q) ? p : q; }
  // the way of one police car. null: drive as everywhere; { road }: by road to the junction nearest to this spot; { go, top }: over the airfield; { out }: get out here
  site(u, b, foot) {
    const c = u.c, x = c.x, y = -c.z, z = this.zone, L = this.G.law, inn = fenced(x, y) && y > 1371, want = z === 'field' || z === 'sky'; u.site = !!(z === 'hall' || want || inn); L.far = z === 'hall' || want ? 900 : 420; if (!u.site) return null; const C = this.car; if (!C.tick(12)) return inn ? { go: [x, c.z], top: 0 } : null;
    const bx = b.x, by = -b.z, d = hyp(bx - x, by - y);
    if (foot && z === 'field' && inn && d < 15) return Math.abs(c.v) < 1.5 ? { out: 1 } : { go: [bx, b.z], top: 0 };
    if (want && inn && z === 'field' && d < 45 && Math.abs((b.y || 0) - (c.y || 0)) < 3 && this.G.actors.sees(x, c.z, b.x, b.z, .8, 60)) return null;
    if (!want && !z && inn && d < 30 && fenced(bx, by)) return null;
    const goal = want ? [bx, by] : z === 'hall' ? [[...DOORS, ...OUTS].reduce((a, q) => Math.abs(q - bx) < Math.abs(a - bx) ? q : a), 1355] : hyp(bx - 383, by - 1350) < hyp(bx - 937, by - 1350) ? [383, 1350] : [937, 1350], D = C.has(x, y) && (inn || y < 1388) ? C.field([goal]) : null, gate = Math.abs(y - 1370) < 26 && this.booms.some((o) => Math.abs(o.cx - x) < 22), q = D && C.step(D, x, y, gate ? 1 : 2); if (!q) return inn ? { go: [408.8, -1390], top: 6 } : { road: this.post(b, c) };
    if (z === 'hall' && q[2] < 9) return Math.abs(c.v) < 1.5 ? { out: 1 } : { go: [q[0], -q[1]], top: 0 }; if (z === 'field' && foot && (q[2] < 9 || d < 10)) return Math.abs(c.v) < 1.5 ? { out: 1 } : { go: [q[0], -q[1]], top: 0 }; let top = gate ? 7 : 15; if (z === 'sky' && q[2] < 26) top = Math.max(0, (q[2] - 14) * .8);
    // waits until the boom is up
    const g = this.booms.find((o) => Math.abs(o.cx - x) < 3.4 && Math.abs(o.y - y) < 15 && (q[1] - y) * (o.y - y) > 0); if (g && g.k < .7) top = Math.min(top, Math.max(0, (Math.abs(g.y - y) - 4.4) * 1.3)); return { go: [q[0], -q[1]], top };
  }
  take(o) { const g = o.g; g.gone = o.gone = 1; o.on = false; this.G.folk.leave(g.p); return { k: g.p.k, hue: g.p.hue, sc: 1, x: g.x, z: -g.y, yaw: g.yaw, role: 'cop', own: 1, hp: 70, dmg: 8, from: g }; }
  // the men at the gates turn to whoever comes, wave him off, run when somebody is inside, and go after him in earnest once he is wanted
  guards(dt, x, y, foot, on, near) {
    const G = this.G, A = G.actors; for (const [i, g] of this.men.entries()) {
      if (g.gone) { if (g.who?.gone && !this.zone && !G.law.stars && !near) { g.gone = g.o.gone = 0; g.who = null; g.x = g.hx; g.y = g.hy; } else continue; }
      const dx = x - g.x, dy = y - g.y, d = hyp(dx, dy), chase = on && foot && d < (i % 2 ? 160 : 260); if (chase && this.w.f === 2 && G.law.stars && d < 130 && A.list.filter((a) => a.role === 'cop').length < 6) { const a = A.add({ ...this.take(g.o), st: 'chase' }); void a; continue; }
      let tx = g.hx, ty = g.hy, v = 0; if (chase) { tx = x - dx / (d || 1) * 1.7; ty = y - dy / (d || 1) * 1.7; } const ex = tx - g.x, ey = ty - g.y, e = hyp(ex, ey); if (e > .25) { v = Math.min(chase ? 5.4 : 1.4, e * 3); g.x += ex / e * v * dt; g.y += ey / e * v * dt; } g.p.mv = ease(g.p.mv, v, 8, dt); g.p.ph += g.p.mv * dt / 1.5; const alert = d < 16 && (near || on); g.p.act = alert && g.p.mv < .3 ? (this.w.n || on ? 'signal' : 'teach') : 'stand'; const yaw = v > .4 ? Math.atan2(ex, -ey) : alert ? Math.atan2(dx, -dy) : 0; g.yaw += wrap(yaw - g.yaw) * Math.min(1, dt * 6); g.o.x = g.x; g.o.z = -g.y;
    }
  }
  draw(dt, cam) { const F = this.G.folk, { x, y, z } = cam.position; for (const g of this.men) { const d = g.gone ? 99 : hyp(g.x - x, g.y + z, y); g.o.on = d < 70; if (d > 70) { F.leave(g.p); continue; } g.p.t += dt; g.p.whole = g.o; g.p.own = this.crowd; F.put(g.p, g.x, .15, -g.y, g.yaw, d, dt); } for (const o of this.booms) o.m.visible = hyp(o.x - x, o.y + z) < 420; }
}
