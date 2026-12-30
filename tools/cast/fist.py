"""A real fist for everybody one can play: every finger bent at its own joints, the thumb laid across them. The game's hands have one joint for all four fingers together,
so what is stored is how each point of the hand has to lie at rest for those joints to end up in exactly this fist: assets/cast/<name>_fist.bin (u16 count, then u16 point, i16 x 3 way, i8 x 3 normal of each).
usage: python fist.py [name ...]"""
import sys; from pack import *; from heads import PEOPLE
from scipy.spatial import cKDTree
CURL = (1.05, 1.35, .9); C, TH = 1.0, 1.0; TA = (.35, .55)      # as in hero.js: hand(..., curl, q, th)
D = json.load(open(OUTD + '/cast.json'))
def axis(a, b): return un(np.asarray(b, 'f8') - np.asarray(a, 'f8'))
def frame3(d, n): d = un(d); n = un(n - d * n.dot(d)); return np.stack([d, n, np.cross(d, n)], 1)      # along the bone, its back (nail), across
def fist(F, P, W, s):
    """the hand of the relaxed body closed to a fist"""
    J = {b: np.array(F.J[b + '____head']) for b in BN if b.endswith('.' + s)}; tail = lambda b: np.array(F.J[b + '____tail']); wr = J[f'wrist.{s}']
    f = axis(wr, J[f'finger3-1.{s}']); z = J[f'finger2-1.{s}'] - J[f'finger5-1.{s}']; z = un(z - f * z.dot(f)); n = np.cross(f, z); n *= np.sign(n.dot(tail(f'finger3-3.{s}') - J[f'finger3-1.{s}'])); L = np.linalg.norm(J[f'finger3-1.{s}'] - wr)      # f: along the back of the hand, z: to the thumb, n: out of the palm
    M = {}; at = lambda b, p: M[b][0] @ (p - J[b]) + M[b][1]
    for i, (mcp, pip, dip, lean, drop) in {2: (80, 103, 58, -.17, 0), 3: (81, 102, 60, -.03, 0), 4: (84, 102, 60, .11, 0), 5: (87, 100, 58, .27, 0)}.items():
        o = J[f'finger{i}-1.{s}']; a = 0
        for j, k in ((1, mcp), (2, pip), (3, dip)):
            b = f'finger{i}-{j}.{s}'; a += np.radians(k); e = J.get(f'finger{i}-{j + 1}.{s}'); e = tail(b) if e is None else e; v = e - J[b]; tw = lean * (1 if j == 1 else 1.0)
            d = un(np.cos(a) * f + np.sin(a) * n + z * tw * (np.sin(a) if j == 1 else -np.cos(a) * .6)); nail = -(-np.sin(a) * f + np.cos(a) * n); c0 = un(v); back0 = np.cross(z, c0); back0 *= np.sign(back0.dot(-n + (f if j > 1 else 0) * 1.0)); R_ = frame3(d, nail) @ frame3(c0, back0).T; M[b] = (R_, o); o = o + d * np.linalg.norm(v)
    # the thumb: out from the wrist, over the index, across the middle finger. Each: where to, where its nail looks (along f, out of the palm n, to the thumb's side z)
    v3 = lambda q: q[0] * f + q[1] * n + q[2] * z; o = J[f'finger1-1.{s}']
    for j, (d, nail) in enumerate(THUMB, 1):
        b = f'finger1-{j}.{s}'; e = J.get(f'finger1-{j + 1}.{s}'); e = tail(b) if e is None else e; v = e - J[b]; c0 = un(v); nail0 = nailof(P, W, b, J[b], c0, z, n); R_ = frame3(un(v3(d)), v3(nail)) @ frame3(c0, nail0).T; M[b] = (R_, o); o = o + un(v3(d)) * np.linalg.norm(v)
    Mi = np.tile(np.eye(3), (len(BN), 1, 1)); T = np.zeros((len(BN), 3))
    for b, (R_, o_) in M.items(): i = BN.index(b); Mi[i] = R_; T[i] = o_ - R_ @ J[b]
    G = np.einsum('vb,bij,vj->vi', W, Mi, P) + W @ T
    for i in range(2, 6):      # side by side the fingers press each other flat: no gaps
        for j in (1, 2, 3): b = f'finger{i}-{j}.{s}'; w = W[:, BN.index(b)]; c = M[b][1] @ z; G += (w * ((G - M[b][1]) @ z) * .13)[:, None] * z
    return G, M, (f, n, z, L)
THUMB = [((.88, .44, .24), (-.25, .30, .92)), ((.72, .57, -.42), (-.25, .72, .64)), ((.02, .06, -1.), (.28, .95, .12))]
def nailof(P, W, b, o, c, z, n): return un(z * .75 - n * .45)
def smooth(P, T, k, it, l=.5):      # folds where the skin is pressed together are rounded, only where k > 0
    _, inv = np.unique(np.round(P0_, 4), axis=0, return_inverse=True); inv = inv.ravel(); m = inv.max() + 1; Q = np.zeros((m, 3)); Q[inv] = P; K_ = np.zeros(m); K_[inv] = k; X = inv[T]; e = np.concatenate([X[:, [0, 1]], X[:, [1, 2]], X[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); c = np.bincount(e.ravel(), minlength=m)
    def lap(V): u = np.zeros((m, 3)); np.add.at(u, e[:, 0], V[e[:, 1]]); np.add.at(u, e[:, 1], V[e[:, 0]]); return u / np.maximum(c, 1)[:, None] - V
    R0 = np.zeros((m, 3)); R0[inv] = P0_; keep = lap(R0)
    for i in range(it): Q += (l if i % 2 == 0 else -l * 1.03) * lap(Q) * K_[:, None]
    return Q[inv]
def rotk(a, t): a = un(a); K_ = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K_ + (1 - np.cos(t)) * K_ @ K_
def person(name, dbg=False):
    global P0_
    k = PEOPLE[name]['k']; F = bodyof(k); fr = frame_(F); z = np.load(WK + f'p_{name}.npz'); P, W, T = z['limbs_P'].astype('f8'), z['limbs_W'].astype('f8'), z['limbs_T']; P0_ = P; Q = P.copy()
    for s in 'LR':
        H = [i for i, b in enumerate(BN) if b.endswith('.' + s) and b.startswith('finger')]; G, _, _ = fist(F, P, W, s); on = W[:, H].sum(1) > 1e-4; Q[on] = G[on]
    fing = W[:, [i for i, b in enumerate(BN) if b.startswith(('finger', 'metac'))]].sum(1); top = np.sort(W, 1)[:, -1]; Q = smooth(Q, T, fing * np.clip((1 - top) * 2.2, 0, 1), 14); N1 = smoothn(Q, T)
    # points of the game's file
    b = open(f'{OUTD}/{name}_limbs.bin', 'rb').read(); n = D['people'][name]['g']['limbs'][0]; p = np.frombuffer(b, '<i2', n * 4).reshape(-1, 4)[:, :3] / 16000; o = n * 8; nr = np.frombuffer(b, 'i1', n * 4, o).reshape(-1, 4)[:, :3] / 127; bi = np.frombuffer(b, 'u1', n * 4, o + n * 8).reshape(-1, 4); bw = np.frombuffer(b, 'u1', n * 4, o + n * 12).reshape(-1, 4) / 255
    use = np.unique(T); d, i = cKDTree(fr(P)[use]).query(p); i = use[i]; assert d.max() < 2e-4, d.max(); goal = fr(Q)[i]; gn = N1[i]; B = D['bodies'][k]; J, E = B['J'], B['E']; names = [r[0] for r in D['rig']]; Mi = np.tile(np.eye(3), (len(names), 1, 1)); Tr = np.zeros((len(names), 3))
    for s, sx in (('L', 1), ('R', -1)):
        ax = un(np.array(E['pin' + s]) - E['idx' + s]); R_, t = np.eye(3), np.zeros(3)
        def chain(L_):
            R_, t = np.eye(3), np.zeros(3)
            for b_, a in L_: j = np.array(J[b_]); r = rotk(ax, sx * a); t = R_ @ (j - r @ j) + t; R_ = R_ @ r; i_ = names.index(b_); Mi[i_] = R_; Tr[i_] = t
        chain([(q + s, C * c) for q, c in zip(('fa', 'fb', 'fc'), CURL)]); chain([(q + s, TH * c) for q, c in zip(('ta', 'tb'), TA)])
    A = np.einsum('vk,vkij->vij', bw, Mi[bi]); t = np.einsum('vk,vki->vi', bw, Tr[bi]); print(name, 'smallest det', np.linalg.det(A).min().round(2)); rest = np.linalg.solve(A, (goal - t)[..., None])[..., 0]; rn = un(np.linalg.solve(A, gn[..., None])[..., 0])
    hand = np.isin(bi, [names.index(q + s) for q in ('hand', 'fa', 'fb', 'fc', 'ta', 'tb') for s in 'LR']) & (bw > 0); mv = hand.any(1) & (np.abs(rest - p).max(1) > 5e-5); ix = np.where(mv)[0]; dl = np.round((rest - p)[ix] * 16000); print(len(ix), 'points, furthest', np.abs(dl).max() / 16000)
    raw = np.array([len(ix), 0], '<u2').tobytes() + ix.astype('<u2').tobytes() + dl.astype('<i2').tobytes() + np.round(rn[ix] * 127).astype('i1').tobytes(); open(f'{OUTD}/{name}_fist.bin', 'wb').write(raw); print(len(raw), 'bytes')
if __name__ == '__main__':
    for n in sys.argv[1:] or PEOPLE: person(n)
