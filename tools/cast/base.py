"""The two bodies everything in the wardrobe is cut for (a man's, a woman's), in a relaxed pose: arms a little away from the body, elbows and fingers slightly bent.
Units: decimetres, y up, z to the front. MakeHuman base mesh and targets (CC0)."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
os.environ.setdefault('SCRATCH', '/tmp/cast')
import folk; from folk import *
OUTD = os.path.join(H, '..', '..', 'assets', 'cast'); WK = SCRATCH + '/cast/'; os.makedirs(WK, exist_ok=True); os.makedirs(OUTD, exist_ok=True)
BODY = dict(m=dict(sex='male', race={'caucasian': .8, 'african': .2}, muscle=.60, weight=.40, height=.50, more={'torso/torso-scale-horiz-decr': .95}), f=dict(sex='female', race={'caucasian': .8, 'asian': .2}, muscle=.50, weight=.36, height=.55, more={'torso/torso-scale-horiz-decr': .2}))
# ---- bones: as the crowd's, plus collarbones, a twist in the forearm and fingers (the index apart from the others)
end = lambda s: [b for b in BN if b.endswith('.' + s)]
HR = [('hips', None, 'pelvis.L', ['root', 'pelvis.L', 'pelvis.R', 'spine05']), ('spine', 'hips', 'spine04', ['spine04', 'spine03']), ('chest', 'spine', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R']), ('neck', 'chest', 'neck01', ['neck01', 'neck02']), ('head', 'neck', 'neck03', None)]
for s in 'LR':
    f = lambda *n: [f'finger{a}-{b}.{s}' for a in range(2, 6) for b in n]
    HR += [(f'clav{s}', 'chest', f'clavicle.{s}', [f'clavicle.{s}', f'shoulder01.{s}']), (f'uarm{s}', f'clav{s}', f'upperarm01.{s}', [f'upperarm01.{s}', f'upperarm02.{s}']), (f'farm{s}', f'uarm{s}', f'lowerarm01.{s}', [f'lowerarm01.{s}']), (f'ftw{s}', f'farm{s}', f'lowerarm02.{s}', [f'lowerarm02.{s}']),
           (f'hand{s}', f'farm{s}', f'wrist.{s}', [f'wrist.{s}'] + [b for b in end(s) if b.startswith('metac')]), (f'fa{s}', f'hand{s}', f'finger3-1.{s}', f(1)), (f'fb{s}', f'fa{s}', f'finger3-2.{s}', f(2)), (f'fc{s}', f'fb{s}', f'finger3-3.{s}', f(3)), (f'ta{s}', f'hand{s}', f'finger1-1.{s}', [f'finger1-1.{s}']), (f'tb{s}', f'ta{s}', f'finger1-2.{s}', [f'finger1-2.{s}', f'finger1-3.{s}']),
           (f'thigh{s}', 'hips', f'upperleg01.{s}', [f'upperleg01.{s}', f'upperleg02.{s}']), (f'shin{s}', f'thigh{s}', f'lowerleg01.{s}', [f'lowerleg01.{s}', f'lowerleg02.{s}']), (f'foot{s}', f'shin{s}', f'foot.{s}', [f'foot.{s}']), (f'toe{s}', f'foot{s}', f'toe3-1.{s}', [b for b in end(s) if b.startswith('toe')])]
HN = [r[0] for r in HR]; RH = np.zeros((len(BN), len(HR)))
for i, r in enumerate(HR):
    for b in (r[3] or []): RH[BN.index(b), i] = 1
RH[RH.sum(1) == 0, HN.index('head')] = 1
def shape2(c, prop=1.):
    """like folk.shape, with full 'ideal' proportions"""
    p = shape(dict(c, face={})); 
    for r in (c['race'] if isinstance(c['race'], dict) else {c['race']: 1}).items(): pass
    m, w = c['muscle'], c['weight']; mw = dict(minmuscle=max(0, 1 - 2 * m), averagemuscle=1 - abs(2 * m - 1), maxmuscle=max(0, 2 * m - 1)); ww = dict(minweight=max(0, 1 - 2 * w), averageweight=1 - abs(2 * w - 1), maxweight=max(0, 2 * w - 1))
    for a, x in mw.items():
        for b, y in ww.items(): target(f"macrodetails/proportions/{c['sex']}-young-{a}-{b}-idealproportions", x * y * (prop - .6), p)
    for t, w in c.get('more', {}).items(): target(t, w, p)
    return p
def relaxed(J, down=23, elbow=17, curl=.55):
    """rotations that bring the arms down and let the fingers fall"""
    r = {}; HD = lambda b, e='head': J[BD[b][e]]
    for s, x in (('L', 1), ('R', -1)):
        r[f'clavicle.{s}'] = rot([0, 0, 1], -x * 5); a = HD(f'lowerarm01.{s}') - HD(f'upperarm01.{s}'); a0 = np.degrees(np.arctan2(abs(a[0]), -a[1])); q = rot([0, 0, 1], -x * (a0 - 5 - down)); r[f'upperarm01.{s}'] = q; P = q @ rot([0, 0, 1], -x * 5)
        a = P @ (HD(f'lowerarm01.{s}') - HD(f'upperarm01.{s}')); b = P @ (HD(f'wrist.{s}') - HD(f'lowerarm01.{s}')); u = np.array([a[0] * .55, a[1], a[2] * .3]); u /= np.linalg.norm(u); want = rot([1, 0, 0], -elbow) @ u; q = arc(b, want); r[f'lowerarm01.{s}'] = P.T @ q @ P
        kn = HD(f'finger2-1.{s}') - HD(f'finger5-1.{s}'); kn /= np.linalg.norm(kn); up = np.cross(kn, HD(f'finger3-2.{s}') - HD(f'finger3-1.{s}')); up /= np.linalg.norm(up)
        for f_, a in ((2, 15), (3, 21), (4, 26), (5, 30)):
            d = HD(f'finger{f_}-2.{s}') - HD(f'finger{f_}-1.{s}'); d3 = HD(f'finger3-2.{s}') - HD(f'finger3-1.{s}'); sp = np.degrees(np.arcsin(np.clip(np.dot(np.cross(d / np.linalg.norm(d), d3 / np.linalg.norm(d3)), up), -1, 1))) * .72
            for j, k in ((1, .8), (2, 1.35), (3, .9)): q = rot(kn * -x, a * k * curl); r[f'finger{f_}-{j}.{s}'] = (rot(up, sp) @ q) if j == 1 else q
        r[f'finger1-1.{s}'] = rot(up, x * 9) @ rot(kn * -x, 10 * curl); r[f'finger1-2.{s}'] = rot(kn * -x, 14 * curl); r[f'finger1-3.{s}'] = rot(kn * -x, 20 * curl)
    return r
def straighten(J, r):      # feet point nearly forwards, a hand's breadth apart
    for s, x in (('L', 1), ('R', -1)):
        H_ = lambda b: J[f'{b}.{s}____head']; d = H_('foot') - H_('upperleg01'); q = arc(d, np.array([x * .055, -1, d[2] / -d[1]])); r[f'upperleg01.{s}'] = q; r[f'foot.{s}'] = rot([0, 1, 0], x * 2) @ q.T
    return r
class Fig:
    def __init__(s, k, face=None, p=None):
        s.k = k; s.c = BODY[k]; s.p0 = shape2(s.c) if p is None else p; s.J0 = joints(s.p0); s.rots = straighten(s.J0, relaxed(s.J0)); s.M = pose(s.J0, s.rots); s.p = skin(s.p0, W, s.M)
        s.J = {}
        for b in BN:
            i = BN.index(b)
            for e in ('head', 'tail'): s.J[f'{b}____{e}'] = (s.M[i] @ np.append(s.J0[BD[b][e]], 1))[:3]
        for k_, v in s.J0.items(): s.J.setdefault(k_, v)
        y = s.p[BASE['regions'] <= 9][:, 1].min(); s.y0 = y
    def move(s, q, w, t=1.):          # points with MakeHuman weights into the relaxed pose; t < 1: part of the way
        M = s.M if t >= 1 else pose(s.J0, {k: part(v, t) for k, v in s.rots.items()}); return skin(q, w, M)
def part(R_, t):
    v = np.array([R_[2, 1] - R_[1, 2], R_[0, 2] - R_[2, 0], R_[1, 0] - R_[0, 1]]) / 2; s = np.linalg.norm(v); a = np.degrees(np.arctan2(s, (np.trace(R_) - 1) / 2)); return np.eye(3) if s < 1e-7 else rot(v, a * t)
