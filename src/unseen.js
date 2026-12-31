// What stands behind a building is not drawn. The city is walked through once at the start and kept as a picture of heights; from the eye, 720 rays look over it and note how high
// the walls reach at every distance. Whatever lies completely below that line cannot be seen, so it is never sent to the graphics chip. The picture stays exactly the same.
// All of it is on the safe side: walls are taken 5 m thinner and 2 m lower than they are, which also covers the way the eye makes until the rays are sent out again.
import * as THREE from 'three';
import { FIELD } from './coast.js';
// three.js works out the place of every thing anew for every picture. Most of a city never moves: what still stands where it stood is passed over, and whole places that are not shown
// (quiet) wait until they are
export function still(scene) {
  const same = (a, b) => a[12] === b[12] && a[13] === b[13] && a[14] === b[14] && a[0] === b[0] && a[1] === b[1] && a[2] === b[2] && a[5] === b[5] && a[6] === b[6] && a[8] === b[8] && a[10] === b[10], one = (a) => a[0] === 1 && a[5] === 1 && a[10] === 1 && !a[12] && !a[13] && !a[14] && !a[1] && !a[2] && !a[4] && !a[6] && !a[8] && !a[9];
  const go = (o) => { for (const c of o.children) { if (!c.visible && (c.quiet || c.isMesh && !c.matrixAutoUpdate && !c.children.length)) continue; if (c.matrixAutoUpdate || c.isSkinnedMesh) { if (c.isGroup && !c.matrixWorldNeedsUpdate && c.children.length > 20) { c.updateMatrix(); if (one(c.matrix.elements) && one(c.matrixWorld.elements)) { c.matrixWorldNeedsUpdate = false; go(c); continue; } } c.updateMatrixWorld(true); continue; }
    if (!same(c.matrix.elements, c.matrixWorld.elements)) { c.updateMatrixWorld(true); continue; } c.matrixWorldNeedsUpdate = false; if (c.children.length) { if (one(c.matrix.elements)) go(c); else c.updateMatrixWorld(true); } } };
  scene.matrixAutoUpdate = false; scene.updateMatrixWorld = () => go(scene);
}
const N = 720, STEP = 2 * Math.PI / N, RES = 2, OFF = [10, 18, 30, 48, 75, 115, 175, 270, 420, 660, 1040], S = OFF.length, B = new THREE.Box3(), FAR = 25;
// the one eye of the game. Before the city stands nothing is hidden
export const EYE = { gone: () => false };
export class Unseen {
  constructor(P, OLDB, L, cam, more = []) {
    this.eye = cam.position; this.cam = cam; EYE.gone = (x, z, r, y1) => this.gone(x, z, r, y1);
    this.L = L; this.w = Math.ceil((L.x1 - L.x0) / RES); this.h = Math.ceil((L.y1 - L.y0) / RES); this.H = new Float32Array(N * S); this.wet = new Uint8Array(N); this.at = [1e9, 0, 0]; this.on = false; this.main = null; this.off = false; this.saved = 0;
    this.sin = new Float32Array(N); this.cos = new Float32Array(N); for (let i = 0; i < N; i++) { this.sin[i] = Math.sin((i + .5) * STEP); this.cos[i] = Math.cos((i + .5) * STEP); }
    const W = this.w, n = W * this.h, a = new Uint8Array(n); this.top = 0;
    const fill = (pts, z0, h) => { let y0 = 1e9, y1 = -1e9; for (const p of pts) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } h = Math.min(255, Math.floor(h)); for (let j = Math.max(0, Math.ceil((y0 - L.y0) / RES - .5)); j < this.h; j++) { const y = L.y0 + (j + .5) * RES; if (y > y1) break; const X = []; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; if ((p[1] <= y) !== (q[1] <= y)) X.push(p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])); } X.sort((p, q) => p - q); for (let k = 0; k + 1 < X.length; k += 2) for (let i = Math.max(0, Math.ceil((X[k] - L.x0) / RES - .5)); i < W; i++) { if (L.x0 + (i + .5) * RES > X[k + 1]) break; const c = j * W + i; if (h > a[c] && a[c] >= Math.floor(z0) - 1) a[c] = h; } } this.top = Math.max(this.top, h); };
    const box = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], shrink = (pts, d) => { if (!d) return pts; let cx = 0, cy = 0; for (const p of pts) { cx += p[0] / pts.length; cy += p[1] / pts.length; } return pts.map(([x, y]) => [x - Math.sign(x - cx) * d, y - Math.sign(y - cy) * d]); };
    for (const b of P.blds) if (b.vol) for (const [x0, y0, x1, y1, lo, hi, on] of [...b.vol].sort((p, q) => p[4] - q[4])) fill(box(x0, y0, x1, y1), lo, Math.min(hi, on ?? hi)); else for (const t of b.tiers) fill(shrink(b.pts, t.in), t.z0, t.h);
    for (const b of OLDB) fill(box(b[0], b[1], b[2], b[3]), 0, b[4]); fill(P.wedge.pts, 0, P.wedge.h); for (const [pts, h] of more) fill(pts, 0, h);
    // the lowest height in a square round every spot, for thin and for wide rays
    const least = (s, r) => { const t = new Uint8Array(n), o = new Uint8Array(n); for (let j = 0; j < this.h; j++) for (let i = r, k = j * W + r; i < W - r; i++, k++) { let m = s[k]; if (m) for (let q = 1; q <= r; q++) { if (s[k - q] < m) m = s[k - q]; if (s[k + q] < m) m = s[k + q]; } t[k] = m; } for (let j = r; j < this.h - r; j++) for (let i = 0, k = j * W; i < W; i++, k++) { let m = t[k]; if (m) for (let q = 1; q <= r; q++) { if (t[k - q * W] < m) m = t[k - q * W]; if (t[k + q * W] < m) m = t[k + q * W]; } o[k] = m; } return o; };
    this.M = [least(a, 2), least(a, 3), least(a, 4)];
  }
  // sends the rays out from a spot, only to where the eye looks (a), and half a radian further on both sides
  scan(x, ey, z, a) {
    const { w: W, h: h_, H, M, L } = this, X = (x - L.x0) / RES, Y = (-z - L.y0) / RES; this.at = [x, ey, z]; const eye = ey + 1, G = FIELD; this.yaw = a; const h = this.half() + .5;      // the eye may rise by a metre until the next time
    for (let i = 0; i < N; i++) { const s = this.sin[i], c = this.cos[i]; let top = -9, k = 0, d = 4, w = 0; const o = i * S; let q0 = Math.abs((i + .5) * STEP - a) % (2 * Math.PI); if (q0 > Math.PI) q0 = 2 * Math.PI - q0; this.wet[i] = 0; if (q0 > h) { this.wet[i] = 1; H.fill(-9, o, o + S); continue; }
      for (; k < S;) { while (k < S && d > OFF[k]) H[o + k++] = top; if (k >= S) break; const q = d / RES, u = (X + s * q) | 0, v = (Y + c * q) | 0; if (!w) { const n = u * RES / G.D | 0, m = v * RES / G.D | 0; w = u < 0 || v < 0 || n < 0 || m < 0 || n >= G.w || m >= G.h || G.f[m * G.w + n] < 9 ? 1 : 0; if (w && top < .01) this.wet[i] = 1; } if (u < 0 || v < 0 || u >= W || v >= h_) { while (k < S) H[o + k++] = top; break; } const m = (d < 350 ? M[0] : d < 800 ? M[1] : M[2])[v * W + u]; if (m) { const t = (m - 2 - eye) / d; if (t > top) { top = t; if (top * d > this.top) { while (k < S) H[o + k++] = top; break; } } } d += d < 66 ? RES : d * .03; }
      // an open street may end at the sea a long way off
      if (!w && top < .01) { for (; d < 3200; d *= 1.02) { const u = X + s * d / RES | 0, v = Y + c * d / RES | 0, n = u * RES / G.D | 0, m = v * RES / G.D | 0; if (u < 4 || v < 4 || n >= G.w - 2 || m >= G.h - 2 || G.f[m * G.w + n] < 9) { this.wet[i] = 1; break; } if (M[2][v * W + u] - 2 - eye > d * .01) break; } } }
  }
  // is the whole of this box, y0 to y1 high, behind walls? Things close by are always taken as seen
  behind(x0, x1, z0, z1, y1) {
    const [cx, ey, cz] = this.at, dx = Math.max(x0 - cx, cx - x1, 0), dz = Math.max(z0 - cz, cz - z1, 0), d = Math.hypot(dx, dz) - 2; if (d < OFF[0]) return false; let k = 0; while (k + 1 < S && OFF[k + 1] <= d) k++;
    const e = ey - 1, t = y1 > e ? (y1 - e) / d : (y1 - e) / (Math.hypot(Math.max(x1 - cx, cx - x0), Math.max(z1 - cz, cz - z0)) + 2); let a = 1e9, b = -1e9; const mid = Math.atan2((x0 + x1) / 2 - cx, cz - (z0 + z1) / 2);
    for (let i = 0; i < 4; i++) { let q = Math.atan2((i & 1 ? x1 : x0) - cx, cz - (i & 2 ? z1 : z0)) - mid; if (q > Math.PI) q -= 2 * Math.PI; else if (q < -Math.PI) q += 2 * Math.PI; if (q < a) a = q; if (q > b) b = q; } if (b - a > 3) return false;
    const m = Math.asin(Math.min(1, 2 / d)), i0 = Math.floor((mid + a - m) / STEP), i1 = Math.floor((mid + b + m) / STEP), H = this.H; for (let i = i0; i <= i1; i++) if (H[((i % N + N) % N) * S + k] < t) return false; return true;
  }
  // can any water be seen between the houses?
  waves() { if (!this.on) return true; const c = this.cam, e = c.matrixWorld.elements, a = Math.atan2(-e[8], e[10]), h = this.half() + .06; for (let i = Math.floor((a - h) / STEP), n = Math.ceil((a + h) / STEP); i <= n; i++) if (this.wet[(i % N + N) % N]) return true; return false; }
  // a thing that moves: middle, half its width, top
  gone(x, z, r, y1) { const e = this.eye, a = this.at; return this.on && Math.abs(e.x - a[0]) < 1.9 && Math.abs(e.z - a[2]) < 1.9 && Math.abs(e.y - a[1]) < .95 && this.behind(x - r, x + r, z - r, z + r, y1); }
  // half the width of the view, wider when looking up or down
  half() { const c = this.cam, e = c.matrixWorld.elements; return Math.min(3.1, Math.atan(Math.tan(c.fov * Math.PI / 360) * Math.max(c.aspect, 1)) + .05 + Math.abs(e[9]) * 1.4); }
  // before every picture. cam: the eye; v: how it moves
  look(cam, free) {
    const p = cam.position; this.on = !this.off && !free && p.y > -.4 && p.y < 60; if (!this.on) return; const a = this.at, e = cam.matrixWorld.elements, w = Math.atan2(-e[8], e[10]), y = Math.abs(w - this.yaw) % (2 * Math.PI); if (Math.abs(p.y - a[1]) > .9 || !(Math.min(y, 2 * Math.PI - y) < .42) || Math.hypot(p.x - a[0], p.z - a[2]) > 1.6) { const l = this.last, dx = l ? p.x - l[0] : 0, dz = l ? p.z - l[1] : 0, q = Math.hypot(dx, dz), k = q > .05 && q < 4 ? Math.min(1.5, q * 3) / q : 0; this.scan(p.x + dx * k, p.y, p.z + dz * k, w); if (Math.hypot(p.x - this.at[0], p.z - this.at[2]) > 1.9) this.scan(p.x, p.y, p.z, w); } this.last = [p.x, p.z];
  }
  boxOf(o) {
    const u = o.userData.box; if (u) return u; if (o.isSkinnedMesh) return null; const e = o.matrixWorld.elements, c = o._sb, g = o.geometry; if (c && c.g === g && c.n === o.count && c.a === e[12] && c.b === e[13] && c.c === e[14] && c.d === e[0] && c.e === e[2]) return c;
    if (o.isInstancedMesh) { if (o.boundingBox === null) o.computeBoundingBox(); B.copy(o.boundingBox); } else { if (!g.boundingBox) g.computeBoundingBox(); B.copy(g.boundingBox); } B.applyMatrix4(o.matrixWorld); const q = o._sb = c || { min: new THREE.Vector3(), max: new THREE.Vector3() }; q.min.copy(B.min); q.max.copy(B.max); q.g = g; q.n = o.count; q.a = e[12]; q.b = e[13]; q.c = e[14]; q.d = e[0]; q.e = e[2]; return q;
  }
  // hooks into the question three.js asks about every thing: is it in the picture? Only while the big picture is drawn
  hook() {
    const me = this, F = THREE.Frustum.prototype, was = F.intersectsObject; F.intersectsObject = function (o) {
      const u = o.userData.box; if (!me.busy || me.main && this !== me.main) return u ? this.intersectsBox(u) : was.call(this, o); me.main = this; if (o === me.sea) return me.waves(); if (!u && !was.call(this, o)) return false; const q = me.boxOf(o); if (!q) return true;
      const c = me.eye, d = Math.hypot(Math.max(q.min.x - c.x, c.x - q.max.x, 0), Math.max(q.min.y - c.y, c.y - q.max.y, 0), Math.max(q.min.z - c.z, c.z - q.max.z, 0)); o._dn = d; if (!this.intersectsBox(q)) { me.saved++; return false; }
      if (me.on && d > FAR && me.behind(q.min.x, q.max.x, q.min.z, q.max.z, q.max.y)) { me.saved++; return false; } return true;
    };
  }
}
// near things first, in rings: what lies behind them is then thrown away before it is painted. Inside a ring the same paint stays together
const ring = (i) => { const d = i.object._dn ?? (i.object.isSkinnedMesh ? 0 : 1e4); return d < 12 ? 0 : d < 45 ? 1 : d < 140 ? 2 : d < 420 ? 3 : 4; };
export const nearFirst = (a, b) => a.groupOrder - b.groupOrder || a.renderOrder - b.renderOrder || ring(a) - ring(b) || a.material.id - b.material.id || a.materialVariant - b.materialVariant || a.z - b.z || a.id - b.id;
