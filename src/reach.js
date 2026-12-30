// Who can be hit, and does the blow get there? One place for the whole game: streets, stalls, benches, stadium, metro, trains, airport, aeroplanes.
// Whoever is drawn is told to this register by the drawing itself (folk.put, squad.put, the seats of the stadium: folk.meet), so nobody who can be seen is ever forgotten,
// whatever part of the game he belongs to and however far off he was a moment ago. The place he belongs to only says how he is handed over (own.take).
import { wrap } from './physics.js';
const D = Math.hypot, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
// f: how far the fist or foot goes in front of the body's middle, w: how far to the side it still meets somebody, h: at which height it travels
export const BLOW = { jab: { f: .72, w: .32, h: 1.40 }, cross: { f: .74, w: .32, h: 1.40 }, hook: { f: .66, w: .44, h: 1.40 }, kick: { f: .86, w: .34, h: .98 }, seatpunch: { f: .72, w: .42, h: 1.02 }, seatkick: { f: .96, w: .40, h: .60 } };
const BODY = .27;      // from the middle of a person to where the knuckles land
// how high something solid is, seen from feet at height y
const tip = (s, y) => s.rim ? y + 1.1 : s.shape ? (s.y || 0) + .95 : s.yaw !== undefined ? (s.y || 0) + 1.7 : s.hi ?? s.h ?? s.top ?? 1e9;
export class Reach {
  constructor(folk, world, actors, me) { Object.assign(this, { folk, world, actors, me }); this.fresh = null; this.split = []; }
  // everybody there is: fn(person, the place he belongs to or null, x, y, z, where he was drawn)
  each(fn) {
    this.fresh?.(); for (const a of this.actors.list.slice()) if (!a.gone) fn(a, null, a.x, a.y, a.z, null);
    const F = this.folk; for (let i = 0; i < F.metN; i++) { const m = F.met[i], p = m.p; if (p.gone || p.hid) continue; if (m.live) fn(p, m.own, p.x, p.y, p.z, m); else fn(p, m.own, m.x, m.y, m.z, m); }
  }
  // where he is now, after another step
  track(b) { if (!b) return null; if (b.woke) { if (b.woke.gone) return null; b.x = b.woke.x; b.y = b.woke.y; b.z = b.woke.z; return b; } if (!b.own) { if (b.p.gone) return null; b.x = b.p.x; b.y = b.p.y; b.z = b.p.z; return b; } let r = null; const F = this.folk; for (let i = 0; i < F.metN; i++) { const m = F.met[i]; if (m.p !== b.p || m.p.gone || m.p.hid) continue; r = b; b.x = m.live ? m.p.x : m.x; b.y = m.live ? m.p.y : m.y; b.z = m.live ? m.p.z : m.z; } return r; }
  up(p) { return p.st !== 'down' && p.st !== 'rise'; }
  // whoever is nearest in front (towards a0) and can be got at from here
  aim(a0, max) {
    const m = this.me, L = []; this.each((p, own, x, y, z, r) => { if (!this.up(p)) return; const dx = x - m.x, dz = z - m.z, d = D(dx, dz); if (d > max || y - m.y > 1 || m.y - y > .9) return; const a = Math.abs(wrap(Math.atan2(-dx, -dz) - a0)); if (a > 1.5) return; L.push({ p, own, x, y, z, r, s: d + a * .7 - (p.st === 'fight' ? .8 : 0) }); });
    L.sort((a, b) => a.s - b.s); return L.find((b) => this.open(b.x, b.y, b.z, 1.3)) || null;
  }
  // the fist or foot is out: whom does it touch? first: whoever the blow was meant for
  blow(kind, first, yaw = this.me.yaw) {
    const m = this.me, B = BLOW[kind], s = Math.sin(yaw), c = Math.cos(yaw); let best = null, n = 1e9; this.each((p, own, x, y, z, r) => { if (!this.up(p) || y - m.y > 1 || m.y - y > .9) return; const dx = x - m.x, dz = z - m.z, f = -(dx * s + dz * c), l = Math.abs(dx * c - dz * s); if (f < -.05 || f > B.f + BODY || l > B.w) return; const q = D(f, l) - (first && first.p === p ? 2 : 0); if (q < n && this.open(x, y, z, B.h)) { n = q; best = { p, own, x, y, z, r }; } }); return best;
  }
  // beside or behind the seat in front: an arm's length all round
  beside(max) { const m = this.me, s = Math.sin(m.yaw), c = Math.cos(m.yaw); let b = null, n = max; this.each((p, own, x, y, z, r) => { if (!this.up(p) || Math.abs(y - m.y) > 1) return; const dx = x - m.x, dz = z - m.z, l = dx * c - dz * s, f = -(dx * s + dz * c), d = D(l, f); if (d >= n || f < -.45 || f > .5 && Math.abs(l) < .5 || !this.open(x, y, z, 1.02)) return; n = d; b = { p, own, x, y, z, r }; }); return b; }
  // nothing between the player and that spot at the height h of the blow? Walls, shut doors, windows, vehicles stop it, a low fence or a bench does not
  open(x, y, z, h) {
    const m = this.me, W = this.world, dx = x - m.x, dz = z - m.z, d = D(dx, dz); for (const f of this.split) if (f(m, x, y, z)) return false; if (d < .3) return true; const at = { y: Math.max(m.y, Math.min(m.y, y) + .05) }, Y = m.y + h, o = {};
    const stops = (s) => { if (s.kind === 'person' || s.kind === 'player' || s.ghost) return false; const car = s.yaw !== undefined && s.hx !== undefined; if (!car && tip(s, m.y) < Y) return false; if ((s.lo ?? -1e9) > Y) return false; if (s.kind === 'wall' || car) return true; /* the bench he sits on, the counter he leans on */ return W.gap(s, x, z, 0, o) > .02 && W.gap(s, m.x, m.z, 0, o) > .02; };
    for (let q = .12; q < d - .10; q += .07) if (W.hit(m.x + dx * q / d, m.z + dz * q / d, .02, at, stops)) return false; return true;
  }
  // somebody who sees or hears it, not counting one
  witness(x, z, r, not) { let w = null; this.each((p, own, X, y, Z) => { if (!w && p !== not && p.role !== 'cop' && p.st !== 'down' && Math.abs(y - (this.me.y || 0)) < 6 && D(X - x, Z - z) < r) w = p; }); return w; }
  near(x, z, r, fn) { const L = []; this.each((p, own, X, y, Z, q) => { if (D(X - x, Z - z) < r) L.push({ p, own, x: X, y, z: Z, r: q }); }); L.forEach(fn); }
}
// whoever belongs to no place of his own: he is not drawn any more while his full person is about, and comes back later, unseen
export const LOOSE = { take(p, b) { const m = b.r || b; p.hid = { who: null }; return { k: p.k, hue: p.hue || 0, sc: p.sc || 1, x: b.x, y: b.y, z: b.z, yaw: m.yaw || 0, pal: p.pal ?? p.kit, from: p.hid }; } };
void clamp;
