// The ticket desk of the airport: one ticket for one flight at one time. It costs coins, opens the gate of that flight only, and is gone when the aeroplane has left, with or without its owner.
import { FLIGHTS, GATES, PORT, BR0, SHUT, until, clock } from './airfield.js';
const R = Math.random, PRICE = [60, 70, 80, 90, 90, 75], SELL = 40, num = (n) => Math.round(n).toLocaleString('en-US');      // SELL: seconds before departure when the desk stops selling a flight: nobody could reach the gate any more
FLIGHTS.forEach((f, i) => { f.price = PRICE[i]; });
export class Desk {
  constructor(F) { this.F = F; this.G = F.G; this.s = null; this.said = {}; }
  // what is in the pocket: { n: number of the flight, seat }. Kept with the saved game
  get tk() { return this.G.game?.s?.ticket || null; }
  get f() { const t = this.tk; return t ? FLIGHTS.find((f) => f.n === t.n) || null : null; }
  plane(f) { const p = this.F.planes[f.plane]; return p.f === f && p.t !== null ? p : null; }
  // seconds until a flight leaves
  left(f) { const p = this.plane(f); return p && p.t < 0 ? -p.t : until(this.G.sky.hour, f.h); }
  // may the owner of the pocket go aboard this aeroplane now?
  ok(p) { return !!p.f && this.f === p.f && p.t !== null && p.t < 0; }
  text(f, seat) { return `Leaves ${clock(f.h)}  ·  Gate A${f.gate + 1}${seat ? `  ·  Seat ${seat}` : ''}`; }
  // the list at the desk: what one has, what it costs
  open() {
    const G = this.G, ui = G.ui, f = this.f, t = this.tk; if (f) { ui.list('Your ticket', [[`${f.n}   ${f.name}`, this.text(f, t.seat)], ['You already have a ticket', 'It is for this flight only. When the aeroplane has left, the ticket is gone']]); return; }
    const L = FLIGHTS.map((f) => [this.left(f), f]).filter(([s, f]) => s > SELL && !(this.F.planes[f.plane].f === f && this.F.planes[f.plane].t >= 0)).sort((a, b) => a[0] - b[0]).slice(0, 4);
    ui.list('Harbor Air tickets', [[`You have ¤${num(G.game.s.money)}`, 'One ticket is for one flight'], ...L.map(([, f]) => [`${f.n}   ${f.name}`, `${this.text(f)}  ·  Price ¤${f.price}`, `Buy ¤${f.price}`, () => { ui.close(); this.buy(f); }, G.game.s.money >= f.price])]);
  }
  buy(f) {
    const G = this.G, g = G.game; if (this.tk) { G.say(`You already have a ticket for ${this.f?.n || 'a flight'}`, 3200); return false; } if (g.s.money < f.price) { G.say(`Not enough coins. The ticket costs ¤${f.price}, you have ¤${num(g.s.money)}`, 4600, 'bad'); G.sound.beep?.(0); return false; } if (this.left(f) < SHUT + 4) { G.say(`${f.n} is closing its doors. Too late for a ticket`, 3600, 'bad'); return false; }
    g.earn(-f.price, 'for the ticket'); g.s.ticket = { n: f.n, seat: `${7 + (R() * 15 | 0)}${R() < .5 ? 'A' : 'K'}` }; this.said = {}; G.sound.coin?.(); G.ui.title(`${f.n}  ·  ${clock(f.h)}`, `Gate A${f.gate + 1}, seat ${g.s.ticket.seat}. The aeroplane will not wait`); g.save(); return true;
  }
  lose(why) { const f = this.f, G = this.G; if (G.game.s.ticket) { G.game.s.ticket = null; G.game.save(); } if (why && f) { G.ui.title('Flight missed', `${f.n} left at ${clock(f.h)}. The ticket is lost, buy a new one`); G.S_.speak?.(`Flight ${f.n} has left.`); } }
  // every step: is the flight still to come, on its way out, or gone?
  update(me) {
    const G = this.G, g = G.game; if (!g?.s) return; const h = G.sky.hour; if (g.s !== this.s) { this.s = g.s; this.h = h; this.said = {}; } const h0 = this.h ?? h; this.h = h; const f = this.f; if (!f) { if (this.tk) g.s.ticket = null; return; }
    // the clock went past the hour of departure, a little or in a jump (sleep, hospital, police)
    const p = this.plane(f), d = ((h - h0) % 24 + 24) % 24, past = d < 12 && d > 0 && ((f.h - h0) % 24 + 24) % 24 <= d && !(p && p.t < 0), aboard = me?.cabin?.air && me.cabin.p === p; if (p && p.t >= 0 || past) { this.lose(!aboard); return; }
    if (!p) return; const say = (k, T, t, kind) => { if (p.t > T && !this.said[k]) { this.said[k] = 1; if (!aboard) G.say(t, 4600, kind); } }; say('go', -92, `${f.n} is boarding now. Go to gate A${f.gate + 1}`, 'place'); say('hurry', -34, `Hurry! ${f.n} leaves in half a minute`, 'bad'); say('shut', -SHUT, `The doors of ${f.n} are closed`, 'bad');
  }
  // line on the screen for whoever holds a ticket
  line() { const t = this.tk, f = this.f; return f && !this.G.me.cabin?.air ? `${t.n}  ·  ${clock(f.h)}  ·  Gate A${f.gate + 1}` : ''; }
  // the gate in the lounge: through it goes only who has the ticket of the flight that is boarding; out of it everybody
  gate(me) {
    const y = -me.z; if (y < BR0 - 1.6 || y > BR0 + 3 || me.y > 1.4) { if (y < BR0 - 1.6 || y > BR0 + 3) this.from = y > BR0 ? 1 : 0; return; } const i = GATES.findIndex((g) => Math.abs(g + PORT - me.x) < 2.2); if (i < 0) return; if (y < BR0 - .5) { this.from = 0; return; } if (y > BR0 + 1) { this.from = 1; return; } if (this.from) return;
    const p = this.F.planes.find((q) => q.g === i); if (p && this.ok(p) && p.gateOpen) return; me.z = me.gz = -(BR0 - .5); me.vz = Math.max(0, me.vz || 0); if (this.F.t < (this.hush || 0)) return; this.hush = this.F.t + 4; const f = this.f; this.G.say(!f ? 'You need a ticket. Buy one at the check-in desk' : f.gate !== i ? `Wrong gate. ${f.n} leaves from gate A${f.gate + 1}` : p?.f === f && p.t > -SHUT - 2 ? `Too late, the doors of ${f.n} are closed` : `${f.n} is not boarding yet. It leaves at ${clock(f.h)}`, 3600, f ? '' : 'bad');
  }
}
