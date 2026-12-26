"""Everything a player can wear, small enough for the game: assets/cast/<body>_<name>.bin (points) + _c.webp (cloth) + _n.webp (folds in red and green, blue: where it can be dyed), cast.json (what there is).
usage: python pack.py [body_name ...]   (nothing: all that has been made; cast.json is always written anew)"""
from acc import *
from items import ITEMS
import cv2, base64, concurrent.futures as cf
KS, SOLE = 1.04, .20
SLOT = dict(top='sweat hoodie tee fit jersey roll shirt polo wrap'.split(), jacket='bomber coat denim puffer blazer vest'.split(), dress=['dress'], low='jogger baggy jeans skinny cargo trouser shorts skirt'.split(), shoes=list(SHOES), glasses='round square aviator sport cat thin'.split(), cap='cap beanie bucket band helmet peaked'.split(), wrist='leather digital steel bracelet'.split(), bag='backpack sling handbag tote folder case'.split())
KIND = {n: s for s, L in SLOT.items() for n in L}; FAB = dict(jogger=0, sweat=0, hoodie=0, tee=1, fit=1, jersey=1, polo=1, roll=2, wrap=1, dress=1, skirt=1, shirt=1, bomber=3, coat=2, denim=4, puffer=3, blazer=2, vest=3, baggy=4, jeans=4, skinny=4, cargo=1, trouser=2, shorts=0)
VAR = dict(hoodie=['ink', 'city'], tee=['ink', 'sun'], jersey=['ball'], shirt=['check', 'wood', 'sand'], cargo=['wood', 'sand'])
def bin_(path, P, N, U, Wh, T, S_=None, Pt=None):       # one point for every place, direction and picture spot
    n = len(T); i = T.ravel(); u = U.reshape(-1, 2) if U.ndim == 3 else U[i]; key = np.concatenate([np.round(P[i], 4), np.round(u, 5)], 1); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = i[f]; T2 = inv.reshape(-1, 3); T2 = T2[(T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])] if not isinstance(S_, str) else T2
    # order that the graphics chip likes, and only what is used
    use, inv2 = np.unique(T2, return_inverse=True); v, uu = v[use], u[f][use]; T2 = inv2.reshape(-1, 3); m = len(v); w = Wh[v]; o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww = ww / ww.sum(1, keepdims=True); q = np.round(ww * 255).astype(int); q[:, 0] += 255 - q.sum(1); uv = uu; q3 = lambda A, k: np.concatenate([np.round(A[v] * 16000), np.full((m, 1), k) if np.isscalar(k) else k[:, None]], 1).astype('<i2').tobytes()
    raw = q3(P, 32767 if S_ is None or isinstance(S_, str) else np.round(np.clip(S_[v], 0, 1) * 32767)) + (b'' if Pt is None else q3(Pt, 32767)) + np.concatenate([np.round(N[v] * 127), np.zeros((m, 1))], 1).astype('i1').tobytes() + uv.astype('<f2').tobytes() + o.astype('u1').tobytes() + q.astype('u1').tobytes()
    open(path, 'wb').write(raw + T2.astype('<u2').tobytes()); assert m < 65536; return [m, len(T2) * 3, 1 if Pt is not None else 0]
def frame_(F): return lambda p: (np.asarray(p, 'f8') - [0, F.y0 - SOLE, 0]) / 10 / KS
HWR = lambda W_: W_ @ RH if W_.shape[1] == len(BN) else W_
def webp(a, f, q=82): Image.fromarray(a).save(f, 'WEBP', quality=q, method=6)
MARKS = dict(low=((.335, .48, .42, .64), (.57, .49, .65, .65), (.88, .13, .95, .22), (.20, .87, .49, 1.), (.53, .87, .81, 1.)), canvas=((.86, .50, .98, .57), (.55, .05, .64, .22))); MARKS['runner'] = MARKS['low']
def unmark(a, n):          # letters and signs of the shoe's maker are painted over
    import cv2; h, w = a.shape[:2]; a = a.copy()
    for x0, y0, x1, y1 in MARKS.get(n, ()):
        b = (slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w))); r = a[b][..., :3]; g = r.astype('f4').mean(-1); m = (np.abs(g - cv2.medianBlur(g.astype('u1'), 2 * int(w * .035) + 1)) > 9).astype('u1'); m = cv2.dilate(m, np.ones((5, 5), 'u1')); a[b][..., :3] = cv2.inpaint(r.copy(), m, 5, cv2.INPAINT_TELEA)
    return a
def calm(n, z):          # beside the pieces of the pattern, and where a triangle is squeezed over a seam, the folds fade out
    P, T, U = z['P'].astype('f8'), z['T'], z['U'].astype('f8'); U = U if U.ndim == 3 else U[T]; q = P[T]; e, g = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; A = np.linalg.norm(np.cross(e, g), axis=1); l = np.maximum(np.linalg.norm(e, axis=1), 1e-9); u = (g * e).sum(1) / l; v = np.maximum(A / l, 1e-9); a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; M = np.stack([a / l[:, None], (b - a / l[:, None] * u[:, None]) / v[:, None]], 2); s = np.linalg.svd(M, compute_uv=False); m = np.median(s[A > .006]); w = n.shape[0]; on = np.zeros((w, w), 'u1')
    for t in U[(s[:, 1] > m * .45) & (s[:, 0] < m * 2.5)]: cv2.fillPoly(on, [np.round(np.stack([t[:, 0], 1 - t[:, 1]], 1) * w * 16).astype('i4')], 1, shift=4)
    f = n.astype('f4'); o = on[..., None].astype('f4'); B = lambda x: cv2.GaussianBlur(x, (0, 0), w / 110); d = B(on.astype('f4'))[..., None]; far = (B(f * o) + .05 * np.array([128, 128, 255], 'f4')) / (d + .05); return np.where(o > 0, f, far).clip(0, 255).astype('u1')
def textures(src, dst, A, name, q=80, z=None):
    c = unmark(np.asarray(Image.open(WK + src + '_c.png').convert('RGBA')), name); n = unmark(np.asarray(Image.open(WK + src + '_n.png').convert('RGB')), name); n = n if z is None else calm(n, z); n = np.dstack([n[..., :2], c[..., 3]]); f = lambda a: np.asarray(Image.fromarray(a).resize((A, A), Image.LANCZOS)) if a.shape[0] != A else a; webp(f(c[..., :3].copy()), f'{OUTD}/{dst}_c.webp', q); webp(f(n), f'{OUTD}/{dst}_n.webp', q)
ARM = [i for i, h in enumerate(HR) if h[0][:4] in ('uarm', 'farm', 'hand') or h[0][:2] in ('fa', 'fb', 'fc', 'ta', 'tb', 'ft')]; HAND = [i for i, h in enumerate(HR) if h[0][:4] == 'hand' or h[0][:2] in ('fb', 'fc', 'ta', 'tb') or h[0] in ('faL', 'faR')]
from scipy.spatial import cKDTree
def cover(F, P, T, W_, Tb, Wb, shoe=0, open_=False):          # which triangles of the skin nobody can see under this piece. An arm is only hidden by a sleeve, a hand by nothing
    arm = W_[:, ARM].sum(1)[T].mean(1) > .5; tr = [BVHTree.FromPolygons(P.tolist(), T[q].tolist()) if q.any() else None for q in (~arm, arm)]; n = normals(F.p, F.bf); u = np.unique(Tb); ok = np.zeros(len(F.p), bool); a = un(np.cross(n, [.3, 1, .2])); b = np.cross(n, a); ab, hb = Wb[:, ARM].sum(1), Wb[:, HAND].sum(1)
    for i in u:
        if hb[i] > .2: continue
        t = [q for q, w in zip(tr, (ab[i] < .8, ab[i] > .2)) if q is not None and w]; o = Vector(F.p[i] - n[i] * .05); L = [n[i]] + [n[i] + (a[i] * np.cos(x) + b[i] * np.sin(x)) * .9 for x in (.3, 1.87, 3.44, 5.01)]; hit = [any(q.ray_cast(o, Vector(un(d)), 1.6)[0] is not None for q in t) for d in L]; ok[i] = sum(hit) >= 4
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); _, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True); inv = inv.ravel(); e = np.sort(inv[e], 1); e, c = np.unique(e, axis=0, return_counts=True); rim = P[np.isin(inv, np.unique(e[c == 1]))]
    near = cKDTree(rim).query(F.p)[0] < .45 if len(rim) else np.zeros(len(F.p), bool)
    if shoe:
        for i in u: q = np.hypot(P[:, 0] - F.p[i, 0], P[:, 2] - F.p[i, 2]) < .45; ok[i] = (q.any() and F.p[i, 1] < P[q, 1].max() - .12) or (shoe > 1 and F.p[i, 1] < P[:, 1].max() - .45)
        near[:] = False
    if not shoe:      # a sleeve hides all of the arm from the shoulder down to near its end
        for sg, sd in ((1, 'L'), (-1, 'R')):
            J = F.J; a0, e0, w0 = [np.array(J[x % sd]) for x in ('upperarm01.%s____head', 'lowerarm01.%s____head', 'wrist.%s____head')]; la = np.linalg.norm(e0 - a0); lb = np.linalg.norm(w0 - e0)
            def par(Q): ta = (Q - a0) @ (e0 - a0) / la; tb = (Q - e0) @ (w0 - e0) / lb; return np.where(tb > 0, la + tb, ta)
            g_ = P[(W_[:, ARM].sum(1) > .6) & (P[:, 0] * sg > 0)]
            if len(g_) < 60: continue
            end = np.percentile(par(g_), 98)
            if end > 1.: t_ = par(F.p); ok |= (F.p[:, 0] * sg > 0) & (ab > .02) & (hb < .2) & (t_ < end - .5) & (F.p[:, 1] < a0[1] + .5)
    if not shoe and not open_: ok |= (ab < .3) & (F.p[:, 1] < F.J['upperarm01.L____head'][1] - (1.0 if F.k == 'm' else .7)) & (F.p[:, 1] > F.J['upperleg01.L____head'][1])          # the side under the arm is only there for sleeveless tops
    m = ok[Tb].all(1); bad = np.zeros(len(F.p), bool); bad[np.unique(Tb[~m])] = True; m = m & ~(bad & near)[Tb].any(1)
    if not shoe and not open_: c = F.p[Tb].mean(1); el = F.J['upperarm01.L____head']; ch = F.k == 'f'; m |= (Wb[:, ARM].sum(1)[Tb].mean(1) < .5) & (c[:, 1] > F.J['upperleg01.L____head'][1]) & ((c[:, 1] < el[1] - (.7 if ch else 1.0)) | (c[:, 1] < el[1] - (.25 if ch else 1.0)) & (np.abs(c[:, 0]) > el[0] * .5))
    return m
_B = {}
def bodyof(k):
    if k not in _B: F = Fig(k); F.bf = body(F.p, [], list(range(10)))['faces']; _B[k] = F
    return _B[k]
def tidy(F, n, P, T, W_):          # creased triangles on shoulders and sleeves are ironed; narrow straps lie on the shoulder
    _, inv = np.unique(np.round(P, 4), axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; Q = np.zeros((m, 3)); Q[inv] = P; X = inv[T]; e = np.concatenate([X[:, [0, 1]], X[:, [1, 2]], X[:, [2, 0]]]); arm = np.zeros(m); arm[inv] = W_[:, ARM].sum(1) + W_[:, [HN.index('clavL'), HN.index('clavR')]].sum(1); es, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); rim = np.zeros(m, bool); rim[np.unique(es[c == 1])] = True; tot = 0; nk = F.J['neck01____head']; free = np.maximum(ss(.85, 1.25, np.hypot(Q[:, 0], Q[:, 2] - nk[2])), ss(nk[1] - .35, nk[1] - .8, Q[:, 1]))      # a collar keeps its folds
    def ring(v, k):
        for _ in range(k): u = np.zeros_like(v); w = np.zeros(m); np.add.at(u, e[:, 0], v[e[:, 1]]); np.add.at(u, e[:, 1], v[e[:, 0]]); np.add.at(w, e[:, 0], 1); np.add.at(w, e[:, 1], 1); v = .5 * v + .5 * u / np.maximum(w, 1)[(...,) + (None,) * (v.ndim - 1)]
        return v
    for it in range(40):
        fn = un(np.cross(Q[X[:, 1]] - Q[X[:, 0]], Q[X[:, 2]] - Q[X[:, 0]])); v = np.zeros((m, 3)); [np.add.at(v, X[:, i], fn) for i in range(3)]; g = un(ring(v, 5)); bad = ((fn[:, None] * g[X]).sum(-1).min(1) < .45) & (arm[X].min(1) > .12) & (free[X].min(1) > .5); tot += it == 0 and bad.sum()
        if not bad.any(): break
        k = np.zeros(m); k[np.unique(X[bad])] = 1; k = np.minimum(ring(k, 2) * 2, 1) * ~rim * free; Q = Q + (ring(Q, 1) - Q) * k[:, None]
    if n in ('wrap', 'jersey'):
        T_ = BVHTree.FromPolygons(F.p.tolist(), [list(map(int, f)) for f in F.bf]); y = F.J['upperarm01.L____head'][1]
        for i in np.where(Q[:, 1] > y - .1)[0]:
            c_, nn, _, d = T_.find_nearest(Vector(Q[i])); k = float(ss(y - .1, y + .35, Q[i, 1])); d > .07 and Q.__setitem__(i, Q[i] * (1 - k) + (np.array(c_) + (Q[i] - np.array(c_)) / d * .07) * k)
    print(F.k, n, 'creased', tot, '->', bad.sum(), flush=True); return Q[inv]
def one(a):
    k, n = a.split('_', 1); F = bodyof(k); f = frame_(F)
    if n.startswith('h_'):
        z = np.load(WK + a + '.npz'); n_ = bin_(f'{OUTD}/{a}.bin', f(z['P']), z['N'], np.asarray(z['U']), HWR(z['W']), z['T'], z['S']); return a, dict(g=n_, s='beard' if n[2:] in ('beard', 'stubble', 'goatee', 'tache') else 'hair')
    z = np.load(WK + a + '.npz'); s = KIND[n]; P, T = z['P'].astype('f8'), z['T']; P = tidy(F, n, P, T, HWR(z['W'])) if s in ('top', 'jacket', 'dress') else P; N = smoothn(P, T); U = z['U'].copy(); U[..., 1] = 1 - U[..., 1]; thin_ = f(z['Pt']) if s == 'top' else None; big = s in ('top', 'jacket', 'low', 'dress'); A = {'glasses': 128, 'wrist': 256}.get(s, 1024 if big else 512); W_ = HWR(z['W']); g = bin_(f'{OUTD}/{a}.bin', f(P), N, U, W_, T, None, thin_); textures(a, a, A, n, z=z if big else None); o = dict(g=g, s=s); 
    for v in VAR.get(n, []): c = np.asarray(Image.open(WK + f'{a}_c_{v}.png').convert('RGBA')); c = np.asarray(Image.fromarray(c).resize((A, A), Image.LANCZOS)); webp(c[..., :3].copy(), f'{OUTD}/{a}_c_{v}.webp', 80); nn = np.asarray(Image.open(WK + a + '_n.png').convert('RGB')); nn = np.asarray(Image.fromarray(calm(nn, z) if big else nn).resize((A, A), Image.LANCZOS)); webp(np.dstack([nn[..., :2], c[..., 3]]), f'{OUTD}/{a}_n_{v}.webp', 80)
    if VAR.get(n): o['v'] = VAR[n]
    m = json.loads(str(z['meta'])); 
    if m.get('cut'): c = m['cut']; o['cut'] = [round(float(f([0, c[0], 0])[1]), 4), c[1]]
    if big: q = f(P)[W_[:, ARM].sum(1) < .3, 1]; o['y'] = [round(float(q.min()), 3), round(float(q.max()), 3)]; o['f'] = FAB[n]; o['px'] = round(float(z['px']))
    if big or s == 'shoes':
        b = np.load(WK + f"p_{'arjun' if k == 'm' else 'riya'}.npz")
        for q in ('head', 'limbs'): m = cover(F, P, T, W_, b[q + '_T'], HWR(b[q + '_W']), 0 if s != 'shoes' or n == 'flats' else 2 if n in ('ankle', 'knee', 'boots', 'retro', 'oxford') else 1, s in ('low', 'shoes') or n in ('wrap', 'jersey', 'vest')); o['h' + q[0]] = base64.b64encode(np.packbits(m, bitorder='little').tobytes()).decode()
    return a, o
def joints_(k):
    F = bodyof(k); f = frame_(F); J = F.J; r = lambda p: [round(float(x), 4) for x in f(p)]; o = {}
    for n, p, b, _ in HR: q = J[b + '____head']; q = (q + J['pelvis.R____head']) / 2 if n == 'hips' else q; o[n] = r(q)
    e = {}
    for s in 'LR': e['tip' + s] = r(J[f'finger3-3.{s}____tail']); e['tt' + s] = r(J[f'finger1-3.{s}____tail']); e['idx' + s] = r(J[f'finger2-1.{s}____head']); e['pin' + s] = r(J[f'finger5-1.{s}____head']); t = J[f'toe3-1.{s}____head']; e['toeEnd' + s] = r(t + [0, -.05, .45])
    e['crown'] = r([0, F.p[:, 1].max() if 0 else skull(k).top, .45]); return dict(J=o, E=e)
def person_(n):
    from heads import PEOPLE; c = PEOPLE[n]; k = c['k']; z = np.load(WK + f'p_{n}.npz'); f = frame_(bodyof(k)); g = {}; FN = normals(z['head_P'], bodyof(k).bf)
    for q in ('head', 'limbs'): U = z[q + '_U'].copy(); U[..., 1] = 1 - U[..., 1]; g[q] = bin_(f'{OUTD}/{n}_{q}.bin', f(z[q + '_P']), FN, U, HWR(z[q + '_W']), z[q + '_T'], 'keep')
    # eyes; lashes and brows on one picture
    P = z['eyes_P']; U = z['eyes_U'].copy(); U[..., 1] = 1 - U[..., 1]; lo, hi = U.reshape(-1, 2).min(0), U.reshape(-1, 2).max(0); im = Image.open(WK + f'p_{n}_e.png').convert('RGB'); w, h = im.size; im = im.crop((int(lo[0] * w), int(lo[1] * h), int(np.ceil(hi[0] * w)), int(np.ceil(hi[1] * h)))).resize((256, 256), Image.LANCZOS); im.save(f'{OUTD}/{n}_e.webp', 'WEBP', quality=88, method=6); g['eyes'] = bin_(f'{OUTD}/{n}_eyes.bin', f(P), smoothn(P.astype('f8'), z['eyes_T']), (U - lo) / (hi - lo), HWR(z['eyes_W']), z['eyes_T'], 'keep')
    A = Image.new('RGBA', (512, 256)); Ps = []; Ts = []; Us = []; Ws = []; o = 0
    for i, (q, s_, col) in enumerate((('lash', '_l', (.045, .04, .04)), ('brow', '_r', c['browc']))):
        U = z[q + '_U'].copy(); U[..., 1] = 1 - U[..., 1]; lo, hi = U.reshape(-1, 2).min(0), U.reshape(-1, 2).max(0); im = Image.open(WK + f'p_{n}{s_}.png').convert('RGBA'); w, h = im.size; a = np.asarray(im).astype('f4').copy(); l = a[..., :3].mean(-1, keepdims=True) / 255; a[..., :3] = np.array(col) * 255 * (.5 + .9 * l) * (.55 if q == 'brow' else 1); im = Image.fromarray(a.clip(0, 255).astype('u1'), 'RGBA').crop((int(lo[0] * w), int(lo[1] * h), int(np.ceil(hi[0] * w)), int(np.ceil(hi[1] * h)))).resize((252, 252), Image.LANCZOS); A.paste(im, (i * 256 + 2, 2)); u = (U - lo) / (hi - lo) * 252 / 256 + 2 / 256; u[..., 0] = (u[..., 0] + i) / 2; Ps.append(z[q + '_P']); Ts.append(z[q + '_T'] + o); Us.append(u); Ws.append(HWR(z[q + '_W'])); o += len(Ps[-1])
    a = np.asarray(A).copy(); m = a[..., 3] > 8; ii = distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[ii[0], ii[1], :3]; Image.fromarray(a, 'RGBA').save(f'{OUTD}/{n}_l.webp', 'WEBP', quality=85, method=6, exact=True); P, T, U, W_ = map(np.concatenate, (Ps, Ts, Us, Ws)); g['lash'] = bin_(f'{OUTD}/{n}_lash.bin', f(P), smoothn(P.astype('f8'), T) * .3 + [0, 0, .95], U, W_, T, 'keep')
    webp(np.asarray(Image.open(WK + f'p_{n}.png').convert('RGB')), f'{OUTD}/{n}_h.webp', 86); webp(np.asarray(Image.open(WK + f'p_{n}_n.png').convert('RGB')), f'{OUTD}/{n}_n.webp', 78); webp(np.asarray(Image.open(WK + f'p_{n}_b.png').convert('RGB')), f'{OUTD}/{n}_b.webp', 82); return n, dict(k=k, g=g)
def made(): return sorted(f[:-4] for f in os.listdir(WK) if f.endswith('.npz') and not f.endswith('_hi.npz') and f[0] in 'mf' and f[1] == '_' and (f[2:4] == 'h_' and f[4:-4] in HAIR or f[2:-4] in KIND))
def job(a): return person_(a[1:]) if a[0] == '@' else one(a)
if __name__ == '__main__':      # only what is newer than its packed form; -f: all of it. Saves what is done every few seconds
    from heads import PEOPLE; import time; A = [a for a in sys.argv[1:] if a != '-f']; f = f'{OUTD}/cast.json'; D = json.load(open(f)) if os.path.exists(f) else dict(items={}, people={}); L = A or made() + ['@' + n for n in PEOPLE if os.path.exists(WK + f'p_{n}.npz')]; new = lambda a: '-f' in sys.argv or (a[1:] not in D['people'] or os.path.getmtime(WK + f'p_{a[1:]}.npz') > os.path.getmtime(f'{OUTD}/{a[1:]}_head.bin') if a[0] == '@' else a not in D['items'] or os.path.getmtime(WK + a + '.npz') > os.path.getmtime(f'{OUTD}/{a}.bin')); L = [a for a in L if new(a)]
    D['rig'] = [[r[0], r[1]] for r in HR]; D['bodies'] = {k: joints_(k) for k in 'mf'}; save = lambda: json.dump(D, open(f, 'w'), separators=(',', ':'), sort_keys=True); t = time.time(); left = len(L); h = Image.open(WK + 'hair.png'); h.save(f'{OUTD}/hair.webp', 'WEBP', quality=82, method=6, exact=True)
    with cf.ProcessPoolExecutor(3) as ex:
        for r in cf.as_completed([ex.submit(job, a) for a in L]):
            a, o = r.result(); (D['people'] if a in PEOPLE else D['items'])[a] = o; left -= 1
            if time.time() - t > 4: save(); t = time.time()
    save(); print(len(L), 'packed;', len(D['items']), 'things', len(D['people']), 'people', sum(os.path.getsize(f'{OUTD}/{x}') for x in os.listdir(OUTD)) // 1024, 'KB')
