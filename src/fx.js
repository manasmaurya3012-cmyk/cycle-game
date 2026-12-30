// Smoke, sparks, spray and flying pieces, plus the denting of car bodies.
import * as THREE from 'three';
import { shared, FOG } from './materials.js';
import { Build } from './build.js';
import { Pool } from './pools.js';
const N = 800, R = Math.random;
// the colour of a fireball while it cools, k 0..1: yellow, orange, red, then smoke in the light of the hour
const hot = (c, k) => { const A = shared.uAmbK.value, h = Math.max(0, 1 - k / .50), u = h * h; c[0] = 3.1 * h ** 1.2 + .035 * A.r; c[1] = 1.45 * u + .033 * A.g; c[2] = .30 * u * h + .031 * A.b; };
export class Puffs {
  constructor(scene) {
    const p = this.p = new Float32Array(N * 3), c = this.c = new Float32Array(N * 4), s = this.s = new Float32Array(N * 2), g = this.g = new THREE.BufferGeometry(); this.L = []; for (const [n, a, k] of [['position', p, 3], ['a', c, 4], ['s', s, 2]]) g.setAttribute(n, new THREE.BufferAttribute(a, k).setUsage(THREE.DynamicDrawUsage));
    this.u = { ...shared, uPx: { value: 400 } }; const m = this.mesh = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, uniforms: this.u, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: 'attribute vec4 a; attribute vec2 s; varying vec4 vC; varying vec3 vWp; varying float vS; uniform float uPx, uNight; uniform vec3 uAmbK; void main(){ vec4 q = viewMatrix*vec4(position, 1.); vWp = position; vS = s.y; float glow = step(1.5, s.y); vec3 l = mix(uAmbK*.62 + uNight*.05, vec3(1.), glow); vC = vec4(a.rgb*l, a.a); gl_Position = projectionMatrix*q; gl_PointSize = min(500., s.x*uPx/max(.2, -q.z)); }',
      fragmentShader: `varying vec4 vC; varying vec3 vWp; varying float vS; uniform sampler2D uNoise; uniform float uFogK; uniform vec3 uFogCol, uFogSun, uSunDir; uniform float uTime; void main(){ vec2 u = gl_PointCoord*2. - 1.; float r = dot(u, u);
        if (vS > 3.5 && vS < 5.5) {      // a tongue of flame: broad at its foot, torn at its tip, white-hot inside and red at its edge
          float q = fract(vS)*17., h = 1. - gl_PointCoord.y, n1 = texture2D(uNoise, vec2(gl_PointCoord.x*.34 + q, uTime*.62 - h*.30 + q)).r - .5, n2 = texture2D(uNoise, vec2(gl_PointCoord.x*.9 - q, uTime*1.15 - h*.75)).r - .5, x = abs(gl_PointCoord.x - .5 + n1*.55*h + n2*.20*h), w = .40*sqrt(max(0., 1. - h))*smoothstep(0., .16, h) + .02;
          float f = smoothstep(w, w*.15, x)*smoothstep(0., .10, h)*(1. - smoothstep(.62 + n2*.5, .98, h)), t = f*(1.15 - h*.55) + n2*.35; if (f < .02) discard;
          vec3 c = mix(vec3(.95, .13, .008), vec3(2.5, .82, .09), smoothstep(.15, .60, t)); c = mix(c, vec3(3.2, 2.1, .75), smoothstep(.62, 1.05, t)); float k = f*min(1., vC.a*1.7); gl_FragColor = vec4(c*k, k*.55); return; }
        if (r > 1.) discard; float g = step(1.5, vS)*step(vS, 3.5), n = texture2D(uNoise, gl_PointCoord*.35 + fract(vS*7.31)).r; float k = mix((1. - r)*smoothstep(.15, .75, n + .45*(1. - r)), (1. - r)*(1. - r), g)*vC.a; vec3 cc = vC.rgb*(.75 + .5*n); if (vS > 5.5) { float m = texture2D(uNoise, gl_PointCoord*.8 + fract(vS*3.7)).r; k = smoothstep(0., .45, (1. - r)*1.25 + (m - .5)*1.1 + (n - .5)*.7 - .22)*smoothstep(0., .22, 1. - r)*vC.a; cc = vC.rgb*mix(.16, 1.5, smoothstep(.34, .70, m*.6 + n*.4 + (1. - r)*.12)); } gl_FragColor = vec4(cc, 1.); ${FOG} gl_FragColor = vec4(gl_FragColor.rgb*k, k*(1. - .85*g)); }` })); m.frustumCulled = false; m.renderOrder = 6; m.userData.sea = 'glow'; scene.add(m);
  }
  add(o) { if (this.L.length >= N) this.L.shift(); o.t = 0; o.q = R(); this.L.push(o); }
  smoke(x, y, z, dark = .3, k = 1, vx = 0, vz = 0) { const c = .62 - .58 * dark; this.add({ x: x + (R() - .5) * .3, y, z: z + (R() - .5) * .3, vx: vx * .3 + (R() - .5) * .5, vy: .9 + R() * .8, vz: vz * .3 + (R() - .5) * .5, life: 1.6 + R() * 1.6, s0: .35 * k, s1: (1.7 + R()) * k, c: [c, c, c * 1.02], a: .42 }); }
  sparks(x, y, z, n = 8, s = 4) { for (let i = 0; i < n; i++) this.add({ x, y, z, vx: (R() - .5) * s, vy: R() * s * .7, vz: (R() - .5) * s, life: .25 + R() * .35, s0: .07, s1: .03, c: [3, 1.7, .5], a: 1, g: 9, glow: 1 }); }
  spray(x, y, z, n = 10, s = 3, w = .5) { for (let i = 0; i < n; i++) this.add({ x: x + (R() - .5) * w, y, z: z + (R() - .5) * w, vx: (R() - .5) * s, vy: s * (.5 + R() * .8), vz: (R() - .5) * s, life: .6 + R() * .5, s0: .22, s1: .75, c: [.80, .86, .90], a: .5, g: 8 }); }
  // water thrown up by a hull: torn white sheets that fly with it for a moment
  sheet(x, y, z, vx, vy, vz, s = 1) { this.add({ x, y, z, vx: vx * (.7 + R() * .6), vy: vy * (.5 + R() * .8), vz: vz * (.7 + R() * .6), life: .55 + R() * .55, s0: .30 * s, s1: (1.1 + R() * .8) * s, c: [1.25, 1.30, 1.33], a: .62, g: 8.5 }); }
  fire(x, y, z, k = 1) { this.add({ x: x + (R() - .5) * .8 * k, y, z: z + (R() - .5) * .8 * k, vx: (R() - .5) * .4, vy: 1.4 + R() * 1.6, vz: (R() - .5) * .4, life: .5 + R() * .5, s0: 1.0 * k, s1: .25 * k, c: [2.6, 1.0 + R() * .4, .18], a: .8, glow: 1 }); }
  update(dt, h, fov) {
    this.u.uPx.value = h / Math.tan(fov * Math.PI / 360) / 2; let n = 0; this.L = this.L.filter((o) => (o.t += dt) < o.life); for (const o of this.L) { const k = o.t / o.life; o.vy -= (o.g || 0) * dt; const d = o.g ? 1 : Math.exp(-dt * (o.drag || .9)); o.vx *= d; o.vz *= d; if (o.drag) o.vy *= Math.exp(-dt * o.drag * .5); if (o.kind === 6) hot(o.c, k); if (o.low !== undefined) o.y = Math.max(o.y, o.low + (o.s0 + (o.s1 - o.s0) * Math.sqrt(k)) * .44);      // a cloud rolls over the ground, it is not cut off by it
      o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; this.p.set([o.x, o.y, o.z], n * 3); this.c.set([...o.c, o.a * Math.min(1, k * 8) * (1 - k)], n * 4); this.s[n * 2] = o.s0 + (o.s1 - o.s0) * Math.sqrt(k); this.s[n * 2 + 1] = (o.kind || (o.glow ? 2 : 0)) + o.q * .99; n++; }
    this.mesh.visible = n > 0; this.g.setDrawRange(0, n); for (const k of ['position', 'a', 's']) { const a = this.g.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = n > 0; }
  }
}
// loose pieces: bumpers, bits of glass, railing. They fly, bounce once or twice and stay lying for a while
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3();
export class Bits {
  constructor(scene, world, paintMat, kit) {
    this.world = world; this.L = []; const bump = new Build(); bump.c = [255, 255, 255, 0]; const P = []; for (let k = 0; k <= 8; k++) { const u = k / 8 * 2 - 1, x = u * .85, z = .28 * Math.abs(u) ** 2.4; P.push([[x, -.13, z], [x, -.10, z - .07], [x, .10, z - .08], [x, .14, z]]); } bump.loft(P, { closed: false }).loft(P, { closed: false, flip: 1 }); bump.col([.03, .03, .03], .7).box(-.4, -.06, -.085, .4, .03, -.06); const shard = new Build(); shard.col([.10, .13, .14], .05).tri([0, 0, 0], [.05, 0, .01], [.02, 0, .05]).tri([.02, 0, .05], [.05, 0, .01], [0, 0, 0]); const rail = new Build(); rail.col([.09, .10, .10], .5).bar([-1.2, .5, 0], [1.2, .5, 0], .03, .03, 5).bar([-1.2, .1, 0], [1.2, .1, 0], .025, .025, 5); for (const x of [-1, -.3, .4, 1.1]) rail.bar([x, -.5, 0], [x, .52, 0], .025, .025, 4);
    // torn off by an explosion: a burnt sheet (door, bonnet), a wheel, small twisted scraps, a rotor blade
    const B = (r) => [.020 * r, .017 * r, .015 * r], panel = new Build(); { const P = (i, j, o) => [(i - 2) * .27 * (1 - .05 * j), .07 * Math.sin(i * 1.7 + j) + .05 * Math.cos(j * 2.3) - (i === 4 ? .10 : 0) + o, (j - 1.5) * .30]; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { panel.col((i * 3 + j) % 5 ? B(1 + (i + j) % 3 * .5) : [.10, .05, .025], .8, 0); panel.quad(P(i, j, .012), P(i, j + 1, .012), P(i + 1, j + 1, .012), P(i + 1, j, .012)).quad(P(i, j, -.012), P(i + 1, j, -.012), P(i + 1, j + 1, -.012), P(i, j + 1, -.012)); } }
    const tyre = new Build(); tyre.col([.010, .010, .010], .95).lathe([[.20, -.09], [.31, -.10], [.34, -.06], [.34, .06], [.31, .10], [.20, .09]], 18).col([.07, .05, .04], .7, 1).lathe([[.001, .04], [.06, .05], [.13, .02], [.20, .08]], 14).lathe([[.20, -.08], [.13, -.02], [.001, -.04]], 14);
    const scrap = new Build(); scrap.col(B(1.4), .8).quad([-.12, 0, -.05], [-.02, .05, .07], [.13, .01, .05], [.07, -.03, -.08]).quad([.07, -.03, -.08], [.13, .01, .05], [-.02, .05, .07], [-.12, 0, -.05]).bar([-.14, .01, .02], [.16, .03, -.02], .012, .012, 4); const blade = new Build(); blade.col([.02, .02, .02], .7).box(-2.1, -.02, -.12, 1.5, .02, .12).col([.30, .17, .01], .7).box(1.5, -.02, -.12, 1.9, .02, .12);
    this.pools = { panel: new Pool(scene, panel.geo(), kit, 10, { shadow: true, receive: true }), tyre: new Pool(scene, tyre.geo(), kit, 6, { shadow: true, receive: true }), scrap: new Pool(scene, scrap.geo(), kit, 48, {}), blade: new Pool(scene, blade.geo(), kit, 4, { shadow: true }), bumper: new Pool(scene, bump.geo(), paintMat, 14, { shadow: true, receive: true }), shard: new Pool(scene, shard.geo(), kit, 90, {}), rail: new Pool(scene, rail.geo(), kit, 10, { shadow: true }) };
  }
  add(k, x, y, z, vx, vy, vz, yaw, tint = [1, 1, 1], s = 1) { const n = this.L.filter((o) => o.k === k); if (n.length >= this.pools[k].cap) this.L.splice(this.L.indexOf(n[0]), 1); this.L.push({ k, x, y, z, vx, vy, vz, a: yaw, b: 0, c: 0, wa: (R() - .5) * 5, wb: (R() - .5) * 9, wc: (R() - .5) * 7, tint, s, t: 0 }); }
  glass(x, y, z, vx, vz, n = 14) { for (let i = 0; i < n; i++) this.add('shard', x + (R() - .5) * .5, y + (R() - .5) * .2, z + (R() - .5) * .5, vx * .4 + (R() - .5) * 3, 1 + R() * 2, vz * .4 + (R() - .5) * 3, R() * 6, undefined, .6 + R()); }
  update(dt, cam) {
    for (const k in this.pools) this.pools[k].begin(); this.L = this.L.filter((o) => (o.t += dt) < 70 && Math.hypot(o.x - cam.position.x, o.z - cam.position.z) < 160);
    for (const o of this.L) { if (!o.rest) { o.vy -= 9.8 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; o.a += o.wa * dt; o.b += o.wb * dt; o.c += o.wc * dt; const g = this.world.height(o.x, o.z, o.y + .3) + (o.k === 'bumper' || o.k === 'tyre' ? .09 : o.k === 'panel' ? .05 : .015); if (o.y < g) { if (g < -2.35) { o.t = 99; continue; } o.y = g; if (Math.abs(o.vy) < 1.2) { o.rest = 1; o.b = o.k === 'bumper' ? Math.PI / 2 : o.k === 'rail' ? Math.PI / 2 - .06 : 0; o.c = 0; } else { o.vy *= -.35; o.vx *= .5; o.vz *= .5; o.wb *= .4; o.wc *= .4; } } }
      M.compose(V.set(o.x, o.y, o.z), Q.setFromEuler(E.set(o.b, o.a, o.c, 'YXZ')), S.setScalar(o.s)); this.pools[o.k].put(M.elements, 0, ...o.tint, 0); }
    for (const k in this.pools) this.pools[k].end();
  }
}
// what tyres leave on the road: strips that darken whatever lies under them and fade after a while. One draw call, the oldest ones are used again
const MK = 1400;
export class Marks {
  constructor(scene, world) {
    this.world = world; this.n = 0; this.last = new Map(); const g = this.g = new THREE.BufferGeometry(), I = new Uint16Array(MK * 6); this.p = new Float32Array(MK * 12); this.a = new Float32Array(MK * 12); for (let i = 0; i < MK; i++) I.set([0, 1, 2, 2, 1, 3].map((v) => v + i * 4), i * 6); g.setIndex(new THREE.BufferAttribute(I, 1)); for (const [n, a] of [['position', this.p], ['a', this.a]]) g.setAttribute(n, new THREE.BufferAttribute(a, 3).setUsage(THREE.DynamicDrawUsage)); for (let i = 1; i < this.a.length; i += 3) this.a[i] = -1e3;
    const m = this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, uniforms: shared, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6,
      vertexShader: 'attribute vec3 a; varying vec3 vA, vP; uniform float uTime; void main(){ vA = vec3(a.x, a.y, a.z); vP = position; gl_Position = projectionMatrix*viewMatrix*vec4(position, 1.); }',
      fragmentShader: 'varying vec3 vA, vP; uniform float uTime; uniform sampler2D uNoise; void main(){ float t = uTime - vA.y, e = 1. - pow(abs(vA.z), 6.), n = texture2D(uNoise, vP.xz*1.7).r, rib = .8 + .2*smoothstep(.1, .3, abs(fract(vA.z*2.5) - .5)); float k = vA.x*e*rib*(.55 + .75*n)*(1. - smoothstep(35., 60., t))*(1. - smoothstep(60., 110., distance(vP, cameraPosition))); if (k < .01) discard; gl_FragColor = vec4(vec3(1. - .72*min(k, 1.)), 1.); }' })); m.frustumCulled = false; m.renderOrder = 1; m.visible = false; scene.add(m);
  }
  // key: whose wheel, w: width, k: how dark
  put(key, x, z, y, w, k, t) {
    const o = this.last.get(key), h = this.world.height(x, z, y + .3) + .014; if (!(k > .04)) { if (o) this.last.delete(key); return; } if (!o || t - o.t > .4 || Math.hypot(o.x - x, o.z - z) > 4 || Math.abs(o.h - h) > .4) { this.last.set(key, { x, z, h, t, k: 0 }); return; } const dx = x - o.x, dz = z - o.z, l = Math.hypot(dx, dz); if (l < .3) return;
    const nx = -dz / l * w / 2, nz = dx / l * w / 2, i = this.n++ % MK, P = o.e || [o.x - nx, o.z - nz, o.x + nx, o.z + nz], e = [x - nx, z - nz, x + nx, z + nz]; this.p.set([P[0], o.h, P[1], P[2], o.h, P[3], e[0], h, e[1], e[2], h, e[3]], i * 12); this.a.set([o.k, t, -1, o.k, t, 1, k, t, -1, k, t, 1], i * 12); for (const n of ['position', 'a']) { const A = this.g.attributes[n]; A.addUpdateRange(i * 12, 12); A.needsUpdate = true; } this.at = t; this.mesh.visible = true; this.last.set(key, { x, z, h, t, k, e });
  }
  update(t) { if (this.mesh.visible && t - this.at > 60) this.mesh.visible = false; }
}
// pushes the corners round a point inwards and crumples them. p: local point, d: direction into the body, returns how much was moved
export function dent(g, px, py, pz, dx, dz, depth, reach) {
  const p = g.attributes.position, k = g.attributes._d; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), q = Math.hypot(x - px, (y - py) * .8, z - pz) / reach; if (q >= 1) continue; const f = (1 - q * q) ** 1.5, n = .65 + .35 * Math.sin(x * 17 + y * 23) * Math.cos(z * 19 - y * 13), m = depth * f * n; p.setXYZ(i, x + dx * m, y - m * .12 * Math.sin(x * 9 + z * 7), z + dz * m); k.setX(i, Math.max(k.getX(i), Math.min(1, k.getX(i) + f * (.35 + depth * 2.2)))); }
  const n = g.attributes.normal, old = n.array.slice(); g.computeVertexNormals(); for (let i = 0; i < n.count; i++) if (!k.getX(i)) for (let q = 0; q < 3; q++) n.array[i * 3 + q] = old[i * 3 + q]; p.needsUpdate = k.needsUpdate = n.needsUpdate = true;
}
export function cloned(g) { const o = new THREE.BufferGeometry(); for (const n of ['position', 'color', 'uv']) { const a = g.attributes[n]; o.setAttribute(n, a.clone()); } const n = g.attributes.normal, f = new Float32Array(n.count * 3); for (let i = 0; i < n.count; i++) { f[i * 3] = n.getX(i); f[i * 3 + 1] = n.getY(i); f[i * 3 + 2] = n.getZ(i); } o.setAttribute('normal', new THREE.BufferAttribute(f, 3)); o.setAttribute('_d', new THREE.BufferAttribute(new Float32Array(n.count), 1)); if (g.attributes._p) o.setAttribute('_p', g.attributes._p); o.setIndex(g.index); return o; }
