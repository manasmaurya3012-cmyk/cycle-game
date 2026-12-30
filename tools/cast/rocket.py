"""The avatars of the Microsoft Rocketbox library (MIT licence, see assets/people/LICENSE.txt): read, freed of signs and weapons, turned onto the game's bones, and given other
skin, hair and colours. All their men share one set of joints and all their women another, so any head fits any body of the same kind.
Used by rocketbox.py (the player) and rocketfolk.py (everybody else). SCRATCH keeps what has been read once. (needs bpy, numpy, scipy, opencv, pillow)"""
import os, json, hashlib, numpy as np, cv2
from PIL import Image
from scipy.ndimage import distance_transform_edt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets'); OUT = ROOT + '/cast'; K = 1.04; SCR = os.environ.get('SCRATCH', '/tmp') + '/rocket'; SRC = os.environ.get('ROCKETBOX', '')
RIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rig.json'))); BN = [r[0] for r in RIG]; N = {b: i for i, b in enumerate(BN)}
un = lambda v: np.asarray(v, 'f8') / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def rotk(a, t): a = un(a); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k
def bone_of(n):          # which bone of the game a bone of theirs is
    if n == 'Pelvis': return 'hips'
    if n == 'Spine': return 'spine'
    if n in ('Spine1', 'Spine2'): return 'chest'
    if n == 'Neck': return 'neck'
    if n[:2] in ('L ', 'R '):
        s, r = n[0], n[2:]
        if r.startswith('Finger'): f = r[6:]; j = 0 if len(f) == 1 else int(f[1]); return (('ta', 'tb', 'tb') if f[0] == '0' else ('fa', 'fb', 'fc'))[j] + s
        return dict(Clavicle='clav', UpperArm='uarm', Forearm='farm', Hand='hand', Thigh='thigh', Calf='shin', Foot='foot', Toe0='toe')[r] + s
    return 'head'
BODY, HEAD, HAIR, HGEAR, BGEAR = range(5)
def kind_of(m):          # what a material is; None: left out (weapons, lamps, masks)
    m = m.lower()
    for w, k in (('pistol', None), ('gun', None), ('knife', None), ('flashlight', None), ('mask', None), ('opacity', HAIR), ('head', HEAD), ('body', BODY), ('helmet', HGEAR), ('hat', HGEAR), ('keffiyeh', HGEAR), ('protection', HGEAR), ('glasses', HGEAR), ('tools', BGEAR), ('stetoskop', BGEAR), ('equ', BGEAR)):
        if w in m: return k
    return BODY
def folder(name): return next(f'{SRC}/{d}/{name}' for d in ('Adults', 'Professions') if os.path.isdir(f'{SRC}/{d}/{name}'))
def read(name):
    os.makedirs(SCR, exist_ok=True); f = f'{SCR}/{name}.npz'
    if os.path.exists(f): z = dict(np.load(f, allow_pickle=True)); return {k: (v.item() if v.dtype == object and v.shape == () else v) for k, v in z.items()}
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{folder(name)}/Export/{name}.fbx'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data; q = lambda v: np.array([v[0], v[2], -v[1]]) / K
    P = np.array([q(ob.matrix_world @ v.co) for v in me.vertices]); H = {b.name.replace('Bip01 ', ''): q(arm.matrix_world @ b.head_local) for b in arm.data.bones}; g = {x.index: x.name.replace('Bip01 ', '') for x in ob.vertex_groups}; names = [n for n in g.values()]; col = {n: i for i, n in enumerate(names)}; raw = np.zeros((len(P), len(names)), 'f4')
    for v in me.vertices:
        for x in v.groups: raw[v.index, col[g[x.group]]] = x.weight
    me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); M = np.array([t.material_index for t in me.loop_triangles]); uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]
    cn = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', cn); cn = un(cn.reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3()).T); cn = np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1); mats = [m.name for m in me.materials]
    d = dict(P=P, H=H, raw=raw, names=np.array(names), T=T, U=uv[L], Nc=cn[L], mats=np.array(mats), M=M, sex='f' if '_Female_' in name or name.startswith('Female') else 'm'); np.savez(f, **{k: (np.array(v, dtype=object) if isinstance(v, dict) else v) for k, v in d.items()}); return d
def joints(H):
    J = {}; q = lambda n: H[n].copy(); J['hips'] = (q('L Thigh') + q('R Thigh')) / 2 + [0, .008, .008]; J['spine'] = q('Spine'); J['chest'] = q('Spine1'); J['neck'] = q('Neck'); J['head'] = q('Head')
    for s in 'LR':
        J['clav' + s] = q(s + ' Clavicle'); J['uarm' + s] = q(s + ' UpperArm'); J['farm' + s] = q(s + ' Forearm'); J['hand' + s] = q(s + ' Hand'); J['ftw' + s] = J['farm' + s] * .5 + J['hand' + s] * .5
        for n, k in (('fa', ''), ('fb', '1'), ('fc', '2')): J[n + s] = np.mean([H[f'{s} Finger{i}{k}'] for i in range(1, 5)], 0)
        J['ta' + s] = q(s + ' Finger0'); J['tb' + s] = q(s + ' Finger01'); J['thigh' + s] = q(s + ' Thigh'); J['shin' + s] = q(s + ' Calf'); J['foot' + s] = q(s + ' Foot'); J['toe' + s] = q(s + ' Toe0'); J['toe' + s][1] = .042
    return J
LEAN = dict(m=.01462, f=-.03851)          # how far forward the neck stands over the hips on the figures the movements were made for (radians)
def avatar(name):
    """one avatar in the game's space: P points, W weights on BN, raw their own weights, T triangles, U, Nc, M (BODY, HEAD, HAIR, HGEAR, BGEAR, -1 left out), mat: material of every triangle, J, E, H, tips, REST"""
    d = read(name); H = {k: np.array(v) for k, v in d['H'].items()}; P = d['P'].copy(); Nc = d['Nc'].copy(); T = d['T']; raw = {n: d['raw'][:, i].astype('f8') for i, n in enumerate(d['names'])}; W = np.zeros((len(P), len(BN)))
    for n, w in raw.items(): W[:, N[bone_of(n)]] += w
    W /= W.sum(1, keepdims=True); mats = [str(m) for m in d['mats']]; kk = [kind_of(m) for m in mats]; M = np.array([-1 if kk[i] is None else kk[i] for i in d['M']]); J = joints(H); E = {}; REST = {}; tips = {}; k = str(d['sex'])
    for s in 'LR':          # finger ends: the furthest point of the last joint
        t = {}
        for i in range(5): b = H[f'{s} Finger{i}2']; e = un(b - H[f'{s} Finger{i}1']); w = raw.get(f'{s} Finger{i}2', np.zeros(len(P))) > .5; t[i] = b + e * (((P[w] - b) @ e).max() if w.any() else .02)
        tips[s] = t; E['tt' + s] = t[0]; E['tip' + s] = t[2]; E['idx' + s] = H[s + ' Finger1'].copy(); E['pin' + s] = H[s + ' Finger4'].copy()
    for s, x in (('L', 1), ('R', -1)):          # feet point nearly forwards, as in the recordings
        e = J['toe' + s] - J['foot' + s]; a = np.arctan2(e[0], e[2]) - x * .06; w = W[:, N['foot' + s]] + W[:, N['toe' + s]]; R = rotk([0, 1, 0], -a); o = J['foot' + s]; REST['foot' + s] = REST['toe' + s] = R; P += w[:, None] * ((P - o) @ R.T + o - P); wn = w[T]; Nc = Nc + wn[..., None] * (Nc @ R.T - Nc); J['toe' + s] = R @ (J['toe' + s] - o) + o
        ft = P[w > .6]; E['toeEnd' + s] = np.array([J['toe' + s][0], .037, (ft[:, 2].max() if len(ft) else J['toe' + s][2] + .1) - .035])
        a0, a1 = J['farm' + s], J['hand' + s]; t = ((P - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)); q = W[:, N['farm' + s]] * ss(.25, .85, t); W[:, N['ftw' + s]] += q; W[:, N['farm' + s]] -= q      # the forearm's twist: half of it, more towards the wrist
    # they stand leaning back a little: hips, chest and head come over each other, the head stays level
    a = LEAN[k] - np.arctan2(J['neck'][2] - J['hips'][2], J['neck'][1] - J['hips'][1]); Mi = np.tile(np.eye(3), (len(BN), 1, 1)); Tr = np.zeros((len(BN), 3)); par = dict(RIG); turn = dict(spine=a * .5, chest=a * .5, neck=-a * .5, head=-a * .5)
    for b in BN:
        if b == 'hips' or b[:-1] in ('thigh', 'shin', 'foot', 'toe'): continue
        p = N[par[b]]; R = rotk([1, 0, 0], turn.get(b, 0)); Mi[N[b]] = Mi[p] @ R; Tr[N[b]] = Mi[p] @ (J[b] - R @ J[b]) + Tr[p]
    REST.update({b: Mi[N[b]] for b in BN if b not in REST}); go = lambda b, v: Mi[N[b]] @ v + Tr[N[b]]; Wm = np.einsum('vb,bij->vij', W, Mi); P = np.einsum('vij,vj->vi', Wm, P) + W @ Tr; Nc = un(np.einsum('tcij,tcj->tci', Wm[T], Nc)); H = {n: go(bone_of(n), v) for n, v in H.items()}; tips = {s: {i: go('hand' + s, v) for i, v in t.items()} for s, t in tips.items()}; J = {n: go(n, v) for n, v in J.items()}; E = {n: go(('foot' if n.startswith('toe') else 'hand') + n[-1], v) for n, v in E.items()}
    E['crown'] = np.array([0, 1.75 if k == 'm' else 1.665, J['head'][2] + .02]); return dict(name=name, k=k, P=P, W=W, raw=raw, T=T, U=d['U'], Nc=Nc, M=M, mat=d['M'], mats=mats, J=J, E=E, H=H, tips=tips, REST=REST, eye={s: H[s + 'Eye'] for s in 'LR'})
def texture(name, mat, what='color'):
    d = folder(name) + '/Textures/'; q = dict(m172_equpiment='m172_equipment').get(mat, mat)
    for x in (q, q + '_opacity'):
        f = f'{d}{x}_{what}.tga'
        if os.path.exists(f):
            try: return np.asarray(Image.open(f)).copy()
            except OSError: return None          # one picture of the library is damaged
    return None
def raster(U, n, w=None):
    a = np.zeros((n, w or n), 'u1'); s = np.array([w or n, n]); [cv2.fillPoly(a, [np.round(t * s * 16).astype('i4')], 1, shift=4) for t in U]; return a > 0
def bleed(c, on):        # colours run on over the edge of the pieces, so that small pictures of it have no dark seams
    i = distance_transform_edt(~on, return_distances=False, return_indices=True); return c[i[0], i[1]]
def normals(Q, T, P0=None):
    _, inv = np.unique(np.round(Q if P0 is None else P0, 5), axis=0, return_inverse=True); inv = inv.ravel(); X = inv[T]; fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); a = np.zeros((inv.max() + 1, 3)); [np.add.at(a, X[:, i], fn) for i in range(3)]; return un(a)[inv]
def shade(P, Nv, T, only=None):            # how much of the sky each point sees: 48 rays
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    tr = BVHTree.FromPolygons(P.tolist(), T.tolist()); i = np.arange(48) + .5; ph = np.arccos(1 - i / 48); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); o = np.ones(len(P))
    for v in np.unique(T) if only is None else only: n = Nv[v]; a = un(np.cross(n, [.31, .9, .2])); b = np.cross(n, a); q = D[:, :1] * a + D[:, 1:2] * b + D[:, 2:] * n; p = Vector(P[v] + n * .002); h = [tr.ray_cast(p, Vector(e), .35)[3] for e in q]; o[v] = np.mean([1 if x is None else min(1, x / .35) ** .5 for x in h])
    return o
# ---- necks: where a body's cloth ends and the head's skin begins, as [height, distance from the middle of the neck] for 72 directions
def ring(a):
    inv = np.unique(np.round(a['P'], 4), axis=0, return_inverse=True)[1].ravel(); X = inv[a['T'][a['M'] == HEAD]]; Y = set(inv[a['T'][a['M'] == BODY]].ravel()); e = np.sort(np.concatenate([X[:, [0, 1]], X[:, [1, 2]], X[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); b = u[c == 1]; top = a['J']['head'][1]; pos = np.zeros((inv.max() + 1, 3)); pos[inv] = a['P']; q = np.array([x for x in b if x[0] in Y and x[1] in Y]); b = q if len(q) > 7 else b[(pos[b][..., 1].max(1) < top - .04)]; o = a['J']['neck']; S = []
    for x in b:
        for t in np.linspace(0, 1, 9): q = pos[x[0]] * (1 - t) + pos[x[1]] * t; S.append([np.arctan2(q[0] - o[0], q[2] - o[2]), q[1], np.hypot(q[0] - o[0], q[2] - o[2])])
    S = np.array(S); S = S[S[:, 1] < top + .03]; R = np.zeros((72, 2))
    for i in range(72): d = np.abs((S[:, 0] - (i * np.pi / 36 - np.pi) + np.pi) % (2 * np.pi) - np.pi); w = np.exp(-(d / .06) ** 2) + 1e-9; m = d < d.min() + .10; R[i] = [np.average(S[m, 1], weights=w[m]), np.average(S[m, 2], weights=w[m])]
    return R
def onto(P, J, A, B):         # a neck that ended at ring A ends at ring B (a little below it, under the cloth). P: points of the head's skin
    o = J['neck']; th = np.arctan2(P[:, 0] - o[0], P[:, 2] - o[2]); f = (th + np.pi) / (np.pi / 36); i = np.floor(f).astype(int); f = (f - i)[:, None]; at = lambda R: R[i % 72] * (1 - f) + R[(i + 1) % 72] * f; a, b = at(A), at(B); r = np.hypot(P[:, 0] - o[0], P[:, 2] - o[2]); top = J['head'][1] + .012; w = np.clip((top - P[:, 1]) / np.maximum(top - a[:, 0], .02), 0, 1.4); Q = P.copy(); y = P[:, 1]; Q[:, 1] = y + w * (b[:, 0] - .014 - a[:, 0]); s = ss(.25, 1, w); r2 = r + s * (b[:, 1] - .0015 - a[:, 1]); k = np.where(r > 1e-4, r2 / np.maximum(r, 1e-4), 1); Q[:, 0] = o[0] + (P[:, 0] - o[0]) * k; Q[:, 2] = o[2] + (P[:, 2] - o[2]) * k; return Q
