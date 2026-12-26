// The small flat pieces every screen is made of. In a text, ¤ stands for the coin
export const $ = (i) => document.getElementById(i);
export const coin = () => { const c = document.createElement('span'); c.className = 'coin'; c.setAttribute('role', 'img'); c.setAttribute('aria-label', 'coins'); return c; };
export function put(e, x) { const L = String(x).split('¤'); if (L.length < 2) { e.textContent = x; return e; } e.replaceChildren(L[0]); L.slice(1).forEach((t, i) => { const c = coin(); if (i || L[0]) c.classList.add('sp'); e.append(c, t); }); return e; }
export const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) put(e, x); return e; };
export const btn = (x, c, f) => { const b = el('button', c, x); b.type = 'button'; b.addEventListener('click', f); return b; };
export const num = (n) => Math.round(n).toLocaleString('en-US');
export const css = (c) => `rgb(${(c || [.02, .02, .022]).map((v) => Math.round(255 * Math.min(1, v) ** (1 / 2.2))).join()})`;
export const mmss = (t) => `${t / 60 | 0}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
export const line = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
export const STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6-5.9-3.3-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z" stroke-linejoin="round"/></svg>';
export const FONT = 'Bebas';
// a list that scrolls fades out at the end where more is waiting
export function more(e) { e.classList.add('more'); let w = 0; const f = () => { w = 0; const d = e.scrollHeight - e.clientHeight - e.scrollTop; e.style.setProperty('--t', Math.min(26, Math.max(0, e.scrollTop)) + 'px'); e.style.setProperty('--m', Math.min(34, Math.max(0, d - 1)) + 'px'); }, soon = () => { w ||= requestAnimationFrame(f); }; e.addEventListener('scroll', soon, { passive: true }); if (window.ResizeObserver) { const o = new ResizeObserver(soon); o.observe(e); for (const c of e.children) o.observe(c); } soon(); return e; }
// a question over everything; the first answer keeps things as they are
export function ask(title, text, no, yes, f) { const A = $('ask'), d = el('div'), r = el('div'), shut = () => { A.hidden = true; A.replaceChildren(); }; r.append(btn(no, 'grey', shut), btn(yes, 'go', () => { shut(); f(); })); d.append(el('b', '', title), el('p', '', text), r); d.setAttribute('role', 'dialog'); A.replaceChildren(d); A.hidden = false; }
