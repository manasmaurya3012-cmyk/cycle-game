// Punch, kick, guard and duck where one cannot step about: at the wheel, on two wheels, on a seat, in the water, in a jump. Only the body moves. Steering, speed and seat know nothing of it.
import * as THREE from 'three';
import { K } from './hero.js';
import { ease } from './physics.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, turn = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ')), ONE = new THREE.Quaternion();
const T = { punch: { hit: .17, T: .46, d: 10 }, kick: { hit: .25, T: .62, d: 16 }, duck: { hit: .2, T: .75 } }, FINGERS = ['fa', 'fb', 'fc', 'ta', 'tb'], UP = ['spine', 'chest', 'clavL', 'clavR', 'neck', 'head'];
// metres from the shoulder (or the hip) for the left side: across, up, ahead. bike: out to the side; cab: short, there is a windscreen; seat: straight ahead; near: a seat with another one in front of it
const FIST = { bike: [.46, .00, .36], cab: [-.10, .04, .46], seat: [-.06, .02, .56], near: [-.08, .02, .40], swim: [-.05, .10, .56] }, FOOT = { bike: [.62, -.30, .20], seat: [.0, -.02, .82], swim: [.02, -.34, .72] };
export class SeatMoves {
  constructor(fight) { this.fight = fight; this.a = null; this.b = 0; this.n = 0; this.kind = ''; this.hold = false; }
  get on() { return !!this.a || this.b > .01; }
  // where: one of the keys above. Too early after the last one: it comes next
  go(k, where, body) {
    if (this.a && this.a.t < this.a.T * .7) { this.next = k; return; } this.next = null; const F = this.fight, side = where === 'bike' ? this.find(body, 1.75) : null; this.kind = where;
    // on two wheels towards whoever is there, otherwise by turns; at the wheel one hand always stays on it
    const s = side ? side.s : this.n++ % 2 ? 'R' : 'L'; this.a = { k, t: 0, ...T[k], s: where === 'cab' ? k === 'kick' ? 'L' : 'R' : s }; F.sounds.push('swing');
  }
  // the nearest person beside the machine (or in front of the seat)
  find(b, max) {
    const F = this.fight, ahead = this.kind === 'seat'; let best = null, m = 1e9; const s = Math.sin(b.yaw), c = Math.cos(b.yaw), see = (p, own) => { if (p.gone || p.st === 'down' || p.st === 'rise' || p.role === 'npc' && !p.foe || Math.abs((p.y || 0) - (b.y || 0)) > 1.3) return; const dx = p.x - b.x, dz = p.z - b.z, l = -(dx * c - dz * s), f = -(dx * s + dz * c), d = Math.hypot(l, f); if (d > max || (ahead ? f < .1 || Math.abs(l) > .7 : Math.abs(f) > 1.1) || d > m) return; m = d; best = { p, own, s: l > 0 ? 'L' : 'R', dx: dx / (d || 1), dz: dz / (d || 1) }; };
    for (const a of F.actors.list) see(a, null); for (const q of F.crowds()) for (const p of q.list) if (p.on || p.mesh) see(p, q); return best;
  }
  stop() { this.a = this.next = null; this.b = 0; this.hold = false; }
  update(dt, body) {
    this.b = ease(this.b, this.hold ? 1 : 0, 16, dt); if (this.b < .01 && !this.hold) this.b = 0; const A = this.a; if (!A) return; A.t += dt;
    if (!A.done && A.t >= A.hit) {
      if (this.kind === 'cab') { A.done = 1; if (A.k !== 'duck') this.fight.sounds.push('blocked'); } // fist on the dashboard, foot on the floor
      else if (this.kind === 'near' || this.kind === 'swim' || A.k === 'duck') { A.done = 1; if (this.kind === 'swim') this.splash = true; }
      else { const q = this.find(body, A.k === 'kick' ? 1.75 : 1.55); if (q && (this.kind === 'seat' || q.s === A.s)) { A.done = 1; this.fight.strikeAt(q, A.d, q.dx, q.dz, A.k); } else if (A.t > A.hit + .14) A.done = 1; }
    }
    if (A.t > A.T) { this.a = null; if (this.next) this.go(this.next, this.kind, body); }
  }
  // laid over the pose the hero has at the wheel, on the saddle, on the seat
  over(h) {
    const A = this.a, b = this.b; if (!A && !b) return; const p = h.p, g = p.g, I = h.I, W = this.kind, bike = W === 'bike', cab = W === 'cab';
    const out = A && A.k !== 'duck' ? sm(A.hit * .3, A.hit, A.t) * (1 - sm(A.hit + .07, A.T, A.t)) : 0, low = A?.k === 'duck' ? sm(0, .18, A.t) * (1 - sm(.45, A.T, A.t)) : 0, sx = A ? h.L[A.s].sx : 1, fist = A?.k === 'punch' ? out : 0, kick = A?.k === 'kick' ? out : 0, keep = {};
    // the hands stay where they are while the back bends; only the one that strikes or guards lets go
    for (const s of ['L', 'R']) { const a = h.at(p, 'uarm' + s, V()), e = h.at(p, 'farm' + s, V()), w = h.at(p, 'hand' + s, V()); keep[s] = { w, q: g[I['hand' + s]].clone(), pole: e.sub(a.add(w).multiplyScalar(.5)).normalize(), f: FINGERS.map((n) => g[I[n + s]].clone()) }; }
    const free = W === 'seat' || W === 'near' || W === 'swim', back = turn((cab ? .06 : .10) * fist - .16 * kick * (cab ? .4 : 1) + (bike ? .42 : cab ? .16 : .55) * low + .10 * b, (bike ? .30 : -.34) * sx * fist, (bike ? -.16 * sx * fist + .14 * sx * kick : 0) + (cab ? .42 : 0) * low), half = ONE.clone().slerp(back, .5), nod = turn((bike ? -.30 : .12) * low + .06 * b, (bike ? .5 : .24) * sx * Math.max(fist, bike ? kick : 0), 0);
    for (const n of UP) g[I[n]].premultiply(n === 'spine' ? half : back); g[I.head].premultiply(nod);
    for (const s of ['L', 'R']) {
      const k = keep[s], L = h.L[s], q = k.w.clone(), r = k.q.clone(), pole = k.pole.clone(), sh = h.at(p, 'uarm' + s, V()); let shut = 0;
      if (A && s === A.s && fist) { const o = FIST[W] || FIST.seat; q.lerp(V(sh.x + L.sx * o[0] / K, sh.y + o[1] / K, sh.z + o[2] / K), fist); const n = Math.hypot(o[0], o[2]); r.slerp(h.gripQ(s, V(L.sx * o[0] / n, 0, o[2] / n), V(L.sx * o[2] / n, 0, -o[0] / n)), fist); pole.lerp(V(L.sx * .5, -.8, -.3).normalize(), fist).normalize(); shut = fist; }
      const up = s === 'L' || free ? b : 0; if (up) { q.lerp(V(sh.x - L.sx * .10 / K, sh.y + .10 / K, sh.z + (cab ? .38 : .30) / K), up); r.slerp(h.gripQ(s, V(-L.sx * .10, 1, .12).normalize(), V(L.sx * .9, 0, .4).normalize()), up); pole.lerp(V(L.sx * .6, -.8, .1).normalize(), up).normalize(); shut = Math.max(shut, up); }
      h.armTo(p, s, q, r, pole, 1.3); const held = r.clone().multiply(k.q.clone().invert()); FINGERS.forEach((n, i) => { const d = g[I[n + s]]; d.copy(held.clone().multiply(k.f[i]).slerp(d.clone(), shut)); });
    }
    if (kick) {
      const s = A.s, L = h.L[s], hip = h.at(p, 'thigh' + s, V()), an = h.at(p, 'foot' + s, V()), kn = h.at(p, 'shin' + s, V()), pole = kn.sub(hip.clone().add(an).multiplyScalar(.5)).normalize(), e = new THREE.Euler().setFromQuaternion(g[I['foot' + s]], 'YXZ'), o = FOOT[W], lift = Math.sin(Math.PI * clamp(A.t / (A.hit * 1.6)));
      if (o) an.lerp(V(hip.x + L.sx * o[0] / K, hip.y + o[1] / K, hip.z + o[2] / K), kick); else { an.y += .10 * lift / K; an.z += (.10 * kick - .06 * lift) / K; }
      if (bike) pole.lerp(V(L.sx * .3, .7, .7).normalize(), kick).normalize(); const pitch = -e.x + (o ? .55 : .15) * kick; h.legTo(p, s, an, pitch, e.y + (bike ? L.sx * .7 * kick : 0), pole, pitch);
    }
  }
}
