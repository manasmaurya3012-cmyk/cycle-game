"""Hair and beards: strands are grown on the head, combed, and turned into ribbons that carry a picture of fine hairs.
usage: python hair.py m:quiff f:long ...   -> $SCRATCH/cast/<k>_h_<name>.npz (P,N,T,U,S shade,W); python hair.py atlas -> hair.png"""
from cloth import *
_L = {}
class Skull:
    def __init__(s, k):
        F = Fig(k); s.F, s.k = F, k; s.E = F.J['eye.L____head'][1]; s.c = np.array([0, s.E + .12, .42]); b = body(F.p, [], list(range(10)))['faces']; s.bf = b; h = [f for f in b if F.p[f][:, 1].min() > F.J['neck01____head'][1] - .1]; s.hf = h; s.tree = tree(F.p, b); s.n = normals(F.p, b); idx = np.unique(np.concatenate(h)); s.top = F.p[idx][:, 1].max()
        # the skull without its ears: hair lies on this
        q = F.p.copy(); e = idx[np.abs(q[idx][:, 0]) > .74]; s.ear = e
        fat_ = fat_shoulders(F, b); s.wide = tree(fat_, b); s.sh = F.J['upperarm01.L____head'][1]
    def az(s, q): return np.degrees(np.arctan2(q[..., 0], q[..., 2] - s.c[2]))
    def line(s, a, st):       # height of the hairline, by angle from the front
        a = np.abs(a); m = s.k == 'm'; t = st.get('temple', .0); X = [0, 26, 44, 54, 63, 71, 79, 86, 92, 112, 126, 145, 180]; Y = [.74, .73, .69 + t, .50 + t * .6, .30, .06, -.12 if m else -.04, -.02 if m else .04, .13, .10, -.30, -.56, -.60]; return s.E + np.interp(a, X, Y) + st.get('line', 0)
def fat_shoulders(F, b): n = normals(F.p, b); y = F.p[:, 1]; k = .06 + .34 * ss(F.J['neck01____head'][1] + .45, F.J['neck01____head'][1] - .35, y); return F.p + n * k[:, None]
def skull(k):
    if k not in _L: _L[k] = Skull(k)
    return _L[k]
un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def edge(s, st, n, rng, a0=-78, a1=78, deep=.10):       # roots close to the hairline
    a = a0 + (a1 - a0) * (np.arange(n) + rng.random(n)) / n; y = s.line(a, st) + .015 + deep * rng.random(n); o = []
    for x, h in zip(np.radians(a), y): 
        r = s.tree.ray_cast(Vector((np.sin(x) * 3, h, s.c[2] + np.cos(x) * 3)), Vector((-np.sin(x), 0, -np.cos(x)))); 
        if r[0] is not None and not (abs(r[0][0]) > .80 and r[0][1] < s.E + .08): o.append(list(r[0]))
    return np.array(o)
def near(T, P):
    o = np.array([(lambda r: (*r[0], *r[1]))(T.find_nearest(Vector(p))) for p in P]); return o[:, :3], o[:, 3:]
def seeds(s, st, n, rng, where=None):          # points spread evenly over the hairy part
    F = s.F; T = np.array([(f[0], f[i], f[i + 1]) for f in s.hf for i in range(1, len(f) - 1)]); P = F.p; A = tri_area(P, T); C = P[T].mean(1); ok = C[:, 1] > s.line(s.az(C), st) - .1; ok &= ~((np.abs(C[:, 0]) > .80) & (C[:, 1] < s.E + .08)); T, A = T[ok], A[ok]; m = n * 14; i = rng.choice(len(T), m, p=A / A.sum()); r = rng.random((m, 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; q = P[T[i, 0]] + (P[T[i, 1]] - P[T[i, 0]]) * r[:, :1] + (P[T[i, 2]] - P[T[i, 0]]) * r[:, 1:]; k = q[:, 1] > s.line(s.az(q), st) + .02
    if where is not None: k &= where(q)
    q = q[k]
    if len(q) <= n: return q
    # keep points far from each other
    d = np.sqrt(A.sum() * k.mean() / n) * .72; kd = cKDTree(q); keep_ = np.ones(len(q), bool)
    for j in range(len(q)):
        if keep_[j]:
            for x in kd.query_ball_point(q[j], d):
                if x > j: keep_[x] = False
    return q[keep_]
def comb(s, R, flow, length, st, rng, steps=8, clear=.05, lift=.35, stiff=.6, g=.0, curl=0, turns=2., wide=False, clump=None, follow=.35, adh=.5, adh2=.12):
    """grows from the roots R. flow(points) -> direction wanted there. lift: how much the hair stands at the root; g: weight; curl: radius of the curls"""
    n = len(R); _, Nr = near(s.tree, R); L = np.broadcast_to(length(R) if callable(length) else length, n).astype('f8'); cl = np.broadcast_to(clear(R) if callable(clear) else clear, n).astype('f8'); lf = np.broadcast_to(lift(R) if callable(lift) else lift, n).astype('f8'); f = un(flow(R)); f = un(f - Nr * (f * Nr).sum(1, keepdims=True)); D = un(f * (1 - lf[:, None]) + Nr * lf[:, None]); P = [R + Nr * .003]; Q = [Nr]; p = P[0]; hs = np.arange(1, steps + 1) ** .7; hs = hs / hs.sum(); gv = np.array([0, -1., 0]); ph = rng.random(n) * 6.28
    for i in range(steps):
        t = hs[:i + 1].sum(); h = (L * hs[i])[:, None]; fl = un(flow(p)); D = un(D * stiff + fl * follow * (1 - stiff) * 2 + gv * g * t ** .5); p = p + D * h; T_ = s.wide if (wide and i > 1) else s.tree; q, nn = near(T_, p); o = ((p - q) * nn).sum(1); need = np.minimum(cl, .030 + cl * t * 2.2) - o; m = need > 0; away = -need; k_ = np.where(p[:, 1] > s.E - .25, adh, adh2) * (away > 0); p = np.where(m[:, None], p + nn * need[:, None], p - nn * (away * k_)[:, None]); D = np.where((m & ((D * nn).sum(1) < 0))[:, None], un(D - nn * (D * nn).sum(1, keepdims=True)), D); P.append(p); Q.append(un(nn * .7 + un(p - s.c) * .3))
    P, Q = np.stack(P, 1), np.stack(Q, 1)
    if curl:
        t = np.concatenate([[0], np.cumsum(hs)]); a = 6.28 * turns * t[None] * (.85 + .3 * rng.random((n, 1))) + ph[:, None]; D = un(np.gradient(P, axis=1)); X = un(np.cross(D, Q)); r = curl * ss(0, .3, t)[None]; P = P + X * (np.cos(a) * r)[..., None] + Q * ((np.sin(a) + .6) * r)[..., None]
    return P, Q
def ribbons(s, P, Q, width, col, rng, taper=.55, roll=.25, shade=None, v0=0., v1=1., cup=.0):
    """a strip along every strand. col: which columns of the picture"""
    n, m = P.shape[:2]; w = np.broadcast_to(width(P[:, 0]) if callable(width) else width, n) * (.8 + .4 * rng.random(n)); D = un(np.gradient(P, axis=1)); X = un(np.cross(D, Q)); a = (rng.random((n, 1)) - .5) * 2 * roll; X = X * np.cos(a)[..., None] + Q * np.sin(a)[..., None]; t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]); t = t / t[-1]; k = (w[:, None] * (.75 + .25 * np.sin(np.pi * np.minimum(1, t * 1.6))) * (1 - (1 - taper) * t ** 2))[..., None] / 2; A, B = P - X * k, P + X * k; V = np.stack([A, B], 2).reshape(-1, 3); c = rng.choice(col, n); fl = rng.random(n) < .5; ua = (c + .02) / 8; ub = (c + .98) / 8; ua, ub = np.where(fl, ub, ua), np.where(fl, ua, ub); U = np.zeros((n, m, 2, 2)); U[:, :, 0, 0] = ua[:, None]; U[:, :, 1, 0] = ub[:, None]; U[..., 1] = (v0 + (v1 - v0) * t)[None, :, None] * .84; N = un(un(V - s.c * [1, 1, 1]) * .55 + np.repeat(Q, 2, 1).reshape(-1, 3) * .6 + np.stack([-X, X], 2).reshape(-1, 3) * .28); i = (np.arange(n)[:, None] * m * 2 + np.arange(m - 1)[None] * 2).ravel(); T = np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]); S_ = np.repeat((.55 + .45 * ss(0, .45, t))[None], n, 0) if shade is None else shade(P, t); S_ = S_ * (.86 + .28 * rng.random((n, 1))); return dict(P=V, U=U.reshape(-1, 2), N=N, T=T, S=np.repeat(S_, 2, 1).ravel())
def shell(s, st, off=.035, puff=None, dark=.8, vmax=.98):          # a thin cap of short hair under everything; its edge frays
    F = s.F; f = [x for x in s.hf if (F.p[x][:, 1] > s.line(s.az(F.p[x]), st) - .12).any() and (F.p[x][:, 1].mean() > s.E - 1.) and not (np.abs(F.p[x][:, 0]) > .83).any()]; T = np.array([(x[0], x[i], x[i + 1]) for x in f for i in range(1, len(x) - 1)]); u, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); q = F.p[u]; n = s.n[u]; e = q[:, 1] - s.line(s.az(q), st); d = e * .9; a = s.az(q)
    lat = np.degrees(np.arctan2(q[:, 1] - s.c[1], np.hypot(q[:, 0], q[:, 2] - s.c[2]))); U = np.stack([a / 360 * 6 + .5, .85 + .148 * np.clip(d / .46, 0, vmax)], 1); o = off * ss(-.02, .25, d) + .006 + (0 if puff is None else puff(q))
    P = q + n * o[:, None]; T2 = T.copy(); 
    # the seam behind the head, where the angle jumps
    ex = []; uu = U.tolist(); PP = P.tolist(); nn = n.tolist(); dd = list(d); m = {}
    for i, t in enumerate(T2):
        x = U[t, 0]
        if x.max() - x.min() > 3:
            for j in range(3):
                if U[t[j], 0] < .5 + 0:
                    if t[j] not in m: m[t[j]] = len(PP); PP.append(P[t[j]]); nn.append(n[t[j]]); uu.append([U[t[j], 0] + 6, U[t[j], 1]]); dd.append(d[t[j]])
                    T2[i, j] = m[t[j]]
    return dict(P=np.array(PP), U=np.array(uu), N=un(np.array(nn) * .8 + un(np.array(PP) - s.c) * .2), T=T2, S=np.full(len(PP), dark))
def join(*L):
    o = {k: np.concatenate([l[k] for l in L]) for k in 'PUNS'}; k = np.cumsum([0] + [len(l['P']) for l in L]); o['T'] = np.concatenate([l['T'] + a for l, a in zip(L, k)]); return o
def hang_weights(s, P):         # long hair follows the head at the top, the chest further down
    J = s.F.J; y = P[:, 1]; a = ss(J['neck02____head'][1] + .1, J['neck02____head'][1] - 1.6, y); W_ = np.zeros((len(P), len(HR))); W_[:, HN.index('head')] = 1 - a; W_[:, HN.index('neck')] = a * (1 - a); W_[:, HN.index('chest')] = a * a; return W_ / W_.sum(1, keepdims=True)
HAIR = {}
def hair(*n):
    def f(g):
        for x in n: HAIR[x] = g
        return g
    return f
ST, WV, WISP, CU = [0, 1, 2], [3, 4], [5], [6, 7]
topof = lambda s: lambda q: ss(s.E + .42, s.E + .78, q[:, 1])       # 1 on the crown, 0 on the sides
V3 = lambda x, y, z: np.stack(np.broadcast_arrays(x, y, z), 1).astype('f8')
def fade_shell(s, st, h=.05): return shell(s, st, off=.03, dark=.78)
@hair('crop')          # short sides, textured top combed forwards
def _(s, r):
    st = dict(temple=.03); up = lambda q: q[:, 1] > s.E + .42 + .10 * (q[:, 2] < .4); fl = lambda q: V3(q[:, 0] * .35 + .15, .0, 1.); A = np.concatenate([seeds(s, st, 260, r, up), edge(s, st, 34, r, -46, 46)]); B = seeds(s, st, 170, r, lambda q: up(q) & (q[:, 1] > s.E + .60)); a = comb(s, A, fl, lambda q: .42 + .12 * r.random(len(q)), st, r, 4, .07, .30, .6, .12); b = comb(s, B, lambda q: fl(q) + (r.random((len(q), 3)) - .5) * .9, lambda q: .40 + .2 * r.random(len(q)), st, r, 4, .13, .62, .7, .10)
    return join(shell(s, st), ribbons(s, *a, .24, ST, r, .5), ribbons(s, *b, .17, ST + WISP, r, .35, .5))
@hair('quiff')         # side parting, the front brushed up and back
def _(s, r):
    st = dict(temple=.04); xp = .38; up = lambda q: q[:, 1] > s.E + .40 + .12 * (q[:, 2] < .4)
    def fl(q): sd = np.where(q[:, 0] > xp, 1., -1.); f = ss(.5, 1.25, q[:, 2]); return V3(sd * (1.0 - .45 * f), .55 * f, -.55 * f - .25)
    ln_ = lambda q: .55 + .45 * ss(.6, 1.3, q[:, 2]) * (q[:, 0] < xp) + .1 * r.random(len(q)); cl = lambda q: .06 + .17 * ss(.35, 1.2, q[:, 2]) * (q[:, 0] < xp + .05); lf = lambda q: .15 + .30 * ss(.6, 1.3, q[:, 2]) * (q[:, 0] < xp); A = np.concatenate([seeds(s, st, 300, r, up), edge(s, st, 44, r, -50, 50)]); B = seeds(s, st, 200, r, lambda q: q[:, 1] > s.E + .56)
    a = comb(s, A, fl, ln_, st, r, 6, cl, lf, .55, .16, adh=.8); b = comb(s, B, lambda q: fl(q) + (r.random((len(q), 3)) - .5) * .5, lambda q: ln_(q) * 1.05, st, r, 6, lambda q: cl(q) * 1.3 + .02, lambda q: lf(q) + .08, .60, .16, adh=.7); return join(shell(s, st), ribbons(s, *a, .24, ST, r, .55), ribbons(s, *b, .16, ST + WISP, r, .4, .4))
@hair('slick')         # combed back, longer behind
def _(s, r):
    st = dict(temple=.02); fl = lambda q: V3(q[:, 0] * .25, -.15 * (q[:, 2] < .3) - .2 * (np.abs(q[:, 0]) > .6), -1.); A = np.concatenate([seeds(s, st, 330, r, lambda q: q[:, 1] > s.E + .1), edge(s, st, 60, r, -66, 66)]); B = seeds(s, st, 200, r, lambda q: q[:, 1] > s.E + .45); L_ = lambda q: .95 + .3 * r.random(len(q)); a = comb(s, A, fl, L_, st, r, 7, .07, .22, .55, .10); b = comb(s, B, fl, L_, st, r, 7, lambda q: .11 + .07 * ss(.6, 1.2, q[:, 2]), .36, .6, .10); return join(shell(s, st), ribbons(s, *a, .24, ST, r, .6, .12), ribbons(s, *b, .15, ST + WISP, r, .4, .25))
@hair('curls')         # curly top, faded sides
def _(s, r):
    st = dict(temple=.02); up = lambda q: q[:, 1] > s.E + .36 + .08 * (q[:, 2] < .4); A = np.concatenate([seeds(s, st, 260, r, up), edge(s, st, 40, r, -50, 50)]); fl = lambda q: V3(q[:, 0] * .8, .2, .55 * (q[:, 2] > .5) - .2) + (r.random((len(q), 3)) - .5) * 1.4; a = comb(s, A, fl, lambda q: .42 + .15 * r.random(len(q)), st, r, 6, .12, .55, .7, .16, curl=.06, turns=1.6); B = seeds(s, st, 230, r, lambda q: q[:, 1] > s.E + .5); b = comb(s, B, fl, lambda q: .50 + .2 * r.random(len(q)), st, r, 6, .24, .72, .7, .18, curl=.075, turns=1.8); return join(shell(s, st), ribbons(s, *a, .22, CU, r, .8, .6), ribbons(s, *b, .20, CU, r, .75, .8))
@hair('wavy')          # medium length, tucked behind the ears
def _(s, r):
    st = {}; xp = -.12
    def fl(q): sd = np.where(q[:, 0] > xp, 1., -1.); b = ss(.75, .2, q[:, 2]); return V3(sd * (.95 - .75 * b), -.30 - .75 * ss(s.E + .75, s.E + .2, q[:, 1]), -.75)
    L_ = lambda q: .95 + .75 * ss(s.E + .2, s.E + .9, q[:, 1]) + .15 * r.random(len(q)); A = np.concatenate([seeds(s, st, 330, r), edge(s, st, 60, r)]); B = seeds(s, st, 220, r, lambda q: q[:, 1] > s.E + .3); a = comb(s, A, fl, L_, st, r, 9, .10, .28, .6, .22, curl=.035, turns=1.7); b = comb(s, B, fl, L_, st, r, 9, .17, .42, .62, .22, curl=.05, turns=1.8); return join(shell(s, st), ribbons(s, *a, .25, ST + WV, r, .55, .2), ribbons(s, *b, .16, WV + WISP, r, .35, .4))
@hair('buzz')
def _(s, r): return shell(s, dict(temple=.02), off=.045, dark=.9)
@hair('afro')
def _(s, r):
    st = dict(line=-.02); A = seeds(s, st, 420, r); f = lambda q: un(q - s.c + [0, .1, 0]) + (r.random((len(q), 3)) - .5) * 1.0; h = lambda q: .30 + .22 * ss(s.E, s.E + .9, q[:, 1]); a = comb(s, A, f, lambda q: h(q) * .85, st, r, 4, .05, .9, .9, 0, curl=.05, turns=1.5); B = seeds(s, st, 420, r); b = comb(s, B, f, lambda q: h(q) * 1.25, st, r, 4, .05, .92, .9, 0, curl=.06, turns=1.5); return join(shell(s, st, puff=lambda q: h(q) * .62 * ss(0, .35, q[:, 1] - s.line(s.az(q), st)), dark=.55, vmax=.9), ribbons(s, *a, .30, CU, r, .9, 1.5), ribbons(s, *b, .26, CU, r, .9, 1.5))
def longhair(s, r, L=3.6, xp=.12, wave=0., turns=2.5, vol=.12, n=(300, 230), bang=0, cols=None, tips=.35, wide=True, spread=.0):
    st = {}
    def fl(q): sd = np.tanh((q[:, 0] - xp) * 14 + np.sin(q[:, 1] * 37 + q[:, 2] * 29) * .9); k = ss(s.E + .80, s.E + .15, q[:, 1]); back = q[:, 2] < .35; return V3(sd * (1 - k) * (1 - .6 * back) + sd * spread * k, -.25 - 1.6 * k, np.where(back, -.9 * (1 - k), -.42 * (1 - k * .7)))
    H0 = lambda q: (q[:, 1] - (s.E - .6)); L_ = lambda q: np.maximum(L * (.94 + .10 * r.random(len(q))) + H0(q) * .75, .5); ey = lambda q: np.abs(s.az(q)) < 75
    A = np.concatenate([seeds(s, st, n[0], r), edge(s, st, 64, r)]); B = seeds(s, st, n[1], r, lambda q: q[:, 1] > s.E + .2); S_ = 13 if L > 2 else 9; a = comb(s, A, fl, L_, st, r, S_, vol * .7, .22, .62, .30, wide=wide, curl=wave * .8, turns=turns); b = comb(s, B, fl, L_, st, r, S_, vol * 1.25, .36, .64, .30, wide=wide, curl=wave, turns=turns); c = cols or ST; return join(shell(s, st), ribbons(s, *a, .34, c, r, .8, .12), ribbons(s, *b, .20, c + WISP, r, tips, .3))
@hair('long')
def _(s, r): return longhair(s, r)
@hair('waves')
def _(s, r): return longhair(s, r, 3.3, -.15, .10, 2.4, .16, cols=WV)
@hair('bob')
def _(s, r): return longhair(s, r, 1.05, .1, .0, 1, .15, tips=.8, wide=False)
@hair('curly')
def _(s, r): return longhair(s, r, 2.1, .1, .11, 5., .26, cols=CU, tips=.8, spread=.35)
def gathered(s, r, tie, n=(300, 170), vol=.05, front=0):      # everything combed to one point
    st = {}; tie = np.array(tie); fl = lambda q: tie - q; dist = lambda q: np.linalg.norm(q - tie, axis=1) * 1.18; A = np.concatenate([seeds(s, st, n[0], r), edge(s, st, 64, r)]); B = seeds(s, st, n[1], r); a = comb(s, A, fl, dist, st, r, 8, vol, .10, .45, 0, follow=.8); b = comb(s, B, fl, dist, st, r, 8, vol * 1.6, .16, .45, 0, follow=.8)
    for P, _ in (a, b):          # all of them end in the tie
        t = np.linspace(0, 1, P.shape[1])[None, :, None] ** 3; P += (tie + (r.random((len(P), 1, 3)) - .5) * .12 - P[:, -1:]) * t
    return st, [shell(s, st), ribbons(s, *a, .26, ST, r, .5, .08), ribbons(s, *b, .15, ST + WISP, r, .4, .15)]
def tail(s, r, tie, L, n=120, wave=.03, out=(0, .15, -1.), rad=.13, cols=None, taper=.5):          # a bundle that falls from the tie
    tie = np.array(tie); o = un(r.normal(size=(n, 3))) * rad * r.random((n, 1)) ** .5; p = tie + o * .5; D = un(np.array(out) + o * 1.2); P = [p]; st_ = 12; h = L / st_
    for i in range(st_): 
        D = un(D * .74 + np.array([0, -1, 0]) * .30 + o * .10 * (i < 5)); p = p + D * h * (.92 + .16 * r.random((n, 1))); q, nn = near(s.wide, p); m = ((p - q) * nn).sum(1) < .06; p = np.where(m[:, None], q + nn * (.06 + .5 * np.linalg.norm(o, axis=1, keepdims=True)), p); P.append(p)
    P = np.stack(P, 1); c = P.mean(0, keepdims=True); Q = un(P - c + 1e-6); t = np.linspace(0, 1, st_ + 1); a = 6.28 * 2.2 * t[None] + r.random((n, 1)) * 2; P[..., 0] += np.cos(a) * wave * t; P[..., 2] += np.sin(a) * wave * t; return ribbons(s, P, Q, .24, cols or ST + WISP, r, taper, .5, shade=lambda P, t: np.repeat((.75 + .25 * ss(0, .3, t))[None], len(P), 0))
def ball(s, r, c, R, n=70):          # a bun: strands wound round a ball
    P = []; Q = []; t = np.linspace(0, 1, 9)
    for i in range(n): ax = un(r.normal(size=3) + np.array([0, .4, -1.2])); u = un(np.cross(ax, [.3, 1, .2])); v = np.cross(ax, u); a0 = r.random() * 6.28; a = a0 + t * 3.3; k = (r.random() - .5) * 1.5; d = un(np.outer(np.cos(a), u) + np.outer(np.sin(a), v) + ax * k); P.append(np.array(c) + d * (R * (.93 + .10 * r.random())) * np.array([1.12, 1, .86])); Q.append(d)
    return ribbons(s, np.array(P), np.array(Q), .24, ST, r, .8, .15, shade=lambda P, t: np.tile(.72 + .28 * np.abs(np.sin(np.pi * t)), (len(P), 1)))
def core(c, R, n=8):
    P = []; T = []
    for i in range(n + 1):
        for j in range(2 * n): a, b = np.pi * i / n, np.pi * j / n; P.append([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)])
    for i in range(n):
        for j in range(2 * n): x, y = i * 2 * n + j, i * 2 * n + (j + 1) % (2 * n); T += [[x, y, x + 2 * n], [y, y + 2 * n, x + 2 * n]]
    P = np.array(P); return dict(P=np.array(c) + P * R, U=np.stack([(P[:, 0] + 1) / 2, np.full(len(P), .985)], 1), N=P, T=np.array(T)[:, ::1], S=np.full(len(P), .6))
@hair('pony')
def _(s, r): t = [0, s.E + .50, -.62]; st, L = gathered(s, r, t); return join(*L, tail(s, r, t, 3.0, 130, .05), tail(s, r, [0, s.E + .5, -.60], .34, 26, 0, (0, .5, -1), .10))
@hair('bun')
def _(s, r): t = [0, s.E + .62, -.56]; st, L = gathered(s, r, t); c = [0, s.E + .70, -.74]; return join(*L, core(c, .29), ball(s, r, c, .33))
@hair('topknot')
def _(s, r): t = [0, s.E + 1.0, -.10]; st, L = gathered(s, r, t); c = [0, s.E + 1.16, -.16]; return join(*L, core(c, .19), ball(s, r, c, .225, 50))
@hair('pixie')
def _(s, r):
    st = {}; xp = .35; 
    def fl(q): sd = np.where(q[:, 0] > xp, 1., -1.); f = ss(.4, 1.2, q[:, 2]); return V3(sd * (.9 - .1 * f), -.55 * ss(s.E + .8, s.E + .2, q[:, 1]) - .1, .55 * f - .25)
    L_ = lambda q: .55 + .45 * ss(.3, 1.2, q[:, 2]) + .1 * r.random(len(q)); A = np.concatenate([seeds(s, st, 330, r), edge(s, st, 60, r)]); B = seeds(s, st, 220, r, lambda q: q[:, 1] > s.E + .3); a = comb(s, A, fl, L_, st, r, 6, .08, .25, .6, .16); b = comb(s, B, fl, L_, st, r, 6, .15, .42, .62, .16); return join(shell(s, st), ribbons(s, *a, .24, ST, r, .5, .2), ribbons(s, *b, .15, ST + WISP, r, .35, .4))
@hair('braid')
def _(s, r):
    t = [0, s.E - .35, -.62]; st, L = gathered(s, r, t); P = []; 
    c = [np.array(t)]; D = np.array([0, -.6, -.5])
    for i in range(24): D = un(D * .7 + np.array([0, -1, 0]) * .3); p = c[-1] + D * .13; q, nn = near(s.wide, [p]); d = ((p - q[0]) @ nn[0]); p = p if d > .16 else q[0] + nn[0] * .16; c.append(p)
    c = np.array(c); t_ = np.linspace(0, 1, 40); C = np.stack([np.interp(t_, np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)], 1); out = []
    for j in range(3): a = t_ * 6.28 * 4.5 + j * 2.094; w = .125 * (1 - .45 * t_); X = C + np.stack([np.sin(a) * w, 0 * a, np.cos(2 * a) * w * .42], 1); out.append(X)
    R = [];
    for X in out:       # three ropes
        for k in range(6): b = k / 6 * 6.28; o = np.stack([np.cos(b) * np.ones(40), 0 * t_, np.sin(b) * np.ones(40)], 1); Pk = X + o * (.075 * (1 - .4 * t_))[:, None]; R.append((Pk, o))
    P = np.array([x[0] for x in R]); Q = np.array([x[1] for x in R]); return join(*L, ribbons(s, P, Q, .13, [0, 1], r, .7, .0, shade=lambda P, t: .62 + .38 * ss(-.05, .10, (P - C[None]) @ np.array([0, 0, -1.]) )), tail(s, r, c[-1] + [0, .05, 0], .42, 26, .0, (0, -1, 0), .07))
@hair('stubble', 'beard', 'goatee', 'tache')
def _(s, r, name='beard'):
    F = s.F; E = s.E; p = F.p; f = [x for x in s.hf if p[x][:, 1].mean() < E + .02 and p[x][:, 2].mean() > .30 and p[x][:, 1].mean() > E - 1.25 and not (np.abs(p[x][:, 0]) > (.80 if 0 else .76)).any()]; T = np.array([(x[0], x[i], x[i + 1]) for x in f for i in range(1, len(x) - 1)]); lip_c = np.array([0, E - .665])
    def d_(q):          # > 0 inside the beard, in dm
        a = np.abs(s.az(q)); y = q[:, 1]; up = E + np.interp(a, [0, 13, 24, 34, 48, 62, 74, 85], [-.505, -.51, -.60, -.70, -.60, -.42, -.18, .02]); d = up - y; m = np.hypot(q[:, 0] / .30, (y - lip_c[1]) / .098); front = q[:, 2] > 1.1; d = np.where(front, np.minimum(d, (m - 1) * .10), d); d = np.minimum(d, (y - (E + np.interp(a, [0, 30, 52, 74, 84], [-1.15, -1.13, -.92, -.50, -.30]))) * .8); d = np.minimum(d, (80 - a) * .012); 
        if name == 'goatee': d = np.minimum(d, .30 - np.abs(q[:, 0]) * .85 + .02)
        if name == 'tache': d = np.minimum(d, np.minimum(y - (E - .665) + .0, .34 - np.abs(q[:, 0])))
        return d
    u, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); q = p[u]; d = d_(q); ok = (d[T] > -.06).any(1); T = T[ok]; a = s.az(q); sh_ = dict(P=q + s.n[u] * (.008 + .02 * ss(0, .15, d))[:, None], U=np.stack([a / 360 * 6 + .5, .85 + .148 * np.clip(d / .34, 0, .60 if name == 'stubble' else .98)], 1), N=s.n[u], T=T, S=np.full(len(q), .8)); L = [sh_]
    if name != 'stubble':      # short dense hair: thin layers over each other
        for k, o in enumerate((.035, .06, .085, .11)): e = ss(0, .20, d); L.append(dict(sh_, P=q + s.n[u] * (.01 + o * e)[:, None] + V3(0 * d, -.03 * o / .1 * e, 0 * d), U=np.stack([a / 360 * 6 + .5 + .137 * (k + 1), .85 + .148 * np.clip((d - .02 * k) / .34, 0, .62 - .10 * k)], 1), S=np.full(len(q), .84 + .05 * k)))
    return join(*L)
def make(k, name):
    s = skull(k); r = np.random.default_rng(sum(map(ord, name)) + 7); g = HAIR[name]; d = g(s, r, name) if name in ('stubble', 'beard', 'goatee', 'tache') else g(s, r); W_ = hang_weights(s, d['P']); np.savez(WK + f'{k}_h_{name}.npz', W=W_, **d); print(k, name, 'tris', len(d['T']), '%.0fs' % (time.time() - T0), flush=True)
def atlas(A=1024):         # 8 columns of fine hairs (root at the top), below them a strip of short hair that starts thin
    r = np.random.default_rng(3); Z = 3; col = np.zeros((A * 2, A * 2), 'f4'); al = np.zeros_like(col); cw = A * 2 // 8; H_ = int(A * 2 * .84); im = np.zeros((A * 2, A * 2), 'u1'); a8 = np.zeros((A * 2, A * 2), 'u1'); spec = [(330, 0, .0, .95), (260, 0, .0, .9), (210, 0, .0, .8), (240, 9, 2.2, .92), (190, 13, 1.8, .85), (46, 5, 1.2, .55), (210, 26, 4.5, .95), (170, 30, 3.5, .9)]
    for c, (n, amp, tr, fillk) in enumerate(spec):
        x0 = c * cw; t = np.linspace(0, 1, 60); ph0 = r.random() * 6.28
        for i in range(n):
            b = (r.random() - .5); cl = np.round(b * 5) / 5; e = 1 - .30 * r.random() ** 2 * (1 if n > 100 else 2); x = b * (cw - 26 - 2 * amp) * (1 - .10 * t) + (cl - b) * (cw * .55) * ss(.45, 1.05, t) ; x = x + amp * np.sin(6.28 * tr * t + ph0 + (r.random() - .5) * .9) * (.4 + .6 * t) + np.sin(t * 5 + r.random() * 6) * 3; y = t * e * H_; q = np.stack([x0 + cw / 2 + x, y], 1); q = (q * 8).astype('i4'); g = int(np.clip(150 + 62 * r.normal() * .7 + 40 * (i / n - .5), 60, 255)); w = 3 if n > 100 else 2
            cut_ = int(60 * (.8 + .2 * r.random())); cv2.polylines(im, [q[:cut_]], False, g, w, cv2.LINE_AA, 3); cv2.polylines(a8, [q[:cut_]], False, 255, w, cv2.LINE_AA, 3)
        m = np.zeros((A * 2, A * 2), 'u1'); im[:, x0:x0 + 3] = im[:, x0:x0 + 3]; a8[:, x0:x0 + 4] = 0; a8[:, x0 + cw - 4:x0 + cw] = 0
    y0 = int(A * 2 * .85); h = A * 2 - y0
    for i in range(26000):
        x, y = r.random() * A * 2, r.random() ** .8 * h; dn = np.clip(y / h * 3.2, 0, 1)
        if r.random() > dn ** 1.3 + .02: continue
        l = 16 + 16 * r.random(); g = int(np.clip(140 + 40 * r.normal(), 60, 240)); dx = (r.random() - .5) * 9
        for o in (0, -A * 2, A * 2): q = (np.array([[x + o, y0 + y], [x + o + dx, y0 + max(1, y - l)]]) * 8).astype('i4'); cv2.line(im, q[0], q[1], g, 2, cv2.LINE_AA, 3); cv2.line(a8, q[0], q[1], int(120 + 135 * dn), 2, cv2.LINE_AA, 3)
    a8[y0 + int(h * .42):] = np.maximum(a8[y0 + int(h * .42):], 235); a8[y0 - 8:y0 + 8] = 0; a = a8.astype('f4') / 255; g = im.astype('f4'); on = a > .3; g = fill(on, g)[0]; g = np.where(on, g, blur(g, 2)); s2 = lambda x: cv2.resize(x, (A, A), interpolation=cv2.INTER_AREA); g, a = s2(g), s2(a); Image.fromarray(np.dstack([g, g, g, a * 255]).clip(0, 255).astype('u1'), 'RGBA').save(WK + 'hair.png'); print('atlas', g.mean())
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a == 'atlas': atlas()
        else: make(*a.split(':'))
