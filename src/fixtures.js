// Who plays whom and when. Eight clubs of Harbor City (all made up), two matches a day; football and cricket take turns by the day, and every third night a concert
export const TEAMS = [
  { n: 'Harbor Herons', s: 'HER', top: [.05, .20, .62], low: [.93, .93, .92], acc: [.95, .78, .20], sock: [.05, .20, .62], pat: 1, power: 1.05 },
  { n: 'Lantern Foxes', s: 'FOX', top: [.90, .36, .05], low: [.12, .12, .14], acc: [.97, .95, .90], sock: [.90, .36, .05], pat: 2, power: 1.02 },
  { n: 'Old Town Owls', s: 'OWL', top: [.42, .12, .52], low: [.95, .95, .95], acc: [.98, .85, .30], sock: [.42, .12, .52], pat: 3, power: .98 },
  { n: 'Beach Kites', s: 'KIT', top: [.98, .80, .10], low: [.04, .35, .55], acc: [.04, .42, .62], sock: [.98, .80, .10], pat: 3, power: .97 },
  { n: 'Northport Anchors', s: 'ANC', top: [.78, .06, .08], low: [.92, .92, .92], acc: [.95, .95, .95], sock: [.12, .12, .14], pat: 1, power: 1.04 },
  { n: 'Moonwell Moths', s: 'MTH', top: [.10, .11, .14], low: [.10, .11, .14], acc: [.30, .90, .85], sock: [.30, .90, .85], pat: 2, power: 1 },
  { n: 'Palm Bay Parrots', s: 'PAR', top: [.05, .52, .22], low: [.96, .96, .94], acc: [.98, .86, .18], sock: [.05, .52, .22], pat: 0, power: .96 },
  { n: 'Hilltop Goats', s: 'GOA', top: [.94, .94, .95], low: [.15, .18, .32], acc: [.82, .12, .20], sock: [.94, .94, .95], pat: 3, power: 1.01 }];
const NAMES = 'Kavi Arno Teo Milan Ravi Otis Nuri Dario Joss Emre Pavel Tariq Lio Bram Yusuf Kojo Sami Felix Anand Hugo Zane Imran Nico Dev Oren Rafi Tobin Vikram Cato Jalen Arman Bodhi Luka Farid Mateo Kiran Soren Idris Nilo Rohan Uri Basil Omar Tomas Ajay Remy Gael Harun Ilya Jonas Kabir Levi Manu Noor Pablo Quin Rishi Silas Tarun Vito Wren Xavi Yash Ziad Aldo Benno Caleb Dilip Elio Faiz Goran Hasan Ishan Jared Kenji Leif Marek Neel Orlin Pranav Rune Samir Tenzin Umar Varun Wasim Yael Zubin'.split(' ');
export const nameOf = (team, n) => NAMES[(team * 11 + n) % NAMES.length];
const PAIR = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 4], [1, 5], [2, 6], [3, 7], [0, 7], [1, 2], [3, 4], [5, 6], [0, 3], [1, 6], [2, 5], [4, 7]];
export const DAY = 11, NIGHT = 18.5;
export const concert = (day) => day % 3 === 2;
export function fixtures(day) { const [a, b] = PAIR[(day * 2) % PAIR.length], [c, d] = PAIR[(day * 2 + 1) % PAIR.length], sport = day % 2 ? 'cricket' : 'football', L = [{ id: day * 2, day, at: DAY, sport, a, b }]; if (concert(day)) L.push({ id: day * 2 + 1, day, at: 19, sport: 'concert', a: c, b: d }); else L.push({ id: day * 2 + 1, day, at: NIGHT, sport, a: c, b: d, night: 1 }); return L; }
export const clock = (h) => { const m = Math.round((h % 24) * 60) % 1440; return `${String(m / 60 | 0).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
export const titleOf = (f) => f.sport === 'concert' ? 'Night concert: The Paper Lanterns' : `${TEAMS[f.a].n} v ${TEAMS[f.b].n}`;
