"""The crowd: every kind of rockcfg.py in three levels of detail. assets/folk/<k>.bin (near and middle shape) + <k>.webp are fetched when somebody of that kind comes near; assets/folk.bin + folk.webp hold everybody's far shape.
usage: SCRATCH=dir ROCKETBOX=.../Assets/Avatars python rocketfolk.py [numbers of kinds]      (needs numpy, scipy, opencv, pillow, bpy (mathutils), meshoptimizer)
vertex: int16 xyz (1/14000 m) + colour group, int8 normal + light, uint16 uv, uint8 3 bones + 0, uint8 3 weights + 0. The mask of the dye is in the see-through channel: 1 none, .6 full"""
import bpy, sys, struct, meshoptimizer as mo
import ctypes; from meshoptimizer._loader import lib; _u, _f, _z = ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t; lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]; lib.meshopt_simplifyWithAttributes.restype = _z
from rockpaint import *
from rockcfg import *
AS = ROOT; TW, TH = 1024, 640; TILES = dict(body=(0, 0, 640), head=(640, 0, 384), hair=(640, 384, 256), hg=(896, 384, 128), bg=(896, 512, 128)); FW, FH, FC = 192, 120, 10
CB = ['hips', 'spine', 'chest', 'neck', 'head'] + [b + s for s in 'LR' for b in ('uarm', 'farm', 'hand')] + [b + s for s in 'LR' for b in ('thigh', 'shin', 'foot', 'toe')]
RIG19 = json.load(open(AS + '/folk.json'))['rig']; CN = [r[0] for r in RIG19]; assert set(CN) == set(CB)
TO = {b: [(b, 1)] for b in CN}; [TO.update({'clav' + s: [('chest', 1)], 'ftw' + s: [('farm' + s, .5), ('hand' + s, .5)], **{x + s: [('hand' + s, 1)] for x in ('fa', 'fb', 'fc', 'ta', 'tb')}}) for s in 'LR']
S19 = np.zeros((len(BN), 19)); [S19.__setitem__((N[b], CN.index(c)), w) for b, L in TO.items() for c, w in L]
def curl(a):          # hands at rest are a little closed
    P, W, J, E = a['P'].copy(), a['W'], a['J'], a['E']
    for s in 'LR':
        ax = un(E['pin' + s] - E['idx' + s]); d = un(J['fb' + s] - J['fa' + s]); inw = np.array([-1 if s == 'L' else 1, -.6, 0.]); sg = 1 if np.cross(ax, d) @ inw > 0 else -1; ch = [('fa', .26), ('fb', .36), ('fc', .26)]; M = np.eye(3); t = np.zeros(3); D = np.zeros_like(P)
        for b, an in ch: R = rotk(ax, sg * an); o = J[b + s]; M2 = M @ R; t = M @ (o - R @ o) + t; M = M2; D += W[:, [N[b + s]]] * (P @ M.T + t - P)
        P = P + D
    return P
def parts(a, X, T):          # pieces that hang together
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([X[T][:, [0, 1]], X[T][:, [1, 2]]]); n = X.max() + 1; return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][X[T[:, 0]]]
def inside(a, m):          # teeth and tongue: pieces of the head behind the lips
    X = np.unique(np.round(a['P'], 5), axis=0, return_inverse=True)[1].ravel(); T = a['T'][m]; c = parts(a, X, T); H = a['H']; lip = (H['MUpperLip'] + H['MBottomLip']) / 2 if 'MUpperLip' in H else None; ey = (a['raw']['LEye'] + a['raw']['REye'])[T].min(1) > .9; o = np.zeros(len(T), bool)
    for q in np.unique(c):
        w = c == q; ce = a['P'][T[w]].reshape(-1, 3); g = ce.mean(0)
        if w.sum() < 900 and not ey[w].any() and np.abs(ce[:, 0]).max() < .035 and abs(g[1] - lip[1]) < .035 and g[2] < lip[2] + .004: o[w] = 1
    return o
def group(U, T, Nc, P, W, A, g):          # one list of points for a piece: position, picture, normal
    v = T.ravel(); k = np.concatenate([np.round(P[v], 6), np.round(U.reshape(-1, 2), 5), np.round(Nc.reshape(-1, 3) * 6)], 1); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); g3 = np.repeat(g, 3); return dict(p=P[v[i]], u=U.reshape(-1, 2)[i], n=Nc.reshape(-1, 3)[i], w=W[v[i]], ao=A[v[i]], g=g3[i], i=inv.reshape(-1, 3))
def simp(m, n, uw=1., nw=.35, lock=None, sloppy=False):
    I = m['i'].astype('u4').ravel()
    if len(I) // 3 <= n: return m
    P = m['p'].astype('f4').copy(order='C'); A = np.concatenate([m['u'] * uw, m['n'] * nw, (m['g'][:, None] == [1, 2]) * .4, m['w'] * .15], 1).astype('f4'); D = np.zeros(len(I), 'u4'); k = mo.simplify_with_attributes(D, I, P, A.copy(order='C'), np.ones(A.shape[1], 'f4'), target_index_count=n * 3, target_error=10., options=0, vertex_lock=lock)
    if sloppy and k > n * 3 * 1.2:          # too many small pieces to keep them all in one: a coarser way
        for er in (.02, .04, .08, .15):
            E = np.zeros(len(I), 'u4'); k2 = mo.simplify_with_attributes(E, I, P, A.copy(order='C'), np.ones(A.shape[1], 'f4'), target_index_count=n * 3, target_error=er, options=mo.SIMPLIFY_PRUNE)
            if n * 2.4 < k2 < k: D, k = E, k2
        for f in () if k <= n * 3 * 1.5 else (1.1, 1.4, 1.8, 2.4):
            E = np.zeros(len(I), 'u4'); k2 = mo.simplify_sloppy(E, I, P, target_index_count=int(n * f) * 3, target_error=10.)
            if k2 > n * 1.5: D, k = E, k2; break
    return dict(m, i=D[:k].reshape(-1, 3).astype(int))
def thin(m, n):          # the far body: joined to one skin first, so that arms and legs keep their shape however few triangles are left (Blender's collapse)
    from scipy.spatial import cKDTree as KD; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
    _, f, inv = np.unique(np.round(m['p'], 5), axis=0, return_index=True, return_inverse=True); T = inv.ravel()[m['i']]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T = T[ok]; I = m['i'][ok]; P = m['p'][f]; a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    c = CC(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 0]], np.r_[T[:, 1], T[:, 2]])), shape=(len(P),) * 2))[1][T[:, 0]]; s = np.bincount(c, a) / a.sum(); k = s[c] > .008; T, I = T[k], I[k]          # buttons and the like are not seen from there
    _, k = np.unique(np.sort(T, 1), axis=0, return_index=True); T, I = T[k], I[k]; me = bpy.data.meshes.new('t'); me.from_pydata(P.tolist(), [], T.tolist()); uv = me.uv_layers.new(name='u'); uv.data.foreach_set('uv', m['u'][I].ravel().astype('f4')); me.polygons.foreach_set('material_index', m['g'][I[:, 0]].astype('i4')); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = n / len(T); d.use_collapse_triangulate = True; bpy.context.view_layer.update(); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); N_ = len(e.polygons); v = np.zeros(N_ * 3, 'i4'); e.loops.foreach_get('vertex_index', v); co = np.zeros(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', co); co = co.reshape(-1, 3); u = np.zeros(N_ * 6, 'f4'); e.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); g = np.zeros(N_, 'i4'); e.polygons.foreach_get('material_index', g)
    bpy.data.objects.remove(ob); d, q = KD(m['p']).query(co, k=6); w = 1 / (d + .004); w /= w.sum(1, keepdims=True); mixd = lambda x: (x[q] * w.reshape(*w.shape, *[1] * (x.ndim - 1))).sum(1); g3 = np.repeat(g, 3); K_, i, inv = np.unique(np.concatenate([v[:, None], np.round(u * 400), g3[:, None]], 1), axis=0, return_index=True, return_inverse=True); vi = v[i]
    return dict(p=co[vi], u=u[i], n=un(mixd(m['n']))[vi], w=mixd(m['w'])[vi], ao=mixd(m['ao'])[vi], g=g3[i], i=inv.reshape(-1, 3))
def join(L):
    o = {}; at = 0; I = []
    for m in L: u, inv = np.unique(m['i'].ravel(), return_inverse=True); I.append(inv.reshape(-1, 3) + at); at += len(u); [o.setdefault(k, []).append(m[k][u]) for k in 'pungw'] ; o.setdefault('ao', []).append(m['ao'][u])
    o = {k: np.concatenate(v) for k, v in o.items()}; I = np.concatenate(I).astype('u4'); D = np.zeros(I.size, 'u4'); mo.optimize_vertex_cache(D, I.ravel().copy(), I.size, len(o['p'])); I = D.reshape(-1, 3); _, f = np.unique(I.ravel(), return_index=True); od = I.ravel()[np.sort(f)]; re = np.zeros(len(o['p']), int); re[od] = np.arange(len(od)); o = {k: v[od] for k, v in o.items()}; o['i'] = re[I]; return o
def pack(m, uv=None):
    n = len(m['p']); w = m['w']; a = np.argsort(-w, 1)[:, :3]; ww = np.take_along_axis(w, a, 1); ww /= ww.sum(1, keepdims=True); q = np.round(ww * 255).astype(int); q[:, 0] += 255 - q.sum(1); p = np.zeros((n, 4), '<i2'); p[:, :3] = np.round(m['p'] * 14000); p[:, 3] = m['g']; nn = np.zeros((n, 4), 'i1'); nn[:, :3] = np.round(m['n'] * 127); nn[:, 3] = np.round(m['ao'] * 127); b = np.zeros((n, 4), 'u1'); b[:, :3] = a; W = np.zeros((n, 4), 'u1'); W[:, :3] = q
    i = m['i'].astype('<u2').tobytes(); return p.tobytes() + nn.tobytes() + np.round(np.clip(m['u'] if uv is None else uv, 0, 1) * 65535).astype('<u2').tobytes() + b.tobytes() + W.tobytes() + i + b'\0' * (-len(i) % 4)
def facecolour(c, mk):
    S = c.shape[0]; e = (mk['eyeL'] + mk['eyeR']) / 2; L = [(e * .45 + mk['mouth'] * .55) + [x, 0] for x in (-.075, .075)] + [e + [0, -.09]]; return np.median(np.concatenate([lin(c[int(y * S) - S // 50:int(y * S) + S // 50, int(x * S) - S // 50:int(x * S) + S // 50].reshape(-1, 3) / 255.) for x, y in L]), 0)
FACE = {}
def own_face(name):          # colour of the face an avatar came with
    if name not in FACE:
        a = avatar(name); mat = next(m for m in a['mats'] if kind_of(m) == HEAD); c = texture(name, mat); FACE[name] = None if c is None else facecolour(c[..., :3], marks(a))
    return FACE[name]
def rest(J):          # how the bones of these bodies stand, against the pose the movements were made for: arms down, legs straight. gives that pose's joints and the turn of every bone
    dirs = {}; R = {}; P = {}
    for s, x in (('L', 1), ('R', -1)): dirs.update({'uarm' + s: ('farm', (.17 * x, -.985, -.02)), 'farm' + s: ('hand', (.06 * x, -.985, .16)), 'hand' + s: ('fb', (.06 * x, -.985, .16)), 'thigh' + s: ('shin', (.035 * x, -.999, .02)), 'shin' + s: ('foot', (.012 * x, -.999, -.035))})
    def q(a, b): a, b = un(a), un(b); v = np.array([*np.cross(a, b), 1 + a @ b]); return v / np.linalg.norm(v)
    for b, p in RIG19:
        if p is None: P[b] = J[b].copy()
        elif p in dirs and dirs[p][0] == b[:-1]: P[b] = P[p] + un(dirs[p][1]) * np.linalg.norm(J[b] - J[p])
        else: P[b] = P[p] + J[b] - J[p]
        R[b] = q(J[dirs[b][0] + b[-1]] - J[b], dirs[b][1]) if b in dirs else np.array([0, 0, 0, 1.])
    return P, R
def tile(im, name, c, al):
    x, y, s = TILES[name]; c = cv2.resize(c, (s, s), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (s, s), interpolation=cv2.INTER_AREA); im[y:y + s, x:x + s, :3] = c; im[y:y + s, x:x + s, 3] = al
def cut(name, mat, look, hr):          # hair, glasses: colour runs on where nothing is seen
    c, al = strands(name, mat, look, hr); on = al > 90; return (bleed(c, on) if on.any() else c), al
def one(k):
    id, hn, bn, look, role, age = KINDS[k]; A, B = avatar(hn), avatar(bn); assert A['k'] == B['k'], id; im = np.zeros((TH, TW, 4), 'u1'); im[..., 3] = 255; L = {}
    # --- the body and its cloth
    bm = next(m for m in B['mats'] if kind_of(m) == BODY); c = body(bn, bm)
    if look.get('police'): c = police(c)
    c, mask, cols, sk, _ = dye(B, c, dyes(bn)); hm = next(m for m in A['mats'] if kind_of(m) == HEAD); hc, _, hh, info = head(A, look); fa = facecolour(hc, marks(A)); fb = own_face(bn); na, bh = neckcolour(A, hc), texture(bn, next(m for m in B['mats'] if kind_of(m) == HEAD)); nb = None if bh is None else neckcolour(B, bh[..., :3]); fa, fb = (na, nb) if na is not None and nb is not None else (fa, fb)          # the skin of the hands follows the neck: that is where head and body meet
    if fb is None: fb = lin(np.array([200, 150, 125]) / 255)
    f = fa / fb
    if hn != bn or np.abs(f - 1).max() > .04: c = tan(c, sk, np.clip(f, .15, 4))
    tile(im, 'body', c, (255 - 102 * mask).astype('u1')); PB = curl(B); WB = B['W'] @ S19; WA = A['W'] @ S19; P0 = A['P']; skin = A['W'][:, [N['neck'], N['chest'], N['clavL'], N['clavR']]].sum(1); PA = P0.copy()
    if hn != bn: v = np.unique(A['T'][A['M'] == HEAD]); PA[v] = onto(P0[v], A['J'], ring(A), ring(B))
    # --- light: everything together
    TA = A['T'][(A['M'] == HEAD) | (A['M'] == HAIR) | (A['M'] == HGEAR)]; TB = B['T'][(B['M'] == BODY) | (B['M'] == BGEAR)]; P = np.concatenate([PB, PA]); TT = np.concatenate([TB, TA + len(PB)]); ao = np.clip(shade(P, normals(P, TT), TT), 0, 1) ** .8; aB, aA = ao[:len(PB)], ao[len(PB):].copy(); hv = np.unique(A['T'][A['M'] == HAIR]); aA[hv] = .55 + .45 * aA[hv]; wrap = lambda u: u - np.floor(u.mean(1, keepdims=True))
    def piece(a, P, W, AO, kind, tl, g=None):
        m = a['M'] == kind
        if kind == HEAD: q = np.where(m)[0]; m = np.zeros(len(m), bool); m[q[~inside(a, a['M'] == HEAD)]] = 1
        if not m.any(): return
        if kind == HAIR: o = a['J']['head'] + [0, .085, .01]; d = un(a['P'][a['T'][m]] - o); n = a['Nc'][m]; n = n * np.where((n * d).sum(-1, keepdims=True) < 0, -1, 1); a['Nc'][m] = un(n * .45 + d * .75)          # hair is lit as one round shape
        x, y, s = TILES[tl]; U = np.clip(wrap(a['U'][m]), .001, .999); L[tl] = group(U, a['T'][m], a['Nc'][m], P, W, AO, np.zeros(m.sum(), int) if g is None else g); L[tl]['u'] = (L[tl]['u'] * s + [x, y]) / [TW, TH]
    _, gr = areas(B); piece(B, PB, WB, aB, BODY, 'body', np.where(gr == 0, 0, 1 if cols[1] is None else 2 if cols[0] is None else gr) if any(cols) else gr * 0); piece(A, PA, WA, aA, HEAD, 'head'); piece(A, PA, WA, aA, HAIR, 'hair'); tile(im, 'head', hc, np.full(hc.shape[:2], 255, 'u1'))
    for t in (HAIR, HGEAR):
        for m in A['mats']:
            if kind_of(m) == t and (A['M'] == t).any():
                if t == HAIR: tile(im, 'hair', *cut(hn, m, look, info['hair']))
                elif (g := gear(hn, m)) is not None and (A['M'][A['mat'] == A['mats'].index(m)] == t).any(): al = g[..., 3] if g.shape[2] > 3 else np.full(g.shape[:2], 255, 'u1'); tile(im, 'hg', bleed(g[..., :3], al > 90) if (al > 90).any() else g[..., :3], al)
    piece(A, PA, WA, aA, HGEAR, 'hg')
    for m in B['mats']:
        if kind_of(m) == BGEAR and (B['M'] == BGEAR).any() and (g := gear(bn, m)) is not None: tile(im, 'bg', g[..., :3], g[..., 3] if g.shape[2] > 3 and g[..., 3].mean() > 30 else np.full(g.shape[:2], 255, 'u1'))
    piece(B, PB, WB, aB, BGEAR, 'bg'); im[..., 3] = np.where(im[..., 3] < 12, 0, im[..., 3]); shown = lambda D: [D[t] for t in ('body', 'head', 'hair', 'hg', 'bg') if t in D and len(D[t]['i'])]
    near = join(shown({t: simp(m, dict(body=3000, head=1750, hair=800, hg=380, bg=420)[t], 1.2 if t == 'head' else .8) for t, m in L.items()})); mid = join(shown({t: simp(m, dict(body=860, head=480, hair=240, hg=150, bg=90)[t], .5, .25) for t, m in L.items()})); far = join(shown({t: thin(m, 250) if t == 'body' else simp(m, dict(head=84, hair=56, hg=24)[t], .12, .10, sloppy=True) for t, m in L.items() if t != 'bg'}))
    # nothing white where a small picture runs over an edge
    os.makedirs(AS + '/folk', exist_ok=True); a, b = pack(near), pack(mid); open(f'{AS}/folk/{k}.bin', 'wb').write(struct.pack('<4I', len(near['p']), near['i'].size, len(mid['p']), mid['i'].size) + a + b); Image.fromarray(im).save(f'{AS}/folk/{k}.webp', quality=80, alpha_quality=85, method=6)
    pm = im.astype('f4') / 255; cm = pm[..., 3:]; vis = np.ones_like(cm); vis[384:, 640:896] = cm[384:, 640:896]; pm[..., :3] *= vis; sm = np.concatenate([cv2.resize(pm, (FW, FH), interpolation=cv2.INTER_AREA), cv2.resize(vis, (FW, FH), interpolation=cv2.INTER_AREA)[..., None]], 2); sm[..., :3] /= np.maximum(sm[..., 4:], .02); hx = slice(384 * FW // TW, FW); sm[72:, 120:, 3] = np.clip(sm[72:, 120:, 3] * 1.2, 0, 1)
    J19 = {b: B['J'][b] for b in CN}; J19['hand'] = 0; j, r = rest(B['J']); h = max(near['p'][:, 1].max(), 1.5); print(k, id, len(near['i']), len(mid['i']), len(far['i']), len(a) + len(b), os.path.getsize(f'{AS}/folk/{k}.webp'), flush=True)
    return dict(k=k, sole=soles(near), far=far, sm=(np.clip(sm[..., :4], 0, 1) * 255).astype('u1'), id=id, sex=B['k'], face=hn, role=role, age=age, pal=palette(k, bn, cols, look), h=round(float(h), 3), J=j, R=r, B={b: B['J'][b] for b in CN})
def soles(m):          # the edges of the shoes: no toe goes into the ground when a foot tilts. [bone, x, y, z]
    o = []; P = m['p']; b = m['w'].argmax(1)
    for n in ('footL', 'footR', 'toeL', 'toeR'):
        i = np.where((b == CN.index(n)) & (P[:, 1] < .035))[0]
        if len(i): o += [[CN.index(n), *[round(float(x), 3) for x in P[j]]] for j in sorted({int(i[np.argmax(P[i, 0] * np.cos(a * 1.0472 + .52) + P[i, 2] * np.sin(a * 1.0472 + .52) - P[i, 1] * 1.5)]) for a in range(6)})]
    return o
def police(c):          # the same jacket for the police
    S = c.shape[0]; from PIL import ImageDraw, ImageFont
    c = fix(c, [('fill', .39, .21, .60, .30), ('fill', .36, .455, .45, .495)]); im = Image.fromarray(c)
    for x, y, h, rot in ((.495, .253, .040, 180), (.405, .475, .012, 0)): t = Image.new('L', (S, S // 4), 0); d = ImageDraw.Draw(t); d.text((S // 2, S // 8), 'POLICE', fill=255, font=ImageFont.load_default(int(h * S * 1.35)), anchor='mm', stroke_width=max(1, int(h * S / 22))); t = t.rotate(rot); im.paste(Image.new('RGB', t.size, (214, 218, 222)), (int(x * S - S // 2), int(y * S - S // 8)), t)
    return np.asarray(im).copy()
if __name__ == '__main__':
    import multiprocessing as mp, pickle
    from concurrent.futures import ProcessPoolExecutor
    pick = [int(x) if x.isdigit() else next(i for i, q in enumerate(KINDS) if q[0] == x) for x in sys.argv[1:]] or range(len(KINDS)); C = SCR + '/crowd'; os.makedirs(C, exist_ok=True); cv2.setNumThreads(1)
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(one, pick): pickle.dump(r, open(f'{C}/{r["k"]}.pkl', 'wb'))
    if len(sys.argv) > 1 and '--all' not in os.environ.get('PUT', ''): sys.exit()
    R = [pickle.load(open(f'{C}/{k}.pkl', 'rb')) for k in range(len(KINDS))]; rows = -(-len(R) // FC); im = np.zeros((rows * FH, FC * FW, 4), 'u1'); blob = b''; K_ = []; rd = lambda J: {a: [round(float(x), 4) for x in b] for a, b in J.items()}; rigs = {}
    for r in R:
        k = r['k']; assert r['id'] == KINDS[k][0]; x, y = k % FC * FW, k // FC * FH; im[y:y + FH, x:x + FW] = r['sm']; m = r['far']; uv = (np.clip(m['u'] * [FW, FH], .5, [FW - .5, FH - .5]) + [x, y]) / [im.shape[1], im.shape[0]]; b = pack(m, uv); rigs.setdefault(r['sex'], dict(J=rd(r['J']), B=rd(r['B']), R=rd({q: v for q, v in r['R'].items() if abs(v[3]) < .99999}))); K_.append(dict(id=r['id'], x=r['sex'], f=r['face'], r=r['role'], a=r['age'], h=r['h'], pal=r['pal'], s=r['sole'], far=[len(blob), len(m['p']), m['i'].size])); blob += b
    L = lambda f: [i for i, r in enumerate(R) if f(r)]; js = lambda v: json.dumps(v, separators=(', ', ': '))
    open(ROOT + '/../src/kinds.js', 'w').write('// Who is who among the figures of the crowd (assets/folk*). Written by tools/cast/rocketfolk.py from tools/cast/rockcfg.py: do not change by hand\nconst K = ' + js([r['id'] for r in R]) + ';\nexport const ID = Object.fromEntries(K.map((n, i) => [n, i])), NV = ' + str(NV) + ', FACE = ' + js([sorted({r['face'] for r in R}).index(r['face']) for r in R]) + ';\nexport const ' + ', '.join(f'{n} = {js(L(lambda r: r["role"] == v))}' for n, v in (('TOWN', 'town'), ('WORK', 'work'), ('COPS', 'cop'), ('GUARD', 'guard'), ('PILOT', 'pilot'), ('CABIN', 'cabin'), ('SHOP', 'shop'), ('MEDIC', 'medic'), ('FOOT', 'foot'), ('CRIC', 'cric'))) + ';\nexport const WOMEN = new Set(' + js(L(lambda r: r['sex'] == 'f')) + '), OLD = new Set(' + js(L(lambda r: r['age'] == 'o')) + '), HEAVY = new Set(' + js(L(lambda r: r['id'] in HEAVY)) + '), GOWN = new Set(' + js(L(lambda r: KINDS[r['k']][2] in ('Male_Adult_19', 'Male_Adult_21', 'Female_Adult_10', 'Female_Adult_06', 'Female_Adult_15', 'Female_Adult_02', 'Business_Female_03'))) + ');\n')
    open(AS + '/folk.bin', 'wb').write(blob); Image.fromarray(im).save(AS + '/folk.webp', quality=84, method=6); json.dump(dict(rig=RIG19, rigs=rigs, tile=[FC, rows], kinds=K_), open(AS + '/folk.json', 'w'), separators=(',', ':')); print('all', len(K_), len(blob), os.path.getsize(AS + '/folk.webp'), os.path.getsize(AS + '/folk.json'), im.shape)
