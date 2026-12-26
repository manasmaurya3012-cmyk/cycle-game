"""The people of the city, from the same heads, hair and clothes as the player's, made light: $SCRATCH/folk/<n>.npz + .png, packed in three levels by ../crowdpack.py.
usage: SCRATCH=dir python folks.py [numbers]"""
import heads
from pack import *
from wardrobe import rf
import wardrobe, json, time, re, scipy.ndimage as ndi
from folk import settle, firm, shade, restpose, simplify, RIG
from folkcfg import FOLK
A = 1024
def table():          # the colours of src/wardrobe.js
    s = open(os.path.join(H, '../../src/wardrobe.js')).read(); C = {a: tuple(float('0' + x if x[0] == '.' else x) for x in re.split(r',\s*', b)) for a, b in re.findall(r'(\w+): \[([\d., ]+)\]', s[s.index('export const COL'):s.index('export const TINT')])}; h = re.search(r'HAIRS = \[(.*?)\], HAIRN', s).group(1); return C, [tuple(map(float, x.split(','))) for x in re.findall(r'\[([^\]]+)\]', h)]
COL, HAIRS = table()
TO19 = np.zeros((len(HR), len(RIG))); R19 = [r[0] for r in RIG]
for i, r in enumerate(HR):
    n = r[0]; s = n[-1]; t = n if n in R19 else 'chest' if n.startswith('clav') else 'farm' + s if n.startswith('ftw') else 'hand' + s; TO19[i, R19.index(t)] = 1
lin = lambda c: np.where(np.asarray(c, 'f8') <= .04045, np.asarray(c, 'f8') / 12.92, ((np.asarray(c, 'f8') + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(np.asarray(c) <= .0031308, np.asarray(c) * 12.92, 1.055 * np.maximum(np.asarray(c), 1e-9) ** (1 / 2.4) - .055)
def figure_(c):       # own face, age and build
    B = dict(BODY[c['k']], race=c['race'], old=c.get('old', 0)); q = shape2(B); 
    for n, w in rf(c['seed']).items():
        if n == 'eyebrows/eyebrows-angle': w = 0.
        if n == 'mouth/mouth-angles': w *= .5
        a, b = n.split('/')
        for pre in ('', 'l-', 'r-'):
            for up, dn in (('incr', 'decr'), ('up', 'down'), ('out', 'in'), ('forward', 'backward'), ('convex', 'concave')):
                if f'{a}/{pre}{b}-{up}' in folk.TM['targets']: target(f'{a}/{pre}{b}-{up if w > 0 else dn}', abs(w) * (.6 if c['k'] == 'f' else .8), q)
        if n in folk.TM['targets']: target(n, w, q)
    if c['k'] == 'f' and c.get('old', 0) < .6:
        for n, w in {'chin/chin-width-decr': .3, 'nose/nose-width2-decr': .25, 'mouth/mouth-lowerlip-volume-incr': .2, 'mouth/mouth-upperlip-volume-incr': .15, 'eyes/l-eye-scale-incr': .2, 'eyes/r-eye-scale-incr': .2}.items(): target(n, w, q)
    from hair import skull; F = Fig(c['k']); J = joints(q); a, b = J['neck01____head'], F.J0['neck01____head']; q = q - a + b; y = F.p0[:, 1]; s_ = skull(c['k']); a_ = np.abs(s_.az(F.p0)); l = s_.line(a_, {}); k = ss(b[1] - .10, b[1] + .75, y) * ss(l + .04, l - .42, y) * ss(100, 62, a_) * (np.abs(F.p0[:, 0]) < 1.6); return Fig(c['k'], p=F.p0 * (1 - k[:, None]) + q * k[:, None])
def build(c, F):      # how this body differs from the common one: a push for every point of the skin
    B = BODY[c['k']]; o = {n: c[n] for n in ('weight', 'muscle', 'height', 'old') if n in c}
    if not o: return None, F.J0, F.M
    p2 = shape2(dict(B, **o)); G = Fig(c['k'], p=p2); base = Fig(c['k']); D = G.p - base.p; hd = W[:, [BN.index(b) for b in BN if b.startswith(('neck03', 'head', 'jaw', 'eye', 'oris', 'levator', 'special', 'tongue', 'temporal', 'orbicul', 'risorius', 'oculi'))]].sum(1) > .5; near = base.p[:, 1] > base.J['neck02____head'][1] + .15; near |= hd; d0 = G.J['neck02____head'] - base.J['neck02____head']; k = ss(base.J['neck01____head'][1] - .2, base.J['neck02____head'][1] + .3, base.p[:, 1])[:, None] * (np.abs(base.p[:, 0]) < 1.6)[:, None]; D = D * (1 - k) + d0 * k
    if c['k'] == 'f': pass
    return (cKDTree(base.p[np.unique(np.concatenate(base_faces(c['k'])))]), D[np.unique(np.concatenate(base_faces(c['k'])))]), G.J0, G.M
_bf = {}
def base_faces(k):
    if k not in _bf: _bf[k] = body(Fig(k).p, [], list(range(10)))['faces']
    return _bf[k]
def push(P, D):
    if D is None: return P
    d, i = D[0].query(P, k=14); w = 1 / np.maximum(d, .05) ** 2; return P + (D[1][i] * w[..., None]).sum(1) / w.sum(1)[:, None]
def hull(P, T, Pt, Tt, far=1.5, need=4):       # triangles that lie under another surface
    n = normals(P.astype('f8'), list(T)); bv = BVHTree.FromPolygons(Pt.tolist(), Tt.tolist()); u = np.unique(T); hid = np.zeros(len(P), bool)
    for i in u:
        v = n[i]; t = np.cross(v, [.3, 1, .2]); t /= max(np.linalg.norm(t), 1e-9); b = np.cross(v, t); o = Vector(P[i] - v * .06); hid[i] = sum(bv.ray_cast(o, Vector(x), far)[0] is not None for x in (v, v * .75 + t * .66, v * .75 - t * .66, v * .75 + b * .66, v * .75 - b * .66)) >= need
    return hid
def drop(T, U, hid, ring=1):
    m = hid[T].all(1)
    for _ in range(ring): bad = np.zeros(len(hid), bool); bad[np.unique(T[~m])] = True; m &= ~bad[T].all(1)
    return T[~m], U[~m]
def words_(im, P, T, U, txt, y, h, back, ink):       # letters on the cloth
    from items import words
    m, sc = words(txt, 'black'); hh, ww = m.shape; R = im.shape[0]; on, Q = raster(np.stack([U[..., 0], 1 - U[..., 1]], -1) * R - .5, P[T], R); s = h / hh; x = Q[..., 0] * (-1 if back else 1); a = ndi.map_coordinates(m, [(y - Q[..., 1]) / s + hh / 2, x / s + ww / 2], order=1, cval=0) * on * ((Q[..., 2] < 0) if back else (Q[..., 2] > .3)); return im * (1 - a[..., None]) + np.array(ink) * a[..., None]
def hivis(im, P, T, U, col, J):          # signal vest: silver bands, a zip
    R = im.shape[0]; on, Q = raster(np.stack([U[..., 0], 1 - U[..., 1]], -1) * R - .5, P[T], R); g = im.mean(-1, keepdims=True) / .62; o = np.array(col) * g; x, y = np.abs(Q[..., 0]), Q[..., 1]; hy = J['hips'][1]; b = np.maximum.reduce([(np.abs(y - hy - t) < .26) * 1. for t in (.75, 1.75)] + [((np.abs(x - .95) < .24) & (y > hy + 1.75)) * 1.]); e = np.maximum.reduce([(np.abs(y - hy - t) < .38) * 1. for t in (.75, 1.75)] + [((np.abs(x - .95) < .36) & (y > hy + 1.75)) * 1.]); o = o * (1 - e[..., None]) + np.array([.80, .84, .16]) * g * e[..., None]; o = o * (1 - b[..., None]) + np.array([.78, .79, .80]) * np.clip(g, .6, 1.1) * b[..., None]; z = (np.abs(Q[..., 0]) < .035) & (Q[..., 2] > .3); o[z] *= .45; return o
def ribbons(c, name, kind):       # a haircut: the cap on the skull, and its strands (two points a row)
    z = np.load(WK + f"{c['k']}_h_{name}.npz"); T, U, P, S_ = z['T'], z['U'], z['P'], z['S']
    if kind == 'beard' and len(T) % 5 == 0: T = T[len(T) // 5 * 2:len(T) // 5 * 3]          # one of its five shells is enough from a distance
    cap = (U[:, 1] > .845)[T].all(1); R_ = T[~cap]; out = []; s = 0
    if kind == 'hair' and len(R_):
        i = np.unique(R_); cut = np.where((np.diff(U[i, 1]) < -.02) | (np.diff(i) > 1))[0] + 1; out = [q for q in np.split(i, cut) if len(q) >= 4 and len(q) % 2 == 0]
    return dict(z=z, W=HWR(z['W']) @ TO19, cap=T[cap] if out else T, rib=out, name=kind)
def hairpart(h, tris, rows, limit=None, share=.34):
    z = h['z']; P, U, S_ = z['P'].copy(), z['U'].copy(), z['S']; ok = np.ones(len(P), bool) if limit is None else ~limit; U[h['cap']] = U[h['cap']]; capn = int(tris * (share if h['rib'] else 1)); T = h['cap']; T = T[ok[T].all(1)]; W_ = h['W']
    base = dict(name=h['name'], region='hair' if h['name'] == 'hair' else 'fix', rank=80 if h['name'] == 'hair' else -1)
    wrap = lambda u: (lambda v: np.stack([np.minimum(v[..., 0] - np.where(v[..., 0].max(1) > 1.24, v[..., 0].min(1), 0)[:, None], 1.24) / 1.25, v[..., 1]], -1))(np.stack([u[..., 0] - np.floor(u[..., 0].min(1))[:, None], u[..., 1]], -1))
    A_ = simp(dict(base, P=P, T=T, U=wrap(U[T]), W=W_, S=S_), capn); rib = [q[np.repeat(ok[q].reshape(-1, 2).all(1), 2)] for q in h['rib']]; rib = [q for q in rib if len(q) >= 4]
    if not rib or tris - len(A_['T']) < 40: return dict(A_, img=None, share='hair')
    rng = np.random.default_rng(4); left = tris - len(A_['T']); m = [min(rows, len(q) // 2) for q in rib]; o = rng.permutation(len(rib)); n = 0; pick = []
    for i in o:
        if n + 2 * (m[i] - 1) > left: break
        pick.append(i); n += 2 * (m[i] - 1)
    wide = min(2.6, (len(rib) / max(1, len(pick))) ** .62); PP, TT, UU, WW, SS = [A_['P']], [A_['T']], [A_['U']], [A_['W']], [A_['S']]; at = len(A_['P'])
    for i in pick:
        q = rib[i]; r = len(q) // 2; e = np.round(np.linspace(0, r - 1, m[i])).astype(int); v = np.stack([q[2 * e], q[2 * e + 1]], 1); mid = P[v].mean(1, keepdims=True); p = mid + (P[v] - mid) * (1 + (wide - 1) * (1 - .75 * np.linspace(0, 1, m[i]) ** 1.5))[:, None, None]; t = np.array([[2 * j + a for a in x] for j in range(m[i] - 1) for x in ((0, 1, 3), (0, 3, 2))]); PP.append(p.reshape(-1, 3)); TT.append(t + at); u = U[v].reshape(-1, 2); UU.append(wrap(u[t])); WW.append(W_[v].reshape(-1, 19)); SS.append(S_[v].ravel()); at += len(v) * 2
    return dict(base, P=np.concatenate(PP), T=np.concatenate(TT), U=np.concatenate(UU), W=np.concatenate(WW), S=np.concatenate(SS), img=None, share='hair')
def lasts(d, im, at, nz, na):       # a pair of shoes seen from afar: one smooth skin round each, with the look of the real one laid on it
    P, T_, U_ = d['P'].astype('f8'), d['T'], d['U']; used = np.unique(T_); out = []; R_ = d['img'].shape[0]; w, h = 146, 112; g = np.zeros((h, 2 * w, 4), 'f4'); n0 = 0
    for f_, s in enumerate((1, -1)):
        me_ = P[T_][:, :, 0].mean(1) * s > 0; T, U = T_[me_], U_[me_]; bv = BVHTree.FromPolygons(P.tolist(), T.tolist()); q = P[used][np.sign(P[used][:, 0]) == s]; hi = np.array([(lambda e: e.max() if len(e) else np.nan)(q[np.abs(q[:, 2] - z) < (q[:, 2].max() - q[:, 2].min()) * .05][:, 1]) for z in np.linspace(q[:, 2].min(), q[:, 2].max(), 40)]); z0, z1 = q[:, 2].min(), q[:, 2].max(); L = z1 - z0; zz = np.linspace(z0, z1, 40); mid = np.array([[(lambda e: ((e[:, 0].min() + e[:, 0].max()) / 2, e[:, 1].min() + .38) if len(e) else (np.nan, np.nan))(q[np.abs(q[:, 2] - z) < L * .05])][0] for z in zz]); ok = ~np.isnan(mid[:, 0]); cx = lambda z: np.array([np.interp(z, zz[ok], mid[ok, 0]), np.interp(z, zz[ok], mid[ok, 1]), z])
        def look(t, a):      # t along the shoe, a round it, from the sole
            z = z0 + L * (.012 + .976 * t); c = cx(z); D = np.array([np.sin(a) * s, -np.cos(a), 0.]); b = bv.ray_cast(Vector(c + D * 6), Vector(-D), 6.2); return c, b
        ts = (1 - np.cos(np.linspace(0, np.pi, nz))) / 2; pts = []; wt = []; uv = []
        for t in ts:
            for j in range(na + 1):
                c, b = look(t, j / na * 2 * np.pi); p = np.array(b[0]) if b[0] is not None else c.copy(); a_ = abs(j / na * 2 * np.pi - np.pi); p[1] = max(p[1], np.interp(c[2], zz[ok], hi[ok]) * .97 + p[1] * .03) if a_ < .95 else p[1]; pts.append(p); uv.append((t, j / na)); i = T[b[2]] if b[0] is not None else T[bv.find_nearest(Vector(p))[2]]; wt.append(d['W'][i].mean(0))
        for t in (0, 1): c = cx(z0 + L * t); pts.append(c); uv.append((t, .5)); wt.append(d['W'][T[bv.find_nearest(Vector(c))[2]]].mean(0))
        m = na + 1; F = []
        for i in range(nz - 1):
            for j in range(na): a, b_ = i * m + j, (i + 1) * m + j; F += [(a, b_, b_ + 1), (a, b_ + 1, a + 1)]
        for j in range(na): F += [(nz * m, j, j + 1), (nz * m + 1, (nz - 1) * m + j + 1, (nz - 1) * m + j)]
        F = np.array(F)[:, ::-1 if s > 0 else 1]
        for y in range(h):
            for x in range(w):
                c, b = look((x + .5) / w, (y + .5) / h * 2 * np.pi)
                if b[0] is None: continue
                t = T[b[2]]; A_ = P[t]; v0, v1, v2 = A_[1] - A_[0], A_[2] - A_[0], np.array(b[0]) - A_[0]; d0, d1, d2, d3, d4 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; D = max(d0 * d2 - d1 * d1, 1e-12); e = np.clip((d2 * d3 - d1 * d4) / D, 0, 1); k = np.clip((d0 * d4 - d1 * d3) / D, 0, 1); u = U[b[2]][0] * (1 - e - k) + U[b[2]][1] * e + U[b[2]][2] * k; g[y, f_ * w + x] = d['img'][int(np.clip(u[1] % 1, 0, .999) * R_), int(np.clip(u[0] % 1, 0, .999) * R_)]
        uv = np.array(uv); X = np.stack([at[0] + f_ * w + 1 + uv[:, 0] * (w - 2), at[1] + 1 + uv[:, 1] * (h - 2)], 1) / A; out.append((np.array(pts), F + n0, X[F], np.array(wt))); n0 += len(pts)
    if im is not None:
        off = g[..., 3] < .5; j = ndi.distance_transform_edt(off, return_distances=False, return_indices=True); im[at[1]:at[1] + h, at[0]:at[0] + 2 * w] = g[j[0], j[1]]
    return dict(d, P=np.concatenate([o[0] for o in out]), T=np.concatenate([o[1] for o in out]), U=np.concatenate([o[2] for o in out]), W=np.concatenate([o[3] for o in out]), S=np.ones(n0))
def simp(d, n, guard=None):
    T, U = d['T'], d['U']; w = np.concatenate([d['W'], d.get('S', np.ones(len(d['P'])))[:, None]], 1)
    if len(T) <= n: return dict(d, P=d['P'].astype('f4'), S=w[:, 19])
    # points at the seams of the picture are one point for the collapse
    key = np.round(d['P'], 4); u, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); T2 = inv[T]; ok = (T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2]); T2, U2 = T2[ok], U[ok]; s = np.sort(T2, 1); _, one = np.unique(s, axis=0, return_index=True); one = np.sort(one) if d['name'] not in ('hair', 'beard') else np.arange(len(T2)); T2, U2 = T2[one], U2[one]
    r = simplify(dict(p=d['P'][f].astype('f8'), w=w[f] + 1e-7, faces=list(T2), fuv=[np.arange(3) + 3 * i for i in range(len(T2))], uv=U2.reshape(-1, 2).astype('f8'), region='x', edge=d.get('edge', .55)), n, guard); q = r['W']; s = q[:, :19].sum(1, keepdims=True); return dict(d, P=r['P'], T=r['T'], U=r['U'], W=q[:, :19] / np.maximum(s, 1e-9), S=np.clip(q[:, 19] / np.maximum(s[:, 0], 1e-9), 0, 1))
_farm = W[:, [i for i, n in enumerate(BN) if n.startswith(('lowerarm', 'wrist', 'finger', 'metac'))]].sum(1)
def seen(P, T, reach=1.6):       # the inside of the mouth, the nose and behind the eyelids is never looked at
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m = (a + b + c) / 3; bv = BVHTree.FromPolygons(P.tolist(), T.tolist()); r = np.random.default_rng(2); D = r.normal(size=(26, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); o = np.zeros(len(T), bool)
    for i in np.where(m[:, 2] > .3)[0]:
        for d in D:
            d = d if d @ n[i] > 0 else -d
            if d @ n[i] > .15 and d[2] > -.2 and bv.ray_cast(Vector(m[i] + n[i] * .004), Vector(d), reach)[0] is None: o[i] = True; break
    o[m[:, 2] <= .3] = True; return o
def pic(n, sz): return cv2.resize(np.asarray(Image.open(WK + n).convert('RGBA')).astype('f4') / 255, (sz, sz), interpolation=cv2.INTER_AREA)
def make(i, c):
    t0 = time.time(); k = c['k']; heads.PEOPLE['c%d' % i] = dict(k=k, race=c['race'], skin=c['skin'], tone=c.get('tone', (.92, .82, .75) if k == 'f' and 'caucasian' in c['skin'] else (.92, .84, .78) if 'caucasian' in c['skin'] else (.93, .85, .78) if 'asian' in c['skin'] or 'light' in c['skin'] else (1, 1, 1)), brow=['eyebrow009', 'eyebrow011', 'eyebrow010'][i % 3] if k == 'm' else ['eyebrow001', 'eyebrow006', 'eyebrow001'][i % 3], browc=tuple(np.array(HAIRS[c['hc']]) * (.75 if c['hc'] < 7 else .8) + .01), eye=c.get('eye', 'brown' if i % 3 else 'darkbrown'), face={}, **(dict(lips=(.62, .27, .26, .22)) if k == 'f' else {}), **(dict(stubble=.25) if c.get('beard') else dict(stubble=.08) if k == 'm' else {}))
    F = figure_(c); fo = heads.figure; heads.figure = lambda q: F; heads.person('c%d' % i); heads.figure = fo; z = np.load(WK + f'p_c{i}.npz'); D, J2, M2 = build(c, F); J = json.load(open(OUTD + '/cast.json'))['items']; cov = {}
    L = {s: x.split('/') for s, x in (q.split(':') for q in c['look'].split())}; dye = c.get('fixed') is None; parts = []; HD = lambda q: z[q + '_W'] @ RH @ TO19
    bits = lambda o, q, n: np.unpackbits(np.frombuffer(base64.b64decode(o[q]), 'u1'), bitorder='little')[:n].astype(bool)
    for q, b in (('head', 1500), ('limbs', 620)):
        T, U = z[q + '_T'].astype(int), z[q + '_U'].copy(); U[..., 1] = 1 - U[..., 1]; hide = np.zeros(len(T), bool)
        for s, x in L.items():
            o = J.get(f"{k}_{x[0].split('.')[0]}", {}); 
            if 'h' + q[0] in o: hide |= bits(o, 'h' + q[0], len(T))
        if c.get('hivis'): o = J[f'{k}_sweat']; hide |= bits(o, 'h' + q[0], len(T))
        if q == 'head': hide |= ~seen(z['head_P'], T)
        if q == 'limbs':
            for _ in range(3): v = np.zeros(len(z['limbs_P']), bool); v[np.unique(T[~hide])] = True; hide &= ~(v[T].any(1) & (_farm[T].mean(1) > .6))
        if hide.all(): continue
        parts.append(dict(name=q, region='skin', P=z[q + '_P'].copy(), T=T[~hide], U=U[~hide], W=HD(q), budget=b, rank=0, img=pic(f'p_c{i}.png' if q == 'head' else f'p_c{i}_b.png', 1024)))
    ey = z['eyes_P']; ec = [((u := ey[np.sign(ey[:, 0]) == s]).max(0) + u.min(0)) / 2 for s in (1, -1)]; er = np.ptp(ey[ey[:, 0] > 0][:, 1]) / 2
    U = z['eyes_U'].copy(); U[..., 1] = 1 - U[..., 1]; P = ey.copy(); P[:, 2] -= er * .04; parts.append(dict(name='eyes', region='skin', P=P, T=z['eyes_T'], U=U, W=HD('eyes'), budget=999, rank=-1, img=pic(f'p_c{i}_e.png', 256)))
    U = z['brow_U'].copy(); U[..., 1] = 1 - U[..., 1]; im = pic(f'p_c{i}_r.png', 256); g = im[..., :3].mean(-1, keepdims=True); im[..., :3] = np.array(heads.PEOPLE['c%d' % i]['browc']) * (.6 + .6 * g); parts.append(dict(name='brows', region='skin', P=z['brow_P'] + [0, 0, .012], T=z['brow_T'], U=U, W=HD('brow'), budget=70, rank=-1, img=im))
    dress = 'dress' in L; hem = {}; legy = J[f"{k}_{L['low'][0].split('.')[0]}"]['y'][0] if 'low' in L else 9; topy = J[f"{k}_{L['top'][0].split('.')[0]}"]['y'][0] if 'top' in L else None; f_ = frame_(bodyof(k)); wide = 'low' in L and legy < .35 and 'skinny' not in L['low'][0]
    REGN = dict(top='top', low='low', jacket='out', dress='out'); RANK = dict(shoes=1 if wide else 3, low=2, top=4, dress=4, jacket=6, wrist=7, bag=8, glasses=-1, cap=90); BUD = dict(top=1150 if 'jacket' not in L and not c.get('hivis') else 700, jacket=1500, low=800, dress=1500, shoes=460, wrist=70, bag=200, glasses=170, cap=300)
    if 'helmet' in c['look']: BUD['cap'] = 420
    for s, x in L.items():
        n, _, v = x[0].partition('.'); o = np.load(WK + f'{k}_{n}.npz'); P = (o['Pt'] if s == 'top' and 'jacket' in L else o['P']).astype('f8').copy(); T, U = o['T'].astype(int), o['U'].astype('f8').copy(); U[..., 1] = 1 - U[..., 1]; W_ = HWR(o['W']) @ TO19; im = pic(f'{k}_{n}_c' + (f'_{v}' if v else '') + '.png', 1024 if s in REGN else 512); m = im[..., 3:]; m = m * 1.
        if n in MARKS: im = unmark((im * 255).astype('u1'), n).astype('f4') / 255
        nz = pic(f'{k}_{n}_n.png', im.shape[0]); rgb = im[..., :3] * (.70 + .30 * np.clip((nz[..., 2:3] - .5) * 2, 0, 1) ** 2); reg = REGN.get(s); free = dye and reg and s not in c.get('keep', ()) and len(x) == 1 or (dye and reg and s not in c.get('keep', ()) and c['pal'][0].get(reg) is not None)
        if s in ('top', 'jacket') and c.get('badge') and s == ('jacket' if 'jacket' in L else 'top'): yb = P[:, 1].max() - 1.55; rgb = words_(rgb, P, T, o['U'], c['badge'], yb, .34, False, (.92, .92, .90)); rgb = words_(rgb, P, T, o['U'], c['badge'], yb, .55, True, (.92, .92, .90)); m = m * (rgb.mean(-1, keepdims=True) < .8)
        if not free:
            col = COL[x[1]] if len(x) > 1 and x[1] in COL else COL['Grey']; rgb = srgb(lin(rgb) * (1 - m + m * lin(col) / lin(.62)))
        if n in ('blazer', 'coat'): lu = rgb.mean(-1, keepdims=True); me_ = np.median(lu); rgb = rgb * np.maximum(1, (me_ * .5 + lu * .5) / np.maximum(lu, .02))
        ys = f_(P)[:, 1]; hid = np.zeros(len(P), bool)
        if s == 'low' and topy is not None: hid |= ys > topy + .10; zc = np.median(P[ys > topy][:, 2]) if (ys > topy).any() else 0; P = np.where((ys > topy - .02)[:, None], (P - [0, 0, zc]) * (1 - np.array([.14, 0, .24]) * ss(topy - .015, topy + .035, ys)[:, None]) + [0, 0, zc], P)
        if s == 'shoes' and wide: up = (ys > legy + .06)[T].any(1); T, U = T[~up], U[~up]
        T, U = drop(T, U, hid, 0); parts.append(dict(name=s, item=n, region=reg if free else 'fix', P=P, T=T, U=U, W=W_, budget=BUD[s], rank=RANK[s], img=np.dstack([rgb, m[..., 0] if n in ('thin', 'square', 'round') else np.ones(rgb.shape[:2])]), stiff=s in ('shoes', 'wrist', 'bag', 'cap', 'glasses')))
    if c.get('hivis'):       # the vest is a wide shirt without sleeves over the work clothes; the helmet a hard hat
        o = np.load(WK + f'{k}_jersey.npz'); P = o['P'].astype('f8'); T = o['T'].astype(int); n = normals(P, list(T)); P = P + n * .17; U = o['U'].astype('f8').copy(); im = pic(f'{k}_jersey_c.png', 1024)[..., :3]; im = hivis(im, P, T, o['U'], c['hivis'], F.J | {'hips': F.J['upperleg01.L____head']}); U[..., 1] = 1 - U[..., 1]; parts.append(dict(name='vest', region='fix', P=P, T=T, U=U, W=HWR(o['W']) @ TO19, budget=950, rank=6, img=np.dstack([im, np.ones(im.shape[:2])])))
        h = wardrobe.helmet(F.p0)[0]; T, Fu = tris_(h['faces'], h['fuv']); parts.append(dict(name='cap', region='out', P=F.move(h['p'], h['w']), T=T, U=np.full((len(T), 3, 2), .5), W=h['w'] @ RH @ TO19, budget=400, rank=90, stiff=1, img=np.full((64, 64, 4), .62, 'f4') + np.array([0, 0, 0, .38])))
    capy = J[f"{k}_{L['cap'][0]}"].get('cut') if 'cap' in L else None; HH = [ribbons(c, c['hair'], 'hair')] + ([ribbons(c, c['beard'], 'beard')] if c.get('beard') and c['beard'] != 'stubble' else []); lim = None
    if capy or c.get('hivis'): q = f_(HH[0]['z']['P']); lim = q[:, 1] > capy[0] + capy[1] * q[:, 2] if capy else HH[0]['z']['P'][:, 1] > parts[-1]['P'][:, 1].min() + .10
    if capy: p = next(q for q in parts if q['name'] == 'head'); q = f_(p['P']); up = (q[:, 1] > capy[0] + capy[1] * q[:, 2] + .035)[p['T']].all(1); p['T'], p['U'] = p['T'][~up], p['U'][~up]
    himg = pic_hair(HAIRS[c['hc']])
    # what lies under other clothes goes; then everything into this person's build and the rest pose of the crowd
    for p in parts:
        for q in parts:
            if p['name'] == 'top' and q['name'] in ('jacket', 'vest') or p['name'] == 'low' and q['name'] in ('jacket', 'vest', 'top'): hid = hull(p['P'], p['T'], q['P'], q['T']); p['T'], p['U'] = drop(p['T'], p['U'], hid, 1)
    rr = restpose(J2, 1); M0 = pose(J2, rr); X = np.stack([M0[BN.index(r[2])] @ np.linalg.inv(M2[BN.index(r[2])]) for r in RIG]); JP = {r[0]: (M0[BN.index(r[2])] @ np.append(J2[BD[r[2]]['head']], 1))[:3] for r in RIG}; JP['hips'] = JP['hips'] * [0, 1, 1]; heady = None
    for h in HH: h['z'] = {a: h['z'][a] for a in h['z'].files}
    for p in parts + HH: z_ = p.get('z', p); q = push(z_['P'], D); z_['P'] = np.einsum('vi,ijk,vk->vj', p['W'], X, np.concatenate([q, np.ones((len(q), 1))], 1))[:, :3]
    e2 = push(np.array(ec), D); hb = R19.index('head'); e2 = (X[hb] @ np.concatenate([e2, np.ones((2, 1))], 1).T).T[:, :3]; face = lambda q: np.maximum(np.max([(np.linalg.norm(q - e, axis=1) < er * 1.5) * .93 for e in e2], 0), .72 * ((q[:, 2] > e2[0][2] - .7) & (q[:, 1] > e2[0][1] - 1.15) & (np.abs(q[:, 0]) < .8)))
    hand = lambda q: .75 * (np.min([np.linalg.norm(q - JP['hand' + s] - [0, -.6, .1], axis=1) for s in 'LR'], 0) < 1.0)
    # one picture
    im = np.zeros((A, A, 4), 'f4'); SZ = dict(head=(0, 0, 400, 400), top=(400, 0, 400, 400), jacket=(400, 400, 400, 400), vest=(400, 400, 400, 400), dress=(400, 400, 400, 400), low=(0, 400, 400, 400), hair=(0, 800, 280, 224), limbs=(280, 800, 224, 224), shoes=(504, 800, 224, 224), eyes=(800, 0, 112, 112), brows=(912, 0, 112, 112), cap=(800, 112, 224, 224), bag=(800, 336, 224, 224), glasses=(800, 560, 112, 112), wrist=(912, 560, 112, 112), beard=(0, 800, 280, 224))
    place = lambda n, U: (np.array(SZ[n][:2]) + 1 + np.clip(U, 0, 1) * (np.array(SZ[n][2:]) - 2)) / A
    for n, g in [(p['name'], p['img']) for p in parts] + [('hair', np.concatenate([himg, himg[:, :himg.shape[1] // 4]], 1))]: x, y, w, h = SZ[n]; im[y:y + h, x:x + w] = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA if g.shape[0] >= h else cv2.INTER_LINEAR)
    for p in parts: p['U2'] = place(p['name'], p['U'])
    if c.get('ink'):       # the tattoo, laid round the left arm
        p = next(q for q in parts if q['name'] == 'limbs'); x, y, w, h = SZ['limbs']; on, Q = raster((p['U2'] * A - [x, y]) * 4 - .5, p['P'][p['T']], 224 * 4); ink = np.asarray(Image.open(OUTD + '/ink.webp').convert('L')).astype('f4') / 255; a, m, b = JP['uarmL'], JP['farmL'], JP['handL']; d = b - a; t = (Q - a) @ d / (d @ d); tm = (m - a) @ d / (d @ d); bow = m - a - d * tm; r = Q - a - d * t[..., None] - bow * np.where(t < tm, t / tm, (1 - t) / (1 - tm))[..., None]; e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e3 = np.cross(e1, d); e3 /= np.linalg.norm(e3); u = np.arctan2(r @ e1, r @ e3) / 6.2832 + .5; v = .12 + t * .86; k_ = ink[np.clip((v * 1023).astype(int), 0, 1023), np.clip((u * 511).astype(int), 0, 511)] * on * (Q[..., 0] > .5) * (t > -.1) * (t < 1); k_ = cv2.resize(k_, (224, 224), interpolation=cv2.INTER_AREA)[..., None] * .85; im[y:y + h, x:x + w, :3] = im[y:y + h, x:x + w, :3] * (1 - k_) + np.array([.10, .12, .14]) * k_
    sk = [p for p in parts if p['name'] in ('head', 'limbs')]; one = dict(sk[0], name='skin', T=np.concatenate([p['T'] for p in sk]), U=np.concatenate([p['U2'] for p in sk]), img=None, placed=1, edge=.75); arms = lambda q: np.maximum(face(q), hand(q)); neck = lambda q: .5 * ((q[:, 1] > JP['neck'][1] - .4) & (q[:, 1] < JP['head'][1] + .2))
    rest = [p for p in parts if p not in sk]; save = {}; log = []
    for lv, B in enumerate((dict(skin=2250, eyes=172, brows=192, hair=2000 if k == 'f' else 1500, beard=300, rows=5), dict(skin=620, eyes=70, brows=44, hair=600 if k == 'f' else 440, beard=90, rows=4, top=500 if 'jacket' not in L and not c.get('hivis') else 270, jacket=470, vest=330, low=290, dress=560, shoes=190, wrist=0, bag=90, glasses=70, cap=130), dict(skin=125, eyes=20, brows=0, hair=112 if k == 'f' else 76, beard=16, rows=2, top=94 if 'jacket' not in L and not c.get('hivis') else 74 if c.get('hivis') or L['jacket'][0] == 'vest' else 44, jacket=100, vest=64, low=84, dress=130, shoes=44, wrist=0, bag=20, glasses=0, cap=34))):
        if lv == 1:        # the skull under the hair cannot come through
            h = HH[0]; ok = np.ones(len(h['z']['P']), bool) if lim is None else ~lim; t_ = h['cap'][ok[h['cap']].all(1)]; hid = hull(one['P'], one['T'], h['z']['P'].astype('f8'), t_, .6, 5) & (one['P'][:, 1] > e2[0][1] - .8); one['T'], one['U'] = drop(one['T'], one['U'], hid, 1)
        out = [simp(one, B['skin'], (lambda q: np.maximum(arms(q), neck(q))) if lv == 0 else (lambda q: np.maximum(.8 * face(q), neck(q))) if lv == 1 else None)]
        for p in rest:
            n = B.get(p['name'], p['budget'])
            if lv and p['name'] == 'shoes': out.append(lasts(p, im if lv == 1 else None, (730, 800), *((6, 8) if lv == 1 else (3, 5)))); continue
            lap = (lambda q: .9 * ((np.abs(q[:, 0]) < 1.15) & (q[:, 2] > JP['neck'][2]) & (q[:, 1] > JP['spine'][1] - .5))) if lv < 2 and p.get('item') in ('blazer', 'coat') else None
            if n: out.append(simp(dict(p, U=p['U2'], placed=1), n + (350, 170, 0)[lv] * (lap is not None), lap))
        for h in HH:
            if lv == 2 and h['name'] == 'beard': continue
            q = hairpart(h, B[h['name']], B['rows'], lim if h['name'] == 'hair' else None, (.34, .40, .55)[lv])
            if len(q['T']): q['U'] = place('hair', q['U']); out.append(q)
        for p in out: p['stiff'] = p.get('stiff', False)
        t = finish_(out, JP, e2, er); log.append((len(t['t']), {p['name']: len(p['T']) for p in out}, t.pop('poke'))); save[lv] = t
    y0 = save[0]['p'][:, 1].min(); JP = {a: (b - [0, y0, 0]) * .1 / KS for a, b in JP.items()}; pal = [{a: list(np.round(b, 3)) for a, b in q.items() if b is not None} for q in c['pal']]; os.makedirs(SCRATCH + '/folk', exist_ok=True)
    for t in save.values(): t['p'] = (t['p'] - [0, y0, 0]) * .1 / KS
    np.savez(SCRATCH + f'/folk/{i}.npz', **save[0], **{'m_' + a: b for a, b in save[1].items()}, **{'f_' + a: b for a, b in save[2].items()}, J=json.dumps({a: b.tolist() for a, b in JP.items()}), name=c['id'], pal=json.dumps(pal)); Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).save(SCRATCH + f'/folk/{i}.png'); print(i, c['id'], 'height %.2f' % save[0]['p'][:, 1].max(), log, '%.0fs' % (time.time() - t0), flush=True)
def finish_(out, JP, e2, er):       # all parts together: layers in order, light, directions
    P = np.concatenate([p['P'] for p in out]).astype('f8'); at = np.cumsum([0] + [len(p['P']) for p in out]); T = np.concatenate([p['T'] + a for p, a in zip(out, at)]); W_ = np.concatenate([p['W'] for p in out]); full = lambda f: np.concatenate([np.full(len(p['P']), f(p)) for p in out]); rk = full(lambda p: p['rank']); st = full(lambda p: bool(p['stiff'])); G_ = full(lambda p: folk.REG[p['region']]); Ss = np.concatenate([p['S'] if p['name'] in ('hair', 'beard') else np.ones(len(p['P'])) for p in out])
    pin = np.maximum(firm(P, rk, JP['neck'][1]), np.where(rk > 0, np.clip((P[:, 1] - JP['neck'][1] + .9) / .5, 0, 1), 0) * .92); hs = rk == 80; q = T[~hs[T[:, 0]]]; P2, poke = settle(P, q, W_, rk, st, JP, rounds=1, cap=.22, pins=pin); P = np.where(hs[:, None], P, P2); N = normals(P, list(T)); U = np.concatenate([p['U'] for p in out]); us = np.unique(T); mp = -np.ones(len(P), int); mp[us] = np.arange(len(us)); P, N, W_, G_, rk, st, Ss, T = P[us], N[us], W_[us], G_[us], rk[us], st[us], Ss[us], mp[T]
    for e in e2: v = P - e; l = np.linalg.norm(v, axis=1); near = (rk == 0) & (l < er * 1.45) & (v[:, 2] > 0); v = v / np.maximum(l, 1e-6)[:, None] + [0, 0, 1.2]; N = np.where(near[:, None], v / np.linalg.norm(v, axis=1, keepdims=True), N)
    hc = JP['head'] + [0, .55, .25]; v = (P - hc) * [1, .55, 1]; v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6); h = rk == 80; n2 = np.where((N * v).sum(1, keepdims=True) < 0, -N, N) * .35 + v; N = np.where(h[:, None], n2 / np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-6), N)        # hair takes the light like one round thing, not strip by strip
    ao = shade(P, N, T); cl = (rk > 0) & (rk < 80); ao = np.where(cl, .45 + .55 * ao, ao); ao = np.where(h, .42 + .58 * Ss, ao); ao = np.where(rk == -1, np.maximum(ao, .8), ao); ao = np.maximum(ao, .72) if len(T) < 900 else ao
    for e in e2: l = np.linalg.norm(P - e, axis=1); ring = (rk == 0) & (l > er * 1.45) & (l < er * 2.4) & (P[:, 2] > e[2] + er * .6); m = (rk == 0) & (l < er * 1.45); ao[m] = np.maximum(ao[m], np.median(ao[ring]) * .92 if ring.any() else 0)
    return dict(p=P, n=N, w=W_, g=G_, k=rk * 2 + st, ao=ao, t=T, u=U, poke=poke)
def pic_hair(col): h = np.asarray(Image.open(WK + 'hair.png').convert('RGBA')).astype('f4') / 255; return np.dstack([srgb(np.clip(lin(np.array(col)) * (.58 + .85 * h[..., 1:2]) ** 2.2 * 1.25, 0, 1)), h[..., 3]])
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in [int(x) for x in sys.argv[1:]] or range(len(FOLK)): make(k, dict(FOLK[k]))
