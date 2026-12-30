// Motor boats and helicopters the player can use.
import * as THREE from 'three';
import { HeliKit } from './heli.js';
import { sitTargets } from './hero.js';
import { chase, reach } from './cars.js';
import { keys, stick } from './input.js';
import { ease, wrap } from './physics.js';
import { wave } from './sea.js';
import { SEA } from './plan.js';
import { shared } from './materials.js';
import { WORLD } from './coast.js';
const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), HALF = new THREE.Quaternion(0, 1, 0, 0), ONE = new THREE.Vector3(1, 1, 1);
const CEIL = 900;      // the tallest mast ends at 494 m
const HULL = [[.7, 1.15, .15, 2.8], [-1, 1.15, .15, 2.8], [-3, .5, 1.2, 2.8], [-5.2, .7, 1.2, 3.2], [0, 4.7, 2.85, 3.35]];      // helicopter: [forward, radius, from, to]
const PILOT = [.40, .555, -.92];      // helicopter: the pilot's seat on the cabin floor
const SKIDS = [[1.2, .9], [1.2, -.9], [-1.2, .9], [-1.2, -.9], [0, 0]];
export class Craft {
  constructor(scene, P, world, kit, kitCity, wheel, hero, helis, fleet) {
    this.scene = scene; this.kitM = kit; this.helis = new HeliKit(...helis); this.world = world; this.list = []; this.P = P; this.hero = hero; this.fleet = fleet; for (const b of fleet.parked) this.list.push(b);      // boats: boats.js
    const h = P.places.find((p) => p.k === 'heli'), pads = [[h.x, .19, -h.y, 0]]; for (const b of P.blds) if (b.padAt) pads.push([b.padAt[0], b.padAt[2], -b.padAt[1], 1.57]); else if (b.heli) { const t = b.tiers[b.tiers.length - 1], c = b.pts.reduce((a, p) => [a[0] + p[0] / b.pts.length, a[1] + p[1] / b.pts.length], [0, 0]); pads.push([c[0], t.h + .03, -c[1], 1.57]); } pads.push([580, .19, -1300, 1.57]); this.pads = pads;
    for (const [x, y, z, yaw] of pads) this.heli(scene, 0, x, y, z, yaw);
    this.wheel = wheel; wheel.visible = false; scene.add(wheel); wheel.userData.sea = 'boat'; wheel.matrixAutoUpdate = true;
  }
  // its place in the harbour or on its pad, and how it looks when it has burnt: the same material, with every corner black
  settle_(o) { o.home = { x: o.x, y: o.y, z: o.z, yaw: o.yaw }; o.char = (on) => { o.mesh.traverse((q) => { if (!q.isMesh || !q.geometry.attributes._k) return; q.userData.fine ||= q.geometry; if (!on) { q.geometry = q.userData.fine; return; } const G = q.userData.fine, g = G.userData.char ||= (() => { const g = new THREE.BufferGeometry(); for (const k in G.attributes) g.setAttribute(k, G.attributes[k]); g.setIndex(G.index); const n = G.attributes._k.count, c = new Uint8Array(n * 4), p = G.attributes.position; for (let i = 0; i < n; i++) { const a = .5 + .5 * Math.sin(p.getX(i) * 9 + p.getZ(i) * 5) * Math.cos(p.getY(i) * 11 - p.getZ(i) * 7), r = a > .8 ? 1.4 : 1; c.set([(24 + 38 * a) * r, 24 + 32 * a, 23 + 28 * a, 238], i * 4); } g.setAttribute('_k', new THREE.BufferAttribute(c, 4, true)); return g; })(); q.geometry = g; }); }; this.list.push(o); this.world.add(o); }
  heli(scene, police, x, y, z, yaw) {
    const m = this.helis.make(police); scene.add(m.root); m.root.userData.sea = 'air'; const o = { k: 'heli', kind: 'car', kind2: 'heli', mesh: m.root, m3: m, x, z, y, yaw, vx: 0, vz: 0, vy: 0, v: 0, w: 0, pt: 0, rl: 0, vp: 0, vr: 0, gear: 1, tq: 0, spin: x % 1, rpm: 0, hx: .95, hz: 2.2, round: .6, shape: [[0, 0, 4.6], [-4.6, 0, 1.1]], low: [[.6, 0, 1.15], [-1, 0, 1.15], [-4.4, 0, .9]], hp: 100, m: 2.2, ground: true }; this.settle_(o); this.pose(o); return o;
  }
  // the police machine: same helicopter in white and blue, never one to get into
  spare() { const o = this.heli(this.scene, 1, 0, -900, 0, 0); this.list.splice(this.list.indexOf(o), 1); this.world.remove(o); return o; }
  // the machine within reach. on: the hull one stands on, whose boat is not reached from outside
  reach(x, z, y, on, swim) { let b = null, d = 1e9; for (const o of this.list) { if (o.hp <= 0 || Math.abs(o.x - x) > 32 || Math.abs(o.z - z) > 32 || on && o.hull === on) continue; const g = this.world.gap(o, x, z, 0, {}), h = Math.abs((o.k === 'boat' ? -1.8 : o.y) - y); if (g < (o.k === 'boat' ? 2 : 1.7) && h < (o.k === 'boat' ? 2 : 2.6) && Math.abs(o.v) < 1 && g < d && (o.boat !== 'yacht' || swim)) { d = g; b = o; } } if (b?.boat !== 'yacht') return b; const p = b.hull.out(0, .62, 25); return { act: 'Climb up', step: [p[0], p[2], p[1]] }; }
  enter(o) { this.me = o; o.cy = o.yaw; o.st = 0; o.ped = 0; }
  // where to step out: nearest free firm ground beside it. On a ship that is the deck it stands on
  door() {
    const o = this.me, W = this.world; if (o.k === 'heli' && !o.ground) return null;
    if (o.k === 'boat') { const s = o.boat === 'yacht' ? null : this.fleet.shore(o); if (s) return s; const K = o.Q.s, e = K.exit || K.T.exit, y = K.helm.y, p = o.hull.out(e[0], y, e[1]); return [p[0], p[2], p[1]]; }
    const y = o.y; for (const lim of [.7, 1.3, 2.3]) { if (lim > 2 && o.on) break; for (let r = 1.5; r < 5.4; r += .35) for (let i = 0; i < 24; i++) { const a = o.yaw + i / 24 * 6.2832 + Math.PI / 2, x = o.x + Math.sin(a) * r, z = o.z + Math.cos(a) * r, h = W.height(x, z, y + Math.min(1.9, lim)); if (h < -2.45 || Math.abs(h - y) > lim || o.on && W.under !== o.on || W.gap(o, x, z, .3, {}) < .1) continue; if (!W.hit(x, z, .3, { y: h })) return [x, z, h]; } } return null;
  }
  leave() { const o = this.me; this.me = null; o.v = o.k === 'boat' ? 0 : o.v; this.wheel.visible = false; this.hero.ghost(false); this.beheaded(false); }
  // ---------------------------------------------------------------- driving a boat: it has no brakes, only water
  sail(dt) {
    const o = this.me, T = o.T, big = o.boat === 'yacht', k = o.hp > 0 ? keys : { ...keys, pedal: 0, brake: 0 }, W = this.world, d0 = big ? .03 : .10, d1 = (T.acc / T.top - d0) / T.top; o.ped = ease(o.ped, k.pedal ? 1 : 0, big ? .8 : 2.2, dt); const sp = Math.abs(o.v), v0 = o.v; let a = k.pedal ? T.acc * o.ped : k.brake ? (o.v > .4 ? -T.acc * .8 : o.v > (big ? -2 : -3.5) ? -T.acc * .4 : 0) : 0; a -= o.v * (d0 + d1 * sp) + Math.sign(o.v) * Math.min(big ? .05 : .1, sp); o.v += a * dt; o.rev = k.brake && o.v < .1;
    const ask = k.left - k.right, sl = Math.min(1, sp / T.top); o.st = ease(o.st, ask, big ? .9 : 3.2, dt); o.w = ease(o.w, o.st * Math.min(1, sp / (big ? 3 : 3.5)) * T.turn * (1 - .45 * sl) * Math.sign(o.v || 1), T.quick, dt); o.yaw += o.w * dt; o.rpm = ease(o.rpm || 0, .15 + .7 * o.ped + .1 * sl, big ? 1 : 4, dt); const sn = Math.sin(o.yaw), cs = Math.cos(o.yaw);
    const n = Math.max(1, Math.ceil(sp * dt / .25)); for (let i = 0; i < n; i++) { const px = o.x, pz = o.z; o.x -= sn * o.v * dt / n; o.z -= cs * o.v * dt / n; W.solve(o, o.shape, (q) => { const into = o.v * (-sn * q.nx - cs * q.nz); if (into < 0) { if (-into > 1.5) { this.bang = Math.min(1, -into / 9); } if (-into > 3) o.hp = Math.max(0, o.hp - (-into - 2) ** 1.5 * (big ? .5 : 1.1)); o.v *= big ? .1 : -into > 1 ? -.18 : .5; } }); if (o.shape.some(([f]) => W.base(o.x - sn * f, o.z - cs * f) > (big ? -3.4 : -2.95))) { o.x = px; o.z = pz; if (Math.abs(o.v) > 2) this.bang = .4; if (Math.abs(o.v) > 5) o.hp = Math.max(0, o.hp - (Math.abs(o.v) - 4) ** 1.5 * .6); o.v *= big ? -.05 : -.15; this.aground = true; }
      // the mast and the bridge of the yacht under a low bridge
      if (big && [[-4.8, 16.6], [4, 11]].some(([f, h]) => W.lid(o.x - sn * f, o.z - cs * f, SEA + 3, SEA + h))) { o.x = px; o.z = pz; if (Math.abs(o.v) > 1) this.bang = .3; o.v *= -.1; this.low = true; } }
    this.edge(o); o.acc_ = ease(o.acc_ || 0, Math.max(-9, Math.min(9, (o.v - v0) / dt)), 4, dt);
    // white water: thrown up on both sides where the hull meets the sea, and behind the engines
    if (sp > (big ? 3 : 5) && this.fx) {
      // the bow throws water aside, the engines a plume behind
      const N = dt * (big ? 24 + sp * 5 : sp * 3 * T.spray), go = big ? .3 : .55; for (let i = Math.floor(N + Math.random()); i > 0; i--) { const q = Math.random() < .5 ? -1 : 1, f = o.hz * (big ? .55 + Math.random() * .3 : .05 + .34 * Math.random() - .25 * sl), w = o.hx * (big ? .62 : .98), x = o.x - sn * f + cs * q * w, z = o.z - cs * f - sn * q * w, out = q * (big ? 1.6 + sp * .12 : 1 + sp * .17 * T.spray); this.fx.sheet(x, wave(x, z) + .1, z, cs * out - sn * o.v * go, big ? 1.6 : 1 + sp * .10 * T.spray, -sn * out - cs * o.v * go, big ? 1.1 : .55 + sp * .012 * T.spray); }
      if (!big) for (let i = Math.floor(dt * sp * 2.2 * T.spray + Math.random()); i > 0; i--) { const u = (Math.random() - .5) * o.Q.s.T.n * .62, x = o.x + sn * (o.hz + 1.0) + cs * u, z = o.z + cs * (o.hz + 1.0) - sn * u; this.fx.sheet(x, SEA + .15, z, -sn * o.v * .42 + cs * u * .5, 1.2 + sp * .12 * T.spray, -cs * o.v * .42 - sn * u * .5, .6 + sp * .018 * T.spray); }
    }
  }
  edge(o) { const m = 260, x = Math.max(WORLD.x0 - m, Math.min(WORLD.x1 + m, o.x)), z = Math.max(-WORLD.y1 - m, Math.min(-WORLD.y0 + m, o.z)); if (x !== o.x || z !== o.z) { o.x = x; o.z = z; this.limit = true; } }
  // ---------------------------------------------------------------- flying: the stick tilts and turns, Up and Down climb and sink. It holds its height by itself.
  // The machine is two solids: the cabin with its tail, up to 2.8 m, and the rotor above it. Each meets only what really stands at its own height.
  touch(o, y) {
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), L = this.world.air(o.x, o.z, 6.5, y + .15, y + 3.4, o), q = {}, R = []; if (!L.length) return R;
    for (const [f, r, a, b] of HULL) { const x = o.x - s * f, z = o.z - c * f; for (const k of L) { if (r > 2 && o.jam > 1 && (k.gear || k.kind === 'pole')) continue; const top = this.world.tip(k); if (top <= y + a || (k.lo ?? -1e9) >= y + b) continue; const g = this.world.gap(k, x, z, r, q); if (g < 0) R.push({ g, nx: q.nx, nz: q.nz, s: k, top, hull: r < 2 }); } }
    return R.sort((m, n) => m.g - n.g);
  }
  // moves out of whatever it overlaps by at most `most` metres and loses only the speed that points into it, so it slides along walls
  clear(o, y, most) {
    let left = most; for (let i = 0; i < 6; i++) {
      const T = this.touch(o, y); if (!T.length) return true;
      for (const q of T) { if (q.s.kind === 'person') { q.s.shove?.(o, 4, q); continue; } const v = o.vx * q.nx + o.vz * q.nz; if (v < 0) { if (v < -5) { this.bang = Math.min(1, -v / 18); o.hp = Math.max(0, o.hp + v * .9); } o.vx -= v * q.nx; o.vz -= v * q.nz; } }
      const q = T.find((k) => k.s.kind !== 'person'); if (!q) return true; const p = Math.min(left, .002 - q.g); o.x += q.nx * p; o.z += q.nz * p; left -= p; if (left <= 1e-4) return false;
    } return false;
  }
  hover(dt) {
    const o = this.me, W = this.world, dead = o.hp <= 0, low = this.alt !== undefined && this.alt < .06, up = dead ? (o.ground || low ? 0 : -1) : keys.pedal - keys.brake, soft = (v) => { const a = Math.max(0, Math.abs(v) - .10) / .90; return Math.sign(v) * a * (.45 + .55 * a); }; o.rpm = dead ? Math.max(o.ground || low ? 0 : .84, o.rpm - dt * (o.ground || low ? .30 : .08)) : Math.min(1, o.rpm + dt * (.05 + .95 * o.rpm * (1.12 - o.rpm)));      // a dead engine: the air alone keeps the rotor turning until it is down
    const lift = o.rpm > .82; if (!lift && up > 0 && !dead) this.warm = true;      // the rotor starts slowly, then gathers speed
    if (!lift) o.vy = 0; o.hold = up ? (o.hold || 0) + dt : 0;
    // the longer Up or Down is held the faster it goes; near the ground it sinks gently
    const room = this.alt ?? 0, vy = !lift || !up ? 0 : up > 0 ? 7 + 11 * Math.min(1, o.hold / 3) : -Math.min(6 + 10 * Math.min(1, o.hold / 3), 2.2 + room * .55); o.vy = ease(o.vy, vy, 2.2, dt); if (o.vy > 0) o.vy = Math.min(o.vy, Math.max(0, (CEIL - o.y) * .5)); if (o.y > CEIL - 1 && up > 0) this.high = true;
    const air = !o.ground, sx = air ? soft(stick.x) : 0, sy = air ? -soft(stick.y) : 0, fast = Math.hypot(o.vx, o.vz); o.w = ease(o.w, -sx * (1.25 - .45 * Math.min(1, fast / 40)), 3, dt); if (air) o.yaw += o.w * dt; o.pt = ease(o.pt, -sy * .34, 1.8, dt); o.rl = ease(o.rl, o.w * (.10 + .32 * Math.min(1, fast / 25)), 2, dt);
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), side = o.vx * c - o.vz * s; let f = -(o.vx * s + o.vz * c); const want = sy > 0 ? sy * 46 : sy * 18; f += (want - f) * (1 - Math.exp(-dt * (sy ? .7 : 1.0))); const sd = side * Math.exp(-dt * 1.4); if (air) { o.vx = -s * f + c * sd; o.vz = -c * f - s * sd; } else { o.vx *= Math.exp(-dt * 6); o.vz *= Math.exp(-dt * 6); f *= .8; } o.v = f;
    const n = Math.max(1, Math.ceil(Math.hypot(o.vx, o.vz) * dt / .5)); if (air) for (let i = 0; i < n; i++) { o.x += o.vx * dt / n; o.z += o.vz * dt / n; this.clear(o, o.y, .5 + 7 * dt / n); }
    // what is under the skids: the ground, a roof, or the flat top of anything else that is big enough
    // Each of the five points of the skids asks for a floor: ground, roof, pier or the deck of a ship. Whoever comes down over a deck that moves is taken along by it, the more the lower
    let g = -1e9, hull = null; const F = SKIDS.map(([a, b]) => { const h = W.height(o.x - s * a + c * b, o.z - c * a - s * b, o.y); if (h > g) { g = h; hull = W.under; } return h; }); let flat = F[4] > g - .5 && F.filter((h) => h > g - .5).length > 3 && !hull?.tight; if (!hull && W.base(o.x, o.z) > -2.1 && g < W.base(o.x, o.z) + .8) flat = true; if (g < -2.35) { g = -2.2; flat = false; hull = null; }
    if (hull && air && hull.vel) { const k = Math.max(0, Math.min(1, 1.25 - (o.y - g) / 12)), [vx, vz, w] = hull.vel, dx = o.x - hull.x, dz = o.z - hull.z; if (k) { o.x += (vx + w * dz) * k * dt; o.z += (vz - w * dx) * k * dt; o.yaw += w * k * dt; o.cy += w * k * dt; } }
    if (o.rest) { if (up > 0 && lift || W.gap(o.rest, o.x, o.z, 1.15, {}) > -1.1) o.rest = null; else if (W.tip(o.rest) > g + .05) { g = W.tip(o.rest); flat = false; } } if (o.vy > 0 && W.lid(o.x, o.z, o.y + 1, o.y + 3.6)) o.vy = 0; let y = o.y + o.vy * dt;
    if (o.vy < 0 && y > g) { const T = this.touch(o, y); for (const q of T) if (q.hull && q.s.kind === 'wall' && q.top <= o.y + .5 && (q.s.gear ? o.jam > 5 : q.g < -1.2 && W.gap(q.s, o.x, o.z, 1.15, {}) < -1.15) && q.top > g) { g = q.top; flat = false; o.rest = q.s; } const q = y > g && T.find((k) => k.s.kind !== 'person' && k.top < o.y + 3.6 + .4); if (q && q.g < -.3) { y = o.y; o.vy = 0; const p = Math.min(5 * dt, .05 - q.g), k = q.s; let a = q.nx, b = q.nz; if (k.gear) { a = o.x - (k.x ?? (k.x0 + k.x1) / 2); b = o.z - (k.z ?? (k.z0 + k.z1) / 2); const l = Math.hypot(a, b); if (l < .3) { a = c; b = -s; } else { a /= l; b /= l; } } o.x += a * p; o.z += b * p; o.jam = (o.jam || 0) + dt; } } if (o.vy > .5 || Math.hypot(o.vx, o.vz) > 3) o.jam = 0;      // coming down onto an edge: it slips off sideways first. Caught between two small things (a tank and a pump house) for a second, the rotor gives way so it can always land
    o.y = y; if (o.y <= g) { if (!o.ground && o.vy < -.2) o.m3.land(-o.vy); if (o.vy < -4.5) this.bang = .5; o.y = g; o.vy = Math.max(0, o.vy); if (g >= -2.1 && flat) { if (fast > 6) o.vx *= .9, o.vz *= .9; o.ground = up <= 0 || !lift; } } else if (o.y > g + .05) o.ground = false; if (up > 0 && lift) o.ground = false; o.on = o.ground ? hull : null; this.edge(o); this.alt = o.y - g;
    // it stands on something, but not on a place where it could stay: a stack of containers, the edge of a deck, the roof of a wheelhouse
    if (o.ground || up > 0 || !lift || g < -2.1 && this.alt < .05) { o.noroom = 0; o.min = 1e9; } else if (o.y < (o.min ?? 1e9) - .4) { o.min = o.y; o.noroom = 0; } else if (up < 0 && o.hold > .4 || !flat && g > -2.1 && this.alt < .6) o.noroom = (o.noroom || 0) + dt;      // Down is held and it does not get any lower
    if (o.noroom > .8 && up <= 0 && !o.told) { o.told = 1; this.tight = true; } if (this.alt > 3) o.told = 0;
    if (this.alt < 9 && o.rpm > .5 && Math.random() < dt * 22 * (1 - this.alt / 9)) { const a = Math.random() * 6.28, r = 3 + Math.random() * 3; if (g < -2.1) this.fx?.spray(o.x + Math.sin(a) * r, -2.3, o.z + Math.cos(a) * r, 2, 2.4, 1); else this.fx?.add({ x: o.x + Math.sin(a) * r, y: g + .2, z: o.z + Math.cos(a) * r, vx: Math.sin(a) * 6, vy: .8, vz: Math.cos(a) * 6, life: 1.1, s0: .5, s1: 2.2, c: [.45, .42, .36], a: .16 }); }
  }
  // what the eye sees of the flying: nose down to gather speed, nose up to lose it, a lean into the turn, small movements in the hover, wheels in and out
  sway(o, dt, alt, air, up) {
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), f = -(o.vx * s + o.vz * c), a = dt ? (f - (o.f0 ?? f)) / dt : 0; o.f0 = f; o.t = (o.t || 0) + dt; o.ac = ease(o.ac || 0, Math.max(-14, Math.min(14, a)), 2.2, dt); const h = air ? 1 - .75 * Math.min(1, Math.abs(f) / 25) : 0, t = o.t, k = air ? 1 : 0;
    o.vp = ease(o.vp, o.pt * .55 - o.ac * .011 * k + h * (.014 * Math.sin(t * 1.13) + .009 * Math.sin(t * 2.3 + 1)) + (up > 0 && air ? .025 : 0), 3, dt); o.vr = ease(o.vr, o.rl + h * (.016 * Math.sin(t * .93 + 2) + .008 * Math.sin(t * 1.9)), 3, dt); o.tq = ease(o.tq, o.rpm * (.30 + (air ? .22 : 0) + .24 * Math.max(0, up) - .12 * Math.max(0, -up) + .12 * Math.min(1, Math.abs(f) / 46)), 2, dt);
    o.fold = !air || alt < 5 || alt < 15 && up < 0 ? 0 : alt > 7 ? 1 : o.fold || 0; o.gear += Math.max(-dt / 1.7, Math.min(dt / 1.5, 1 - o.fold - o.gear));
  }
  pose(o, dt = 0, d = 0) {
    if (o.k === 'heli') { if (o.burnt) { o.rpm = 0; o.gear = 1; o.mesh.position.set(o.x, o.y + (o.hop || 0) - .16, o.z); o.mesh.rotation.set(o.tip * .5 || 0, o.yaw, o.tip || 0, 'YXZ'); const m = o.m3; m.disc.visible = m.fanD.visible = false; for (const n of ['glass', 'blades', 'fan', 'screen']) if (m.p[n]) m.p[n].visible = false; o.mesh.updateMatrixWorld(true); return; } if (o !== this.me && o.rpm > 0) { o.rpm = Math.max(0, o.rpm - dt * .16); const g = this.world.height(o.x, o.z, o.y); if (o.y > g + .02) o.y = Math.max(g, o.y - dt * 4); o.pt = ease(o.pt, 0, 2, dt); o.rl = ease(o.rl, 0, 2, dt); } const me = o === this.me, air = me && !o.ground; this.sway(o, dt, air ? this.alt : 0, air, me ? keys.pedal - keys.brake : 0); o.m3.pose(o, dt, d, me && this.inside); o.mesh.updateMatrixWorld(true); return; }
    this.fleet.ride(o, dt);
  }
  update(dt, cam, harbour) {
    this.dt = dt; if (!this.me) this.inside = false;
    const o = this.me; if (o) { if (o.k === 'boat') this.sail(dt); else this.hover(dt); } for (const q of this.list) { if (q.k === 'boat') { if (q === o) this.pose(q, dt); continue; } const d = Math.hypot(q.x - cam.position.x, q.z - cam.position.z); q.mesh.visible = d < 900; if (d < 900) this.pose(q, dt, d); } harbour.mine = o && o.k === 'boat' ? { x: o.x + Math.sin(o.yaw) * o.hz * .55, z: o.z + Math.cos(o.yaw) * o.hz * .55, yaw: o.yaw, v: Math.abs(o.v), w: o.T.wake } : null;
    if (o && o.k === 'heli') this.crew(o, dt); if (o && o.k === 'boat') { const h = this.hero, w = this.wheel, K = o.Q.s, e = K.helm, r = K.wheel, dy = r[1] - e.y - .02, dz = e.z - r[2] - .10; M2.makeTranslation(e.x, e.y, e.z).premultiply(o.hull.m); M2.decompose(V, Q, S_); h.place(V, Q.multiply(HALF)); const t = o.st * .6, H = (s) => [s * .17 * Math.cos(t), dy + s * .17 * Math.sin(t), dz]; h.solve(sitTargets(h, { seat: e.seat, knee: .50, lean: .06, hands: { L: H(1), R: H(-1) }, curl: 1.1, look: 0 })); h.apply(dt); M2.compose(V.set(r[0], r[1], r[2]), Q.setFromEuler(E.set(-.45, 0, 0)), ONE).premultiply(o.hull.m); w.visible = true; M2.decompose(w.position, w.quaternion, w.scale); w.children[0].rotation.z = o.st * 1.5; w.children[1].rotation.z = o.st * .6; }
  }
  // seen from the seat: the player's own arms and legs, without the head the eye sits in
  beheaded(on) { const h = this.hero, k = on ? .001 : 1; if (h.b.head.scale.x !== k) { h.b.head.scale.setScalar(k); h.hair.visible = !on && !h.bald; } h.mesh.visible = true; }
  // the player in the right-hand seat, a hand on the stick and one on the lever; the screens
  crew(o, dt) {
    const h = this.hero; M2.makeTranslation(PILOT[0], PILOT[1], PILOT[2]).premultiply(o.m3.up.matrixWorld); M2.decompose(V, Q, S_); h.place(V, Q.multiply(HALF)); const up = keys.pedal - keys.brake; o.lv = ease(o.lv || 0, up, 4, dt); h.solve(sitTargets(h, { seat: .32, knee: .52, lean: .0, hands: { L: [.27, .34 + .03 * o.lv, .20], R: [0 - o.rl * .10, .56, .30 - o.pt * .10] }, curl: 1.15, look: Math.max(-.5, Math.min(.5, o.w * .35)) })); h.apply(dt);
    if ((this.scrT = (this.scrT || 0) - dt) < 0) { this.scrT = this.inside ? .1 : .6; this.helis.draw(o, this.alt || 0, this.mapCv ||= document.getElementById('map')); } o.m3.p.screen.children[0].material = o.rpm > .12 ? this.helis.scr : this.helis.off;
  }
  // after dark: lamps on every machine, and the searchlight of the one that is flying. The police lamp comes first
  lights(glow, time, night, look, cam) {
    const o = this.me, b = this.police, on = !!(b && b.mesh.visible && !b.go), mine = o && o.k === 'heli' && !o.ground && o.y > 4; shared.uHp.value.w = 0; if (o && o.k === 'heli' || o?.m3) o.m3.aim(look.x * .8, Math.max(-1.2, -.52 + look.y), mine && night > .25 && !(on && b.near < 200) ? 1 : 0, this.dt); if (night < .02) return;
    for (const q of this.list) if (q.k === 'heli' && q.mesh.visible && q.rpm > .05) q.m3.lights(glow, q, time); if (on || b?.mesh.visible) { b.m3.lights(glow, b, time); } if (on && b.near < 260) b.m3.shine(night); else if (o?.m3?.lamp > .02) o.m3.shine(night);
  }
  // the police machine is flown by law.js; here it only gets its looks. s: the place it lights up
  bird(h, dt, s, cam) { h.rpm = 1; h.gear = 0; h.v = Math.hypot(h.vx, h.vz); const a = Math.hypot(s[0] - h.x, s[1] - h.z); h.vp = -(h.vx * -Math.sin(h.yaw) + h.vz * -Math.cos(h.yaw)) * .008; h.vr = ease(h.vr, 0, 2, dt); h.m3.aim(0, -Math.atan2(h.y, Math.max(a, 1)) - h.vp, h.go ? 0 : 1, dt); h.m3.pose(h, dt, Math.hypot(h.x - cam.position.x, h.y - cam.position.y, h.z - cam.position.z), false); h.mesh.updateMatrixWorld(true); }
  // the loudest helicopter for the ear at cam: how fast it turns, how loud, how hard it works, heard from inside
  hear(cam) { let b = { k: 0, g: 0, q: 0, in: 0 }; for (const o of this.police?.mesh.visible ? [...this.list, this.police] : this.list) { if (o.k !== 'heli' || !(o.rpm > .01)) continue; const d = Math.hypot(o.x - cam.position.x, o.y - cam.position.y, o.z - cam.position.z), g = o === this.me ? 1 : Math.max(0, 1 - d / 260) ** 2 * 1.1; if (g > b.g) b = { k: o.rpm, g: Math.min(1, g), q: o.tq || .5, in: o === this.me && this.inside ? 1 : 0 }; } return b; }
  camera(cam, inside, look, dt, fov) {
    const o = this.me, boat = o.k === 'boat'; if (boat) { this.hero.ghost(inside); this.hero.mesh.visible = !inside; this.wheel.children[1].visible = inside; } else { this.inside = inside; this.beheaded(inside); }
    if (inside) { if (boat) { const e = o.Q.s.helm; V.set(e.x, e.y + e.seat + .86, e.z - .04).applyMatrix4(o.hull.m); } else V.set(PILOT[0], 1.60, PILOT[2] - .06).applyMatrix4(o.m3.up.matrixWorld); cam.position.copy(V); if (boat) cam.rotation.set(-.10 + look.y + o.pt * .7, o.yaw + look.x + o.w * .12, o.rl * .7, 'YXZ'); else { Q.setFromEuler(E.set(o.vp, o.yaw, o.vr, 'YXZ')); cam.quaternion.setFromEuler(E.set(-.20 + look.y, look.x + o.w * .08, 0, 'YXZ')).premultiply(Q); } cam.fov = fov + (boat ? 8 : 14); return; }
    o.cy += wrap(o.yaw - o.cy) * (1 - Math.exp(-dt * 2.4)); const sp = Math.min(1, Math.abs(o.v) / 40), K = boat && o.T.cam, y = boat ? o.wy + K[2] : o.y + 2.4, D = boat ? K[0] + sp * 4 : 12.5 + sp * 3, a = o.cy + look.x; let el = Math.max(-.12, (boat ? K[1] : .16) - look.y);
    // a wall close behind, as on the deck of a ship: the camera looks over it from higher up
    let up = 0; if (!boat && reach(this.world, o.x, y, o.z, a, el, D, o, .3) < 7.5) for (const e of [.35, .6, .85, 1.1]) { up = e - Math.min(e, el); if (reach(this.world, o.x, y, o.z, a, e, D, o, .3) > 9) break; } o.over = ease(o.over || 0, up, 3, dt); el += o.over; chase(cam, this.world, o.x, y, o.z, a, el, D, o, .3); cam.fov = fov + 4 + sp * 8;
  }
}
const S_ = new THREE.Vector3();
