"""The people of cast/folks.py in three levels of detail -> assets/folk/<k>.bin + <k>.webp (near, fetched when somebody of that kind comes close), assets/folk.bin + folk.webp (everybody, middle and far) + folk.json
usage: SCRATCH=dir python crowdpack.py [parts of 4: n]      vertex: int16 xyz (1/14000 m) + colour group, int8 normal + light, uint16 uv, uint8 3 bones + how much it lies under other clothes, uint8 3 weights + 0"""
from folk import *
import json, struct
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); COL = 7; TILE = 360; MID, FAR = 2300, 460
def reread(d, U0, P, T2, kk, KS):        # the picture and the shading of a simpler shape come from the same spot of the full one, never from across a seam
    I = islands(d['t'], d['u'].reshape(-1, 3, 2)); Q = d['p'].astype('f8') * 10; T = d['t']; U = d['u'].reshape(-1, 3, 2); tk = d['k'][T[:, 0]]; al, own, tr = {}, {}, {}
    for k in np.unique(tk): m = np.where(tk == k)[0]; al[k] = (BVHTree.FromPolygons(Q.tolist(), T[m].tolist()), m)
    for r in np.unique(I): m = np.where(I == r)[0]; own[r] = (BVHTree.FromPolygons(Q.tolist(), T[m].tolist()), m)
    U2 = np.zeros((len(T2), 3, 2)); N = np.zeros((len(P), 3)); G = normals(P.astype('f8'), list(T2))
    for i, t in enumerate(T2):
        ks = kk[t]; k = max(set(ks), key=list(ks).count); k = k if k in al else min(al, key=lambda q: abs(q - k)); c = P[t].mean(0); f = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]); f = f / max(np.linalg.norm(f), 1e-9); bv, m = al[k]; best = None; seen = {}
        for co, nn, j, e in bv.find_nearest_range(Vector(c.tolist()), .6) or [bv.find_nearest(Vector(c.tolist()))]:
            r = I[m[j]]
            if r not in seen: seen[r] = sum(own[r][0].find_nearest(Vector(P[x].tolist()))[3] for x in t)
            s = e + .35 * (1 - float(np.dot(nn, f))) + seen[r]
            if best is None or s < best[0]: best = (s, m[j])
        bv, m = own[I[best[1]]]
        for a in range(3):
            co, nn, j, e = bv.find_nearest(Vector(P[t[a]].tolist())); q = T[m[j]]; A, B, C = Q[q]; v0, v1, v2 = B - A, C - A, np.array(co) - A; d0, d1, d2, d3, d4 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; z = d0 * d2 - d1 * d1; y = np.clip((d2 * d3 - d1 * d4) / z, 0, 1) if z > 1e-12 else 0; x = np.clip((d0 * d4 - d1 * d3) / z, 0, 1) if z > 1e-12 else 0; b = np.array([1 - x - y, y, x]); U2[i, a] = b @ U[m[j]]; nv = b @ d['n'][q]
            if nv @ G[t[a]] > .3: N[t[a]] += nv
    l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > 1e-6, N / np.maximum(l, 1e-6), G) + G * .8; ok = np.abs(U2 - U0).max((1, 2)) < .035        # where both agree the smooth one is better: nostrils and eyelids stay in place
    return np.where(ok[:, None, None], U0, U2), N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
def spread(im, uv):           # what no triangle uses takes the colour next to it: nothing white at a seam
    a = np.asarray(im).copy(); h, w = a.shape[:2]; m = np.zeros((h, w), 'u1')
    for t in np.round(uv.reshape(-1, 3, 2) * [w, h] * 16 - 8).astype('i4'): cv2.fillConvexPoly(m, t, 255, shift=4)
    core = cv2.erode(m, np.ones((3, 3), 'u1')); core = np.where(cv2.dilate(core, np.ones((5, 5), 'u1')) > 0, core, m); _, lb = cv2.distanceTransformWithLabels(255 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lb.max() + 1, int); y, x = np.where(core > 0); at[lb[y, x]] = y * w + x; o = a.reshape(-1, 4)[at[lb]]; return Image.fromarray(np.where((core > 0)[..., None], a, o))
def legs(d, im):             # bare legs as light as the arms: some skin pictures have them darker
    a = np.asarray(im).astype('f4').copy(); h, w = a.shape[:2]; T = d['t']; y = d['p'][T].mean(1); H = d['p'][:, 1].max(); sk = (d['k'][T].max(1) == 0) & (d['g'][T].max(1) == 0); M = []
    for s in ((y[:, 1] > .1) & (y[:, 1] < .45 * H) & (np.abs(y[:, 0]) < .2), (y[:, 1] > .45 * H) & (y[:, 1] < .84 * H)):
        m = np.zeros((h, w), 'u1'); [cv2.fillConvexPoly(m, t, 255) for t in np.round(d['u'].reshape(-1, 3, 2)[sk & s] * [w, h]).astype('i4')]; M.append(m > 0)
    if (sk.sum() < 60) or M[0].sum() < 20000 or M[1].sum() < 2000: return im
    f = a[M[1]][:, :3].mean(0) / a[M[0]][:, :3].mean(0)
    if f.mean() < 1.06: return im
    print('legs lighter', str(d['name']), f.round(2)); m = cv2.dilate(M[0].astype('u1'), np.ones((7, 7), 'u1')) > 0; a[m, :3] = np.clip(a[m, :3] * f, 0, 255); return Image.fromarray(a.astype('u1'))
def lod(d, n, eyes=1):
    KS = np.unique(d['k'] + 2)
    w = np.concatenate([d['w'], np.eye(5)[d['g']], d['ao'][:, None], np.eye(200, dtype='f4')[d['k'] + 2][:, KS]], 1); T, U = d['t'], d['u'].reshape(-1, 3, 2)
    if n is None: P, W2 = d['p'] * 10, w; T2, U2 = T, U
    else:
        hd = (np.array(json.loads(str(d['J']))['head'])[1] + .02) * 10
        jj = json.loads(str(d['J'])); lj = [np.array(jj[x]) * 10 for x in ('handL', 'handR', 'footL', 'footR')]; lj += [np.array(jj['shin' + s]) * 4 + np.array(jj['foot' + s]) * 6 for s in 'LR']; lj += [np.array(jj['hand' + s]) * 10 + (np.array(jj['hand' + s]) - np.array(jj['farm' + s])) * 3 for s in 'LR']; fo = [np.array(jj['foot' + s]) * 6 + np.array(jj['toe' + s]) * 4 for s in 'LR']; nk = [(np.array(jj['neck']) * (1 - t) + np.array(jj['head']) * t) * 10 for t in (.15, .5, .85)]; nn = lambda q: np.min([np.linalg.norm(q - x, axis=1) for x in nk], 0) < .85
        kn = [np.array(jj[x]) * 10 for x in ('shinL', 'shinR')]
        def more(q):        # head, neck, wrists and ankles keep more of their points
            e = np.min([np.linalg.norm(q - x, axis=1) for x in lj], 0); return np.max([(.72 if n > 600 else .25) * (q[:, 1] > hd), (.7 if n > 600 else .55) * (e < (.45 if n > 600 else .6)), (.3 if n > 600 else .5) * nn(q), .45 * (np.min([np.linalg.norm(q - x, axis=1) for x in kn], 0) < 1.1), (.85 if n > 600 else 0) * (np.min([np.linalg.norm(q - x, axis=1) for x in fo], 0) < .75)], 0)
        r = simplify(dict(p=d['p'].astype('f8') * 10, w=w, faces=list(T), fuv=[np.arange(3) + 3 * i for i in range(len(T))], uv=U.reshape(-1, 2).astype('f8'), region='x', edge=.55 if n > 600 else .2), n, more); P, T2, U2, W2 = r['P'], r['T'], r['U'], r['W']
    s = W2[:, :19].sum(1, keepdims=True); W2 = W2 / np.maximum(s, 1e-6); g = W2[:, 19:24].argmax(1); ao = np.clip(W2[:, 24], 0, 1); w = W2[:, :19]; kk = KS[W2[:, 25:].argmax(1)] - 2; P0 = P.copy()
    if n and n > 600:
        J = {a: np.array(b) * 10 for a, b in json.loads(str(d['J'])).items()}; P, poke = settle(P, T2, w, kk // 2, kk % 2 > 0, J, rounds=2, fr=frames((('walk', 2), ('run', 1), ('talk_a', 1)))[1:], pins=firm(P, kk // 2, J['neck'][1])); print('middle', str(d['name']), poke)
    under = np.zeros(len(P))        # what lies under other clothes is drawn a little further away: no layer can come through the next one
    rk = kk // 2; nn_ = normals(P.astype('f8'), list(T2)); tr = rk[T2].max(1)
    for r in np.unique(rk[rk >= 0]):
        o = T2[(tr > r) & (rk[T2].min(1) > r) & (tr < 80)]
        if not len(o): continue
        if r == 0 and (rk >= 80).any(): hj = json.loads(str(d['J']))['head'][1] * 10; yh = hj + .62 * (P[rk == 0][:, 1].max() - hj); hv = BVHTree.FromPolygons(P.tolist(), T2[tr >= 80].tolist()); ey = P[rk == -1]; eyt, eyz = ey[:, 1].max() + .06, ey[:, 2].min() - .1       # the skull stays under the hair; never the eyelids under the brim of a helmet, or the socket shows
        else: hv = None
        bv = BVHTree.FromPolygons(P.tolist(), o.tolist())
        for i in np.where(rk == r)[0]: under[i] = bv.ray_cast(Vector((P[i] - nn_[i] * .3).tolist()), Vector(nn_[i].tolist()), 1.8 if r == 2 else .95)[0] is not None or (hv is not None and P[i, 1] > yh and (P[i, 1] > eyt or P[i, 2] < eyz) and hv.ray_cast(Vector((P[i] - nn_[i] * .3).tolist()), Vector(nn_[i].tolist()), .95)[0] is not None)
    if n is None: N = d['n']
    else: U2, N = reread(d, U2, P0, T2, kk, KS)
    # near the ground nothing is moved back, or the ground would come through an open shoe
    key = np.concatenate([T2.reshape(-1, 1).astype('f8'), np.round(U2.reshape(-1, 2) * 8192)], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = T2.reshape(-1)[ix]; uv = U2.reshape(-1, 2)[ix]; I = inv.reshape(-1, 3); a = np.argsort(-w[v], 1)[:, :3]; ww = np.take_along_axis(w[v], a, 1); ww /= ww.sum(1, keepdims=True)
    q = np.round(ww * 255).astype(int); q[:, 0] += 255 - q.sum(1); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; return dict(un=(under * np.clip((P[:, 1] - .6) / 1.0, 0, 1))[v], p=P[v] / 10, n=N[v], g=g[v], ao=ao[v], uv=uv, b=a, w=q, i=order_tris(I))
def order_tris(I):         # neighbours one after the other: the graphics chip reuses more points
    n = I.max() + 1; at = [[] for _ in range(n)]
    for k, t in enumerate(I): [at[v].append(k) for v in t]
    done = np.zeros(len(I), bool); out = []; q = []
    from collections import deque
    for s in range(len(I)):
        if done[s]: continue
        q = deque([s]); done[s] = 1
        while q:
            k = q.popleft(); out.append(k)
            for v in I[k]:
                for j in at[v]:
                    if not done[j]: done[j] = 1; q.append(j)
    I = I[out]; _, f = np.unique(I.ravel(), return_index=True); return I
def raw_bytes(m, uv=None):
    n = len(m['p']); uv = m['uv'] if uv is None else uv; p = np.zeros((n, 4), '<i2'); p[:, :3] = np.round(m['p'] * 14000); p[:, 3] = m['g']; nn = np.zeros((n, 4), 'i1'); nn[:, :3] = np.round(m['n'] * 127); nn[:, 3] = np.round(m['ao'] * 127); b = np.zeros((n, 4), 'u1'); b[:, :3] = m['b']; b[:, 3] = m['un'] * 255; w = np.zeros((n, 4), 'u1'); w[:, :3] = m['w']; return p.tobytes() + nn.tobytes() + np.round(np.clip(uv, 0, 1) * 65535).astype('<u2').tobytes() + b.tobytes() + w.tobytes(), m['i'].astype('<u2').tobytes()
def one(k):
    d = dict(np.load(SCRATCH + f'/folk/{k}.npz')); im = Image.open(SCRATCH + f'/folk/{k}.png').convert('RGBA'); im = spread(legs(d, im), d['u']); m = {a: d['m_' + a] if 'm_' + a in d else d[a] for a in d if a[:2] != 'm_'}; q = {a: d['f_' + a] if 'f_' + a in d else d[a] for a in d if a[:2] != 'f_'}; L = [lod(d, None), lod(m, None if 'm_p' in d else MID), lod(q, None if 'f_p' in d else FAR)]; a, i = raw_bytes(L[0]); open(f'{OUT}/folk/{k}.bin', 'wb').write(struct.pack('<4I', len(L[0]['p']), len(L[0]['i']) * 3, 0, 0) + a + i + b'\0' * (-len(i) % 4)); im.save(f'{OUT}/folk/{k}.webp', quality=82, method=6)
    x, y = k % COL * TILE, k // COL * TILE; S = COL * TILE; at = np.array([x, y]); o = []
    for m in L[1:]: o.append((len(m['p']), len(m['i']) * 3, *raw_bytes(m, (at + 1 + m['uv'] * (TILE - 2)) / S)))
    al = np.asarray(im).astype('f4') / 255; pm = np.concatenate([al[..., :3] * al[..., 3:], al[..., 3:]], 2); sm = cv2.resize(pm, (TILE, TILE), interpolation=cv2.INTER_AREA); un = np.concatenate([sm[..., :3] / np.maximum(sm[..., 3:], .02), np.clip(sm[..., 3:] * 1.15, 0, 1)], 2); fl = np.asarray(im.convert('RGB').resize((TILE, TILE), Image.BOX)).astype('f4') / 255; un[..., :3] = np.where(sm[..., 3:] > .05, un[..., :3], fl)
    print(k, str(d['name']), [(len(m['p']), len(m['i'])) for m in L], len(a) + len(i), os.path.getsize(f'{OUT}/folk/{k}.webp'), flush=True); return k, (np.clip(un, 0, 1) * 255).astype('u1'), o, dict(id=str(d['name']), J={a: [round(float(x), 4) for x in b] for a, b in json.loads(str(d['J'])).items()}, pal=json.loads(str(d['pal'])), h=round(float(d['p'][:, 1].max()), 3))
if __name__ == '__main__':
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    n = len(glob.glob(SCRATCH + '/folk/[0-9]*.npz')); assert all(os.path.exists(SCRATCH + f'/folk/{k}.npz') for k in range(n))
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: R = list(ex.map(one, range(n)))
    im = np.zeros((TILE * -(-n // COL), TILE * COL, 4), 'u1'); blob = b''; M = []; at = 0; pad = TILE * COL - im.shape[0]
    for k, t, o, m in R:
        im[k // COL * TILE:(k // COL + 1) * TILE, k % COL * TILE:(k % COL + 1) * TILE] = t; m['lod'] = []
        for nv, ni, a, i in o: q = a + i + b'\0' * (-len(i) % 4); m['lod'].append([at, nv, ni]); at += len(q); blob += q
        M.append(m)
    if pad > 0: im = np.concatenate([im, np.zeros((pad, TILE * COL, 4), 'u1')])
    open(OUT + '/folk.bin', 'wb').write(blob); Image.fromarray(im).save(OUT + '/folk.webp', quality=84, method=6); json.dump(dict(rig=[[r[0], r[1]] for r in RIG], kinds=M), open(OUT + '/folk.json', 'w'), separators=(',', ':')); print('all', len(blob), os.path.getsize(OUT + '/folk.webp'), os.path.getsize(OUT + '/folk.json'), im.shape)
