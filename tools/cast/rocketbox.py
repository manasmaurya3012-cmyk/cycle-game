"""One man and one woman of the Microsoft Rocketbox avatar library (MIT licence, see assets/cast/LICENSE-Rocketbox.txt) on the game's own bones, small enough for a phone.
What they need is put beside the wardrobe: assets/cast/rbm_* and rbf_*, and rb.json (joints, sizes). It is only fetched when somebody switches them on.
usage: python rocketbox.py <folder of Assets/Avatars/Adults> [m f]        (needs bpy, numpy, scipy, opencv, pillow)"""
import sys, os, json, numpy as np, bpy, cv2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'cast'); K = 1.04
WHO = dict(m=('Male_Adult_07', 'm013'), f=('Female_Adult_08', 'f008'))
RIG = [r for r in json.load(open(OUT + '/cast.json'))['rig']]; BN = [r[0] for r in RIG]; N = {b: i for i, b in enumerate(BN)}
un = lambda v: np.asarray(v, 'f8') / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def rotk(a, t): a = un(a); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k
def bone_of(n):          # which bone of the game a bone of theirs is
    n = n.replace('Bip01 ', '')
    if n in ('Pelvis',): return 'hips'
    if n == 'Spine': return 'spine'
    if n in ('Spine1', 'Spine2'): return 'chest'
    if n == 'Neck': return 'neck'
    if n[:2] in ('L ', 'R '):
        s, r = n[0], n[2:]
        if r.startswith('Finger'): f = r[6:]; j = len(f) - 1 if len(f) < 3 else 2; j = 0 if len(f) == 1 else int(f[1]); return (('ta', 'tb', 'tb') if f[0] == '0' else ('fa', 'fb', 'fc'))[j] + s
        return dict(Clavicle='clav', UpperArm='uarm', Forearm='farm', Hand='hand', Thigh='thigh', Calf='shin', Foot='foot', Toe0='toe')[r] + s
    return 'head'
def load(folder, name):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{folder}/{name}/Export/{name}.fbx'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data; f = lambda v: np.array([v[0], v[2], -v[1]]) / K
    P = np.array([f(ob.matrix_world @ v.co) for v in me.vertices]); H = {b.name.replace('Bip01 ', ''): f(arm.matrix_world @ b.head_local) for b in arm.data.bones}; g = {x.index: x.name for x in ob.vertex_groups}; W = np.zeros((len(P), len(BN))); F = {}; raw = {}
    for v in me.vertices:
        for q in v.groups: b = g[q.group]; W[v.index, N[bone_of(b)]] += q.weight; raw.setdefault(b.replace('Bip01 ', ''), np.zeros(len(P)))[v.index] = q.weight
    W /= W.sum(1, keepdims=True); me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); M = np.array([t.material_index for t in me.loop_triangles]); uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]
    cn = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); R = np.array(ob.matrix_world.to_3x3()); cn = un(cn @ R.T); cn = np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1); return P, H, W, T, uv[L], cn[L], M, raw
def joints(H, P):
    J = {}; q = lambda n: H[n].copy()
    J['hips'] = (q('L Thigh') + q('R Thigh')) / 2 + [0, .008, .008]; J['spine'] = q('Spine'); J['chest'] = q('Spine1'); J['neck'] = q('Neck'); J['head'] = q('Head')
    for s in 'LR':
        J['clav' + s] = q(s + ' Clavicle'); J['uarm' + s] = q(s + ' UpperArm'); J['farm' + s] = q(s + ' Forearm'); J['hand' + s] = q(s + ' Hand'); J['ftw' + s] = J['farm' + s] * .5 + J['hand' + s] * .5
        for n, k in (('fa', ''), ('fb', '1'), ('fc', '2')): J[n + s] = np.mean([H[f'{s} Finger{i}{k}'] for i in range(1, 5)], 0)
        J['ta' + s] = q(s + ' Finger0'); J['tb' + s] = q(s + ' Finger01'); J['thigh' + s] = q(s + ' Thigh'); J['shin' + s] = q(s + ' Calf'); J['foot' + s] = q(s + ' Foot'); J['toe' + s] = q(s + ' Toe0'); J['toe' + s][1] = .042
    return J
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
def normals(Q, P0, T):
    _, inv = np.unique(np.round(P0, 5), axis=0, return_inverse=True); inv = inv.ravel(); X = inv[T]; fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); a = np.zeros((inv.max() + 1, 3)); [np.add.at(a, X[:, i], fn) for i in range(3)]; return un(a)[inv]
def shade(P, Nv, T, who):            # how much of the sky each point sees: 48 rays
    tr = BVHTree.FromPolygons(P.tolist(), T.tolist()); i = np.arange(48) + .5; ph = np.arccos(1 - i / 48); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); o = np.ones(len(P))
    for v in np.unique(T): n = Nv[v]; a = un(np.cross(n, [.31, .9, .2])); b = np.cross(n, a); q = D[:, :1] * a + D[:, 1:2] * b + D[:, 2:] * n; p = Vector(P[v] + n * .002); h = [tr.ray_cast(p, Vector(d), .35)[3] for d in q]; o[v] = np.mean([1 if x is None else min(1, x / .35) ** .5 for x in h])
    return o
def pack(path, P, Nc, U, W, T, A, F=None):       # the game's own form (pack.py): one point for each place, direction and picture spot
    i = T.ravel(); key = np.concatenate([np.round(P[i], 5), np.round(U.reshape(-1, 2), 5), np.round(Nc.reshape(-1, 3), 2)], 1); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = i[f]; T2 = inv.reshape(-1, 3); T2 = T2[(T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])]; m = len(v)
    w = W[v]; o = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, o, 1); ww /= ww.sum(1, keepdims=True); q = np.round(ww * 255).astype(int); q[:, 0] += 255 - q.sum(1); n = Nc.reshape(-1, 3)[f]
    raw = np.concatenate([np.round(P[v] * 16000), np.round(np.clip(A[v], 0, 1) * 32767)[:, None]], 1).astype('<i2').tobytes() + np.concatenate([np.round(n * 127), np.zeros((m, 1))], 1).astype('i1').tobytes() + U.reshape(-1, 2)[f].astype('<f2').tobytes() + o.astype('u1').tobytes() + q.astype('u1').tobytes()
    open(f'{OUT}/{path}.bin', 'wb').write(raw + T2.astype('<u2').tobytes()); assert m < 65536; print(path, m, 'points', len(T2), 'triangles'); return [m, len(T2) * 3, 0], v, o, q / 255, n
def webp(a, f, q): Image.fromarray(a).save(f'{OUT}/{f}.webp', 'WEBP', quality=q, method=6, exact=True)
def bleed(c, on):        # colours run on over the edge of the pieces, so that small pictures of it have no dark seams
    from scipy.ndimage import distance_transform_edt as d; i = d(~on, return_distances=False, return_indices=True); return c[i[0], i[1]]
def raster(U, T, n, m):
    a = np.zeros((n, n), 'u1'); [cv2.fillPoly(a, [np.round(t * n * 16).astype('i4')], 1, shift=4) for t in U[m]]; return a > 0
def person(folder, k):
    REST = {}; name, tx = WHO[k]; P, H, W, T, U, Nc, M, raw = load(folder, name); J = joints(H, P); me = 'rb' + k; E = {}; tips = {}
    for s in 'LR':          # finger ends: the furthest point of the last joint
        t = {}
        for i in range(5): b = H[f'{s} Finger{i}2']; d = un(b - H[f'{s} Finger{i}1']); w = raw[f'{s} Finger{i}2'] > .5; t[i] = b + d * ((P[w] - b) @ d).max() if w.any() else b + d * .02
        tips[s] = t; E['tt' + s] = t[0]; E['tip' + s] = t[2]; E['idx' + s] = H[s + ' Finger1'].copy(); E['pin' + s] = H[s + ' Finger4'].copy()
    # feet point nearly forwards, as in the recordings
    for s, x in (('L', 1), ('R', -1)):
        d = J['toe' + s] - J['foot' + s]; a = np.arctan2(d[0], d[2]) - x * .06; w = W[:, N['foot' + s]] + W[:, N['toe' + s]]; R = rotk([0, 1, 0], -a); o = J['foot' + s]; REST['foot' + s] = REST['toe' + s] = R; P += w[:, None] * ((P - o) @ R.T + o - P); wn = w[T]; Nc = Nc + wn[..., None] * (Nc @ R.T - Nc); J['toe' + s] = R @ (J['toe' + s] - o) + o; print(s, 'foot turned', round(np.degrees(a), 1))
        ft = P[w > .6]; E['toeEnd' + s] = np.array([J['toe' + s][0], .037, ft[:, 2].max() - .035])
        # the forearm's twist: half of it, more towards the wrist
        a0, a1 = J['farm' + s], J['hand' + s]; t = ((P - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)); q = W[:, N['farm' + s]] * ss(.25, .85, t); W[:, N['ftw' + s]] += q; W[:, N['farm' + s]] -= q
    # they stand leaning back a little: hips, chest and head come over each other as on the game's other people, the head stays level
    old = json.load(open(OUT + '/cast.json'))['bodies'][k]['J']; lean = lambda j: np.arctan2(j['neck'][2] - j['hips'][2], j['neck'][1] - j['hips'][1]); a = lean(old) - lean(J); print('upright by', round(np.degrees(a), 1)); X = [1, 0, 0]; Mi = np.tile(np.eye(3), (len(BN), 1, 1)); Tr = np.zeros((len(BN), 3)); par_ = dict(RIG); turn = dict(spine=a * .5, chest=a * .5, neck=-a * .5, head=-a * .5)
    for b in BN:
        if b in ('hips',) or b[:-1] in ('thigh', 'shin', 'foot', 'toe'): continue
        p = N[par_[b]]; R = rotk(X, turn.get(b, 0)); Mi[N[b]] = Mi[p] @ R; Tr[N[b]] = Mi[p] @ (J[b] - R @ J[b]) + Tr[p]
    REST.update({b: Mi[N[b]] for b in BN if b not in REST}); go = lambda b, v: Mi[N[b]] @ v + Tr[N[b]]; Wm = np.einsum('vb,bij->vij', W, Mi); P = np.einsum('vij,vj->vi', Wm, P) + W @ Tr; Nc = un(np.einsum('tcij,tcj->tci', Wm[T], Nc)); H = {n: go(bone_of(n), v) for n, v in H.items()}; tips = {s: {i: go('hand' + s, v) for i, v in t.items()} for s, t in tips.items()}; J = {n: go(n, v) for n, v in J.items()}; E = {n: go(('foot' if n.startswith('toe') else 'hand') + n[-1], v) for n, v in E.items()}
    y0 = sole = float(P[:, 1].min()); print(k, 'sole', y0, 'height', (P[:, 1].max() - y0) * K); P[:, 1] -= y0
    for d in (J, E): 
        for n in d: d[n] = d[n] - [0, y0, 0]
    H = {n: v - [0, y0, 0] for n, v in H.items()}; tips = {s: {i: v - [0, y0, 0] for i, v in t.items()} for s, t in tips.items()}; E['crown'] = np.array([0, P[:, 1].max(), J['head'][2] + .02])
    Nv = normals(P, P, T); A = shade(P, Nv, T[M < 2], k); eye = {s: H[s + 'Eye'] for s in 'LR'}
    # hair is lit as one round body, not card by card
    c = np.array([0, eye['L'][1] + .01, J['head'][2] + .03]); q = P[T] - c; q[..., 1] = q[..., 1] * .55 + .035; h_ = M == 2; Nc[h_] = un(.35 * Nc[h_] * np.sign((Nc[h_] * q[h_]).sum(-1, keepdims=True)) + un(q[h_]))
    # ---- parts
    ew = raw['LEye'] + raw['REye']; fe = (M == 1) & (ew[T].min(1) > .9); hw = W[:, N['head']]; hd = (M == 1) & ~fe & (hw[T].max(1) > .25); nk = (M == 1) & ~fe & ~hd
    # what lies in front of the eyes on the see-through picture are the lashes; the rest is hair
    par = np.arange(len(P)); 
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for t in T[M == 2]: a, b, c = map(find, t); par[b] = par[a]; par[find(c)] = find(a)
    root = np.array([find(t[0]) for t in T[M == 2]]); ls = np.zeros(len(T), bool); hair = np.where(M == 2)[0]
    for r in np.unique(root):
        ix = hair[root == r]; q = P[np.unique(T[ix])]
        if min(np.linalg.norm(q - e, axis=1).max() for e in eye.values()) < .045: ls[ix] = True
    G = {}; parts = dict(limbs=M == 0, neck=nk, head=hd, eyes=fe, hair=(M == 2) & ~ls, lash=ls)
    A[:] = np.clip(A, 0, 1); keep = {}
    hA = np.clip(.25 + ss(J['head'][1] - .10, J['head'][1] + .14, P[:, 1]), 0, 1)
    for n, m in parts.items():
        if m.any(): G[n], *keep[n] = pack(f'{me}_{n}', P, Nc[m], U[m], W, T[m], hA if n == 'hair' else A)
    # ---- the fist
    Q = P.copy()
    for s in 'LR': g, on = fist(P, H, raw, s, tips[s]); z = on > 1e-4; Q[z] = g[z]
    fg = sum(raw[b] for b in raw if 'Finger' in b); top = np.max(np.stack([raw[b] for b in raw if 'Finger' in b or b.endswith('Hand')], 1), 1); Q = smooth(Q, P, T, fg * np.clip((1 - top) * 2.2, 0, 1), 10); N1 = normals(Q, P, T); v, bi, bw, n0 = keep['limbs']; Mi = np.tile(np.eye(3), (len(BN), 1, 1)); Tr = np.zeros((len(BN), 3))
    for s, sx in (('L', 1), ('R', -1)):
        ax = un(E['pin' + s] - E['idx' + s])
        for ch in ([(q + s, c) for q, c in zip(('fa', 'fb', 'fc'), CURL)], [(q + s, c) for q, c in zip(('ta', 'tb'), TA)]):
            R, t = np.eye(3), np.zeros(3)
            for b, a in ch: j = J[b]; r = rotk(ax, sx * a); t = R @ (j - r @ j) + t; R = R @ r; Mi[N[b]] = R; Tr[N[b]] = t
    B = np.einsum('vk,vkij->vij', bw, Mi[bi]); t = np.einsum('vk,vki->vi', bw, Tr[bi]); print('smallest det', np.linalg.det(B).min().round(2)); rest = np.linalg.solve(B, (Q[v] - t)[..., None])[..., 0]; rn = un(np.linalg.solve(B, N1[v][..., None])[..., 0]); hand = (np.isin(bi, [N[q + s] for q in ('hand', 'fa', 'fb', 'fc', 'ta', 'tb') for s in 'LR']) & (bw > 0)).any(1); mv = hand & (np.abs(rest - P[v]).max(1) > 5e-5); ix = np.where(mv)[0]; dl = np.round((rest - P[v])[ix] * 16000)
    open(f'{OUT}/{me}_fist.bin', 'wb').write(np.array([len(ix), 0], '<u2').tobytes() + ix.astype('<u2').tobytes() + dl.astype('<i2').tobytes() + np.round(rn[ix] * 127).astype('i1').tobytes()); print('fist', len(ix), 'points, furthest', np.abs(dl).max() / 16000)
    # ---- pictures: colour; folds in red and green with shine in blue (from .5 up: skin)
    tex = lambda q: np.asarray(Image.open(f'{folder}/{name}/Textures/{tx}_{q}.tga')); size = lambda a, n: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA)
    for q, mi, nc, nn, qc in (('body', 0, 1024, 1024, 84), ('head', 1, 1024, 512, 88)):
        c, nm, sp = tex(q + '_color')[..., :3].copy(), tex(q + '_normal')[..., :3], tex(q + '_specular')[..., :3].max(-1).astype('f4') / 255; S = c.shape[0]; on = raster(U, T, S, M == mi)
        if k == 'f' and q == 'body':      # no signs on the shirt: the crest is painted over with the cloth beside it
            y0, y1, x0, x1 = (int(v * S) for v in (.475, .625, .42, .585)); b = c[y0:y1, x0:x1]; dy = int(.165 * S); src = c[y0 + dy:y1 + dy, x0:x1].astype('f4'); far = cv2.GaussianBlur(c.astype('f4'), (0, 0), S * .03); hh, ww = b.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; w = np.minimum(np.minimum(yy, hh - 1 - yy), np.minimum(xx, ww - 1 - xx)); w = ss(0, S * .012, w)[..., None]; det = src - cv2.GaussianBlur(src, (0, 0), S * .01); rim = np.concatenate([c[y0 - 12:y0, x0:x1].reshape(-1, 3), c[y0:y1, x0 - 12:x0].reshape(-1, 3), c[y0:y1, x1:x1 + 12].reshape(-1, 3)]); base = np.median(rim, 0); lo = np.linspace(c[y0 - 16:y0, x0:x1].mean((0, 1)), c[y1:y1 + 16, x0:x1].mean((0, 1)), hh)[:, None]; c[y0:y1, x0:x1] = np.clip((lo + det) * w + b * (1 - w), 0, 255)
        h = cv2.cvtColor(cv2.GaussianBlur(c, (0, 0), 3), cv2.COLOR_RGB2HSV).astype('f4'); skin = np.ones(sp.shape, 'f4')
        if mi == 0: hnd = [N[b + s] for s in 'LR' for b in ('hand', 'fa', 'fb', 'fc', 'ta', 'tb', 'farm', 'ftw', 'uarm')]; tw = W[:, hnd].sum(1)[T].min(1) > .5; a = raster(U, T, S, (M == 0) & tw); skin = (a & (h[..., 0] < 20) & (h[..., 1] > 55) & (h[..., 1] < 185) & (h[..., 2] > 120)).astype('u1'); skin = cv2.morphologyEx(cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((25, 25), 'u1')), cv2.MORPH_OPEN, np.ones((15, 15), 'u1')).astype('f4')
        else: skin = (h[..., 2] > 95).astype('f4')          # hair painted on the head is no skin
        c = bleed(c, on); b = np.where(skin > .5, .56 + .42 * np.clip(sp * 1.6, 0, 1), .44 * np.clip(sp * 1.5, 0, 1)); pk = np.dstack([bleed(nm[..., :2], on), bleed((b * 255).astype('u1')[..., None], on)]); webp(size(c, nc), f'{me}_{q[0]}', qc); webp(size(pk, nn), me + ('_bn' if q == 'body' else '_n'), 84)
    a = tex('opacity_color'); al = a[..., 3]; c = bleed(a[..., :3], al > 100); webp(np.dstack([size(c, 1024), size(al, 1024)]), f'{me}_hair', 84)
    r = lambda v: [round(float(x), 4) for x in v]; h = P[(hw > .9) & (P[:, 1] > eye['L'][1] - .01) & (P[:, 1] < eye['L'][1] + .01)]
    return dict(k=k, g=G, J={n: r(v) for n, v in J.items()}, E={n: r(v) for n, v in E.items()}, eye=r((eye['L'] + eye['R']) / 2), ipd=round(float(eye['L'][0] - eye['R'][0]), 4), wide=round(float(np.abs(h[:, 0]).max() * 2), 4), src=name, rest={b: [round(float(x), 5) for x in m.ravel()] for b, m in REST.items() if np.abs(m - np.eye(3)).max() > 1e-4}, y0=round(sole, 5))
def fits(D):          # how much bigger, and from where to where, shades and caps of the wardrobe are moved to sit on these heads: [size, eyes' height and bridge of the nose on the old head, the same on the new one]
    C = json.load(open(OUT + '/cast.json'))['people']; pts = lambda f, n: np.frombuffer(open(f'{OUT}/{f}.bin', 'rb').read(), '<i2', n * 4).reshape(-1, 4)[:, :3] / 16000
    def look(n, g): e = pts(n + '_eyes', g['eyes'][0]).mean(0); h = pts(n + '_head', g['head'][0]); b = h[(np.abs(h[:, 0]) < .008) & (np.abs(h[:, 1] - e[1]) < .012)][:, 2].max(); return [round(float(e[1]), 4), round(float(b), 4)]
    for k, o, a, c in (('m', 'arjun', 1.06, 1.12), ('f', 'riya', 1.05, 1.12)): q = look(o, C[o]['g']) + look('rb' + k, D['rb' + k]['g']); D['rb' + k]['fit'] = dict(glasses=[a] + q, cap=[c] + q)
if __name__ == '__main__':
    f = OUT + '/rb.json'; D = json.load(open(f)) if os.path.exists(f) else {}
    for k in sys.argv[2:] or 'mf': D['rb' + k] = person(sys.argv[1], k)
    fits(D); json.dump(D, open(f, 'w'), separators=(',', ':'), sort_keys=True); print(sum(os.path.getsize(f'{OUT}/{x}') for x in os.listdir(OUT) if x.startswith('rb')) // 1024, 'KB')
