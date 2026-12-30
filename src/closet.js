// The wardrobe: who one is, pictures of every outfit, colours, shades and caps. A tap tries something on at once; what is not owned yet is bought with the button below.
import { el, btn, more } from './flat.js';
import { WHO, whoIs } from './who.js';
import { ITEMS, SLOTS, TINT, goes, fits } from './wardrobe.js';
const hex = (c) => `rgb(${c.map((v) => Math.round(v * 255)).join()})`, ART = new URL('../assets/people/', import.meta.url).href;
// where a picture is on its sheet (tools/cast/wearpics.cjs): ten in a row, in this order
export const COLS = 10, PICS = { who: WHO.map((w) => w.id), ...Object.fromEntries(['m', 'f'].map((k) => [k, Object.keys(ITEMS).filter((n) => ITEMS[n].k === k)])), acc: Object.keys(ITEMS).filter((n) => ITEMS[n].s !== 'o') };
function tile(sheet, n) { const e = el('i'), L = PICS[sheet], i = L.indexOf(n), rows = Math.ceil(L.length / COLS); e.style.backgroundImage = `url(${ART}pics_${sheet}.webp)`; e.style.backgroundSize = `${COLS * 100}% ${rows * 100}%`; e.style.backgroundPosition = `${(i % COLS) / (COLS - 1) * 100}% ${Math.floor(i / COLS) / Math.max(1, rows - 1) * 100}%`; return e; }
export class Closet {
  // paid: called when coins were spent. picked: when one has become somebody else
  constructor(G, paid, picked) { this.G = G; this.paid = paid; this.picked = picked; this.root = el('div', 'clos'); this.tab = 'who'; this.show(); }
  get id() { return whoIs(this.G.game.s.who).id; }
  show() {
    const G = this.G, g = G.game, w = whoIs(this.id); if (this.of !== w.id) { this.of = w.id; this.look = { ...g.worn() }; } const T = el('div', 'rtabs'), L = SLOTS.filter(([s]) => goes(w, s)); if (!L.some(([s]) => s === this.tab)) this.tab = 'o';
    const top = this.shown === this.tab ? this.root.querySelector('.tiles')?.scrollTop || 0 : 0; this.shown = this.tab; for (const [s, n] of L) T.append(btn(n, s === this.tab ? 'on' : '', () => { this.tab = s; this.show(); }));
    const D = el('div', 'dyes'), B = el('div', 'tiles' + (this.tab === 'o' ? ' tall' : '')), F = el('div', 'pay'); this.D = D; this.F = F; this.body(B, D, w); this.root.replaceChildren(T, D, B, F); B.scrollTop = top; if (!top) { const on = B.querySelector('.on'); if (on && on.offsetTop + on.offsetHeight > B.offsetTop + B.clientHeight) on.scrollIntoView?.({ block: 'center' }); } more(B); this.till();
  }
  // tries something on; what costs nothing is kept at once
  put(o) { const l = this.look = { ...this.look, ...o }, g = this.G.game; if (!g.missing(l).length) g.wear({ ...l }); else g.dress(l); this.show(); }
  be(id) { const g = this.G.game; if (id === this.id) return; g.be(id); this.show(); this.picked?.(); }
  till() { const g = this.G.game, L = g.missing(this.look), p = L.reduce((a, n) => a + ITEMS[n].p, 0); this.F.replaceChildren(); this.F.hidden = !L.length; if (!L.length) return; const ok = p <= g.s.money; this.F.append(btn('Undo', 'grey', () => { this.look = { ...g.worn() }; g.dress(); this.show(); }), btn(ok ? `Buy ¤${p}` : `¤${p}: not enough`, ok ? 'go' : 'grey', () => { if (!g.wear({ ...this.look })) return; this.paid?.(); this.show(); })); }
  body(B, D, w) {
    const s = this.tab, l = this.look, g = this.G.game, one = (pic, n, on, sub, f) => { const b = btn('', on ? 'on' : '', f); b.append(pic || el('i', 'none'), el('span', '', n)); if (sub) b.append(el('em', '', sub)); b.setAttribute('aria-pressed', on); B.append(b); };
    const dots = (L, i, own, name, f) => { const r = el('div', 'dots'); L.forEach((c, j) => { const b = btn('', 'sw' + (j === i ? ' on' : ''), () => f(j)); b.style.background = hex(c === 'Own' ? own || [.62, .62, .62] : TINT(c)); b.setAttribute('aria-label', (name ? name + ' ' : '') + (c === 'Own' ? 'as made' : c)); r.append(b); }); D.append(r); };
    if (s === 'who') { for (const q of WHO) one(tile('who', q.id), q.n, q === w, '', () => this.be(q.id)); return; }
    if (s === 'o') { for (const n of PICS[w.k]) { if (!fits(w, n)) continue; const on = l.o[0] === n; one(tile(w.k, n), ITEMS[n].n, on, g.owns(n) ? '' : '¤' + ITEMS[n].p, () => { if (!on) this.put({ o: [n, 0, 0] }); }); } const it = ITEMS[l.o[0]], c = this.G.cast.J.wear[l.o[0]].cols; const two = it.u && it.l, low = it.l && (!it.u || this.low);
      if (two) { const q = el('div', 'part'); for (const [n, v] of [['Top', false], ['Below', true]]) q.append(btn(n, !!this.low === v ? 'on' : '', () => { this.low = v; this.show(); })); D.append(q); }          // which half the row of colours is for
      if (low) dots(it.l, l.o[2], c[1], 'Below', (i) => this.put({ o: [l.o[0], l.o[1], i] })); else if (it.u) dots(it.u, l.o[1], c[0] || c[1], 'Top', (i) => this.put({ o: [l.o[0], i, l.o[2]] })); return; }
    one(null, 'None', !l[s], '', () => this.put({ [s]: null })); for (const n in ITEMS) { const it = ITEMS[n]; if (it.s !== s) continue; const on = l[s]?.[0] === n; one(tile('acc', n), it.n, on, g.owns(n) ? '' : '¤' + it.p, () => this.put({ [s]: [n, on ? l[s][1] : 0] })); }
    const it = ITEMS[l[s]?.[0]]; if (it) dots(it.c, l[s][1], null, '', (i) => this.put({ [s]: [l[s][0], i] }));
  }
}
