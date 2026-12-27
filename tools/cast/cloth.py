"""The tailor: cuts a garment, drapes it, makes the light version for the game and its pictures.
usage: python cloth.py m:hoodie f:tee ...      -> $SCRATCH/cast/<k>_<name>.npz + _c.png (grey cloth, alpha: 1 can be dyed) + _n.png (folds)"""
from drape import *
from wardrobe import knit, noise, band, maps, pack, islands, pieces, unlined, dye
import wardrobe, time
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt
folk.R = RH; T0 = time.time()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, 'f8') - a) / (b - a), 0, 1))
class Frame:          # the measures of a body, in MakeHuman's own pose
    def __init__(s, F):
        J = F.J0; s.F = F; s.J = J; s.sh, s.el, s.wr = J['upperarm01.L____head'], J['lowerarm01.L____head'], J['wrist.L____head']; s.NK = J['neck01____head'][1]; s.nz = J['neck01____head'][2]; s.hip = J['upperleg01.L____head'][1]; s.th, s.kn, s.an = J['upperleg01.L____head'], J['lowerleg01.L____head'], J['foot.L____head']; s.v = s.wr - s.sh; s.L = np.linalg.norm(s.v); s.v = s.v / s.L; s.crotch = s.hip - .45
    def arm(s, q):           # an arm is what lies further out than the shoulder and close to the line of the arm: broad hips are no arm
        ax = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1); return np.clip((ax[..., 0] - s.sh[0] - .1) / .5, 0, 1) * np.clip((1.75 - np.linalg.norm(s.off(ax), axis=-1)) / .3, 0, 1)
    def along(s, q): return (np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1) - s.sh) @ s.v / s.L       # 0 shoulder, 1 wrist
    def off(s, ax):          # from the middle of the (bent) arm to a point; ax already on the left side
        t = (ax - s.sh) @ s.v; te = (s.el - s.sh) @ s.v; k = np.clip(np.where(t < te, t / te, (s.L - t) / (s.L - te)), 0, 1); b = s.el - s.sh - te * s.v; return ax - s.sh - t[..., None] * s.v - k[..., None] * b
def hang(M, d, f=.96, drop=0., ease=.0, wide=0., low=None):
    """the trunk falls straight from the chest (and shoulder blades) instead of following the waist"""
    p = d['p']; a = M.arm(p); c = np.array([0, M.nz + .15]); v = p[:, [0, 2]] - c; r = np.linalg.norm(v, axis=1); g = np.arctan2(v[:, 0], v[:, 1]); top = M.sh[1] - 1.0; q = p.copy(); m = (a < .2) & (p[:, 1] < top); n = 48; R = np.zeros(n); b = ((g + np.pi) / (2 * np.pi) * n).astype(int) % n; z = (np.abs(p[:, 1] - top) < .55) & (a < .5)
    np.maximum.at(R, b[z], r[z]); R = np.maximum(R, np.median(R[R > 0]) * .8)
    from scipy.spatial import ConvexHull      # taut like a belt round the chest: no cloth in its hollows
    th = (np.arange(n) + .5) / n * 2 * np.pi - np.pi; H2 = np.stack([np.sin(th) * R, np.cos(th) * R], 1); h = H2[ConvexHull(H2).vertices]; h2 = np.roll(h, -1, 0)
    for j, a_ in enumerate(th):
        u = np.array([np.sin(a_), np.cos(a_)]); e = h2 - h; D = u[0] * -e[:, 1] + u[1] * e[:, 0]; t_ = (h[:, 0] * -e[:, 1] + h[:, 1] * e[:, 0]) / np.where(np.abs(D) < 1e-9, 1e-9, D); k_ = np.where(np.abs(e[:, 0]) > np.abs(e[:, 1]), (u[0] * t_ - h[:, 0]) / np.where(np.abs(e[:, 0]) < 1e-9, 1e-9, e[:, 0]), (u[1] * t_ - h[:, 1]) / np.where(np.abs(e[:, 1]) < 1e-9, 1e-9, e[:, 1])); ok = (t_ > 0) & (k_ > -1e-6) & (k_ < 1 + 1e-6); R[j] = t_[ok].max() if ok.any() else R[j]
    R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
    gb = (g + np.pi) / (2 * np.pi) * n - .5; i = np.floor(gb).astype(int); t = gb - i; Rt = R[i % n] * (1 - t) + R[(i + 1) % n] * t; k = ss(top + .35, top - .7, p[:, 1]) * (1 - a) * (1 if low is None else ss(low, low + 1.1, p[:, 1])); w = 1 + wide * k; nr = np.maximum(r, Rt * f) * w; nr = r + (nr - r) * k; q[:, [0, 2]] = c + v / np.maximum(r, 1e-6)[:, None] * nr[:, None]; return dict(d, p=q)
def cutrest(M, q0, sleeve=.12, body=.06, cuff=.40, cuffw=.75, hem=.12, hemw=.5, girth=0., arm_g=0., uneven=.02, seed=1, cuffat=.96, ywaist=0):
    """the shape the cloth was cut to: longer sleeves and body than the wearer, narrow bands"""
    s = np.where(q0[:, 0] < 0, -1., 1.); ax = q0 * np.stack([s, s * 0 + 1, s * 0 + 1], 1); a = M.arm(q0); t = (ax - M.sh) @ M.v; r = M.off(ax); mid = ax - M.sh - t[:, None] * M.v - r; cu = ss(M.L * cuffat - cuffw, M.L * cuffat - cuffw + .15, t) * a if cuff else 0 * a; R = ax.copy()
    ra = M.sh + (t * (1 + sleeve))[:, None] * M.v + mid + r * ((1 + arm_g) * (1 - cuff * cu))[:, None]; R = R * (1 - a[:, None]) + ra * a[:, None]; b = 1 - a; y = ax[:, 1]; ys = M.sh[1] - .8; y0 = q0[:, 1].min(); he = ss(y0 + hemw + .08, y0 + hemw - .08, y) * b if hem else 0 * b; ny = np.where(y < ys, ys + (y - ys) * (1 + body), y); R[:, 1] += (ny - y) * b; k = 1 + (girth * ss(ys + 1, ys, y) - hem * he) * b; R[:, 0] *= k; zc = M.nz; R[:, 2] = zc + (R[:, 2] - zc) * k; R[:, 0] *= s
    R += np.stack([noise(q0, 1.1, seed + i) for i in range(3)], 1) * uneven * 3; return R
# ---------------------------------------------------------------- pieces that are added to a pattern
def loops(d):          # its open edges as rings of points, in order (along the faces)
    e = {}
    for f in d['faces']:
        for a, b in zip(f, np.roll(f, -1)): e[(int(a), int(b))] = 1
    nx = {a: b for a, b in e if (b, a) not in e}; out = []
    while nx:
        a = next(iter(nx)); l = [a]; b = nx.pop(a)
        while b != l[0] and b in nx: l.append(b); b = nx.pop(b)
        out.append((l, b == l[0]))
    return out
def smoothline(b, closed, n=10):
    b = b.copy()
    for _ in range(n): c = (np.roll(b, 1, 0) + 2 * b + np.roll(b, -1, 0)) / 4; b = c if closed else np.concatenate([b[:1], c[1:-1], b[-1:]])
    return b
def grow(d, loop, steps, closed=True, lab=0, at=None, sm=0):       # new rows of faces along an open edge. steps: functions (points of the edge, number) -> points
    P = list(d['p']); Ws = list(d['w']); F = list(d['faces']); FU = list(d['fuv']); L = list(d.get('lab', [0] * len(F))); prev = list(loop); base = smoothline(d['p'][loop], closed, sm) if sm else d['p'][loop]; A_ = {k: list(v) for k, v in d.get('at', {}).items()}; wl = d['w'][loop]
    for k in (at or {}): A_.setdefault(k, [0.] * len(P))
    for i, st in enumerate(steps):
        q = st(base, i); new = list(range(len(P), len(P) + len(q))); P += list(q); Ws += list(wl); [A_[k].extend(list((at or {})[k](base)) if callable((at or {}).get(k)) else [(at or {}).get(k, 0.)] * len(q)) for k in A_]; n = len(prev)
        for j in range(n if closed else n - 1): a, b = prev[j], prev[(j + 1) % n]; c, e = new[(j + 1) % n], new[j]; F.append(np.array([b, a, e, c])); FU.append(np.zeros(4, int)); L.append(lab)
        prev = new
    return dict(d, p=np.array(P), w=np.array(Ws), faces=F, fuv=FU, lab=L, at={k: np.array(v) for k, v in A_.items()}), prev
def skirted(d, F, y0):      # what hangs below the hips goes with the legs: never less than the thigh under it, and past the knee with the shin
    q = d['p']; J = F.J0; hip = J['upperleg01.L____head'][1]; kn = J['lowerleg01.L____head']; fr = ss(kn[2] - .5, kn[2] + .5, q[:, 2]); mix = lambda a, b: a * fr + b * (1 - fr); y = q[:, 1]
    low = mix(ss(hip + .30, hip - .85, y), ss(hip + .1, hip - 1.5, y)); s = ss(-.9, .9, q[:, 0]); w = d['w'].copy(); m = (y < hip + .30) & (np.abs(q[:, 0]) < 3); shin = mix(ss(kn[1] - .05, kn[1] - 1.4, y) * .92, ss(kn[1] + .5, kn[1] - .5, y))
    n = np.zeros_like(w); n[:, BN.index('root')] = 1 - low
    for sd, k in (('L', s), ('R', 1 - s)): n[:, BN.index('upperleg01.' + sd)] = low * k * (1 - shin); n[:, BN.index('lowerleg01.' + sd)] = low * k * shin
    w[m] = n[m]; return dict(d, w=w)
def evenrim(p, L, r=.40, keep=7):       # an armhole is cut in one clean line: each ring is made round, what is near it comes along
    p = p.copy()
    for l in L:
        q = p[l]; n = len(l); g = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1); t = np.concatenate([[0], np.cumsum(g)]) / g.sum(); Q = np.vstack([q, q[:1]]); u = np.arange(256) / 256; f = np.fft.rfft(np.stack([np.interp(u, t, Q[:, i]) for i in range(3)], 1), axis=0); f *= np.exp(-(np.arange(len(f)) / keep) ** 4)[:, None]
        c = np.fft.irfft(f, 256, axis=0); c = np.vstack([c, c[:1]]); D = np.stack([np.interp(t[:-1], np.append(u, 1), c[:, i]) for i in range(3)], 1) - q; h, i = cKDTree(q).query(p, k=min(6, n)); w = 1 / np.maximum(h, 1e-6) ** 2; p += (D[i] * w[..., None]).sum(1) / w.sum(1)[:, None] * (np.clip(1 - h[:, 0] / r, 0, 1) ** 1.5)[:, None]
    return p
def fat(F, m=0., hips=0.):       # the body with something worn on it already
    n = normals(F.p, F.bf); y = F.p0[:, 1]; hip = F.m.hip; k = m + hips * ss(hip + 1.3, hip + .7, y) * ss(-9, -8, y); k = k * (1 - _G2['hand']) * (1 - ss(F.m.NK - .5, F.m.NK - .1, y)); return F.p + n * k[:, None]
_G2 = folk._G
def spline(L, k=3):      # a closed ring made smoother
    for _ in range(k): L = (np.roll(L, 1, 0) + 2 * L + np.roll(L, -1, 0)) / 4
    return L
# ---------------------------------------------------------------- texture coordinates: every piece as large as it can be
def repack(d, A=1024, gap=5, keep=None):
    F = d['faces']; U = d['uv'][np.concatenate(d['fuv'])].copy(); st = np.cumsum([0] + [len(f) for f in F]); fid = np.repeat(np.arange(len(F)), np.diff(st)); par = {}; 
    def root(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    key = {}; lab = list(range(len(F)))
    def rt(i):
        while lab[i] != i: lab[i] = lab[lab[i]]; i = lab[i]
        return i
    V = np.concatenate(F)
    for c in range(len(U)):
        k = (int(V[c]), round(U[c, 0], 4), round(U[c, 1], 4)); f = fid[c]
        if k in key: a, b = rt(f), rt(key[k]); lab[a] = b
        else: key[k] = f
    I = np.array([rt(i) for i in range(len(F))])[fid]; ids = np.unique(I); R = []
    for r in ids:
        m = I == r; u = U[m]; R.append([*u.min(0), *u.max(0)])
    # tiny pieces are kept, scale = equal for all: patterns come in equal scale
    R = np.array(R); lo, hi = .01, 60.; best = None
    for _ in range(26):
        k = np.sqrt(lo * hi); sz = [(int(np.ceil((r[2] - r[0]) * k * A)) + 2 * gap, int(np.ceil((r[3] - r[1]) * k * A)) + 2 * gap) for r in R]; po = pack(sz, A) if max(max(x) for x in sz) <= A else None
        if po: lo = k; best = (k, po)
        else: hi = k
    k, po = best; o = U.copy()
    for r, (x, y), i in zip(R, po, ids): m = I == i; o[m, 0] = (x + gap) / A + (U[m, 0] - r[0]) * k; o[m, 1] = 1 - ((y + gap) / A + (r[3] - U[m, 1]) * k)
    return dict(d, uv=o, fuv=[np.arange(a, b) for a, b in zip(st[:-1], st[1:])], uvk=k)
def unwrap(d, part, axis, A=1024, gap=5):
    """part(centres) -> (number of the piece, angle round its axis or 0): cuts lie between pieces and where the angle jumps. axis(centres) -> direction that shall point up in the picture"""
    d = used(d); F = d['faces']; C = np.array([d['p'][f].mean(0) for f in F]); pt, g = part(C); lb = d.get('lab'); lb = np.zeros(len(F), int) if lb is None else np.array(lb); an = np.arctan2(C[:, 0], -C[:, 2]) * 1.; pt = np.where(lb > 0, 90 + lb, pt); g = np.where(lb > 0, an, g); ob = bm_mesh('u', d['p'], F, [np.arange(a, a + len(f)) for a, f in zip(np.cumsum([0] + [len(f) for f in F]), F)], np.zeros((sum(len(f) for f in F), 2))); me = ob.data; ed = {}
    for i, f in enumerate(F):
        for a, b in zip(f, np.roll(f, -1)): ed.setdefault((int(min(a, b)), int(max(a, b))), []).append(i)
    sm = np.zeros(len(me.edges), bool)
    for e in me.edges:
        l = ed.get(tuple(sorted(e.vertices)), []); sm[e.index] = len(l) == 2 and (pt[l[0]] != pt[l[1]] or abs(g[l[0]] - g[l[1]]) > np.pi)
    me.edges.foreach_set('use_seam', sm); bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.01); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    U = np.zeros(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2).astype('f8'); bpy.data.objects.remove(ob); st = np.cumsum([0] + [len(f) for f in F]); V = np.concatenate(F); fid = np.repeat(np.arange(len(F)), np.diff(st)); lab = list(range(len(F))); key = {}
    def rt(i):
        while lab[i] != i: lab[i] = lab[lab[i]]; i = lab[i]
        return i
    for c in range(len(U)):
        k = (int(V[c]), round(U[c, 0], 5), round(U[c, 1], 5))
        if k in key: a, b = rt(fid[c]), rt(key[k]); lab[a] = b
        else: key[k] = fid[c]
    I = np.array([rt(i) for i in range(len(F))])[fid]; ax = axis(C)[fid]
    for r in np.unique(I):
        m = I == r; q = (d['p'][V[m]] * ax[m]).sum(1); u = U[m] - U[m].mean(0); k = np.linalg.lstsq(np.c_[u, np.ones(len(u))], q, rcond=None)[0][:2]; t = np.arctan2(k[0], k[1]); c, s_ = np.cos(t), np.sin(t); U[m] = u @ np.array([[c, s_], [-s_, c]])
    e = repack(dict(d, uv=U, fuv=[np.arange(a, b) for a, b in zip(st[:-1], st[1:])]), A, gap); return e
def shirtparts(M, t0=.03):
    def part(C):
        s = np.where(C[:, 0] < 0, -1, 1); ax = C * np.stack([s, s * 0 + 1, s * 0 + 1], 1); t = M.along(C); arm = (np.abs(C[:, 0]) > M.sh[0] + .12) & (t > t0); r = M.off(ax); dn = np.array([0, -1., 0]) + M.v * M.v[1]; dn /= np.linalg.norm(dn); fw = np.cross(M.v, dn); g = np.arctan2(r @ fw, -(r @ dn)); fr = C[:, 2] > M.nz + .05 + 0 * C[:, 0]; return np.where(arm, 2 + (s > 0), fr * 1), np.where(arm, g, 0)
    def axis(C): p, _ = part(C); s = np.where(C[:, 0] < 0, -1, 1); a = np.zeros((len(C), 3)); a[:, 1] = 1; m = p > 1; a[m] = -M.v * np.stack([s, s * 0 + 1, s * 0 + 1], 1)[m]; return a
    return part, axis
# ---------------------------------------------------------------- the light version and its pictures
def light(d, tris, guard=None): return folk.simplify(dict(d, thin=0, region='top'), tris, guard)
def lip(d, w):        # open edges turn inwards, so the cloth has a thickness
    T, U = d['T'], d['U']; e = {}
    for t, u in zip(T, U):
        for i in range(3): a, b = int(t[i]), int(t[(i + 1) % 3]); e.setdefault((min(a, b), max(a, b)), []).append((a, b, u[i], u[(i + 1) % 3]))
    n = normals(d['P'].astype('f8'), list(T)); P = list(d['P']); Ws = list(d['W']); new = {}; X = []; Y = []
    rim = np.array([l[0][:2] for l in e.values() if len(l) == 1]).reshape(-1, 2); L = np.concatenate([rim, rim[:, ::-1]])
    for _ in range(6): v = n.copy(); np.add.at(v, L[:, 0], n[L[:, 1]]); n = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)          # all along an edge the fold looks the same way
    for l in e.values():
        if len(l) != 1: continue
        a, b, ua, ub = l[0]
        for x in (a, b):
            if x not in new: new[x] = len(P); P.append(d['P'][x] - n[x] * w); Ws.append(d['W'][x])
        X += [[b, a, new[a]], [b, new[a], new[b]]]; Y += [[ub, ua, ua], [ub, ua, ub]]
    if not X: return d
    return dict(d, P=np.array(P, 'f4'), W=np.array(Ws), T=np.concatenate([T, X]), U=np.concatenate([U, np.array(Y, U.dtype)]))
def raster(U, V, A, pad=0):
    """U: n x 3 x 2 texels, V: n x 3 x c values. -> mask, picture of the values. Triangles of one size are drawn together."""
    c = V.shape[2]; im = np.zeros((A, A, c), 'f4'); on = np.zeros((A, A), bool); lo = np.clip(np.floor(U.min(1)).astype(int) - pad, 0, A - 1); hi = np.clip(np.ceil(U.max(1)).astype(int) + pad, 0, A - 1); sz = (hi - lo).max(1) + 1; a, b_, d = U[:, 0], U[:, 1], U[:, 2]; D = (b_[:, 1] - d[:, 1]) * (a[:, 0] - d[:, 0]) + (d[:, 0] - b_[:, 0]) * (a[:, 1] - d[:, 1]); ok = np.abs(D) > 1e-9; e0 = 1
    for K in (3, 5, 8, 12, 20, 32, 64, 128, 256, 512, 1024, 2048):
        g = np.where(ok & (sz <= K) & (sz > e0 - 1 if e0 > 1 else ok))[0]; e0 = K + 1
        for s in range(0, len(g), max(1, 400000 // (K * K))):
            i = g[s:s + max(1, 400000 // (K * K))]; r = np.arange(K); x = lo[i, 0][:, None, None] + r[None, None, :]; y = lo[i, 1][:, None, None] + r[None, :, None]; x, y = np.broadcast_arrays(x, y); q = lambda v: v[i][:, None, None]
            l0 = (q(b_[:, 1] - d[:, 1]) * (x - q(d[:, 0])) + q(d[:, 0] - b_[:, 0]) * (y - q(d[:, 1]))) / q(D); l1 = (q(d[:, 1] - a[:, 1]) * (x - q(d[:, 0])) + q(a[:, 0] - d[:, 0]) * (y - q(d[:, 1]))) / q(D); l2 = 1 - l0 - l1; m = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4) & (x < A) & (y < A); t = np.nonzero(m); L = np.stack([l0[t], l1[t], l2[t]], 1); im[y[t], x[t]] = np.einsum('ij,ijk->ik', L, V[i][t[0]]); on[y[t], x[t]] = True
    return on, im
def shade2(P, N, Pt, T, body_, rays=22, reach=2.2):          # how much sky every point sees
    trees = [BVHTree.FromPolygons(Pt.tolist(), T.tolist())] + [tree(*b) for b in body_]; r = np.random.default_rng(5); u = r.random((rays, 2)); z = np.sqrt(u[:, 0]); a = u[:, 1] * 6.2832; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(a), q * np.sin(a), z], 1); t = np.cross(N, np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]])); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); b = np.cross(N, t); o = np.zeros(len(P)); S = P + N * .03
    for d in D:
        V = t * d[0] + b * d[1] + N * d[2]
        for i in range(len(P)):
            s, v = Vector(S[i]), Vector(V[i]); h = min((k[3] for k in (T_.ray_cast(s, v, reach) for T_ in trees) if k[0] is not None), default=reach); o[i] += (h / reach) ** .7
    return o / rays
def tris_(F, *L):      # polygons to triangles, with their corner values
    a = []; o = [[] for _ in L]
    for f, *l in zip(F, *L):
        for i in range(1, len(f) - 1):
            a.append((f[0], f[i], f[i + 1])); [x.append((q[0], q[i], q[i + 1])) for x, q in zip(o, l)]
    return (np.array(a, int), *[np.array(x) for x in o])
def smoothn(P, T, m=None):       # smooth normals; points in the same place share one
    _, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); inv = inv.ravel(); n = np.zeros((inv.max() + 1, 3)); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; f = np.cross(b - a, c - a)
    for i in range(3): np.add.at(n, inv[T[:, i]], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return n[inv]
def bake(hi, lo, A, others=()):
    """Folds of the draped cloth as a normal map. Both shapes share their texture coordinates, so nothing is missed. The frame is the one three.js works out in the shader; picture and v run from the top."""
    Th, Fu = tris_(hi['faces'], hi['fuv']); Uh = hi['uv'][Fu].copy(); Uh[..., 1] = 1 - Uh[..., 1]; Ph = hi['p']; Nh = smoothn(Ph, Th); step = max(1, len(Ph) // 9000); sel = np.arange(0, len(Ph), step); two = lambda: np.maximum(shade2(Ph[sel], Nh[sel], Ph, Th, others), shade2(Ph[sel], -Nh[sel], Ph, Th, others, 10) * hi['back'][sel] if 'back' in hi else 0); aos = two() if step == 1 else None
    if aos is None: kd = cKDTree(Ph[sel]); a = two(); dd, ii = kd.query(Ph, k=4); w = 1 / (dd + .02); aos = (a[ii] * w).sum(1) / w.sum(1)
    on1, H_ = raster(Uh * A - .5, np.concatenate([Nh[Th], aos[Th][..., None], hi['q0'][Th] if 'q0' in hi else Ph[Th]], 2), A)
    T, P = lo['T'], lo['P'].astype('f8'); Ul = lo['U'].astype('f8').copy(); Ul[..., 1] = 1 - Ul[..., 1]; Nl = smoothn(P, T); e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; u1, u2 = Ul[:, 1] - Ul[:, 0], Ul[:, 2] - Ul[:, 0]; fn = np.cross(e1, e2); s = 1 / np.maximum((fn ** 2).sum(1, keepdims=True), 1e-14); gu = (np.cross(e2, fn) * u1[:, :1] + np.cross(fn, e1) * u2[:, :1]) * s; gv = (np.cross(e2, fn) * u1[:, 1:] + np.cross(fn, e1) * u2[:, 1:]) * s
    c3 = lambda v: np.repeat(v[:, None], 3, 1); on2, L_ = raster(Ul * A - .5, np.concatenate([Nl[T], c3(gu), c3(gv), P[T]], 2), A); on = on1 & on2; Q = H_[..., 4:7]
    nl = L_[..., :3]; nl = nl / np.maximum(np.linalg.norm(nl, axis=2, keepdims=True), 1e-9); t, b = L_[..., 3:6], L_[..., 6:9]; t = t - nl * (t * nl).sum(2, keepdims=True); b = b - nl * (b * nl).sum(2, keepdims=True); k = np.sqrt(np.maximum((t * t).sum(2), (b * b).sum(2)))[..., None]; k = np.maximum(k, 1e-9); t, b = t / k, b / k; nh = H_[..., :3]; nh = nh / np.maximum(np.linalg.norm(nh, axis=2, keepdims=True), 1e-9)
    tt, tb, bb = (t * t).sum(2), (t * b).sum(2), (b * b).sum(2); ht, hb = (nh * t).sum(2), (nh * b).sum(2); D = np.maximum(tt * bb - tb * tb, 1e-6); x = (ht * bb - hb * tb) / D; y = (hb * tt - ht * tb) / D; z = np.maximum((nh * nl).sum(2), .25); N = np.stack([x, y, z], 2); N[~np.isfinite(N).all(2) | ~on] = (0, 0, 1); l = np.linalg.norm(N[..., :2], axis=2, keepdims=True); N[..., :2] *= np.minimum(1, 1.6 / np.maximum(l, 1e-6)); N /= np.linalg.norm(N, axis=2, keepdims=True); return on, N, np.where(on1, H_[..., 3], 1), Q, L_[..., 9:12], L_[..., :3]
def bump(N, H, px, k=1.):          # adds a height map (in millimetres) to tangent normals. px: texels for one decimetre
    gy, gx = np.gradient(H); s = px / 100. * k; n = N.copy(); n[..., 0] -= gx * s; n[..., 1] -= gy * s; n[..., 2] = np.maximum(n[..., 2], .2); return n / np.linalg.norm(n, axis=2, keepdims=True)
def iron(d, w, n=12):      # smooths the cloth where w > 0
    p = d['p'].copy(); E = np.unique(np.sort(np.concatenate([np.stack([f, np.roll(f, 1)], 1) for f in d['faces']]), 1), axis=0); c = np.zeros(len(p)); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); m = np.clip(w, 0, 1)[:, None] * .5 * (c > 0)[:, None]
    for _ in range(n): s = np.zeros_like(p); np.add.at(s, E[:, 0], p[E[:, 1]]); np.add.at(s, E[:, 1], p[E[:, 0]]); p = p + (s / np.maximum(c, 1)[:, None] - p) * m
    return dict(d, p=p)
def fill(on, *L): ii = distance_transform_edt(~on, return_distances=False, return_indices=True); return [a[ii[0], ii[1]] for a in L]
def tri_area(P, T): return np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2
def density(lo, A): u = lo['U'] * A; a = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])) / 2; w = tri_area(lo['P'], lo['T']); m = w > 1e-6; return float(np.sqrt(a[m].sum() / w[m].sum()))
def keep(name, make):       # REUSE=1: the cloth as it fell last time
    f = WK + name + '_hi.npz'
    if os.environ.get('REUSE') and os.path.exists(f): z = np.load(f); d = make(None); return dict(d, p=z['p'])
    d = make(1); np.savez(f, p=d['p']); return d
def finish(name, F, hi, tris, A=1024, paint=None, img=None, guard=None, others=(), rim=.045, ao_k=.75, ext=.02, thick=1, lo=None, thin=None, variants=None, **meta):
    """hi: draped garment (relaxed pose), with q0 = the same points in MakeHuman's pose"""
    if lo is None: lo = light(hi, tris, guard)
    B = [(F.p, body(F.p, [], list(range(10)))['faces'])]; on, N, ao, Q, P, Nw = bake(hi, lo, A, list(others) or B); px = density(lo, A); col = np.full((A, A, 3), .62, 'f4'); al = np.ones((A, A), 'f4'); H_ = np.zeros((A, A), 'f4')
    ao = blur(cv2.medianBlur((np.clip(fill(on, ao)[0], 0, 1) * 255).astype('u1'), 13).astype('f4') / 255, 2)
    if img is not None: a = np.asarray(img.convert('RGBA').resize((A, A), Image.LANCZOS)).astype('f4') / 255; col = a[..., :3].copy()
    C0 = col.copy()
    if paint: paint(col, al, H_, on, Q, Nw, px)         # Q: the place on the body in MakeHuman's own pose, where the cloth is measured
    shade_ = (1 - ao_k + ao_k * np.clip(ao * 1.25, .3, 1))[..., None]
    for v, g in (variants or {}).items():       # the same garment printed otherwise
        c2, a2 = col.copy(), al.copy(); g(c2, a2, H_ * 0, on, Q, Nw, px); c2, a2 = fill(on, c2 * shade_, a2); Image.fromarray((np.clip(np.dstack([c2, a2]), 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(WK + f'{name}_c_{v}.png')
    N = bump(N, H_, px); col = col * (1 - ao_k + ao_k * np.clip(ao * 1.25, .3, 1))[..., None]; N, col, al = fill(on, N, col, al)
    if thick: lo = lip(lo, rim)
    Pt = lo['P'].astype('f8').copy()
    if thin:        # the same garment lying close, for under a jacket
        T = tree(*thin)
        for i, q in enumerate(Pt):
            l, n, _, h = T.find_nearest(Vector(q)); h = min(h, .10); Pt[i] = np.array(l) + np.array(n) * h
        for _ in range(2):
            m = np.zeros_like(Pt); c = np.zeros(len(Pt)); 
            for a in range(3): np.add.at(m, lo['T'][:, a], Pt[lo['T'][:, a - 1]] + Pt[lo['T'][:, a - 2]]); np.add.at(c, lo['T'][:, a], 2)
            Pt = Pt * .5 + .5 * m / np.maximum(c, 1)[:, None]
    Image.fromarray((np.clip(np.dstack([col, al]), 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(WK + name + '_c.png'); Image.fromarray((np.clip(N * .5 + .5, 0, 1) * 255 + .5).astype('u1')).save(WK + name + '_n.png')
    np.savez(WK + name + '.npz', Pt=Pt, P=lo['P'], T=lo['T'], U=lo['U'], W=lo['W'], px=px, meta=json.dumps(meta)); print(name, 'tris', len(lo['T']), 'px/dm %.0f' % px, '%.0fs' % (time.time() - T0), flush=True)
