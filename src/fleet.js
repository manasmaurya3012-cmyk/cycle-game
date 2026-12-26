// The fleet: which cars there are, how each drives, in what colours, and where one meets them. Only data in here. The models come from tools/fleet.py (assets/fleet), carlook.js draws them, livery.js has what is painted on them and their wheels.
// from: whose body it has. a: power, top: m/s, b: brakes, g: grip, lean, cd and ch: distance and height of the camera, m: tonnes. cls: what sort of car it is, w: how often one meets it (town, rich quarter, harbour)
// eng: the voice of the engine [pitch, roughness, whine, depth], see audio.js. dr: how readily the tail comes round
const C = (name, cls, a, top, b, g, lean, cd, ch, m, w, eng, o = {}) => ({ name, cls, a, top, b, g, lean, cd, ch, m, w, eng, ...o });
export const FLEET = {
  sedan: C('Kesar saloon', 'Sedan', 4.5, 47, 9.2, 7.8, 1, 5.7, 1.9, 1.5, [30, 14, 18], [1, .5, .2, .5]),
  hatch: C('Mango hatch', 'Hatchback', 4.1, 41, 9.4, 8.0, .95, 5.2, 1.85, 1.15, [24, 6, 14], [1.18, .55, .25, .4]),
  suv: C('Neem SUV', 'SUV', 4.2, 44, 8.7, 6.9, 1.4, 5.9, 2.15, 2.0, [20, 14, 12], [.88, .5, .2, .65]),
  van: C('Work van', 'Van', 3.0, 35, 7.6, 5.8, 1.7, 7.0, 2.6, 2.3, [7, 2, 22], [.80, .8, .1, .7]),
  sedan_taxi: C('City taxi', 'Taxi', 4.2, 43, 9.0, 7.6, 1.05, 5.7, 1.9, 1.6, [9, 8, 3], [.96, .6, .2, .5], { from: 'sedan', wheel: 4, liv: 'taxi', on: ['taxi', -.25], tint: [.72, .40, .012] }),
  police: C('Patrol car', 'Police', 6.0, 58, 10.4, 8.8, .85, 5.7, 1.9, 1.7, 0, [.92, .7, .3, .6], { from: 'sedan', wheel: 5, liv: 'police', on: ['police', -.22], siren: 1, tint: [.012, .022, .06] }),
  ambulance: C('Ambulance', 'Ambulance', 4.0, 43, 8.4, 6.4, 1.6, 7.0, 2.6, 2.9, 0, [.84, .75, .2, .7], { from: 'van', wheel: 4, liv: 'ambulance', on: ['ambulance', .55], siren: 1, tint: [.82, .82, .80] }),
  nawab: C('Nawab', 'Sedan', 5.9, 60, 9.8, 8.0, .9, 6.0, 1.95, 2.1, [3, 14, 1], [.78, .3, .25, .8]),
  purana: C('Purana', 'Sedan', 3.4, 36, 7.4, 6.6, 1.45, 5.5, 1.85, 1.2, [7, 1, 5], [.90, .95, .05, .5]),
  chhotu: C('Chhotu EV', 'Hatchback', 4.0, 33, 8.8, 7.4, 1.0, 4.8, 1.85, .95, [10, 6, 2], [1, 0, 1, .1]),
  josh: C('Josh R', 'Hatchback', 6.2, 57, 10.8, 9.4, .7, 5.1, 1.75, 1.3, [5, 5, 3], [1.10, .85, .5, .6]),
  sher: C('Sher', 'SUV', 6.6, 63, 10.2, 8.4, 1.05, 6.0, 2.05, 2.3, [4, 14, 1], [.74, .75, .35, .85]),
  safar: C('Safar', 'SUV', 4.3, 43, 9.0, 7.4, 1.25, 5.5, 2.0, 1.5, [14, 8, 6], [1.02, .5, .25, .5]),
  jungli: C('Jungli', 'Off-road', 4.4, 38, 8.4, 6.8, 1.7, 5.6, 2.15, 1.8, [3, 5, 8], [.82, .9, .1, .7], { mud: 1 }),
  dumdaar: C('Dumdaar', 'Pickup', 5.0, 47, 8.6, 6.9, 1.4, 6.6, 2.2, 2.4, [7, 5, 16], [.70, .85, .15, .9], { mud: .6 }),
  mazdoor: C('Mazdoor 64', 'Pickup', 3.8, 36, 7.2, 6.2, 1.6, 6.0, 2.05, 1.6, [4, 2, 9], [.72, 1, 0, .8]),
  bijli: C('Bijli S', 'Sports', 7.4, 66, 11.2, 10.0, .6, 5.0, 1.65, 1.4, [2, 8, 1], [1.04, .8, .4, .7]),
  vajra: C('Vajra', 'Supercar', 9.6, 82, 12.6, 11.6, .4, 5.0, 1.55, 1.4, [0, 4, 0], [1.22, .7, .7, .8]),
  agni: C('Agni 12', 'Supercar', 9.2, 84, 12.2, 11.2, .42, 5.0, 1.6, 1.45, [0, 4, 0], [1.34, .55, .6, .7]),
  bhim: C('Bhim 427', 'Muscle', 7.9, 62, 9.4, 8.2, 1.1, 5.7, 1.85, 1.75, [3, 5, 4], [.60, 1, .1, 1], { dr: 1.25 }),
  dhoom: C('Dhoom drift', 'Drift', 7.6, 60, 10.6, 8.4, .6, 5.4, 1.75, 1.3, [2, 3, 3], [.98, 1, .8, .7], { dr: 1.7, liv: 'dhoom' }),
  hawa: C('Hawa', 'Convertible', 6.8, 64, 10.4, 9.2, .75, 5.3, 1.7, 1.65, [2, 9, 0], [.86, .5, .3, .7]),
  tez: C('Tez 60', 'Convertible', 6.0, 54, 9.6, 9.0, .85, 4.7, 1.6, .85, [1, 4, 1], [1.12, .95, .1, .5]),
  raftar: C('Raftar GT', 'Racing', 10.6, 80, 13.6, 13.2, .3, 5.4, 1.65, 1.2, 0, [1.10, 1, .8, .9], { liv: 'raftar', from: 'raftar' }),
  teer: C('Teer LM', 'Racing', 11.0, 88, 14.0, 13.6, .25, 5.5, 1.65, 1.1, 0, [1.42, .8, .9, .7], { liv: 'teer' }),
  pahadi: C('Pahadi rally', 'Rally', 7.8, 58, 11.4, 10.2, .85, 5.2, 1.8, 1.25, [1, 1, 1], [1.06, 1, .9, .7], { liv: 'pahadi', mud: 1, dr: 1.2, rwheel: 0 }),
  // the big ones. A town bus is no racing car: slow to start, long to stop, and it leans
  bus: C('City bus', 'City bus', 1.9, 25, 6.4, 4.6, 1.5, 12.4, 4.0, 11, 0, [.50, .8, .25, .9], { tints: [[.70, .73, .75], [.70, .73, .75], [.03, .20, .30], [.05, .24, .13]] }),
  decker: C('Double-decker', 'Double-decker bus', 1.7, 22, 6.0, 4.1, 1.9, 13.2, 5.2, 14, 0, [.47, .8, .2, .95], { tints: [[.46, .012, .016], [.46, .012, .016], [.02, .08, .26]] }),
  coach: C('Kesar Express coach', 'Coach', 2.2, 32, 6.8, 5.0, 1.35, 12.6, 4.4, 13, 0, [.52, .6, .35, .9], { tints: [[.72, .72, .70], [.20, .014, .03], [.02, .03, .07], [.30, .31, .32]] }),
  school: C('School bus', 'School bus', 1.8, 23, 6.2, 4.4, 1.6, 12.2, 4.0, 10, 0, [.55, 1, .1, .8], { tints: [[.76, .36, .008]] }),
  truck: C('Sitara lorry', 'Box truck', 2.1, 28, 6.2, 4.4, 1.5, 11.2, 4.0, 9, 0, [.48, 1, .15, .9], { tints: [[.02, .08, .26], [.46, .09, .02], [.04, .17, .10], [.42, .015, .014], [.55, .55, .53]] }),
  tipper: C('Pahaad tipper', 'Tipper truck', 1.8, 24, 5.8, 4.2, 1.5, 11.2, 3.9, 13, 0, [.44, 1.1, .1, 1], { mud: .5, tints: [[.62, .22, .012], [.66, .40, .02], [.05, .15, .10]] }),
  tanker: C('Doodh tanker', 'Tanker truck', 1.9, 27, 6.0, 4.0, 1.7, 11.4, 3.9, 12, 0, [.42, 1.1, .2, 1], { tints: [[.34, .012, .016], [.02, .05, .20], [.02, .02, .022], [.03, .14, .08]] }),
  firetruck: C('Fire engine', 'Fire engine', 2.9, 32, 7.0, 5.0, 1.3, 11.0, 3.8, 12, 0, [.50, .9, .35, .95], { siren: 1, tint: [.44, .010, .012] }),
};
export const BUSES = ['bus', 'decker', 'coach', 'school'], LORRIES = ['truck', 'tipper', 'tanker'];
// what is under the bonnet (CARS in audio.js), and which horn. pop: it spits fire when the throttle shuts
const MOTOR = { Hatchback: 'i4', Sedan: 'i4', SUV: 'v6', Van: 'd4', Taxi: 'i4', Police: 'v8', Ambulance: 'd4', 'Off-road': 'd4', Pickup: 'v8', Sports: 'i6', Supercar: 'v12', Racing: 'v10', Rally: 'i4', Muscle: 'v8', Drift: 'i6', Convertible: 'v6' };
const HORNS = { Hatchback: 'small', Van: 'van', Ambulance: 'van', Pickup: 'loud', 'Off-road': 'loud', Muscle: 'loud', Supercar: 'race', Racing: 'race', Drift: 'race', Rally: 'race', Convertible: 'grand' };
const OWNV = { nawab: ['v12', 'grand'], purana: ['i4', 'old'], chhotu: ['ev', 'small'], sher: ['v8', 'grand'], vajra: ['v10', 'race'], bus: ['d6', 'bus'], decker: ['d6', 'bus'], coach: ['d6', 'air'], school: ['d6', 'van'], truck: ['d6', 'air'], tipper: ['d6', 'air'], tanker: ['d6', 'air'], firetruck: ['d6', 'air'], shola: ['i6', 'car', [1, .8, .2, .7], .4], toofan: ['v6', 'grand', [.95, .6, .5, .7]], parbat: ['v6', 'grand', [.84, .4, .2, .7]], lehar: ['v10', 'race', [1.15, .7, .5, .8], .5], garjan: ['v8', 'loud', [.64, 1, .1, 1], .8], chattan: ['v8', 'loud', [.74, .7, .1, .8]], chandni: ['v12', 'grand', [1.2, .4, .3, .8]] };
// [name, sort of engine, its numbers, how much it pops, horn]
export const voice = (() => { const M = {}; return (k) => M[k] ||= (() => { const f = FLEET[k], o = OWNV[k] || []; return [k, o[0] || MOTOR[f?.cls] || 'i4', o[2] || f?.eng || [1, .5, .2, .5], o[3] ?? ({ Muscle: .8, Drift: 1, Rally: 1, Racing: .8, Supercar: .6 }[f?.cls] || 0), o[1] || HORNS[f?.cls] || 'car']; })(); })();
export const BASIC = ['sedan', 'hatch', 'suv', 'van'], FILES = Object.keys(FLEET).filter((k) => !FLEET[k].from || FLEET[k].from === k);
// what colours they come in: many quiet ones, some loud
const Q = [[.012, .012, .014], [.012, .012, .014], [.09, .09, .095], [.36, .365, .37], [.36, .365, .37], [.74, .74, .72], [.74, .74, .72], [.014, .035, .11], [.03, .09, .24], [.30, .012, .010], [.13, .008, .014], [.030, .075, .050], [.26, .21, .15], [.10, .17, .22], [.42, .10, .012], [.05, .26, .25]],
  L = [[.62, .012, .008], [.70, .36, .006], [.012, .09, .50], [.70, .14, .004], [.24, .50, .012], [.012, .012, .014], [.78, .78, .76], [.012, .24, .26], [.20, .012, .26], [.36, .365, .37], [.50, .02, .16]], OLD = [[.36, .30, .18], [.10, .28, .27], [.52, .48, .38], [.30, .05, .03], [.22, .30, .16], [.42, .24, .05], [.10, .14, .26]];
export function colour(k, r) { const f = FLEET[k]; if (f?.tint) return f.tint; if (f?.tints) return f.tints[Math.min(f.tints.length - 1, r * f.tints.length | 0)]; const P = ['purana', 'mazdoor', 'tez'].includes(k) ? OLD : ['Sports', 'Supercar', 'Drift', 'Racing', 'Muscle', 'Convertible'].includes(f?.cls) || k === 'josh' ? L : k === 'pahadi' ? [[.74, .74, .72], [.70, .36, .006], [.012, .09, .50]] : Q; return P[Math.min(P.length - 1, r * P.length | 0)]; }
// which cars one meets in this part of town: a few kinds to a quarter, so that the graphics chip has little to change. zone: 0 town, 1 rich, 2 harbour
const hsh = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
export function mix(x, y, zone = 0, ok = () => true) { const u = Math.floor(x / 170), v = Math.floor(y / 170), W = {}; Object.keys(FLEET).forEach((k, i) => { const f = FLEET[k]; if (!f.w || !ok(k)) return; const w = f.w[zone]; if (w && (i < 5 || hsh(u * 7 + i, v * 3 - i) < (w > 8 ? .55 : .34))) W[k] = i < 5 ? w : w * 2; }); return W; }
// a colour and a finish in one number each, see material() in carlook.js. finish: 0 metallic, 1 plain gloss, 2 matt, 3 chrome
export const dye = (c) => Math.max(1, c.reduce((s, v, i) => s + Math.round(Math.sqrt(Math.min(1, Math.max(0, v))) * 63) * 64 ** i, 0));
