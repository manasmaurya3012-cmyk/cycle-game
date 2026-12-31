// Everything in the street that can give way. One system for the whole map: light things fly and tumble, middling ones shake, lean, bend over or break off, heavy ones stand.
// World.solve asks give() before it pushes a mover out of what it touches. A thing is found by its collider: it is either an instance (pools.js) or a few triangles inside a
// larger mesh, which are then cut out and move as a mesh of their own. Only what was struck is worked out, and it sleeps as soon as it lies still. It is put back once nobody is near.
import * as THREE from 'three';
import { CELL_OF } from './physics.js';
import { HINGE } from './wares.js';
const V = THREE.Vector3, M4 = THREE.Matrix4, QU = THREE.Quaternion, UP = new V(0, 1, 0), R = Math.random, hyp = Math.hypot, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
// kg; E: the blow in kJ that tears it off its foot (0: only stands there); s: what it sounds like; r: how much it jumps
const KIND = {
  can: { kg: 16, s: 'metal', litter: 9, bag: 1, round: 1 }, box: { kg: 24, s: 'plastic', litter: 7, bag: 2 }, cart: { kg: 95, s: 'wood', fruit: 14, burst: 5 }, stall: { kg: 130, s: 'wood', fruit: 26, burst: 4 },
  bench: { kg: 55, E: 7, s: 'wood', bits: [['splint', 6], ['bolt', 3], ['plank', 2]] }, hydrant: { kg: 70, E: 32, s: 'metal', water: 1, round: 1, bits: [['bolt', 5], ['chunk', 4], ['flake', 2]] }, lamp: { kg: 90, E: 34, s: 'metal', bits: [['bolt', 4], ['clear', 7], ['chunk', 3]] }, pole: { kg: 150, E: 52, s: 'metal', bits: [['bolt', 5], ['clear', 6], ['chunk', 4], ['flake', 3]] }, post: { kg: 220, E: 78, s: 'metal', bits: [['bolt', 5], ['lens', 6], ['chunk', 4], ['flake', 3]] },
  tree: { kg: 260, E: 105, s: 'tree', bits: [['splint', 14], ['bark', 10]] }, small: { kg: 12, s: 'plastic' }, table: { kg: 34, s: 'wood' }, sign: { kg: 40, E: 14, s: 'metal', bits: [['bolt', 3], ['flake', 2], ['chunk', 3]] }, rail: { kg: 60, E: 24, s: 'metal', bits: [['bolt', 4], ['flake', 3]] },
};
const MOST = 26, KEEP = 130, FAR = 220, SEA = -2.35, GR = 9.81;
const a = new V(), b = new V(), c = new V(), d = new V(), q1 = new QU(), m1 = new M4(), m2 = new M4();
export class Loose {
  // o: { world, stuff, scene, glow, LL, lamp: { tex, box, res }, renderer, bits, puffs, me, sound(k, g), scare(x, z, r), people(), crime(n, x, z), smash(c, ...), traffic() }
  constructor(o) { Object.assign(this, o); this.awake = []; this.out = []; this.wells = []; this.T = 0; this.n = 0; this.rung = 0; o.world.give = (h, m, at) => this.give(h, m, at); }
  // ---------------------------------------------------------- what stands behind a collider
  find(s) {
    if (!this.map) { this.map = new Map(); const add = (S, i) => { const k = Math.round(i.x * 20) + ',' + Math.round(i.y * 20); let L = this.map.get(k); if (!L) this.map.set(k, L = []); L.push([S, i]); }; for (const S of this.stuff.sets) if (/^(lamp|pole|post|arm|head|bench|can|canlid|hydrant|box|boxlid|cart|tree\d|stall\d)$/.test(S.name)) for (const i of S.items) add(S, i); const T = this.palms?.(); if (T) this.shore = T.sets.map((q) => { const S = { name: 'palm', lods: [{ pools: q.lods }], again: () => { T.px = undefined; } }; for (const i of q.L) add(S, i); return S; }); }
    let x, z, w = 0; if (s.r !== undefined) { x = s.x; z = s.z; w = s.r; } else if (s.E) { x = z = 0; for (const e of s.E) { x += e[0] / s.E.length; z += e[1] / s.E.length; } for (const e of s.E) w = Math.max(w, hyp(e[0] - x, e[1] - z)); } else if (s.x0 !== undefined) { x = (s.x0 + s.x1) / 2; z = (s.z0 + s.z1) / 2; w = hyp(s.x1 - s.x0, s.z1 - s.z0) / 2; } else return null;
    const X = Math.round(x * 20), Y = Math.round(-z * 20); let L = null; for (let i = -3; i < 4 && !L; i++) for (let j = -3; j < 4; j++) if (L = this.map.get((X + i) + ',' + (Y + j))) break;
    if (L) { const N = L[0][0].name, k = N.startsWith('tree') || N === 'palm' ? 'tree' : N.startsWith('stall') ? 'stall' : /post|arm|head/.test(N) ? 'post' : N; return this.make(s, k, x, z, L.map(([S, i]) => ({ S, i, m0: new M4().fromArray(i.m) }))); }
    if (s.kind === 'wall' || w > 2.4 || (s.hi ?? 9) < -2.7) return null; const P = this.cut(s, x, z, w); if (!P) return null; return this.make(s, P.k, x, z, P.L, P.box);
  }
  // the box round all parts, turned the way the thing stands
  make(s, k, x, z, L, box) {
    const K = KIND[k], t = { s, k, K, kg: K.kg, E: K.E || 0, L, x, z, home: [x, z], lean: 0, big: 0 }; if (!box) {
      const f = L[0].m0.elements, yaw = Math.atan2(-f[2], f[0]), B = box = new THREE.Box3(); q1.setFromAxisAngle(UP, -yaw); t.q0 = new QU().setFromAxisAngle(UP, yaw); m1.makeRotationFromQuaternion(q1);
      for (const p of L) { const pl = p.S.lods[0].pools; for (const g of pl) { const G = g.mesh.geometry; G.boundingBox || G.computeBoundingBox(); for (let i = 0; i < 8; i++) B.expandByPoint(a.set(i & 1 ? G.boundingBox.max.x : G.boundingBox.min.x, i & 2 ? G.boundingBox.max.y : G.boundingBox.min.y, i & 4 ? G.boundingBox.max.z : G.boundingBox.min.z).applyMatrix4(p.m0).applyMatrix4(m1)); } }
    } else t.q0 = new QU();
    t.h = box.getSize(new V()).multiplyScalar(.5); t.c0 = box.getCenter(new V()).applyQuaternion(t.q0); t.y0 = t.c0.y - t.h.y;
    if (k === 'tree') { const w = t.h.y * 2; if (w > 9 || (s.r || 0) > (L[0].S.name === 'palm' ? .27 : .19)) return null; t.kg = 60 + w * 24; t.E = 25 + w * 9; }      // a tall old tree stands
    // lying down, a crown gives way and an arm leaves room under it
    t.b = t.h.clone(); if (k === 'tree') { t.b.x *= .28; t.b.z *= .28; } else if (/lamp|pole|post|sign/.test(k)) { t.b.x = Math.min(t.b.x, .22); t.b.z = Math.min(t.b.z, .22); }
    if (t.b.x < t.h.x * .9) t.c0.set(x, t.c0.y, z); t.p = t.c0.clone(); t.q = t.q0.clone(); t.v = new V(); t.w = new V(); t.rad = Math.min(.55, Math.max(.16, Math.min(t.h.x, t.h.z))); return t;
  }
  // cuts the triangles inside a collider's outline out of whatever mesh holds them
  cut(s, x, z, w) {
    const base = this.world.height(x, z, s.lo !== undefined ? Math.max(s.lo + 1.1, -2) : 1), grow = w + .14, top = base + 12, out = [], all = new THREE.Box3(), tall = (s.top ?? s.hi ?? base + 3) - base; if (base < SEA) return null; let bad = false, n = 0;
    this.scene.traverse((o) => {
      if (bad || !o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o.userData.cut || !o.geometry.index || o.geometry.attributes.instanceMatrix || o.parent?.userData.moves) return; const g = o.geometry, P = g.attributes.position; if (!P || P.isInterleavedBufferAttribute && !P.data) return; g.boundingBox || g.computeBoundingBox();
      const B = b0.copy(g.boundingBox).applyMatrix4(o.matrixWorld); if (B.min.x > x + w || B.max.x < x - w || B.min.z > z + w || B.max.z < z - w || B.min.y > top || B.max.y < base + .15) return; if (o.material.transparent || Array.isArray(o.material)) return;
      const e = o.matrixWorld.elements, I = g.index, A = I.array, hit = []; m1.copy(o.matrixWorld).invert(); const inside = (v) => { const px = P.getX(v), py = P.getY(v), pz = P.getZ(v), X = e[0] * px + e[4] * py + e[8] * pz + e[12] - x; if (X > 2.2 || X < -2.2) return 0; const Z = e[2] * px + e[6] * py + e[10] * pz + e[14] - z; if (Z > 2.2 || Z < -2.2) return 0; const Y = e[1] * px + e[5] * py + e[9] * pz + e[13] - base; if (Y < -.4 || Y > 12) return 0; const r = X * X + Z * Z; return r < grow * grow ? Y > -.12 ? 2 : 1 : Y > 1.7 && r < 2.0 ? 1.5 : 0; };
      const end = Math.min(I.count, g.drawRange.start + g.drawRange.count); for (let i = g.drawRange.start; i + 2 < end; i += 3) { const u = inside(A[i]); if (!u) continue; const p = inside(A[i + 1]), q = p && inside(A[i + 2]); if (!p || !q || A[i] === A[i + 1] && A[i] === A[i + 2]) continue; hit.push(i, u + p + q); }
      let low = 0; for (let i = 1; i < hit.length; i += 2) if (hit[i] > 5.9) low++; if (!low) return; const T = []; for (let i = 0; i < hit.length; i += 2) T.push(hit[i]); n += T.length; if (T.length > 6000) { bad = true; return; } out.push({ o, T });
    });
    if (bad || !out.length) return null; const L = [];
    for (const { o, T } of out) { const g = o.geometry, P = g.attributes, ids = new Map(), idx = []; for (const i of T) for (let k = 0; k < 3; k++) { const v = g.index.array[i + k]; let j = ids.get(v); if (j === undefined) ids.set(v, j = ids.size); idx.push(j); if (k >= 0) all.expandByPoint(a.fromBufferAttribute(P.position, v).applyMatrix4(o.matrixWorld)); } L.push({ o, T, ids, idx }); }
    const S = all.getSize(new V()); if (S.y < Math.min(.35, tall * .4) || all.min.y > base + .5 || S.y < tall * .45 && tall < 6) return null; const k = S.y > 1.7 ? 'sign' : s.kind !== 'pole' || Math.max(S.x, S.z) > 1.5 ? S.x * S.y * S.z > 1.6 ? 'rail' : 'table' : Math.max(S.x, S.z) > .75 ? 'table' : 'small';
    return { k, box: all, L: L.map(({ o, T, ids, idx }) => ({ o, T, ids, idx, m0: o.matrixWorld.clone() })) };
  }
  // from here on it is no longer a part of the town
  loosen(t) {
    if (t.free) return; t.free = true; if (!t.known) { t.known = true; this.out.push(t); } this.unput(t.s, t); Object.assign(t.body ||= { r: t.rad, kind: 'pole', loose_: t, th: t }, { x: t.p.x, z: t.p.z, y: t.p.y - t.h.y }); t.body.th = t; this.world.add(t.body); this.show(t);
    if (t.K.water) this.wells.push({ t, x: t.home[0], z: t.home[1], y: t.y0, j: this.water.open(t.home[0], t.y0, t.home[1]) }); if (t.h.y > 1.4) this.dark(t);
  }
  show(t) {
    if (t.seen) return; t.seen = true; for (const p of t.L) if (p.o && !p.mesh) {
      const { o, T, ids, idx } = p, g = o.geometry, G = new THREE.BufferGeometry(); for (const k in g.attributes) { const A = g.attributes[k], n = A.itemSize, N = new A.array.constructor(ids.size * n); for (const [v, j] of ids) for (let i = 0; i < n; i++) N[j * n + i] = A.isInterleavedBufferAttribute ? A.data.array[v * A.data.stride + A.offset + i] : A.array[v * n + i]; G.setAttribute(k, new THREE.BufferAttribute(N, n, A.normalized)); } G.setIndex(idx);
      p.mesh = new THREE.Mesh(G, o.material); p.mesh.userData.cut = 1; p.mesh.frustumCulled = false; p.mesh.castShadow = o.castShadow; p.mesh.receiveShadow = o.receiveShadow; p.mesh.renderOrder = o.renderOrder; p.mesh.matrixAutoUpdate = false; p.mesh.matrix.copy(p.m0); p.mesh.matrixWorld.copy(p.m0); p.mesh.visible = o.visible; this.scene.add(p.mesh); this.holes(p, true);
    }
  }
  holes(p, on) { const I = p.o.geometry.index, A = I.array; if (on) p.was = p.T.map((i) => [A[i], A[i + 1], A[i + 2]]); let lo = 1e9, hi = 0; p.T.forEach((i, n) => { const w = p.was[n]; A[i] = w[0]; A[i + 1] = on ? w[0] : w[1]; A[i + 2] = on ? w[0] : w[2]; lo = Math.min(lo, i); hi = Math.max(hi, i + 3); }); I.addUpdateRange(lo, hi - lo); I.needsUpdate = true; }
  // colliders in the grid, out and in again
  cells(s, f) { const x0 = s.r !== undefined ? s.x - s.r : s.E ? Math.min(...s.E.map((e) => e[0])) : s.x0, x1 = s.r !== undefined ? s.x + s.r : s.E ? Math.max(...s.E.map((e) => e[0])) : s.x1, z0 = s.r !== undefined ? s.z - s.r : s.E ? Math.min(...s.E.map((e) => e[1])) : s.z0, z1 = s.r !== undefined ? s.z + s.r : s.E ? Math.max(...s.E.map((e) => e[1])) : s.z1; CELL_OF(x0, z0, x1, z1, (k) => f(k)); }
  unput(s) { this.cells(s, (k) => { const L = this.world.grid.get(k), i = L ? L.indexOf(s) : -1; if (i >= 0) this.world.grid.set(k, L.filter((q) => q !== s)); }); }
  reput(s) { this.cells(s, (k) => { let L = this.world.grid.get(k); if (!L) this.world.grid.set(k, L = []); if (!L.includes(s)) L.push(s); }); }
  // ---------------------------------------------------------- the blow
  // h: { nx, nz, s } from World.hit, m: who runs into it. true: it gave way, go on as if it were not there
  give(h, m, at) {
    const s = h.s; if (s.hull || s.type || s.rim) return false; const me = m === this.me;
    if (me && (s.cycle || s.loose === true && s.K === undefined && s.shove)) { const u = -(m.vx * h.nx + m.vz * h.nz); if (u > 3.2 && !s.on) { s.shove(m, u, h); this.sound('metal', .4); } return false; } if (s.kind === 'wall' || s.kind === 'person' || s.kind === 'player' || s.kind === 'car' || s.K || s.cycle) return false;
    let vx, vz; if (m.sv) { vx = m.sv.x; vz = m.sv.z; } else if (me) { vx = m.vx; vz = m.vz; } else if (m.kind === 'person' || m.v === undefined) return false; else { vx = -Math.sin(m.yaw) * m.v; vz = -Math.cos(m.yaw) * m.v; } if (!me && m.type !== 'car' && !m.K && !m.cycle && m.parts === undefined && !m.sv) return false;
    const u = -(vx * h.nx + vz * h.nz), old = s.th; if (u <= .02) return !!old?.free; if (old === null) return false; if (!old) { if (me && u < .6) return false; s.th = this.find(s); if (!s.th) { s.th = null; return false; } }
    const t = s.th, mv = me ? .075 : m.sv && !m.m ? .2 : m.type === 'car' ? m.m : m.K ? .20 + (m.K.m || .1) : .095, mo = t.kg / 1000, sp = hyp(vx, vz) || 1, cs2 = (u / sp) ** 2, car = m.type === 'car', nx = -h.nx, nz = -h.nz;
    if (me) { if (t.E && !t.free || t.kg > 140) return false; const f = Math.min(1, 42 / t.kg); this.loosen(t); this.wake(t); t.v.x += (nx * u * f * 1.12 - nx * (t.v.x * nx + t.v.z * nz)); t.v.z += (nz * u * f * 1.12 - nz * (t.v.x * nx + t.v.z * nz)); m.vx += h.nx * u * (1 - f); m.vz += h.nz * u * (1 - f); if (u > 2.4) { t.w.x += nz * u * .5; t.w.z -= nx * u * .5; } if (this.T > (t.snd || 0) && u > 1) { t.snd = this.T + .6; this.sound(t.K.s, .12 + u * .05); } return true; }
    // something fastened to the ground: does the blow have the strength to tear it off?
    let lost = 0; if (t.E && !t.free) { const J = .5 * mv * u * u; if (J < t.E) { if (u > .8 && this.T > (t.hitT || 0)) { t.hitT = this.T + .3; const k = Math.sqrt(J / t.E); t.ax = nx; t.az = nz; t.wob = Math.max(t.wob || 0, .03 + .09 * k); t.lean = Math.min(.42, (t.lean || 0) + (k > .35 ? .30 * (k - .3) : 0)); t.tw = 0; if (!t.known) { t.known = true; this.out.push(t); } this.show(t); if (!this.awake.includes(t)) this.awake.push(t); this.sound(t.K.s, .25 + k * .5); if (t.k === 'tree') this.leaves(t, 6); else if (k > .4) this.puffs.sparks(m.x + nx, (m.y || 0) + .5, m.z + nz, 5, 3); } return false; } lost = u - Math.sqrt(Math.max(0, u * u - 2 * t.E / mv)); }
    const dv = Math.min(u, lost + (u - lost) * mo / (mv + mo)), left = u - dv, first = !t.free; t.big = Math.max(t.big, u); this.loosen(t); this.wake(t); const k = 1 - dv / u * cs2; if (m.sv) { m.sv.x += h.nx * dv; m.sv.z += h.nz * dv; } else m.v *= k;
    const vo = t.v.x * nx + t.v.z * nz, g = left * (t.E && first ? .62 : 1.12 + R() * .2); if (g > vo) {
      const push = Math.min(g, Math.max(left, t.k === 'stall' ? 12 : 20)) - vo, turn = this.T > (t.spun || 0); t.v.x += nx * push; t.v.z += nz * push; if (turn) { t.spun = this.T + .5; const q = Math.min(3, u * .10) * (R() - .5); t.v.x += nz * q; t.v.z -= nx * q; } if (!turn) { /* still the same blow */ } else if (t.h.y > 1.5) { t.v.y += Math.min(1.6, u * .07); const w = Math.min(2.2, .7 + u * .06); t.w.x += nz * w; t.w.z -= nx * w; t.w.y += (R() - .5) * u * .08; }      // a pole goes over away from the car
      else { const low = Math.min(1, t.h.y); if (u > 2.5) t.v.y += Math.min(6.5, u * (.16 + R() * .16)); const w = Math.min(11, u * .55) / (.6 + low); t.w.x += nz * w * (R() < .8 ? 1 : -.6); t.w.z -= nx * w; t.w.y += (R() - .5) * w; }
    }
    if (this.T < (t.snd || 0)) return true; t.snd = this.T + .25; const X = t.p.x, Z = t.p.z, Y = (m.y || 0) + .6; if (u > 1) this.sound(t.K.s, clamp(.15 + u * .045, 0, 1) * (t.E ? 1 : .75), t.E > 0); if (t.K.s === 'metal' && u > 4) this.puffs.sparks(X, Y, Z, Math.min(12, u | 0), u * .35); if (t.k === 'tree') this.leaves(t, 16);
    if (first && u > (t.K.burst || 4)) this.spill(t, vx, vz, u); if (first && t.K.bits) this.crumble(t, m, vx, vz); if (u > 4.5) this.scare(X + nx * 5, Z + nz * 5, 7);
    if (car) { const px = m.x - Math.sin(m.yaw) * at[0] + Math.cos(m.yaw) * at[1] - h.nx * at[2], pz = m.z - Math.cos(m.yaw) * at[0] - Math.sin(m.yaw) * at[1] - h.nz * at[2]; if (lost) this.smash(m, px, pz, h.nx, h.nz, clamp(1.4 + t.E * .05 + u * .2 * Math.min(1, t.E / 30), 2.4, 10)); else if (u > 6 && t.kg > 10) this.scuff(m, px, pz, h.nx, h.nz, u); if (m === this.mine()) { this.jolt(clamp(dv * .14 + (lost ? .18 : 0), 0, 1)); if (first && t.E) this.crime(t.E > 30 ? 9 : 5, X, Z); else if (first && u > 6) this.crime(1.5, X, Z); } }
    else if (!m.sv) { const j = clamp(dv / 5 + u * .012, 0, 1); m.hit = Math.max(m.hit || 0, j); if (dv > .5) m.thud = Math.max(m.thud || 0, j * .8); if (m.K && dv > 1) m.hp = Math.max(0, m.hp - dv * 1.6); if (dv > 3.1 && u > 5) m.crash = { v: m.v, into: u, s, nx: h.nx, nz: h.nz, x: m.x + nx * .5, z: m.z + nz * .5 }; if (first && t.E) this.crime(5, X, Z); }
    return true;
  }
  // a kick or a punch at whatever stands within reach. dx, dz: which way
  kick(x, y, z, dx, dz, k) {
    let best = null, m = 1.5; const see = (s) => { if (s.kind === 'wall' || s.kind === 'person' || s.kind === 'car' || s.type || s.hull || s.rim) return; const o = {}, g = this.world.gap(s, x + dx * .3, z + dz * .3, 0, o); if (g > m || -(o.nx * dx + o.nz * dz) < .35 && g > .1) return; m = g; best = s; }; this.world.each(x, z, 1.9, { y, kind: 'person' }, see); if (!best) return false; const s = best, f = k === 'kick' ? 1 : .55;
    if (s.shove && (s.cycle || s.K || s.loose)) { if (s.on || s.K && f < 1) return false; s.shove(this.me, 3.2 * f + .4, { nx: -dx, nz: -dz }); this.sound('metal', .45); return true; }
    if (s.th === undefined) s.th = this.find(s); const t = s.th; if (!t) return false; if (t.E && !t.free) { t.ax = dx; t.az = dz; t.wob = Math.max(t.wob || 0, .025); t.tw = 0; if (t.k !== 'tree') this.sound(t.K.s, .25); if (!t.known) { t.known = true; this.out.push(t); } this.show(t); if (!this.awake.includes(t)) this.awake.push(t); return true; }
    this.loosen(t); this.wake(t); const u = f * Math.min(7, 95 / (t.kg + 6)); t.v.x += dx * u; t.v.z += dz * u; t.v.y += u * .28; const w = u * 1.1; t.w.x += dz * w; t.w.z -= dx * w; t.w.y += R() - .5; this.sound(t.K.s, .4 * f); if (!t.spilt && u > 3) this.spill(t, dx * 3, dz * 3, 4); return true;
  }
  // ---------------------------------------------------------- what falls out, goes dark, runs
  spill(t, vx, vz, u) { if (t.spilt) return; t.spilt = true; const B = this.bits, n = t.K.fruit || 0, l = t.K.litter || 0, put = (k, n) => { for (let i = 0; i < n; i++) B.add(k, t.p.x + (R() - .5) * t.h.x * 1.6, t.p.y + t.h.y * (.2 + R() * .6), t.p.z + (R() - .5) * t.h.z * 1.6, vx * (.15 + R() * .5) + (R() - .5) * 3, 1.2 + R() * 2.4, vz * (.15 + R() * .5) + (R() - .5) * 3, R() * 6, undefined, .75 + R() * .5); }; put('fruit', n); if (n) { put('plank', 4); put('splint', 6); } if (l) this.tip(t, vx, vz, u, l); }
  // splinters, bolts and crumbs from the place where it broke; the glass of a lamp from its head
  crumble(t, m, vx, vz) { for (const [k, n] of t.K.bits) for (let i = 0; i < n; i++) { const top = k === 'clear' || k === 'lens', y = top ? t.y0 + t.h.y * 2 - .3 : t.y0 + .15 + R() * .4, w = top ? 1.1 : .3; this.bits.add(k, t.home[0] + (R() - .5) * w, y, t.home[1] + (R() - .5) * w, vx * (.1 + R() * .4) + (R() - .5) * 2.4, .6 + R() * 2.2, vz * (.1 + R() * .4) + (R() - .5) * 2.4, R() * 6, undefined, .8 + R() * .5); } }
  // a bin gives up what is in it: out of the mouth, a bit at a time while it turns over
  tip(t, vx, vz, u, n) { t.pour = n + (t.K.bag || 0); t.pv = [vx, vz]; if (t.k === 'can') { const p = t.L.find((q) => q.S?.name === 'canlid'); if (p) { p.gone = true; a.set(0, t.h.y, 0).applyQuaternion(t.q).add(t.p); this.bits.add('dome', a.x, a.y, a.z, vx * .7 + (R() - .5) * 2, 2.6 + R() * 1.5, vz * .7 + (R() - .5) * 2, R() * 6); } } }
  pour(t, dt) { t.pt = (t.pt || 0) - dt; if (t.pt > 0) return; t.pt = .035; const i = --t.pour, k = i < (t.K.bag || 0) ? 'bag' : 'litter', m = a.set((R() - .5) * t.h.x * .8, t.h.y * .95, (R() - .5) * t.h.z * .8).applyQuaternion(t.q).add(t.p), f = b.set(0, 1, 0).applyQuaternion(t.q); this.bits.add(k, m.x, m.y, m.z, t.v.x * .6 + f.x * 1.6 + (R() - .5) * 1.6, t.v.y * .4 + f.y * 1.2 + .6, t.v.z * .6 + f.z * 1.6 + (R() - .5) * 1.6, R() * 6, undefined, .85 + R() * .3); }
  leaves(t, n) { for (let i = 0; i < n; i++) this.bits.add('leaf', t.c0.x + (R() - .5) * 2.4, t.y0 + t.h.y * (1.1 + R() * .6), t.c0.z + (R() - .5) * 2.4, (R() - .5) * 1.5, -.5, (R() - .5) * 1.5, R() * 6, undefined, .8 + R() * .6); }
  dark(t) {
    const G = this.glow, x = t.home[0], z = t.home[1], off = t.off = []; for (let i = 0; i < G.n0; i++) if (Math.abs(G.p[i * 3] - x) < 3 && Math.abs(G.p[i * 3 + 2] - z) < 3 && G.p[i * 3 + 1] < t.y0 + t.h.y * 2 + .8 && G.p[i * 3 + 1] > t.y0 + 1.5 && hyp(G.p[i * 3] - x, G.p[i * 3 + 2] - z) < 3) off.push([i, G.c[i * 4 + 3]]); if (!off.length) return; for (const [i] of off) this.lit(i, 0);
    t.LL = this.LL.filter((l) => hyp(l[0] - x, l[1] + z) < 3 && !l.off); for (const l of t.LL) l.off = 1; this.patch(x, -z);
  }
  lit(i, s) { const G = this.glow; G.c[i * 4 + 3] = s; (G.fix ||= []).push(i); }
  // the light on the ground is a map: only the piece round this lamp is made anew
  patch(x, y) {
    const { tex, box: [x0, y0], res } = this.lamp, W = tex.image.width, H = tex.image.height, n = 28, i0 = clamp(Math.round((x - x0) / res - n / 2), 0, W - n), j0 = clamp(Math.round((y - y0) / res - n / 2), 0, H - n), o = new Uint8Array(n * n * 4), A = new Float32Array(n * n * 3);
    for (const l of this.LL) { if (l.off || Math.abs(l[0] - x) > 60 || Math.abs(l[1] - y) > 60) continue; const [X, Y, r, g, bl, Q] = l, h2 = (Q * .33) ** 2; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const dx = x0 + (i0 + i + .5) * res - X, dy = y0 + (j0 + j + .5) * res - Y, d2 = dx * dx + dy * dy, q = d2 / (Q * Q); if (q >= 1) continue; const k = (1 - q) * (1 - q) * h2 / (h2 + d2), c = (j * n + i) * 3; A[c] += r * k; A[c + 1] += g * k; A[c + 2] += bl * k; } }
    for (let i = 0; i < n * n; i++) { for (let k = 0; k < 3; k++) o[i * 4 + k] = Math.min(255, Math.sqrt(A[i * 3 + k] / 3) * 255); o[i * 4 + 3] = 255; } const T = tex.image.data; for (let j = 0; j < n; j++) T.set(o.subarray(j * n * 4, (j + 1) * n * 4), ((j0 + j) * W + i0) * 4);
    const t = new THREE.DataTexture(o, n, n, THREE.RGBAFormat); t.needsUpdate = true; this.renderer.copyTextureToTexture(t, tex, null, new THREE.Vector2(i0, j0)); t.dispose();
  }
  // ---------------------------------------------------------- moving
  wake(t) { t.still = 0; t.s0 = null; t.age = 0; if (!this.awake.includes(t)) { this.awake.push(t); if (this.awake.length > MOST) { const o = this.awake.shift(); if (o.free) { this.rest(o); o.st = 1; this.settle(o, 1); } this.sleep(o); } } }
  sleep(t) { t.v.set(0, 0, 0); t.w.set(0, 0, 0); this.place(t); }
  place(t) {
    if (t.free) m1.makeRotationFromQuaternion(q1.copy(t.q).multiply(b1.copy(t.q0).invert())).setPosition(t.p).multiply(m2.makeTranslation(-t.c0.x, -t.c0.y, -t.c0.z));
    else { const g = t.lean + (t.wob || 0) * Math.sin(t.tw * 17) * Math.exp(-t.tw * 3.2), y = t.y0; m1.makeRotationFromQuaternion(q1.setFromAxisAngle(a.set(t.az || 0, 0, -(t.ax || 0)).normalize(), g)).setPosition(t.home[0], y, t.home[1]).multiply(m2.makeTranslation(-t.home[0], -y, -t.home[1])); }
    for (const p of t.L) { d4.multiplyMatrices(m1, p.m0); if (p.gone) d4.makeScale(0, 0, 0); else if (t.open && p.S?.name === 'boxlid') d4.multiply(m2.makeTranslation(...HINGE)).multiply(m2.makeRotationX(-t.open)).multiply(m2.makeTranslation(-HINGE[0], -HINGE[1], -HINGE[2])); if (p.S) { p.i.m.set(d4.elements); if (t.free) { p.i.x = t.p.x; p.i.y = -t.p.z; } p.S.moved = true; this.moved = true; } else if (p.mesh) { p.mesh.matrix.copy(d4); p.mesh.matrixWorld.copy(d4); p.mesh.matrixWorldNeedsUpdate = true; } }
    if (t.body) { t.body.x = t.p.x; t.body.z = t.p.z; t.body.y = t.p.y - .3; }
  }
  // one step of a box that falls, slides and turns: its eight corners meet the ground
  step(t, dt) {
    const v = t.v, w = t.w, B = t.b, W = this.world, m = t.kg, tall = Math.max(B.x, B.y, B.z) > 1; v.y -= GR * dt; t.p.addScaledVector(v, dt); { const s = w.length() * dt; if (s > 1e-6) t.q.premultiply(q1.setFromAxisAngle(a.copy(w).normalize(), s)).normalize(); }
    const pts = t.pts ||= this.shape(t), I = c.set((B.y * B.y + B.z * B.z) / 3 + .004, (B.x * B.x + B.z * B.z) / 3 + .004, (B.x * B.x + B.y * B.y) / 3 + .004), g0 = tall ? 0 : W.height(t.p.x, t.p.z, t.p.y + .3); let deep = 0, on = 0, hard = 0, near = 9; const inv = b1.copy(t.q).invert();
    for (const P of pts) {
      const r = a.copy(P).applyQuaternion(t.q), g = tall ? W.height(t.p.x + r.x, t.p.z + r.z, Math.max(t.p.y, t.p.y + r.y) + .3) : g0, y = t.p.y + r.y - g; near = Math.min(near, y); if (y > .004) continue; if (g < SEA + .05 && t.p.y < SEA) { t.sunk = true; continue; } on++; deep = Math.max(deep, -y);
      const ux = v.x + w.y * r.z - w.z * r.y, uy = v.y + w.z * r.x - w.x * r.z, uz = v.z + w.x * r.y - w.y * r.x; if (uy >= 0) continue; hard = Math.max(hard, -uy);
      // up, with a little spring in it
      const K = (nx, ny, nz) => { b.set(r.y * nz - r.z * ny, r.z * nx - r.x * nz, r.x * ny - r.y * nx).applyQuaternion(inv); return 1 / m + (b.x * b.x / I.x + b.y * b.y / I.y + b.z * b.z / I.z) / m; }, hitn = (jx, jy, jz) => { v.x += jx / m; v.y += jy / m; v.z += jz / m; b.set(r.y * jz - r.z * jy, r.z * jx - r.x * jz, r.x * jy - r.y * jx).applyQuaternion(inv); b.set(b.x / (I.x * m), b.y / (I.y * m), b.z / (I.z * m)).applyQuaternion(t.q); w.add(b); };
      const jn = -uy * (1 + (uy < -1.1 ? .24 : 0)) / K(0, 1, 0); hitn(0, jn, 0); const ut = hyp(ux, uz); if (ut > 1e-4) { const x = -ux / ut, z = -uz / ut, jt = Math.min(ut / K(x, 0, z), jn * .7); hitn(x * jt, 0, z * jt); }
    }
    if (deep > .004) t.p.y += (deep - .004) * .6; if (near < .2) { const f = Math.exp(-dt * (on > 2 ? 4.5 : 2)), l = Math.exp(-dt * (B.x > 1 && B.z > .8 ? 3 : 1.7)); w.multiplyScalar(f); v.x *= l; v.z *= l; } if (hard > 1.6 && this.T > (t.snd || 0)) { t.snd = this.T + .22; this.sound(t.K.s, clamp(hard * .07, .05, .55)); }
    const sp = w.length(); if (sp > 16) w.multiplyScalar(16 / sp); return on;
  }
  // where it can touch the ground: rings for round things, corners for the others
  shape(t) { const B = t.b, L = []; if (t.K.round) for (const y of [-B.y, B.y]) for (let i = 0; i < 8; i++) L.push(new V(Math.cos(i * .7854) * B.x, y, Math.sin(i * .7854) * B.z)); else for (let i = 0; i < 8; i++) L.push(new V(i & 1 ? B.x : -B.x, i & 2 ? B.y : -B.y, i & 4 ? B.z : -B.z)); return L; }
  // nothing stops on an edge or in the air: it turns onto the side it is nearest to and comes down till it touches
  rest(t) {
    const W = this.world, B = t.b, g = (x, z) => W.height(x, z, t.p.y + .3), r = Math.max(.12, Math.min(.5, Math.max(B.x, B.z))), h0 = g(t.p.x, t.p.z), cl = (v) => clamp(v, h0 - .3, h0 + .3), n = new V(cl(g(t.p.x - r, t.p.z)) - cl(g(t.p.x + r, t.p.z)), 2 * r, cl(g(t.p.x, t.p.z - r)) - cl(g(t.p.x, t.p.z + r))).normalize(), u = n.clone().applyQuaternion(b1.copy(t.q).invert()), w = new V(), thin = B.y > 2.2 * Math.max(B.x, B.z), up = thin ? Math.abs(u.y) > .96 : Math.abs(u.y) > .72;
    if (up) w.set(0, Math.sign(u.y), 0); else if (t.K.round) w.set(u.x, 0, u.z).normalize(); else if (Math.abs(u.x) * (B.z + .05) > Math.abs(u.z) * (B.x + .05)) w.set(Math.sign(u.x), 0, 0); else w.set(0, 0, Math.sign(u.z) || 1);
    t.s0 = t.q.clone(); t.s1 = new QU().setFromUnitVectors(w.applyQuaternion(t.q).normalize(), n).multiply(t.q).normalize(); t.sy = t.p.y; const y = t.p.y; b1.copy(t.s1); let up_ = -1e9; for (const P of t.pts || this.shape(t)) { const c2 = a.copy(P).applyQuaternion(b1); up_ = Math.max(up_, g(t.p.x + c2.x, t.p.z + c2.z) - c2.y); } t.s2 = up_ > SEA - .5 ? up_ : y; t.ang = t.s0.angleTo(t.s1); t.sT = .10 + Math.min(.5, t.ang * .55 + Math.max(0, y - t.s2) * .4); t.st = 0; t.v.set(0, 0, 0); t.w.set(0, 0, 0);
  }
  settle(t, dt) { t.st = Math.min(1, t.st + dt / t.sT); const k = t.st * t.st * (t.ang > .1 ? 1 : 3 - 2 * t.st); t.q.slerpQuaternions(t.s0, t.s1, k); let y = t.sy + (t.s2 - t.sy) * k; if (t.st < 1) for (const P of t.pts || this.shape(t)) { const c2 = a.copy(P).applyQuaternion(t.q); y = Math.max(y, this.world.height(t.p.x + c2.x, t.p.z + c2.z, t.p.y + .3) - c2.y); } t.p.y = y; if (t.st < 1) return false; if (t.ang > .35) this.sound(t.K.s, .22); t.s0 = null; return true; }
  tick(dt, cam) {
    this.T += dt; const P = cam.position; this.moved = false;
    for (const t of this.awake.slice()) {
      if (!t.free) { t.tw += dt; this.place(t); if (t.tw > 1.6) { t.wob = 0; this.place(t); this.awake.splice(this.awake.indexOf(t), 1); } continue; }
      if (t.pour > 0) this.pour(t, dt); if (t.spilt && t.k === 'box' && (t.open || 0) < 2.6) { t.open = Math.min(2.6, (t.open || 0) + dt * 11); } if (t.s0) { const e = this.settle(t, dt); this.place(t); if (e && !(t.pour > 0)) { this.sleep(t); this.awake.splice(this.awake.indexOf(t), 1); } continue; }
      const sp = hyp(t.v.x, t.v.z), n = clamp(Math.ceil(dt * Math.max(90, sp * 9)), 1, 8), h = dt / n; let on = 0; for (let i = 0; i < n; i++) { on = this.step(t, h);
        if (sp > .3 && i % 2 === 0) { const y = t.p.y - .35, k = this.world.hit(t.p.x, t.p.z, t.rad * .8, t.body, (s) => !s.loose_ && s.kind !== 'person' && (s.type !== 'car' || !s.state) && !s.th?.free && !(s.y !== undefined && y > (s.y || 0) + 1.3)); if (k && k.s !== t.s && !(k.s.type === 'car' && k.s === this.mine())) { const u = t.v.x * k.nx + t.v.z * k.nz; t.p.x += k.nx * Math.min(.3, -k.g); t.p.z += k.nz * Math.min(.3, -k.g); if (u < 0) { t.v.x -= u * k.nx * 1.35; t.v.z -= u * k.nz * 1.35; t.w.y += (R() - .5) * -u; if (u < -2 && this.T > (t.snd || 0)) { t.snd = this.T + .25; this.sound(t.K.s, Math.min(.6, -u * .06)); } } } } }
      if (!Number.isFinite(t.p.x + t.p.y + t.p.z + t.q.x)) { this.back(t); continue; } if (sp > 3.5) this.strike(t, sp);
      const g = this.world.height(t.p.x, t.p.z, t.p.y + .6); if (t.sunk || t.p.y < -6) { if (!t.wet) { t.wet = true; this.puffs.spray(t.p.x, SEA + .1, t.p.z, 14, 3.4, .8); } t.v.multiplyScalar(.9); if (t.p.y < SEA - 3) { this.awake.splice(this.awake.indexOf(t), 1); t.gone = true; this.world.remove(t.body); } } else if (t.p.y < g - .3 && g > SEA) { t.p.y = g + Math.min(t.b.x, t.b.y, t.b.z) + .02; t.v.y = 0; }
      t.still = on && t.v.lengthSq() < .06 && t.w.lengthSq() < .12 ? t.still + dt : 0; t.age = (t.age || 0) + dt; this.place(t); if (t.still > .22 || on && t.age > 7 && t.v.lengthSq() < 1.5) this.rest(t);
    }
    // the others drive over it too: a car of the traffic never stands before a dustbin for ever
    if (this.out.length && (this.cc = (this.cc || 0) + 1) % 3 === 0) for (const c of this.traffic()) { if (!c || Math.abs(c.v) < .6) continue; const s = Math.sin(c.yaw), k = Math.cos(c.yaw); for (const t of this.out) { if (!t.free || t.gone) continue; const dx = t.p.x - c.x, dz = t.p.z - c.z; if (dx * dx + dz * dz > 40) continue; const f = -dx * s - dz * k, e = dx * k - dz * s; if (Math.abs(e) < c.hx + t.rad && Math.abs(f) < c.hz + t.rad + .1 && Math.abs(t.p.y - (c.y || 0)) < 1.6) { this.wake(t); const u = Math.abs(c.v) * 1.1 + 1; t.v.x = -s * u * Math.sign(c.v) + k * Math.sign(e || 1) * 1.6; t.v.z = -k * u * Math.sign(c.v) - s * Math.sign(e || 1) * 1.6; } } }
    // whoever stands in the water is pushed out of it, and so is what is light
    for (const w of this.wells) { const J = w.j; if (!J.on || hyp(w.x - P.x, w.z - P.z) > 60) continue; const out = (x, z, r) => { const dx = x - w.x, dz = z - w.z, l = hyp(dx, dz); return l < r ? [dx / (l || 1), dz / (l || 1), (1 - l / r) * J.k] : null; };
      if (this.me && Math.abs(this.me.y - w.y) < 1.5 && !this.me.seq) { const o = out(this.me.x, this.me.z, 1.35); if (o) { this.me.vx += o[0] * o[2] * 26 * dt; this.me.vz += o[1] * o[2] * 26 * dt; } }
      for (const t of this.out) if (t.free && !t.gone && t.kg < 45 && t !== w.t) { const o = out(t.p.x, t.p.z, 1.3); if (o) { if (!this.awake.includes(t)) this.wake(t); t.s0 = null; t.age = 0; t.v.x += o[0] * o[2] * 24 * dt; t.v.z += o[1] * o[2] * 24 * dt; t.v.y += o[2] * 13 * dt; } }
      if ((w.f = (w.f || 0) - dt) < 0) { w.f = .4; for (const L of this.people()) for (const p of L) { if (p.x > 9e4 || p.gone || Math.abs((p.y || 0) - w.y) > 1.5) continue; const o = out(p.x, p.z, 1.5); if (o && p.shove && this.T > (p.hitBy || 0)) { p.hitBy = this.T + 1.2; p.shove({ x: w.x, z: w.z }, 1.6 + o[2] * 1.6, { nx: -o[0], nz: -o[1] }); } } if (R() < .2) this.scare(w.x, w.z, 3); } }
    if (this.out.length && this.T > this.rung) { this.rung = this.T + 1; const e = cam.matrixWorld.elements; for (const t of this.out.slice()) { const D = (x, z) => hyp(x - P.x, z - P.z), h = D(...t.home), q = D(t.p.x, t.p.z); if (h > FAR && q > FAR || this.out.length > KEEP && h > 60 && q > 60 && (t.home[0] - P.x) * -e[8] + (t.home[1] - P.z) * -e[10] < 0) this.back(t); } }
    if (this.moved) for (const S of this.stuff.sets) if (S.moved) { S.moved = false; this.stuff.again(S); } if (this.moved && this.shore) for (const S of this.shore) if (S.moved) { S.moved = false; S.again(); }
  }
  // it meets somebody on its way
  strike(t, sp) { for (const L of this.people()) for (const p of L) { if (p.x > 9e4 || p.gone) continue; const x = p.x - t.p.x, z = p.z - t.p.z, q = x * x + z * z; if (q > 64) continue; if (q < (t.rad + .4) ** 2 && Math.abs((p.y || 0) + .9 - t.p.y) < 1.2) { if (this.T > (p.hitBy || 0)) { p.hitBy = this.T + 1.5; const l = Math.sqrt(q) || 1; p.shove?.(t.body, Math.min(6, sp * .6), { nx: -x / l, nz: -z / l }); t.v.x *= .5; t.v.z *= .5; } } else if (this.T > (t.fear || 0) && sp > 4 && x * t.v.x + z * t.v.z > 0) { t.fear = this.T + .8; this.scare(t.p.x, t.p.z, 7); } } }
  // as it was before anybody came by
  back(t) {
    let i = this.awake.indexOf(t); if (i >= 0) this.awake.splice(i, 1); i = this.out.indexOf(t); if (i >= 0) this.out.splice(i, 1); for (const w of this.wells) if (w.t === t) w.j.on = false; this.wells = this.wells.filter((w) => w.t !== t); if (t.free) { this.world.remove(t.body); this.reput(t.s); }
    t.spilt = false; t.open = t.pour = 0; for (const p of t.L) if (p.S) { p.gone = false; p.i.m.set(p.m0.elements); p.i.x = p.x ?? p.m0.elements[12]; p.i.y = p.y ?? -p.m0.elements[14]; p.S.moved = true; this.moved = true; } else if (p.mesh) { this.holes(p, false); this.scene.remove(p.mesh); p.mesh.geometry.dispose(); p.mesh = null; }
    if (t.off?.length) { for (const [k, s] of t.off) this.lit(k, s); for (const l of t.LL) l.off = 0; this.patch(t.home[0], -t.home[1]); } t.s.th = undefined;
  }
  // is what stood here somewhere else now? Nobody sits down on a bench that has flown away
  away(x, z) { return this.out.some((t) => t.free && hyp(t.home[0] - x, t.home[1] - z) < 1.2); }
  reset() { for (const t of this.out.slice()) this.back(t); }
}
const b0 = new THREE.Box3(), b1 = new QU(), d4 = new M4();
