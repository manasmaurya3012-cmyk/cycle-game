// The wardrobe: tabs, pictures of every piece, colours. A tap tries a piece on at once; what is not owned yet is bought with the button below.
import { el, btn, put, more } from './flat.js';
import { ITEMS, SLOTS, HAIR, HAIRS, HAIRN, BEARD, PEOPLE, TINT, lookOf } from './wardrobe.js';
const hex = (c) => `rgb(${c.map((v) => Math.round(v * 255)).join()})`, ART = new URL('../assets/ui/', import.meta.url).href, MUST = new Set(['top', 'low', 'shoes']);
// where the picture of a piece is in assets/ui/pieces_m.webp and pieces_f.webp: ten in a row, in this order
export const PICS = Object.fromEntries(['m', 'f'].map((k) => [k, [...Object.keys(ITEMS).filter((n) => !(ITEMS[n].w && k === 'm')), ...Object.keys(HAIR[k]).map((n) => 'h_' + n), ...(k === 'm' ? Object.keys(BEARD).map((n) => 'h_' + n) : [])]])), COLS = 10;
export const SETS = Object.entries(PEOPLE).flatMap(([id, P]) => P.sets.map((_, i) => id + i));
function tile(sheet, list, n, cols) { const e = el('i'), i = list.indexOf(n), rows = Math.ceil(list.length / cols); e.style.backgroundImage = `url(${ART}${sheet}.webp)`; e.style.backgroundSize = `${cols * 100}% ${rows * 100}%`; e.style.backgroundPosition = `${(i % cols) / (cols - 1) * 100}% ${Math.floor(i / cols) / Math.max(1, rows - 1) * 100}%`; return e; }
export class Closet {
  // paid: called when coins were spent
  constructor(G, paid) { this.G = G; this.paid = paid; this.root = el('div', 'clos'); this.tab = 'set'; const g = G.game; if (!g.own) { g.own = true; if (G.S.guest) g.dress(); } this.show(); }
  get id() { return this.G.game.s.who; }
  show() {
    const G = this.G, g = G.game, id = this.id, k = PEOPLE[id].k; if (this.of !== id) { this.of = id; this.look = { ...g.worn() }; } const T = el('div', 'rtabs'), L = SLOTS.filter(([s]) => !(s === 'dress' && k === 'm') && !((s === 'beard') && k === 'f')); if (!L.some(([s]) => s === this.tab)) this.tab = 'set';
    for (const [s, n] of L) { const b = btn(n, s === this.tab ? 'on' : '', () => { this.tab = s; this.show(); }); T.append(b); } const old = this.root.firstElementChild?.scrollLeft || 0; const D = el('div', 'dots'), B = el('div', 'tiles' + (this.tab === 'set' ? ' tall' : '')), F = el('div', 'pay'); this.D = D; this.F = F; this.body(B, D, k); this.root.replaceChildren(T, D, B, F); T.scrollLeft = old; T.querySelector('.on')?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' }); more(B); this.till();
  }
  // tries something on; what costs nothing is kept at once
  put(o) { const l = this.look = { ...this.look, ...o }; if (o.dress) { l.top = l.low = null; } else if (o.top || o.low) { if (l.dress) { const d = lookOf(this.id); l.dress = null; l.top ||= d.top || ['fit', 0]; l.low ||= d.low || ['skinny', 0]; } } const g = this.G.game; if (!g.missing(l).length) g.wear({ ...l }); else g.dress(l); this.show(); }
  till() { const g = this.G.game, L = g.missing(this.look), p = L.reduce((a, n) => a + ITEMS[n].p, 0); this.F.replaceChildren(); this.F.hidden = !L.length; if (!L.length) return; const ok = p <= g.s.money; this.F.append(btn('Undo', 'grey', () => { this.look = { ...g.worn() }; g.dress(); this.show(); }), btn(ok ? `Buy ¤${p}` : `¤${p}: not enough`, ok ? 'go' : 'grey', () => { if (!g.wear({ ...this.look })) return; this.paid?.(); this.show(); })); }
  body(B, D, k) {
    const s = this.tab, l = this.look, g = this.G.game, one = (pic, n, on, sub, f) => { const b = btn('', on ? 'on' : '', f); if (pic) b.append(pic); else b.append(el('i', 'none')); b.append(el('span', '', n)); if (sub) b.append(el('em', '', sub)); b.setAttribute('aria-pressed', on); B.append(b); }, dot = (c, n, on, f) => { const b = btn('', 'sw' + (on ? ' on' : ''), f); b.style.background = hex(c); b.setAttribute('aria-label', n); D.append(b); };
    if (s === 'set') { const P = PEOPLE[this.id], sig = (q) => JSON.stringify(['top', 'jacket', 'low', 'dress', 'shoes'].map((x) => q[x] || 0)); P.sets.forEach(([n], i) => { const q = lookOf(this.id, i), p = g.missing(q).reduce((a, x) => a + ITEMS[x].p, 0); one(tile('sets', SETS, this.id + i, 10), n, sig(q) === sig(l), p ? '¤' + p : '', () => { const o = Object.fromEntries(SLOTS.map(([x]) => [x, q[x] || null])); this.look = { ...l, ...o, hair: l.hair, hc: l.hc, beard: l.beard }; if (!g.missing(this.look).length) g.wear({ ...this.look }); else g.dress(this.look); this.show(); }); }); return; }
    if (s === 'hair') { for (const n in HAIR[k]) one(tile('pieces_' + k, PICS[k], 'h_' + n, COLS), HAIR[k][n], l.hair === n, '', () => this.put({ hair: n })); HAIRS.forEach((c, i) => dot(c.map((v) => Math.min(1, v * 1.25 + .03)), HAIRN[i], l.hc === i, () => this.put({ hc: i }))); return; }
    if (s === 'beard') { one(null, 'None', !l.beard, '', () => this.put({ beard: null })); for (const n in BEARD) one(tile('pieces_' + k, PICS[k], 'h_' + n, COLS), BEARD[n], l.beard === n, '', () => this.put({ beard: n })); return; }
    if (s === 'ink') { one(null, 'None', !l.ink, '', () => this.put({ ink: null })); one(null, 'Wave sleeves', l.ink === 'sleeve', '', () => this.put({ ink: 'sleeve' })); return; }
    if (!MUST.has(s) && s !== 'dress') one(null, 'None', !l[s], '', () => this.put({ [s]: null })); if (s === 'dress') one(null, 'None', !l.dress, '', () => { if (l.dress) this.put({ top: ['fit', 0] }); });
    for (const n in ITEMS) { const it = ITEMS[n]; if (it.s !== s || it.w && k === 'm') continue; const on = l[s]?.[0] === n; one(tile('pieces_' + k, PICS[k], n, COLS), it.n, on, g.owns(n) ? '' : '¤' + it.p, () => this.put({ [s]: [n, on ? l[s][1] : 0] })); }
    const it = ITEMS[l[s]?.[0]]; if (it && it.c.length > 1) it.c.forEach((c, i) => dot(TINT(c), c, l[s][1] === i, () => this.put({ [s]: [l[s][0], i] })));
  }
}
void put;
