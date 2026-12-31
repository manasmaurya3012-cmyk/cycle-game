// Cycles standing about. There is one real cycle to ride (bike.js) and many that only stand; they are drawn as instances of one still picture of it.
// Whoever takes one of them changes places with the real one: it appears there, and where the real one stood an ordinary one is left. So every cycle stays where it was put down.
import * as THREE from 'three';
import { EYE } from './unseen.js';
import { ashore } from './land.js';
import { PARKED, CITY } from './bike.js';
import { motoMaterial } from './motolook.js';
import { join } from './vehicles.js';
import { dye } from './fleet.js';
import { Pool, thin } from './pools.js';
import { quality } from './quality.js';
const PAINT = [[.27, .31, .33], [.30, .025, .02], [.02, .10, .28], [.03, .20, .11], [.55, .30, .02], [.50, .49, .45]], M = new THREE.Matrix4(), N = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1);
// the other kinds: models from tools/moto_cycle.py. top speed, push, brakes, tightest curve, how fast it leans, sit: the rider (as in moto.js), soft: how much of the cobbles is felt
const A_ = [.030, .930, -.215], FT = [.235, .135], KINDS = {
  mountain: { sz: .70, top: 9.9, a: 3.5, b: 6.6, wide: .68, quick: 10, soft: .45, sit: { S: [0, 1.075, .020], A: A_, pitch: .60, neck: .50, foot: FT } },
  road: { sz: .70, top: 14.5, a: 3.9, b: 6.2, wide: .50, quick: 12, soft: 1.35, sit: { S: [0, 1.085, -.045], A: A_, pitch: 1.12, neck: .92, foot: FT } },
  bmx: { sz: .70, top: 8.8, a: 4.0, b: 5.4, wide: .88, quick: 14, soft: 1.1, sit: { S: [0, .990, 0], A: A_, pitch: .62, neck: .52, foot: FT } },      // stands on the pedals
  share: { sz: .70, top: 7.7, a: 2.5, b: 5.2, wide: .60, quick: 8.5, soft: .8, sit: { S: [0, 1.082, .035], A: A_, pitch: .34, neck: .32, foot: FT } },
};
export const CYCLES = Object.keys(KINDS), MIX = ['city', 'mountain', 'share', 'road', 'share', 'city', 'bmx', 'mountain'], PARTS = ['body', 'steer', 'wf', 'wr', 'crank', 'pedL', 'pedR', 'stand'], M1 = new THREE.Matrix4();
export const cycleFiles = { pic: 'cycle/cycle', model: (k) => 'cycle/' + k };
class CycleLook {
  constructor(scene, G, pic, mask, env, probe, far) {
    const g = (n) => { const m = G.getObjectByName(n), a = m.geometry.clone(), p = a.attributes.position, f = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { f[i * 3] = p.getX(i) * m.scale.x + m.position.x; f[i * 3 + 1] = p.getY(i) * m.scale.x + m.position.y; f[i * 3 + 2] = p.getZ(i) * m.scale.x + m.position.z; } a.setAttribute('position', new THREE.BufferAttribute(f, 3)); return a; }, mat = motoMaterial(pic, mask, env, probe, null), o = { shadow: true, receive: true };
    const D = this.D = G.getObjectByName('body').userData, all = []; this.at = {}; this.pool = {}; const T = new THREE.Matrix4(), R = new THREE.Matrix4().makeRotationY(D.turned); for (const n of PARTS) { const q = g(n), at = this.at[n] = G.getObjectByName(n).userData.at; this.pool[n] = new Pool(scene, q, mat, 2, o); const s = this.at.steer; T.makeTranslation(...at); if (n === 'steer' || n === 'wf') T.makeTranslation(...s).multiply(R).multiply(M1.makeTranslation(at[0] - s[0], at[1] - s[1], at[2] - s[2])); all.push(q.clone().applyMatrix4(T)); }
    this.flat = g('lo'); this.still = [new Pool(scene, join(...all), mat, 3, o), new Pool(scene, this.flat, mat, 24, o), new Pool(scene, thin(this.flat, far), mat, 60)]; this.all = [...Object.values(this.pool), ...this.still];
  }
  // the one that is ridden, or was last: in parts
  ride(b, e) { b.root.updateMatrixWorld(true); const p = this.pool, P = b.parts, put = (n, o) => p[n].put(o.matrixWorld.elements, 0, ...e); put('body', b.body); put('steer', b.steer); put('wr', P.wheelR); put('crank', P.crank); put('pedL', b.pedal.L); put('pedR', b.pedal.R); if (!b.on) p.stand.put(M1.copy(b.body.matrixWorld).multiply(N.makeTranslation(...this.at.stand)).elements, 0, ...e); M1.copy(P.wheelF.matrixWorld); if (b.bent) M1.multiply(N.makeRotationZ(b.bent * .16)).multiply(N.makeScale(1, 1 - .05 * b.bent, 1 + .02 * b.bent)); p.wf.put(M1.elements, 0, b.bent ? .5 + .5 * b.bent : 0, e[1], e[2], e[3]); }
}
// one shape of all that is seen of a group of meshes, relative to `base`, with the colours of their materials in the corners (see KA in pools.js)
export function still(root, base) {
  root.updateMatrixWorld(true); const I = base.matrixWorld.clone().invert(), P = [], G = [], K = [], U = [], X = [], n3 = new THREE.Matrix3(); root.traverseVisible((o) => {
    if (!o.isMesh || !o.geometry.index) return; const g = o.geometry, p = g.attributes.position, n = g.attributes.normal, k = g.attributes.color, m = o.material, at = P.length / 3; M.multiplyMatrices(I, o.matrixWorld); n3.getNormalMatrix(M); const paint = m.userData.paint, c = m.map ? [.02, .02, .02] : m.color.toArray(), r = m.roughness ?? .5, a = paint ? 0 : (m.metalness > .5 ? .02 : .52) + .46 * Math.min(1, r);
    for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(M); P.push(V.x, V.y, V.z); V.fromBufferAttribute(n, i).applyMatrix3(n3).normalize(); G.push(V.x, V.y, V.z); for (let j = 0; j < 3; j++) K.push(Math.sqrt(Math.min(1, (paint ? 1 : c[j]) * (k && m.vertexColors ? k.getComponent(i, j) : 1)))); K.push(a); U.push(.5, .5); } for (let i = 0; i < g.index.count; i++) X.push(at + g.index.getX(i)); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(G.map((x) => Math.round(x * 127))), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(K.map((x) => Math.round(x * 255))), 4, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(X); return g;
}
export class Cycles {
  constructor(scene, bike, mat, world, L, far) {
    this.scene = scene; this.thinned = far; this.looks = {}; this.world = world; this.bike = bike; this.list = []; this.near = []; const o = { shadow: true, receive: true }, pr = bike.pitch.rotation.x; bike.hands.visible = false; bike.pitch.rotation.x = 0; const g = this.shape = still(bike.root, bike.lean); bike.pitch.rotation.x = pr;
    this.pool = [new Pool(scene, g, mat, 3, o), new Pool(scene, thin(g, far?.cycle?.[0]), mat, 40, o), new Pool(scene, thin(g, far?.cycle?.[1]), mat, 90)];
    L.forEach(([x, y, yaw, c], i) => { if (i) { [x, y] = ashore('cycle', x, y); this.list.push(this.make(x, -y, yaw, c, MIX[i % MIX.length])); } }); bike.kind2 = 'city'; const [x, y, yaw, c] = L[0]; Object.assign(bike, { x, z: -y, yaw }); this.paint(c); this.home = [x, y, yaw, c];
  }
  // a model has come; whoever rides one of its kind keeps what he sees until he gets off
  learn(k, G, pic, mask, env, probe) { const l = this.looks[k] = new CycleLook(this.scene, G, pic, mask, env, probe, this.thinned?.[k]), D = l.D; l.C = { ...KINDS[k], zf: D.zf, zr: D.zr, r: D.r, hub: D.r, bb: D.bb, sh: D.sh, grip: D.grip, kind: k }; for (const s of this.list) if (s.k === k) s.mx = null; if (this.bike.kind2 === k && !this.bike.on) { this.dress(k); this.bike.idle(); } }
  dress(k) { this.bike.kind2 = k; const l = this.looks[k], B = this.bike, p = B.paints; void p; if ((B.bent || 0) && l) { const n = B.bent; B.bend(0); B.skin(l.C); B.bent = n; } else B.skin(l ? l.C : CITY); }
  make(x, z, yaw, c, k = 'city') { const s = { cycle: 1, k, kind: 'player', x, z, yaw, c, y: undefined, slope: 0, down: 0, bent: 0, shape: PARKED, loose: true, slick: 1 }; s.shove = (o, v, q) => { s.sv = { x: -q.nx * v * .8, z: -q.nz * v * .8 }; s.slide = 1; if (v > 2) s.down ||= .01; }; s.bend = (k) => { s.bent = Math.min(1, k); }; return s; }
  // the player's own cycle back where a new game finds it; and where it was left, for the saved game
  home_() { this.put(...this.home); }
  put(x, y, yaw, c, h, k = 'city') { const b = this.bike; this.dress(k); if (b.bent) b.bend(0); Object.assign(b, { x, z: -y, yaw, y: h, down: 0, v: 0, sv: null, slide: 0 }); this.paint(c || 0); b.idle(); }
  where() { const b = this.bike; return [b.x, -b.z, b.yaw].map((v) => +v.toFixed(2)).concat(b.c || 0, +(b.y || 0).toFixed(2), b.kind2); }
  // the closest one to a point, the real one or one of the others
  close(x, z) { let q = this.bike, d = Math.hypot(q.x - x, q.z - z); for (const s of this.list) { const e = Math.hypot(s.x - x, s.z - z); if (e < d - 1) { d = e; q = s; } } return q; }
  paint(c) { this.bike.c = c; for (const m of this.bike.paints) m.color.setRGB(...PAINT[c % PAINT.length]); }
  // the frame of one that stands or lies
  place(s) { const W = this.world, { zf, zr } = this.looks[s.k]?.C || CITY, a = Math.sin(s.yaw), c = Math.cos(s.yaw), hf = W.height(s.x - a * zf, s.z - c * zf, s.y), hr = W.height(s.x + a * zr, s.z + c * zr, s.y); s.y = hr; s.slope = Math.atan2(hf - hr, zf + zr); s.mx = (s.mx || new THREE.Matrix4()).compose(V.set(s.x, s.y, s.z), Q.setFromEuler(E.set(0, s.yaw, 0)), ONE); s.mx.multiply(N.compose(V.set(0, .10 * s.down, 0), Q.setFromEuler(E.set(s.slope, 0, s.down ? -1.36 * s.down - .13 * (1 - s.down) : .13, 'ZXY')), ONE)); }
  reach(x, z) { let b = null, d = 1.9; for (const s of this.near) { const q = Math.hypot(s.x - x, s.z - z); if (q < d) { d = q; b = s; } } return b; }
  // the real cycle and this one change places
  take(s) { const b = this.bike, o = { x: b.x, z: b.z, yaw: b.yaw, y: b.y, down: b.down ? 1 : 0, bent: b.bent || 0, c: b.c, k: b.kind2 }, q = { ...s }; if (b.bent && b.kind2 === 'city') b.bend(0); b.bent = 0; b.sv = null; b.slide = 0; Object.assign(b, { x: q.x, z: q.z, yaw: q.yaw, y: q.y, down: q.down ? 1 : 0, v: 0 }); this.dress(q.k); this.paint(q.c); if (q.bent) b.bend(q.bent); b.idle(); b.root.visible = true; Object.assign(s, o, { sv: null, slide: 0, mx: null, dye: undefined }); if (s.in && Math.hypot(s.x - b.x, s.z - b.z) > 25) { s.in = false; this.world.remove(s); } this.t = 0; return b; }
  tick(x, z, dt, cam) {
    const p = cam.position; if ((this.t = (this.t || 0) - dt) <= 0 || !(Math.hypot(p.x - this.x, p.z - this.z) < 15)) { this.t = 5; this.x = p.x; this.z = p.z; const r = 90 * Math.max(.5, quality.tier.lod) + 20, old = this.near; this.near = this.list.filter((s) => Math.abs(s.x - p.x) < r && Math.abs(s.z - p.z) < r); for (const s of old) if (s.in && !this.near.includes(s)) { s.in = false; this.world.remove(s); } }
    for (const s of this.near) { const q = Math.abs(s.x - x) < 25 && Math.abs(s.z - z) < 25; if (q !== !!s.in) { s.in = q; if (q) { if (!s.mx) this.place(s); this.world.add(s); } else this.world.remove(s); }
      if (s.slide && s.sv) { const v = s.sv, k = Math.exp(-dt * 3.5); if (s.down) s.down = Math.min(1, s.down + dt * 3.5); s.x += v.x * dt; s.z += v.z * dt; this.world.solve(s, PARKED, null, s, (q) => q.type !== 'car' || !q.state); v.x *= k; v.z *= k; this.place(s); if (Math.hypot(v.x, v.z) < .1 && (!s.down || s.down >= 1)) { s.sv = null; s.slide = 0; } } }
  }
  draw(cam) {
    const p = this.pool, k = quality.tier.lod, cx = cam.position.x, cz = cam.position.z, e = cam.matrixWorld.elements, fx = -e[8], fz = -e[10], h = Math.hypot(fx, fz) || 1; for (const q of p) q.begin(); for (const n in this.looks) for (const q of this.looks[n].all) q.begin(); const B = this.bike, own = this.looks[B.kind2]; if (own && B.C === own.C && B.root.visible) own.ride(B, [0, 0, 0, (B.brk > .2 ? 1 : 0) + 2 * dye(PAINT[(B.c || 0) % PAINT.length])]);
    for (const s of this.near) { const dx = s.x - cx, dz = s.z - cz, d = Math.hypot(dx, dz); if (d > 90 * k || d > 4 && (dx * fx + dz * fz) / h < d * .25 - 1.5 || d > 25 && EYE.gone(s.x, s.z, 1.2, 2.6 + (s.y || 0))) continue; if (!s.mx) this.place(s); const t = PAINT[s.c % PAINT.length], l = this.looks[s.k]; if (l) { (d < 7 && quality.tier.ql && l.still[0].n < 3 ? l.still[0] : d < 26 * k ? l.still[1] : l.still[2]).put(s.mx.elements, 0, 0, 0, 0, 2 * (s.dye ??= dye(t))); continue; } (d < 7 && quality.tier.ql && p[0].n < 3 ? p[0] : d < 26 * k ? p[1] : p[2]).put(s.mx.elements, 0, t[0], t[1], t[2], 0); } for (const q of p) q.end(); for (const n in this.looks) for (const q of this.looks[n].all) q.end();
  }
}
