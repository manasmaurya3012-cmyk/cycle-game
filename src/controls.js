// The buttons on the screen: their signs, and the page where the player moves and sizes them. Which button shows when is in style.css (the classes of #hud), what they do in input.js and main.js.
import { LABEL, svg } from './icons.js';
import { $, el, btn } from './flat.js';
// puts a sign on a button
export function face(id, k) { const b = typeof id === 'string' ? $(id) : id; if (b.dataset.f === k && b.firstElementChild) return; b.dataset.f = k; b.innerHTML = svg(k); b.setAttribute('aria-label', LABEL[k] || k); }
// the player's own places. Every way to get about has a list of its own: on foot, cycle, motorbike and scooter, car, bus and truck, boat, helicopter. Whoever has never moved anything in a bus finds the places of the car there, on a cycle those of the motorbike
const KEY = 'golden-hour-controls', CLASS = { walk: 'walk', cycle: 'ride', ride: 'ride', drive: 'drive', big: 'drive', boat: 'boat', heli: 'heli' }, FROM = { cycle: 'ride', big: 'drive' }, MORE = { walk: ['brawl'], ride: ['boost'], drive: ['boost', 'slide'] }, HOME = [0, 0, 1];
export class Controls {
  constructor() {
    this.all = [...document.querySelectorAll('#hud > .key, #hud > .meter')]; for (const b of this.all) if (b.dataset.f) face(b, b.dataset.f); try { this.own = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { this.own = {}; }
    // before, the row at the top had one list for everything: now each has its own copy
    const old = this.own.all; if (old) { delete this.own.all; if (Object.keys(old).length) for (const m of ['walk', 'ride', 'drive', 'boat', 'heli']) this.own[m] = { ...old, ...this.own[m] }; } this.mode = 'walk';
    // the FPS counter has a new home, under the middle of the map: a place counted from the old one would be wrong, so once everybody's goes there (its size stays)
    if (this.own.v !== 2) { for (const m in CLASS) { const q = this.own[m]?.fps; if (q) q[0] = q[1] = 0; } this.own.v = 2; this.keep(); } this.set('walk');
  }
  places() { return this.own[this.mode] || this.own[FROM[this.mode]]; }
  at(id) { return this.places()?.[id] || HOME; }
  // m: one of CLASS; anything else (getting in, flying about) keeps the last one
  set(m) { if (CLASS[m]) this.mode = m; for (const b of this.all) this.put(b); }
  put(b) { const q = this.at(b.id); b.style.setProperty('--dx', q[0]); b.style.setProperty('--dy', q[1]); b.style.setProperty('--z', q[2]); }
  keep() { try { localStorage.setItem(KEY, JSON.stringify(this.own)); } catch { /* the browser does not allow it: then it holds until the page closes */ } }
  // ---------- the page for moving them: only what belongs to what one is doing now. Everything is caught before the buttons themselves hear of it
  open(G, done) {
    const H = $('hud'), E = $('edit'), was = H.className, k = CLASS[this.mode], foot = k === 'walk', out0 = $('act').classList.contains('out'), signs = this.all.map((b) => [b, b.dataset.f, b.hidden, b.classList.contains('on')]), ends = [], on = (t, f) => { H.addEventListener(t, f, true); ends.push(() => H.removeEventListener(t, f, true)); }; let pick = null, drag = null;
    const box = el('div', 'edbox'), size = el('label', 'size'), range = el('input'), num = el('em'), tip = el('p'); range.type = 'range'; range.min = .7; range.step = .05;
    // where something lies on the screen, also when the picture is turned: [left, top, right, bottom, round]
    const rect = (b) => { const r = b.getBoundingClientRect(), p = G.point({ clientX: r.left, clientY: r.top }), q = G.point({ clientX: r.right, clientY: r.bottom }); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1]), b.classList.contains('key')]; };
    const over = (a, b) => { if (!a[4] && !b[4]) return a[0] < b[2] - 1 && b[0] < a[2] - 1 && a[1] < b[3] - 1 && b[1] < a[3] - 1; if (!a[4]) [a, b] = [b, a]; const r = (a[2] - a[0]) / 2, x = a[0] + r, y = a[1] + r; if (b[4]) { const s = (b[2] - b[0]) / 2; return Math.hypot(x - b[0] - s, y - b[1] - s) < r + s - 1; } return Math.hypot(x - Math.max(b[0], Math.min(b[2], x)), y - Math.max(b[1], Math.min(b[3], y))) < r - 1; };
    const shown = () => this.all.filter((b) => b.offsetParent !== null);
    const look = () => {
      const L = shown(), R = L.map(rect); let hit = 0; L.forEach((b, i) => { const c = R.some((q, j) => j !== i && over(q, R[i])); if (c) hit++; b.classList.toggle('clash', c); b.classList.toggle('pick', b === pick); });
      const z = pick ? this.at(pick.id)[2] : 1; range.max = pick?.classList.contains('meter') ? 2 : 1.5; range.value = z; range.style.setProperty('--p', (z - .7) / (range.max - .7) * 100 + '%'); num.textContent = Math.round(z * 100) + '%'; size.classList.toggle('off', !pick); one.style.opacity = pick ? 1 : .4;
      tip.classList.toggle('warn', !!hit); tip.textContent = hit ? 'Two things lie on each other. Move one.' : pick ? `${pick.getAttribute('aria-label')}: drag it, or change its size` : 'Drag to move. Tap one to change its size';
    };
    // the words and the slider go where nothing lies: the free spot nearest to the middle
    const settle = () => { const w = box.offsetWidth, h = box.offsetHeight, X = E.clientWidth - w, Y = E.clientHeight - h, B = [...shown().map((b) => [...rect(b), 1]), ...['map', 'vital', 'stick'].map($).filter((b) => b.offsetParent !== null).map((b) => [...rect(b), .2])]; let best = 1e9, at = [X / 2, Y / 2]; for (let x = X % 8 / 2; x <= X; x += 8) for (let y = Y % 8 / 2; y <= Y; y += 8) { let c = Math.hypot(x - X / 2, y - Y / 2) * .01; for (const q of B) { const a = Math.min(x + w, q[2] + 8) - Math.max(x, q[0] - 8), b = Math.min(y + h, q[3] + 8) - Math.max(y, q[1] - 8); if (a > 0 && b > 0) c += (a * b + 200) * q[5]; } if (c < best) { best = c; at = [x, y]; } } box.style.left = at[0] + 'px'; box.style.top = at[1] + 'px'; };
    const list = () => this.own[this.mode] ||= { ...this.own[FROM[this.mode]] }, change = (b, f) => { const q = [...this.at(b.id)]; f(q); list()[b.id] = q.map((v) => +v.toFixed(3)); this.put(b); look(); }, fresh = () => { look(); settle(); this.keep(); };
    range.addEventListener('input', () => { if (pick) change(pick, (q) => { q[2] = +range.value; }); }); range.addEventListener('change', fresh); size.append(el('span', '', 'Size'), range, num);
    const one = btn('Reset button', '', () => { if (!pick) return; delete list()[pick.id]; this.put(pick); fresh(); }); let sure = 0; const every = btn('Reset all', '', () => { if (Date.now() - sure > 3000) { sure = Date.now(); every.textContent = 'Sure?'; setTimeout(() => { every.textContent = 'Reset all'; }, 3000); return; } sure = 0; every.textContent = 'Reset all'; if (this.own[FROM[this.mode]]) this.own[this.mode] = {}; else delete this.own[this.mode]; pick = null; this.set(this.mode); fresh(); });
    const close = btn('Done', 'main', () => { this.keep(); for (const f of ends) f(); H.className = was; for (const [b, f, h, o] of signs) { if (f) face(b, f); b.hidden = h; b.classList.remove('pick', 'clash'); b.classList.toggle('on', o); } $('act').classList.toggle('out', out0); E.hidden = true; E.replaceChildren(); this.shut = null; done(); }), acts = el('div', 'acts'); acts.append(one, every, close); this.shut = () => close.click(); box.append(tip, size, acts); E.replaceChildren(box); E.hidden = false;
    H.className = [k, 'editing', ...(MORE[this.mode] || []), ...(was.split(' ').includes('whole') ? ['whole'] : [])].join(' '); for (const b of this.all) { b.classList.remove('on', 'hit'); b.hidden = false; } $('act').classList.toggle('out', !foot); face('act', foot ? 'drive' : 'exit');
    $('speed').hidden = foot; $('speed').children[1].textContent = G.S.unit; $('fps').hidden = !G.S.showFps; if (!$('fps').textContent) $('fps').textContent = '60 fps';
    // where two lie close together: the one right under the finger, and of two under it the smaller one
    const nearest = (p, b) => { let best = 1e9; for (const o of shown()) { const r = rect(o), d = Math.hypot(Math.max(r[0] - p[0], 0, p[0] - r[2]), Math.max(r[1] - p[1], 0, p[1] - r[3])), s = d * 1e3 + (d < 13 ? (r[2] - r[0]) * (r[3] - r[1]) / 1e3 : 1e9); if (s < best) { best = s; b = o; } } return b; };
    const key = (e) => e.target.closest?.('.key,.meter'), stop = (e) => { e.stopPropagation(); e.preventDefault(); }, moved = (b) => getComputedStyle(b).translate.split(' ').map(parseFloat);
    on('pointerdown', (e) => { if (!key(e)) return; stop(e); if (drag) return; const p = G.point(e), b = pick = nearest(p, key(e)), h = H.clientHeight / 100, T = moved(b); drag = { id: e.pointerId, b, p, x: (T[0] || 0) / h, y: (T[1] || 0) / h, h }; try { b.setPointerCapture(e.pointerId); } catch { /* a finger that is gone already */ } look(); });
    on('pointermove', (e) => { if (drag?.id !== e.pointerId) return; stop(e); const p = G.point(e), D = drag; if (!D.far && Math.hypot(p[0] - D.p[0], p[1] - D.p[1]) < 5) return; D.far = 1; box.classList.add('away'); change(D.b, (q) => { const near = (v) => Math.abs(v) < 1.6 ? 0 : v; q[0] = near(D.x + (p[0] - D.p[0]) / D.h); q[1] = near(D.y + (p[1] - D.p[1]) / D.h); }); });
    for (const t of ['pointerup', 'pointercancel']) on(t, (e) => { if (drag?.id !== e.pointerId) return; stop(e); const D = drag; drag = null; if (D.far) { const T = moved(D.b); change(D.b, (q) => { q[0] = (T[0] || 0) / D.h; q[1] = (T[1] || 0) / D.h; }); fresh(); box.classList.remove('away'); } });
    // the page's own buttons answer when the finger lifts: right after a quick drag the browser swallows the next tap
    let down = null; on('pointerdown', (e) => { down = e.target.closest?.('.edbox button'); }); on('pointerup', (e) => { const b = e.target.closest?.('.edbox button'); if (b && b === down) b.click(); down = null; });
    on('click', (e) => { if (key(e) || e.isTrusted && e.detail && e.target.closest?.('.edbox button')) stop(e); }); this.set(this.mode); look(); settle();
  }
}
