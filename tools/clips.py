"""How everybody moves: takes from the CMU motion library (free for any use, mocap.cs.cmu.edu) turned onto the 19 bones of folk.py -> assets/clips.bin + clips.json
usage: SCRATCH=dir python clips.py      frames: 19 turns (parent space, int16) and the way of the hips (in hip heights, int16)."""
import sys, os, re, json; import numpy as np
S = os.environ['SCRATCH']; B = S + '/mocap/bvh/'
RIG = [('hips', None), ('spine', 'hips'), ('chest', 'spine'), ('neck', 'chest'), ('head', 'neck')]
for s in 'LR': RIG += [(f'uarm{s}', 'chest'), (f'farm{s}', f'uarm{s}'), (f'hand{s}', f'farm{s}'), (f'thigh{s}', 'hips'), (f'shin{s}', f'thigh{s}'), (f'foot{s}', f'shin{s}'), (f'toe{s}', f'foot{s}')]
RN = [r[0] for r in RIG]; PA = [RN.index(r[1]) if r[1] else -1 for r in RIG]
SRC = dict(hips='Hips', spine='LowerBack', chest='Spine1', neck='Neck1', head='Head')
for s, l in (('L', 'Left'), ('R', 'Right')): SRC.update({f'uarm{s}': l + 'Arm', f'farm{s}': l + 'ForeArm', f'hand{s}': l + 'Hand', f'thigh{s}': l + 'UpLeg', f'shin{s}': l + 'Leg', f'foot{s}': l + 'Foot', f'toe{s}': l + 'ToeBase'})
DIR = {'uarm': (.17, -.985, -.02), 'farm': (.06, -.985, .16), 'hand': (.06, -.985, .16), 'thigh': (.035, -.999, .02), 'shin': (.012, -.999, -.035)}
def rx(a, k):
    c, s = np.cos(a), np.sin(a); o = np.zeros(a.shape + (3, 3)); i, j = [(1, 2), (2, 0), (0, 1)][k]; o[..., k, k] = 1; o[..., i, i] = c; o[..., j, j] = c; o[..., i, j] = -s; o[..., j, i] = s; return o
def arc(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def load(f):
    t = open(B + f + '.bvh').read().split('MOTION'); st = []; J = {}; ch = []; cur = None
    for l in t[0].split('\n'):
        q = l.split()
        if not q: continue
        if q[0] in ('ROOT', 'JOINT'): J[q[1]] = dict(p=st[-1] if st else None, o=None, c=[]); cur = q[1]
        elif q[0] == 'End': cur = st[-1] + '_end'; J[cur] = dict(p=st[-1], o=None, c=[])
        elif q[0] == '{': st.append(cur)
        elif q[0] == '}': st.pop()
        elif q[0] == 'OFFSET': J[cur]['o'] = np.array([float(x) for x in q[1:4]])
        elif q[0] == 'CHANNELS': J[cur]['c'] = q[2:]; ch += [(cur, c) for c in q[2:]]
    L = t[1].strip().split('\n'); D = np.array([[float(x) for x in l.split()] for l in L[2:] if l.strip()]); D = D[1:]; G = {}; P = {}; n = len(D); i = 0
    for k, j in J.items():
        R = np.tile(np.eye(3), (n, 1, 1)); T = np.tile(j['o'], (n, 1))
        for c in j['c']:
            v = D[:, i]; i += 1
            if c.endswith('position'): T = T.copy(); T[:, 'XYZ'.index(c[0])] = v
            else: R = R @ rx(np.radians(v), 'XYZ'.index(c[0]))
        if j['p'] is None: G[k] = R; P[k] = T
        else: G[k] = G[j['p']] @ R; P[k] = P[j['p']] + np.einsum('nij,j->ni', G[j['p']], T[0])
    rest = {}
    for k, j in J.items(): rest[k] = j['o'] + (rest[j['p']] if j['p'] else 0)
    return G, P, rest
def bones(f):        # the turns of our bones in the world, and the hips over the ground in hip heights
    G, P, rest = load(f); A = {}; nx = dict(uarm='ForeArm', farm='Hand', hand='Hand_end', thigh='Leg', shin='Foot')
    for n in RN:
        k = n[:-1]
        if k in DIR and k != 'hand':
            s = 1 if n[-1] == 'L' else -1; l = 'Left' if s > 0 else 'Right'; a = np.array(DIR[k]) * [s, 1, 1]; b = rest[l + nx[k]] - rest[SRC[n]]; A[n] = arc(a, b)
        else: A[n] = np.eye(3)
    for s in 'LR':
        A['hand' + s] = A['farm' + s]; l = 'Left' if s == 'L' else 'Right'; d = rest[l + 'ToeBase'] - rest[l + 'Foot']; y = np.arctan2(d[0], d[2]) - np.radians(6) * (1 if s == 'L' else -1); A['foot' + s] = A['toe' + s] = rx(np.array(y), 1)
    W = np.stack([G[SRC[n]] @ A[n] for n in RN], 1); hip = rest['LeftUpLeg'][1] - rest['LeftToeBase'][1]; H = P['Hips'] / hip; toe = np.stack([P['LeftFoot'], P['RightFoot']], 1) / hip; return W, H, toe
def yaw(R): return np.unwrap(np.arctan2(R[:, 0, 2], R[:, 2, 2]))
def smooth(x, k):
    if k < 2: return x
    w = np.hanning(k + 2)[1:-1]; w /= w.sum(); p = np.pad(x, [(k // 2, k - 1 - k // 2)] + [(0, 0)] * (x.ndim - 1), 'edge'); return np.apply_along_axis(lambda v: np.convolve(v, w, 'valid'), 0, p)
def turn(W, H, toe, a):       # everything turned round the upright axis by -a (one angle per frame)
    R = rx(-a, 1); return R[:, None] @ W, np.einsum('nij,nj->ni', R, H), np.einsum('nij,nkj->nki', R, toe)
def quat(R):
    m = R; q = np.zeros(R.shape[:-2] + (4,)); K = np.zeros(R.shape[:-2] + (4, 4)); xx, yy, zz = m[..., 0, 0], m[..., 1, 1], m[..., 2, 2]; K[..., 0, 0] = xx - yy - zz; K[..., 1, 1] = yy - xx - zz; K[..., 2, 2] = zz - xx - yy; K[..., 3, 3] = xx + yy + zz; K[..., 0, 1] = K[..., 1, 0] = m[..., 0, 1] + m[..., 1, 0]; K[..., 0, 2] = K[..., 2, 0] = m[..., 0, 2] + m[..., 2, 0]; K[..., 1, 2] = K[..., 2, 1] = m[..., 1, 2] + m[..., 2, 1]; K[..., 0, 3] = K[..., 3, 0] = m[..., 2, 1] - m[..., 1, 2]; K[..., 1, 3] = K[..., 3, 1] = m[..., 0, 2] - m[..., 2, 0]; K[..., 2, 3] = K[..., 3, 2] = m[..., 1, 0] - m[..., 0, 1]
    w, v = np.linalg.eigh(K / 3); q = v[..., -1]; return q * np.where(q[..., 3:] < 0, -1, 1)
def cont(q):         # neighbouring frames on the same side
    q = q.copy()
    for i in range(1, len(q)): q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    return q
def local(W): return np.stack([W[:, i] if p < 0 else np.swapaxes(W[:, p], 1, 2) @ W[:, i] for i, p in enumerate(PA)], 1)
def close(q, H, e):  # the last e frames slide over into the beginning: q has e frames more than needed
    n = len(q) - e; o = q[:n].copy(); h = H[:n].copy(); k = np.linspace(0, 1, e + 2)[1:-1]; k = k * k * (3 - 2 * k)
    for i in range(e):       # start of the loop = what follows its end, fading into the real start
        a = q[n + i]; b = q[i]; b = b * np.where((a * b).sum(-1, keepdims=True) < 0, -1, 1); m = a * (1 - k[i]) + b * k[i]; o[i] = m / np.linalg.norm(m, axis=-1, keepdims=True); h[i] = H[n + i] * (1 - k[i]) + H[i] * k[i]
    return cont(o), h
def resample(q, H, n):
    m = len(q); t = np.arange(n) / n * m; i = np.floor(t).astype(int); f = (t - i)[:, None]; j = (i + 1) % m; a, b = q[i % m], q[j]; b = b * np.where((a * b).sum(-1, keepdims=True) < 0, -1, 1); o = a * (1 - f[..., None]) + b * f[..., None]; return cont(o / np.linalg.norm(o, axis=-1, keepdims=True)), H[i % m] * (1 - f) + H[j] * f
def walk(f, n=32, i0=0, i1=None, free=0, least=0):
    W, H, toe = bones(f); W, H, toe = W[i0:i1], H[i0:i1], toe[i0:i1]; v = np.gradient(smooth(H[:, [0, 2]], 61), axis=0) * 120; a = np.unwrap(np.arctan2(v[:, 0], v[:, 1])); sp = np.linalg.norm(v, axis=1); W, H, toe = turn(W, H, toe, smooth(a, 61))
    d = smooth(toe[:, 0, 2] - toe[:, 1, 2], 9); pk = [i for i in range(12, len(d) - 12) if d[i] == d[i - 12:i + 13].max() and d[i] > .3 * d.max()]; q = cont(quat(local(W))); best = None        # left foot furthest ahead: a step cycle begins
    for a0, b0 in (zip(pk[:-1], pk[1:]) if not free else ((i, i + m) for i in range(4, len(d) - 70, 2) for m in range(66, 120, 2))):
        e = 10
        if b0 - a0 < 50 or b0 - a0 > 220 or b0 + e >= len(q) or sp[a0:b0].min() < .4 * np.median(sp): continue
        c = np.abs(q[a0:a0 + e] - q[b0:b0 + e]).sum() + 40 * abs(np.diff(smooth(a, 61)[[a0, b0]])[0]) + 6 * sp[a0:b0].std()
        if sp[a0:b0].mean() * (b0 - a0) / 120 < least: continue
        if best is None or c < best[0]: best = (c, a0, b0)
    if best is None: raise SystemExit(f'{f}: no cycle in {pk}, {len(q)}')
    c, a0, b0 = best; e = 10; h = H[a0:b0 + e].copy(); st = (np.linalg.norm(np.diff(H[a0:b0, :][:, [0, 2]], axis=0).sum(0))) if 0 else sp[a0:b0].mean() * (b0 - a0) / 120; hh = h.copy(); t = np.arange(len(h))
    for k in (0, 2): s = (h[b0 - a0, k] - h[0, k]) / (b0 - a0); hh[:, k] = h[:, k] - h[0, k] - s * t
    q2, h2 = close(q[a0:b0 + e], hh, e); h2[:, [0, 2]] -= h2[:, [0, 2]].mean(0); q2, h2 = resample(q2, h2, n); r = -int(round(np.argmax(d[a0:b0]) / (b0 - a0) * n)); q2 = cont(np.roll(q2, r, 0)); h2 = np.roll(h2, r, 0); print(f'{f} cycle {a0}-{b0} of {len(q)}: {(b0 - a0) / 120:.2f}s stride {st:.2f} hips  err {c:.1f}'); return dict(q=q2, h=h2, T=(b0 - a0) / 120, stride=st)
def act(f, sec, fps=15, i0=0, i1=None, still=1, lo=None):       # a piece of a take whose end fits its beginning
    W, H, toe = bones(f); W, H, toe = W[i0:i1:4], H[i0:i1:4], toe[i0:i1:4]; R = 30; n = int(sec * R); e = 12; y = yaw(W[:, 0]); q = cont(quat(local(W))); best = None; n = min(n, len(q) - e - 1)
    for a0 in range(0, len(q) - n - e, 2):
        for m in range(max(20, int(n * .8)), n + 1, 3):
            s = slice(a0, a0 + m); c = np.abs(q[a0:a0 + e:3] - q[a0 + m:a0 + m + e:3]).sum() / 4 + 45 * np.ptp(H[s][:, [0, 2]], axis=0).max() * still + 3 * np.ptp(y[s]) * still + 6 * np.linalg.norm(H[a0] - H[a0 + m])
            if best is None or c < best[0]: best = (c, a0, m)
    c, a0, m = best; s = slice(a0, a0 + m + e); ym = np.full(m + e, y[s].mean()); W, H, _ = turn(W[s], H[s], toe[s], ym); H = H - [H[:, 0].mean(), 0, H[:, 2].mean()]; q2, h2 = close(cont(quat(local(W))), H, e); k = max(8, int(m / R * fps)); q2, h2 = resample(q2, h2, k); print(f'{f} {a0 * 4 + i0}+{m * 4} {m / R:.1f}s  moves {np.ptp(h2[:, [0, 2]], axis=0).max():.2f} err {c:.1f}', flush=True); return dict(q=q2, h=h2, T=m / R)
CL = dict(walk=lambda: walk('137_29'), lady=lambda: walk('137_24'), old=lambda: walk('137_33', least=.42), strong=lambda: walk('137_42'), casual=lambda: walk('113_25'), run=lambda: walk('16_35', 24, free=1), carry=lambda: walk('111_36'),
          idle=lambda: act('137_28', 7), idle_f=lambda: act('137_23', 7), idle_o=lambda: easy('137_41', 7, .42), idle_s=lambda: act('137_41', 4.6, i0=520, i1=1180), easy=lambda: easy('137_41', 7), easy_f=lambda: easy('137_23', 7, .24), stand=lambda: act('111_28', 7),
          talk_a=lambda: act('18_08', 9), talk_b=lambda: act('19_08', 9), teach=lambda: act('80_14', 8), phone=lambda: act('79_36', 3.6), phone2=lambda: act('80_25', 7), text=lambda: act('79_80', 6), laugh=lambda: act('13_14', 6),
          sweep=lambda: act('80_61', 4.5), hammer=lambda: act('62_07', 4), wrench=lambda: act('62_01', 5), dig=lambda: act('79_04', 4), signal=lambda: act('13_26', 7), rake=lambda: act('79_87', 4), paint=lambda: act('80_69', 6), shake=lambda: act('80_73', 5))
def easy(f, sec, bend=.16, **o):       # the stance and the breath of a take, but the arms simply hang
    r = act(f, sec, **o); q = r['q']; k = .86
    for s, x in (('L', 1), ('R', -1)):
        for n, ang, z in ((f'uarm{s}', bend * .35, .05 * x), (f'farm{s}', -bend, 0), (f'hand{s}', 0, 0)): i = RN.index(n); t = np.array([np.sin(ang / 2), 0, np.sin(z / 2), 1]); t /= np.linalg.norm(t); a = q[:, i]; a = a * np.where((a * t).sum(-1, keepdims=True) < 0, -1, 1); a = a * (1 - k) + t * k; q[:, i] = a / np.linalg.norm(a, axis=-1, keepdims=True)
    return dict(r, q=q)
# how upright: (lean of the chest, of the head: degrees, minus is forward), how much of the movement stays, how much of the head's turning
SET = dict(walk=(-3, -4, .8, .5), lady=(0, -3, .8, .4), old=(-24, -9, .6, .5), strong=(1, -3, .7, .35), casual=(-1, -4, .8, .4), run=(-13, -7, .8, .5), carry=(2, -5, .8, .4), idle=(-2, -3, .6, .4), idle_f=(0, -3, .5, .4), idle_o=(-15, -6, .7, .6), idle_s=(2, -2, .6, .4), easy=(1, -3, .7, .7), easy_f=(0, -3, .5, .4), stand=(0, -4, .7, .5),
           talk_a=(-3, -4, .6, .6), talk_b=(0, -4, .6, .6), teach=(0, -3, .7, .6), phone=(-3, -8, .6, .6), phone2=(-1, -7, .6, .6), text=(-4, -32, .7, .6), laugh=(-12, -8, .45, .3), signal=(0, -4, .6, .6), shake=(0, -5, .7, .7), hammer=(-26, -44, .8, .8), wrench=(-26, -46, .8, .8))
def mat(q): x, y, z, w = np.moveaxis(q, -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))
def posture(r, s):
    L = mat(r['q']); W = []; C, H_, NE, SP = (RN.index(x) for x in ('chest', 'head', 'neck', 'spine'))
    for i, p in enumerate(PA): W.append(L[:, i] if p < 0 else W[p] @ L[:, i])
    W = np.stack(W, 1); f = lambda R: (np.arcsin(np.clip(R[:, 1, 2], -1, 1)), np.unwrap(np.arctan2(R[:, 0, 2], R[:, 2, 2])))
    def lean(R, a, yw): Y = rx(yw, 1); return Y @ rx(-a, 0) @ np.swapaxes(Y, 1, 2) @ R          # lifts the look by a
    pc, yc = f(W[:, C]); d = np.radians(s[0]) + s[2] * (pc - pc.mean()) - pc; new = W.copy(); new[:, SP] = lean(W[:, SP], d * .5, yc); new[:, C] = lean(W[:, C], d, yc)
    for i in range(len(RN)):        # what hangs on the chest goes with it
        p = i
        while p >= 0 and p != C: p = PA[p]
        if p == C and i != C: new[:, i] = new[:, C] @ np.swapaxes(W[:, C], 1, 2) @ W[:, i]
    ph, yh = f(new[:, H_]); dy = yh - yc; dy = dy - 2 * np.pi * np.round(dy.mean() / 2 / np.pi); g = np.radians(s[1]) + s[2] * (ph - ph.mean()); y2 = yc + s[3] * (dy - dy.mean()); R = rx(y2 - yh, 1) @ lean(new[:, H_], g - ph, yh); a, b = new[:, NE], R; roll = np.arcsin(np.clip(R[:, 1, 0], -1, 1)); k = np.cos(np.clip(g, -1.2, 1.2)); ax = R[:, :, 2]; T = ax; c, sn = np.cos(-roll * .6), np.sin(-roll * .6); K = np.zeros((len(R), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -T[:, 2], T[:, 1], T[:, 2], -T[:, 0], -T[:, 1], T[:, 0]; R = (np.eye(3) + sn[:, None, None] * K + (1 - c)[:, None, None] * K @ K) @ R
    new[:, H_] = R; q = np.concatenate([quat(new[:, [C]]), quat(R)[:, None]], 1); q[:, 1] *= np.where((q[:, 0] * q[:, 1]).sum(-1, keepdims=True) < 0, -1, 1); m = q[:, 0] * .5 + q[:, 1] * .5; new[:, NE] = mat(m / np.linalg.norm(m, axis=-1, keepdims=True))
    return dict(r, q=cont(quat(local(new))))
def go(n): r = CL[n](); return posture(r, SET[n]) if n in SET else r
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    ns = sys.argv[1:] or list(CL)
    import multiprocessing as mp
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: out = dict(zip(ns, ex.map(go, ns)))
    np.savez(S + '/clips.npz', **{f'{n}_{k}': v for n, r in out.items() for k, v in r.items()})
    bin_ = []; M = {}; at = 0
    for n, r in out.items():
        q = np.clip(np.round(r['q'] * 32767), -32767, 32767).astype('<i2').reshape(len(r['q']), -1); h = np.clip(np.round(r['h'] * 16384), -32767, 32767).astype('<i2'); d = np.concatenate([q, h], 1); M[n] = dict(at=at, n=len(d), T=round(float(r['T']), 3), **({'stride': round(float(r['stride']), 3)} if 'stride' in r else {})); at += len(d); bin_.append(d)
    if not sys.argv[1:]: d = np.concatenate(bin_); d.tofile('../assets/clips.bin' if os.path.isdir('../assets') else 'assets/clips.bin'); json.dump(dict(rig=RIG, w=d.shape[1], clips=M), open('../assets/clips.json' if os.path.isdir('../assets') else 'assets/clips.json', 'w')); print(d.shape, d.nbytes)
