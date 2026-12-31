// A way round whatever stands there, for people on foot. The city is far too big, and too much of it can be knocked over, for one map of all ways; so the few metres that matter
// are looked at when somebody needs them: A* on squares of 40 cm, each asked for only once, then the bends are pulled straight.
const S = .4, N = 64, M = N / 2, cost = new Float32Array(N * N), from = new Int16Array(N * N), seen = new Int32Array(N * N), wall = new Int8Array(N * N), mark = new Int32Array(N * N), DX = [1, -1, 0, 0, 1, 1, -1, -1], DZ = [0, 0, 1, -1, 1, -1, 1, -1]; let turn = 0;
const heap = [], key = []; const push = (k, f) => { let i = heap.length; heap.push(k); key.push(f); while (i) { const p = (i - 1) >> 1; if (key[p] <= f) break; heap[i] = heap[p]; key[i] = key[p]; i = p; } heap[i] = k; key[i] = f; }, pop = () => { const r = heap[0], k = heap.pop(), f = key.pop(), n = heap.length; if (n) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && key[c + 1] < key[c]) c++; if (key[c] >= f) break; heap[i] = heap[c]; key[i] = key[c]; i = c; } heap[i] = k; key[i] = f; } return r; };
export const FIRM = (s) => s.kind !== 'person' && s.kind !== 'player';
export class Way {
  constructor(world) { this.W = world; this.left = 0; this.n = 0; this.ms = 0; }
  // P: people who stand in the way [{ x, z }]. Gives the corners of the way [[x, z], …], null if there is none within twelve metres
  find(x, z, tx, tz, me, P = [], r = .28) {
    if (Math.abs(tx - x) > 12 || Math.abs(tz - z) > 12) { const l = Math.hypot(tx - x, tz - z), k = 11 / l; tx = x + (tx - x) * k; tz = z + (tz - z) * k; }
    const W = this.W, t0 = performance.now(), h0 = W.height(x, z), id = ++turn, at = { y: h0 }, road = h0 > .08, X = (i) => x + (i - M) * S, Z = (j) => z + (j - M) * S, still = P.filter((q) => q !== me && Math.abs(q.x - x) < 13 && Math.abs(q.z - z) < 13); this.left--; this.n++;
    const look = (k) => { if (mark[k] === id) return wall[k]; mark[k] = id; const u = X(k % N), w = Z(k / N | 0), h = W.height(u, w); let v = h < -.6 && h < h0 - .6 ? 1 : W.hit(u, w, r, at, FIRM) ? 1 : road && h < .08 ? 2 : 0; if (v !== 1) for (const q of still) if (Math.abs(q.x - u) < .52 && Math.abs(q.z - w) < .52) { v = 1; break; } wall[k] = v; return v; };
    const gi = Math.round((tx - x) / S) + M, gj = Math.round((tz - z) / S) + M; let goal = -1; for (let d = 0; d < 4 && goal < 0; d++) for (let j = -d; j <= d && goal < 0; j++) for (let i = -d; i <= d; i++) if (Math.max(Math.abs(i), Math.abs(j)) === d) { const a = gi + i, b = gj + j; if (a > 0 && b > 0 && a < N - 1 && b < N - 1 && look(b * N + a) === 0) { goal = b * N + a; break; } }
    if (goal < 0) return null; const Gi = goal % N, Gj = goal / N | 0, est = (i, j) => { const a = Math.abs(i - Gi), b = Math.abs(j - Gj); return Math.max(a, b) + .414 * Math.min(a, b); }, s0 = M * N + M; heap.length = key.length = 0; cost[s0] = 0; seen[s0] = id; from[s0] = -1; push(s0, est(M, M)); let ok = false;
    for (let n = 0; heap.length && n < 1100; n++) {
      const k = pop(), i = k % N, j = k / N | 0; if (k === goal) { ok = true; break; } const c = cost[k]; if (c < 0) continue;
      for (let q = 0; q < 8; q++) { const a = i + DX[q], b = j + DZ[q]; if (a < 1 || b < 1 || a >= N - 1 || b >= N - 1) continue; const m = b * N + a, v = look(m); if (v === 1 || q > 3 && (look(j * N + a) === 1 || look(b * N + i) === 1)) continue; const e = c + (q > 3 ? 1.414 : 1) * (v === 2 ? 5 : 1); if (seen[m] !== id || e < cost[m] - 1e-4) { seen[m] = id; cost[m] = e; from[m] = k; push(m, e + est(a, b)); } }
    }
    this.ms = performance.now() - t0; if (!ok) return null; const L = []; for (let k = goal; k >= 0; k = from[k]) L.push(k); L.reverse();
    // straight on wherever nothing is in between
    const clear = (a, b) => { const i = a % N, j = a / N | 0, u = b % N - i, w = (b / N | 0) - j, n = Math.ceil(Math.hypot(u, w) * 1.6), v0 = look(a); for (let q = 1; q < n; q++) { const c = Math.round(i + u * q / n), d = Math.round(j + w * q / n), v = look(d * N + c); if (v === 1 || v !== v0 && v === 2) return false; } return true; }, O = []; let a = 0; while (a < L.length - 1) { let b = Math.min(L.length - 1, a + 24); while (b > a + 1 && !clear(L[a], L[b])) b--; O.push([X(L[b] % N), Z(L[b] / N | 0)]); a = b; } return O;
  }
}
