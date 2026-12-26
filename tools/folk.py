"""Kit for people: a MakeHuman body, clothes from the MakeHuman community packs (CC0 / CC-BY) or cut here, layers that do not poke through each other,
a neck, hands and feet that are always there, one atlas and three levels of detail. Used by crowd.py (everybody in the city) and hero2.py (the player).
Units inside: decimetres, y up, z to the front, as in MakeHuman."""
import sys, os, re, glob; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from human import *
import cv2, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
PK = SCRATCH + '/mh/data/'
# name, parent, where the joint is, MakeHuman bones that belong to it
RIG = [('hips', None, 'pelvis.L', ['root', 'pelvis.L', 'pelvis.R', 'spine05']), ('spine', 'hips', 'spine04', ['spine04', 'spine03']), ('chest', 'spine', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R']),
 ('neck', 'chest', 'neck01', ['neck01', 'neck02']), ('head', 'neck', 'neck03', None)]
for s in 'LR':
    RIG += [(f'uarm{s}', 'chest', f'upperarm01.{s}', [f'upperarm01.{s}', f'upperarm02.{s}']), (f'farm{s}', f'uarm{s}', f'lowerarm01.{s}', [f'lowerarm01.{s}', f'lowerarm02.{s}']), (f'hand{s}', f'farm{s}', f'wrist.{s}', [f'wrist.{s}'] + [b for b in BN if (b.startswith('finger') or b.startswith('metac')) and b.endswith('.' + s)]),
            (f'thigh{s}', 'hips', f'upperleg01.{s}', [f'upperleg01.{s}', f'upperleg02.{s}']), (f'shin{s}', f'thigh{s}', f'lowerleg01.{s}', [f'lowerleg01.{s}', f'lowerleg02.{s}']), (f'foot{s}', f'shin{s}', f'foot.{s}', [f'foot.{s}']), (f'toe{s}', f'foot{s}', f'toe1-1.{s}', [b for b in BN if b.startswith('toe') and b.endswith('.' + s)])]
RN = [r[0] for r in RIG]; R = np.zeros((len(BN), len(RIG)))
for i, r in enumerate(RIG):
    for b in (r[3] or []): R[BN.index(b), i] = 1
R[R.sum(1) == 0, RN.index('head')] = 1
REG = dict(skin=0, top=1, low=2, out=3, hair=4, fix=0)                    # which of the colours of a figure dyes this part

# ---------------------------------------------------------------- things to wear
def find_item(name):
    c = [d for d in glob.glob(PK + '*/*/' + name) if os.path.isdir(d)]; assert c, name; return sorted(c, key=lambda d: 'system' not in d)[0]
def obj(path):
    vt = []; F = []; U = []; nv = 0
    for l in open(path, errors='ignore'):
        if l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('v '): nv += 1
        elif l.startswith('f '):
            q = [x.split('/') for x in l.split()[1:]]; F.append(np.array([int(x[0]) - 1 for x in q])); U.append(np.array([int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q]))
    return nv, np.array(vt or [[0, 0]], 'f8'), F, U
def load_img(path):
    try: im = Image.open(path).convert('RGBA')
    except Exception: a = cv2.imread(path, -1); im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGBA))
    return im if max(im.size) <= 2048 else im.resize((min(2048, im.width), min(2048, im.height)), Image.LANCZOS)
_C = {}
def raw(name):
    if name in _C: return _C[name]
    d = find_item(name); t = [l.strip() for l in open(glob.glob(d + '/*.mhclo')[0], errors='ignore')]; sc = {}; V = []; dele = []; mode = ''; o = m = None
    for l in t:
        q = l.split()
        if not q or l[0] == '#': continue
        if q[0] in ('x_scale', 'y_scale', 'z_scale'): sc[q[0][0]] = (int(q[1]), int(q[2]), float(q[3]))
        elif q[0] == 'obj_file': o = q[1]
        elif q[0] == 'material': m = l.split(None, 1)[1]
        elif q[0] == 'verts': mode = 'v'
        elif q[0] == 'delete_verts': mode = 'd'
        elif mode == 'v' and re.match(r'^-?\d', q[0]):
            if len(q) == 1: V.append([int(q[0]), int(q[0]), int(q[0]), 1, 0, 0, 0, 0, 0])
            else: V.append([int(x) for x in q[:3]] + [float(x) for x in q[3:9]] + [0] * (9 - len(q)))
        elif mode == 'd' and re.match(r'^\d', q[0]):
            i = 0
            while i < len(q):
                if i + 2 < len(q) and q[i + 1] == '-': dele += range(int(q[i]), int(q[i + 2]) + 1); i += 3
                else: dele.append(int(q[i])); i += 1
    nv, vt, F, U = obj(d + '/' + o); V = np.array(V); assert nv == len(V), (name, nv, len(V)); tex = None
    if m and os.path.exists(d + '/' + m):
        for l in open(d + '/' + m, errors='ignore'):
            if l.strip().startswith('diffuseTexture'):
                f = d + '/' + l.split(None, 1)[1].strip(); tex = f if os.path.exists(f) else None
    _C[name] = (V, sc, F, U, vt, np.array(sorted(set(dele)), int), tex); return _C[name]
def wear(name, p, region='top', tex=None, **o):
    V, sc, F, U, vt, dele, tx = raw(name); r = V[:, :3].astype(int); w = V[:, 3:6]; s = np.array([abs(p[sc[a][0], i] - p[sc[a][1], i]) / sc[a][2] if a in sc else 1 for i, a in enumerate('xyz')])
    q = np.einsum('ij,ijk->ik', w, p[r]) + V[:, 6:9] * s; ww = np.einsum('ij,ijk->ik', np.maximum(w, 0), W[r]); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-9)
    im = load_img(tex or tx) if (tex or tx) else Image.new('RGBA', (64, 64), (200, 200, 200, 255)); d = dict(name=name, p=q, w=ww, faces=list(F), fuv=list(U), uv=vt.copy(), hide=dele, im=im, region=region, **o); return thin(d if o.get('kind') == 'hair' or region == 'hair' else weld(d), o.get('pre', 2600))
def weld(d):          # seams whose two sides are separate points become one, or they open when the arm lifts
    kd = {}; m = np.array([kd.setdefault(x, i) for i, x in enumerate(map(tuple, np.round(d['p'], 3)))]); F = [m[f] for f in d['faces']]; k = [i for i, f in enumerate(F) if len(set(f.tolist())) == len(f)]; return dict(d, faces=[F[i] for i in k], fuv=[d['fuv'][i] for i in k])
def only(d, keep):       # keep(face centre, face vertices) -> the faces that stay
    k = [i for i, f in enumerate(d['faces']) if keep(d['p'][f].mean(0), f)]; return dict(d, faces=[d['faces'][i] for i in k], fuv=[d['fuv'][i] for i in k])
def dye(im, mean=.55, contrast=1.0, tint=(1, 1, 1), blur=0):      # the weave and the folds stay, the colour goes
    a = np.asarray(im.convert('RGB')).astype('f4') / 255; al = np.asarray(im.getchannel('A')); l = a @ [.3, .59, .11]; m = np.median(l[al > 128]) if (al > 128).any() else .5; k = np.clip(1 + (l / max(m, .02) - 1) * contrast, .15, 1.6) * mean
    if blur: k = cv2.GaussianBlur(k, (0, 0), blur)
    return Image.merge('RGBA', [*Image.fromarray((np.clip(k[..., None] * np.array(tint), 0, 1) * 255).astype('u1')).split(), im.getchannel('A')])
def grade(im, sat=1, bright=1, tint=(1, 1, 1)):
    a = np.asarray(im.convert('RGB')).astype('f4') / 255; l = (a @ np.array([.3, .59, .11], 'f4'))[..., None]; a = np.clip((l + (a - l) * sat) * bright * np.array(tint, 'f4'), 0, 1); return Image.merge('RGBA', [*Image.fromarray((a * 255).astype('u1')).split(), im.getchannel('A')])

def thin(d, n):
    if sum(len(f) - 2 for f in d['faces']) < n * 1.3: return d
    e = simplify(dict(d, thin=0, region='x'), n); uv = e['U'].reshape(-1, 2); return dict(d, p=e['P'].astype('f8'), w=e['W'].astype('f8'), faces=[f for f in e['T']], fuv=[np.arange(3) + 3 * i for i in range(len(e['T']))], uv=uv.astype('f8'))
# ---------------------------------------------------------------- body
def shape(c):
    mix = c.get('race', {'caucasian': 1}); mix = {mix: 1} if isinstance(mix, str) else mix; t = sum(mix.values()); old = c.get('old', 0); p = 0
    for r, w in mix.items():
        for ag, k in (('young', 1 - old), ('old', old)):
            if k > 0: p = p + macro(c['sex'], r, ag, c.get('muscle', .5), c.get('weight', .5), c.get('height', .5)) * (w / t * k)
    if c['sex'] == 'female' and c.get('bust', 0): target('breast/breast-volume-vert-up' if False else 'breast/breast-trans-up', .2, p)
    for n, w in c.get('face', {}).items():
        if n in TM['targets']: target(n, w, p)
        else:                                   # one name for both sides, plus or minus
            hit = 0
            for pre in ('', 'l-', 'r-'):
                a, b = n.split('/'); suf = {'scale': ('incr', 'decr')}; q = f'{a}/{pre}{b}'
                for up, dn in (('incr', 'decr'), ('up', 'down'), ('out', 'in'), ('forward', 'backward'), ('convex', 'concave')):
                    if f'{q}-{up}' in TM['targets']: target(f'{q}-{up}' if w > 0 else f'{q}-{dn}', abs(w), p); hit = 1
            assert hit, n
    return p
def normals(q, faces):
    n = np.zeros_like(q)
    for f in faces:
        a = q[f]; k = np.cross(a[2] - a[0], a[3] - a[1]) if len(f) == 4 else np.cross(a[1] - a[0], a[2] - a[0])
        n[f] += k
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def tree(q, faces): return BVHTree.FromPolygons(q.tolist(), [f.tolist() for f in faces])
def rings(faces, n, on, k):      # grows a set of vertices k rings outwards
    for _ in range(k):
        o = on.copy()
        for f in faces:
            if on[f].any(): o[f] = True
        on = o
    return on
def covered(q, n, used, T, far):      # which points lie under that surface: how many of five looks outwards are blocked close by
    o = np.zeros(len(q), int); up = np.array([0, 1., 0])
    for i in used:
        v = n[i]; t = np.cross(v, up); l = np.linalg.norm(t); t = t / l if l > .1 else np.array([1., 0, 0]); b = np.cross(v, t); c = 0
        for d in (v, v * .75 + t * .66, v * .75 - t * .66, v * .75 + b * .66, v * .75 - b * .66):
            h = T.ray_cast(Vector(q[i] - v * .02), Vector(d), far); c += h[0] is not None
        o[i] = c
    return o
def clear(outer, inner_q, inner_f, m, rounds=5, reach=.6, soft=.5, only_=None):      # moves a layer out until it is m away from what is under it, and smooths
    T = tree(inner_q, inner_f); q = outer['p']; nb = [set() for _ in q]
    for f in outer['faces']:
        for a, b in zip(f, np.roll(f, 1)): nb[a].add(int(b)); nb[b].add(int(a))
    nb = [np.array(sorted(s), int) for s in nb]; used = np.unique(np.concatenate(outer['faces'])); used = used if only_ is None else used[only_[used]]
    for it in range(rounds):
        hit = np.zeros(len(q), bool)
        for i in used:
            l, nn, _, _ = T.find_nearest(Vector(q[i]), reach)
            if l is None: continue
            d = (Vector(q[i]) - l).dot(nn)
            if d < m: q[i] = np.array(l) + np.array(nn) * m; hit[i] = True
        if it < rounds - 1:
            z = rings(outer['faces'], len(q), hit, 1); s = q.copy()
            for i in np.where(z)[0]:
                if len(nb[i]): s[i] = q[i] * (1 - soft) + q[nb[i]].mean(0) * soft
            q = s
    outer['p'] = q; return outer
def shell(p, keep, off, smooth=0, w=None, region='out', name='shell', group='helper-tights', **o):     # a garment cut out of MakeHuman's loose helper surface. off(q, O) -> distance
    F = [np.array(f) for f in GROUPS[group] if keep(POS0[list(f)].mean(0), p[list(f)].mean(0))]; q = p.copy(); n = normals(q, F); q = q + n * off(q, POS0)[:, None]; used = np.unique(np.concatenate(F))
    nb = [set() for _ in q]
    for f in F:
        for a, b in zip(f, np.roll(f, 1)): nb[a].add(int(b)); nb[b].add(int(a))
    for _ in range(smooth):
        s = q.copy()
        for i in used: s[i] = q[i] * .5 + q[list(nb[i])].mean(0) * .5
        q = s
    mp = -np.ones(len(q), int); mp[used] = np.arange(len(used)); F2 = [mp[f] for f in F]; O = POS0[used]
    uv = np.stack([np.where(O[:, 2] > -.05 + 0 * O[:, 0], .25 + O[:, 0] / 10, .75 - O[:, 0] / 10), .5 + O[:, 1] / 16], 1); fuv = []; UV = []
    for f in F2: fr = O[f][:, 2].mean() > -.05; c = O[f]; UV.append(np.stack([(.25 + c[:, 0] / 10) if fr else (.75 - c[:, 0] / 10), .5 + c[:, 1] / 16], 1)); fuv.append(np.arange(len(f)) + sum(1 for _ in ()) )
    k = 0
    for i, f in enumerate(F2): fuv[i] = np.arange(k, k + len(f)); k += len(f)
    return dict(name=name, p=q[used], w=W[used], faces=F2, fuv=fuv, uv=np.concatenate(UV), hide=np.array([], int), im=Image.new('RGBA', (64, 64), (255, 255, 255, 255)), region=region, O=O, **o)
def solid(name, P, F, bone, uvs=None, region='out', col=(255, 255, 255), **o):       # a stiff thing that hangs on one MakeHuman bone
    P = np.array(P, 'f8'); w = np.zeros((len(P), len(BN))); w[:, BN.index(bone)] = 1; F = [np.array(f) for f in F]
    if uvs is None: uvs = np.full((len(P), 2), .5) + (P[:, [0, 1]] - P[:, [0, 1]].mean(0)) * .02
    return dict(name=name, p=P, w=w, faces=F, fuv=F, uv=np.array(uvs, 'f8'), hide=np.array([], int), im=Image.new('RGBA', (32, 32), (*col, 255)), region=region, **o)
def lathe(prof, n, squash=None, close=True):      # rings round y: prof = [(radius, y), ...]
    P = []; F = []
    for r, y in prof:
        for i in range(n): a = i / n * 2 * np.pi; P.append([np.sin(a) * r, y, np.cos(a) * r] if squash is None else squash(a, r, y))
    for j in range(len(prof) - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; F.append([a, b, b + n, a + n])
    if close: F.append([(len(prof) - 1) * n + i for i in range(n)])
    return P, F
_ARM = [i for i, n in enumerate(BN) if n.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metac', 'shoulder01'))]
def skirtweights(d, J):        # cloth between the legs belongs to both of them; each half goes with its own leg
    q = d['p']; hip = J['upperleg01.L____head'][1]; low = np.clip((hip + .25 - q[:, 1]) / 1.6, 0, 1); low = low * low * (3 - 2 * low); s = np.clip(.5 + q[:, 0] / 1.5, 0, 1); s = s * s * (3 - 2 * s); w = d['w'].copy(); m = (q[:, 1] < hip + .3) & (w[:, _ARM].sum(1) < .3); t = np.zeros_like(w)
    t[:, BN.index('upperleg01.L')] = s; t[:, BN.index('upperleg01.R')] = 1 - s; h = np.zeros_like(w); h[:, BN.index('root')] = 1; n = h * (1 - low[:, None] * .92) + t * (low[:, None] * .92); w[m] = n[m]; return dict(d, w=w)
def tuck(d, J, y, y1=None):          # trousers end in the boots
    return only(d, lambda c, f: d['p'][f][:, 1].min() > y)

# ---------------------------------------------------------------- rest pose: arms down, legs straight, fingers a little bent. Same directions for everybody, so that one set of movements fits all
DIR = {'uarm': (.17, -.985, -.02), 'farm': (.06, -.985, .16), 'thigh': (.035, -.999, .02), 'shin': (.012, -.999, -.035)}
def arc(a, b): a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-6 else rot(v, np.degrees(np.arctan2(s, a @ b)))
def restpose(J, curl=1):
    r = {}; g = {}; H = lambda b, e='head': J[BD[b][e]]
    for s, x in (('L', 1), ('R', -1)):
        q0 = rot([0, 0, 1], -x * 5); q1 = rot([0, 0, 1], -x * 14); r[f'clavicle.{s}'] = q0; r[f'shoulder01.{s}'] = q0.T @ q1 @ q0; P = q1 @ q0
        for nm, a, b in (('uarm', 'upperarm01', 'lowerarm01'), ('farm', 'lowerarm01', 'wrist')):
            d = P @ (H(f'{b}.{s}') - H(f'{a}.{s}')); q = arc(d, np.array(DIR[nm]) * [x, 1, 1]); r[f'{a}.{s}'] = P.T @ q @ P; P = q @ P
        if curl:
            kn = H(f'finger2-1.{s}') - H(f'finger5-1.{s}'); kn /= np.linalg.norm(kn)
            for f, a in ((2, 14), (3, 19), (4, 23), (5, 27)):
                for j, k in ((1, .8), (2, 1.5), (3, 1.1)): r[f'finger{f}-{j}.{s}'] = rot(kn * -x, a * k * curl)
            r[f'finger1-2.{s}'] = rot(kn * -x, 12 * curl); r[f'finger1-3.{s}'] = rot(kn * -x, 16 * curl)
        P = np.eye(3)
        for nm, a, b in (('thigh', 'upperleg01', 'lowerleg01'), ('shin', 'lowerleg01', 'foot')):
            d = P @ (H(f'{b}.{s}') - H(f'{a}.{s}')); q = arc(d, np.array(DIR[nm]) * [x, 1, 1]); r[f'{a}.{s}'] = P.T @ q @ P; P = q @ P
        d = P @ (H(f'toe1-1.{s}') - H(f'foot.{s}')); yaw = np.degrees(np.arctan2(d[0], d[2])); q = rot([0, 1, 0], x * 6 - yaw) @ np.eye(3); r[f'foot.{s}'] = P.T @ q      # soles flat on the ground
    return r
def worldrot(M): return M[:, :3, :3]

# ---------------------------------------------------------------- one figure out of its parts
def longer(d, p, dy):        # a short tucked shirt goes on further down inside the trousers
    n = {}; F = d['faces']; y0 = d['p'][np.unique(np.concatenate(F))][:, 1].min(); E = {}
    for f, u in zip(F, d['fuv']):
        for a, b, ua, ub in zip(f, np.roll(f, -1), u, np.roll(u, -1)): k = (min(a, b), max(a, b)); E[k] = None if k in E else (int(a), int(b), int(ua), int(ub))
    P = list(d['p']); Ws = list(d['w']); T = cKDTree(p[:len(W)]); nf = []; nu = []; c = None
    for e in E.values():
        if e is None or max(P[e[0]][1], P[e[1]][1]) > y0 + .9 or max(abs(P[e[0]][0]), abs(P[e[1]][0])) > 2: continue
        for v in e[:2]:
            if v not in n: q = np.array(P[v]); q = q * [.97, 1, .97] - [0, dy, 0]; n[v] = len(P); P.append(q); Ws.append(W[T.query(q)[1]])
        a, b, ua, ub = e; nf.append(np.array([b, a, n[a], n[b]])); nu.append(np.array([ub, ua, ua, ub]))
    print('longer', d['name'], len(nf)); return dict(d, p=np.array(P), w=np.array(Ws), faces=list(F) + nf, fuv=list(d['fuv']) + nu)
def assemble(p, layers, regions=range(10), skin=None, far=.55, curl=1, open_=()):
    """layers from the inside to the outside. Clears every layer from the ones under it, then drops what nobody can see. Returns the parts, body first."""
    layers = [longer(e, p, e['longer']) if e.get('longer') else e for e in layers]; J = joints(p); B = body(p, [], list(regions)); [e.setdefault('_h', set(e['hide'].tolist())) for e in layers]; B.update(name='body', region='skin', im=skin, hide=np.array([], int)); parts = [B] + layers
    for i, d in enumerate(parts):           # outer things make room
        if i and d.get('fit', .035) is not None:
            for e in parts[1:i]:
                if e.get('under', 1) and not e.get('stiff') and not d.get('stiff') and d.get('over', e['name']) == e['name']: clear(d, e['p'], e['faces'], d.get('fit', .035))
    stat = {}; bo = tree(p, B['faces']); ins = lambda f: (lambda c: abs(c[0]) < .5 and 5.9 < POS0[f].mean(0)[1] < 7.1 and sum((bo.ray_cast(Vector(c + [jx, jy, .012]), Vector((0, 0, 1)), 3)[0] is not None) for jx, jy in ((0, 0), (0, .06), (0, -.06), (.04, .03), (-.04, -.03))) >= 4 and bo.ray_cast(Vector(c + [0, 0, -.012]), Vector((0, 0, -1)), 4)[0] is not None)(p[f].mean(0))
    k = [i for i, f in enumerate(B['faces']) if not ins(f)]; stat['mouth'] = len(B['faces']) - len(k); B['faces'] = [B['faces'][i] for i in k]; B['fuv'] = [B['fuv'][i] for i in k]        # the inside of the mouth is never seen, and it can come through the throat
    for i, d in enumerate(parts[:-1]):
        if d.get('solid'): continue
        used = np.unique(np.concatenate(d['faces'])); n = normals(d['p'], d['faces']); hid = np.zeros(len(d['p']), bool); part = hid.copy()
        for e in parts[i + 1:]:
            if not e.get('hides', 1): continue
            T = tree(e['p'], e['faces']); c = covered(d['p'], n, used, T, e.get('far', far)); hid |= c >= 5 - (i > 0); part |= c >= 2
            for v in used:                      # comes through the cloth a little: it lies under it all the same
                if c[v] < 4 and T.ray_cast(Vector(d['p'][v] + n[v] * .02), Vector(-n[v]), .14)[0] is not None: part[v] = True; hid[v] |= i > 0 or v in e['_h']
        if i == 0:
            for e in parts[1:]:             # eyelids are never under the brim of a hat, though they look up at it
                if e['name'] != 'eyes': continue
                for g in (1, -1): q = e['p'][np.sign(e['p'][:, 0]) == g]; c = (q.max(0) + q.min(0)) / 2; m = np.linalg.norm(d['p'] - c, axis=1) < np.ptp(q[:, 1]); hid[m] = part[m] = False
        if i == 0: ok = bare(d['p'], J, open_); hid |= ~ok
        show = np.zeros(len(hid), bool); show[used] = ~hid[used]; show = rings(d['faces'], len(hid), show, 2 if i == 0 else 1)
        if i == 0: more = rings(d['faces'], len(hid), show, 1); show |= more & ((_G['leg'] + _G['foot'] + _G['uarm'] + _G['farm']) > .6); up = (_G['foot'] > .3) & (n[:, 1] > -.05) if 'feet' in open_ else hid & False; show |= rings(d['faces'], len(hid), show & (_G['foot'] > .3), 7) & up; show &= bare(d['p'], J, open_, .25)
        if i and (d['region'] == 'top' or d.get('kind') == 'top'):        # a shirt that is tucked in goes on under the trousers: leaning back must not open the waist
            lo = [e for e in parts[i + 1:] + parts[1:i] if e['region'] == 'low' or e.get('kind') == 'low']
            if lo: yt = np.percentile(np.concatenate([e['p'][np.unique(np.concatenate(e['faces']))] for e in lo])[:, 1], 98); keep = np.zeros(len(hid), bool); keep[used] = True; show |= keep & (np.abs(d['p'][:, 1] - yt) < 1.0) & (np.abs(d['p'][:, 0]) < 1.9) & (d['w'][:, _ARM].sum(1) < .4)
        k = [j for j, f in enumerate(d['faces']) if show[f].all()]; stat[d['name']] = (len(k), len(d['faces'])); d['faces'] = [d['faces'][j] for j in k]; d['fuv'] = [d['fuv'][j] for j in k]
        m = part & (hid | part); d['p'] = d['p'].copy(); d['p'][m] -= n[m] * (.05 if i == 0 else .08)       # edges that go under something lie a little deeper
    return [d for d in parts if len(d['faces'])], J, stat
_G = {k: W[:, [i for i, n in enumerate(BN) if n.startswith(v)]].sum(1) for k, v in dict(hand=('wrist', 'finger', 'metac'), farm=('lowerarm',), uarm=('upperarm', 'shoulder01'), leg=('upperleg', 'lowerleg'), foot=('foot', 'toe')).items()}
def bare(p, J, open_, more=0):      # where skin may show at all: head, neck, the V under it, hands; bare arms, legs and feet only if asked for
    y = joints(POS0); O = POS0; k = (_G['hand'] > .30 - more) | ('wrists' in open_) & (_G['farm'] + _G['hand'] > .9) & (np.abs(O[:, 0]) > np.abs(y['lowerarm01.L____head'][0] * .45 + y['wrist.L____head'][0] * .55)); k |= (O[:, 1] > y['neck01____head'][1] - (2.1 if 'chest' in open_ else 1.25)) & (np.abs(O[:, 0]) < 1.25)
    if 'arms' in open_: k |= (_G['farm'] + _G['uarm'] + _G['hand']) > .45
    if 'legs' in open_: k |= (_G['leg'] + _G['foot'] > .5) & (O[:, 1] < y['upperleg01.L____head'][1] - .3)
    if 'feet' in open_: k |= (_G['foot'] > .3) | (_G['leg'] + _G['foot'] > .9) & (O[:, 1] < y['foot.L____head'][1] + 1.3)
    return k
def cut(d, f):        # keeps the side where f > 0 and cuts the faces in between
    v = f(d['p']); P = list(d['p']); Ws = list(d['w']); UV = [tuple(x) for x in d['uv']]; F = []; FU = []; mid = {}
    for fa, fu in zip(d['faces'], d['fuv']):
        s = v[fa] > 0
        if s.all(): F.append(fa); FU.append(fu); continue
        if not s.any(): continue
        o = []; ou = []
        for i in range(len(fa)):
            a, b = int(fa[i]), int(fa[(i + 1) % len(fa)]); ua, ub = fu[i], fu[(i + 1) % len(fa)]
            if v[a] > 0: o.append(a); ou.append(ua)
            if (v[a] > 0) != (v[b] > 0):
                k = (min(a, b), max(a, b)); t = v[a] / (v[a] - v[b])
                if k not in mid: mid[k] = len(P); P.append(P[a] * (1 - t) + P[b] * t); Ws.append(Ws[a] * (1 - t) + Ws[b] * t)
                o.append(mid[k]); ou.append(len(UV)); UV.append(tuple(np.array(UV[ua]) * (1 - t) + np.array(UV[ub]) * t))
        if len(o) > 2: F.append(np.array(o)); FU.append(np.array(ou))
    return dict(d, p=np.array(P), w=np.array(Ws), faces=F, fuv=FU, uv=np.array(UV))
def unfold(d, a, m_, b):       # front and back lie flat, each sleeve is one strip round the bent arm
    v = b - a; v = v / np.linalg.norm(v); u1 = np.cross(v, [0, 0, 1]); u1 /= np.linalg.norm(u1); u2 = np.cross(v, u1); n = normals(d['p'], d['faces']); UV = []; FU = []; k = 0; tm = (m_ - a) @ v; L = (b - a) @ v; off = m_ - a - tm * v
    for f in d['faces']:
        q = d['p'][f]; c = q.mean(0); s = 1 if c[0] > 0 else -1; m = q * [s, 1, 1]; t = (m - a) @ v
        if t.mean() > .10 and abs(c[0]) > 1.75:
            w = np.interp(t, [0, tm, L, L + 1], [0, 1, 0, -1 / (L - tm)]); r = m - a - t[:, None] * v - w[:, None] * off; g = np.arctan2(r @ u1, r @ u2); g = g[0] + (g - g[0] + np.pi) % (2 * np.pi) - np.pi; u = np.stack([g * .62 / 20 + (.25 if s > 0 else .75), t / 20 + .60], 1)
        else: fr = n[f][:, 2].mean() > 0; u = np.stack([(.25 if fr else .75) + q[:, 0] / 20 * (1 if fr else -1), .3 + (q[:, 1] - 2) / 20], 1)
        UV.append(u); FU.append(np.arange(k, k + len(f))); k += len(f)
    return dict(d, uv=np.concatenate(UV), fuv=FU)
def pieces(d):        # the loose pieces of a garment, biggest first
    par = list(range(len(d['p']))); kd = {}; q = np.round(d['p'], 3)
    for i, x in enumerate(map(tuple, q)): par[i] = kd.setdefault(x, i)
    def fi(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for g in d['faces']:
        r = fi(int(g[0]))
        for x in g[1:]: par[fi(int(x))] = r
    o = {}
    for i, g in enumerate(d['faces']): o.setdefault(fi(int(g[0])), []).append(i)
    return [dict(d, faces=[d['faces'][i] for i in l], fuv=[d['fuv'][i] for i in l]) for l in sorted(o.values(), key=lambda l: -len(l))]
def join(*L):         # pieces of the same garment put together again
    return dict(L[0], faces=[x for d in L for x in d['faces']], fuv=[x for d in L for x in d['fuv']])
def unlined(d, p, far=.45):       # drops the lining: faces that look at the body and lie close under the cloth itself
    T = tree(p, body(p, [], list(range(10)))['faces']); S = tree(d['p'], d['faces']); B = body(p, [], list(range(10)))['faces']; keep = []
    for i, g in enumerate(d['faces']):
        q = d['p'][g]; c = q.mean(0); l, n, j, dd = T.find_nearest(Vector(c)); m = np.cross(q[1] - q[0], q[2] - q[0]); m = m / max(1e-9, np.linalg.norm(m)); o = np.array(n)
        keep.append(not (d['w'][g][:, _ARM].sum(1).mean() < .45 and m @ o < -.1 and S.ray_cast(Vector(c + o * .012), Vector(o), far)[0] is not None))
    return dict(d, faces=[x for x, y in zip(d['faces'], keep) if y], fuv=[x for x, y in zip(d['fuv'], keep) if y])
def ease(d, rounds, hold=None):   # cloth bridges the hollows of the body
    nb = [set() for _ in d['p']]
    for g in d['faces']:
        for a, b in zip(g, np.roll(g, 1)): nb[a].add(int(b)); nb[b].add(int(a))
    nb = [np.array(sorted(x)) for x in nb]; q = d['p']; h = np.ones(len(q)) if hold is None else hold
    for _ in range(rounds): m = np.array([q[x].mean(0) if len(x) else q[i] for i, x in enumerate(nb)]); q = q + (m - q) * .5 * h[:, None]
    return dict(d, p=q)
def knit(p, J, name, hem, cuff, neck=.90, loose=1., off=.05, long_=.0, **o):
    """A top cut from MakeHuman's helper surface, straight through its faces, so that every edge is clean. hem: height over the hip joint; cuff: along the arm, -1 shoulder, 0 elbow, 1 wrist; neck: radius of the neckline"""
    NK = J['neck01____head'][1]; wr = J['wrist.L____head']; el = J['lowerarm01.L____head']; sh = J['upperarm01.L____head']; v = wr - el; u = el - sh; hip = J['upperleg01.L____head'][1]; hem = hip + hem; nc = np.array([0, NK + .02, J['neck01____head'][2] + .10]); ax = lambda q: np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); at = lambda q: np.where((ax(q) - el) @ v > 0, ((ax(q) - el) @ v) / (v @ v), ((ax(q) - el) @ u) / (u @ u))
    neckl = lambda q, R: np.where((np.abs(q[:, 0]) < 1.5) & (q[:, 1] > NK - 1.6), np.minimum(np.linalg.norm((q - nc) * [1, 1, .94], axis=1) - R, 4 * (NK + .12 + 1.3 * max(0, off - .05) - q[:, 1])), 1.)
    d = shell(p, lambda c, q: c[1] > -3.2 and c[1] < 8, lambda q, O: np.full(len(q), .02), 0, name=name, **o); d.setdefault('fit', None); q = d['p']; sx = sh[0]; arm = np.clip((np.abs(q[:, 0]) - sx - .15) / .5, 0, 1); t = at(q); n = normals(q, d['faces']); pit = np.exp(-((np.abs(q[:, 0]) - sx - .15) / .35) ** 2 - ((q[:, 1] - (sh[1] - .75)) / .5) ** 2)
    tr = np.interp(q[:, 1], [hem, hem + .42, hem + .75, hem + 1.7, NK - 1.6, NK - .7, NK], [.05, .07, .24, .20, .13, .07, .03] if long_ < 1 else [.16, .16, .18, .18, .13, .07, .03]); sl = np.interp(t, [-1.5, -.6, 0, .6, .74, .84, .94], [.09, .15, .16, .18, .20, .03, .0] if cuff > .5 else [.09, .16, .17, .17, .17, .17, .17]); d['p'] = q + n * ((tr * (1 - arm) + sl * arm + .05 * pit) * loose + off)[:, None]
    d = ease(d, 6, np.clip((NK - .5 - d['p'][:, 1]) / .5, .15, 1)); d = cut(d, lambda q: q[:, 1] - hem); d = cut(d, lambda q: neckl(q, neck)); d = cut(d, lambda q: np.where(np.abs(q[:, 0]) > sx + .10 + .35 * np.maximum(0, sh[1] - 1.2 - q[:, 1]), cuff - at(q), 1.)); d = unfold(d, sh, el, wr); d['far'] = .3 if cuff > .5 else .14
    d['_nd'] = lambda P: (lambda q: np.where((np.abs(q[:, 0]) < 1.6) & (q[:, 1] > NK - 1.9), np.linalg.norm((q - nc) * [1, 1, .94], axis=1) - neck, 9.))(P.reshape(-1, 3)).reshape(P.shape[:-1])
    d['rim'] = lambda q: .8 * ((np.abs(neckl(q, neck)) < .10) | (np.abs(q[:, 1] - hem) < .07) & (np.abs(q[:, 0]) < sx + .5) | (np.abs(q[:, 0]) > sx + .10) & (np.abs(at(q) - cuff) < .05)); return d
def simplify(d, tris, guard=None):       # Blender's edge collapse; borders and whatever guard() names stay finer
    n = sum(len(f) - 2 for f in d['faces']); me = bpy.data.meshes.new('h'); used = np.unique(np.concatenate(d['faces'])); mp = -np.ones(len(d['p']), int); mp[used] = np.arange(len(used))
    me.from_pydata(d['p'][used].tolist(), [], [mp[f].tolist() for f in d['faces']]); uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', d['uv'][np.concatenate(d['fuv'])].astype('f4').ravel()); full = d.get('region') == 'x'; w = d['w'][used] if full else d['w'][used] @ R
    extra = [w[:, i] for i in range(w.shape[1])]; names = [f'w{i}' for i in range(len(extra))]
    for nm, v in zip(names, extra): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', v.astype('f4'))
    ob = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(ob); ratio = min(1, tris / n)
    if ratio < 1:
        cnt = {}
        for f in d['faces']:
            for a, b in zip(f, np.roll(f, 1)): k = (min(a, b), max(a, b)); cnt[k] = cnt.get(k, 0) + 1
        g = np.zeros(len(d['p'])); e = np.array([k for k, v in cnt.items() if v == 1]).ravel(); 
        if len(e) and len(e) / 2 < len(used) * .3: g[e] = d.get('edge', .75)
        if guard is not None: g = np.maximum(g, guard(d['p']))
        vg = ob.vertex_groups.new(name='g'); [vg.add([int(mp[i])], float(1 - g[i]), 'REPLACE') for i in used]
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; m.vertex_group = 'g'; m.vertex_group_factor = 1.0
    ob.modifiers.new('t', 'TRIANGULATE'); dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m2 = ev.to_mesh(); nl = len(m2.loops); lv = np.zeros(nl, 'i4'); m2.loops.foreach_get('vertex_index', lv); P = np.zeros(len(m2.vertices) * 3, 'f4'); m2.vertices.foreach_get('co', P); P = P.reshape(-1, 3); U = np.zeros(nl * 2, 'f4'); m2.uv_layers[0].data.foreach_get('uv', U)
    X = np.zeros((len(P), len(names)), 'f4')
    for i, nm in enumerate(names): t = np.zeros(len(P), 'f4'); m2.attributes[nm].data.foreach_get('value', t); X[:, i] = t
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); T = lv.reshape(-1, 3); U = U.reshape(-1, 3, 2); a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); k = a > 1e-7
    if d['region'] == 'hair' or d.get('thin'):         # no needles
        e = np.max([np.linalg.norm(P[T[:, i]] - P[T[:, i - 1]], axis=1) for i in range(3)], 0); k &= (a / np.maximum(e, 1e-6) ** 2 > .02) | (e < .25); lim = d['p'][used]; k &= (P[T][:, :, 1].max(1) <= lim[:, 1].max() + .02)
    W3 = np.maximum(X, 0); W3 /= np.maximum(W3.sum(1, keepdims=True), 1e-9); return dict(d, P=P, T=T[k], U=U[k], W=W3)

# ---------------------------------------------------------------- one picture for the whole figure
def islands(T, U):       # triangles that hang together in the picture
    key = {}; par = list(range(len(T)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(T)):
        for c in range(3):
            k = (int(T[i, c]), round(float(U[i, c, 0]), 4), round(float(U[i, c, 1]), 4))
            if k in key: a, b = root(i), root(key[k]); par[a] = b
            else: key[k] = i
    return np.array([root(i) for i in range(len(T))])
def rects(d):            # pieces of the source picture that are used, overlapping ones joined
    I = islands(d['T'], d['U']); out = []
    for r in np.unique(I):
        m = I == r; u = d['U'][m]; sh = np.floor(u.reshape(-1, 2).min(0) + 1e-4); d['U'][m] -= sh; u = d['U'][m]; a = np.linalg.norm(np.cross(d['P'][d['T'][m][:, 1]] - d['P'][d['T'][m][:, 0]], d['P'][d['T'][m][:, 2]] - d['P'][d['T'][m][:, 0]]), axis=1).sum() / 2; e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; b = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2
        out.append([*u.reshape(-1, 2).min(0), *u.reshape(-1, 2).max(0), np.where(m)[0], a, b])
    ch = True
    while ch:
        ch = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                A, B = out[i], out[j]; ix = min(A[2], B[2]) - max(A[0], B[0]); iy = min(A[3], B[3]) - max(A[1], B[1])
                if ix > 0 and iy > 0:
                    U0 = (max(A[2], B[2]) - min(A[0], B[0])) * (max(A[3], B[3]) - min(A[1], B[1])); s = (A[2] - A[0]) * (A[3] - A[1]) + (B[2] - B[0]) * (B[3] - B[1])
                    if U0 < s * 1.02: out[i] = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3]), np.concatenate([A[4], B[4]]), A[5] + B[5], A[6] + B[6]]; out.pop(j); ch = True; break
            if ch: break
    return out
def pack(sz, A):         # shelves with skyline
    o = sorted(range(len(sz)), key=lambda i: -sz[i][1]); sky = [(0, 0, A)]; pos = [None] * len(sz)
    for i in o:
        w, h = sz[i]; best = None
        for k in range(len(sky)):
            x = sky[k][0]
            if x + w > A: break
            y = 0; r = w; j = k
            while r > 0: y = max(y, sky[j][1]); r -= sky[j][2] - (0 if j > k else 0); j += 1
            if y + h <= A and (best is None or y + h < best[0]): best = (y + h, x, y)
        if best is None: return None
        _, x, y = best; pos[i] = (x, y); new = []; 
        for (a, b, c) in sky:
            if a + c <= x or a >= x + w: new.append((a, b, c)); continue
            if a < x: new.append((a, b, x - a))
            if a + c > x + w: new.append((x + w, b, a + c - x - w))
        new.append((x, y + h, w)); sky = sorted(new)
    return pos
def atlas(parts, A, dens):          # dens: texels per decimetre, relative, by part. Returns the picture and gives every part uv2
    L = []
    for d in parts:
        for r in rects(d): L.append((d, r, dens(d) * np.sqrt(max(r[5], 1e-4) / max(r[6], 1e-7))))
    lo, hi = 1, 400; M = 2; best = None
    for _ in range(22):
        k = (lo + hi) / 2; sz = [(int(np.ceil(np.clip((r[2] - r[0]) * s * k, 3, A))) + 2 * M, int(np.ceil(np.clip((r[3] - r[1]) * s * k, 3, A))) + 2 * M) for d, r, s in L]; po = pack(sz, A)
        if po: lo = k; best = (sz, po)
        else: hi = k
    sz, po = best; im = np.zeros((A, A, 4), 'f4'); im[..., 3] = 1; im[..., :3] = .4
    for d in parts: d['U2'] = np.zeros_like(d['U'])
    cache = {}
    def src(d):              # colour runs on under what is see-through
        if id(d['im']) not in cache:
            S = np.asarray(d['im']).astype('f4') / 255
            if d['im'].getchannel('A').getextrema()[0] < 250: al = S[..., 3:]; k = max(3, S.shape[1] // 40); b = cv2.blur(S[..., :3] * al, (k, k)); c = cv2.blur(al[..., 0], (k, k))[..., None]; g = (S[..., :3] * al).sum((0, 1)) / max(1, al.sum()); S = np.concatenate([S[..., :3] * al + (1 - al) * np.where(c > .02, b / np.maximum(c, .02), g), al], 2)
            cache[id(d['im'])] = [S, {}]
        return cache[id(d['im'])][0]
    def soft(d, q): c = cache[id(d['im'])][1]; k = round(q * 2) / 2; return c.setdefault(k, None) if c.get(k) is not None else c.__setitem__(k, cv2.GaussianBlur(cache[id(d['im'])][0], (0, 0), k)) or c[k]
    for (d, r, s), (w, h), (x, y) in zip(L, sz, po):
        S = src(d); H, V = S.shape[:2]
        u = (np.arange(w) + .5 - M) / (w - 2 * M) * (r[2] - r[0]) + r[0]; v = 1 - ((np.arange(h) + .5 - M) / (h - 2 * M) * (r[3] - r[1]) + (1 - r[3])); v = np.linspace(0, 1, 1) if False else v
        sx = (u % 1) * V - .5; sy = ((1 - v) % 1) * H - .5; dn = max(1, (r[2] - r[0]) * V / (w - 2 * M)); Sb = soft(d, max(.5, dn * .42)) if dn > 1.3 else S
        gx, gy = np.meshgrid(sx.astype('f4'), sy.astype('f4')); im[y:y + h, x:x + w] = cv2.remap(Sb, gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        t = r[4]; U = d['U'][t]; d['U2'][t, :, 0] = (x + M + (U[..., 0] - r[0]) / (r[2] - r[0] + 1e-9) * (w - 2 * M)) / A; d['U2'][t, :, 1] = (y + M + (r[3] - U[..., 1]) / (r[3] - r[1] + 1e-9) * (h - 2 * M)) / A
    return im, lo
def maps(d, A, grow=2):         # for every texel of a part: where on the (unposed) figure it lies, and its normal
    pos = np.zeros((A, A, 3), 'f4'); nor = np.zeros((A, A, 3), 'f4'); on = np.zeros((A, A), bool); n = normals(d['P'].astype('f8'), list(d['T'])).astype('f4')
    for t, u in zip(d['T'], d['U2'] * A - .5):
        x0, y0 = np.floor(u.min(0)).astype(int) - grow; x1, y1 = np.ceil(u.max(0)).astype(int) + grow; x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(A - 1, x1), min(A - 1, y1); gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a, b, c = u; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-6: continue
        l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / D; l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / D; l2 = 1 - l0 - l1; e = .02 + grow / max(3, np.sqrt(abs(D))); m = (l0 > -e) & (l1 > -e) & (l2 > -e); ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0); sub = on[y0:y1 + 1, x0:x1 + 1]; m &= ins | ~sub; B = np.stack([l0, l1, l2], -1)[m]
        pos[y0:y1 + 1, x0:x1 + 1][m] = B @ d['P'][t]; nor[y0:y1 + 1, x0:x1 + 1][m] = B @ n[t]; sub[m] = True
    return on, pos, nor

# ---------------------------------------------------------------- finish: pose, ambient shade, arrays for the game
def finish(parts, J, curl=1, ao=48):
    rr = restpose(J, curl); M0 = pose(J, rr); out = []; JP = {}
    # the game's bones ride on the first MakeHuman bone of each group
    for r in RIG: JP[r[0]] = (M0[BN.index(r[2])] @ np.append(J[BD[r[2]]['head']], 1))[:3]
    JP['hips'] = JP['hips'] * [0, 1, 1]
    return M0, JP
def posed(d, M0):        # clothes and skin move into the rest pose with MakeHuman's own fine weights
    d['p'] = skin(d['p'], d['w'], M0); return d
def shade(P, N, T, rays=40, reach=2.6):
    Tr = BVHTree.FromPolygons(P.tolist(), T.tolist()); r = np.random.default_rng(5); u = r.random((rays, 2)); z = np.sqrt(u[:, 0]); a = u[:, 1] * 6.2832; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(a), q * np.sin(a), z], 1); o = np.zeros(len(P))
    for i in range(len(P)):
        n = N[i]; t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= max(np.linalg.norm(t), 1e-9); b = np.cross(n, t); s = P[i] + n * .03; h = 0
        for d in D:
            v = t * d[0] + b * d[1] + n * d[2]; k = Tr.ray_cast(Vector(s), Vector(v), reach)
            if k[0] is not None: h += 1 - (k[3] / reach) ** .7
        o[i] = 1 - h / rays
    return o

# ---------------------------------------------------------------- the layers of the finished, coarser shape: nothing inside may come through what is worn over it, in any movement
def frames(names=(('walk', 2), ('run', 3), ('talk_a', 2), ('sweep', 1), ('dig', 2), ('signal', 1), ('text', 1))):
    import json
    a = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); j = json.load(open(a + '/clips.json')); d = np.fromfile(a + '/clips.bin', '<i2').reshape(-1, j['w']); out = [None]
    for n, k in names:
        c = j['clips'][n]
        for i in range(k): out.append((n, i, d[c['at'] + int((i + .4) * c['n'] / k)][:76].reshape(19, 4) / 32767.))
    return out
def bend(P, W, JP, f):      # the shape in one picture of a movement; and how each point was turned
    if f is None: return P.copy(), np.tile(np.eye(3), (len(P), 1, 1))
    q = f[2] / np.linalg.norm(f[2], axis=1, keepdims=True); x, y, z, w = q.T; L = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3); M = np.zeros_like(L); t = np.zeros((19, 3))
    for i, r in enumerate(RIG):
        a = np.array(JP[r[0]], 'f8')
        if r[1] is None: M[i] = L[i]; t[i] = a
        else: p = RN.index(r[1]); M[i] = M[p] @ L[i]; t[i] = t[p] + M[p] @ (a - np.array(JP[r[1]], 'f8'))
    A = np.array([JP[r[0]] for r in RIG], 'f8'); o = t - np.einsum('ijk,ik->ij', M, A); G = np.einsum('vi,ijk->vjk', W, M); return np.einsum('vjk,vk->vj', G, P) + W @ o, G
def through(Q, T, W, rank, stiff, reach):       # points of an inner layer that lie outside an outer one: triangle, how far, which way in
    a, b, c = Q[T[:, 0]], Q[T[:, 1]], Q[T[:, 2]]; n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); n /= np.maximum(l, 1e-9)[:, None]; ctr = (a + b + c) / 3; r = rank[T[:, 0]]; wt = W[T].mean(1); wt /= np.linalg.norm(wt, axis=1, keepdims=True); hit = []
    S = np.concatenate([ctr] + [v * .85 + ctr * .15 for v in (a, b, c)]); ti = np.tile(np.arange(len(T)), 4)
    for k in np.unique(r):
        if k <= 0 or k == 80: continue
        o = np.where(r == k)[0]; lo, hi = Q[T[o]].reshape(-1, 3).min(0) - reach, Q[T[o]].reshape(-1, 3).max(0) + reach; near = (ctr > lo).all(1) & (ctr < hi).all(1); inn = near & (r < k) & (l > 1e-7) & ~stiff[T[:, 0]]
        if k < 90: inn &= r < 80
        else: inn &= (r >= 80) | (r == 0)
        ii = np.where(inn)[0]
        if not len(ii): continue
        To = BVHTree.FromPolygons(Q.tolist(), T[o].tolist()); Ti = BVHTree.FromPolygons(Q.tolist(), T[ii].tolist())
        for s in np.where(inn[ti])[0]:
            t = ti[s]; h = To.ray_cast(Vector(S[s] + n[t] * .004), Vector(-n[t]), reach)
            if h[0] is not None and n[o[h[2]]] @ n[t] > .35 and wt[o[h[2]]] @ wt[t] > .6: hit.append((t, h[3], o[h[2]]))
        ob = np.zeros(len(T), bool); ob[o] = 1
        for s in np.where(ob[ti])[0]:
            t = ti[s]; h = Ti.ray_cast(Vector(S[s] - n[t] * .004), Vector(n[t]), reach)
            if h[0] is not None: i = ii[h[2]]; (n[i] @ n[t] > .35 and wt[i] @ wt[t] > .6) and hit.append((i, h[3], t))
    return hit, n, l / 2
def settle(P, T, W, rank, stiff, JP, m=.03, cap=.5, reach=.42, rounds=3, fr=None, pins=None):      # inner layers shrink a little along their own first normals, smoothly, until they stay inside
    P0 = P.astype('f8').copy(); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); fr = fr or frames(); log = []; s = np.zeros(len(P)); out = s.copy(); cap = np.full(len(P), cap); cap[rank == 0] = .3
    _, inv = np.unique(np.concatenate([np.round(P0, 3), rank[:, None]], 1), axis=0, return_inverse=True); inv = inv.ravel(); N0 = np.zeros((inv.max() + 1, 3)); a, b, c = P0[T[:, 0]], P0[T[:, 1]], P0[T[:, 2]]; fn = np.cross(b - a, c - a)
    for i in range(3): np.add.at(N0, inv[T[:, i]], fn)
    N0 = (N0 / np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-9))[inv]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    if pins is not None: cap = cap * (1 - pins)          # 0..1: how firmly a point stays where it is
    P = P0.copy()
    for it in range(rounds + 1):
        bad = 0; d = np.zeros(inv.max() + 1); e = d.copy()
        for f in fr:
            Q, _ = bend(P, W, JP, f); hit, _, ar = through(Q, T, W, rank, stiff, reach); bad += ar[list({h[0] for h in hit if h[1] > .012})].sum()
            
            for t, x, o in hit:
                q = inv[T[t]]; d[q] = np.maximum(d[q], x + m)
                if it and rank[T[o][0]] < 90 and not stiff[T[o][0]]: q = inv[T[o]]; e[q] = np.maximum(e[q], (x + m) * .6)
        log.append(round(float(bad / len(fr)), 2))
        if log[-1] <= min(log): best = P.copy()
        if it == rounds or log[-1] < .02: break
        out = np.minimum(out + e[inv], .3); s = np.minimum(s + d[inv] * .8, cap); g = np.zeros(inv.max() + 1); np.maximum.at(g, inv, s); u = np.zeros_like(g); c = np.zeros_like(g)
        for x, y in ((0, 1), (1, 0)): np.add.at(u, inv[E[:, x]], g[inv[E[:, y]]]); np.add.at(c, inv[E[:, x]], 1)
        s = np.minimum(np.maximum(g, .75 * u / np.maximum(c, 1))[inv], cap); P = P0 - N0 * (s - out)[:, None]
    return best, log
def firm(P, r, nk): return np.where(r == 0, np.clip((P[:, 1] - nk + .45) / .75, 0, 1) ** 1.5, 0)       # the neck keeps its shape, further down the skin gives way
def ranks(d, i):       # which layer a part belongs to: skin 0, clothes from the inside to the outside, 80 hair, 90 things on the head; -1 takes no part
    k = d.get('kind') or d['name']
    if d['name'] in ('body', 'hands', 'limbs'): return 0
    if d['name'] in ('eyes', 'brows') or k in ('beard', 'glasses'): return -1
    if d['region'] == 'hair': return 80
    if d['name'] in ('helmet', 'cap', 'capband', 'peak', 'star') or k in ('helmet', 'cap'): return 90
    return i
