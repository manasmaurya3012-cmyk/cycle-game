// A wrecked vehicle: first it stops and smokes, then its engine burns, after 8 to 10 seconds it blows up, and a burnt wreck stays for a while.
// The same for everything with an engine: cars, lorries, buses, motorbikes, scooters, boats, helicopters. A vehicle is wrecked when its hp is down to DEAD.
import * as THREE from 'three';
import { quality } from './quality.js';
import { shared } from './materials.js';
const R = Math.random, D = (a, b) => Math.hypot(a, b), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export const DEAD = { car: 0, moto: 25, boat: 0, heli: 0 }, SMOKE = 5, BURN = [8, 10], STAY = [38, 60];      // seconds it only smokes, seconds it burns, seconds the wreck stays (out of sight, at most)
// how many may burn at once and how many particles there are, by graphics level
const LIMIT = { low: [1, .5], med: [2, .75], high: [3, 1] };
// what each sort is like. size: of the flames and the blast, r: how far the blast hurts
const kindOf = (v) => v.k === 'boat' ? 'boat' : v.k === 'heli' ? 'heli' : v.K ? 'moto' : 'car', sizeOf = (v, k) => k === 'moto' ? .62 : k === 'boat' ? (v.boat === 'yacht' ? 2.2 : 1.1) : k === 'heli' ? 1.35 : v.m > 6 ? 1.5 : 1;
export class Blaze {
  // g: what it needs from the game (see main.js): cars, motos, craft, puffs, bits, glow, blob, world, body(), eject(v), hurt(d, dx, dz, near), blast(x, y, z, r), panic(x, z, r), lost(v), say(), boom(k), crew(v)
  constructor(g) { this.g = g; this.list = []; this.away = []; this.shake = 0; this.level = 0; this.flash = 0; this.t = 0; }
  // where the engine is, in the world
  engine(f, o) {
    const v = f.v, s = Math.sin(v.yaw), c = Math.cos(v.yaw), at = (fw, y, d = 0) => { o.x = v.x - s * fw + c * d; o.z = v.z - c * fw - s * d; o.y = f.y + y; return o; };
    return f.k === 'car' ? at(v.hz * (v.m > 6 ? .93 : .70), v.m > 6 ? 1.0 : .86) : f.k === 'moto' ? at(0, v.down ? .30 : .55, v.down ? -.45 : 0) : f.k === 'boat' ? at(-v.hz * .75, v.boat === 'yacht' ? 6.2 : 1.2) : at(-.4, 2.45);
  }
  find(v) { return this.list.find((f) => f.v === v); }
  tick(dt, cam) {
    const g = this.g, me = g.body(), P = cam.position; this.t += dt; const [most, rich] = LIMIT[quality.tier.k] || LIMIT.med; this.rich = rich;
    const look = (v, k) => { if (v.hp > DEAD[k] || v.fire || v.wet || D(v.x - P.x, v.z - P.z) > 150) return; this.start(v, k); };
    for (const c of g.cars.hurt) look(c, 'car'); if (me?.type === 'car') look(me, 'car'); for (const m of g.motos.near) look(m, 'moto'); for (const o of g.craft.list) look(o, o.k);
    let n = 0; for (const f of this.list) if (f.st === 1) n++; let loud = 0, light = null, lw = .05;
    for (const f of this.list.slice()) {
      const v = f.v, d = f.d = D(v.x - P.x, v.z - P.z); f.t += dt; f.y = f.k === 'boat' ? v.wy ?? -2.3 : (v.y ?? 0) + (v.hop || 0);
      if (v.gone || v.wet || f.st < 2 && v.hp > DEAD[f.k]) { this.forget(f); continue; }      // cleared away, sunk, or repaired in time
      if (d > 190) { if (f.st) this.vanish(f); else this.forget(f); continue; }
      if (f.st === 0) { if (f.k === 'heli' && v === me && !v.ground && g.craft.alt > .4) f.t = Math.min(f.t, SMOKE - 1.5); /* it may still come down */ if (f.t > SMOKE && (n < most || v === me)) { n++; this.ignite(f); } }
      else if (f.st === 1) { f.lv = Math.min(1, .18 + f.t / f.T * 1.0); this.burn(f, dt); if (f.t > f.T) this.explode(f, cam); }
      else {
        f.lv = Math.max(0, 1 - f.t / 11) * .85; v.burnt = .2 + .24 * Math.max(0, 1 - f.t / 14); if (f.t < 30) this.burn(f, dt); if (f.hop) this.jump(f, dt); if (f.k === 'boat' && f.t > STAY[0] - 6) v.sink = (v.sink || 0) + dt * .30; if (f.k === 'boat' && v.sink > 2.2) { this.vanish(f); continue; }
        const e = cam.matrixWorld.elements; if (f.t > STAY[0] && (d > 60 || (v.x - P.x) * -e[8] + (v.z - P.z) * -e[10] < -4) || f.t > STAY[1]) { if (d < 60) for (let i = 0; i < 10 * rich; i++) g.puffs.smoke(v.x + (R() - .5) * v.hx * 2 || 0, f.y + .4, v.z + (R() - .5) * 2, .35, 1.8); this.vanish(f); continue; }
      }
      if (f.st) { const w = (f.lv + 7 * (f.blow || 0)) / (1 + d * .05); if (w > lw) { lw = w; light = f; } f.blow = Math.max(0, (f.blow || 0) - dt * 2.6); loud = Math.max(loud, f.lv * clamp(1 - d / 55) ** 1.5); }
    }
    this.level = loud; this.shake *= Math.exp(-dt * 3.4); if (this.shake < .004) this.shake = 0;
    // the light it throws on whatever is near: one fire at a time, the strongest
    const u = shared.uFire.value; if (light) { const o = this.engine(light, V); u.set(o.x, o.y + .9, o.z, (light.lv * 1.5 * (.78 + .16 * Math.sin(this.t * 23) + .12 * Math.sin(this.t * 37 + 1)) + 9 * light.blow) * (.35 + .65 * shared.uNight.value)); } else u.w = 0;
    this.back(P);
  }
  start(v, k) { const f = v.fire = { v, k, st: 0, t: 0, T: 0, lv: 0, y: v.y ?? 0, S: sizeOf(v, k), sm: 0, fl: 0 }; if (v.state === 1) this.g.cars.wreckOf(v); this.list.push(f); if (v === this.g.body()) { if (k === 'moto') v.off = true; if (k !== 'car') this.g.say(k === 'heli' ? 'Engine failure! It is coming down' : 'The engine is dead', 3000, 'bad'); } }
  forget(f) { f.v.fire = null; this.list.splice(this.list.indexOf(f), 1); }
  ignite(f) {
    const g = this.g, v = f.v; f.st = 1; f.t = 0; f.T = BURN[0] + R() * (BURN[1] - BURN[0]); f.lv = .18; g.whoosh(clamp(1 - f.d / 60)); if (f.k === 'car') { v.siren = false; if (v !== g.body() && !v.state && !g.cars.dumped.includes(v)) g.cars.dumped.push(v); v.wreck ||= v === g.body() ? 0 : 1; if (v.crew) { v.crew = 0; g.crew(v); } }
    if (v === g.body()) g.say('Fire! Get out and run!', 4200, 'bad'); else if (f.d < 14) g.say('It is on fire! Get away', 2600, 'bad'); g.panic(v.x, v.z, 22);
  }
  // flames that lick up from the engine, and black smoke above them
  burn(f, dt) {
    const g = this.g, v = f.v, o = this.engine(f, V), x0 = o.x, y0 = o.y, z0 = o.z, q = this.rich * (f.d > 60 ? .5 : 1), L = f.lv, k = f.S, s = Math.sin(v.yaw), c = Math.cos(v.yaw), wide = f.k === 'moto' ? .16 : f.k === 'car' ? v.hx * (v.m > 6 ? .55 : .75) : .5, long = f.k === 'moto' ? .35 : f.k === 'car' ? .25 + 1.3 * L * L : .7; void dt;
    const vx = f.st === 1 ? -s * (v.v || 0) : 0, vz = f.st === 1 ? -c * (v.v || 0) : 0; if (L > .03) f.fl += dt * (9 + 21 * L) * q; while (f.fl > 1) {
      f.fl--; const w = (R() * 2 - 1) * wide * (.35 + .65 * L), b = -R() * long * 1.4 + (R() - .5) * .3, h = (.55 + 1.15 * L) * k * (.7 + R() * .6), up = v.m > 6 && f.k === 'car' && R() < .55 * L ? v.look.D.H - 1.15 : 0, B = up ? -.4 - R() * 2.2 * L : v.m > 6 && f.k === 'car' ? .48 + R() * .15 : b;      // a bus burns before its face and through its roof
      g.puffs.add({ x: x0 - s * B + c * w, y: y0 + up + h * .30 - .08 * k, z: z0 - c * B - s * w, vx: vx * .8 + (R() - .5) * .3, vy: (.7 + 1.1 * L) * k, vz: vz * .8 + (R() - .5) * .3, life: .38 + R() * .34, s0: h * 1.05, s1: h * .75, c: [1, 1, 1], a: 1, kind: 4 }); }
    if (R() < dt * 7 * L * q) g.puffs.add({ x: x0 + (R() - .5) * wide, y: y0 + .3, z: z0 + (R() - .5) * wide, vx: (R() - .5) * 1.6, vy: 1.8 + R() * 2.4, vz: (R() - .5) * 1.6, life: .7 + R() * .8, s0: .05, s1: .02, c: [3, 1.3, .3], a: 1, glow: 1 });
    const sm = f.st === 1 ? .45 + .55 * L : Math.max(.12, 1 - f.t / 28); f.sm += dt * (5 + 8 * sm) * q; while (f.sm > 1) { f.sm--; const C = f.st === 1 ? .055 - .03 * L : .05 + .10 * Math.min(1, f.t / 25); g.puffs.add({ x: x0 + (R() - .5) * wide + vx * .02, y: y0 + (.5 + .9 * L) * k, z: z0 + (R() - .5) * wide, vx: .5 + (R() - .5) * .5, vy: 1.3 + R() * .9 + .8 * L, vz: .25 + (R() - .5) * .5, life: 2.2 + R() * 1.8, s0: .7 * k * (.6 + .6 * L), s1: (2.7 + R() * 1.4) * k * (.55 + .6 * sm), c: [C, C * .97, C * .95], a: .62 + .33 * sm }); }
  }
  explode(f, cam) {
    const g = this.g, v = f.v, inside = g.inside(v); f.st = 2; f.t = 0; f.blow = 1; f.lv = .9; v.hp = 0; v.burnt = .44; const q = this.rich, k = f.S, x = v.x, z = v.z, y = f.y + (f.k === 'heli' ? 1.4 : .75) * Math.min(1.2, k), r = 4.5 + 4.5 * k, B = g.bits, s = Math.sin(v.yaw), c = Math.cos(v.yaw);
    // fireball: rolls outwards and up, and turns from yellow into black smoke
    for (let i = 0; i < 30 * q; i++) { const a = R() * 6.283, e = R(), o = (.3 + .9 * R()) * k, u = i < 9 * q ? 0 : 1; g.puffs.add({ x: x + Math.sin(a) * o * .8, y: y + e * .8 * k, z: z + Math.cos(a) * o * .8, vx: Math.sin(a) * (2 + 4.5 * R()) * k, vy: (u ? 2.5 + 4.5 * e : .6) * Math.sqrt(k), vz: Math.cos(a) * (2 + 4.5 * R()) * k, life: .75 + R() * .75 + u * .25, s0: 1.2 * k, s1: (3.0 + 1.6 * R()) * k, c: [3, 2, .7], a: 1, kind: 6, drag: 2.4, low: f.y }); }
    for (let i = 0; i < 12 * q; i++) { const a = R() * 6.283; g.puffs.add({ x: x + Math.sin(a) * k, y: y + .8 + R() * k, z: z + Math.cos(a) * k, vx: Math.sin(a) * 1.6 + .5, vy: 2.2 + R() * 2.6, vz: Math.cos(a) * 1.6, life: 2.6 + R() * 2, s0: 1.4 * k, s1: (4.4 + R() * 1.8) * k, c: [.045, .042, .04], a: .8, drag: .9, low: f.y }); }
    for (let i = 0; i < 44 * q; i++) { const a = R() * 6.283, w = 4 + R() * 11; g.puffs.add({ x, y, z, vx: Math.sin(a) * w, vy: 3 + R() * 9, vz: Math.cos(a) * w, life: .6 + R() * 1.0, s0: .10, s1: .04, c: [3.4, 1.6, .4], a: 1, g: 9.8, glow: 1 }); }
    // parts that fly off
    const throw_ = (n, i, w = 1, h = 1) => { const a = R() * 6.283, p = (2.5 + R() * 5.5) * w; B.add(n, x + Math.sin(a) * .8 * k, y + .3, z + Math.cos(a) * .8 * k, Math.sin(a) * p, (4.5 + R() * 5) * h, Math.cos(a) * p, R() * 6.28, [1, 1, 1], i); };
    if (f.k === 'car') { throw_('panel', v.m > 6 ? 1.5 : 1.1, .7, 1.25); throw_('panel', v.m > 6 ? 1.4 : .8); if (v.m > 6) throw_('panel', 1.3); throw_('tyre', v.s.wr / .34); v.lostW = 1 << (R() * 4 | 0); if (q > .6) throw_('panel', .7); } else if (f.k === 'moto') { throw_('panel', .42); throw_('tyre', .8, .7, .7); } else if (f.k === 'heli') { for (let i = 0; i < 4; i++) throw_('blade', 1, 1.5, 1.2); throw_('panel', 1.2); throw_('tyre', .6); } else { throw_('panel', .9); throw_('panel', .7); }
    for (let i = 0; i < (f.k === 'moto' ? 8 : 16) * q; i++) throw_('scrap', .6 + R() * 1.1, 1.4); B.glass(x, y + .4, z, 0, 0, f.k === 'moto' ? 4 : 14); if (f.k === 'boat') g.puffs.spray(x, -2.2, z, 26 * q, 5.5, 3);
    f.hop = f.k === 'boat' ? null : { v: (v.m > 6 ? 2.6 : f.k === 'heli' ? 2.2 : 4.4), w: (R() < .5 ? -1 : 1) * (v.m > 6 ? .25 : .55) }; if (f.k === 'car') { v.sv = null; g.cars.slides.delete(v); v.brakeOn = v.siren = false; } if (f.k === 'moto') { v.down = 1; v.off = true; v.lost = 2; v.sv = null; v.slide = 0; } if (v.char) v.char(true);
    // whoever is inside is thrown out; near by it hurts less with every metre
    const d = f.d, me = g.body(), L = inside ? 0 : D(me.x - x, me.z - z), dy = Math.abs((me.y || 0) - f.y); this.shake = Math.max(this.shake, clamp(1.15 - Math.max(0, d - 6) / 60)); g.boom(clamp(1.05 - d / 170), k); if (inside) { g.eject(v); g.hurt(72, 0, 0, true); } else if (L < r && dy < 4) g.hurt((6 + 58 * (1 - L / r)) * Math.min(1.1, .55 + k * .45), (me.x - x) / (L || 1), (me.z - z) / (L || 1), L < r * .6);
    this.push(f, x, z, r); g.panic(x, z, 45); g.blast(x, f.y, z, r); g.lost(v); void cam; void s; void c;
  }
  // the pressure moves and dents what stands near. Only the two nearest get dents of their own, that is slow work
  push(f, x, z, r) {
    const g = this.g, C = g.cars, L = []; for (const o of C.hood || C.list) { if (o === f.v || o.burnt || Math.abs(o.x - x) > 14 || Math.abs(o.z - z) > 14 || Math.abs((o.y || 0) - f.y) > 3) continue; const e = D(o.x - x, o.z - z) - Math.min(o.hz, 2.2) * .7; if (e < r * .8) L.push([e, o]); } L.sort((a, b) => a[0] - b[0]);
    L.forEach(([e, o], i) => { const k = clamp(1 - Math.max(0, e - 1) / (r * .8)), l = D(o.x - x, o.z - z) || 1, nx = (o.x - x) / l, nz = (o.z - z) / l; if (i < 2) C.smash(o, o.x - nx * Math.min(o.hz, 1.1), o.z - nz * Math.min(o.hz, 1.1), nx, nz, 3 + 9 * k); C.push(o, nx, nz, 3.4 * k * Math.sqrt(f.S) / Math.max(1, o.m * .5), x, z); });
    for (const m of g.motos.near) { if (m === f.v || m.on || m.burnt) continue; const e = D(m.x - x, m.z - z); if (e < r * .75) { const k = 1 - e / (r * .75); m.hp = Math.max(0, m.hp - 55 * k); m.sv = { x: (m.x - x) / (e || 1) * 5 * k, z: (m.z - z) / (e || 1) * 5 * k }; m.slide = 1; m.down = m.down || .01; m.dirty = true; } }
  }
  // it leaps up, comes down crooked and lies still
  jump(f, dt) { const v = f.v, h = f.hop; h.v -= 11 * dt; v.hop = Math.max(0, (v.hop || 0) + h.v * dt); if (f.k !== 'moto') v.tip = (v.tip || 0) + h.w * dt * (v.hop > 0 ? 1 : 0); if (v.hop <= 0 && h.v < 0) { if (h.v < -2.4) { this.g.thud(clamp(1 - f.d / 50) * .8); h.v *= -.22; h.w *= -.6; } else { f.hop = null; v.hop = 0; } } if (f.k !== 'moto' && v.hop < .25 && v.tip) { const to = Math.sign(v.tip) * (f.k === 'heli' ? .10 : v.lostW ? .055 : .02); v.tip += (to - v.tip) * Math.min(1, dt * 14); } if (f.k === 'moto') v.dirty = true; }
  // the wreck is cleared away. Boats and helicopters stand at their place again when the player is not there to see it
  vanish(f) {
    const g = this.g, v = f.v; this.list.splice(this.list.indexOf(f), 1); g.lost(v); v.fire = null; if (f.k === 'car') { g.cars.dumped = g.cars.dumped.filter((c) => c !== v); g.cars.slides.delete(v); if (g.cars.list.includes(v)) g.cars.drop(v); return; }
    g.world.remove(v); if (f.k === 'moto') { const L = g.motos, i = L.list.indexOf(v); if (i >= 0) L.list.splice(i, 1); L.near = L.near.filter((m) => m !== v); v.in = false; v.gone = true; return; } const L = g.craft.list, i = L.indexOf(v); if (i >= 0) L.splice(i, 1); v.mesh.visible = false; this.away.push({ v, t: 0 });
  }
  back(P) { this.away = this.away.filter(({ v }) => { const h = v.home; if (D(h.x - P.x, h.z - P.z) < 130) return true; Object.assign(v, h, { v: 0, vx: 0, vz: 0, vy: 0, w: 0, hp: 100, burnt: 0, hop: 0, tip: 0, sink: 0, rpm: 0, ground: true, gear: 1, warned: 0, fold: 0 }); v.char(false); this.g.craft.list.push(v); this.g.world.add(v); return false; }); }
  // light round the flames, and the black patch under a wreck
  draw(glow, blob) {
    for (const f of this.list) {
      if (!f.st) continue; const v = f.v; if (f.lv > .03 || f.blow > 0) { const o = this.engine(f, V), l = f.lv * (.8 + .2 * Math.sin(this.t * 31)); glow.put(o.x, o.y + .5, o.z, 1.9 * l + 9 * f.blow, .75 * l + 5 * f.blow, .14 * l + 2 * f.blow, (1.5 + 1.5 * f.lv + 7 * f.blow) * f.S); }
      if (f.st === 2 && f.k !== 'boat' && !(f.y < -2)) { const y = (v.y ?? 0) + .022, a = Math.min(1, f.t * 3) * .92; for (const [k, b] of [[1.5, .6], [.9, .9]]) blob.put(M.compose(V.set(v.x, y, v.z), Q.setFromAxisAngle(UP, v.yaw), S.set(((v.K ? .5 : v.hx || 1) + 1.1) * k, 1, ((v.K ? .9 : v.hz || 1.6) + 1.0) * k)).elements, 0, a * b, 0, 0, 0); }
    }
  }
  // the picture trembles
  rock(cam) { const k = this.shake; if (!k) return; const t = this.t, a = Math.sin(t * 71) * .6 + Math.sin(t * 43 + 1) * .4, b = Math.sin(t * 59 + 2) * .6 + Math.sin(t * 37) * .4; cam.position.y += a * k * .16; cam.position.x += b * k * .12; cam.rotateZ(b * k * .035); cam.rotateX(a * k * .022); }
}
