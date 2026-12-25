// How sharply things turn. One place for the cycle, the motorbikes and everything on four wheels.
const cut = (v, a, b) => Math.max(a, Math.min(b, v));
// the slider in the settings: .4 low, 1 normal, 2 very high
export const turning = { k: 1 };
export const WORDS = (v) => v < .65 ? 'Low' : v < .95 ? 'Medium' : v < 1.25 ? 'Normal' : v < 1.65 ? 'High' : 'Very high';
// the tightest curve (1 / metres) at a speed. tight: as far as the bars or the wheels go. grip: m/s2, given out freely up to town speed and carefully on a fast road
export const curve = (sp, tight, grip) => { const T = turning.k; return Math.min(tight * Math.sqrt(T), (1.4 + .6 * T) / Math.max(sp, 1), grip * (2.3 - .9 * cut((sp - 12) / 24, 0, 1)) * T / Math.max(sp, 1) ** 2); };
// wheels of a car turn this far, long ones a little further
export const lock = (s) => { const wb = s.axF - s.axR; return Math.tan(s.L > 7 ? .86 : s.L > 5.2 ? .78 : .68) / wb; };
// the thumb asks, the steering follows: quick in town, calmer at speed
export const steer = (st, ask, sp, dt) => { const r = (ask ? Math.sign(ask) !== Math.sign(st) && Math.abs(st) > .03 ? 9 : 4.6 * Math.sqrt(turning.k) : 5.5) * (1 - .45 * Math.min(1, sp / 40)) * dt; return st + cut(ask - st, -r, r); };
export const bite = (st) => st * (.55 + .45 * Math.abs(st));
// a rider leans into the curve, but never lies down on the road
export const tilt = (a, most) => { const l = Math.atan(a / 9.81); return most * Math.tanh(l / most); };
