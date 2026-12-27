"""What there is to wear. Every entry: (body, name) -> a function that makes it."""
from cloth import *
ITEMS = {}
def item(*names):
    def f(g):
        for n in names: ITEMS[n] = g
        return g
    return f
_F = {}
def fig(k):
    if k not in _F: F = Fig(k); F.m = Frame(F); F.bf = body(F.p, [], list(range(10)))['faces']; F = plain(F) if k == 'f' else F; _F[k] = F
    return _F[k]
def plain(F):      # cloth hangs over the chest as over a smooth form
    w = np.clip(W[:, BN.index('breast.L')] + W[:, BN.index('breast.R')], 0, 1) * 2; w = np.clip(w, 0, 1)
    for a in ('p0', 'p'): d = iron(dict(p=getattr(F, a), faces=np.asarray(BASE['faceVerts']).reshape(-1, 4)), w, 120); setattr(F, a, d['p'])
    return F
ln = lambda x, w: np.exp(-(np.asarray(x) / w) ** 2)
def seg(P2, a, b, w):       # a stitched line between two points of the front or back (x, y)
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); v = b - a; t = np.clip(((P2 - a) @ v) / (v @ v), 0, 1); return ln(np.linalg.norm(P2 - a - t[..., None] * v, axis=-1), w)
def poly(P2, pts, w): return np.max([seg(P2, a, b, w) for a, b in zip(pts[:-1], pts[1:])], 0)
def rimguard(hi, k=.9):          # borders keep their shape when the mesh is thinned
    e = {}
    for f in hi['faces']:
        for a, b in zip(f, np.roll(f, 1)): x = (min(a, b), max(a, b)); e[x] = e.get(x, 0) + 1
    b = np.unique(np.array([x for x, n in e.items() if n == 1]).ravel()); g = np.zeros(len(hi['p'])); g[b] = k; kd = cKDTree(hi['p']); return lambda q: g[kd.query(q)[1]]
def snug(p, T, m, w):      # pulls points towards the surface of the body, to a distance m
    p = p.copy()
    for i in np.where(w > .01)[0]: l, n, _, _ = T.find_nearest(Vector(p[i])); q = np.array(l) + np.array(n) * m; p[i] = p[i] * (1 - w[i]) + q * w[i]
    return p
def chain(*fs):
    def f(*a):
        for g in fs:
            if g: g(*a)
    return f
# ---------------------------------------------------------------- tops
def ribs(M, hemw=.5, cuffw=.72, cuffat=.96, nw=.26, nd=None, hem=1, cuffs=1, y0=None, seam=1):       # hem, cuffs: 1 knitted band, 2 plain hem with a stitched line; height and shade
    def f(col, al, H_, on, Q, Nw, px):
        a = M.arm(Q); t = M.along(Q); y = Q[..., 1]; ang = np.arctan2(Q[..., 0], Q[..., 2] - M.nz); g = np.ones(y.shape); rb = np.zeros(y.shape); yb = y0
        if hem == 1: b = ss(yb + hemw + .03, yb + hemw - .03, y) * (1 - a); rb = np.maximum(rb, b * (.5 + .5 * np.sin(ang * 130))); H_ += -1.6 * ln(y - yb - hemw, .035) * (1 - a); g *= 1 - .25 * ln(y - yb - hemw, .03) * (1 - a)
        if hem == 2: H_ += -.9 * ln(y - yb - .22, .02) * (1 - a); g *= 1 - .16 * ln(y - yb - .22, .02) * (1 - a)
        ax = Q * np.where(Q[..., :1] < 0, [-1, 1, 1], [1, 1, 1]); r = M.off(ax); an = np.arctan2(r[..., 2], r[..., 0])
        if cuffs == 1: tc = cuffat - cuffw / M.L; b = ss(tc - .008, tc + .008, t) * a; rb = np.maximum(rb, b * (.5 + .5 * np.sin(an * 44))); H_ += -1.6 * ln((t - tc) * M.L, .035) * a; g *= 1 - .25 * ln((t - tc) * M.L, .03) * a
        if cuffs == 2: H_ += -.9 * ln((t - cuffat) * M.L + .22, .02) * a; g *= 1 - .16 * ln((t - cuffat) * M.L + .22, .02) * a
        if nd is not None and nw: n = nd(Q); b = ss(nw + .015, nw - .015, n); rb = np.maximum(rb, b * (.5 + .5 * np.sin(ang * 90))); H_ += -1.4 * ln(n - nw, .03); g *= 1 - .22 * ln(n - nw, .03)
        if seam: sx = M.sh[0] + .02; sm = ln(np.abs(Q[..., 0]) - sx + .10 * (Q[..., 1] - M.sh[1] + .6), .022) * (Q[..., 1] > M.sh[1] - 1.1); H_ += -1.0 * sm; g *= 1 - .16 * sm
        H_ += rb * 1.1; g *= 1 - .10 * rb; col *= g[..., None]
    return f
def knittop(k, name, hem=-.35, cuff=.96, neck=.90, loose=1.2, off=.06, sleeve=.16, body_=.08, cuffp=.9, hemp=.2, tris=4200, prints=None, stiff=15., bend=1.5, frames=36, girth=-.06, boxy=.90, hems=.10, snugh=.8, band=(1, 1), nw=.26, sub=2, add=None, front=None, ext=0, flare=0., fatm=0., hipm=.10, neckpin=.22, cuffn=.36, cuffd=.07, uneven=.05, seams=1, holes=None, short=None, collide=(), wpaint=None, puff=None, skirt=None, pouch=None, variants=None, **o):
    """hem: below (-) or above the hip joint; cuff: along the arm; ext: how much further the hem falls; add: further pieces on the coarse pattern; front: how wide it stands open, by height"""
    F = fig(k); M = F.m; te = (M.el - M.sh) @ M.v / M.L; kc = cuff; cuff = te * (1 + cuff) if cuff < 0 else te + (1 - te) * cuff; d = knit(F.p0, F.J0, name, hem, kc, neck, loose, off, 0 if kc > .5 else 1); d.pop('brush', None); d.pop('im', None); nd = d.pop('_nd'); d.pop('rim'); d.pop('O', None); d = used(d)
    if holes: d = pieces(cut(d, holes(M)))[0]; d = used(d)
    armhole = lambda d: [l for l, c in loops(d) if c and np.abs(d['p'][l][:, 0].mean()) > .8 and d['p'][l][:, 1].mean() > M.sh[1] - 2] if holes and not pouch else []
    if holes: d['p'] = evenrim(d['p'], armhole(d))
    y0_ = d['p'][:, 1].min(); d = hang(M, d, boxy, low=y0_ + .35 if hems > .06 else None) if boxy else d; yh = y0_
    if front: d = cut(d, lambda q: np.where((q[:, 2] > M.nz + .15) & (np.abs(q[:, 0]) < 1.2), np.abs(q[:, 0]) - front(q[:, 1], M), 1.)); d = used(pieces(d)[0])
    if ext:
        L = sorted([l for l in loops(d)], key=lambda l: d['p'][l[0]][:, 1].min()); l, cl = L[0]
        if front and cl:       # the ring of an open coat also runs up its fronts: only the hem grows
            q = d['p'][l]; m = q[:, 1] < y0_ + .06; i = next(j for j in range(len(l)) if not m[j] and m[(j + 1) % len(l)]); l = [l[(i + 1 + j) % len(l)] for j in range(len(l)) if m[(i + 1 + j) % len(l)]]; cl = False
        n = max(2, int(ext / .45)); c = np.array([0, 0, M.nz + .15]); d, _ = grow(d, l, [lambda b, i: (b - c) * np.array([1 + flare * (i + 1) / n, 1, 1 + flare * (i + 1) / n]) + c - np.array([0, ext * (i + 1) / n, 0])] * n, cl); y0_ -= ext
    if add: d = add(F, M, d, nd) or d
    if skirt is not None: d = used(pieces(cut(d, lambda q: M.hip + skirt - q[:, 1]))[0]); nd = lambda q: (M.hip + skirt - q[..., 1]); neckpin = .3; d.pop('lab', None)
    d = finer(unwrap(d, *shirtparts(M)), sub); d = skirted(d, F, y0_) if ext > .6 else d; at = d.get('at', {}); fix = at.get('fix', np.zeros(len(d['p']))); d['q0'] = q0 = d['p']; d['back'] = at.get('fix', np.zeros(len(q0))) > .3; a = M.arm(q0); t = M.along(q0); y0 = q0[:, 1].min(); R = cutrest(M, q0, sleeve, body_, cuff=cuffn if cuff > .5 else 0, hem=hems, girth=girth, cuffat=cuff, uneven=uneven); R = R * (1 - fix[:, None]) + q0 * fix[:, None]; pin = np.clip(1 - nd(q0) / neckpin, 0, 1) * .95; pin = np.maximum(pin, fix * .97)
    if holes: pin = np.maximum(pin, ss(M.sh[1] - .8, M.sh[1] - .1, q0[:, 1]) * .93)      # straps stay on the shoulders
    if cuff > .5: pin = np.maximum(pin, cuffp * ss(cuff - .45 / M.L, cuff - .1 / M.L, t) * a)
    if hems > .06: pin = np.maximum(pin, hemp * ss(y0 + .35, y0 + .1, q0[:, 1]) * (1 - a))
    p1 = F.move(q0, d['w']); fb = fat(F, fatm, hipm); T = tree(fb, F.bf)
    if cuff > .5 and cuffn: p1 = snug(p1, T, cuffd, ss(cuff - .8 / M.L, cuff - .35 / M.L, t) * a * .85)
    if hems > .06: p1 = snug(p1, T, .08, ss(y0 + .7, y0 + .3, q0[:, 1]) * (1 - a) * snugh)
    amp = .11 * (1 - np.maximum(pin, a * .6)) ; p1 = p1 + normals(p1, d['faces']) * (amp * (.6 + noise(q0, 1.5, 7)))[:, None] + np.stack([noise(q0, 1.2, 8) * amp, 0 * amp, 0 * amp], 1)          # nobody stands quite straight: folds fall where they like
    hi = keep(f'{k}_{name}', lambda go: drape(dict(d, p=p1), fb, F.bf, rest=R, pin=pin, stiff=stiff, bend=bend, frames=frames, selfc=0) if go else dict(d, p=p1))
    if not front: hi = iron(hi, ss(.34, .06, np.abs(q0[:, 0])) * (q0[:, 2] > M.nz) * (1 - pin), 14)
    hi = iron(hi, np.maximum(fix * .5, .10), 4)
    if holes and not pouch:
        L = armhole(dict(hi, p=q0)); hi['p'] = evenrim(hi['p'], L); rk = cKDTree(np.concatenate([q0[l] for l in L])); pr0 = prints or (lambda *a: None)
        def prints(M, y0, nd, col, al, H_, on, Q, N, px): pr0(M, y0, nd, col, al, H_, on, Q, N, px); h = rk.query(Q.reshape(-1, 3))[0].reshape(Q.shape[:2]); e = ln(h - .13, .018); H_ += .9 * ss(.14, .11, h) - 1.3 * e; col *= (1 - .20 * e)[..., None]      # a bound edge
    if puff:
        w_, h_ = puff; yy = q0[:, 1] / w_; tt = t * M.L / w_; b = np.abs(np.sin(np.pi * np.where(a > .5, tt, yy))) ** .55; b = np.where(fix > .3, .4, b); hi['p'] = hi['p'] + normals(hi['p'], hi['faces']) * ((b - .5) * h_ + .03 * noise(q0 * [3, 1, 3], 2.2, 5) * b)[:, None]
    if pouch: hi['p'] = hi['p'] + normals(iron(hi, np.ones(len(q0)), 20)['p'], hi['faces']) * pouch(M, q0)[:, None]
    g = rimguard(hi); finish(f'{k}_{name}', F, hi, tris, paint=chain(ribs(M, cuffat=cuff, nd=nd, y0=y0, hem=band[0], cuffs=band[1], nw=nw, seam=seams), prints and (lambda *a: prints(M, y0, nd, *a))), variants={v: (lambda *a, h=h: h(M, y0, nd, *a)) for v, h in (variants or {}).items()}, guard=g, thin=(F.p, F.bf), **o)
# ---- pieces: collar, hood
def neckring(d, M): return max((l for l in loops(d)), key=lambda l: d['p'][l[0]][:, 1].mean())
def collar(h=.32, fall=.50, out=.12, spread=.16):       # a stand and a fall round the neckline, open in front
    def f(F, M, d, nd):
        L = [l for l in loops(d) if d['p'][l[0]][:, 1].max() > M.NK - 1.2]; l, cl = max(L, key=lambda l: d['p'][l[0]][:, 1].mean()); q = d['p'][l]; m = (nd(q) < .12) & (q[:, 1] > M.NK - 1.6); 
        if not m.all(): i = next(j for j in range(len(l)) if not m[j] and m[(j + 1) % len(l)]); l = [l[(i + 1 + j) % len(l)] for j in range(len(l)) if m[(i + 1 + j) % len(l)]]
        else: i = int(np.argmax(q[:, 2])); l = l[i:] + l[:i] + [l[i]]; l = l[:-1]
        c = np.array([0, 0, M.nz + .02]); rad = lambda b: (lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9))((b - c) * [1, 0, 1]); q = d['p'][l]; ys = np.median(q[np.abs(q[:, 2] - M.nz) < .25][:, 1]); lv = lambda b: b * [1, 0, 1] + [0, 1, 0] * (b[:, 1:2] + (ys - .10 - b[:, 1:2]) * .7 * ss(M.nz + .05, M.nz - .5, b[:, 2])[:, None]); fr = lambda b: ss(M.nz + .3, M.nz + 1.0, b[:, 2])[:, None]; up = np.array([0, 1., 0])
        st = [lambda b, i: lv(b) - rad(b) * .06 + up * h * .5, lambda b, i: lv(b) - rad(b) * (.11 - .03 * fr(b)) + up * h * (1 - .30 * fr(b)), lambda b, i: lv(b) - rad(b) * (.05 - .03 * fr(b)) + up * h * (1.06 - .32 * fr(b)), lambda b, i: lv(b) + rad(b) * (.03 + out * .4) + up * (h - fall * .5 - .10 * fr(b)), lambda b, i: lv(b) + rad(b) * (out + .10 * (1 - fr(b))) + up * (h - fall - .20 * fr(b)) + np.sign(b[:, :1]) * [1, 0, 0] * spread * fr(b)]
        return grow(d, l, st, False, 1, dict(fix=1.), sm=12)[0]
    return f
def lapel(w, y0, y1):          # the front edges turned back over the chest, from the button up to the collar
    def f(F, M, d, nd):
        for sg in (1, -1):
            L = [l for l in loops(d)]; best = None
            for l, cl in L:
                q = d['p'][l]; m = (np.abs(q[:, 0]) < .85) & (q[:, 2] > M.nz + .2) & (q[:, 0] * sg > 0) & (q[:, 1] > y0(M) - .3) & (q[:, 1] < y1(M)) & (nd(q) > .06)
                if m.sum() > 2 and (best is None or m.sum() > best[1].sum()): best = (l, m)
            if best is None: continue
            l, m = best; i = next(j for j in range(len(l)) if not m[j] and m[(j + 1) % len(l)]); r = [l[(i + 1 + j) % len(l)] for j in range(len(l)) if m[(i + 1 + j) % len(l)]]; W_ = lambda b: (np.interp(b[:, 1], [y0(M), y0(M) + .5, y1(M) - .45, y1(M)], [0, w * .55, w, w * .7]))[:, None]; sd = np.array([sg, 0, -.28]) / 1.04; o = np.array([sg * .25, 0, 1.]) / 1.03
            d, _ = grow(d, r, [lambda b, i: b + o * .05 * np.minimum(1, W_(b) * 5) - sd * .02, lambda b, i: b + sd * W_(b) * .5 + o * .08, lambda b, i: b + sd * W_(b) + o * .055 - np.array([0, .12, 0]) * W_(b)], False, 2 if sg > 0 else 3, dict(fix=lambda b: ss(y0(M), y0(M) + .5, b[:, 1]) * .95))
        return d
    return f
def highneck(h=.75, turn=.42, tight=.10):        # turtleneck: up the neck, folded over
    def f(F, M, d, nd):
        l, cl = neckring(d, M); T = tree(F.p0, F.bf); b0 = d['p'][l]; c = np.array([0, 0, M.nz + .06])
        def at(b, y, m): 
            o = []
            for q in b:
                g = np.arctan2(q[0] - c[0], q[2] - c[2]); v = Vector((np.sin(g), 0, np.cos(g))); s = Vector((c[0], M.NK + y - .10 * np.cos(g) + .08, c[2] + .10 * y)); r = T.ray_cast(s, v, 3); o.append(np.array(s) + np.array(v) * ((r[3] if r[0] is not None else .5) + m))
            return np.array(o)
        st = [lambda b, i: b * .5 + at(b, .10, .06) * .5, lambda b, i: at(b, .22, .05), lambda b, i: at(b, h * .7, .05), lambda b, i: at(b, h, .06)]; st += [lambda b, i: at(b, h + .02, .11), lambda b, i: at(b, h - turn * .5, .14), lambda b, i: at(b, h - turn, .15)] if turn else []
        return grow(d, l, st, cl, 1, dict(fix=1.))[0]
    return f
def hood(F, M, d, nd):       # lies on the back, two rolls round the neck
    l, cl = neckring(d, M); b0 = d['p'][l]; c = np.array([0, 0, M.nz + .02]); ang = np.arctan2(b0[:, 0], b0[:, 2] - c[2]); bk = (.5 - .5 * np.cos(ang)); bk = np.clip(bk * 1.15 - .05, 0, 1); fr = 1 - bk; v = np.stack([np.sin(ang), 0 * ang, np.cos(ang)], 1); up = np.array([0, 1., 0]); w = lambda a, b: (a * fr + b * bk)[:, None]
    # profile: out from the neckline, over the top of the roll, down the back, and inside again
    prof = [((.07, .06), (.10, .20)), ((.15, .10), (.30, .46)), ((.17, .18), (.60, .54)), ((.12, .25), (.94, .26)), ((.03, .27), (1.12, -.25)), ((-.05, .24), (1.06, -.82)), ((-.10, .16), (.82, -1.06)), ((-.12, .08), (.52, -.80)), ((-.14, .0), (.34, -.10)), ((-.15, -.05), (.10, .26)), ((-.16, -.10), (-.10, .24))]
    st = [(lambda a, b: (lambda q, i: q + v * w(a[0], b[0]) * np.array([1. if 1 else 1, 1, 1]) + up * w(a[1], b[1])))(a, b) for a, b in prof]; d, _ = grow(d, l, st, cl, 1, dict(fix=.8), sm=8); return d
def openfront(g0, g1, top=.9):        # half the gap at the hem and at the neck
    return lambda y, M: np.interp(y, [M.hip - .5, M.NK - .9], [g0, g1])
def highcollar(F, M, d, nd):
    l, cl = neckring(d, M); q = d['p'][l]; m = (nd(q) < .12) & (q[:, 1] > M.NK - 1.6); i = next(j for j in range(len(l)) if not m[j] and m[(j + 1) % len(l)]) if not m.all() else 0; l = [l[(i + 1 + j) % len(l)] for j in range(len(l)) if m[(i + 1 + j) % len(l)]]; c = np.array([0, 0, M.nz + .04]); rad = lambda b: (lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9))((b - c) * [1, 0, 1]); up = np.array([0, 1., 0])
    return grow(d, l, [lambda b, i: b - rad(b) * .08 + up * .22, lambda b, i: b - rad(b) * .12 + up * .45, lambda b, i: b - rad(b) * .12 + up * .68], False, 1, dict(fix=1.), sm=12)[0]
# ---- drawn on the cloth
def weltpockets(M, y, x0=.95, l=.75):
    def f(col, al, H_, on, Q, Nw, px): fr = Q[..., 2] > M.nz + .1; P2 = np.stack([np.abs(Q[..., 0]), Q[..., 1]], -1); e = seg(P2, (x0, y + l / 2), (x0 + .28, y - l / 2), .055) * fr; b = seg(P2, (x0, y + l / 2), (x0 + .28, y - l / 2), .015) * fr; H_ += 1.4 * e - 2.2 * b; col *= (1 - .35 * b)[..., None]
    return f
def edgestitch():
    def f(col, al, H_, on, Q, Nw, px): x = np.abs(Q[..., 0]); m = (x < .75) & (Q[..., 2] > .4); H_ += -.6 * ln(x - .55, .016) * m; col *= (1 - .10 * ln(x - .55, .016) * m)[..., None]
    return f
def denimlines(M, y0):
    def f(col, al, H_, on, Q, Nw, px):
        a = M.arm(Q); x, y = np.abs(Q[..., 0]), Q[..., 1]; fr = Q[..., 2] > M.nz + .1; yk = M.sh[1] - 1.05; L = [np.where(fr, y - yk, 9), np.where(fr, 9, y - (M.sh[1] - .75)), y - y0 - .42, (x - .62 - .05 * (y - y0)) + 9 * ((y > yk) | ~fr | (a > .3)), (x - 1.15 + .08 * (yk - y)) + 9 * ((y > yk - .8) | ~fr | (a > .3)), x - .10 + 9 * ~fr]
        for i, q in enumerate(L):
            for o in (0, .055): s_ = ln(np.where(np.abs(q) < 3, q, 9) - o, .011) * (1 - a if i < 3 else 1); H_ += -1.0 * s_; col[...] = col * (1 - .30 * s_)[..., None]
        fade = .5 + .5 * noise(Q, 2.2, 3); col *= (1 + .10 * fade)[..., None]
    return f
def pocket(M, y0, w=1.25, h=1.35, yb=.62, slant=.62):      # the hoodie's front pocket
    def f(col, al, H_, on, Q, Nw, px):
        fr = Q[..., 2] > M.nz + .2; P2 = np.stack([np.abs(Q[..., 0]), Q[..., 1]], -1); b = y0 + yb; L = [(0, b + h), (w * .62, b + h), (w, b + h - slant), (w, b), (0, b)]; e = poly(P2, L, .022) * fr; x, y = P2[..., 0], P2[..., 1]; ins = (x < np.interp(y, [b, b + h - slant, b + h], [w, w, w * .62])) & (y > b) & (y < b + h) & fr; H_ += 1.3 * ins - 1.6 * e; H_ += -.7 * poly(P2, [(w * .55, b + h), (w * .92, b + h - slant)], .02) * fr; col *= (1 - .22 * e - .25 * seg(P2, (w * .64, b + h), (w + .01, b + h - slant), .03) * fr)[..., None]
    return f
def zipper(M, y0, metal=(.70, .70, .72), w=.05):
    def f(col, al, H_, on, Q, Nw, px):
        fr = (Q[..., 2] > M.nz + .2) & (Q[..., 1] < M.NK - .4) | (np.abs(Q[..., 0]) < .2) & (Q[..., 2] > M.nz + .4); x = np.abs(Q[..., 0]); H_ += -1.2 * ln(x - .13, .02) * fr; m = (x < w) * fr; t = (np.sin(Q[..., 1] * 110) > 0) * m; col[m > 0] = np.array(metal) * (.55 + .45 * t[m > 0])[:, None]; al[m > 0] = 0; col *= (1 - .2 * ln(x - .13, .02) * fr)[..., None]
    return f
def buttons(M, y0, y1, n=6, r=.045, colr=(.86, .85, .82), placket=.13):
    def f(col, al, H_, on, Q, Nw, px):
        fr = Q[..., 2] > M.nz + .2; x, y = Q[..., 0], Q[..., 1]; m = fr & (y < y1 + .25); H_ += .8 * (np.abs(x) < placket) * m - .9 * ln(np.abs(x) - placket + .03, .014) * m; col *= (1 - .14 * ln(np.abs(x) - placket + .03, .014) * m - .22 * ln(x - placket, .015) * m)[..., None]
        for i in range(n): b = np.hypot(x, y - (y0 + (y1 - y0) * i / (n - 1))); c = (b < r) & fr; col[c] = np.array(colr); al[c] = 0; H_ += 1.2 * c - .6 * ln(b - r - .01, .012) * fr
    return f
def chestpocket(M, x0=.62, y=None, w=.62, h=.70, both=False, flap=False):
    def f(col, al, H_, on, Q, Nw, px):
        yy = M.sh[1] - 1.35 if y is None else y; fr = Q[..., 2] > M.nz + .2; P2 = np.stack([np.abs(Q[..., 0]) if both else Q[..., 0], Q[..., 1]], -1); L = [(x0, yy), (x0 + w, yy), (x0 + w, yy - h * .82), (x0 + w / 2, yy - h), (x0, yy - h * .82), (x0, yy)]; e = poly(P2, L, .016) * fr; ins = (P2[..., 0] > x0) & (P2[..., 0] < x0 + w) & (P2[..., 1] < yy) & (P2[..., 1] > yy - h * .9) & fr; H_ += .9 * ins - 1.2 * e; g = 1 - .22 * e - .12 * seg(P2, (x0, yy - .10), (x0 + w, yy - .10), .012) * fr
        if flap: L = [(x0 - .03, yy + .03), (x0 - .03, yy - .17), (x0 + w / 2, yy - .27), (x0 + w + .03, yy - .17), (x0 + w + .03, yy + .03)]; e = poly(P2, L, .016) * fr; H_ -= 1.4 * e; g = g - .25 * e; c = (np.hypot(P2[..., 0] - x0 - w / 2, P2[..., 1] - yy + .17) < .04) & fr; col[c] = (.62, .58, .5); al[c] = 0
        col *= np.clip(g, .4, 1)[..., None]
    return f
draw = lambda *L: (lambda M, y0, nd, *a: [g(*a) for g in (h(M, y0) if callable(h) else h for h in L) if g])
def holesat(r=1., c=.16): return lambda M: (lambda q: np.where((np.abs(q[:, 0]) > M.sh[0] - .75 * r) & (q[:, 1] > M.sh[1] - 2.2), np.minimum(1, (M.sh[0] - .42 * r + c * np.abs(q[:, 1] - M.sh[1]) ** 1.3 * (q[:, 1] < M.sh[1]) - np.abs(q[:, 0]))), 1.))
@item('sweat')
def _(k): knittop(k, 'sweat')
@item('hoodie')
def _(k): knittop(k, 'hoodie', variants=dict(ink=over(tribal(fig(k).m, fig(k).m.sh[1] - 1.15, .82)), city=textprint('HARBOR|CITY', -1.2, 1.0, (.95, .93, .88))), add=hood, tris=5200, body_=.12, neck=.96, nw=0, prints=draw(lambda M, y0: pocket(M, y0)))
@item('tee')
def _(k): knittop(k, 'tee', variants=dict(ink=tribal(fig(k).m, fig(k).m.sh[1] - 1.3, .75, (.12, .12, .14)), sun=sunset(-1.35, .85)), cuff=-.22, sleeve=.02, body_=.04, hems=0, hem=-.55, loose=.75, bend=7, stiff=20, band=(2, 2), nw=.17, neck=.80, girth=-.09, boxy=.86, tris=3400)
@item('fit')
def _(k): knittop(k, 'fit', cuff=-.42, sleeve=.02, body_=.05, hems=0, hem=-.35, loose=.42, off=.05, bend=.4, stiff=14, band=(2, 2), nw=.15, neck=.80, girth=-.02, boxy=.80 if k == 'm' else .62, tris=3400, hipm=.08)
@item('jersey')
def _(k): knittop(k, 'jersey', variants=dict(ball=over(textprint('HARBOR', -1.05, .52, (.95, .95, .95), out=(.75, .12, .16)), textprint('7', -2.05, 1.35, (.95, .95, .95), out=(.75, .12, .16)), textprint('7', -1.5, 1.7, (.95, .95, .95), True, out=(.75, .12, .16)))), cuff=-.4, holes=holesat(1., .16 if k == 'm' else .42), hems=0, hem=-.75, loose=1.0, bend=.3, stiff=10, band=(2, 0), nw=.14, neck=1.0, seams=0, sleeve=0, body_=.04, tris=3000)
@item('roll')
def _(k): knittop(k, 'roll', add=highneck(), loose=.75, neck=.80, nw=0, boxy=.84 if k == 'm' else .70, hem=-.20, bend=1.2, tris=4600)
@item('shirt')
def _(k): knittop(k, 'shirt', variants=dict(check=checks((.55, .13, .12), (.10, .10, .12)), wood=camoprint('wood'), sand=camoprint('sand')), add=collar(), neck=.84, nw=0, hems=0, hem=-.60, loose=1.0, bend=1., stiff=18, band=(2, 2), boxy=.88 if k == 'm' else .76, cuffn=.18, body_=.05, sleeve=.10, tris=5000, prints=draw(lambda M, y0: buttons(M, y0 + .5, M.NK - .95), lambda M, y0: chestpocket(M)))
@item('bomber')
def _(k): knittop(k, 'bomber', hem=-.10, off=.16, loose=1.6, fatm=.13, hipm=.14, front=openfront(.42, .30), neck=1.0, nw=.30, bend=3., stiff=25, body_=.12, sleeve=.18, tris=5000, cuffd=.16, neckpin=.4, prints=draw(lambda M, y0: weltpockets(M, y0 + 1.0)))
@item('coat')
def _(k): knittop(k, 'coat', hem=.1, ext=5.6 if k == 'm' else 6.6, flare=.16, off=.18, loose=1.05, fatm=.14, hipm=.14, front=openfront(.34, .16), neck=.98, nw=0, add=lambda *a: collar(.34, .82, .20, .34)(*a[:2], lapel(.72, lambda M: M.hip + 1.3, lambda M: M.NK - .55)(*a), a[3]), hems=0, band=(2, 2), bend=5., stiff=30, body_=.02, sleeve=.05, tris=6500, cuffn=0, cuffp=0, neckpin=.4, boxy=.94 if k == 'm' else .84, prints=draw(lambda M, y0: weltpockets(M, M.hip - .2), lambda M, y0: edgestitch()))
@item('denim')
def _(k): knittop(k, 'denim', hem=-.05, off=.14, loose=1.2, fatm=.12, hipm=.13, front=openfront(.30, .12), neck=.94, nw=0, add=collar(.32, .58, .14, .22), hems=.07, snugh=.3, band=(2, 2), bend=5, stiff=35, body_=.06, sleeve=.12, tris=5600, cuffn=.15, cuffd=.16, neckpin=.4, prints=draw(lambda M, y0: chestpocket(M, .55, M.sh[1] - 1.25, .70, .72, True, True), lambda M, y0: denimlines(M, y0)))
@item('puffer')
def _(k): knittop(k, 'puffer', hem=-.25, off=.34, loose=1.5, fatm=.14, hipm=.16, front=openfront(.30, .10), neck=1.0, nw=0, add=highcollar, hems=.06, snugh=.3, band=(0, 0), bend=6, stiff=35, body_=.05, sleeve=.08, tris=6500, cuffn=.2, cuffd=.2, neckpin=.4, seams=0, puff=(.74, .20))
# ---- what is printed on cloth (own drawings)
def camo(cols, size=1.):
    def f(col, al, Q, seed=0):
        q = Q * [1, 1, 1.]; k = np.zeros(Q.shape[:2], int); g = col.mean(-1, keepdims=True) / .62
        for i, t in enumerate((.18, .30, .42)): n = noise(q * [1.25, .9, 1.1], 1.7 / size, seed + 3 + i * 2) + .55 * noise(q, 4.4 / size, seed + 11 + i); k[n > t] = i + 1
        col[...] = np.array(cols)[k] * g; al[...] = 0
    return f
CAMO = dict(wood=((.36, .36, .25), (.22, .25, .15), (.30, .22, .15), (.10, .11, .09)), sand=((.62, .54, .40), (.50, .41, .28), (.70, .63, .50), (.36, .29, .20)))
def crest():      # a sun over rolling waves in a ring, with two palm leaves: a mask of 640 x 512
    from PIL import ImageDraw
    K = 3; im = Image.new('L', (640 * K, 512 * K), 0); d = ImageDraw.Draw(im); cx, cy, R0 = 320, 240, 200; L = lambda P, w, c=255: d.line([(x * K, y * K) for x, y in P], fill=c, width=int(w * K), joint='curve'); G = lambda P, c=255: d.polygon([(x * K, y * K) for x, y in P], fill=c); C = lambda x, y, r, c=255: d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=c)
    C(cx, cy - 10, 62); [G([(cx + np.cos(t - .06) * 78, cy - 10 - np.sin(t - .06) * 78), (cx + np.cos(t) * (150 if i % 2 else 122), cy - 10 - np.sin(t) * (150 if i % 2 else 122)), (cx + np.cos(t + .06) * 78, cy - 10 - np.sin(t + .06) * 78)]) for i, t in enumerate(np.linspace(-.05, np.pi + .05, 17))]
    for j in range(4):
        y = cy + 30 + j * 42; off_ = (j % 2) * 42
        for i in range(-1, 6):
            x = cx - 210 + i * 84 + off_; C(x, y + 34, 48, 0)
            for q in range(3): r = 44 - q * 14; L([(x + np.cos(t) * r, y + 34 - np.sin(t) * r) for t in np.linspace(0, np.pi, 30)], 7 - q)
    yy, xx = np.mgrid[0:512 * K, 0:640 * K] / K; rr = np.hypot(xx - cx, yy - cy); m = np.asarray(im).copy(); m[rr > R0 - 14] = 0; m[(rr > R0 - 6) & (rr < R0 + 6)] = 255; im = Image.fromarray(m); d = ImageDraw.Draw(im)
    for sg in (-1, 1):
        P = [(cx + sg * np.sin(t) * 236, cy + np.cos(t) * 236) for t in np.linspace(.25, 1.9, 40)]; d.line([(x * K, y * K) for x, y in P], fill=255, width=5 * K)
        for i in range(3, 39, 3):
            x, y = P[i]; dx, dy = P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]; n_ = np.hypot(dx, dy); dx, dy = dx / n_, dy / n_
            for z in (-1, 1): ex, ey = dx * .8 - dy * z * .75, dy * .8 + dx * z * .75; l = 40 * (1 - .5 * i / 39); d.polygon([(q[0] * K, q[1] * K) for q in ((x, y), (x + ex * l * .5 - dy * 5, y + ey * l * .5 + dx * 5), (x + ex * l, y + ey * l), (x + ex * l * .5 + dy * 5, y + ey * l * .5 - dx * 5))], fill=255)
    return np.asarray(im.resize((640, 512), Image.LANCZOS)).astype('f4') / 255
def tribal(M, y, s=1., ink=(.93, .90, .84)):      # the crest on the chest
    A_ = crest()
    def f(M, y0, nd, col, al, H_, on, Q, Nw, px):
        import cv2; fr = Q[..., 2] > M.nz + .15; u = 320 + Q[..., 0] / s * 236; v = 240 - (Q[..., 1] - y) / s * 236; m = cv2.remap(A_, u.astype('f4'), v.astype('f4'), cv2.INTER_LINEAR, borderValue=0) * fr; m = m[..., None]; g = col.mean(-1, keepdims=True) / .62; m = m * (noise(Q, 9, 4) > -.62)[..., None]; col[...] = col * (1 - m) + np.array(ink) * g * m; al[...] = al * (1 - m[..., 0])
    return f
def stripes(ys, w, ink): 
    def f(M, y0, nd, col, al, H_, on, Q, Nw, px):
        for y in ys: m = np.abs(Q[..., 1] - M.sh[1] - y) < w; col[m] = np.array(ink) * col[m].mean(-1, keepdims=True) / .62; al[m] = 0
    return f
def textprint(txt, y, size, ink, back=False, font='black', out=None):       # own words: the city of the game, numbers
    def f(M, y0, nd, col, al, H_, on, Q, Nw, px):
        im, sc = words(txt, font); h, w = im.shape; s = size / h; x = Q[..., 0] * (-1 if back else 1); u = x / s + w / 2; v = (M.sh[1] + y - Q[..., 1]) / s + h / 2; m = ndi.map_coordinates(im, [v, u], order=1, cval=0) * ((Q[..., 2] < M.nz) if back else (Q[..., 2] > M.nz + .1)); g = col.mean(-1, keepdims=True) / .62
        if out is not None: o = ndi.map_coordinates(ndi.maximum_filter(im, 15), [v, u], order=1, cval=0) * ((Q[..., 2] < M.nz) if back else (Q[..., 2] > M.nz + .1)); o = o[..., None]; col[...] = col * (1 - o) + np.array(out) * g * o; al[...] = al * (1 - o[..., 0])
        m = m[..., None]; col[...] = col * (1 - m) + np.array(ink) * g * m; al[...] = al * (1 - m[..., 0])
    return f
import scipy.ndimage as ndi; from PIL import ImageDraw, ImageFont
def words(txt, font):
    f = ImageFont.truetype(FONTS[font], 160); L = txt.split('|'); W_ = max(int(f.getlength(t)) for t in L) + 40; im = Image.new('L', (W_, 175 * len(L) + 30)); dr = ImageDraw.Draw(im); [dr.text((W_ / 2, 95 + 170 * i), t, 255, f, anchor='mm') for i, t in enumerate(L)]; return np.asarray(im).astype('f4') / 255, 1
import glob as _g; _f = lambda *n: next((x for p_ in n for x in _g.glob(p_)), None); FONTS = dict(black=_f(H + '/../../assets/fonts/*.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'), bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def sunset(y, r):         # a sun over the bay, with a palm
    def f(M, y0, nd, col, al, H_, on, Q, Nw, px):
        x, v = Q[..., 0], Q[..., 1] - M.sh[1] - y; fr = Q[..., 2] > M.nz + .1; g = col.mean(-1, keepdims=True) / .62; t = np.clip((v + r) / (2 * r), 0, 1)[..., None]; c = np.array([.86, .20, .42]) * (1 - t) + np.array([.98, .68, .22]) * t; gap = (v < -.1) & (((v * 7) % 1) < np.clip(-v * .7, 0, .6)); m = (np.hypot(x, v) < r) & fr & ~gap; col[m] = (c * g)[m]; al[m] = 0; tr = (np.abs(x - .25 - .12 * (v + r) ** 1.5) < .035) & (v > -r * .95) & (v < r * .25)
        cx, cy = .25 + .12 * (r * 1.25) ** 1.5, r * .25; a = np.arctan2(v - cy, x - cx); d = np.hypot(x - cx, v - cy + .25 * (x - cx) ** 2 * 1.4); lf = np.zeros(x.shape, bool)
        for q in (-.5, .15, .8, 1.5, 2.3, 2.95, 3.6): b = np.abs((a - q + np.pi) % (2 * np.pi) - np.pi); lf |= (b * d < .055 * np.sin(np.clip(d / .55, 0, 1) * np.pi) ** .6) & (d < .55)
        m = (tr | lf) & fr & (np.hypot(x, v) < r * 1.15); col[m] = np.array([.10, .08, .13]) * g[m]; al[m] = 0
    return f
def over(*gs): return lambda *a: [g(*a) for g in gs]
def camoprint(c, seed=0): return lambda M, y0, nd, col, al, H_, on, Q, Nw, px: camo(CAMO[c])(col, al, Q, seed)
def checks(a, b, c=(.9, .88, .84), n=.42):
    def f(M, y0, nd, col, al, H_, on, Q, Nw, px):
        x, y = Q[..., 0] / n, Q[..., 1] / n; g = col.mean(-1, keepdims=True) / .62; X = (x % 1 < .5).astype('f4'); Y = (y % 1 < .5).astype('f4'); k = ((X + Y) / 2)[..., None]; q = np.array(a) * (1 - k) + np.array(b) * k; l = ((np.abs(x % 1 - .25) < .035) | (np.abs(y % 1 - .25) < .035))[..., None]; m = al[..., None] > .5; col[...] = np.where(m, np.where(l, np.array(c) * .85, q) * g, col); al[...] = 0
    return f
# ---------------------------------------------------------------- trousers
def legax(M, q):      # the middle of the leg at that height, left side
    y = q[..., 1]; c = np.stack([np.interp(y, [M.an[1], M.kn[1], M.th[1]], [M.an[0], M.kn[0], M.th[0] * .97]), y, np.interp(y, [M.an[1], M.kn[1], M.th[1]], [M.an[2] + .05, M.kn[2] - .02, M.th[2] - .05])], -1); return c
def legparts(M):
    def part(C): ax = legax(M, C); s = C[:, 0] > 0; up = C[:, 1] > M.crotch; fr = C[:, 2] > np.where(up, M.th[2] - .05, ax[:, 2]); return fr * 2 + s, np.zeros(len(C))
    return part, lambda C: np.tile([0, 1., 0], (len(C), 1))
def pants(k, name, waist=.95, hem=.45, r=(1.0, .72, .62), long_=.03, elastic=0, off=.03, stiff=18., bend=2., prints=None, frames=36, tris=4600, under=.0, belt=1, sub=2, seat=.06, gather=0, variants=None, **o):
    """waist: over the hip joint; hem: over the ankle joint; r: least half width of the leg at thigh, knee, hem (dm); long_: cloth to spare in the length"""
    F = fig(k); M = F.m; W0 = M.hip + waist; H0 = M.an[1] + hem; low = POS0[np.unique(np.concatenate(F.bf))]; d = shell(F.p0, lambda c, q: q[1] < W0 + .6 and abs(q[0]) < 3.2, lambda q, O: np.full(len(q), .02), 0, name=name, region='low'); d.pop('im'); d.pop('O', None); d = used(d); q = d['p']; n = normals(q, d['faces']); y = q[:, 1]
    s = np.where(q[:, 0] < 0, -1., 1.); ax = q * np.stack([s, s * 0 + 1, s * 0 + 1], 1); c = legax(M, ax); v = (ax - c)[:, [0, 2]]; rr = np.linalg.norm(v, axis=1); yt = M.crotch - .35; R = np.interp(y, [H0, M.kn[1], yt], [r[2], r[1], r[0]]); leg = ss(M.crotch + .15, yt - .5, y); nr = np.maximum(rr + off, R); nr = rr + off + (nr - rr - off) * leg; z = ax.copy(); z[:, [0, 2]] = c[:, [0, 2]] + v / np.maximum(rr, 1e-6)[:, None] * nr[:, None]; z[:, 0] = np.where(y < M.crotch + .1, np.maximum(z[:, 0], .02), z[:, 0]); z += n * np.array([1, 0, 1]) * (seat * (1 - leg) * ss(W0, W0 - .5, y))[:, None] * np.stack([s, s * 0 + 1, s * 0 + 1], 1); z[:, 0] *= s; d['p'] = z; d = ease_(d, 3, .5)
    d = cut(d, lambda q: q[:, 1] - H0); d = cut(d, lambda q: W0 - q[:, 1]); d = finer(unwrap(d, *legparts(M)), sub); q0 = d['q0'] = d['p']; y = q0[:, 1]; s = np.where(q0[:, 0] < 0, -1., 1.)
    Rt = q0.copy(); yk = M.crotch; Rt[:, 1] = np.where(y < yk, yk + (y - yk) * (1 + long_), y); ax = q0 * np.stack([s, s * 0 + 1, s * 0 + 1], 1); c = legax(M, ax)
    if elastic: e = ss(H0 + .62, H0 + .42, y)[:, None]; w = ax - c; w[:, 1] = 0; Rt[:, [0, 2]] = ((c + w * (1 - .35 * e)) * np.stack([s, s * 0 + 1, s * 0 + 1], 1))[:, [0, 2]]
    Rt += np.stack([noise(q0, 1.1, 3 + i) for i in range(3)], 1) * .08; pin = ss(W0 - .38, W0 - .10, y) * .95; p1 = F.move(q0, d['w']); fb = fat(F, under); T = tree(fb, F.bf); p1 = snug(p1, T, .05, ss(W0 - .7, W0 - .2, y) * .9)
    if elastic: e = ss(H0 + .55, H0 + .2, y); pin = np.maximum(pin, e * .9); p1 = snug(p1, T, .06, ss(H0 + .75, H0 + .4, y) * .9)
    amp = .06 * (1 - pin) * ss(M.crotch, M.crotch - 1, y); p1 = p1 + normals(p1, d['faces']) * (amp * noise(q0, 1.3, 9))[:, None]
    foot = fat(F, .10) if hem < .5 else fb; fb = np.where((F.p0[:, 1] < M.an[1] + .2)[:, None], foot, fb)
    hi = keep(f'{k}_{name}', lambda go: drape(dict(d, p=p1), fb, F.bf, rest=Rt, pin=pin, stiff=stiff, bend=bend, frames=frames, selfc=0) if go else dict(d, p=p1)); hi = iron(hi, np.full(len(q0), .10), 3); g = rimguard(hi)
    finish(f'{k}_{name}', F, hi, tris, paint=chain(legbase(M, W0, H0, elastic), prints and (lambda *a: prints(M, W0, H0, *a))), variants={v: (lambda *a, h=h: h(M, W0, H0, *a)) for v, h in (variants or {}).items()}, guard=g, thin=(F.p, F.bf), rim=.04, **o)
def ease_(d, n, h): from_ = d['p']; e = iron(d, np.full(len(d['p']), h), n); return e
def legbase(M, W0, H0, elastic):
    def f(col, al, H_, on, Q, Nw, px):
        y = Q[..., 1]; ax = Q * np.where(Q[..., :1] < 0, [-1, 1, 1], [1, 1, 1]); c = legax(M, ax); v = ax - c; g = np.arctan2(v[..., 0], v[..., 2]); up = y > M.crotch; rr = np.hypot(v[..., 0], v[..., 2]); sd = np.where(np.abs(g - 1.5708) < 1, (g - 1.5708) * rr, 9); ins = np.where(~up, np.where(np.abs(np.abs(g + 1.5708)) < 1, (g + 1.5708) * rr, 9), 9); k = np.ones(y.shape)
        for q in (sd, ins): e = ln(q, .018); H_ += -1.2 * e; k *= 1 - .20 * e
        cf = np.where(up, Q[..., 0], 9); e = ln(cf, .016); H_ += -1.2 * e; k *= 1 - .20 * e
        if elastic: b = ss(H0 + .43, H0 + .40, y); H_ += 1.1 * b * (.5 + .5 * np.sin(g * 26)) - 1.5 * ln(y - H0 - .42, .03); k *= 1 - .10 * b * (.5 + .5 * np.sin(g * 26)) - .2 * ln(y - H0 - .42, .03); b = ss(W0 - .36, W0 - .33, y); a = np.arctan2(Q[..., 0], Q[..., 2] - M.nz); H_ += 1.0 * b * (.5 + .5 * np.sin(a * 60)) - 1.4 * ln(y - W0 + .35, .03); k *= 1 - .12 * b * (.5 + .5 * np.sin(a * 60))
        else: H_ += -1. * ln(y - H0 - .20, .018); k *= 1 - .16 * ln(y - H0 - .20, .018)
        col *= k[..., None]
    return f
def jeansart(fade=.22, thread=(.60, .42, .22), rip=0, denim=1):
    def f(M, W0, H0, col, al, H_, on, Q, Nw, px):
        x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; ax = np.abs(x); P2 = np.stack([ax, y], -1); fr = (z > M.th[2] - .05); up = y > M.crotch - .3; st = np.zeros(y.shape); b = W0 - .36
        def stitch(e, dash=1): nonlocal st; st = np.maximum(st, e); 
        w = .012; band_ = (y > b); H_ += 1.4 * band_ - 1.6 * ln(y - b, .02); stitch(ln(y - b - .035, w)); stitch(ln(y - W0 + .06, w))
        pk = [(.50, b), (.60, b - .38), (.86, b - .66), (1.25, b - .80), (1.6, b - .82)]; e = poly(P2, pk, .02) * fr; H_ -= 2. * e; col *= (1 - .3 * e)[..., None]; stitch(poly(P2, [(p_[0] - .05, p_[1] - .05) for p_ in pk], w) * fr); 
        fl = [(.22, b), (.22, b - .85), (.12, b - 1.10), (.0, b - 1.2)]; stitch(poly(np.stack([x, y], -1), fl, w) * fr); H_ += -1.6 * ln(np.where(fr & (y > M.crotch), x, 9), .02)
        yk = lambda a: b - .42 - .22 * (1 - np.clip(a / 1.3, 0, 1)); e = np.where(~fr & up, y - yk(ax), 9); H_ += -1.5 * ln(e, .02); stitch(ln(e + .04, w)); stitch(ln(e + .085, w))
        bp = [(.32, b - .85), (1.12, b - .72), (1.10, b - 1.52), (.72, b - 1.72), (.36, b - 1.60), (.32, b - .85)]; e = poly(P2, bp, .02) * ~fr; ins = cv2_in(P2, bp) & ~fr; H_ += 1.3 * ins - 1.6 * e; stitch(poly(P2, [(.72 + (p_[0] - .72) * .92, b - 1.2 + (p_[1] - b + 1.2) * .94) for p_ in bp], w) * ~fr); stitch(poly(P2, [(.36, b - .95), (1.08, b - .82)], w) * ~fr)
        for a in (.42, 1.18, -.62, 0): m = (np.abs((ax if a >= 0 else ax) - abs(a)) < .05) & (y > b - .05) & (y < W0) & ((fr if a > 0 and a < 1 else ~fr) if a != 1.18 else (z > -9)); H_ += 1.6 * m; col[m] *= .93
        bt = (np.hypot(x, y - W0 + .18) < .075) & fr; col[bt] = (.55, .50, .42); al[bt] = 0; H_ += 1.5 * bt
        c = legax(M, Q * np.where(Q[..., :1] < 0, [-1, 1, 1], [1, 1, 1])); v = ax - c[..., 0]; stitch(ln(np.where(~up, y - H0 - .20, 9), w)); d_ = (np.sin((x + y * 1.1) * 95) > -.35); st = st * d_
        if denim:
            tw = np.sin((x * 1.0 + y * 1.6) * 240) * .5; g = np.exp(-(v / .42) ** 2) * (z > c[..., 2]); f1 = g * ss(M.crotch + .3, M.crotch - 1.2, y) * ss(H0 - 1, M.kn[1] - .6, y); wk = fr * np.exp(-((y - M.crotch - .30 - .25 * ax) / .45) ** 2) * (np.sin((y - ax * .55) * 15 + noise(Q, 1.4, 4)) > .55) * .5; bk = ~fr * np.exp(-((y - M.kn[1] - .1) / .4) ** 2) * (np.sin(y * 16 + ax * 3 + noise(Q, 1.4, 6)) > .5) * .35; n1 = noise(Q, 3, 2) * .05; k = 1 + fade * f1 * 1.5 + fade * wk + fade * bk + n1 * fade * 2 + .03 * tw; edge = ln(H_ * 0 + np.minimum(np.abs(y - b), 9), .05) * .1; col *= (k + edge)[..., None]
        if rip:
            for cx, cy, r_ in ((.95, M.kn[1] + .25, .30), (.85, M.th[1] - 2.2, .22)): m = np.hypot((x - cx) / 1.4, (y - cy) / .55 + .1 * np.sin(x * 40)) < r_; m &= z > c[..., 2]; th = np.sin(y * 210) * .5 + .5; col[m] = np.array([.78, .78, .76]) * (.55 + .45 * th[m])[:, None]; al[m] = 0; H_ += m * (th - 1.5)
        col[...] = col * (1 - st[..., None] * .8) + np.array(thread) * st[..., None] * .8; al[...] = al * (1 - st * .8); H_ += st * .5
    return f
def cv2_in(P2, L):
    x, y = P2[..., 0], P2[..., 1]; o = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(L[:-1], L[1:]): o ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / ((d - b) or 1e-9) + a)
    return o
def slant(crease=0, drawn=0, cargo=0):          # slanted pockets; creases of dress trousers; a drawstring; big pockets on the thigh
    def f(M, W0, H0, col, al, H_, on, Q, Nw, px):
        x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; ax = np.abs(x); P2 = np.stack([ax, y], -1); fr = z > M.th[2] - .05; b = W0 - .36; e = seg(P2, (.98, b), (1.42, b - 1.05), .022) * (z > M.th[2] - .35); H_ -= 1.8 * e; col *= (1 - .3 * e)[..., None]; c = legax(M, Q * np.where(Q[..., :1] < 0, [-1, 1, 1], [1, 1, 1]))
        if not drawn: H_ += 1.2 * (y > b) - 1.4 * ln(y - b, .02); col *= (1 - .22 * ln(y - b, .02))[..., None]; e = ln(np.where(fr & (y > M.crotch + .1), x, 9), .02) + .7 * poly(np.stack([x, y], -1), [(.2, b), (.2, b - .85), (0, b - 1.15)], .014) * fr; H_ -= 1.2 * e; col *= (1 - .16 * e)[..., None]; e = seg(P2, (.45, b - .62), (1.05, b - .62), .03) * ~fr; H_ -= 1.4 * e; col *= (1 - .25 * e)[..., None]
        if crease: e = ln(ax - c[..., 0], .03) * ss(b, b - .8, y); H_ += 2.4 * e; col *= (1 + .07 * e)[..., None]
        if drawn:
            for sg in (1, -1): e = seg(np.stack([x, y], -1), (sg * .10, W0 - .18), (sg * .20, W0 - .95), .032) * fr; H_ += 2.5 * e; m = e > .4; col[m] = np.array([.80, .80, .78]) * .9; al[m] = 0
        if cargo:
            yy = M.kn[1] + 1.65; v = Q * np.where(Q[..., :1] < 0, [-1, 1, 1], [1, 1, 1]) - c; g = np.arctan2(v[..., 0], v[..., 2]) - 1.45; X = g * np.hypot(v[..., 0], v[..., 2]); P3 = np.stack([X, y], -1); w, h = .62, 1.35; L = [(-w, yy), (w, yy), (w, yy - h), (-w, yy - h), (-w, yy)]; m = np.abs(g) < 1.4; e = poly(P3, L, .02) * m; ins = cv2_in(P3, L) & m; H_ += 2.6 * ins - 2.2 * e; fl = [(-w - .03, yy + .1), (w + .03, yy + .1), (w + .03, yy - .34), (-w - .03, yy - .34), (-w - .03, yy + .1)]; e2 = poly(P3, fl, .02) * m; H_ += 1.6 * (cv2_in(P3, fl) & m) - 2. * e2; e3 = seg(P3, (0, yy - .36), (0, yy - h), .03) * m; H_ -= 1. * e3; k = 1 - .26 * np.maximum(e, e2) - .12 * e3
            for sx in (-.42, .42): t = (np.hypot(X - sx, y - yy + .22) < .045) & m; col[t] = (.30, .28, .25); al[t] = 0
            col *= np.clip(k, .4, 1)[..., None]
    return f
@item('jogger')
def _(k): pants(k, 'jogger', waist=1.0 if k == 'm' else 1.25, hem=.38, r=(1.02, .80, .74) if k == 'm' else (.95, .74, .68), long_=.09, elastic=1, prints=slant(drawn=1), bend=2)
@item('baggy')
def _(k): pants(k, 'baggy', waist=.85 if k == 'm' else 1.15, hem=-.42, r=(1.18, 1.04, 1.02) if k == 'm' else (1.10, .98, .98), long_=.07, prints=jeansart(.30), bend=4, stiff=25)
@item('jeans')
def _(k): pants(k, 'jeans', waist=.90 if k == 'm' else 1.2, hem=-.30, r=(.92, .74, .70) if k == 'm' else (.86, .68, .66), long_=.05, prints=jeansart(.26), bend=4, stiff=25)
@item('skinny')
def _(k): pants(k, 'skinny', waist=.90 if k == 'm' else 1.25, hem=.05, r=(.2, .2, .2), long_=.10, off=.05, seat=.02, prints=jeansart(.34, rip=0), bend=1.2, stiff=20)
@item('cargo')
def _(k): pants(k, 'cargo', waist=.90 if k == 'm' else 1.15, hem=-.25, r=(1.10, .94, .84), long_=.07, prints=slant(cargo=1), variants=dict(wood=camoprint('wood', 5), sand=camoprint('sand', 5)), bend=3, stiff=22)
@item('trouser')
def _(k): pants(k, 'trouser', waist=1.0 if k == 'm' else 1.4, hem=-.42, r=(.98, .80, .78) if k == 'm' else (1.05, 1.02, 1.12), long_=.02, prints=slant(crease=1), bend=5, stiff=28)
@item('shorts')
def _(k): pants(k, 'shorts', waist=.95 if k == 'm' else 1.2, hem=M_kn(k) + .35, r=(1.10, 1.06, 1.06), long_=.02, prints=slant(drawn=1), bend=2)
def M_kn(k): M = fig(k).m; return M.kn[1] - M.an[1]
@item('polo')
def _(k): knittop(k, 'polo', cuff=-.24, sleeve=.02, body_=.05, hems=0, hem=-.42, loose=.55, off=.05, bend=.8, stiff=16, add=collar(.24, .42, .10, .16), neck=.82, nw=0, band=(2, 2), girth=-.03, boxy=.82 if k == 'm' else .66, tris=4200, hipm=.08, prints=draw(lambda M, y0: buttons(M, M.NK - 1.75, M.NK - .95, 3)))
@item('blazer')
def _(k): knittop(k, 'blazer', hem=-.2, ext=.9, flare=.03, off=.13, loose=.75, fatm=.12, hipm=.13, front=openfront(.22, .10), neck=.96, nw=0, add=lambda *a: collar(.28, .62, .16, .24)(*a[:2], lapel(.62, lambda M: M.hip + 1.35, lambda M: M.NK - .55)(*a), a[3]), hems=0, band=(2, 2), bend=7., stiff=35, body_=.02, sleeve=.04, tris=6000, cuffn=0, cuffp=0, neckpin=.4, boxy=.86 if k == 'm' else .72, prints=draw(lambda M, y0: flappockets(M, M.hip - .15), lambda M, y0: weltpockets(M, M.sh[1] - 1.55, .62, .05)))
@item('vest')
def _(k): knittop(k, 'vest', cuff=-.4, holes=holesat(1.25), hems=0, hem=.35, loose=.5, off=.24, fatm=.12, hipm=.14, bend=12, stiff=45, band=(2, 0), nw=.0, neck=1.35, seams=0, sleeve=0, body_=.0, girth=.0, tris=5200, frames=14, uneven=.01, boxy=.92, pouch=pouches, prints=draw(lambda M, y0: webbing(M, y0)))
@item('wrap')          # white sleeveless top, crossed over and tied at the waist
def _(k): knittop(k, 'wrap', cuff=-.4, holes=holesat(1.05, .42), hems=0, hem=-.75, loose=.55, bend=.4, stiff=12, band=(2, 0), nw=.12, neck=1.10, seams=0, sleeve=0, body_=.06, girth=-.04, boxy=.45, tris=3600, prints=draw(lambda M, y0: sash(M)))
@item('dress')
def _(k): knittop(k, 'dress', cuff=-.40, hem=.2, ext=5.0, flare=.30, off=.05, loose=.5, sleeve=.02, body_=.04, girth=-.03, hems=0, boxy=.30, neck=1.05, nw=.10, band=(2, 2), bend=.5, stiff=12, tris=5200, prints=draw(lambda M, y0: sash(M)))
@item('skirt')
def _(k): knittop(k, 'skirt', cuff=-.40, hem=.2, ext=5.0, flare=.34, off=.05, loose=.4, sleeve=.02, body_=.02, girth=-.02, hems=0, boxy=.25, nw=.30, band=(2, 2), bend=.7, stiff=14, tris=3600, skirt=1.45, seams=0)
def flappockets(M, y):
    def f(col, al, H_, on, Q, Nw, px): fr = Q[..., 2] > M.nz + .1; P2 = np.stack([np.abs(Q[..., 0]), Q[..., 1]], -1); L = [(.55, y), (1.35, y + .06), (1.35, y - .30), (.55, y - .36), (.55, y)]; e = poly(P2, L, .02) * fr; H_ += 1.4 * (cv2_in(P2, L) & fr) - 2 * e; col *= (1 - .28 * e)[..., None]
    return f
def pouches(M, q):        # three magazine pouches on the belly, two small ones on the chest, a pack on the back
    fr = q[:, 2] > M.nz + .1; x, y = q[:, 0], q[:, 1]; o = np.zeros(len(q)); bx = lambda cx, cy, w, h: ss(w, w - .07, np.abs(x - cx)) * ss(h, h - .07, np.abs(y - cy))
    for cx in (-.72, 0, .72): o = np.maximum(o, .30 * bx(cx, M.hip + 1.35, .33, .52) * fr)
    for cx, h in ((-.72, .30), (.66, .24)): o = np.maximum(o, .20 * bx(cx, M.sh[1] - 1.35, .34, h) * fr)
    return np.maximum(o, .28 * bx(0, M.sh[1] - 1.6, .95, 1.1) * ~fr)
def webbing(M, y0):
    def f(col, al, H_, on, Q, Nw, px):
        x, y = Q[..., 0], Q[..., 1]; fr = Q[..., 2] > M.nz + .1; w = (y % .28) / .28; b = ss(.0, .08, w) * ss(.62, .54, w); st = ln((x % .38) - .19, .02); H_ += 1.5 * b - 1.2 * b * st; g = 1 - .10 * b - .12 * st * b; g = g - .22 * ln((y % .28) - .175, .018)
        for cx in (-.72, 0, .72): L = [(cx - .33, M.hip + 1.87), (cx + .33, M.hip + 1.87), (cx + .33, M.hip + 1.45), (cx - .33, M.hip + 1.45), (cx - .33, M.hip + 1.87)]; P2 = np.stack([x, y], -1); m = cv2_in(P2, L) & fr; e = poly(P2, L, .02) * fr; H_ += 2 * m - 2.5 * e; g = np.where(m, 1.0, g) - .3 * e
        col *= np.clip(g, .4, 1.1)[..., None]
    return f
def sash(M):
    def f(col, al, H_, on, Q, Nw, px):
        x, y = Q[..., 0], Q[..., 1]; yb = M.hip + 1.75; b = ss(.17, .15, np.abs(y - yb)); H_ += 2.2 * b - 2 * ln(np.abs(y - yb) - .17, .02) + b * .8 * np.sin(y * 60 + noise(Q, 1.5, 3) * 5); col *= (1 - .22 * ln(np.abs(y - yb) - .17, .025))[..., None]; fr = Q[..., 2] > M.nz + .1; P2 = np.stack([x, y], -1)
        for c in ((.12, -.95), (-.18, -.80)): e = seg(P2, (0, yb), (c[0], yb + c[1]), .07) * fr; H_ += 1.8 * e * (e > .3); col *= (1 - .16 * ln(e - .3, .12) * fr)[..., None]
        k = np.hypot(x / .16, (y - yb) / .13); H_ += 3 * ss(1, .7, k) * fr; col *= (1 - .2 * ln(k - 1, .15) * fr)[..., None]
    return f
if __name__ == '__main__':
    for a in sys.argv[1:]: k, n = a.split(':'); bpy.ops.wm.read_factory_settings(use_empty=True); ITEMS[n](k)
