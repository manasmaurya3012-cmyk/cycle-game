"""The people one can play and what they can wear, from the Microsoft Rocketbox library (MIT licence, see assets/people/LICENSE.txt): a character is a head, an outfit is a body of the same sex; any of them fit.
Every head and every outfit is a few files of its own (assets/people/h_*, b_*, <who>_*), fetched when somebody picks it. people.json: joints, sizes, the edges of the necks, colours.
usage: SCRATCH=dir ROCKETBOX=.../Assets/Avatars python rockplayer.py [names of characters and outfits]      (needs numpy, scipy, opencv, pillow, bpy)"""
import bpy, sys, base64
from rockpaint import *
from rockcfg import *
from rocketfolk import facecolour, own_face
from rockwho import HEADS, WEARS
OUT = ROOT + '/people'; os.makedirs(OUT, exist_ok=True)
# ---- a real fist, as in fist.py, from their own finger bones: every finger at its own joints, the thumb laid across
THUMB = [((.88, .44, .24), (-.25, .30, .92)), ((.72, .57, -.42), (-.25, .72, .64)), ((.02, .06, -1.), (.28, .95, .12))]; CURL, TA = (1.05, 1.35, .9), (.35, .55)
def fr3(d, n): d = un(d); n = un(n - d * n.dot(d)); return np.stack([d, n, np.cross(d, n)], 1)
def fist(P, H, raw, s, tip):
    J = lambda i, j: H[f'{s} Finger{i}' + ('' if j == 0 else str(j))]; wr = H[s + ' Hand']; kn = J(2, 0); f = un(kn - wr); z = J(1, 0) - J(4, 0); z = un(z - f * z.dot(f)); n = np.cross(f, z); n *= np.sign(n.dot(tip[2] - kn)); M = {}
    for i, (mcp, pip, dip, lean) in {1: (80, 103, 58, -.17), 2: (81, 102, 60, -.03), 3: (84, 102, 60, .11), 4: (87, 100, 58, .27)}.items():
        o = J(i, 0); a = 0
        for j, k in enumerate((mcp, pip, dip)):
            a += np.radians(k); v = (J(i, j + 1) if j < 2 else tip[i]) - J(i, j); d = un(np.cos(a) * f + np.sin(a) * n + z * lean * (np.sin(a) if j == 0 else -np.cos(a) * .6)); nail = np.sin(a) * f - np.cos(a) * n; c0 = un(v); b0 = np.cross(z, c0); b0 *= np.sign(b0.dot(-n + (f if j else 0) * 1.)); M[i, j] = (fr3(d, nail) @ fr3(c0, b0).T, o); o = o + d * np.linalg.norm(v)
    v3 = lambda q: q[0] * f + q[1] * n + q[2] * z; o = J(0, 0)
    for j, (d, nail) in enumerate(THUMB): v = (J(0, j + 1) if j < 2 else tip[0]) - J(0, j); M[0, j] = (fr3(un(v3(d)), v3(nail)) @ fr3(un(v), un(z * .75 - n * .45)).T, o); o = o + un(v3(d)) * np.linalg.norm(v)
    G = P.copy(); on = np.zeros(len(P))
    for (i, j), (R, o) in M.items():
        w = raw.get(f'{s} Finger{i}' + ('' if j == 0 else str(j)))
        if w is None: continue
        G += w[:, None] * ((P - J(i, j)) @ R.T + o - P); on += w
        if i: c = o @ z; G += (w * ((P - J(i, j)) @ R.T @ z) * .10)[:, None] * z
    return G, on
def smooth(Q, P0, T, k, it, l=.5):
    _, inv = np.unique(np.round(P0, 5), axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; q = np.zeros((m, 3)); q[inv] = Q; kk = np.zeros(m); kk[inv] = k; X = inv[T]; e = np.unique(np.sort(np.concatenate([X[:, [0, 1]], X[:, [1, 2]], X[:, [2, 0]]]), 1), axis=0); c = np.bincount(e.ravel(), minlength=m)
    for i in range(it): u = np.zeros((m, 3)); np.add.at(u, e[:, 0], q[e[:, 1]]); np.add.at(u, e[:, 1], q[e[:, 0]]); q += (l if i % 2 == 0 else -l * 1.03) * (u / np.maximum(c, 1)[:, None] - q) * kk[:, None]
    return q[inv]
def pack(path, P, Nc, U, W, T, A, g=None):       # the game's own form (pack.py): one point for each place, direction and picture spot
    i = T.ravel(); g = np.zeros(len(i), int) if g is None else np.repeat(g, 3); key = np.concatenate([np.round(P[i], 5), np.round(U.reshape(-1, 2), 5), np.round(Nc.reshape(-1, 3), 2), g[:, None]], 1); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = i[f]; T2 = inv.reshape(-1, 3); T2 = T2[(T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])]; m = len(v)
    w = W[v]; o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); q = np.round(ww * 255).astype(int); q[:, 0] += 255 - q.sum(1); n = Nc.reshape(-1, 3)[f]
    raw = np.concatenate([np.round(P[v] * 16000), np.round(np.clip(A[v], 0, 1) * 32767)[:, None]], 1).astype('<i2').tobytes() + np.concatenate([np.round(n * 127), g[f][:, None]], 1).astype('i1').tobytes() + U.reshape(-1, 2)[f].astype('<f2').tobytes() + o.astype('u1').tobytes() + q.astype('u1').tobytes()
    open(f'{OUT}/{path}.bin', 'wb').write(raw + T2.astype('<u2').tobytes()); assert m < 65536; return [m, len(T2) * 3, 0], v, o, q / 255, n
def webp(a, f, q): Image.fromarray(a).save(f'{OUT}/{f}.webp', 'WEBP', quality=q, method=6, exact=True)
size = lambda a, n: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA); r4 = lambda v: [round(float(x), 4) for x in v]; b64 = lambda R: base64.b64encode(np.round(R * 16000).astype('<i2').tobytes()).decode(); key = lambda a: a.replace('Male_Adult_', 'M').replace('Female_Adult_', 'F').replace('Business_Male_', 'BM').replace('Business_Female_', 'BF').replace('_', '').lower()
# places on the picture of an outfit (middle, half sizes, in 512ths) that show the shadow or an end of the long hair of the one it was made for, or a mark of a maker: they become plain cloth
SPOTS = dict(f08=[(256, 188, 50, 52)], f15=[(259, 180, 64, 48)], gym=[(256, 138, 26, 25)], runner=[(223, 154, 24, 12), (180, 324, 28, 13)])
def close(a):          # behind the neck this one has no cloth at all, it was hidden by hair: three strips from side to side
    a = dict(a); P, T, M = a['P'], a['T'], a['M']; b = np.flatnonzero(M == BODY); C = P[T[b]]; at = lambda x, y, z: np.unravel_index(np.argmin(np.linalg.norm(C - [x, y, z], axis=-1)), C.shape[:2])
    rows = [[at(s * x, y, z) for s in (-1, 1)] for x, y, z in ((.0800, 1.369, -.099), (.056, 1.406, -.080), (.034, 1.418, -.068))]; mean = lambda q: C[q]
    new = [t for (l0, r0), (l1, r1) in zip(rows, rows[1:]) for t in ((l0, r0, r1), (l0, r1, l1))]; out = lambda t: np.cross(C[t[1]] - C[t[0]], C[t[2]] - C[t[0]])[2] < 0; new = [t if out(t) else t[::-1] for t in new]
    for k in ('T', 'M', 'U', 'Nc'):
        v = a[k]; a[k] = np.concatenate([v, np.array([[v[b[i]][j] for i, j in t] for t in new], v.dtype) if v.ndim > 1 else np.full(len(new), BODY, v.dtype)])
    return a
def mend(id, c, mask, sk):
    n = c.shape[0]; k = n / 512; yy, xx = np.mgrid[0:n, 0:n] / k; o = c.astype('f4'); mask = mask.astype('f4'); s = sk.shape[0] / n
    for x, y, w, h in SPOTS.get(id, []):
        d = np.hypot((xx - x) / w, (yy - y) / h); ring = (d > 1.05) & (d < 1.3) & (mask > .9); t = np.clip((1 - d) / .16, 0, 1)[..., None]; ref = np.median(o[ring], 0)
        if id == 'f15': g = cv2.GaussianBlur(o, (0, 0), 7 * k); new = ref * np.clip(o / np.maximum(g, 1), .7, 1.25)          # folds stay
        else: new = ref + np.random.default_rng(1).normal(0, 2.5, (n, n, 1)).astype('f4')
        o = o * (1 - t) + new * t; mask = np.maximum(mask, (t[..., 0] > .3) * 1.); sk = sk * (1 - np.clip(size(t[..., 0].astype('f4'), sk.shape[0]) * 2, 0, 1))
    return np.clip(o, 0, 255).astype(c.dtype), mask, sk
def more(q, sk):          # skin a little lighter, darker or redder than the hands, next to what is known as skin
    L = cv2.cvtColor(q, cv2.COLOR_RGB2LAB).astype('f4'); on = sk > .5
    if on.sum() < 500: return on
    d = L - np.median(L[on], 0); h = cv2.cvtColor(cv2.GaussianBlur(q, (0, 0), 2), cv2.COLOR_RGB2HSV).astype('f4'); return (np.hypot(d[..., 1], d[..., 2]) < 17) & (np.abs(d[..., 0]) < 80) & ((h[..., 0] < 18) | (h[..., 0] > 174)) & (h[..., 1] > 55)
def shown(a): m = np.isin(a['M'], [BODY, HEAD]); return shade(a['P'], normals(a['P'], a['T']), a['T'][m])
def headgeo(av):          # the shape of a head, shared by all who have it
    a = avatar(av); n = key(av); P, W, T, U, Nc, M, raw, J = (a[k] for k in 'P W T U Nc M raw J'.split()); G = {}; eye = a['eye']; hw = W[:, N['head']]; ew = raw['LEye'] + raw['REye']; H_ = M == HEAD; fe = H_ & (ew[T].min(1) > .9); hd = H_ & ~fe & (hw[T].max(1) > .25); nk = H_ & ~fe & ~hd; A = np.clip(shown(a), 0, 1)
    c = np.array([0, eye['L'][1] + .01, J['head'][2] + .03]); q = P[T] - c; q[..., 1] = q[..., 1] * .55 + .035; h_ = M == HAIR; Nc = Nc.copy(); Nc[h_] = un(.35 * Nc[h_] * np.sign((Nc[h_] * q[h_]).sum(-1, keepdims=True)) + un(q[h_]))          # hair is lit as one round body, not card by card
    par = np.arange(len(P))          # what lies in front of the eyes on the see-through picture are the lashes; the rest is hair
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for t in T[h_]: x, y, z = map(find, t); par[y] = par[x]; par[find(z)] = find(x)
    ls = np.zeros(len(T), bool); hair = np.where(h_)[0]
    if len(hair):
        root = np.array([find(t[0]) for t in T[h_]])
        for r in np.unique(root):
            ix = hair[root == r]; q = P[np.unique(T[ix])]
            if min(np.linalg.norm(q - e, axis=1).max() for e in eye.values()) < .045: ls[ix] = True
    hA = np.clip(.25 + ss(J['head'][1] - .10, J['head'][1] + .14, P[:, 1]), 0, 1)
    for s, m in dict(neck=nk, head=hd, eyes=fe, hair=h_ & ~ls, lash=ls, gear=M == HGEAR).items():
        if m.any(): G[s], *_ = pack(f'h_{n}_{s}', P, Nc[m], U[m] - np.floor(U[m].mean(1, keepdims=True)) if s in ('hair', 'gear') else U[m], W, T[m], hA if s == 'hair' else A)
    e = (eye['L'] + eye['R']) / 2; q = P[np.unique(T[hd])]; ev = P[np.unique(T[fe])]; b = q[(np.abs(q[:, 0]) < .008) & (np.abs(q[:, 1] - ev[:, 1].mean()) < .012)][:, 2].max(); w = P[(hw > .9)]; w = w[np.abs(w[:, 1] - e[1]) < .01]
    return n, dict(g=G, ring=b64(ring(a)), eye=r4([ev[:, 1].mean(), b]), wide=round(float(np.percentile(np.abs(w[:, 0]), 98) * 2), 4), top=round(float(q[:, 1].max()), 4))
def who(id):          # one character: the pictures of a head in its look
    av, look = HEADS[id][1:3]; a = avatar(av); mat = next(m for m in a['mats'] if kind_of(m) == HEAD); c, nm, h, info = head(a, look); S = c.shape[0]; sp = texture(av, mat, 'specular'); sp = np.zeros((S, S), 'f4') + .15 if sp is None else sp[..., :3].max(-1).astype('f4') / 255; h = cv2.resize(h, (S, S)); on = raster(a['U'][a['M'] == HEAD], S); c = bleed(c, on); v = cv2.GaussianBlur(cv2.resize(c, (S, S)), (0, 0), S / 500).max(-1); yy = np.mgrid[0:S, 0:S][0] / S; no = (h > .5) & (yy < marks(a)['mouth'][1]) if look.get('grey') else v < 95; no = cv2.morphologyEx(cv2.morphologyEx(no.astype('u1'), cv2.MORPH_CLOSE, np.ones((S // 110, S // 110), 'u1')), cv2.MORPH_OPEN, np.ones((S // 110, S // 110), 'u1')) > 0; b = np.where(~no, .56 + .42 * np.clip(cv2.resize(sp, (S, S)) * 1.6, 0, 1), .44 * np.clip(cv2.resize(sp, (S, S)) * 1.5, 0, 1)); nm = cv2.resize(nm, (S, S)); pk = np.dstack([bleed(nm[..., :2], on), bleed((b * 255).astype('u1')[..., None], on)]); webp(size(c, 1024), id + '_h', 84); webp(size(pk, 512), id + '_n', 80); o = {}
    for m in a['mats']:
        t = kind_of(m)
        if not (a['M'] == t).any() or t not in (HAIR, HGEAR): continue
        if t == HAIR: x, al = strands(av, m, look, info['hair'])
        else:
            g = gear(av, m)
            if g is None or not (a['M'][a['mat'] == a['mats'].index(m)] == t).any(): continue
            x = g[..., :3]; al = g[..., 3] if g.shape[2] > 3 else np.full(g.shape[:2], 255, 'u1')
        if (al > 100).any(): x = bleed(x, al > 100)
        n = 768 if t == HAIR else 512; webp(np.dstack([size(x, n), size(al, n)]), id + ('_hair' if t == HAIR else '_gear'), 80)
    return id, dict(k=a['k'], h=key(av), face=r4(facecolour(c, marks(a))), neck=r4(x if (x := neckcolour(a, c)) is not None else facecolour(c, marks(a))))
def wear(id):          # one outfit: a body without its head
    av = WEARS[id][1]; a = close(avatar(av)) if id == 'f08' else avatar(av); P, W, T, U, Nc, M, raw, J, E, H = (a[k] for k in 'P W T U Nc M raw J E H'.split()); A = np.clip(shown(a), 0, 1); m = M == BODY; G = {}; bm = next(x for x in a['mats'] if kind_of(x) == BODY); c0 = body(av, bm); c, mask, cols, sk, _ = dye(a, c0, dyes(av)); c, mask, sk = mend(id, c, mask, sk.astype('f4')); gr = areas(a)[1]; gr = np.where(gr == 0, 0, 1 if cols[1] is None else 2 if cols[0] is None else gr) if any(cols) else gr * 0; G['limbs'], v, bi, bw, _ = pack(f'b_{id}_limbs', P, Nc[m], U[m], W, T[m], A, gr)
    if (M == BGEAR).any(): G['tool'], *_ = pack(f'b_{id}_tool', P, Nc[M == BGEAR], U[M == BGEAR] - np.floor(U[M == BGEAR].mean(1, keepdims=True)), W, T[M == BGEAR], np.maximum(A, .8))
    Q = P.copy()
    for s in 'LR': g, on = fist(P, H, raw, s, a['tips'][s]); z = on > 1e-4; Q[z] = g[z]
    fg = sum(raw[b] for b in raw if 'Finger' in b); top = np.max(np.stack([raw[b] for b in raw if 'Finger' in b or b.endswith('Hand')], 1), 1); Q = smooth(Q, P, T, fg * np.clip((1 - top) * 2.2, 0, 1), 10); N1 = normals(Q, T, P); Mi = np.tile(np.eye(3), (len(BN), 1, 1)); Tr = np.zeros((len(BN), 3))
    for s, sx in (('L', 1), ('R', -1)):
        ax = un(E['pin' + s] - E['idx' + s])
        for ch in ([(q + s, x) for q, x in zip(('fa', 'fb', 'fc'), CURL)], [(q + s, x) for q, x in zip(('ta', 'tb'), TA)]):
            R, t = np.eye(3), np.zeros(3)
            for b, ang in ch: j = J[b]; r = rotk(ax, sx * ang); t = R @ (j - r @ j) + t; R = R @ r; Mi[N[b]] = R; Tr[N[b]] = t
    B = np.einsum('vk,vkij->vij', bw, Mi[bi]); t = np.einsum('vk,vki->vi', bw, Tr[bi]); rest = np.linalg.solve(B, (Q[v] - t)[..., None])[..., 0]; rn = un(np.linalg.solve(B, N1[v][..., None])[..., 0]); hand = (np.isin(bi, [N[q + s] for q in ('hand', 'fa', 'fb', 'fc', 'ta', 'tb') for s in 'LR']) & (bw > 0)).any(1); mv = hand & (np.abs(rest - P[v]).max(1) > 5e-5); ix = np.where(mv)[0]; dl = np.clip(np.round((rest - P[v])[ix] * 16000), -32000, 32000)
    open(f'{OUT}/b_{id}_fist.bin', 'wb').write(np.array([len(ix), 0], '<u2').tobytes() + ix.astype('<u2').tobytes() + dl.astype('<i2').tobytes() + np.round(rn[ix] * 127).astype('i1').tobytes())
    hm = next(x for x in a['mats'] if kind_of(x) == HEAD); hc = texture(av, hm); f = own_face(av); f = f if hc is None or (x := neckcolour(a, hc[..., :3])) is None else x; S = 1024; near = cv2.dilate((sk > .5).astype('u1'), np.ones((41, 41), 'u1')) > 0; sk = np.maximum(sk, cv2.morphologyEx((near & (size(mask.astype('f4'), S) < .3) & more(size(c0, S), sk) | (sk > .5)).astype('u1'), cv2.MORPH_CLOSE, np.ones((15, 15), 'u1')) * near) if av not in KEEPSKIN else sk
    nm = texture(av, bm, 'normal')[..., :3]; sp = texture(av, bm, 'specular'); S = 1024; sp = np.zeros((S, S), 'f4') if sp is None else size(sp[..., :3].max(-1).astype('f4') / 255, S); on = raster(U[m], S); b = np.where(sk > .5, .56 + .42 * np.clip(sp * 1.6, 0, 1), .44 * np.clip(sp * 1.5, 0, 1)); webp(np.dstack([size(c, S), (255 - 102 * size(mask.astype('f4'), S)).astype('u1')]), f'b_{id}_c', 82); webp(np.dstack([bleed(size(nm, S)[..., :2], on), bleed((b * 255).astype('u1')[..., None], on)]), f'b_{id}_n', 78)
    for x in a['mats']:
        if kind_of(x) == BGEAR and 'tool' in G and (g := gear(av, x)) is not None: webp(size(g[..., :3], 512) if g.shape[2] < 4 or g[..., 3].mean() < 30 else np.dstack([size(g[..., :3], 512), size(g[..., 3], 512)]), f'b_{id}_tool', 80)
    arm = W[:, [N['farmL'], N['ftwL']]].sum(1)[T].min(1) > .6; z = raster(U[m & arm], S); bare = float(sk[z].mean()) if z.any() else 0; sl = np.median(c[z & (sk < .5)], 0) / 255 if (z & (sk < .5)).any() else np.array([.5, .5, .5]); foot = P[W[:, N['footL']] + W[:, N['toeL']] > .8]
    return id, dict(k=a['k'], g=G, ring=b64(ring(a)), skin=r4(f if f is not None else lin(np.array([200, 150, 125]) / 255)), cols=cols, bare=int(bare > .5), sleeve=r4(sl), arm=int(np.median(gr[arm[m]])) if (arm & m).any() else 0, lap=.045 if id in LAP else 0)
LAP = {'m19', 'm15', 'd1', 'f06', 'f02', 'f11', 'f15', 'g03', 'f09', 'd3', 'party'}
if __name__ == '__main__':
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    f = OUT + '/people.json'; D = json.load(open(f)) if os.path.exists(f) else dict(shape={}, who={}, wear={}); D['rig'] = RIG; pick = set(sys.argv[1:]); H_ = [i for i in HEADS if not pick or i in pick]; W_ = [i for i in WEARS if not pick or i in pick]; cv2.setNumThreads(1)
    D['body'] = {k: dict(J={n: r4(v) for n, v in a['J'].items()}, E={n: r4(v) for n, v in a['E'].items()}) for k, a in (('m', avatar('Male_Adult_07')), ('f', avatar('Female_Adult_08')))}
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex:
        a = [ex.submit(headgeo, x) for x in sorted({HEADS[i][1] for i in H_})]; b = [ex.submit(who, i) for i in H_]; c = [ex.submit(wear, i) for i in W_]
        for L, t in ((a, 'shape'), (b, 'who'), (c, 'wear')):
            for x in L: n, o = x.result(); D[t][n] = o; print(t, n, flush=True); json.dump(D, open(f, 'w'), separators=(',', ':'))
    for t, L in (('who', HEADS), ('wear', WEARS), ('shape', {key(q[1]) for q in HEADS.values()})): D[t] = {k: v for k, v in D[t].items() if k in L}
    json.dump(D, open(f, 'w'), separators=(',', ':')); print('done', len(D['who']), 'characters', len(D['wear']), 'outfits', os.path.getsize(f))
