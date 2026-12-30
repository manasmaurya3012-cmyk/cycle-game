// What comes before the game: the loading picture with its tips, the main menu over the city by day, and the page where one chooses who to be.
import { $, el, btn, put, num, line, ask } from './flat.js';
import { WHO, whoIs } from './who.js';
import { Closet } from './closet.js';
import { STORY, JOBS } from './tasks.js';
const TIPS = ['Take any car, bike or boat you see in the city.', 'Hold drift in a bend, then nitro on the way out.', 'Stop at a garage: it repairs your vehicle.', 'Police behind you? Break the line of sight and wait.', 'Jobs and races pay coins. Coins buy vehicles.', 'Your own vehicle comes to you. Look in My vehicles.', 'Twenty golden tops are hidden in Harbor City.', 'You can swim. Stairs and beaches lead out again.', 'Settings, Edit controls: put every button where you like it.', 'Dodge just before the punch lands.', 'The metro takes you across the bay in a minute.', 'Pictures from the phone camera land in your gallery.'];
const SIGN = { go: '<path d="M8 5v14l11-7z" fill="currentColor"/>', new: '<path d="M12 5v14M5 12h14"/>', who: '<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.8-4.500 3.800-6.500 7.500-6.500s6.700 2 7.500 6.500"/>', set: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>', prev: '<path d="m15 5-7 7 7 7"/>', next: '<path d="m9 5 7 7-7 7"/>' };
for (const k in SIGN) SIGN[k] = line(SIGN[k].replace(/(\.\d)00/g, '$1'));
const ART = new URL('../assets/ui/', import.meta.url).href;
// slow flights over the city: from, to, what one looks at (x, y, height), angle of view, seconds
const SHOTS = [[[-560, -330, 60], [-500, -345, 66], [-180, 170, 80], 46, 20], [[250, -640, 58], [180, -650, 62], [-60, 200, 60], 46, 20], [[-1290, 600, 24], [-1290, 670, 27], [-700, 640, 40], 46, 20], [[-285, -330, 150], [-215, -315, 160], [-250, 230, 90], 46, 20]], HOUR = 16.4;
export class Start {
  constructor(G, o) { Object.assign(this, o); this.G = G; this.root = $('start'); this.shot = 0; this.t = 0; this.page = 'load'; this.shade = el('div'); this.shade.id = 'shade'; $('stage').insertBefore(this.shade, this.root); }
  // ---------- loading
  loading() { this.root.className = 'loading'; const L = this.root.querySelector('.logo'); document.fonts?.ready?.then(() => L.classList.add('in')); let i = Math.random() * TIPS.length | 0; const t = $('tip'), next = () => { t.textContent = TIPS[i++ % TIPS.length]; t.classList.remove('new'); void t.offsetWidth; t.classList.add('new'); }; next(); this.tips = setInterval(next, 4200); }
  ready() { clearInterval(this.tips); this.off = this.G.game.off; if (this.saved) this.G.game.load(this.saved); else this.G.game.dress(); this.has = !!this.saved; this.enter(); this.run(); setTimeout(() => this.fetch(), 1500); }
  // ---------- the main menu
  // from the game back to the menu: what one has is kept, and one stands where one was
  home() { const G = this.G, g = G.game; if (G.menu || G.ending) return; if (g.task) g.stop(false, 'You went home'); G.law.clear(); if (G.radio.on) G.tune(-1); g.save(); this.off = g.off; this.has = true; const p = g.s.pos; if (p) G.go(...p); this.dark(() => this.enter()); }
  enter() {
    const G = this.G, S = G.S; G.game.off = true; G.ui.quiet(); G.menu = { hour: G.sky.hour, weather: S.weather, cycle: S.cycle, back: () => this.show() }; if (Math.abs(S.hour - G.sky.hour) > .06) G.menu.hour = S.hour; $('hud').hidden = false; $('hud').classList.add('menu'); this.shot = this.shot || 0; this.t = 0; this.evening(HOUR); this.show(); const L = this.root.querySelector('.logo'); L.classList.remove('in'); void L.offsetWidth; L.classList.add('in');
  }
  evening(h) { const G = this.G, S = G.S; S.hour = h; S.weather = 'clear'; S.cycle = false; G.sky.set(h); G.apply(); }
  show() {
    const G = this.G, s = G.game.s, M = $('menu'), R = this.root, me = whoIs(s.who), other = whoIs(me.id === 'riya' ? 'arjun' : 'riya'), C = el('div', 'cards'), top = el('div', 'top2'), race = (j) => j.k === 'race' || j.k === 'slide'; this.page = 'home'; if (this.has) this.keep(); R.hidden = false; R.className = 'home'; $('load').hidden = true; M.hidden = false; let i = 0;
    // one card: a poster, a name, a line under it. The one last touched has the white border
    const card = (c, art, t, sub, f) => { const b = btn('', 'pc ' + c, f), p = el('img'), w = el('span', '', t); p.src = ART + art + '.webp'; p.alt = ''; p.draggable = false; w.append(el('small', '', sub)); b.append(p, w); b.style.setProperty('--i', i++); for (const e of ['pointerdown', 'pointerenter', 'focus']) b.addEventListener(e, () => { for (const o of C.children) o.classList.toggle('sel', o === b); }); C.append(b); }, small = (sign, t, f) => { const b = btn('', '', f); b.innerHTML = SIGN[sign]; b.append(el('span', '', t)); top.append(b); };
    if (this.has) card('main sel', 'continue', 'Continue', `${s.chapter < STORY.length ? 'Chapter ' + (s.chapter + 1) : 'Story complete'}  ·  ¤${num(s.money)}`, () => this.play()); else card('main first sel', 'new', 'New Game', 'Start your story in Harbor City', () => this.play(true));
    for (const w of [me, other]) card('who', '../people/card_' + w.id, w.n, w === me ? 'Playing now' : 'Play as ' + w.n, () => { this.wake(); this.dark(() => { if (w !== me) this.put(w); this.people(); }); });
    card('wd', 'roam', 'Free Roam', 'Open city', () => this.play(!this.has, 'roam')); card('wd', 'races', 'Races', JOBS.filter(race).length + ' to win', () => this.play(!this.has, 'races')); card('wd', 'jobs', 'Jobs', JOBS.filter((j) => !race(j)).length + ' to do', () => this.play(!this.has, 'jobs'));
    if (this.has) small('new', 'New Game', () => ask('Start a new game?', 'Your coins, vehicles and story will be erased.', 'Keep my game', 'Erase and start', () => this.play(true))); small('set', 'Settings', () => { this.wake(); R.className = 'away'; G.ui.show('set'); }); M.replaceChildren(top, C);
  }
  // somebody else, in what they wore last
  put(w) { this.G.game.be(w.id); }
  wake() { if (!this.heard) { this.heard = true; this.sound(); } }
  // saves although one is in the menu; the place and the hour of the game stay as they were
  keep() { const g = this.G.game; g.off = this.off; g.save(); g.off = true; }
  dark(f) { const s = this.shade; s.classList.add('on', 'top'); setTimeout(() => { f(); setTimeout(() => s.classList.remove('on'), 120); setTimeout(() => s.classList.remove('top'), 900); }, 420); }
  // to: roam, races or jobs, when one of those cards was chosen
  play(fresh, to) {
    if (this.going) return; this.going = true; const G = this.G, g = G.game; this.wake(); this.full(); this.bell(); this.dark(() => { const m = G.menu, S = G.S; this.going = false; this.page = 'play'; this.land(); Object.assign(S, { hour: m.hour, weather: m.weather, cycle: true }); g.off = this.off; if (fresh) G.fresh(); else { G.sky.set(S.hour); G.sky.weather(S.weather); } G.menu = null; G.apply(); $('hud').classList.remove('menu'); this.root.hidden = true; G.ui.up = false; G.back(); if (fresh) g.save(); if (to === 'roam') G.ui.title('Free Roam', 'Go anywhere, take any vehicle'); else if (to) setTimeout(() => { if (!G.menu && !G.ui.open) G.ui.show(to); }, 700); else if (fresh) { G.ui.title('Harbor City', 'Mira is waiting up the street, at the golden light'); setTimeout(() => G.say('Walk with the left stick, swipe right to look', 4200), 3600); } else G.ui.title('Welcome back', g.chapter ? 'Next: ' + g.chapter.n : 'Story complete'); });
  }
  // before every picture while the menu is up
  tick(dt) {
    const G = this.G; if (this.page === 'who') { this.turn(dt); return; } const [a, b, l, fov, T] = SHOTS[this.shot]; this.t += dt; if (this.page === 'home' && this.t > T - .8 && !this.fade) { this.fade = true; this.shade.classList.add('on'); } if (this.t > T) { this.t = 0; this.shot = (this.shot + 1) % SHOTS.length; this.fade = false; setTimeout(() => this.shade.classList.remove('on'), 150); return this.tick(0); }
    const u = this.t / T, m = (i) => a[i] + (b[i] - a[i]) * u, x = m(0), y = m(1), h = m(2); this.fly([x, h, -y], Math.atan2(x - l[0], l[1] - y), Math.atan2(h - l[2], Math.hypot(l[0] - x, l[1] - y)), fov); void G;
  }
  // ---------- who to be: the person stands on the round stage of the pier and turns; a finger turns them too
  people() {
    const G = this.G, g = G.game, P = G.room.spot; this.page = 'who'; this.root.className = 'away'; this.a = P.az + Math.PI + .35; this.idle = 0; this.evening(P.hour); this.land(); this.pos = g.s.pos; G.go(P.x, P.y, this.a); g.hold = true; const R = this.who = el('div'); R.id = 'who'; const pad = el('div', 'spad'); let p = null; pad.addEventListener('pointerdown', (e) => { p = G.point(e); pad.setPointerCapture(e.pointerId); }); pad.addEventListener('pointermove', (e) => { if (!p) return; const q = G.point(e); this.a += (q[0] - p[0]) * .012; this.idle = -2; p = q; }); for (const t of ['pointerup', 'pointercancel']) pad.addEventListener(t, () => { p = null; }); this.pad = pad; $('stage').append(R); this.list();
  }
  list() { const tab = this.closet?.root.isConnected && this.closet.tab;
    const G = this.G, g = G.game, W = whoIs(g.s.who), i = WHO.indexOf(W), top = el('div', 'rtop'), info = el('div', 'rinfo'), side = el('div', 'rside'), foot = el('div', 'rbuy'), go = (d) => { this.put(WHO[(i + d + WHO.length) % WHO.length]); this.list(); }, arrow = (k, c, d, n) => { const b = btn('', 'rgo ' + c, () => go(d)); b.innerHTML = SIGN[k]; b.setAttribute('aria-label', n); return b; };
    top.append(el('b', '', 'Character'), el('span', 'cash', '¤' + num(g.s.money)), btn('Back', 'x', () => this.leave())); info.append(el('small', '', `${i + 1} of ${WHO.length}`), el('b', '', W.n), el('p', '', W.about)); const C = this.closet = new Closet(G, () => put(top.children[1], '¤' + num(g.s.money)), () => this.list()); C.tab = tab || 'who'; C.show(); side.classList.add('closet'); side.append(C.root); foot.append(btn('Play as ' + W.n, 'go wide', () => this.leave())); this.who.replaceChildren(this.pad, top, info, side, foot, arrow('prev', 'l', -1, 'Person before'), arrow('next', 'r', 1, 'Next person'));
  }
  turn(dt) {
    const G = this.G, P = G.room.spot, m = G.me; if ((this.idle += dt) > 0) this.a += dt * .45; m.yaw = m.cy = this.a; G.room.disc(P.x, P.y, .95); const e = .06, d = 3.35, sa = Math.sin(P.az), ca = Math.cos(P.az), h = m.y, u = .22, X = P.x - u * ca, Z = -P.y - u * sa; G.game.view = [X + sa * d, h + 1.02 + e, Z - ca * d, X, h + .90, Z];
  }
  leave() { if (this.page !== 'who' || this.going) return; this.going = true; this.G.game.dress(); this.dark(() => { const G = this.G, g = G.game; this.going = false; this.who.remove(); G.room.disc(); g.view = null; g.hold = false; if (this.pos) G.go(...this.pos); else G.go(0, 0, 0); this.evening(HOUR); this.t = 0; this.show(); }); }
}
