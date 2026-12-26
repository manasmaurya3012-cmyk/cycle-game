"""Shoes, glasses, caps, watches, bags. Shoes start from MakeHuman community meshes (see README for the authors), the rest is built here.
usage: python acc.py m:retro f:round ..."""
from hair import *
from wardrobe import wear, noise
ACC = {}
def acc(*n):
    def f(g):
        for x in n: ACC[x] = g
        return g
    return f
def bone(n, b): W_ = np.zeros((n, len(BN))); W_[:, BN.index(b)] = 1; return W_
def save(k, name, F, parts, A=512, **meta):
    """parts: dict(P (relaxed pose), T, uv per corner in 0..1 of its own tile, W, im (h x w x 4: grey cloth, alpha 1 = dyeable), H height map in mm or None). Tiles are packed side by side"""
    n = len(parts); g = int(np.ceil(np.sqrt(n))); ims = [p['im'] for p in parts]; hs = [(im.shape[1], im.shape[0]) for im in ims]; po = pack([(w + 4, h + 4) for w, h in hs], A); assert po, (name, 'does not fit', hs); C = np.zeros((A, A, 4), 'f4'); C[..., 3] = 1; Nn = np.zeros((A, A, 3), 'f4'); Nn[..., 2] = 1; P = []; T = []; U = []; W_ = []; o = 0
    for p, (x, y), (w, h) in zip(parts, po, hs):
        C[y:y + h + 4, x:x + w + 4] = np.pad(p['im'], ((2, 2), (2, 2), (0, 0)), 'edge')
        if p.get('H') is not None: gy, gx = np.gradient(p['H'].astype('f4')); m = np.dstack([-gx, -gy, np.ones_like(gx)]) * [p.get('nk', 1.), p.get('nk', 1.), 1]; m /= np.linalg.norm(m, axis=2, keepdims=True); Nn[y:y + h + 4, x:x + w + 4] = np.pad(m, ((2, 2), (2, 2), (0, 0)), 'edge')
        u = np.array(p['uv'], 'f8'); u = np.stack([(x + 2 + u[..., 0] * w) / A, 1 - (y + 2 + u[..., 1] * h) / A], -1); U.append(u); P.append(p['P']); T.append(np.array(p['T']) + o); W_.append(p['W']); o += len(p['P'])
    P, T, U, W_ = map(np.concatenate, (P, T, U, W_)); Image.fromarray((C.clip(0, 1) * 255 + .5).astype('u1'), 'RGBA').save(WK + f'{k}_{name}_c.png'); Image.fromarray(((Nn * .5 + .5).clip(0, 1) * 255 + .5).astype('u1')).save(WK + f'{k}_{name}_n.png'); np.savez(WK + f'{k}_{name}.npz', P=P.astype('f4'), Pt=P, T=T, U=U.astype('f4'), W=W_, px=0, meta=json.dumps(meta)); print(k, name, 'tris', len(T), flush=True)
def flatim(c, dye_=1., w=16, h=16): a = np.ones((h, w, 4), 'f4'); a[..., :3] = c; a[..., 3] = dye_; return a
def tube(C, r, n=6, closed=False, flat=1., up=None):       # a wire along a curve
    C = np.asarray(C, 'f8'); m = len(C); D = un(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else un(np.gradient(C, axis=0)); up = np.array([0, 0, 1.]) if up is None else np.asarray(up, 'f8'); X = un(np.cross(D, up)); Y = un(np.cross(X, D)); r = np.broadcast_to(r, m); a = np.arange(n) / n * 2 * np.pi; P = (C[:, None] + X[:, None] * (np.cos(a)[None, :, None] * r[:, None, None]) + Y[:, None] * (np.sin(a)[None, :, None] * r[:, None, None] * flat)).reshape(-1, 3); T = []; U = []
    for i in range(m if closed else m - 1):
        for j in range(n): q = lambda i_, j_: (i_ % m) * n + j_ % n; A, B, D_, E = q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j); T += [[A, B, D_], [A, D_, E]]; u0, u1, v0, v1 = i / m, (i + 1) / m, j / n, (j + 1) / n; U += [[(u0, v0), (u0, v1), (u1, v1)], [(u0, v0), (u1, v1), (u1, v0)]]
    if not closed:
        for i, s_ in ((0, 1), (m - 1, -1)):
            for j in range(1, n - 1): t = [i * n, i * n + j, i * n + j + 1]; T.append(t if s_ < 0 else t[::-1]); U.append([(0, 0)] * 3)
    return P, np.array(T), np.array(U, 'f8')
def grid(P, closed=False, flip=False):       # a net of points (rows x columns) as triangles
    m, n = P.shape[:2]; T = []; U = []
    for i in range(m - 1):
        for j in range(n if closed else n - 1):
            q = lambda a, b: a * n + b % n; t = [q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)]; u = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]; u = [(a / (n if closed else n - 1), b / (m - 1)) for a, b in u]
            if flip: t, u = t[::-1], u[::-1]
            T += [[t[0], t[1], t[2]], [t[0], t[2], t[3]]]; U += [[u[0], u[1], u[2]], [u[0], u[2], u[3]]]
    return P.reshape(-1, 3), np.array(T), np.array(U, 'f8')
def rbox(c, half, r=.06, n=4, squash=None):     # a box with round edges; uv: a cross of six faces laid in a row of three by two
    P = []; T = []; U = []; o = 0; half = np.array(half, 'f8')
    for f, (ax, s_) in enumerate(((2, 1), (2, -1), (0, 1), (0, -1), (1, 1), (1, -1))):
        a, b = [(0, 1), (0, 1), (2, 1), (2, 1), (0, 2), (0, 2)][f]; g = np.linspace(-1, 1, n + 1); g = np.sign(g) * np.abs(g) ** .6; q = np.zeros((n + 1, n + 1, 3)); q[..., a] = g[None] * half[a]; q[..., b] = -g[:, None] * half[b]; q[..., ax] = s_ * half[ax]; i = np.clip(q, -(half - r), half - r); d = q - i; q = i + un(d) * r; e = np.cross(q[0, 1] - q[0, 0], q[1, 0] - q[0, 0]); fl = e[ax] * s_ < 0
        if s_ < 0 and ax != 1 or (ax == 0 and s_ > 0): pass
        p, t, u = grid(q + np.array(c), flip=fl); u = np.stack([(u[..., 0] + f % 3) / 3, (u[..., 1] + f // 3) / 2], -1); P.append(p); T.append(t + o); U.append(u); o += len(p)
    P, T, U = map(np.concatenate, (P, T, U)); return (P if squash is None else squash(P)), T, U
def orient(P, T, U, c=None):       # triangles look away from c
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); m = (n * (P[T].mean(1) - (P.mean(0) if c is None else c))).sum(1) < 0; T = T.copy(); U = U.copy(); T[m] = T[m][:, ::-1]; U[m] = U[m][:, ::-1]; return P, T, U
# ---------------------------------------------------------------- shoes
SHOES = dict(retro=('culturalibre_sneakers', 'culturalibre_sneakers', dict(sole=.32)), canvas=('elvs_zombie_killer_sneakers', 'elvs_zombie_killer_sneakers', dict(sole=.30)), low=('punkduck_tennis_shoes', 'punkduck_tennis_shoes', dict(sole=.26, top=1.05)), runner=('punkduck_running_shoes_01', 'punkduck_running_shoes_01', dict(sole=.30)), slip=('punkduck_comfortable_sneakers', 'punkduck_comfortable_sneakers', dict(sole=.24)), oxford=('mindfront_shoes_oxford_male', 'mindfront_shoes_oxford_female', dict(sole=.0, top=1.15)), boots=('mindfront_shoes_biker_boots_male', 'mindfront_shoes_biker_boots_female', dict(sole=.0, tris=1900)), ankle=('toigo_ankle_boots_male', 'toigo_ankle_boots_female', dict(sole=.0)), flats=('toigo_ballet_flats', 'toigo_ballet_flats', dict(sole=.0)), knee=('punkduck_riding_boots', 'punkduck_riding_boots', dict(sole=.0)))
def shoe(k, name):
    F = Fig(k); a, b, o = SHOES[name]; d = wear(a if k == 'm' else b, F.p0, 'fix', pre=4000); ym = d['p'][:, 1].min()
    if o.get('top'): d = only(d, lambda c, f: c[1] < ym + o['top'])
    d = used(d); d['q0'] = d['p'].copy(); T = o.get('tris', 1500); T, Fu = tris_(d['faces'], d['fuv']); U = d['uv'][Fu]; P = F.move(d['p'], d['w']); lo = light(dict(d, p=P), o.get('tris', 1500)); A = 512; im = d['im'].convert('RGB'); a = np.asarray(im.resize((A, A), Image.LANCZOS)).astype('f4') / 255; V = lo['U'].astype('f8').copy(); V = V - np.floor(V.min((0, 1))); V[..., 1] = 1 - V[..., 1]; inv = None
    kd = cKDTree(P); q0 = d['q0'][kd.query(lo['P'])[1]]; on, Q = raster(V * A - .5, q0[lo['T']], A); g = a.mean(2); y = Q[..., 1] - ym; s_ = o['sole']; up = on & (y > s_ if s_ else on); m = np.median(g[up]) if up.any() else .5; lum = np.clip(g / max(m, .04), .25, 1.9) if m > .25 else np.clip(1 + (g - m) * 2.2, .4, 1.8); col = np.repeat((lum * .62)[..., None], 3, 2); al = np.ones((A, A), 'f4')
    if s_: so = ss(s_ + .02, s_ - .02, y + .07 * ss(0, 2.4, Q[..., 2] - Q[on][:, 2].min()) * 0); w = np.clip(g / max(np.median(g[on & (y < s_)]), .05), .5, 1.15) * .84; grip = 1 - .5 * ((y < .07) & on); col = col * (1 - so[..., None]) + (np.array([.95, .94, .91]) * (w * grip)[..., None]) * so[..., None]; al = al * (1 - so)
    if name in ('retro', 'runner', 'canvas'):         # a second tone on the tongue side and the heel, own cut
        z = Q[..., 2]; z0, z1 = Q[on][:, 2].min(), Q[on][:, 2].max(); t = (z - z0) / (z1 - z0); h = y; e = (ss(.30, .24, t + .10 * (h - .5)) + ss(.80, .84, t)) * (y > s_ + .02) if name != 'canvas' else ss(.82, .86, t) * (y > s_ - .1); e = np.clip(e, 0, 1); col = col * (1 - e[..., None]) + np.array([.86, .85, .82]) * lum.clip(.6, 1.15)[..., None] * e[..., None]; al = al * (1 - e)
    if name in ('oxford', 'boots', 'ankle', 'knee', 'flats'): h = ss(.14, .10, y); col = col * (1 - h[..., None]) + np.array([.10, .085, .075]) * h[..., None]; al = al * (1 - h)
    N = pores_(a, .9); hiN = smoothn(P, np.array([(f[0], f[i], f[i + 1]) for f in d['faces'] for i in range(1, len(f) - 1)])); B = shade2(lo['P'].astype('f8'), smoothn(lo['P'].astype('f8'), lo['T']), lo['P'].astype('f8'), lo['T'], [], 16, 1.2); onb, ao = raster(V * A - .5, B[lo['T']][..., None], A); col = col * (.45 + .55 * np.clip(ao * 1.3, 0, 1)); col, al, N = fill(on, col, al, N); Image.fromarray((np.dstack([col, al]).clip(0, 1) * 255 + .5).astype('u1'), 'RGBA').save(WK + f'{k}_{name}_c.png'); Image.fromarray(((N * .5 + .5).clip(0, 1) * 255 + .5).astype('u1')).save(WK + f'{k}_{name}_n.png')
    U2 = V.copy(); U2[..., 1] = 1 - U2[..., 1]; lo['U'] = U2; lo = lip(lo, .03); np.savez(WK + f'{k}_{name}.npz', P=lo['P'], Pt=lo['P'], T=lo['T'], U=lo['U'], W=lo['W'], px=0, meta=json.dumps(dict(sole=float(F.move(d['p'], d['w'])[:, 1].min() - F.y0)))); print(k, name, 'tris', len(lo['T']), 'sole %.2f' % (P[:, 1].min() - F.y0), flush=True)
def pores_(a, k): g = a.mean(2); h = blur(g, .7) - blur(g, 8); gy, gx = np.gradient(h * 7 * k); n = np.dstack([-gx, -gy, np.ones_like(g)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
for n_ in SHOES: ACC[n_] = lambda k, name=n_: shoe(k, name)
# ---------------------------------------------------------------- glasses
def lensline(kind, n=28):          # the outline of the left glass, half width and height about its middle
    a = np.arange(n) / n * 2 * np.pi; c, s_ = np.cos(a), np.sin(a); p = {'round': (.235, .225, 2.), 'square': (.27, .19, 4.), 'aviator': (.285, .245, 2.5), 'sport': (.33, .165, 3.), 'cat': (.275, .185, 2.8), 'thin': (.255, .165, 3.2)}[kind]; e = 2 / p[2]; x = p[0] * np.sign(c) * np.abs(c) ** e; y = p[1] * np.sign(s_) * np.abs(s_) ** e
    if kind == 'aviator': y = y * (1 + .14 * (y < 0)); x = x * (1 - .16 * np.clip(-y / .28, 0, 1)) + .035 * np.clip(-y / .28, 0, 1)
    if kind == 'cat': y = y + .10 * np.clip(x / .275, 0, 1) ** 2 * (y > 0); x = x * (1 + .06 * (y > 0))
    if kind == 'sport': y = y * (1 - .22 * np.clip(x / .33, 0, 1)) + .03 * x
    return x, y
@acc('round', 'square', 'aviator', 'sport', 'cat', 'thin')
def glasses(k, name):
    s = skull(k); F = s.F; E = s.E; T_ = s.tree; zs = lambda x, y: (lambda r: r[0][2] if r[0] is not None else 1.)(T_.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))); zb = max(zs(x, E + .12) for x in (.12, .2, .3, .4)); nose = zs(0, E - .05); zf = max(zb, nose - .02) + .085; ear = F.p[s.ear]; ez = np.percentile(ear[:, 2], 40); ey = E + .055; ex = .80 if k == 'm' else .785; x, y = lensline(name); cx = .345 if name != 'sport' else .36; cy = E - .045; wire = name in ('aviator', 'round', 'thin'); r = .016 if wire else .030; R_ = 1.9 if name != 'sport' else 1.05
    curve = lambda X: zf - (R_ - np.sqrt(np.maximum(R_ ** 2 - X ** 2, .05))); parts = []; W1 = lambda P: bone(len(P), 'head'); fr = flatim((.62,) * 3); lens = flatim((.10, .11, .13), 0); g = np.linspace(0, 1, 16)[:, None, None]; lens[..., :3] = np.array([.05, .06, .075]) * (1 - g) + np.array([.20, .20, .23]) * g
    if name in ('thin', 'square') and False: pass
    for sg in (1, -1):
        X = sg * (cx + x); Y = cy + y; C = np.stack([X, Y, curve(X)], 1); p, t, u = tube(C, r, 6, True, 1.2 if not wire else 1.); parts.append(dict(P=p, T=t, uv=u * 0 + .5, W=W1(p), im=fr)); m = len(C); mid = np.array([[sg * cx, cy, curve(np.array(sg * cx)) + .012]]); p = np.concatenate([C * [1, 1, 1] + [0, 0, .004], mid]); t = np.array([(i, (i + 1) % m, m) for i in range(m)]); u = np.stack([(p[:, 0] - p[:, 0].min()) / np.ptp(p[:, 0]), 1 - (p[:, 1] - p[:, 1].min()) / np.ptp(p[:, 1])], 1)[t]
        if sg < 0: t, u = t[:, ::-1], u[:, ::-1]
        parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=lens, lens=1)); hx = sg * (cx + x.max()); a = np.array([hx, cy + .08 + (0 if name != 'cat' else .05), curve(hx)]); b = np.array([sg * (ex + .035), ey, ez + .12]); c_ = np.array([sg * (ex + .005), ey - .13, ez - .10]); L = [a, a + [sg * .035, 0, -.05]] + [a + (b - a) * q + np.array([sg * .03, 0, 0]) * np.sin(np.pi * q) for q in (.25, .5, .75, 1)] + [(b + c_) / 2 + [0, .015, 0], c_]; p, t, u = tube(L, r * (.9 if wire else 1), 5, False, 1.5 if not wire else 1., [1, 0, 0]); parts.append(dict(P=p, T=t, uv=u * 0 + .5, W=W1(p), im=fr))
    X = np.linspace(-(cx - np.abs(x).max()) - .01, cx - np.abs(x).max() + .01, 5); br = np.stack([X, cy + .055 + .03 * np.cos(X / .12), curve(X) + .01], 1); p, t, u = tube(br, r, 6); parts.append(dict(P=p, T=t, uv=u * 0 + .5, W=W1(p), im=fr))
    if name == 'aviator': br[:, 1] += .085; br[:, 0] *= 1.9; p, t, u = tube(br, r, 5); parts.append(dict(P=p, T=t, uv=u * 0 + .5, W=W1(p), im=fr))
    save(k, name, F, parts, 128)
# ---------------------------------------------------------------- caps
def dome(s, line, off, n=40, m=11, top=0.):       # the head seen from its middle, above a line: rows from the brim to the crown
    P = np.zeros((m, n, 3)); c = np.array([0, s.E + .30, .42 + .02])
    for j in range(n):
        a = 2 * np.pi * j / n - np.pi; y0 = line(np.degrees(a)); r0 = None
        for i in range(m):
            t = i / (m - 1); e0 = np.arctan2(y0 - c[1], .95); e = e0 + (np.pi / 2 - e0) * t; d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); r = s.tree.ray_cast(Vector(c + d * 3), Vector(-d)); h = 3 - r[3]; P[i, j] = c + d * (h + off(t, a)) + [0, top * t ** 2, 0]
    P[-1] = P[-1].mean(0)
    for _ in range(3): Q = (np.roll(P, 1, 1) + 2 * P + np.roll(P, -1, 1)) / 4; Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; P[:-1] = Q[:-1]
    return P
def knitpic(w, h, ribs_=60, band=.0):
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); H_ = (.5 + .5 * np.sin(x * 6.2832 * ribs_)) * 1.4; c = .62 * (.86 + .14 * (.5 + .5 * np.sin(x * 6.2832 * ribs_))); a = np.ones((h, w, 4), 'f4'); a[..., :3] = c[..., None]; return a, H_
def bill(s, y, z0, w=.62, l=.78, droop=.16, k=9):
    P = np.zeros((5, k, 3)); 
    for j in range(k):
        a = (j / (k - 1) - .5) * 2; x = np.sin(a * 1.15) * w / np.sin(1.15); zb = z0 - .52 * (1 - np.sqrt(1 - min(.98, (x / .86) ** 2)))
        for i in range(5): t = i / 4; P[i, j] = [x * (1 + .05 * t), y - droop * t ** 1.4 - .16 * a * a * (.4 + .6 * t), zb + l * t * np.sqrt(max(0, 1 - a ** 4 * .92)) - .02]
    return P
@acc('cap', 'beanie', 'bucket', 'band', 'helmet', 'peaked')
def headwear(k, name):
    s = skull(k); E = s.E; F = s.F; parts = []; W1 = lambda P: bone(len(P), 'head'); top = E + .40; meta = {}
    if name == 'cap':
        L = lambda a: E + .36 - .20 * (1 - np.cos(np.radians(a))) / 2; P = dome(s, L, lambda t, a: .115 + .03 * np.sin(np.pi * t), top=.06); p, t, u = grid(P, True); a, H_ = knitpic(256, 160, 0); y, x = np.mgrid[0:160, 0:256] / np.array([160, 256]).reshape(2, 1, 1); seam = np.min([np.abs(x - q) for q in (0, 1 / 6, 2 / 6, .5, 4 / 6, 5 / 6, 1)], 0); g = 1 - .22 * ln_(seam, .006) - .10 * ln_(seam - .018, .004) - .10 * ln_(y - .10, .012); a[..., :3] *= g[..., None]; H_ = -1.2 * ln_(seam, .008); ey_ = np.min([np.hypot((x - q) * 1.8, y - .62) for q in (1 / 12, 3 / 12, 5 / 12, 7 / 12, 9 / 12, 11 / 12)], 0); a[..., :3] *= (1 - .5 * (ey_ < .018))[..., None]; parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=H_, nk=2)); z0 = P[0, 20, 2]; B = bill(s, L(0) + .03, z0); n = np.zeros_like(B); lo = B - [0, .035, 0]; b, t, u = grid(B); im = flatim((.62,) * 3, 1, 96, 64); yy, xx = np.mgrid[0:64, 0:96]; 
        for q in range(6): im[..., :3] *= (1 - .12 * ln_((yy / 64 + .10 * ((xx / 96 - .5) * 2) ** 2) - .18 - q * .13, .010))[..., None]
        up = orient(b, t, u, b.mean(0) - [0, 5, 0]); parts.append(dict(zip(('P', 'T', 'uv'), up), W=W1(b), im=im)); b2 = lo.reshape(-1, 3); dn = orient(b2, t, u, b2.mean(0) + [0, 5, 0]); parts.append(dict(zip(('P', 'T', 'uv'), dn), W=W1(b2), im=im * [.7, .7, .7, 1])); e = np.concatenate([B[1:, 0][::-1][:0], B[:, 0], B[-1, 1:-1], B[::-1, -1]]); p, t, u = tube(e - [0, .017, 0], .020, 5, up=[0, 1, 0]); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.58,) * 3))); c = P[-1, 0]; p, t, u = rbox(c + [0, .01, 0], (.05, .025, .05), .024, 2); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.6,) * 3))); meta['cut'] = [E + .36 - .10, .12]
    if name == 'beanie':
        L = lambda a: E + .34 - .16 * (1 - np.cos(np.radians(a))) / 2; P = dome(s, L, lambda t, a: .10 + .05 * np.sin(np.pi * t), top=.16); p, t, u = grid(P, True); a, H_ = knitpic(320, 140, 44); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=H_, nk=1.4)); d = un((P[1] - s.c) * [1, 0, 1]); up = np.array([0, 1, 0]); C = np.stack([P[0] + d * .0 - up * .01, P[0] + d * .055 + up * .0, P[0] + d * .075 + up * .13, P[0] + d * .065 + up * .27, P[0] + d * .01 + up * .30]); p, t, u = grid(C, True); a, H_ = knitpic(320, 48, 44); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=H_, nk=1.6)); meta['cut'] = [E + .34 - .08, .10]
    if name == 'bucket':
        L = lambda a: E + .38 - .10 * (1 - np.cos(np.radians(a))) / 2; P = dome(s, L, lambda t, a: .13 + .05 * ss(.0, .5, t) * (1 - ss(.6, 1, t)), top=.05); p, t, u = grid(P, True); a, H_ = knitpic(256, 128, 0); y = np.mgrid[0:128, 0:256][0] / 128; a[..., :3] *= (1 - .16 * ln_(y - .62, .012) - .12 * ln_(y - .05, .012))[..., None]; parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=-1. * ln_(y - .62, .02), nk=2)); d = un((P[1] - s.c) * [1, 0, 1]); up = np.array([0, 1, 0]); w = np.linspace(0, 1, 5)[:, None, None]; C = P[0][None] + d[None] * (.42 * w) - up * (.26 * w ** 1.2 - .02); p, t, u = grid(C, True); a, _ = knitpic(256, 64, 0); y = np.mgrid[0:64, 0:256][0] / 64; [a.__setitem__((..., slice(0, 3)), a[..., :3] * (1 - .14 * ln_(y - q, .02))[..., None]) for q in (.15, .32, .49, .66, .83)]; parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u, p.mean(0) - [0, 6, 0])), W=W1(p), im=a)); p2 = p - un((p - s.c) * [1, 0, 1]) * .012 - [0, .02, 0]; parts.append(dict(zip(('P', 'T', 'uv'), orient(p2, t, u, p2.mean(0) + [0, 6, 0])), W=W1(p), im=a * [.65, .65, .65, 1])); meta['cut'] = [E + .38 - .05, .06]
    if name == 'band':
        L = lambda a: E + .50 - .22 * (1 - np.cos(np.radians(a))) / 2; P = dome(s, L, lambda t, a: .10, m=14); d = un((P[1] - s.c) * [1, .3, 1]); up = np.array([0, 1, 0]); B0 = P[0]; B1 = P[2]; C = np.stack([B0 - d * .06, B0 + d * .02, (B0 + B1) / 2 + d * .035, B1 + d * .02, B1 - d * .07]); p, t, u = grid(C, True); a, H_ = knitpic(256, 48, 50); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=H_)); meta['cut'] = None
    if name == 'helmet':
        L = lambda a: E + (.42 if abs(a) < 55 else .16 if abs(a) > 118 else .30) ; L = lambda a: E + np.interp(abs(a), [0, 48, 72, 100, 125, 180], [.44, .42, .30, .30, .0, -.06]); P = dome(s, L, lambda t, a: .20, n=44, m=12, top=.05); p, t, u = grid(P, True); a, H_ = knitpic(320, 160, 0); y, x = np.mgrid[0:160, 0:320] / np.array([160, 320]).reshape(2, 1, 1); r = np.random.default_rng(4); nz = blur(r.normal(size=(160, 320)), .8); a[..., :3] *= (1 + .05 * nz / nz.std() - .3 * ln_(y - .06, .02))[..., None]; parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u)), W=W1(p), im=a, H=nz * .8)); d = un((P[0] - s.c) * [1, .2, 1]); C = np.stack([P[0], P[0] - d * .05 - [0, .01, 0], P[1] - d * .05]); p, t, u = grid(C, True); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u, p.mean(0) - [0, 5, 0])), W=W1(p), im=flatim((.16,) * 3, 0)))
        for sg in (1, -1): q = P[2, 20 + 12 * sg]; p, t, u = rbox(q + [sg * .02, .02, .0], (.03, .06, .24), .025, 2); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.13,) * 3, 0)))
        q = P[2, 22]; p, t, u = rbox(q + [0, .03, .02], (.10, .09, .04), .03, 2); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.13,) * 3, 0)))
        for sg in (1, -1):       # chin strap
            C = [[sg * .80, E + .22, .62], [sg * .77, E - .25, .66], [sg * .58, E - .72, .92], [sg * .25, E - .98, 1.12], [0, E - 1.03, 1.18]]; C = [np.array(c) for c in C]; Cc = []
            for c in C: q, nn = near(s.tree, [c]); Cc.append(q[0] + nn[0] * .035)
            p, t, u = tube(Cc, .042, 5, flat=.3, up=[sg, 0, 0]); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.14,) * 3, 0)))
        meta['cut'] = [E + .16, .16]
    if name == 'peaked':
        L = lambda a: E + .40 - .10 * (1 - np.cos(np.radians(a))) / 2; P = dome(s, L, lambda t, a: .11, m=11); d = un((P[1] - s.c) * [1, 0, 1]); up = np.array([0, 1, 0]); B = P[0]; f = (.5 + .5 * np.cos(np.linspace(-np.pi, np.pi, 41)[:-1]))[:, None]; C = np.stack([B, B + up * .13, B + up * .26, B + up * (.34 + .10 * f) + d * .22, B + up * (.40 + .16 * f) + d * .24, (B * [.75, 0, .75] + [0, 0, .42 * .25]) + up * (B[:, 1:2] + .46 + .16 * f), np.tile((B.mean(0) + [0, .56, 0])[None], (40, 1))]); p, t, u = grid(C, True); a = flatim((.62,) * 3, 1, 256, 128); y = np.mgrid[0:128, 0:256][0] / 128; m = y < .333; a[m, :3] = (.09, .09, .11); a[m, 3] = 0; m = np.abs(y - .333) < .012; a[m, :3] = (.72, .60, .28); a[m, 3] = 0; parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u, B.mean(0))), W=W1(p), im=a)); b = bill(s, L(0) + .02, B[20, 2], .60, .50, .26); p, t, u = grid(b); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u, p.mean(0) - [0, 5, 0])), W=W1(p), im=flatim((.05, .05, .06), 0))); parts.append(dict(zip(('P', 'T', 'uv'), orient(p - [0, .02, 0], t, u, p.mean(0) + [0, 5, 0])), W=W1(p), im=flatim((.04, .04, .05), 0))); q = B[20] + [0, .22, .06]; p, t, u = rbox(q, (.10, .10, .025), .024, 3); parts.append(dict(P=p, T=t, uv=u, W=W1(p), im=flatim((.80, .68, .32), 0))); meta['cut'] = [E + .35, .05]
    save(k, name, F, parts, 512, **meta)
def ln_(x, w): return np.exp(-(np.asarray(x, 'f8') / w) ** 2)
# ---------------------------------------------------------------- on the wrist
@acc('leather', 'digital', 'steel', 'bracelet')
def watch(k, name):
    F = Fig(k); a, b = F.J['lowerarm02.L____head'], F.J['wrist.L____head']; v = un(b - a); c = b - v * .20; kn = un(np.array(F.J['finger2-1.L____head']) - np.array(F.J['finger5-1.L____head'])); palm = un(np.cross(v, kn)); hd = un(F.J['finger3-1.L____head'] - b); X = un(kn - v * (kn @ v)); Y = np.cross(v, X); T_ = tree(F.p, body(F.p, [], list(range(10)))['faces']); n = 24; w = dict(leather=.095, digital=.11, steel=.10, bracelet=.05)[name]; R_ = []
    for j in range(n): t = 2 * np.pi * j / n; d = X * np.cos(t) + Y * np.sin(t); r = T_.ray_cast(Vector(c + d * 1.5), Vector(-d)); R_.append(1.5 - r[3] if r[0] is not None and r[3] < 1.5 else .28)
    R_ = np.minimum(R_, np.median(R_) * 1.25); [R_.__setitem__(slice(None), (np.roll(R_, 1) + 2 * R_ + np.roll(R_, -1)) / 4) for _ in range(3)]; rows = []
    for o, h in ((-1, .008), (-1, .035), (0, .043), (1, .035), (1, .008)): rows.append([c + v * w * o + (X * np.cos(2 * np.pi * j / n) + Y * np.sin(2 * np.pi * j / n)) * (R_[j] + h) for j in range(n)])
    P = np.array(rows); im = flatim((.62,) * 3, 1, 128, 32); x = np.mgrid[0:32, 0:128][1]
    if name == 'steel': im[..., :3] = (.70, .70, .73); im[..., 3] = 0; im[..., :3] *= (.55 + .45 * (np.sin(x * 6.2832 / 6) > -.7))[..., None]
    p, t, u = grid(P, True); W2 = F_near(F, p); parts = [dict(zip(('P', 'T', 'uv'), orient(p, t, u, c)), W=W2, im=im)]
    if name != 'bracelet':       # the case lies on the back of the hand's side
        out = -Y if (T_ and (-Y) @ outward(F) > 0) else Y; j = int(np.argmax([((X * np.cos(2 * np.pi * j / n) + Y * np.sin(2 * np.pi * j / n)) @ outward(F)) for j in range(n)])); d = X * np.cos(2 * np.pi * j / n) + Y * np.sin(2 * np.pi * j / n); q = c + d * (R_[j] + .03); s_ = np.cross(d, v); m = 20; r = .165 if name != 'digital' else .15; ang = np.arange(m) / m * 2 * np.pi; ex = 1. if name != 'digital' else .45; cs, sn = np.sign(np.cos(ang)) * np.abs(np.cos(ang)) ** ex, np.sign(np.sin(ang)) * np.abs(np.sin(ang)) ** ex; ring = lambda rr, h: np.array([q + v * cs[i] * rr + s_ * sn[i] * rr + d * h for i in range(m)]); C = np.stack([ring(r, -.03), ring(r, .055), ring(r * .90, .075), ring(r * .86, .07)]); p, t, u = grid(C, True); met = flatim((.72, .70, .66) if name == 'leather' else (.13, .13, .14) if name == 'digital' else (.75, .75, .78), 0); parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, u, q - d)), W=np.repeat(F_near(F, [q]), len(p), 0), im=met)); p = np.concatenate([ring(r * .87, .069), [q + d * .072]]); t = np.array([(i, (i + 1) % m, m) for i in range(m)]); uu = np.concatenate([np.stack([.5 + cs / 2.05, .5 - sn / 2.05], 1), [[.5, .5]]]); A = 96; yy, xx = (np.mgrid[0:A, 0:A] + .5) / A - .5; f = flatim((.93, .92, .88) if name == 'leather' else (.10, .16, .26), 0, A, A); rr = np.hypot(xx, yy); an = np.degrees(np.arctan2(xx, -yy)) % 360
        if name == 'digital': f[..., :3] = (.55, .62, .54); L = Image.new('L', (A, A)); dr = ImageDraw.Draw(L); dr.text((A / 2, A * .5), '10:42', 255, ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 27), anchor='mm'); f[..., :3] *= 1 - .85 * np.asarray(L)[..., None] / 255; f[(np.abs(xx) > .40) | (np.abs(yy) > .30), :3] = (.08, .08, .09)
        else:
            tick = (np.abs((an + 15) % 30 - 15) < 2.2) & (rr > .36) & (rr < .45); hands = ((np.abs((an - 305 + 180) % 360 - 180) * rr < .9) & (rr < .24)) | ((np.abs((an - 60 + 180) % 360 - 180) * rr < .7) & (rr < .36)); f[tick | hands, :3] = (.10, .10, .12) if name == 'leather' else (.9, .9, .92)
        parts.append(dict(zip(('P', 'T', 'uv'), orient(p, t, uu[t], q - d)), W=np.repeat(F_near(F, [q]), len(p), 0), im=f))
    save(k, name, F, parts, 256)
def outward(F): a, b = F.J['wrist.L____head'], F.J['finger3-1.L____head']; kn = un(np.array(F.J['finger2-1.L____head']) - np.array(F.J['finger5-1.L____head'])); n = un(np.cross(kn, b - a)); f = np.array(F.J['finger3-3.L____head']) - np.array(F.J['finger3-1.L____head']); return n if n @ (f - un(b - a) * (f @ un(b - a))) < 0 else -n
def F_near(F, p):
    idx = np.unique(np.concatenate(body(F.p, [], list(range(10)))['faces'])); return W[idx[cKDTree(F.p[idx]).query(np.asarray(p))[1]]]
from PIL import ImageDraw, ImageFont
# ---------------------------------------------------------------- bags
def clothing(F, m=.20): F.m = Frame(F); F.bf = body(F.p, [], list(range(10)))['faces']; q = fat(F, m, .12); return tree(q, F.bf)
def strapline(T_, pts, n=22, off=.03, closed=False):      # a belt pulled tight over the body through these points
    pts = np.array(pts, 'f8'); t = np.linspace(0, 1, n); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); C = np.stack([np.interp(t * c[-1], c, pts[:, i]) for i in range(3)], 1); N = np.zeros_like(C)
    for r in range(30):
        q, nn = near(T_, C); d = ((C - q) * nn).sum(1); m = d < off; C = np.where(m[:, None], q + nn * off, C); N = nn; D = C.copy(); D[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        if r < 29: C = D
    return C, N
def belt(C, N, w, th=.02):
    D = un(np.gradient(C, axis=0)); X = un(np.cross(N, D)); P = np.stack([C - X * w, C - X * w * .96 + N * th, C + X * w * .96 + N * th, C + X * w], 1); p, t, u = grid(P); return orient2(p, t, u, np.repeat(N, 4, 0))
def orient2(p, t, u, n): f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); m = (f * n[t].mean(1)).sum(1) < 0; t = t.copy(); u = u.copy(); t[m] = t[m][:, ::-1]; u[m] = u[m][:, ::-1]; return p, t, u
def web(w=16, h=128): a = flatim((.55,) * 3, 1, w, h); y, x = np.mgrid[0:h, 0:w]; a[..., :3] *= (.88 + .12 * np.sin(y * 1.6))[..., None] * (1 - .25 * ((x < 2) | (x > w - 3)))[..., None]; return a
def leather(w, h, seed=1, seams=()):
    r = np.random.default_rng(seed); n = blur(r.normal(size=(h, w)), 1.1); n /= n.std(); a = flatim((.62,) * 3, 1, w, h); y, x = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); g = 1 + .03 * n
    for q in range(3):
        for e in range(2): X = x * 3 - q; Y = y * 2 - e; b = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); i = b > -.001; g = np.where(i, g * (1 - .22 * ln_(b - .07, .012) - .15 * ln_(b, .05)), g)
    a[..., :3] *= g[..., None]; return a, n * .10
@acc('backpack', 'sling', 'handbag', 'tote', 'folder', 'case')
def bag(k, name):
    F = Fig(k); T_ = clothing(F); J = F.J; sh = J['upperarm01.L____head']; nk = J['neck01____head']; parts = []; hip = J['upperleg01.L____head'][1]
    trunk = lambda p: wt(F, p)
    if name == 'backpack':
        c = np.array([0, sh[1] - 1.45, 0]); r = T_.ray_cast(Vector((0, c[1], -5)), Vector((0, 0, 1))); zb = r[0][2]; c[2] = zb - .62; sq = lambda P: c + (P - c) * np.stack([1 - .14 * ss(.3, 1.6, P[:, 1] - c[1]), np.ones(len(P)), 1 - .25 * ss(0, 1.6, P[:, 1] - c[1])], 1); p, t, u = rbox(c, (1.10, 1.55, .56), .32, 6, sq); a, H_ = leather(384, 256); parts.append(dict(P=p, T=t, uv=u, W=bone(len(p), 'spine02'), im=a, H=H_)); p, t, u = rbox(c + [0, -.62, -.60], (.82, .68, .22), .16, 4); a, H_ = leather(192, 128, 2); parts.append(dict(P=p, T=t, uv=u, W=bone(len(p), 'spine02'), im=a, H=H_)); p, t, u = tube([c + [-.2, 1.5, .1], c + [-.17, 1.74, .1], c + [.17, 1.74, .1], c + [.2, 1.5, .1]], .035, 5); parts.append(dict(P=p, T=t, uv=u, W=bone(len(p), 'spine02'), im=web()))
        for sg in (1, -1): C, N = strapline(T_, [[sg * .55, sh[1] + .10, zb - .10], [sg * .72, sh[1] + .75, .1], [sg * .88, sh[1] - .1, .95], [sg * 1.05, sh[1] - 1.2, 1.2], [sg * 1.5, sh[1] - 2.1, .5], [sg * .95, c[1] - 1.2, zb - .12]], 24, .035); p, t, u = belt(C, N, .15, .05); parts.append(dict(P=p, T=t, uv=u[..., ::-1], W=trunk(p), im=web(24, 128)))
    if name == 'sling':
        c0 = [-.62, sh[1] + .25, nk[2]]; lo = [1.35, hip + 1.15, .9]; C1, N1 = strapline(T_, [[-.66, sh[1] + .75, .15], [-.40, sh[1] - .4, 1.0], [.3, sh[1] - 1.8, 1.3], lo], 20, .03); C2, N2 = strapline(T_, [[-.66, sh[1] + .75, .15], [-.45, sh[1] - .5, -1.0], [.4, sh[1] - 1.9, -1.0], [1.45, hip + 1.2, -.3], lo], 24, .03)
        for C, N in ((C1, N1), (C2, N2)): p, t, u = belt(C, N, .085, .025); parts.append(dict(P=p, T=t, uv=u[..., ::-1], W=trunk(p), im=web(16, 128)))
        q = C1[-1]; n = N1[-1]; n = un(n * [1, 0, 1]); R0 = np.stack([np.cross([0, 1, 0], n), [0, 1, 0], n], 1); p, t, u = rbox([0, 0, 0], (.68, .46, .17), .13, 4); p = p @ R0.T + q + n * .17 - [0, .30, 0]; a, H_ = leather(240, 160); parts.append(dict(P=p, T=t, uv=u, W=np.repeat(trunk(q[None]), len(p), 0), im=a, H=H_)); p, t, u = rbox([0, 0, 0], (.42, .02, .03), .015, 1); p = p @ R0.T + q + n * .345 - [0, .12, 0]; parts.append(dict(P=p, T=t, uv=u, W=np.repeat(trunk(q[None]), len(p), 0), im=flatim((.75, .72, .62), 0)))
    if name in ('handbag', 'tote', 'folder', 'case'):         # held in the right hand
        g = np.mean([J[f'finger{i}-2.R____head'] for i in (2, 3, 4, 5)], 0) * .55 + np.mean([J[f'finger{i}-1.R____head'] for i in (2, 3, 4, 5)], 0) * .45; h = J['wrist.R____head']; HW = lambda p: bone(len(p), 'wrist.R')
        inn = np.mean([J[f'finger{i}-3.R____head'] for i in (2, 3, 4)], 0); g = (g + inn) / 2
        if name == 'folder':       # clasped against the hip, under the hand
            c = inn + [.10, -.15, .25]; p, t, u = rbox([0, 0, 0], (.05, 1.55, 1.12), .045, 2); a = flatim((.62,) * 3, 1, 240, 200); R0 = rot([0, 0, 1], -6) @ rot([1, 0, 0], 12); parts.append(dict(P=p @ R0.T + c, T=t, uv=u, W=HW(p), im=a)); p, t, u = rbox([0, .04, .03], (.028, 1.52, 1.10), .02, 1); parts.append(dict(P=p @ R0.T + c + [0, .05, .03], T=t, uv=u, W=HW(p), im=flatim((.94, .93, .90), 0)))
        else:
            w, hh, d, L_, r = dict(handbag=(.92, .62, .30, .42, .14), tote=(1.05, 1.0, .28, .75, .05), case=(1.35, .98, .28, .16, .10))[name]; c = g - [0, L_ + hh, 0]; sq = lambda P: P * np.stack([1 - .16 * ss(-hh, hh, P[:, 1]) * (name == 'handbag'), np.ones(len(P)), 1 - .45 * ss(-hh, hh, P[:, 1]) * (name != 'case')], 1); p, t, u = rbox([0, 0, 0], (w, hh, d), r, 5, sq); p = p[:, [2, 1, 0]] * [1, 1, -1]; a, H_ = leather(300, 200, 3); parts.append(dict(P=p + c, T=t, uv=u, W=HW(p), im=a, H=H_))
            for z in ((-1, 1) if name != 'case' else (0,)):
                e = .42 * w if name != 'case' else .3; q = np.linspace(0, np.pi, 11); C = np.stack([z * (d * .5 * (1 - .6 * np.sin(q))), hh - .05 + (L_ + .05) * np.sin(q) ** .6, -np.cos(q) * e], 1) + c; p, t, u = tube(C, .035 if name != 'case' else .05, 5, up=[1, 0, 0]); parts.append(dict(P=p, T=t, uv=u, W=HW(p), im=flatim((.50,) * 3, 1)))
            if name != 'tote': p, t, u = rbox(c + [-(d * .62 if name == 'handbag' else d) - .01, hh * .55, 0], (.02, .09, .13), .018, 2); parts.append(dict(P=p, T=t, uv=u, W=HW(p), im=flatim((.80, .68, .38), 0)))
    save(k, name, F, parts, 512)
def wt(F, p):          # like the body underneath, without the arms
    idx = np.unique(np.concatenate(F.bf)); m = np.abs(F.p0[idx][:, 0]) < F.m.sh[0] - .1; idx = idx[m]; W_ = W[idx[cKDTree(F.p[idx]).query(np.asarray(p))[1]]].copy(); W_[:, [i for i, b in enumerate(BN) if 'arm' in b or 'leg' in b]] = 0; W_[:, BN.index('spine02')] += 1e-6; return W_ / W_.sum(1, keepdims=True)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        k, n = a.split(':'); g = ACC[n]; g(k, n)
