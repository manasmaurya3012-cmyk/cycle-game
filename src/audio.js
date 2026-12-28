// Everything synthesised: wind, tyres on cobbles, freewheel clicks, bell, distant city.
let C, N = {}, LV = .7;
const noise = (s, brown) => { const b = C.createBuffer(1, C.sampleRate * s, C.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = brown ? (l + .02 * w) / 1.02 : w; d[i] = brown ? l * 3.2 : w; } const n = C.createBufferSource(); n.buffer = b; n.loop = true; return n; };
const chain = (src, type, f, q, g) => { const F = C.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = q; const G = C.createGain(); G.gain.value = g; src.connect(F).connect(G).connect(N.out); src.start(); return { F, G }; };
export function startAudio() {
  if (C) { C.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  C = new A(); N.out = C.createGain(); N.out.gain.value = LV; N.out.connect(C.destination); N.mus = C.createGain(); N.mus.gain.value = LV; N.mus.connect(C.destination);
  N.city = chain(noise(4, true), 'lowpass', 420, .3, .10); N.wind = chain(noise(3, false), 'bandpass', 500, .5, 0); N.tyre = chain(noise(2, true), 'bandpass', 130, .8, 0);
}
// horns: notes, how long, how loud, what wave
const HORN = { car: [[392, 494]], small: [[523, 622], .35, .06], grand: [[311, 392, 466], .6, .05], loud: [[330, 415], .55, .08], old: [[294, 311], .6, .09, 'sawtooth'], air: [[147, 185, 220], 1.05, .10, 'sawtooth'], bus: [[233, 294], .75, .08], van: [[349, 440], .5, .08], race: [[466, 587], .3, .07], moto: [[440, 554]], peep: [[640, 655]] };
export const horn = (k = 'car') => { const [N, d = .5, g = .07, w = 'square'] = HORN[k] || HORN.car; for (const f of N) blip(f, d, g, w); };
// tyres that slide: a squeal over a hiss. k 0..1
export function squeal(k = 0) { if (!C) return; if (!N.sq) { if (!k) return; const a = C.createOscillator(), b = C.createOscillator(), l = C.createOscillator(), d = C.createGain(), F = C.createBiquadFilter(), G = C.createGain(); a.type = b.type = 'sawtooth'; a.frequency.value = 610; b.frequency.value = 653; l.frequency.value = 7.3; d.gain.value = 22; l.connect(d); d.connect(a.frequency); d.connect(b.frequency); F.type = 'bandpass'; F.frequency.value = 1250; F.Q.value = 3.2; G.gain.value = 0; a.connect(F); b.connect(F); F.connect(G).connect(N.out); for (const o of [a, b, l]) o.start(); N.sq = { a, b, F, G, h: chain(noise(2, false), 'bandpass', 1700, .8, 0) }; } const t = C.currentTime, q = N.sq; q.G.gain.setTargetAtTime(.085 * k, t, .05); q.h.G.gain.setTargetAtTime(.10 * k, t, .05); q.a.frequency.setTargetAtTime(560 + 130 * k, t, .1); q.b.frequency.setTargetAtTime(600 + 150 * k, t, .1); }
// nitro: a jet of gas for as long as it burns
export function jet(k = 0) { if (!C) return; if (!N.jet) { if (!k) return; N.jet = [chain(noise(3, false), 'bandpass', 900, .5, 0), chain(noise(2, true), 'lowpass', 300, .5, 0)]; } const t = C.currentTime; N.jet[0].G.gain.setTargetAtTime(.20 * k, t, .06); N.jet[0].F.frequency.setTargetAtTime(700 + 1500 * k, t, .25); N.jet[1].G.gain.setTargetAtTime(.55 * k, t, .08); }
// brakes that work with air let it out when a bus or a lorry comes to a stand
export const airbrake = () => { if (C) { burst(0, 'highpass', 2400, .6, .16, .55); burst(.10, 'bandpass', 5200, .7, .10, .35); } };
export const click = (hi) => blip(hi ? 1900 : 1500, .02, .035, 'square');
export const latch = () => { blip(900, .03, .07, 'square'); setTimeout(() => blip(260, .05, .12), 45); };
export const door = () => { blip(110, .12, .3); setTimeout(() => blip(70, .10, .35), 60); };
let foot = 0; export function steps(ph) { const n = Math.floor(ph / Math.PI); if (n !== foot) { foot = n; if (C) blip(150 + Math.random() * 40, .05, .05, 'triangle'); } }
export const mute = (m, all) => { if (!C) return; N.out.gain.setTargetAtTime(m ? 0 : LV, C.currentTime, .05); N.mus.gain.setTargetAtTime(m && all ? 0 : LV, C.currentTime, .05); };
// where music goes: it has its own way out, so the phone can play while the street is silent
export const music = () => C ? { C, bus: N.mus } : null, street = () => C ? { C, bus: N.out } : null;
let acc = 0;
export function tickAudio(v, pedalling, dt) {
  if (!C) return; const t = C.currentTime, k = v / 9; N.wind.G.gain.setTargetAtTime(.05 * k * k, t, .1); N.wind.F.frequency.setTargetAtTime(380 + 700 * k, t, .1); N.tyre.G.gain.setTargetAtTime(Math.min(.55, .5 * k), t, .08);
  if (v > .6 && !pedalling) { acc += v * dt * 7; if (acc > 1) { acc %= 1; blip(2600 + Math.random() * 300, .012, .035, 'square'); } }
}
export function blip(f, d, g, type = 'sine') { if (!C) return; const o = C.createOscillator(), G = C.createGain(), t = C.currentTime; o.type = type; o.frequency.value = f; G.gain.setValueAtTime(g, t); G.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(G).connect(N.out); o.start(t); o.stop(t + d); }
export const bell = () => { blip(2093, 1.1, .16); blip(5274, .7, .06); setTimeout(() => { blip(2093, 1.2, .13); blip(5274, .6, .05); }, 130); };
let bang;
export function thud(k, kind) { // knocks: dull for people, harder with a rattle for metal and stone
  if (!C || k < .05) return; bang ||= (() => { const b = C.createBuffer(1, C.sampleRate * .25, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / d.length * 9); return b; })();
  const n = C.createBufferSource(), F = C.createBiquadFilter(), G = C.createGain(); n.buffer = bang; F.type = 'lowpass'; F.frequency.value = kind === 'person' ? 260 : 700 + 900 * k; G.gain.value = Math.min(.9, .25 + k * .8); n.connect(F).connect(G).connect(N.out); n.start(); blip(kind === 'person' ? 70 : 95, .16, .25 * Math.min(1, k + .3)); if (kind !== 'person' && k > .35) blip(1250, .12, .03 * k, 'triangle');
}
// siren: two tones that wail; glass, splash and a deep crunch
export function siren(on) { if (!C) return; if (!N.sir) { if (!on) return; const o = C.createOscillator(), l = C.createOscillator(), d = C.createGain(), F = C.createBiquadFilter(), G = C.createGain(); o.type = 'square'; o.frequency.value = 880; l.type = 'triangle'; l.frequency.value = .42; d.gain.value = 330; F.type = 'lowpass'; F.frequency.value = 1500; G.gain.value = 0; l.connect(d).connect(o.frequency); o.connect(F).connect(G).connect(N.out); o.start(); l.start(); N.sir = { G }; } N.sir.G.gain.setTargetAtTime(on, C.currentTime, .08); }
// helicopter: broad wash and a low beat, both chopped by five blades, a turbine that whistles higher as it runs up, the fan in the tail. k speed, g loudness, q how hard it works, in: heard in the cabin
export function rotor({ k = 0, g = 0, q = .5, in: cab = 0 } = {}) {
  if (!C) return; if (!N.rot) {
    if (!(k * g > 0)) return; const A = C.createGain(), B = C.createGain(), G = C.createGain(), F = C.createBiquadFilter(), n1 = noise(3, true), n2 = noise(2, false), f2 = C.createBiquadFilter(), w = C.createGain(), sh = C.createWaveShaper(), l = C.createOscillator(), d1 = C.createGain(), d2 = C.createGain(), sub = C.createOscillator(), sg = C.createGain(), t1 = C.createOscillator(), t2 = C.createOscillator(), tg = C.createGain(), tf = C.createBiquadFilter(), fan = C.createOscillator(), fg = C.createGain();
    sh.curve = Float32Array.from({ length: 257 }, (_, i) => Math.pow((i / 128 - 1) * .5 + .5, 5)); l.connect(sh); sh.connect(d1).connect(A.gain); sh.connect(d2).connect(B.gain); A.gain.value = .18; B.gain.value = .05; d1.gain.value = 1.5; d2.gain.value = .55; f2.type = 'bandpass'; f2.frequency.value = 900; f2.Q.value = .5; w.gain.value = .11; n1.connect(A); n2.connect(f2).connect(w).connect(B); sub.connect(sg).connect(A); sg.gain.value = .32; t1.type = 'sawtooth'; t2.type = 'triangle'; tf.type = 'bandpass'; tf.Q.value = 2.2; tg.gain.value = .02; t1.connect(tf); t2.connect(tf); tf.connect(tg); fan.type = 'triangle'; fan.connect(fg); fg.gain.value = .012;
    F.type = 'lowpass'; F.frequency.value = 6000; G.gain.value = 0; for (const x of [A, B, tg, fg]) x.connect(F); F.connect(G).connect(N.out); for (const x of [n1, n2, l, sub, t1, t2, fan]) x.start(); N.rot = { G, F, l, sub, t1, t2, tf, tg, fan, w };
  }
  const r = N.rot, t = C.currentTime, s = (p, v, e = .12) => p.setTargetAtTime(v, t, e), f = 1.5 + 17 * k; s(r.G.gain, k > .01 ? g * (.25 + .75 * k) * .85 : 0, .15); s(r.l.frequency, f); s(r.sub.frequency, 30 + 26 * k + 8 * q); s(r.w.gain, .06 + .16 * q * k); const h = 500 + 2100 * Math.sqrt(k) + 260 * q; s(r.t1.frequency, h, .2); s(r.t2.frequency, h * 1.503, .2); s(r.tf.frequency, h * 1.2, .2); s(r.tg.gain, .030 * Math.min(1, k * 4) * (.6 + .6 * q)); s(r.fan.frequency, 120 + 470 * k); s(r.F.frequency, cab ? 950 : 1500 + 5200 * g);
}
const burst = (t, type, f, q, g, d) => { const n = C.createBufferSource(), F = C.createBiquadFilter(), G = C.createGain(), s = C.currentTime + t; n.buffer = bang2(); n.loop = true; F.type = type; F.frequency.value = f; F.Q.value = q; G.gain.setValueAtTime(g, s); G.gain.exponentialRampToValueAtTime(.0001, s + d); n.connect(F).connect(G).connect(N.out); n.start(s); n.stop(s + d); };
let bn; const bang2 = () => bn ||= (() => { const b = C.createBuffer(1, C.sampleRate, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; })();
export function glass() { if (!C) return; burst(0, 'highpass', 3200, .7, .35, .22); for (let i = 0; i < 7; i++) setTimeout(() => blip(2600 + Math.random() * 4200, .10, .05, 'triangle'), 30 + Math.random() * 380); }
export function splash(k = 1) { if (!C) return; burst(0, 'lowpass', 900, .5, .7 * k, 1.0); burst(.12, 'bandpass', 2200, .6, .30 * k, .9); }

// fists, a whoosh, a caught blow, a taser
export function blow(k) { if (!C) return; if (k === 'swing') burst(0, 'bandpass', 900, .8, .10, .14); else if (k === 'blocked') { burst(0, 'lowpass', 700, .7, .35, .10); blip(140, .08, .12); } else if (k === 'zap') { for (let i = 0; i < 9; i++) burst(i * .045, 'highpass', 2600, 1, .22, .03); } else { burst(0, 'lowpass', k === 'kick' ? 420 : 620, .9, .8, .13); blip(k === 'kick' ? 68 : 92, .14, .30); burst(0, 'bandpass', 1900, .8, .14, .04); } }
export const paddle = () => { if (C) burst(0, 'bandpass', 700, .5, .14, .35); };
export const jingle = (up = 1) => { [523, 659, 784, 1047].forEach((f, i, a) => setTimeout(() => blip(up ? f : a[3 - i] * .5, .22, .10, 'triangle'), i * 95)); };

// the metro: rolling noise that follows the speed, the two notes of the doors, the gate, and a voice where the phone has one
export function rumble(k, v = 0) { if (!C) return; if (!N.rail) { if (!k) return; N.rail = chain(noise(4, true), 'lowpass', 160, .5, 0); N.hum = chain(noise(3, false), 'bandpass', 620, 2.2, 0); } const t = C.currentTime, s = Math.min(1, v / 22); N.rail.G.gain.setTargetAtTime(k * (.10 + .55 * s), t, .15); N.rail.F.frequency.setTargetAtTime(90 + 260 * s, t, .2); N.hum.G.gain.setTargetAtTime(k * s * .05, t, .2); N.hum.F.frequency.setTargetAtTime(320 + 640 * s, t, .2); N.city?.G.gain.setTargetAtTime(k ? .012 : .10, t, .5); }
export const chime = (open) => { blip(open ? 784 : 988, .5, .09); setTimeout(() => blip(open ? 988 : 784, .7, .09), 260); };
export const beep = () => { blip(1480, .09, .10); setTimeout(() => blip(1976, .12, .10), 90); };
export function speak(t) { try { const s = window.speechSynthesis; if (!C || !s || N.quiet) return; s.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'en-US'; u.rate = .95; u.volume = .8; s.speak(u); } catch { /* the caption is there anyway */ } }

// the game's own sounds: a count-down beep, a passing rocket, water on fire; and how loud everything is
export const tick = (hi) => blip(hi ? 1318 : 880, hi ? .5 : .16, .14, 'triangle');
export const hiss = () => { if (C) burst(0, 'highpass', 2400, .6, .06, .4); };
export const boom = () => { if (!C) return; burst(0, 'lowpass', 260, .6, .5, 1.1); burst(.10, 'highpass', 3000, .6, .05, .8); };
export function volume(v, voice = true) { LV = .7 * v; N.quiet = !voice; if (C) for (const g of [N.out, N.mus]) g.gain.setTargetAtTime(LV, C.currentTime, .05); }

// weather and nature: rain on the street (duller under a roof), wind, waves near the shore, birds by day and crickets by night
export function nature(rain, wind, sea, bird, night, roof, dt) {
  if (!C) return; const t = C.currentTime; if (!N.rain) { N.rain = chain(noise(4, false), 'lowpass', 5200, .2, 0); N.drip = chain(noise(3, true), 'lowpass', 500, .3, 0); N.sea = chain(noise(5, true), 'lowpass', 700, .3, 0); N.air = chain(noise(4, true), 'bandpass', 320, .6, 0); }
  N.rain.G.gain.setTargetAtTime(rain * (roof ? .035 : .10), t, .4); N.rain.F.frequency.setTargetAtTime(roof ? 900 : 5200, t, .4); N.drip.G.gain.setTargetAtTime(rain * .22, t, .4); N.air.G.gain.setTargetAtTime(wind * (.10 + .05 * Math.sin(t * .7) + .04 * Math.sin(t * 1.9)), t, .3); N.air.F.frequency.setTargetAtTime(300 + 90 * Math.sin(t * .5), t, .3);
  const w = Math.sin(t * .62) * .5 + .5; N.sea.G.gain.setTargetAtTime(sea * (.05 + .30 * w * w), t, .35); N.sea.F.frequency.setTargetAtTime(420 + 900 * w * w, t, .35);
  if (Math.random() < dt * bird * .5) { const f = 2600 + Math.random() * 2200, n = 2 + Math.random() * 4 | 0; for (let i = 0; i < n; i++) setTimeout(() => slide(f * (1 + Math.random() * .1), f * (.75 + Math.random() * .5), .07 + Math.random() * .06, .012 + Math.random() * .014), i * (90 + Math.random() * 60)); }
  if (Math.random() < dt * night * .8) for (let i = 0; i < 6; i++) setTimeout(() => blip(4300, .03, .006, 'triangle'), i * 46);
}
const slide = (a, b, d, g, type = 'sine') => { if (!C) return; const o = C.createOscillator(), G = C.createGain(), t = C.currentTime; o.type = type; o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + d); G.gain.setValueAtTime(.0001, t); G.gain.linearRampToValueAtTime(g, t + d * .2); G.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(G).connect(N.out); o.start(t); o.stop(t + d + .02); };
// near: 0 far away .. 1 overhead
// a vehicle that burns: a deep roar with crackles over it, for as long as it burns. k 0..1
export function flames(k = 0, dt = .016) { if (!C) return; if (!N.fire) { if (!(k > 0)) return; N.fire = [chain(noise(4, true), 'lowpass', 260, .5, 0), chain(noise(3, false), 'bandpass', 780, .4, 0)]; } const t = C.currentTime; N.fire[0].G.gain.setTargetAtTime(.75 * k * (.8 + .3 * Math.random()), t, .12); N.fire[1].G.gain.setTargetAtTime(.055 * k * (.6 + .8 * Math.random()), t, .09); if (Math.random() < dt * 16 * k) burst(Math.random() * .05, Math.random() < .5 ? 'highpass' : 'bandpass', 1500 + Math.random() * 3200, 1, (.05 + .16 * Math.random()) * k, .02 + Math.random() * .04); }
export const whoosh = (k = 1) => { if (C && k > .02) { burst(0, 'lowpass', 520, .5, .55 * k, .7); burst(.04, 'bandpass', 1300, .5, .12 * k, .5); } };
// k: 1 beside it, 0 far off; big: how large the vehicle was. Far away only the low part arrives
export const explode = (k = 1, big = 1) => { if (!C || k < .02) return; const g = .35 + .65 * k; if (k > .35) { burst(0, 'highpass', 700, .4, .75 * k, .14); burst(0, 'bandpass', 1500, .4, .55 * k, .35); } burst(0, 'lowpass', 140 + 620 * k, .5, 1.25 * g, 1.1 + .3 * big); burst(.05, 'lowpass', 95, .6, 1.3 * g, 2.4 + .5 * big); slide(110 / Math.sqrt(big), 26, .9, .85 * g); burst(.9, 'lowpass', 150, .5, .30 * g, 2.6); if (k > .3) for (let i = 0; i < 9; i++) setTimeout(() => { blip(700 + Math.random() * 2400, .09, .06 * k, 'triangle'); burst(0, 'bandpass', 900 + Math.random() * 1500, 2, .14 * k, .06); }, 700 + Math.random() * 1500); };
export const thunder = (near) => { if (!C) return; if (near > .6) burst(0, 'highpass', 900, .4 * near, .5, .25); burst(.04, 'lowpass', 180 + near * 260, .5, .5 + near * .5, 2.6); burst(.7, 'lowpass', 110, .5, .6, 3.2); burst(1.5, 'lowpass', 85, .5, .45, 3.6); };
// animals, a bite, applause, a camera
export const bark = (k = 1, g = .3) => { if (!C) return; for (let i = 0; i < 2; i++) setTimeout(() => { slide(520 * k, 230 * k, .13, g, 'sawtooth'); burst(0, 'bandpass', 900 * k, 1.2, g * .8, .10); }, i * 230); };
export const meow = (g = .10) => { slide(620, 880, .18, g, 'sawtooth'); setTimeout(() => slide(880, 480, .34, g, 'sawtooth'), 150); };
export const pant = () => { if (C) for (let i = 0; i < 6; i++) burst(i * .19, 'bandpass', i & 1 ? 1300 : 1700, .9, .05, .11); };
export const munch = () => { if (C) for (let i = 0; i < 3; i++) burst(i * .16, 'bandpass', 1500 + Math.random() * 900, 1.1, .16, .06); };
export const sip = () => { if (C) burst(0, 'bandpass', 3400, 3, .10, .35); };
// a voice without words: a few syllables of a buzzing tone through two mouth shapes. f: how high the voice is, n: syllables, mood 1: angry
export function babble(f, n, g, mood = 0, pan = 0) {
  if (!C || g < .002 || N.quiet) return; const t0 = C.currentTime + .02, o = C.createOscillator(), G = C.createGain(), a = C.createBiquadFilter(), b = C.createBiquadFilter(), m = C.createGain(), P = C.createStereoPanner?.(); o.type = 'sawtooth'; a.type = b.type = 'bandpass'; a.Q.value = 5; b.Q.value = 7; m.gain.value = .5; G.gain.setValueAtTime(.0001, t0); let t = t0; const F = [[730, 1090], [530, 1840], [390, 1990], [570, 840], [440, 1020], [490, 1350]];
  for (let i = 0; i < n; i++) { const d = (mood ? .11 : .13) + Math.random() * .07, v = F[Math.random() * F.length | 0], k = f > 160 ? 1.16 : 1, p = f * (1 + (mood ? .28 : .10) * Math.sin(i * 1.7 + f) + (i === n - 1 ? (mood ? .15 : -.10) : 0)); o.frequency.setValueAtTime(p * 1.05, t); o.frequency.linearRampToValueAtTime(p * .94, t + d); a.frequency.setTargetAtTime(v[0] * k, t, .02); b.frequency.setTargetAtTime(v[1] * k, t, .02); G.gain.setTargetAtTime(g * (.7 + .3 * Math.random()), t, .018); G.gain.setTargetAtTime(g * .06, t + d * .72, .02); t += d + (Math.random() < .2 ? .07 : 0); }
  G.gain.setTargetAtTime(.0001, t, .03); o.connect(a).connect(G); o.connect(b).connect(m).connect(G); if (P) { P.pan.value = pan; G.connect(P).connect(N.out); } else G.connect(N.out); o.start(t0); o.stop(t + .25); o.onended = () => { (P || G).disconnect(); };
}
export const clap = (sec = 2.4, g = .10) => { if (C) for (let i = 0; i < sec * 16; i++) burst(Math.random() * sec, 'bandpass', 1100 + Math.random() * 900, 1.4, g * (.4 + Math.random()), .05); };
export const shutter = () => { if (!C) return; burst(0, 'highpass', 2500, .8, .25, .03); burst(.09, 'highpass', 1800, .8, .20, .04); };
export const coin = () => { blip(2349, .35, .07, 'triangle'); setTimeout(() => blip(3136, .5, .06, 'triangle'), 70); };
// motorbikes: one turn of each engine is worked out as a string of exhaust beats, then played faster or slower with the revs. k: single (thumps, uneven), four (even, screams), blown (deep four with a compressor that whistles and chirps when the throttle shuts)
const MOTO = { single: { hz: [11, 74], beats: [0, .46], amp: [1, .55], tone: 92, ring: .020, low: 380, high: 1700, grit: .55, g: 1 }, four: { hz: [10, 118], beats: [0, .25, .5, .75], amp: [1, .9, .97, .88], tone: 210, ring: .0075, low: 620, high: 5200, grit: .8, g: .8 }, blown: { hz: [9, 104], beats: [0, .25, .5, .75], amp: [1, .7, .92, .78], tone: 130, ring: .011, low: 480, high: 4200, grit: 1, g: .95, blow: 1 },
  twin: { hz: [6.5, 46], beats: [0, .375], amp: [1, .85], tone: 72, ring: .026, low: 300, high: 1350, grit: .5, g: 1.05 }, thump: { hz: [12, 92], beats: [0], amp: [1], tone: 150, ring: .012, low: 520, high: 3400, grit: .9, g: .8, peak: 520 }, boxer: { hz: [10, 78], beats: [0, .5], amp: [1, .97], tone: 108, ring: .014, low: 360, high: 1800, grit: .35, g: .72, peak: 240 },
  putt: { hz: [13, 60], beats: [0], amp: [1], tone: 190, ring: .010, low: 420, high: 1900, grit: .6, g: .55, peak: 380 }, cvt: { hz: [14, 72], beats: [0], amp: [1], tone: 160, ring: .009, low: 380, high: 1500, grit: .35, g: .5, peak: 300 }, volt: { hz: [10, 60], beats: [], amp: [], tone: 100, ring: .01, low: 900, high: 5000, grit: 0, g: .5, peak: 900, blow: 1, volt: 1 } };
// cars: four, six, eight, ten or twelve cylinders, diesels that rattle, and motors that only hum. eng (fleet.js): [pitch, roughness, whine, depth]. ref: the pitch the numbers here are meant for
const even = (n, a) => ({ beats: Array.from({ length: n }, (_, i) => i / n), amp: a });
const CARS = { i4: { ...even(4, [1, .85, .95, .80]), hz: [6.6, 55], tone: 118, ring: .013, low: 360, high: 2500, grit: .6, g: .62, peak: 320, ref: 1.05 }, v6: { ...even(6, [1, .78, .92, .74, .96, .8]), hz: [6.0, 50], tone: 98, ring: .013, low: 330, high: 2500, grit: .5, g: .64, peak: 240, ref: .9 }, i6: { ...even(6, [1, .93, .97, .9, .98, .92]), hz: [6.4, 58], tone: 150, ring: .010, low: 380, high: 3700, grit: .55, g: .68, peak: 460, ref: 1 },
  v8: { ...even(8, [1, .52, .90, .98, .46, .94, .62, .84]), hz: [5.2, 45], tone: 60, ring: .021, low: 270, high: 1900, grit: .75, g: .92, peak: 125, ref: .68 }, v10: { ...even(10, [1, .84, .95, .88, .98, .82, .94, .9, .97, .86]), hz: [7.6, 64], tone: 210, ring: .0065, low: 480, high: 5400, grit: .5, g: .74, peak: 880, ref: 1.2 }, v12: { ...even(12, Array(12).fill(1).map((_, i) => .94 + .06 * (i % 2))), hz: [7.4, 66], tone: 255, ring: .0055, low: 520, high: 6200, grit: .32, g: .74, peak: 1150, ref: 1.3 },
  d4: { ...even(4, [1, .88, .95, .84]), hz: [6.2, 34], tone: 86, ring: .013, low: 520, high: 1700, grit: 1.7, g: .72, peak: 780, ref: .82 }, d6: { ...even(6, [1, .86, .94, .88, .97, .84]), hz: [4.6, 19], tone: 50, ring: .024, low: 330, high: 1250, grit: 1.9, g: 1.0, peak: 640, ref: .48, blow: 1 }, ev: { ...MOTO.volt, g: .42, ref: 1 } };
const known = {};
// on: engine runs. k: name of the car, sort: one of CARS, eng: its own numbers, pop: it spits when the throttle shuts
export function engine(on, k, sort, eng, rpm = 0, load = 0, pop = 0) {
  if (!on) { motor(false); return; } if (!known[k]) { const B = CARS[sort] || CARS.i4, [p, r, w, d] = eng, q = Math.max(.84, Math.min(1.2, p / B.ref)); known[k] = { ...B, hz: B.hz.map((v) => v * q), tone: B.tone * q, grit: B.grit * (.5 + r), high: B.high * (.8 + .35 * r), lift: 3 + 6 * d, g: B.g * (.85 + .25 * d), blow: B.volt || B.blow || w > .55 ? 1 : 0, wh: Math.max(.4, w * 1.4), pop }; }
  motor(true, k, rpm, load, known[k]);
}
let mk = null, off = 1;
export function motor(on, k = 'single', rpm = 0, load = 0, own = null) {
  if (!C) return; const t = C.currentTime; if (!on) { if (N.moto) N.moto.G.gain.setTargetAtTime(0, t, .12); return; } const D = own || MOTO[k];
  if (mk !== k) {
    if (N.moto) { N.moto.G.gain.setTargetAtTime(0, t, .03); const o = N.moto; setTimeout(() => { for (const s of o.src) s.stop(); o.G.disconnect(); }, 300); }
    const base = 20, sr = C.sampleRate, turns = 12, n = Math.round(sr / base), b = C.createBuffer(1, n * turns, sr), d = b.getChannelData(0); let q = 7; const r = () => (q = (q * 16807) % 2147483647) / 2147483647;      // 12 turns, no two beats quite alike
    for (let c = 0; c < turns; c++) D.beats.forEach((p, i) => { const s = Math.round((c + p + (r() - .5) * .012) * n), a = D.amp[i] * (.86 + r() * .28), f = D.tone * (.97 + r() * .06); for (let j = 0, e = Math.round(sr * D.ring * 7); j < e; j++) { const u = j / sr, w = Math.exp(-u / D.ring), at = Math.min(1, u * 1800); d[(s + j + n * turns) % (n * turns)] += a * at * (w * Math.sin(6.2832 * f * u * (1 + .5 * w)) + .45 * w * w * Math.sin(6.2832 * f * 2.7 * u) + D.grit * .35 * w * w * (r() * 2 - 1)); } });
    let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); if (m) for (let i = 0; i < d.length; i++) d[i] /= m; const S = C.createBufferSource(); S.buffer = b; S.loop = true; const sh = C.createWaveShaper(); sh.curve = Float32Array.from({ length: 257 }, (_, i) => Math.tanh((i / 128 - 1) * 2.2)); const F = C.createBiquadFilter(), P = C.createBiquadFilter(), G = C.createGain(), I = noise(2, false), IF = C.createBiquadFilter(), IG = C.createGain();
    F.type = 'lowpass'; F.Q.value = .8; P.type = 'peaking'; P.frequency.value = D.peak || { four: 900, blown: 420 }[k] || 170; P.Q.value = .9; P.gain.value = D.lift ?? 7; IF.type = 'bandpass'; IF.Q.value = .7; IG.gain.value = 0; G.gain.value = 0; S.connect(sh).connect(P).connect(F).connect(G); I.connect(IF).connect(IG).connect(G); G.connect(N.out); const src = [S, I]; let W, WG; if (D.blow) { W = C.createOscillator(); W.type = 'triangle'; WG = C.createGain(); WG.gain.value = 0; W.connect(WG).connect(G); src.push(W); } for (const s of src) s.start(); N.moto = { S, F, G, IF, IG, W, WG, src }; mk = k;
  }
  const e = N.moto, s = (p, v, c = .045) => p.setTargetAtTime(v, t, c), hz = D.hz[0] + (D.hz[1] - D.hz[0]) * Math.min(1.1, rpm); s(e.S.playbackRate, hz / 20); s(e.F.frequency, D.low + (D.high - D.low) * (.25 * load + .75 * rpm * (.55 + .45 * load)), .07); s(e.IF.frequency, 500 + 2600 * rpm); s(e.IG.gain, .05 * load * (.3 + rpm)); s(e.G.gain, D.g * (.10 + .10 * load + .10 * rpm), .07);
  if (e.W) { s(e.W.frequency, D.volt ? 180 + 1500 * rpm : 1400 + 5200 * rpm, .10); s(e.WG.gain, (D.volt ? .22 : .035 * (D.wh || 1)) * rpm * (.3 + .7 * load)); if (!D.volt && off > .5 && load < .5 && rpm > .4) for (let i = 0; i < 4; i++) burst(i * .055, 'bandpass', 2600 - i * 250, 5, .10 * rpm, .05); } if (D.pop && off > .5 && load < .5 && rpm > .5) for (let i = 0; i < 2 + D.pop * 3; i++) burst(.05 + Math.random() * .42, 'bandpass', 260 + Math.random() * 500, .9, .22 + .2 * Math.random(), .05); off = load;
}
// the metro: one key of the piano in the floor, a door that has not been opened for years, a whale far away
const KEYS = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24, 26];
export const note = (i) => { const f = 261.6 * 2 ** (KEYS[i % 16] / 12); blip(f, .9, .15, 'triangle'); blip(f * 2, .5, .05); blip(f * 3.01, .22, .02); };
export const creak = () => { for (let i = 0; i < 6; i++) setTimeout(() => blip(170 + i * 22 + Math.random() * 30, .09, .035, 'sawtooth'), i * 95); };
export function whale() { if (!C) return; const t = C.currentTime; for (const [d, a, b, l, g] of [[0, 150, 310, 1.9, .16], [2.1, 280, 120, 2.4, .15], [4.9, 190, 420, 1.3, .10], [6.3, 360, 140, 2.6, .12]]) for (const h of [1, 2.01]) { const o = C.createOscillator(), G = C.createGain(); o.frequency.setValueAtTime(a * h, t + d); o.frequency.exponentialRampToValueAtTime(b * h, t + d + l); G.gain.setValueAtTime(.0001, t + d); G.gain.exponentialRampToValueAtTime(g / h / h, t + d + l * .3); G.gain.exponentialRampToValueAtTime(.0001, t + d + l); o.connect(G).connect(N.out); o.start(t + d); o.stop(t + d + l + .05); } }
