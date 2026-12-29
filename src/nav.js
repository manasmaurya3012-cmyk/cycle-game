// Ways round what stands in between, on a grid: for police cars on the airfield and for people on foot in the terminal.
// A step from one square to the next is only allowed where the whole width of whoever walks or drives has room, so nobody is sent through a thin wall.
export class Nav {
  // o: { x0, y0: middle of the first square (map metres), nx, ny, s: size of a square, r: half width of the body, y: height of the feet, skip(shape): does not count, land: not over water }
  constructor(W, o) { Object.assign(this, o); this.W = W; this.n = o.nx * o.ny; this.open = new Uint8Array(this.n); this.go_ = new Uint8Array(this.n); this.ready = false; this.it = this.make(); this.memo = new Map(); }
  *make() {
    const { W, nx, ny, s, r, x0, y0 } = this, at = { y: this.y }, f = (q) => q.yaw === undefined && !q.shape && q.kind !== 'person' && q.kind !== 'player' && !this.skip?.(q), free = (x, y) => !W.hit(x, -y, r, at, f);
    for (let j = 0; j < ny; j++) { for (let i = 0; i < nx; i++) { const x = x0 + i * s, y = y0 + j * s; this.open[j * nx + i] = free(x, y) && !(this.land && W.height(x, -y) < -.6) ? 1 : 0; } yield; }
    // bit 1: to the east, 2: to the north; the other two directions are read from the neighbour
    for (let j = 0; j < ny; j++) { for (let i = 0; i < nx; i++) { const k = j * nx + i; if (!this.open[k]) continue; const x = x0 + i * s, y = y0 + j * s; if (i + 1 < nx && this.open[k + 1] && free(x + s / 2, y)) this.go_[k] |= 1; if (j + 1 < ny && this.open[k + nx] && free(x, y + s / 2)) this.go_[k] |= 2; } yield; }
  }
  // works on the grid for some milliseconds; true when it is done
  tick(ms) { if (this.ready) return true; const t = performance.now(); do { if (this.it.next().done) { this.ready = true; this.it = null; return true; } } while (performance.now() - t < ms); return false; }
  has(x, y) { const i = Math.round((x - this.x0) / this.s), j = Math.round((y - this.y0) / this.s); return i >= 0 && j >= 0 && i < this.nx && j < this.ny; }
  // the open square at or near a spot, -1 if there is none; D: only one that this field reaches
  cell(x, y, D, far = 3) { const a = Math.round((x - this.x0) / this.s), b = Math.round((y - this.y0) / this.s); let best = -1, m = 1e9; for (let j = Math.max(0, b - far); j <= Math.min(this.ny - 1, b + far); j++) for (let i = Math.max(0, a - far); i <= Math.min(this.nx - 1, a + far); i++) { const k = j * this.nx + i; if (!this.open[k] || !this.go_[k] && !(i && this.go_[k - 1] & 1) && !(j && this.go_[k - this.nx] & 2) || D && D[k] === 65535) continue; const d = Math.hypot(this.x0 + i * this.s - x, this.y0 + j * this.s - y); if (d < m) { m = d; best = k; } } return best; }
  // how far every square is from the nearest of these spots
  field(P) {
    const G = P.map(([x, y]) => this.cell(x, y)).filter((k) => k >= 0), key = G.join(); if (!G.length) return null; const old = this.memo.get(key); if (old) return old; const D = new Uint16Array(this.n).fill(65535), { nx, go_ } = this, Q = [[], [], [], []]; for (const k of G) { D[k] = 0; Q[0].push(k); }
    for (let d = 0, idle = 0; idle < 4; d++) { const L = Q[d & 3]; if (!L.length) { idle++; continue; } idle = 0; for (let h = 0; h < L.length; h++) { const k = L[h]; if (D[k] !== d) continue; const e = go_[k] & 1, n = go_[k] & 2, w = k % nx && go_[k - 1] & 1, s = k >= nx && go_[k - nx] & 2, put = (q, c) => { if (D[q] > d + c) { D[q] = d + c; Q[(d + c) & 3].push(q); } }; if (e) put(k + 1, 2); if (w) put(k - 1, 2); if (n) put(k + nx, 2); if (s) put(k - nx, 2); if (e && n && go_[k + 1] & 2 && go_[k + nx] & 1) put(k + nx + 1, 3); if (w && n && go_[k - 1] & 2 && go_[k + nx - 1] & 1) put(k + nx - 1, 3); if (e && s && go_[k - nx + 1] & 2 && go_[k - nx] & 1) put(k - nx + 1, 3); if (w && s && go_[k - nx - 1] & 2 && go_[k - nx - 1] & 1) put(k - nx - 1, 3); } L.length = 0; }
    if (this.memo.size > 5) this.memo.delete(this.memo.keys().next().value); this.memo.set(key, D); return D;
  }
  // from (x, y) n squares down the field: [x, y, metres still to go], null where the field does not reach
  step(D, x, y, n = 2) { let k = this.cell(x, y, D); if (k < 0) return null; const { nx, go_ } = this, d0 = D[k]; for (; n > 0 && D[k] > 0; n--) { let b = k, m = D[k]; const e = go_[k] & 1, u = go_[k] & 2, w = k % nx && go_[k - 1] & 1, s = k >= nx && go_[k - nx] & 2, see = (q) => { if (D[q] < m) { m = D[q]; b = q; } }; if (e && u && go_[k + 1] & 2 && go_[k + nx] & 1) see(k + nx + 1); if (w && u && go_[k - 1] & 2 && go_[k + nx - 1] & 1) see(k + nx - 1); if (e && s && go_[k - nx + 1] & 2 && go_[k - nx] & 1) see(k - nx + 1); if (w && s && go_[k - nx - 1] & 2 && go_[k - nx - 1] & 1) see(k - nx - 1); if (e) see(k + 1); if (w) see(k - 1); if (u) see(k + nx); if (s) see(k - nx); if (b === k) break; k = b; } return [this.x0 + (k % nx) * this.s, this.y0 + (k / nx | 0) * this.s, d0 * this.s / 2]; }
}
