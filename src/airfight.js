// A fight in the terminal or on board: everybody there can be hit and falls, the others scream, run for the doors or cower in their seats, and security comes to arrest whoever began it.
// On board all of it takes place in the space of the aeroplane, which may be on the ground or two hundred metres up in a turn.
import * as THREE from 'three';
import { SILL, DOORZ, GATES, PORT, BR0, BR1, SHUT, FL } from './airfield.js';
import { WALK, GATE } from './aircabin.js';
import { DOORS, OUTS } from './airport.js';
import { terminal } from './airguard.js';
import { Nav } from './nav.js';
const R = Math.random, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), hyp = Math.hypot, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const CROSS = [-23.4, -10.4, 8.25, 14.75], AISLE = 1.31;      // where one gets from one aisle to the other
export function fearMoves(F) {
  if (F.clips.cower) return; const m = (q) => q.map(([x, y, z]) => [-x, y, z]), A = [[.62, .55, .55], [-.70, .62, -.28]], B = [[.55, .68, .45], [-.62, .70, -.34]], up = [[.62, .75, .22], [.12, 1, .18]], up2 = [[.92, .42, .25], [.30, 1, .20]], hd = [[.80, .42, .40], [-.85, .52, -.10]], h2 = [[.74, .50, .42], [-.80, .60, -.12]], loop = (n, T, base, a, b) => F.forge(n, T, 16, [[0, a], [.5, b], [1, a]], base, true);
  const bend = (x, y = 0) => ({ spine: [x, y, 0], chest: [x * .45, y, 0], head: [.35, y * 1.5, 0] });
  loop('cower', .62, 'stand', { armL: A, armR: m(A), legL: [[.12, -.82, .55], [.02, -.92, -.42]], legR: [[-.12, -.80, .58], [-.02, -.90, -.46]], ...bend(.42, .05) }, { armL: B, armR: m(B), legL: [[.12, -.80, .58], [.02, -.92, -.44]], legR: [[-.12, -.82, .55], [-.02, -.90, -.44]], ...bend(.47, -.05) });
  loop('cowerSit', .55, 'sit', { armL: A, armR: m(A), ...bend(.46, .06) }, { armL: B, armR: m(B), ...bend(.52, -.06) }); loop('screamSit', .48, 'sit', { armL: hd, armR: m(hd), spine: [-.05, .22, 0], head: [-.16, .30, 0] }, { armL: h2, armR: m(h2), spine: [.05, .12, 0], head: [-.06, .18, 0] });
  loop('scream', .5, 'stand', { armL: hd, armR: m(hd), spine: [-.06, .12, 0], head: [-.14, .1, 0] }, { armL: h2, armR: m(h2), spine: [.08, -.12, 0], head: [-.04, -.1, 0] }); loop('handsup', .5, 'run', { armL: up, armR: m(up2) }, { armL: up2, armR: m(up) });
}
export class AirFight {
  constructor(F) {
    Object.assign(this, { F, G: F.G }); this.hot = 0; this.jobs = []; this.cry = 0; this.crew = [0, 1, 2].map((i) => ({ i, on: false, x: 0, y: 0, z: 0, hue: .3 }));
    this.hall = { list: F.hall.folk, take: (f) => this.takeHall(f) }; this.line = { list: [], take: (q) => { q.gone = 1; q.on = false; this.G.folk.leave(q.p); return { k: q.p.k, hue: q.p.hue, sc: q.p.sc, x: q.x, z: q.z, y: q.y, yaw: q.yaw }; } }; const own = this; this.cab = { get list() { const p = own.F.mine; return p ? [...(p.list || []), ...own.crew] : []; }, take: (e) => this.takeCabin(e) };
    this.feet = new Nav(F.port.W, { x0: 440, y0: 1345.4, nx: 490, ny: 86, s: 1, r: .28, y: .15, skip: (q) => q.door }); this.lean = new THREE.Matrix4(); this.qt = new THREE.Quaternion();
  }
  // the aeroplane has moved on since they were drawn
  fresh() { const F = this.F, p = F.mine; if (p) { const o = p.L.o, y = o.h + SILL; for (const e of p.list || []) if (e.on) { F.world(o, [e.q.x, e.q.z], e); e.y = y; } for (const e of this.crew) if (e.on && e.l) { F.world(o, e.l, e); e.y = y; } } }
  after(t, fn) { this.jobs.push({ t, fn }); }
  // ---------------------------------------------------------------- figures of the crowd that become full persons
  takeHall(f) { this.keep(f); f.gone = 1; f.on = false; this.G.folk.leave(f.p); let x = f.x, z = f.z; if (f.seat) { x += Math.sin(f.yaw) * .55; z += Math.cos(f.yaw) * .55; } const o = { k: f.p.k, hue: f.p.hue, sc: f.p.sc, x, z, y: FL, yaw: f.yaw, pal: f.p.pal, from: f }; return f.job === 'sec' ? { ...o, role: 'cop', own: 1, hp: 70, dmg: 8 } : o; }
  keep(f) { f.home ||= { x: f.x, z: f.z, y: f.y, yaw: f.yaw, seat: f.seat, act: f.p.act, tool: f.p.tool }; }
  // out of the seat into the aisle beside it, an arm's length from whoever stands there
  takeCabin(e) {
    const F = this.F, p = F.mine, o = p.L.o, me = this.G.me, l = F.local(o, me.x, me.z); e.gone = 1; e.on = false; if (e.i !== undefined) { const q = F.crew.a[e.i]; this.G.folk.leave(q.p); return { k: q.p.k, hue: q.p.hue, pal: q.p.pal, sc: 1, x: e.x, z: e.z, y: e.y, yaw: Math.atan2(me.x - e.x, me.z - e.z), deck: p }; }
    const s = Math.sign(e.q.x || l[0] || 1) * AISLE; let z = e.q.z - .1; if (Math.abs(l[0] - s) < .6 && Math.abs(l[1] - z) < .85) z = l[1] + (Math.sign(z - l[1]) || 1) * .85; const w = F.world(o, [s, clamp(z, -22.6, 14.7)], {}); return { k: e.k, hue: e.h, sc: 1, x: w.x, z: w.z, y: o.h + SILL, yaw: Math.atan2(me.x - w.x, me.z - w.z), deck: p, slip: { t: 0, x: e.q.x, z: e.q.z - .04 } };
  }
  // ---------------------------------------------------------------- a blow has landed. true: dealt with here, not in the street
  hit(a, r, fresh, n) {
    const G = this.G, L = G.law, p = a.deck?.train ? null : a.deck, hall = !p && a.y < 7 && (terminal(a.x, -a.z) || this.F.guard.zone === 'hall'); if (!p && !hall) return false; const first = !(this.hot > 0), K = G.fight.atk?.k || G.fight.seat.a?.k; this.hot = 26;
    // a kick, a hook or a blow when somebody is already weak takes him off his feet
    if (r === 'hit' && a.role !== 'cop' && a.st !== 'down' && (K === 'kick' ? R() < .6 : K === 'hook' ? R() < .45 : a.hp < a.max * .4 && R() < .5)) { const m = G.me; G.actors.knock(a, a.x - m.x, a.z - m.z, 2.2, K); }
    if (!L.off) L.add(L.stars ? n * .7 : Math.max(n, 11), a.x, a.z);
    if (a.role !== 'cop') a.pace = Math.min(a.pace, .72);      // whoever is hurt runs slower than the player
    if (first || r === 'out') { this.yell(a.role === 'cop' ? 3 : 5); if (hall) this.panic(a.x, a.z); }
    if (hall) { if (first || L.stars > 1 && a.role === 'cop' && r === 'out') this.call(first ? 2 : 1); } else if (first || !p.riot) this.riot(p); return true;
  }
  yell(n) { for (let i = 0; i < n; i++) this.after(.05 + i * .22 + R() * .3, () => this.G.S_.scream?.(.5 + R() * .5)); }
  // ---------------------------------------------------------------- terminal
  panic(x, z) {
    for (const f of this.F.hall.folk) { const d = hyp(f.x - x, f.z - z); if (f.gone || f.job === 'sec' || f.fear !== undefined || d > 48) continue; this.keep(f); f.fear = .15 + d / 16 + R() * .5; f.hide = f.job ? R() < .75 : f.seat ? R() < .25 : R() < .12; f.east = Math.abs(f.x - x) < 2 ? R() < .5 : f.x > x; f.wave = R() < .45; f.v = 3.3 + R() * 1.1; } this.F.hall.fled = true;
  }
  exits(east) { return this.feet.ready ? this.feet.field((east ? OUTS : DOORS).map((x) => [x, 1366])) : null; }
  // one step of somebody frightened; false: he is out of the building
  run(f, dt) {
    const p = f.p, W = this.F.port.W; if ((f.fear -= dt) > 0) { p.mv = 0; return true; } if (f.hide || !this.feet.ready) { const s = f.seat ? 'cowerSit' : 'cower'; if (p.act !== s) { p.act = s; p.tool = p.up = null; } p.mv = 0; return true; }
    if (f.seat) { const x = f.x + Math.sin(f.yaw) * .5, z = f.z + Math.cos(f.yaw) * .5; f.seat = null; f.y = FL; f.x = x; f.z = z; } p.act = 'scream'; p.tool = null; p.up = f.wave ? 'handsup' : null; const D = this.exits(f.east), q = D && this.feet.step(D, f.x, -f.z, 2); if (!q) { f.hide = true; return true; } if (q[2] < 1.6) return false;
    const h = Math.atan2(q[0] - f.x, -q[1] - f.z); f.yaw += wrap(h - f.yaw) * Math.min(1, dt * 9); const v = f.v * (.35 + .65 * clamp(Math.cos(wrap(h - f.yaw)))), nx = f.x + Math.sin(f.yaw) * v * dt, nz = f.z + Math.cos(f.yaw) * v * dt; if (this.feet.open[this.feet.cell(nx, -nz)] && !W.hit(nx, nz, .12, { y: FL }, (s) => s.yaw === undefined && s.kind !== 'person' && s.kind !== 'player' && !s.door)) { f.x = nx; f.z = nz; } else { f.x += Math.sin(h) * v * .6 * dt; f.z += Math.cos(h) * v * .6 * dt; } p.mv = v; p.ph += v * dt / Math.max(.4, this.G.folk.stride(p, p.k)); return true;
  }
  // when it is quiet again they come back, unseen
  back(f, cam, now) { const o = f.home; if (!o) { f.gone = 0; return true; } if (!now) { if (this.hot > 0 || this.G.law.stars || f.who && !f.who.gone) return false; const e = cam.matrixWorld.elements, dx = o.x - cam.position.x, dz = o.z - cam.position.z, d = hyp(dx, dz); if ((f.gone || hyp(f.x - o.x, f.z - o.z) > 1) && d < 34 && dx * -e[8] + dz * -e[10] > -2 && d > 1) return false; } Object.assign(f, { x: o.x, z: o.z, y: o.y, yaw: o.yaw, seat: o.seat, gone: 0, who: null, fear: undefined, sx: undefined }); f.p.act = o.act; f.p.tool = o.tool; f.p.up = null; f.p.mv = 0; f.home = null; return true; }
  // security in the hall: the nearest ones run up
  call(n) { const G = this.G, me = G.me, L = this.F.hall.folk.filter((f) => f.job === 'sec' && !f.gone).sort((a, b) => hyp(a.x - me.x, a.z - me.z) - hyp(b.x - me.x, b.z - me.z)); for (const f of L.slice(0, n)) { const a = G.actors.add({ ...this.takeHall(f), st: 'chase', pace: 1.12 }); a.t = 0; } if (L.length) { G.S_.whistle?.([.25, .2, .6]); this.after(.7, () => { G.ui.line('Security', 'Stop! Stay where you are!'); G.S_.speak?.('Security! Stop! Stay where you are!'); }); } }
  // ---------------------------------------------------------------- on board
  riot(p) {
    const G = this.G; p.riot = 1; this.after(.8, () => { G.ui.line('Crew', 'Stop it! Security to the cabin, now!'); G.S_.speak?.('Security to the cabin, now!'); }); this.after(1.2, () => this.flee(p, 3)); for (const t of [2.6, 6.5]) this.after(t, () => this.marshal(p)); if (p.t === null || p.t < -SHUT || p.t > p.J.end + 9) this.call(2);
  }
  // a few near the fight leave their seats and run along the aisle
  flee(p, n) { const G = this.G, me = G.me; if (this.F.mine !== p) return; const L = (p.list || []).filter((e) => e.on && !e.gone && Math.abs(Math.abs(e.q.x) - AISLE) < .75 && hyp(e.x - me.x, e.z - me.z) > 1.7).sort((a, b) => hyp(a.x - me.x, a.z - me.z) - hyp(b.x - me.x, b.z - me.z)); for (const e of L.slice(0, n)) { const a = G.actors.add({ ...this.takeCabin(e), role: 'civ', st: 'flee', hp: 45 + R() * 20, pace: .72 }); a.brave = .1; } this.yell(4); }
  marshal(p) {
    const G = this.G, F = this.F, me = G.me; if (F.mine !== p || !G.law.stars || G.ending) return; const A = G.actors.list.filter((a) => a.deck === p && a.role === 'cop'); if (A.length >= (G.law.stars > 2 ? 3 : 2)) return; const l = F.local(p.L.o, me.x, me.z), S = [[1.31, -23.1], [-1.31, -10.4], [1.31, -10.4], [-1.31, 8.25], [1.31, 8.25], [.6, 14.7]].map((s) => [hyp(s[0] - l[0], s[1] - l[1]), s]).filter(([d]) => d > 6.5).sort((a, b) => a[0] - b[0]), s = S[Math.min(A.length, S.length - 1)][1], w = F.world(p.L.o, s, {});
    G.actors.add({ role: 'cop', k: 0, hue: R(), x: w.x, z: w.z, y: p.L.o.h + SILL, yaw: Math.atan2(me.x - w.x, me.z - w.z), st: 'chase', hp: 70, dmg: 8, deck: p }); if (!A.length) { G.ui.line('Air security', 'Hands where I can see them!'); G.S_.speak?.('Air security! Hands where I can see them!'); }
  }
  // ---------------------------------------------------------------- every step
  update(dt) {
    const G = this.G, F = this.F, me = G.me, A = G.actors, L = G.law; if (F.mine && G.fight.busy) this.fresh(); this.feet.ready || F.hall.state === 2 && F.hall.d < 60 && this.feet.tick(this.hot > 0 ? 6 : 1.5); for (const j of this.jobs) j.t -= dt; const go = this.jobs.filter((j) => j.t <= 0); if (go.length) { this.jobs = this.jobs.filter((j) => j.t > 0); if (!G.ending) for (const j of go) j.fn(); }
    if (!(this.hot > 0)) return; this.hot -= dt; if (L.stars) this.hot = Math.max(this.hot, 8); if (F.guard.zone !== 'hall' && !F.mine) this.hot -= dt * 2; if ((this.cry -= dt) < 0) { this.cry = .5 + R() * 1.5 + (26 - this.hot) * .05; if (F.guard.zone === 'hall' || F.mine) G.S_.scream?.(.25 + R() * .45); }
    // police that waits at the door of an aeroplane which has come back
    const p = F.mine; if (p && L.stars && p.t > p.J.end + 10 && !p.met) { p.met = 1; const g = GATES[p.g]; for (const d of [2.2, 3.4]) A.add({ role: 'cop', k: 0, x: g + PORT - 1.6 - d, z: -BR1 + (d > 3 ? .4 : -.4), y: SILL - .3, st: 'chase', hp: 70, dmg: 8 }); }
    for (const a of A.list) { if (a.deck?.train) continue; if (a.deck && a.role !== 'cop' && a.st === 'flee' && a.t > 1.5 && a.v < .35) { a.st = 'stand'; a.want = 'cower'; a.t = 0; } if (!a.deck && p && a.role === 'cop' && a.y > 3.3 && p.open > .8 && p.dock > .98) { const l = F.local(p.L.o, a.x, a.z); if (l[0] > -3.3 && l[0] < -2 && Math.abs(l[1] + DOORZ) < .9) { a.deck = p; a.goal = null; } } }
  }
  // the day goes on somewhere else (arrested, in hospital)
  calm() { this.hot = 0; this.jobs = []; for (const p of this.F.planes) this.sweep(p); }
  // the aeroplane has left or is empty: nobody of these stays behind in it
  sweep(p) { for (const a of this.G.actors.list.slice()) if (a.deck === p) this.G.actors.drop(a); p.riot = 0; p.met = 0; for (const e of this.crew) e.gone = 0; }
  // whoever stands in the cabin goes where the aeroplane goes
  carry(p, old, dw) { const F = this.F, o = p.L.o; for (const a of this.G.actors.list) if (a.deck === p) { F.world(o, F.local(old, a.x, a.z), a); a.yaw += dw; a.y = o.h + SILL; } }
  aboard(a, dt) {
    const F = this.F, p = a.deck, o = p.L.o, me = this.G.me, door = p.open > .8 && p.dock > .98, l = F.local(o, a.x + (a.vx + a.kx) * dt, a.z + (a.vz + a.kz) * dt); let b = null, m = 1e9; for (const [x0, x1, z0, z1] of door && a.role === 'cop' ? [...WALK, GATE] : WALK) { const x = clamp(l[0], x0, x1), z = clamp(l[1], z0, z1), d = hyp(x - l[0], z - l[1]); if (d < m) { m = d; b = [x, z]; } } if (m > .3) { const k = .06 / m; b = [l[0] + (b[0] - l[0]) * k, l[1] + (b[1] - l[1]) * k]; }
    if (F.mine === p && a.st !== 'down') { const q = F.local(o, me.x, me.z), dx = b[0] - q[0], dz = b[1] - q[1], e = hyp(dx, dz); if (e < .5 && Math.abs(dx) < .5) b[1] = q[1] + (Math.sign(dz) || 1) * Math.sqrt(.25 - dx * dx); } F.world(o, b, a); a.y = o.h + SILL; const s = a.slip; if (s) { /* out of the seat past the neighbour's knees into the aisle */ s.t += dt; const k = Math.min(1, s.t / .55), u = 1 - k * k * (3 - 2 * k); a.sx = (s.x - b[0]) * u; a.sz = (s.z - b[1]) * u; a.sy = -.22 * u; if (k === 1) { a.slip = null; a.sx = a.sz = a.sy = 0; } } if (door && a.role === 'cop' && F.mine !== p && b[0] < -2.75) { a.deck = null; a.y = SILL; a.goal = null; }
  }
  // the player does not walk through a guard or somebody who fights
  block(p, l) { for (const a of this.G.actors.list) { if (a.deck !== p || a.st === 'down' || a.st === 'rise' || a.role !== 'cop' && a.st !== 'fight') continue; const q = this.F.local(p.L.o, a.x, a.z), dx = l[0] - q[0], dz = l[1] - q[1], e = hyp(dx, dz); if (e < .46 && e > 1e-3) l[1] = q[1] + (Math.sign(dz) || 1) * Math.sqrt(Math.max(0, .2116 - dx * dx)); } return l; }
  // ways: along the aisles, in the terminal round desks and seats, through gate and bridge. null: straight ahead as in the street
  nav(a, tx, tz) {
    if (a.deck?.train) return null; const F = this.F, G = this.G, me = G.me, p = F.mine;
    if (a.deck) { const o = a.deck.L.o, l = F.local(o, a.x, a.z); let t; if (p === a.deck) t = F.local(o, a.role === 'cop' ? me.x : tx, a.role === 'cop' ? me.z : tz); else if (a.deck.open > .8 && a.deck.dock > .98) t = [-3.3, -DOORZ]; else return [a.x, a.z, false]; const s = l[0] < 0 ? -1 : 1, u = t[0] < 0 ? -1 : 1, out = (q) => { const w = F.world(o, q, {}); return [w.x, w.z, false]; }; if (Math.abs(t[1] - l[1]) < 1.1 && CROSS.some((c) => Math.abs(l[1] - c) < .8) || s === u && Math.abs(t[1] - l[1]) < .9) return out(t); if (s === u) return out([s * AISLE, t[1]]); const c = CROSS.reduce((b, q) => Math.abs(q - l[1]) + Math.abs(q - t[1]) < Math.abs(b - l[1]) + Math.abs(b - t[1]) ? q : b); return out(Math.abs(l[1] - c) < .4 ? [u * AISLE, c] : [s * AISLE, c]); }
    if (a.role !== 'cop' || F.guard.zone !== 'hall') return null; const y = -a.z, my = -me.z, i = p ? p.g : my > BR0 + .1 ? GATES.findIndex((g) => me.x > g && me.x < g + PORT + 3) : -1, X = i < 0 ? 0 : GATES[i] + PORT;
    if (y > BR0 + .1 && a.x > 560) { if (i < 0) { const k = GATES.reduce((b, g) => Math.abs(g + 12 - a.x) < Math.abs(b + 12 - a.x) ? g : b) + PORT; return y > BR1 - 1.7 && a.x < k - 1.2 ? [k - .2, -BR1, false] : [k, -(BR0 - 1.6), false]; } if (!p && (y > BR1 - 1.7 ? my > BR1 - 1.8 : my < BR1 - 1.7)) return null; return y > BR1 - 1.7 ? p ? [X - PORT + 2.7, -BR1, false] : [X, -(BR1 - 3), false] : [X - .2, -(BR1 - .3), false]; }
    if (i >= 0 && hyp(a.x - X, y - BR0 + .8) < 1.5) return [X, -(BR0 + 2.5), false]; if (i < 0 && G.actors.sees(a.x, a.z, me.x, me.z, a.y + .3, 40) && this.clear(a, me)) return null; if (!this.feet.ready) return null; if (this.F.t > (this.gt || 0) || !this.gd || this.gi !== i) { this.gt = this.F.t + .5; this.gi = i; this.gd = this.feet.field([i >= 0 ? [X, BR0 - .7] : [me.x, my]]); } const q = this.gd && this.feet.has(a.x, y) && this.feet.step(this.gd, a.x, y, 2); return q ? [q[0], -q[1], false] : null;
  }
  // nothing to walk round between two people? Desks and rows of seats do not hide anybody, but they stand in the way
  clear(a, b) { const d = hyp(b.x - a.x, b.z - a.z), W = this.F.port.W, at = { y: FL }, f = (s) => s.yaw === undefined && s.kind !== 'person' && s.kind !== 'player' && !s.door; for (let u = .5; u < d - .3; u += .45) if (W.hit(a.x + (b.x - a.x) * u / d, a.z + (b.z - a.z) * u / d, .24, at, f)) return false; return true; }
  // where a frightened full person runs: [dx, dz], null: just away
  away(a, me) { if (a.deck?.train) return null; if (a.deck) { const o = a.deck.L.o, l = this.F.local(o, a.x, a.z), q = this.F.local(o, me.x, me.z), s = l[0] < 0 ? -1 : 1, w = this.F.world(o, [s * AISLE, (l[1] - q[1] || 1) > 0 ? 14.8 : -23.4], {}); return [w.x - a.x, w.z - a.z]; } if (!terminal(a.x, -a.z) || a.y > 2) return null; const D = this.exits(a.x > me.x), q = D && this.feet.step(D, a.x, -a.z, 2); return q && q[2] > 2 ? [q[0] - a.x, -q[1] - a.z] : null; }
  // after everybody has his pose: those on board lean with the aeroplane
  tilt() { let last = null; for (const a of this.G.actors.list) if (a.deck?.L.lean) { if (last !== a.deck) { last = a.deck; last.L.lean(this.lean); this.qt.setFromRotationMatrix(this.lean); } if (a.sx || a.sz) { const y = a.deck.L.o.yaw, s = Math.sin(y), c = Math.cos(y); a.mesh.position.x += a.sx * c + a.sz * s; a.mesh.position.z += -a.sx * s + a.sz * c; a.mesh.position.y += a.sy; } a.mesh.position.applyMatrix4(this.lean); a.mesh.quaternion.premultiply(this.qt); } }
}
