// Palm trees. Four kinds, all made here: long arching fronds with many thin separate leaflets, a rough, slightly curved trunk with the scars of old fronds.
// Every kind has three shapes: near (every leaflet), middle (fewer and wider leaflets), far (toothed blades). Only the ones in view are drawn, one draw call per kind and shape.
// The wind lives in the vertex shader (it costs no work per frame): the trunk leans a little, the fronds rock, the leaflets tremble.
import * as THREE from 'three';
import { bake } from './materials.js';
import { Pool, KV, KP, KA } from './pools.js';
import { quality } from './quality.js';
import { dryAt } from './land.js';
import { rng } from './plan.js';
const TAU = 6.2831853, mix = (a, b, t) => a + (b - a) * t, cl = (x) => Math.max(0, Math.min(1, x));
// h: height of the trunk, lean: how far the top stands aside, bow: how it curves on the way, r: thickness, n: fronds, len: their length, up: how steep the youngest ones stand, low: how far the oldest ones hang, droop: how much a frond bends, dead: dry fronds below the crown
const KINDS = [
  { h: 9.2, lean: 1.0, bow: .30, r: .185, n: 23, len: 4.2, up: 1.35, low: -.30, droop: 1.55, dead: 0, nuts: 6, leaf: [.082, .136, .024] },
  { h: 6.7, lean: .45, bow: -.18, r: .235, n: 27, len: 3.9, up: 1.42, low: -.05, droop: 1.35, dead: 2, nuts: 0, leaf: [.070, .124, .030] },
  { h: 11.6, lean: 1.25, bow: .42, r: .150, n: 19, len: 3.6, up: 1.25, low: -.50, droop: 1.75, dead: 5, nuts: 0, leaf: [.092, .138, .028] },
  { h: 8.4, lean: 1.75, bow: -.62, r: .170, n: 21, len: 4.3, up: 1.30, low: -.22, droop: 1.65, dead: 1, nuts: 8, leaf: [.088, .144, .022] }];
class Shape {
  constructor() { this.p = []; this.n = []; this.k = []; this.f = []; this.i = []; }
  // f: how far out on the frond, its own beat, tip of a leaflet, height on the trunk (squared); all 0..1
  v(p, n, c, a, f) { const l = Math.hypot(...n) || 1, q = (x) => Math.round(Math.sqrt(cl(x)) * 255); this.p.push(...p); this.n.push(...n.map((x) => Math.round(x / l * 127))); this.k.push(q(c[0]), q(c[1]), q(c[2]), Math.round((.52 + .46 * a) * 255)); this.f.push(...f.map((x) => Math.round(cl(x) * 255))); return this.p.length / 3 - 1; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(this.n), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(this.k), 4, true)); g.setAttribute('_f', new THREE.BufferAttribute(new Uint8Array(this.f), 4, true)); g.setIndex(this.i); return g; }
}
const LEAF = .80, BARK = .90;      // roughness; also tells the shader which of the two it is
// lod 0 near, 1 middle, 2 far
export function palm(K, lod, seed) {
  const R = rng(seed), S = new Shape(), U = (a, b) => a + (b - a) * R(), axis = (t) => [K.lean * t * t + K.bow * Math.sin(t * Math.PI) * .5, K.h * t], NS = [8, 5, 3][lod], NR = [17, 5, 2][lod];
  // trunk: near by, every ring flares out at its upper edge where fronds once sat
  { let last = null; const ring = (t, r, c) => { const [x, y] = axis(t), o = []; for (let j = 0; j < NS; j++) { const a = j / NS * TAU, w = r * (lod ? 1 : 1 + .07 * Math.sin(j * 2.4 + t * 41) + .03 * Math.sin(j * 4.1 + t * 97)); o.push(S.v([x + Math.cos(a) * w, y, Math.sin(a) * w], [Math.cos(a), .15, Math.sin(a)], c, BARK, [0, 0, 0, t * t])); } if (last) for (let j = 0; j < NS; j++) { const j2 = (j + 1) % NS; S.i.push(last[j], o[j], last[j2], last[j2], o[j], o[j2]); } last = o; };
    const thick = (t) => K.r * (1 + .75 * Math.exp(-t * 16) - .30 * t + .16 * cl((t - .93) / .07)), col = (t) => { const v = U(.85, 1.12); return [mix(.205, .235, t) * v, mix(.170, .185, t) * v, mix(.132, .130, t) * v]; };
    for (let i = 0; i <= NR; i++) { const t = i / NR, c = col(t); if (!lod && i) { ring(t - .012, thick(t) * 1.055, c); ring(t, thick(t) * .965, c.map((x) => x * .66)); } else ring(t, thick(t), c); } }
  const [tx, ty] = axis(1), N = Math.round(K.n * [1, .78, .55][lod]), dry = Math.round(K.dead * [1, .8, .4][lod]), all = N + dry, seg = [8, 4, 3][lod], pairs = [30, 13, 5][lod];
  for (let k = 0; k < all; k++) {
    const dead = k >= N, age = dead ? 1 : (k + .5) / N, az = k * 2.39996 + U(-.16, .16), e0 = dead ? U(-1.0, -.6) : mix(K.up, K.low, age ** .85) + U(-.10, .10), len = K.len * (dead ? .62 : mix(.72, 1, cl(age * 3)) * U(.92, 1.06)), droop = dead ? .55 : K.droop * U(.85, 1.12) * mix(.62, 1, cl(age * 2)), beat = R(), ca = Math.cos(az), sa = Math.sin(az), side = [-sa, 0, ca], twist = U(-.25, .25);
    // the rib: points, directions and the normal on its upper side
    const P = [], D = []; { let r = .10, y = ty - .05 - (dead ? .22 : .16 * age); const m = 24; for (let i = 0; i <= m; i++) { const e = Math.max(-1.50, e0 - droop * (i / m) ** 1.35); P.push([r, y]); D.push(e); r += Math.cos(e) * len / m; y += Math.sin(e) * len / m; } }
    const at = (t) => { const q = cl(t) * 24, i = Math.min(23, q | 0), f = q - i, r = mix(P[i][0], P[i + 1][0], f), y = mix(P[i][1], P[i + 1][1], f), e = mix(D[i], D[i + 1], f), off = twist * t * t * len * .22; return { p: [tx + ca * r + side[0] * off, y, sa * r + side[2] * off], d: [ca * Math.cos(e), Math.sin(e), sa * Math.cos(e)], u: [-ca * Math.sin(e), Math.cos(e), -sa * Math.sin(e)] }; };
    const v = U(.80, 1.18), old = dead ? 1 : cl(age * 1.25 - .55) * .42, G = [mix(K.leaf[0], .24, old) * v, mix(K.leaf[1], .165, old) * v, mix(K.leaf[2], .070, old) * v], rib = dead ? [.22, .155, .085] : [.150, .170, .055];
    if (lod < 2) { let a0, b0; for (let i = 0; i <= seg; i++) { const t = i / seg, q = at(t), w = mix(.050, .008, t ** .6) * (lod ? 1.5 : 1), c = t < .1 ? [.23, .17, .10] : rib, f = [t, beat, 0, 1], a = S.v(q.p.map((x, j) => x + side[j] * w), q.u.map((x, j) => x + side[j] * .7), c, LEAF, f), b = S.v(q.p.map((x, j) => x - side[j] * w), q.u.map((x, j) => x - side[j] * .7), c, LEAF, f); if (i) S.i.push(a0, b0, b, a0, b, a); a0 = a; b0 = b; } }
    const t0 = dead ? .30 : .15, step = (1 - t0) / pairs, W = [.036, .080, .30][lod];
    for (let i = 0; i < pairs; i++) for (const s of [-1, 1]) {
      if (dead && R() < .25) continue; const j = lod > 1 ? 0 : U(-.3, .3), t = t0 + (i + .5 + j) * step, q = at(t), fw = mix(.42, 1.35, t ** 1.5), L = (lod > 1 ? .78 : .92) * Math.sin(Math.PI * cl(.16 + .80 * t)) ** .7 * U(.88, 1.1) * (K.len / 4.1) * (dead ? .7 : 1) + .10, lift = mix(.42, .05, age) - .25 * t, hang = (dead ? .85 : mix(.28, .62, age)) * U(.8, 1.25);
      let d = q.d.map((x, m) => x * fw + side[m] * s + q.u[m] * lift); const l = Math.hypot(...d); d = d.map((x) => x / l); const g = [d[0], d[1] - hang, d[2]], lg = Math.hypot(...g), e = g.map((x) => x / lg), w = q.d, c = G.map((x) => x * U(.86, 1.14)), mid = q.p.map((x, m) => x + d[m] * L * .5), tip = mid.map((x, m) => x + e[m] * L * .5), nr = q.u.map((x, m) => x - side[m] * s * .45), nt = [nr[0] + d[0] * .5, nr[1], nr[2] + d[2] * .5], T = cl(t + .10);
      const a = S.v(q.p.map((x, m) => x - w[m] * W * (lod ? 1 : .6)), nr, c, LEAF, [t, beat, 0, 1]), b = S.v(q.p.map((x, m) => x + w[m] * W * (lod ? 1 : .6)), nr, c, LEAF, [t, beat, 0, 1]);
      if (lod) { const z = S.v(tip, nt, c.map((x) => x * 1.1), LEAF, [T, beat, .8, 1]); if (s > 0) S.i.push(a, b, z); else S.i.push(b, a, z); continue; }
      const a2 = S.v(mid.map((x, m) => x - w[m] * W), nr, c, LEAF, [T, beat, .4, 1]), b2 = S.v(mid.map((x, m) => x + w[m] * W), nr, c, LEAF, [T, beat, .4, 1]), z = S.v(tip, nt, c.map((x, m) => x * (m ? 1.12 : 1.3)), LEAF, [T, beat, 1, 1]); if (s > 0) S.i.push(a, b, b2, a, b2, a2, a2, b2, z); else S.i.push(b, a, b2, b2, a, a2, b2, a2, z);
    }
  }
  // the woven brown heart of the crown, and the nuts
  if (lod < 2) { const blob = (x, y, z, r, sy, c, n, m) => { const o = []; for (let i = 0; i <= m; i++) { const a = -1.5708 + i / m * 3.14159; for (let j = 0; j < n; j++) { const b = j / n * TAU, d = [Math.cos(a) * Math.cos(b), Math.sin(a), Math.cos(a) * Math.sin(b)]; o.push(S.v([x + d[0] * r, y + d[1] * r * sy, z + d[2] * r], d, c, BARK, [0, 0, 0, 1])); } } for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) { const A = o[i * n + j], B = o[i * n + (j + 1) % n], C = o[(i + 1) * n + j], D = o[(i + 1) * n + (j + 1) % n]; S.i.push(A, C, B, B, C, D); } };
    blob(tx, ty - .10, 0, K.r * 1.25, 1.9, [.17, .115, .060], lod ? 5 : 8, lod ? 2 : 4); if (!lod) for (let k = 0; k < K.nuts; k++) { const a = k * 2.4 + 1, r = .25 + .05 * (k % 3); blob(tx + Math.cos(a) * r, ty - .34 - .09 * (k % 2), Math.sin(a) * r, .105, 1.2, k % 3 ? [.115, .125, .030] : [.20, .125, .045], 6, 3); } }
  return S.geo();
}
const wind = `attribute vec4 _f; varying float vLeaf, vBk;`, sway = `vLeaf = step(.0001, _f.y + _f.x); vBk = position.y; {
  float ph = _i.x*6.2832, gu = .55 + .45*sin(uTime*.41 + ph) + .22*sin(uTime*.93 + ph*2.7), T2 = _f.x*_f.x, bt = _f.y*6.2832 + ph;
  vec2 o = position.xz/max(length(position.xz), .2); transformed.xz += _f.w*(.05 + .07*gu)*vec2(sin(uTime*.83 + ph), .7*cos(uTime*.67 + ph*1.3));
  transformed.y += T2*(.20*gu*sin(uTime*1.55 + bt) + .05*sin(uTime*3.1 + bt*1.7)); transformed.xz += T2*(.17*gu*sin(uTime*1.17 + bt*1.3))*vec2(-o.y, o.x); transformed += _f.z*.030*(.5 + gu)*vec3(sin(uTime*4.3 + position.z*5. + bt), sin(uTime*5.1 + position.x*6. + bt), cos(uTime*3.9 + position.y*5.)); }`;
export class Palms {
  // L: [x, y, z, yaw, size]
  constructor(scene, L, env) {
    const m = bake(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, envMap: env[0], envMapIntensity: .55, side: THREE.DoubleSide }), 'city', { key: 'palm', tint: false, sky: false, vpars: KV.vpars.replace('varying', 'uniform float uTime; varying') + wind, vmain: KV.vmain + sway, pars: KP + 'varying float vLeaf, vBk;', uniforms: { uProbe: { value: env[1] } },
      albedo: KA + 'diffuseColor.rgb = kc; if (vLeaf < .5) { float a = texture2D(uNoise, vec2((vWp.x + vWp.z)*.9, vWp.y*.35)).r, b = texture2D(uNoise, vWp.zy*vec2(1.7, 2.6)).r; diffuseColor.rgb *= (.50 + .55*a + .45*b)*(1. - .30*smoothstep(.72, .98, fract(vBk*3.4 + a*.5))); }', rough: 'roughnessFactor = kR;', metal: 'metalnessFactor = 0.;',
      // sunlight that shines through a thin leaflet, and at night the same glow from the lamps as before
      post: 'reflectedLight.directSpecular *= vLeaf > .5 ? .22 : .4; radiance *= .30; if (vLeaf > .5) reflectedLight.directDiffuse += diffuseColor.rgb*vec3(1.10, 1.20, .55)*directLight.color*.30*clamp(-dot(geometryNormal, directLight.direction)*1.2, 0., 1.)*RECIPROCAL_PI; totalEmissiveRadiance += (kc + .012)*uNight*vec3(1., .88, .70)*.42*(.70 + .30*gWn.x);' });
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), W = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0); this.sets = KINDS.map((K, i) => { const g = [0, 1, 2].map((l) => palm(K, l, 11 + i * 7)), S = { L: [], lods: g.map((q, l) => new Pool(scene, q, m, [48, 220, 700][l], l ? {} : { shadow: true, receive: true })) }; S.g = g; return S; });
    L.forEach(([x, y, z, a, s]) => { const h = Math.abs(Math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1, k = [0, 3, 1, 0, 2, 3, 0, 2, 1, 3][h * 10 | 0], S = this.sets[k], e = M.compose(V.set(x, z, -y), Q.setFromAxisAngle(Y, a), W.set(s, s * (.94 + .14 * ((h * 71) % 1)), s)).clone(); if (dryAt(S.g[1], 'palm', [e]).length) S.L.push({ x, y, m: new Float32Array(e.elements), a: (h * 131) % 1 }); });
  }
  update(cam) {
    const x = cam.position.x, y = -cam.position.z, e = cam.matrixWorld.elements, yaw = Math.atan2(-e[8], -e[10]), t = quality.tier, high = cam.position.y > 25, k = t.lod, f = cam.fov; if (this.px !== undefined && Math.hypot(x - this.px, y - this.py) < 2.5 && Math.abs(Math.atan2(Math.sin(yaw - this.pw), Math.cos(yaw - this.pw))) < .10 && k === this.pk && high === this.ph && Math.abs(f - this.pf) < 3) return;
    this.px = x; this.py = y; this.pw = yaw; this.pk = k; this.ph = high; this.pf = f; const fx = Math.sin(yaw), fy = -Math.cos(yaw), ch = Math.cos(Math.min(3.1, Math.atan(Math.tan(f * Math.PI / 360) * cam.aspect) + .22)), A = 34 * k, B = 115 * k, C = 900 * (high ? Math.max(1, k * 1.6) : k);
    for (const S of this.sets) { for (const p of S.lods) p.begin(); for (const i of S.L) { const dx = i.x - x, dy = i.y - y; if (dx > C || dx < -C || dy > C || dy < -C) continue; const d = Math.hypot(dx, dy); if (d > C || d > 24 && dx * fx + dy * fy < d * ch - 5) continue; S.lods[d < A ? 0 : d < B ? 1 : 2].put(i.m, 0, i.a, 0, 0, 0); } for (const p of S.lods) p.end(); }
  }
}
