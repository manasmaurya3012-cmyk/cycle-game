// Harbor City Airport as numbers: where runway, taxiways, terminal and gates lie, the timetable, and the whole way of an aeroplane from its gate through the air and back, worked out once.
// Metres, x east, y north, h up. No shapes here: airport.js draws the place, airliner.js the aeroplanes, airhall.js the inside, flights.js lets it all run.
import { pace } from './sky.js';
export const RUN = { x0: 130, x1: 1200, y: 1660, w: 22.5 }, TAXI = 1560, LINKS = [146, 500, 960, 1184];
export const HALL = { x0: 446, x1: 574, y0: 1378, y1: 1430 }, CONC = { x0: 574, x1: 846, y0: 1398, y1: 1430 }, EAST = { x0: 846, x1: 924, y0: 1378, y1: 1430 }, FL = .15;
export const GATES = [612, 680, 748, 816], STAND = 1482, BARS = [[405, 1370], [944.5, 1370]], TOWER = [986, 1412], HANGAR = [312, 1440, 384, 1500];
// the jet bridge of a gate: out of the lounge, up to the round tower, over to the door on the left side of the aeroplane
export const PORT = 22, DOORZ = 23.6, SILL = 4.45, BR0 = CONC.y1, BR1 = STAND - DOORZ, MIDH = 2.95, TUN = 1.45;      // TUN: half the width of the tunnel
export const bridgeAt = (g, x, y) => y < BR1 - 1.6 ? FL + (MIDH - FL) * Math.max(0, Math.min(1, (y - BR0 - .4) / (BR1 - BR0 - 2))) : MIDH + (SILL - MIDH) * Math.max(0, Math.min(1, (g + PORT - 1.6 - x) / 14.6));
// greenery: a garden in front of the concourse, clumps in the grass well away from the aeroplanes. [x, y, size, palm]
export const AIRLAWNS = [[578, 1362, 640, 1393], [648, 1362, 706, 1393], [762, 1366, 842, 1393]], AIRTREES = [];
{ let s = 5; const r = () => (s = s * 16807 % 2147483647) / 2147483647, clump = (x0, y0, x1, y1, n, p) => { for (let i = 0; i < n; i++) AIRTREES.push([x0 + r() * (x1 - x0), y0 + r() * (y1 - y0), .75 + r() * .5, r() < p ? 1 : 0]); }; for (const [a, b, c, d] of AIRLAWNS) clump(a + 3, b + 3, c - 3, d - 3, (c - a) / 5, .35); clump(150, 1492, 280, 1530, 34, .15); clump(262, 1432, 294, 1490, 16, .15); clump(1024, 1410, 1130, 1500, 46, .15); clump(1150, 1490, 1190, 1535, 12, .2); for (let x = 452; x < 570; x += 20) AIRTREES.push([x + 10 - (x > 500 ? 4 : 0), 1361.6, 1, 1]); }
// the round skid pad on the park island: the drift show had to leave the airfield when it was fenced in
export const PAD = { x: -829, y: -1322, r: 58 };
export const LINE = 'HARBOR AIR', FLIGHTS = [
  { n: 'HA 101', h: 6.5, name: 'Sunrise City Tour', short: 'SUNRISE CITY TOUR', way: 'day' }, { n: 'HA 205', h: 10.6, name: 'Skyline Tour', short: 'SKYLINE TOUR', way: 'day' }, { n: 'HA 309', h: 14.75, name: 'Six Islands Tour', short: 'SIX ISLANDS TOUR', way: 'day' },
  { n: 'HA 412', h: 18.75, name: 'Sunset Ocean Loop', short: 'SUNSET OCEAN LOOP', way: 'sea' }, { n: 'HA 518', h: 22.6, name: 'Moonlight Ocean Loop', short: 'MOONLIGHT OCEAN', way: 'sea' }, { n: 'HA 624', h: 2.5, name: 'Night Lights Loop', short: 'NIGHT LIGHTS LOOP', way: 'sea' }];
FLIGHTS.forEach((f, i) => { f.i = i; f.plane = i % 2; f.gate = 1 + i % 2; });
export const BOARD = 95, SHUT = 9;      // seconds before departure: boarding begins, the doors close
export const clock = (h) => { h = ((h % 24) + 24) % 24; const m = Math.round(h * 60) % 1440; return String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
// real seconds until the clock shows h
export function until(now, h) { let d = ((h - now) % 24 + 24) % 24, t = 0, a = ((now % 24) + 24) % 24; while (d > 1e-6) { const s = Math.min(d, .1); t += s / pace((a + s / 2) % 24); a = (a + s) % 24; d -= s; } return t; }
// ---------------------------------------------------------------- lines with round corners: P = [[x, y, radius of the corner], ...]
export function line(P, step = 3) {
  const o = [], at = []; const add = (x, y) => { const l = o.at(-1); if (l) { const d = Math.hypot(x - l[0], y - l[1]); if (d < 1e-4) return; o.push([x, y, l[2] + d]); } else o.push([x, y, 0]); }, to = (a, b) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(d / step / 4)); for (let i = 1; i <= n; i++) add(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); };
  add(P[0][0], P[0][1]); at.push(0); let c = P[0]; for (let i = 1; i < P.length; i++) { const p = P[i], q = P[i + 1]; if (!q || !p[2]) { to(c, p); at.push(o.at(-1)[2]); c = p; continue; } const a = [P[i - 1][0] - p[0], P[i - 1][1] - p[1]], b = [q[0] - p[0], q[1] - p[1]], la = Math.hypot(...a), lb = Math.hypot(...b), ang = Math.acos(Math.max(-1, Math.min(1, (a[0] * b[0] + a[1] * b[1]) / la / lb))), t = Math.min(p[2] / Math.tan(ang / 2), la * .98, lb * .98), r = t * Math.tan(ang / 2), s = [p[0] + a[0] / la * t, p[1] + a[1] / la * t]; to(c, s); const cr = a[0] * b[1] - a[1] * b[0] > 0 ? -1 : 1, n = [-a[1] / la * -cr, a[0] / la * -cr], m = [s[0] - n[0] * -r, s[1] - n[1] * -r], sw = Math.PI - ang, k = Math.max(2, Math.ceil(sw * r / step)), a0 = Math.atan2(s[1] - m[1], s[0] - m[0]); at.push(o.at(-1)[2] + sw * r / 2); for (let j = 1; j <= k; j++) { const w = a0 + cr * sw * j / k; add(m[0] + Math.cos(w) * r, m[1] + Math.sin(w) * r); } c = o.at(-1); } return { o, at, len: o.at(-1)[2] };
}
const on = (L, s) => { const o = L.o; let a = 0, b = o.length - 1; while (b - a > 1) { const m = a + b >> 1; if (o[m][2] <= s) a = m; else b = m; } const p = o[a], q = o[b], k = Math.max(0, Math.min(1, (s - p[2]) / (q[2] - p[2] || 1))); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, Math.atan2(-(q[0] - p[0]), q[1] - p[1])]; };
// ---------------------------------------------------------------- the ways through the air: [x, y, corner, height]
const AIRWAY = {
  // once round all six islands, a few hundred metres off the coast: the city always lies on the right, the open sea and the moon on the left
  sea: [[1980, 1660, 560, 120], [1980, -1500, 760, 265], [900, -2790, 700, 250], [-700, -2790, 760, 255], [-1880, -1500, 700, 260], [-1880, 500, 900, 250], [-2320, 1000, 420, 235], [-2320, 1660, 420, 190]],
  // down the east coast, over the port and the marina, up again across park, city and beach
  day: [[1950, 1660, 540, 125], [1950, -200, 700, 330], [1260, -1750, 620, 370], [300, -2300, 620, 360], [-820, -1800, 640, 360], [-520, -500, 620, 385], [150, 420, 560, 390], [-260, 1010, 420, 380], [-1500, 690, 560, 330], [-2320, 780, 420, 260], [-2320, 1660, 420, 190]] };
const PUSH = 27, REST = 9, WAIT = 4, TX = 9.5, V2 = 76, CR = 88, sm = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
const cache = {};
// everything about one flight from one gate, t = 0 when it leaves: { at(t) -> { x, y, h, yaw, pitch, roll, v }, and the moments }
export function journey(gate, way) {
  const key = gate + way; if (cache[key]) return cache[key]; const g = GATES[gate], W = AIRWAY[way], n = W.length;
  const back = line([[g, STAND], [g, TAXI, 38], [g + 62, TAXI]], 1), fw = line([[g + 62, TAXI], [LINKS[0], TAXI, 26], [LINKS[0], RUN.y, 26], ...W.map((p) => [p[0], p[1], p[2]]), [LINKS[2], RUN.y, 30], [LINKS[2], TAXI, 30], [g, TAXI, 38], [g, STAND]], 3), S = fw.at;
  const x0 = LINKS[0] + 26, sH = S[2] + 21, on0 = (x) => sH + x - x0, lift = on0(900), last = S[2 + n], end = S[3 + n], TD = 300, touch = end - 30 * .7 - (LINKS[2] - TD), exit = end - 40, st = fw.len;
  // speed: between two marks the push is even
  const V = [[0, 0], [22, TX], [S[1] - 40, TX], [S[1] - 18, 5], [S[1] + 20, 5], [S[2] - 14, 5], [sH, 0], [sH + .01, 0], [lift, V2], [lift + 900, CR], [touch - 2600, CR], [touch - 1300, 74], [touch, 67], [touch + 420, 26], [exit - 10, 8], [S[4 + n] - 20, 5.5], [S[4 + n] + 30, 7], [S[5 + n] - 60, TX], [S[5 + n] - 24, 4.5], [st - 24, 3], [st, 0]].filter((q, i, a) => !i || q[0] > a[i - 1][0]);
  // height: [where, how high, how steep]
  const H = [[lift, 0, .004], [lift + 420, 26, .115]]; W.forEach((p, i) => { if (i < n - 1) H.push([S[3 + i], p[3], 0]); }); H.push([touch - 3000, 178, -.045], [touch - 380, 17, -.056], [touch, 0, -.010]);
  const hAt = (s) => { if (s <= lift || s >= touch) return [0, 0]; let i = 0; while (i < H.length - 2 && H[i + 1][0] < s) i++; const [a, p, m] = H[i], [b, q, k] = H[i + 1], L = b - a, u = (s - a) / L, u2 = u * u, u3 = u2 * u; return [(2 * u3 - 3 * u2 + 1) * p + (u3 - 2 * u2 + u) * L * m + (3 * u2 - 2 * u3) * q + (u3 - u2) * L * k, ((6 * u2 - 6 * u) * (p - q)) / L + (3 * u2 - 4 * u + 1) * m + (3 * u2 - 2 * u) * k]; };
  const T = [], DT = .2, J = { DT, gate, way, push: PUSH, taxi: PUSH + REST }; let t = 0; const put = (p, h = [0, 0], v = 0, s = -1, w = p[2]) => T.push({ x: p[0], y: p[1], h: h[0], sl: h[1], yaw: w, v, s });
  for (; t < PUSH; t += DT) { const u = t / PUSH, k = sm(u), p = on(back, k * back.len); put(p, [0, 0], -back.len * 6 * u * (1 - u) / PUSH, -1, p[2] + Math.PI); } for (let k = 0; k < REST / DT; k++) put([g + 62, TAXI, Math.PI / 2]);
  let s = 0, i = 0, hold = 0; const mark = (n, w) => { if (J[n] === undefined && s >= w) J[n] = T.length * DT; };
  while (s < st - .02 && T.length < 9000) { while (i < V.length - 2 && V[i + 1][0] <= s) i++; const [a, p] = V[i], [b, q] = V[i + 1], u = (s - a) / (b - a); let v = Math.sqrt(Math.max(.05, p * p + (q * q - p * p) * u)); if (V[i][0] >= sH && !hold) { hold = WAIT / DT; J.hold = T.length * DT; for (let k = 0; k < hold; k++) put(on(fw, s), [0, 0], 0, s); J.roll = T.length * DT; v = .4; } const e = on(fw, s); put(e, hAt(s), v, s); mark('lift', lift); mark('up', lift + 240); mark('clean', lift + 700); mark('high', S[3]); mark('down', touch - 3000); mark('gear', touch - 2200); mark('touch', touch); mark('off', exit); const v2 = Math.sqrt(Math.max(.05, p * p + (q * q - p * p) * Math.min(1, (s + v * DT - a) / (b - a)))); s = Math.min(st, s + (v + v2) / 2 * DT); }
  put([g, STAND, Math.PI], [0, 0], 0, st); J.end = (T.length - 1) * DT; J.T = T;
  // turns, noses and wings: the body follows softly
  for (let k = 1; k < T.length; k++) { let d = T[k].yaw - T[k - 1].yaw; d -= Math.round(d / 6.2831853) * 6.2831853; T[k].yaw = T[k - 1].yaw + d; } const N = T.length, soft = (f, w, times = 2) => { for (let r = 0; r < times; r++) { const c = [0]; for (let k = 0; k < N; k++) c.push(c[k] + T[k][f]); for (let k = 0; k < N; k++) { const a = Math.max(0, k - w), b = Math.min(N - 1, k + w), m = Math.min(k - a, b - k); T[k][f] = (c[k + m + 1] - c[k - m]) / (2 * m + 1); } } };
  const kL = Math.round(J.lift / DT), kT = Math.round(J.touch / DT); for (let k = 0; k < N; k++) { const q = T[k], a = T[Math.max(0, k - 1)], b = T[Math.min(N - 1, k + 1)], w = (b.yaw - a.yaw) / (2 * DT), air = k > kL && k < kT; q.roll = air && q.h > 12 ? Math.max(-.42, Math.min(.42, Math.atan(w * q.v / 9.81))) : 0; q.pitch = Math.atan(q.sl) * .85 + (k > kL - 12 && k < kT ? .035 + .075 * sm(1 - (k - kL) / 90) * sm((k - kL + 12) / 14) * (k < kT - 200 ? 1 : 0) + (k > kT - 260 ? .012 : 0) + .03 * sm(1 - (kT - k) / 18) : k >= kT ? .035 * sm(1 - (k - kT) / 16) : 0); }
  soft('roll', 14); soft('pitch', 7); { const y0 = T.map((q) => q.yaw); soft('yaw', 5); T.forEach((q, k) => { if (q.h < 1 && Math.abs(q.yaw - y0[k]) > .2) q.yaw = y0[k]; }); }
  J.at = (t, o = {}) => { const f = Math.max(0, Math.min(N - 1.001, t / DT)), i = f | 0, k = f - i, a = T[i], b = T[Math.min(N - 1, i + 1)]; for (const n of ['x', 'y', 'h', 'yaw', 'pitch', 'roll', 'v']) o[n] = a[n] + (b[n] - a[n]) * k; return o; }; return (cache[key] = J);
}
