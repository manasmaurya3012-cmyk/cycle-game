// What the player sees of himself through his own eyes when he fights: two arms, and the leg that kicks. They are the same skin, sleeves and watch as on the body, but on bones of their own that hang from the camera.
// The body itself stays unseen there (only its shadow is left), so nobody ever looks into his own collar, whichever way he bends or looks. Drawn before everything else that is near: no wall, seat or door cuts through them.
import * as THREE from 'three';
import { K, Pose } from './hero.js';
import { ease } from './physics.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, hump = (x) => Math.sin(Math.PI * clamp(x)), ONE = new THREE.Quaternion();
export const LAYER = 3;          // only the player's own camera looks at it: no mirror, no screen in the stadium
const ARM = /^(uarm|farm|ftw|hand|f[abc]|t[ab])[LR]$/, LEG = (s) => new RegExp(`^(thigh|shin|foot|toe)${s}$`), WEAR = { arm: ['limbs', 'top', 'jacket', 'dress', 'wrist'], leg: ['limbs', 'low', 'shoes', 'dress'] };
// metres from the eye: out to the side, up, ahead; then where the fingers' roots point and where the little finger's side lies
const READY = { L: [.150, -.215, .40, [-.22, .62, .75], [-.25, -.5, .8]], R: [.165, -.235, .355, [-.22, .62, .75], [-.25, -.5, .8]] }, GUARD = { L: [.100, -.165, .330, [-.18, .93, .32], [-.30, -.12, .95]], R: [.100, -.178, .305, [-.18, .93, .32], [-.30, -.12, .95]] };
const JAB = [.02, -.135, .56, [-.06, .26, 1], [1, -.12, 0]], HOOK = [-.02, -.12, .43, [-.93, .05, .36], [.3, -.12, .95]], NEAR = [.025, -.14, .46, [-.06, .26, 1], [1, -.12, 0]];
export class Arms {
  constructor(scene, hero, on) {
    this.hero = hero; this.on = on; this.H = Object.create(hero); this.H.p = new Pose(hero.names.length); this.H.fist = { L: 1, R: 1 }; this.root = new THREE.Group(); this.root.matrixAutoUpdate = false; this.root.visible = false; scene.add(this.root); this.b = {}; for (const n in hero.b) this.b[n] = new THREE.Bone(); hero.names.forEach((n, i) => { const p = hero.par[i]; (p < 0 ? this.root : this.b[hero.names[p]]).add(this.b[n]); }); for (const s of ['L', 'R']) this.b['farm' + s].add(this.b['ftw' + s]);
    this.sks = new Map(); this.parts = []; this.up = this.t = this.dip = this.time = 0; this.M = new THREE.Matrix4(); hero.dressed = () => this.wear();
  }
  wear() {
    const h = this.hero, c = h.who; for (const o of this.parts) { o.removeFromParent(); for (const k in o.geometry.attributes) o.geometry.deleteAttribute(k); /* they belong to the body */ o.geometry.dispose(); } this.parts = []; if (!c) return;
    for (const n in this.b) this.b[n].position.copy(n === 'hips' ? h.J.hips : h.b[n].position); let sk = this.sks.get(c); if (!sk) this.sks.set(c, sk = new THREE.Skeleton(c.rig.map(([n]) => this.b[n]), c.rig.map(([n]) => new THREE.Matrix4().makeTranslation(-h.J[n].x, -h.J[n].y, -h.J[n].z))));
    const cut = (g, re) => {      // the triangles that hang on these bones
      const on = c.rig.map(([n]) => re.test(n)), B = g.attributes.skinIndex.array, W = g.attributes.skinWeight.array, n = B.length / 4, k = new Uint8Array(n), I = g.index.array, out = []; for (let i = 0; i < n; i++) { let w = 0; for (let j = i * 4; j < i * 4 + 4; j++) if (on[B[j]]) w += W[j]; k[i] = w > 127; } for (let t = 0; t < I.length; t += 3) if (k[I[t]] && k[I[t + 1]] && k[I[t + 2]]) out.push(I[t], I[t + 1], I[t + 2]); return out;
    };
    for (const [kind, re] of [['arm', ARM], ['L', LEG('L')], ['R', LEG('R')]]) for (const o of h.parts) {
      const part = o.userData.part; if (o.userData.held || !WEAR[kind === 'arm' ? 'arm' : 'leg'].includes(part)) continue; const I = cut(o.geometry, re); if (!I.length) continue; const g = new THREE.BufferGeometry(); for (const k in o.geometry.attributes) g.setAttribute(k, o.geometry.attributes[k]); g.setIndex(new THREE.BufferAttribute(new Uint16Array(I), 1)); g.boundingSphere = o.geometry.boundingSphere;
      const m = new THREE.SkinnedMesh(g, o.userData.mat); m.bind(sk, new THREE.Matrix4()); m.frustumCulled = false; m.boundingSphere = g.boundingSphere; m.layers.set(LAYER); m.receiveShadow = true; m.userData.kind = kind; m.renderOrder = o.renderOrder; this.root.add(m); this.parts.push(m);
    }
  }
  // F: the fight. see: the picture is the player's own eyes just now
  update(dt, F, see) {
    const S = F.seat, a = S.a, A = F.atk, D = F.dodge, go = A || D || F.bw > .01 || S.on || F.hit; this.time += dt; this.t = go ? 1.2 : Math.max(0, this.t - dt); const want = see && (go || this.t > 0 || F.w > .5);
    if (!see) this.up = this.t = 0; else { if (want && this.up < .55 && go) this.up = .55; this.up = ease(this.up, want ? 1 : 0, want ? 16 : 7, dt); } const on = this.root.visible = this.up > .02 && this.parts.length > 0; this.on.value = on ? 1 : 0; const low = a?.k === 'duck' ? sm(0, .18, a.t) * (1 - sm(.45, a.T, a.t)) : 0, dk = D ? hump(D.t / .42) : 0; this.dip = see ? .27 * dk + .17 * low : 0; if (!on) return;
    const h = this.H, p = h.p, L = {}, g = p.g, blow = A && A.k !== 'kick' ? A : a?.k === 'punch' ? a : null, kick = A?.k === 'kick' ? A : a?.k === 'kick' ? a : null, q = blow || kick, out = q ? sm(q.hit * .35, q.hit, q.t) * (1 - sm(q.hit + .05, q.T, q.t)) : 0, b = Math.max(F.bw, S.b, dk * .9, low * .9), side = q ? q.s === 'L' ? -1 : 1 : 0, back = blow ? hump(q.t / (q.hit * .9)) * (1 - out) : 0;
    const y0 = h.E.crown.y - .115, eye = this.eye = V(0, y0, h.E.crown.z + .055), hurt = F.hit ? hump(1 - F.hit / .34) : 0, drop = (1 - this.up) * .36 + .03 * hurt; p.hip.copy(h.J.hips); p.hip.z += .05 * out; h.torso(p, ONE, .06 + .10 * out - (kick ? .12 * out : 0), side * (blow ? .55 * out - .22 * back : 0), 0);
    for (const s of ['L', 'R']) {
      const sx = h.L[s].sx, R = READY[s], G = GUARD[s], w = V(...R), f = V(...R[3]), k = V(...R[4]), mix = (T, u) => { w.lerp(V(...T), u); f.lerp(V(...T[3]), u).normalize(); k.lerp(V(...T[4]), u).normalize(); }; let hook = 0; if (b > .01) mix(G, b);
      if (blow && s === blow.s) { w.z -= .07 * back; w.y -= .02 * back; const T = blow.k === 'hook' ? HOOK : a && S.kind === 'near' ? NEAR : JAB; if (T === HOOK) { hook = out; w.x += .10 * hump(q.t / q.hit) * (1 - out); } mix(T, out); } else if (blow) { w.z -= .05 * out; w.y -= .02 * out; } if (kick) { w.x += .05 * out; w.y -= .07 * out; w.z -= .05 * out; }
      w.x += side * -.012 * out + .02 * hurt * (F.hs || 1) * sx; w.y += Math.sin(this.time * 2.1 + (sx > 0 ? 0 : .8)) * .0035 - drop; w.z -= .05 * hurt;
      const W = V(sx * w.x / K, w.y / K, w.z / K).add(eye), sh = h.at(p, 'uarm' + s, V()), far = (h.L[s].u + h.L[s].f) * .985, d = W.clone().sub(sh), l = d.length(); if (l > far) W.copy(sh).addScaledVector(d, far / l); const pole = V(sx * (.55 + .5 * hook), -.85 + .75 * hook, -.25).normalize(); h.armTo(p, s, W, h.gripQ(s, V(sx * f.x, f.y, f.z).normalize(), V(sx * k.x, k.y, k.z)), pole, 1);
    }
    const lift = kick ? sm(0, kick.hit * .6, kick.t) * (1 - sm(kick.hit + .10, kick.T, kick.t)) : 0; if (kick) { const s = kick.s, sx = h.L[s].sx, an = V(sx * .11, -1.15, .22).lerp(V(sx * .10, -.80, .34), lift).lerp(V(sx * .05, S.kind === 'near' && a ? -.42 : -.335, .80), out).divideScalar(K).add(eye); h.legTo(p, s, an, .25 + .75 * Math.max(lift * .5, out), sx * .05, V(sx * .10, .8, 1), .25 + .75 * out); }
    for (const o of this.parts) o.visible = o.userData.kind === 'arm' || !!kick && lift > .03 && o.userData.kind === kick.s; this.hero.bend(this.b, p); this.hero.close(1, 1);
  }
  // right before the picture is drawn: where the camera is now
  place(cam) { if (!this.root.visible) return; cam.layers.enable(LAYER); cam.updateMatrixWorld(); const e = this.eye; this.M.makeRotationY(Math.PI).scale(V(K, K, K)).multiply(new THREE.Matrix4().makeTranslation(-e.x, -e.y, -e.z)); this.root.matrix.multiplyMatrices(cam.matrixWorld, this.M); this.root.matrixWorldNeedsUpdate = true; }
}
