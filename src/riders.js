// Getting on and off the metro. While a train comes in, some of those who wait walk to where its doors will be; when it stands, first the ones who want to leave get up and come out,
// then the others go in and sit down. Who has come out stays on the platform or rides up the moving stairs. Everybody is through before the doors close.
// Inside the train a place is [across, along] in the car (metro.js, local), on the platform [u, v] of the station (line.js).
import { DOORS, GAP } from './mtrain.js';
import { HALL, FLOOR, TOP, BOT } from './line.js';
import { ramp, GATE } from './hallkit.js';
import { quality } from './quality.js';
const R = Math.random, SPEED = .62, sg = (x) => x < 0 ? -1 : 1, clamp = (x, a, b) => Math.max(a, Math.min(b, x)), wrap = (a) => a - Math.round(a / 6.283185307) * 6.283185307;
export const FULL = () => quality.tier.lite ? [6, 5] : [8, 8];
// where the doors of the train that stops at length S will be: [u, v, car, door]
const marks = (M, s, S) => { const o = []; for (let i = 0; i < 3; i++) for (const d of DOORS) { const p = M.K.pos(S + (1 - i) * GAP + d); o.push({ u: s.U(p[0], -p[1]), v: s.V(p[0], -p[1]), i, d, n: 0, out: 0 }); } return o; };
const spot = (s, u, v) => ({ x: s.x + u * s.dx + v * s.dy, z: -(s.y + u * s.dy - v * s.dx) });
export function flow(M, G, dt, me, N) {
  const T = G.T, s = N.s, all = () => [...G.L, ...G.W]; if (!T || T.id < 0) { for (const g of G.W) if (g.walk) step(M, G, g, dt, me); return; } const w = T.w, H = M.K.H, k = w.wait >= 0 ? w.k : (w.k + 1) % H.length, stop = H[k].a, here = M.P.metro[stop.i] === s, key = here && (w.wait >= 0 || w.left < 11) ? `${T.id}/${k}/${s.i}` : null;
  if (key && G.plan?.key !== key && !(w.wait > 8)) plan(M, G, key, s, H[k].a.s, me); const P = G.plan; if (P && P.key !== key && P.live) { P.live = false; for (const g of all()) if (g.on && !g.in) { g.on = null; g.walk = null; } }
  if (P?.live && w.wait >= 0) {
    const free = T.open > .85; for (const g of P.off) if (!g.out && free && w.wait < 9 && G.L.includes(g)) { g.out = 1; const c = g.mk, l = g.l || [g.q.s * 1.06, -g.q.u], a = [-.42, l[1] + (Math.abs(l[1]) % 2.8 < .5 ? .5 * sg(-c.d - l[1]) : 0)]; g.l = l.slice(); g.walk = { c: T.cars[c.i], i: 0, wait: g.no * .7, L: [['c', a[0], a[1]], ['c', -.72, -c.d + .1 * sg(l[1] + c.d)], ['c', -2.35, -c.d]] }; const t = sg(c.v), h = g.no % 2 ? 1 : -1; g.walk.t = t; g.walk.L.push(['s', c.u + h * .3, t * 4.95]); if (g.no % 3 !== 2) g.walk.L.push(...up(t)); else g.walk.L.push(['s', clamp(c.u + h * (3 + R() * 3), -27, 27), t * (4.7 + R() * .4)]); g.st = 'ride'; g.want = null; g.q = null; }
    for (const g of P.on) if (!g.in && !g.walk && g.on && free && w.wait < 11.2 && !P.off.some((o) => o.mk === g.on && !o.done)) { const c = g.on, car = T.cars[c.i], used = new Set([...G.L.filter((o) => o.ci === c.i), ...P.on.filter((o) => o.in)].map((o) => o.q).filter(Boolean)), at = me.cabin?.car === car ? M.local(car, me.x, me.z) : null, q = M.seat.filter((q) => !used.has(q) && !(me.car === car && me.q === q) && !(at && Math.hypot(at[0] - q.s * .9, at[1] + q.u) < .9)).sort((a, b) => Math.abs(a.u - c.d) + (a.s < 0) - Math.abs(b.u - c.d) - (b.s < 0))[0];
      g.in = 1; g.ci = c.i; g.l = M.local(car, g.x, g.z); const sit = q && R() < .8; g.nq = sit ? q : null; const z = sit ? -q.u : -c.d + sg(R() - .5) * (1.2 + R() * .6); g.walk = { c: car, i: 0, L: [['c', -2.2, -c.d], ['c', -.72, -c.d], ['c', sit ? q.s * .55 : -.42, z + (sit && Math.abs(z) % 2.8 < .4 ? .4 : 0)]] }; g.st = 'ride'; g.want = null; }
  }
  for (const g of all()) if (g.walk) step(M, G, g, dt, me, w);
  // whoever rode up comes back down after a while, as the next passenger
  if (!P?.live || w.wait < 0) for (const g of G.W) if (g.upst && !g.walk && (g.rest = (g.rest ?? 5 + R() * 14) - dt) < 0) { const t = sg(s.U(g.x, g.z)); g.rest = undefined; g.upst = false; g.st = 'ride'; g.want = null; g.walk = { i: 0, t, L: [['s', t * (GATE + 1.2), t * 2], ['s', t * (GATE - 1.1), t * 2], ['s', t * (TOP + .7), t * .95], ['s', t * (BOT - 1.3), t * .95], ['s', t * (BOT - 1.4), t * 4.3], ['s', t * (BOT - 3 - R() * 14), t * (4.5 + R() * .5)]] }; }
  for (const g of G.W) if (g.on && !g.walk && !g.in) g.yaw += wrap(g.fy - g.yaw) * Math.min(1, dt * 6);
  for (const g of all()) { if (!g.walk) { if (g.tread) g.tread = g.tread > .05 ? g.tread * .8 : 0; else g.tread = undefined; } }
}
// up the moving stairs, through a gate and out of the way
const up = (t) => [['s', t * (BOT - 1.5), t * 4.95], ['s', t * (BOT - .55), t * 3.35], ['s', t * (TOP + .7), t * 3.35], ['s', t * (GATE - 1.1), t * 3], ['s', t * (GATE + 1.2), t * 3], ['s', t * (18.2 + R() * 1.6), t * (5.4 + R() * 1.4)]];
function plan(M, G, key, s, S, me) {
  const D = marks(M, s, S), [nl, nw] = FULL(), t = sg(D[4].v), P = G.plan = { key, live: true, off: [], on: [] }, n = clamp(2 + (R() * 3 | 0), 1, G.L.length - 3), U = me.y < -8 ? s.U(me.x, me.z) : 0;
  const L = G.L.filter((g) => !g.walk && g.ci !== undefined).sort(() => R() - .5); for (const g of L.slice(0, n)) { const z = g.q ? g.q.u : -g.l[1], c = D.filter((c) => c.i === g.ci).sort((a, b) => Math.abs(a.d - z) - Math.abs(b.d - z))[0]; g.mk = c; g.no = c.out++; g.out = g.done = 0; P.off.push(g); }
  // those on this side of the platform; the nearest to the player first, so that one sees it
  const m = clamp(n + nl - G.L.length, 1, 4), W = G.W.filter((g) => !g.walk && !g.upst && g.y < FLOOR + .5 && sg(s.V(g.x, g.z)) === t).sort((a, b) => Math.abs(s.U(a.x, a.z) - U) - Math.abs(s.U(b.x, b.z) - U)); void nw;
  for (const g of W.slice(0, m)) { const u = s.U(g.x, g.z), c = D.slice().sort((a, b) => Math.abs(a.u - u) + a.n * 2.5 - Math.abs(b.u - u) - b.n * 2.5)[0], h = sg(u - c.u); g.on = c; g.in = 0; const e = c.u + h * (1.05 + c.n * .35); c.n++; g.bn = null; g.st = 'ride'; g.ghost = false; g.want = null; g.walk = { i: 0, wait: R() * 1.2, face: 1, t, L: [['s', u + (e - u) * .15, t * 4.95], ['s', e, t * 5.0]] }; P.on.push(g); }
}
function step(M, G, g, dt, me, w) {
  const W = g.walk, s = G.s, p = W.L[W.i]; if (W.wait > 0) { W.wait -= dt; g.tread = 0; if (g.l && W.c) { M.world_(W.c, g.l, g); g.y = FLOOR; } return; }
  let tx, tz; if (p[0] === 'c') { M.world_(W.c, [p[1], p[2]], TMP); tx = TMP.x; tz = TMP.z; } else { const q = spot(s, p[1], p[2]); tx = q.x; tz = q.z; } let dx = tx - g.x, dz = tz - g.z; const d = Math.hypot(dx, dz) || 1e-6; const late = w && w.wait > 11.5 && p[0] === 'c', V = (g.pace || 1) * (late ? 2.1 : 1.32), stair = p[0] === 's' && g.y > FLOOR + .15 && g.y < HALL - .15;
  if (d < (p[0] === 'c' ? .07 : .16)) { W.i++; if (p[0] === 'c' && p[1] < -2 && !g.in && !g.done) { g.done = 1; g.l = null; g.q = null; g.ci = undefined; g.ghost = false; const i = G.L.indexOf(g); if (i >= 0) { G.L.splice(i, 1); G.W.push(g); } } if (W.i >= W.L.length) end(M, G, g, W, s); return; }
  g.cv = Math.min(V, (g.cv || 0) + dt * 2.6); let v = Math.min(g.cv, .35 + d * 2.2); dx /= d; dz /= d; if (p[0] === 's' && !stair) for (const o of [...G.W, me]) { if (o === g || Math.abs(o.y - g.y) > 1) continue; const ex = g.x - o.x, ez = g.z - o.z, e = Math.hypot(ex, ez) || 1e-3; if (e > .75) continue; const k = (.75 - e) * 2.4, f = dx * ez - dz * ex > 0 ? 1 : -1; dx += ex / e * k - dz * f * k * .8; dz += ez / e * k + dx * f * k * .8; } { const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; }
  const q = Math.min(d, (v + (stair ? SPEED - .5 : 0)) * dt); g.x += dx * q; g.z += dz * q; if (p[0] === 's' && !stair) { const u = s.U(g.x, g.z), vv = s.V(g.x, g.z); if (g.y < FLOOR + .5 && Math.abs(vv) > 5.55) { const b = spot(s, u, sg(vv) * 5.55); g.x = b.x; g.z = b.z; } }
  g.tread = stair ? Math.max(.4, v - .5) : v; g.yaw += wrap(Math.atan2(dx, dz) - g.yaw) * Math.min(1, dt * 7); if (p[0] === 'c') { g.l = M.local(W.c, g.x, g.z); g.y = FLOOR; } else { const u = s.U(g.x, g.z), t = W.t || 1; g.y = Math.abs(s.V(g.x, g.z)) < 4 && u * t > BOT && p[2] * t < 4 && (g.y < FLOOR + .1 ? Math.abs(p[2]) < 4 && u * t < BOT + 1.5 : true) ? ramp(u * t) : g.y > HALL - .4 ? HALL : FLOOR; }
}
const TMP = {};
function end(M, G, g, W, s) {
  g.walk = null; g.tread = .3; g.cv = 0; if (g.in) { g.in = 0; g.on = null; g.ci = [0, 1, 2].find((i) => G.T.cars[i] === W.c); g.base = g.nq ? 'sit' : 'ride'; g.sl = g.l[0]; g.q = g.nq; g.ghost = true; if (g.q) { g.l = null; g.st = 'sit'; } else { g.fc = g.yaw - W.c.yaw; g.st = 'ride'; g.want = R() < .5 ? 'phone' : null; } const i = G.W.indexOf(g); if (i >= 0) { G.W.splice(i, 1); G.L.push(g); } return; }
  const v = s.V(g.x, g.z), t = sg(v); g.st = 'stand'; g.x0 = g.x; g.vx = g.vz = g.kx = g.kz = 0; if (g.on) { g.st = 'ride'; g.fy = Math.atan2(t * s.dy, t * s.dx); return; } g.face = Math.atan2(t * s.dy, t * s.dx) + (g.y > HALL - 1 ? Math.PI : 0); g.want = R() < .6 ? 'phone' : null; g.upst = g.y > HALL - 1;
}
