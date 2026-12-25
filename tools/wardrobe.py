"""Clothes, hair, helmets and the brush for the people of crowd.py"""
from folk import *
from scipy.spatial import cKDTree
A = 1024
SKN = lambda n: load_img(glob.glob(PK + f'*/skins/{n}/*.png')[0]) if glob.glob(PK + f'*/skins/{n}/*.png') else load_img(sorted(glob.glob(PK + f'*/skins/{n}/*.jpg'))[0])
def skinpic(c):
    a = SKN(c['skin']); 
    if c.get('skin2'): b = SKN(c['skin2'][0]).resize(a.size); a = Image.blend(a, b, c['skin2'][1])
    t = np.array(c.get('tone', (1, 1, 1)), 'f4'); return grade(a, c.get('skinsat', .92), 1, t)
def eyes(p, col='brown'):
    m, a = load_pack(MH + 'proxies/eyes_low-poly.pack'); d = proxy('proxies/eyes_low-poly.pack', p); return dict(name='eyes', p=d['p'], w=d['w'], faces=[np.array(f) for f in d['faces']], fuv=[np.array(f) for f in d['fuv']], uv=d['uv'], hide=np.array([], int), im=grade(load_img(MH + f'textures/eyes_{col}.png'), .5 if col == 'brown' else .85, .92), region='skin', stiff=1, fit=None, hides=0, solid=1)
def hairs(p, c):
    out = []; h = c.get('hair')
    if h: 
        n, col = h[0], h[1]; g = wear(n, p, 'hair', fit=None, hides=0, thin=1, solid=1); im = dye(g['im'], .42, h[2] if len(h) > 2 else .9); g['im'] = grade(im, 1, 1, np.array(col) / .42); out.append(g)
    if c.get('extra'): g = wear(c['extra'][0], p, 'hair', fit=None, hides=0, solid=1, kind='beard'); g['im'] = grade(dye(g['im'], .42, .9), 1, 1, np.array(c['extra'][1]) / .42); out.append(g)
    return out
def cap_top(p): return p[BASE['regions'] == 0][:, 1].max()
def headbox(p):          # middle of the skull, its half width, half depth, top, height of the forehead
    q = p[(BASE['regions'] == 0)]; top = q[:, 1].max(); h = q[(q[:, 1] > top - 1.15)]; x = np.abs(h[:, 0]).max(); z0, z1 = h[:, 2].min(), h[:, 2].max(); return np.array([0, 0, (z0 + z1) / 2]), x, (z1 - z0) / 2, top
def helmet(p, col=(245, 185, 20), tilt=-6):
    c, x, z, top = headbox(p); rx, rz = x + .16, z + .20; y0 = top - .62; H = .86; prof = [(1.0, -.02), (1.0, .10), (.985, .28), (.93, .48), (.82, .66), (.64, .80), (.40, .90), (.16, .935), (.03, .94)]; n = 28
    def sq(a, r, y):
        ridge = .035 * max(0, 1 - abs(np.sin(a)) / .32) * min(1, max(0, (y - .15) * 3)) * (r > .3); return [np.sin(a) * r * rx, y0 + y * H / .94 + ridge * 1.6, c[2] + np.cos(a) * r * rz + 0]
    P, F = lathe(prof, n, sq); b = len(P)          # brim: longer over the eyes
    ring = []
    for k, (e, dy) in enumerate([(1.0, .02), (1.06, .0), (1.0, -.035)]):
        for i in range(n):
            a = i / n * 2 * np.pi; f = max(0, np.cos(a)); ex = (.10 + .46 * f ** 2) * (k > 0) * (1 if k == 1 else .85); ring.append([np.sin(a) * (rx + ex * .55), y0 + dy - .10 * f ** 2 * (k > 0), c[2] + np.cos(a) * (rz + ex)])
    P += ring
    for k in range(2):
        for i in range(n): u, v = b + k * n + i, b + k * n + (i + 1) % n; F.append([u + n, v + n, v, u])
    P = np.array(P); t = rot([1, 0, 0], tilt); o = np.array([0, y0, c[2]]); P = (P - o) @ t.T + o; return [solid('helmet', P, F, 'head', region='out', stiff=1, fit=None, solid=1, far=2.2, edge=0, col=(158, 158, 158)) | dict(hides=1)]
def under_helmet(h, p, y):         # hair ends under the rim
    return [only(d, lambda c, f: d['p'][f][:, 1].max() < y) for d in h]
def vest(p, J, over, m=.10):
    """Safety vest: a straight hem over the hips, round arm holes, a V in front; everything cut straight through the faces."""
    NK = J['neck01____head'][1]; sh = J['upperarm01.L____head']; hip = J['upperleg01.L____head'][1]; hem = hip - .05; nc = np.array([0, NK + .02, J['neck01____head'][2] + .10]); d = shell(p, lambda c, q: c[1] > -2.6 and c[1] < 8, lambda q, O: np.full(len(q), .02), 0, name='vest', region='fix', fit=m, far=.6); q = d['p']; n = normals(q, d['faces'])
    d['p'] = q + n * np.interp(q[:, 1], [hem - .3, hem + 1.6, NK - 1.2, NK], [.26, .24, .17, .10])[:, None]; d = ease(d, 9); y = d['p'][:, 1]; t = tree(over['p'], over['faces'])
    a = np.array([sh[0] + .32, sh[1] - .22, sh[2]]); hole = lambda q: np.linalg.norm((np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1) - a) * [1.05, .80, .80], axis=1) - .74; d = cut(d, hole); d = pieces(d)[0]        # without the arms
    d = cut(d, lambda q: q[:, 1] - hem); d = cut(d, lambda q: np.where((np.abs(q[:, 0]) < 1.5) & (q[:, 1] > NK - 1.6), np.minimum(np.linalg.norm((q - nc) * [1, 1, .94], axis=1) - .98, 4 * (NK + .05 - q[:, 1])), 1.)); d = cut(d, lambda q: np.where((q[:, 2] > nc[2] + .1) & (q[:, 1] > NK - 1.75), (np.abs(q[:, 0]) - .58 * (q[:, 1] - (NK - 1.60))), 1.)); d = max(pieces(d), key=lambda x: len(x['faces'])) if 0 else d
    q = d['p']; fr = [q[f][:, 2].mean() > nc[2] - .25 for f in d['faces']]; UV = []; FU = []; k = 0
    for f, z in zip(d['faces'], fr): UV.append(np.stack([(.25 if z else .75) + q[f][:, 0] / 10 * (1 if z else -1), .5 + q[f][:, 1] / 16], 1)); FU.append(np.arange(k, k + len(f))); k += len(f)
    d = dict(d, uv=np.concatenate(UV), fuv=FU); d['rim'] = lambda q: .85 * ((np.abs(hole(q)) < .09) | (np.abs(q[:, 1] - hem) < .07)); return d
def boots(p, name, col, short=1, **o):
    d = wear(name, p, 'fix', fit=None, stiff=1, **o); an = joints(p)['foot.L____head'][1] + .35; y = d['p'][:, 1]; d['p'][:, 1] = np.where(y > an, an + (y - an) * short, y); d['im'] = grade(d['im'], 0, 1); a = np.asarray(d['im'].convert('L')).astype('f4'); a = a / max(1, np.median(a)); a = np.clip(1 + (a - 1) * .5, .5, 1.6); d['im'] = Image.fromarray((np.clip(a[..., None] * np.array(col), 0, 1) * 255).astype('u1')).convert('RGBA'); return d

# ---------------------------------------------------------------- brush: colour by place on the body
def noise(P, f, seed=0):         # smooth noise in space
    r = np.random.default_rng(seed); o = 0
    for i in range(5): k = r.normal(0, f, 3); o = o + np.sin(P @ k + r.random() * 6.28)
    return o / 3
def band(x, c, w, e=.012): return np.clip((w / 2 - np.abs(x - c)) / e + .5, 0, 1)
def lay(im, on, m, col, k=1): m = (m * on * k)[..., None]; im[..., :3] = im[..., :3] * (1 - m) + np.array(col, 'f4') * m
def paint(c, parts, im, J, p):
    by = {d['name']: maps(d, A) for d in parts if d['name'] in ('vest', 'body', 'worktop', 'worklow', 'helmet', 'eyes') or d.get('brush')}
    for d in parts:
        if d['name'] == 'vest':
            on, P, N = by[d['name']]; x, y, z = P[..., 0], P[..., 1], P[..., 2]; f = N[..., 2] > 0; base = c['vest']; im[on, :3] = np.array(base); im[on, 3] = 1; hem = d['P'][:, 1].min(); mid = (joints(p)['spine02____head'][1]); sh = d['P'][:, 1].max()
            w = .40; ys = hem + 1.42; tape = np.maximum(band(y, ys, w), band(np.abs(x), .86, w) * (y > ys)); edge = np.maximum(band(y, ys, w + .12), band(np.abs(x), .86, w + .12) * (y > ys)) * (1 - tape); g = .66 + .05 * noise(P, 9, 3) + .02 * np.sign(np.sin(x * 60 + y * 60) * np.sin(x * 60 - y * 60)); lay(im, on, edge, np.array(base) * .80); 
            for i in range(3): im[..., i] = np.where(on, im[..., i] * (1 - tape) + (g * (1, 1.01, 1.0)[i]) * tape, im[..., i])
            pk = f * band(np.abs(x), .84, .84, .02) * band(y, hem + .62, .74, .02); pin = f * band(np.abs(x), .84, .78, .02) * band(y, hem + .62, .68, .02); lay(im, on, pk - pin, np.array(base) * .55); lay(im, on, f * band(np.abs(x), .84, .84, .02) * band(y, hem + .82, .035, .015), np.array(base) * .5); lay(im, on, f * band(x, .0, .03, .015) * (y < sh - .9), np.array(base) * .45); lay(im, on, band(y, hem + .03, .05), np.array(base) * .7); s = 1 + .06 * noise(P, 3, 8); im[on, :3] *= s[on][:, None]
        if d['name'] == 'body':
            on, P, N = by['body']; 
            if c.get('stubble'):
                k, col = c['stubble']; e = J['eye.L____head'] if 'eye.L____head' in J else None; my = c['_mouth']; x, y, z = P[..., 0], P[..., 1], P[..., 2]; lipd = np.hypot(x / .30, (y - my[1]) / .115); jaw = np.clip((my[1] + .30 + .28 * np.clip(np.abs(x) - .32, 0, 1) * 1.6 - y) / .14, 0, 1) * np.clip((y - (my[1] - 1.02)) / .28, 0, 1) * np.clip((z - (my[2] - 1.05)) / .30, 0, 1); nose = np.clip((np.hypot(x / .22, (y - my[1] - .42) / .20) - .9) / .3, 0, 1); m = jaw * nose * np.clip((lipd - .95) / .35, 0, 1); r = np.random.default_rng(1).random((A, A)); lay(im, on, m * (.65 + .5 * r), np.array(col), k)
            if c.get('tee'):         # an undershirt in the open collar
                e = J['neck01____head']; q = np.clip((e[1] - .22 - .30 * np.clip(P[..., 2] - e[2], 0, 1.2) - P[..., 1]) / .05, 0, 1) * (np.abs(P[..., 0]) < 1.5); lay(im, on, q, c['tee']); lay(im, on, q * band(np.abs(e[1] - .22 - .30 * np.clip(P[..., 2] - e[2], 0, 1.2) - P[..., 1]), .08, .14), np.array(c['tee']) * .82)
            if c.get('scalp'):       # short hair is also a shade on the skin
                k, col = c['scalp']; T = c['_top']; x, y, z = P[..., 0], P[..., 1], P[..., 2]; m = np.clip((y - (T - .52 - .55 * np.clip((c['_front'] - .75 - z) / .7, 0, 1.6))) / .10, 0, 1); r = np.random.default_rng(2).random((A, A)); lay(im, on, m * (.8 + .3 * r), np.array(col), k)
        if d.get('brush'): d['brush'](im, *by[d['name']], d)
    return im
def rib(a, axis_len, col): return a
def fleece(col, cuffs=1, seed=0, hem=True, neck=True):       # plain sweatshirt cloth with ribbed cuffs, hem and neckline
    def f(im, on, P, N, d):
        g = im[..., :3] @ np.array([.3, .59, .11], 'f4'); g = g / max(.05, np.median(g[on])); k = 1 + (g - 1) * d.get('fold', .35) + .02 * noise(P, 26, seed) + .015 * np.random.default_rng(seed).normal(0, 1, g.shape); y0 = d['P'][:, 1].min(); body = np.abs(P[..., 0]) < 1.75; ang = np.arctan2(P[..., 0], P[..., 2]); r = np.zeros_like(k)
        if hem: b = np.clip((y0 + .50 - P[..., 1]) / .03, 0, 1) * body; r = np.maximum(r, b); k = k * (1 - .10 * b * (.5 + .5 * np.sin(ang * 150))); k = k * (1 - .22 * band(P[..., 1], y0 + .50, .04) * body)
        if cuffs:
            for s in (1, -1):
                a, b2 = d['_wr'][s], d['_el'][s]; v = a - b2; L = np.linalg.norm(v); t = ((P - b2) @ v) / L; q = np.clip((t - (L - .62)) / .03, 0, 1) * (P[..., 0] * s > 1.2); r = np.maximum(r, q); an = np.arctan2(P[..., 2] - a[2], (P[..., 0] - a[0])); k = k * (1 - .12 * q * (.5 + .5 * np.sin(an * 46))); k = k * (1 - .25 * band(t, L - .62, .045) * (P[..., 0] * s > 1.2))
        im[on, :3] = np.clip(np.array(col)[None] * k[on][:, None], 0, 1)
    return f

def ribbed(col, seed=0, cuffs=1, hem=True):        # fleece with a knitted band round the neckline
    g = fleece(col, seed=seed, cuffs=cuffs, hem=hem)
    def f(im, on, P, N, d):
        g(im, on, P, N, d); n = d['_nd'](P); m = np.clip((.24 - n) / .02, 0, 1); an = np.arctan2(P[..., 0], P[..., 2]); k = (1 - .10 * m * (.5 + .5 * np.sin(an * 80))) * (1 - .22 * band(n, .25, .035)); im[on, :3] *= k[on][:, None]; im[on, 3] = 1
    return f
def knitted(kind, hem=.30, cuff=.94, neck=.90, tee=None, polo=None, hood=None, **o):        # sweatshirt, T-shirt or polo with clean edges
    def f(p, J, c, out):
        L = []; long_ = cuff > .5
        if tee: t = knit(p, J, 'tee', hem - .13, -.45, neck - .10, .30, .0, region='fix', kind='tee'); t['brush'] = lambda im, on, P, N, d: (im.__setitem__((on, slice(0, 3)), np.array(tee) * (1 + .02 * noise(P, 22, 5)[on][:, None])), im.__setitem__((on, 3), 1)); L.append(t)
        d = knit(p, J, kind, hem, cuff, neck, 1 if long_ else .8, long_=0 if long_ else 1, region='top', kind='top', **o); d['brush'] = ribbed((GREY,) * 3, cuffs=long_, hem=long_); L.append(d)
        if hood:       # the hood and its strings lie on the shoulders
            NK = J['neck01____head'][1]; r = unlined(only(wear('elvs_hooded_sweat_jacket1', p, 'top', kind='hood', fit=.03, pre=99999), lambda q, f: q[1] > NK - 2 and abs(q[0]) < 2.2), p); r = round_(r, J, 1.42, -.62); r['im'] = dye(r['im'], GREY, .5); r = dict(thin(r, 1800), name='hood', solid=1); L.append(r)
        if polo:
            r = pieces(wear('namuhekam_male_polo_shirt', p, 'top', kind='collar', fit=.05, over=kind, pre=99999)); r = [x for x in r if x['p'][np.concatenate(x['faces'])][:, 1].min() > 5.5 and len(x['faces']) > 50][0]; r['im'] = dye(r['im'], GREY, .5); r.update(solid=1, stiff=1); L.append(r); g = d['brush']
            def b(im, on, P, N, d_): g(im, on, P, N, d_); y1 = J['neck01____head'][1]; m = (N[..., 2] > .2) * (P[..., 1] > y1 - 1.5) * (P[..., 1] < y1 + .3); im[on, :3] *= (1 - .3 * m * band(np.abs(P[..., 0]), .16, .03))[on][:, None]; q = sum(np.hypot(P[..., 0], P[..., 1] - y1 + z) < .035 for z in (.85, 1.2)); lay(im, on, m * q, (.86, .86, .84))
            d['brush'] = b
        return L
    return f
def suited(p, J, c, out):       # the shirt is a layer of its own under the jacket
    L = pieces(wear('mindfront_m_suit_01', p, 'fix', kind='top', fit=None, pre=99999)); L = [dict(x, im=grade(x['im'], 1, 1.25, (.9, 1, 1.25))) for x in L if len(x['faces']) > 100]; lo = lambda x: x['p'][np.concatenate(x['faces'])]; jk = [x for x in L if np.abs(lo(x)[:, 0]).max() > 4][0]; tr = [x for x in L if lo(x)[:, 1].min() < -5][0]; st = [x for x in L if x is not jk and x is not tr]
    return [dict(thin(tr, 2600), name='suit trousers', kind='low'), dict(thin(join(*st), 2600), name='suit shirt', kind='tee'), dict(thin(unlined(jk, p), 2600), name='suit jacket', kind='top')]
def tuckin(d, b, p):         # trousers end inside the boots, with a little fullness above them
    top = b['p'][:, 1].max(); q = d['p']; J = joints(p); d = only(d, lambda c, f: c[1] > top - .95)
    for s, x in (('L', 1), ('R', -1)):
        a, k = J[f'foot.{s}____head'], J[f'lowerleg01.{s}____head']; m = (q[:, 0] * x > 0) & (q[:, 1] < top + .9); t = np.clip((q[:, 1] - a[1]) / (k[1] - a[1]), 0, 1)[:, None]; ax = a + (k - a) * t; bx = b['p'][(b['p'][:, 0] * x > 0) & (b['p'][:, 1] > top - .4)]; rb = np.linalg.norm((bx - bx.mean(0))[:, [0, 2]], axis=1).mean(); c = bx.mean(0); u = np.clip((top + .10 - q[:, 1]) / .25, 0, 1)[:, None]; v = q - c; r = np.linalg.norm(v[:, [0, 2]], axis=1)[:, None] + 1e-6; z = q.copy(); z[:, [0, 2]] = c[[0, 2]] + v[:, [0, 2]] * np.minimum(1, rb * .90 / r); q = np.where(m[:, None], q * (1 - u) + z * u, q); puff = np.exp(-((q[:, 1] - top - .32) / .26) ** 2)[:, None] * .10 * m[:, None]; q[:, [0, 2]] += v[:, [0, 2]] / r * puff
    return dict(d, p=q)
# ---------------------------------------------------------------- faces
_SL = [('nose/nose-scale-horiz', .5), ('nose/nose-scale-vert', .45), ('nose/nose-scale-depth', .45), ('nose/nose-hump', .5), ('nose/nose-curve', .5), ('nose/nose-point-width', .5), ('nose/nose-base', .4), ('chin/chin-width', .5), ('chin/chin-height', .45), ('chin/chin-prominent', .4), ('chin/chin-bones', .5), ('cheek/cheek-volume', .6), ('cheek/cheek-bones', .5), ('eyes/eye-scale', .35), ('eyes/eye-height2', .35), ('mouth/mouth-scale-horiz', .4), ('mouth/mouth-lowerlip-volume', .5), ('mouth/mouth-upperlip-volume', .5), ('head/head-scale-horiz', .3), ('head/head-scale-vert', .3), ('head/head-scale-depth', .3), ('forehead/forehead-scale-vert', .4), ('ears/ear-scale', .5)]
def rf(seed, **o):        # a face of its own
    r = np.random.default_rng(seed); f = {n: float(np.clip(r.normal(0, .6), -1, 1) * a) for n, a in _SL}; h = ['oval', 'round', 'rectangular', 'square', 'triangular', 'diamond', 'invertedtriangular'][int(r.integers(7))]; f['mouth/mouth-angles'] = float(r.uniform(.25, .7)); f['eyebrows/eyebrows-angle'] = -float(r.uniform(.2, .6)); f['eyebrows/eyebrows-trans'] = float(r.uniform(.1, .5)); f['head/head-' + h] = float(r.uniform(.2, .55)); f.update(o); return f
# ---------------------------------------------------------------- whole outfits, from the skin outwards
GREY = .62
def it(name, kind, region='fix', **o): return dict(name=name, kind=kind, region=region, **o)
def outfit(*L):
    def f(p, J, c):
        out = []
        for s in L:
            s = dict(s); n = s.pop('name'); g = s.pop('g', None); st = s.pop('stub', None); sk = s.pop('skirt', 0); cut = s.pop('cut', None); tc = s.pop('tie', None); con = s.pop('con', .8); ln = s.pop('lined', 0); o_ = s.get('pre', 2600); s.update(dict(pre=99999) if ln else {}); puff = s.pop('puff', 0); hm = s.pop('hem', None); 
            if callable(n): r = n(p, J, c, out); out += r if isinstance(r, list) else [r]; continue
            reg = s.pop('region'); s.setdefault('fit', None if s['kind'] in ('shoes', 'boots', 'glasses') else .04); d = wear(n, p, reg, **s)
            if s['kind'] == 'glasses': d.update(fit=None, stiff=1, hides=0, solid=1, thin=0, edge=.2)
            if s['kind'] in ('shoes', 'boots'): d.update(stiff=1)
            if reg in ('top', 'low', 'out'): d['im'] = dye(d['im'], GREY, con)
            if g: d['im'] = grade(d['im'], *g)
            if ln: d = thin(unlined(d, p), o_)
            if tc: d['im'] = tie(d['im'], *tc)
            if cut: d = only(d, lambda q, f: cut(q, J))
            if puff: nn = normals(d['p'], d['faces']); O = d['p']; d['p'] = d['p'] + nn * puff
            if sk: d = skirtweights(d, J)
            out.append(d)
        return out
    return f
def worksuit(p, J, col, region, brush=None):      # trousers and collar of a work suit, the jacket itself cut like the other tops
    NK = J['neck01____head'][1]; hip = J['upperleg01.L____head'][1]; a = wear('male_casualsuit01', p, region, kind='low', fit=None, pre=99999); a['im'] = dye(a['im'], 1 if region == 'fix' else GREY, .75, col); lo = dict(thin(only(a, lambda q, f: q[1] < hip + .75), 2600), name='work trousers'); kr = dict(only(a, lambda q, f: q[1] > NK - .9 and abs(q[0]) < 1.4), name='work collar', kind='collar'); kr = thin(round_(kr, J, 1.12, -.42), 900); kr.update(solid=1, fit=.02)
    t = knit(p, J, 'work jacket', -.10, .97, .98, .9, .04, region=region, kind='top'); g = fleece(np.array(col) * (1 if region == 'fix' else GREY), hem=False)
    def br(im, on, P, N, d):
        g(im, on, P, N, d); im[on, 3] = 1
        if brush: brush(im, on, P, N, d)
    t['brush'] = br; t['fit'] = .03; return lo, t, kr
def shafts(b, J, n=14):       # round boot legs with a clean edge in place of the thin torn ones; the foot stays
    q = b['p']; top = q[:, 1].max(); cut = J['foot.L____head'][1] + .42; f = only(b, lambda c, g: c[1] < cut); kd = cKDTree(q); P = [q]; UV = [b['uv']]; Wt = [b['w']]; F = list(f['faces']); FU = list(f['fuv']); np_, nu = len(q), len(b['uv']); u0 = np.array([.5, .5]); a = np.arange(n) / n * 2 * np.pi
    for s in 'LR':
        sg = 1 if s == 'L' else -1; an, kn = J[f'foot.{s}____head'], J[f'lowerleg01.{s}____head']; r = q[(q[:, 0] * sg > 0) & (np.abs(q[:, 1] - cut + .12) < .22)]; c0 = (r.min(0) + r.max(0)) / 2; h0 = (r.max(0) - r.min(0)) / 2 + .01; tp = q[(q[:, 0] * sg > 0) & (q[:, 1] > top - .4)]; c1 = (tp.min(0) + tp.max(0)) / 2; h1 = max(.50, float(np.median(np.linalg.norm((tp - tp.mean(0))[:, [0, 2]], axis=1))))
        prof = [(0, 0, 0), (.12, .10, 0), (.35, .45, 0), (.62, .85, 0), (.90, 1, 0), (.905, 1, .035), (1, 1, .035), (1, 1, -.05), (.93, 1, -.09)]; R = []
        for t, m, e in prof:
            y = cut - .14 + (top - cut + .14) * t; m = m * m * (3 - 2 * m); ce = c0 + (c1 - c0) * m; rx = h0[0] + (h1 - h0[0]) * m + e; rz = h0[2] + (h1 - h0[2]) * m + e; R.append(np.stack([ce[0] + np.sin(a) * rx, np.full(n, y), ce[2] + np.cos(a) * rz], -1))
        R = np.concatenate(R); P.append(R); Wt.append(b['w'][kd.query(R)[1]]); m = len(prof); UV.append(np.stack([u0[0] + .02 * np.tile(np.sin(a), m), u0[1] + .03 * np.repeat(np.arange(m) / m, n)], -1))
        for j in range(m - 1):
            for i in range(n): x, z = j * n + i, j * n + (i + 1) % n; g = np.array([x, z, z + n, x + n]); F.append(g + np_); FU.append(g + nu)
        np_ += len(R); nu += len(R)
    return dict(b, p=np.concatenate(P), w=np.concatenate(Wt), uv=np.concatenate(UV), faces=F, fuv=FU)
def worker(p, J, c):
    lo, t, kr = worksuit(p, J, c.get('suit', (.105, .135, .22)), 'fix', armband); b = boots(p, 'scailman_semitransparent_water_boots', (.050, .050, .055), .72, kind='boots'); return [tuckin(lo, b, p), shafts(b, J), t, kr, vest(p, J, t)] + helmet(p)
def overall(im, on, P, N, d):      # belt seam, zip and two breast pockets
    y0 = d['P'][:, 1].min(); y1 = d['P'][:, 1].max(); f = N[..., 2] > .1; x = np.abs(P[..., 0]); y = P[..., 1]; k = 1 - .30 * band(y, y0 + .30, .04) * (x < 1.9) - .35 * f * band(P[..., 0], 0, .05); q = y1 - 1.75; box = band(x, .85, .74, .02) * band(y, q, .74, .02); k = k - .35 * f * (box - band(x, .85, .68, .02) * band(y, q, .68, .02)) - .3 * f * box * band(y, q + .18, .03); im[on, :3] *= np.clip(k, .3, 1)[on][:, None]
def round_(d, J, R, up=-9): nc = np.array([0, J['neck01____head'][1] + .02, J['neck01____head'][2] + .10]); d = cut(d, lambda q: R - np.linalg.norm((q - nc) * [1, 1, .9], axis=1)); return cut(d, lambda q: q[:, 1] - nc[1] - up) if up > -9 else d        # a piece round the neck with a clean edge
def armband(im, on, P, N, d):       # silver bands round the upper arms, as on the suit in the photo
    for s in (1, -1):
        e = d['_el'][s]; w = d['_wr'][s]; m = (P[..., 0] * s > 1.25) * band(P[..., 1], e[1] + 1.05, .42); lay(im, on, m, (.64, .65, .66), .95)
def coverall(p, J, c): lo, t, kr = worksuit(p, J, (1, 1, 1), 'low', overall); return [lo, boots(p, 'mindfront_shoes_oxford_male', (.06, .05, .045), kind='shoes'), t, kr] + helmet(p)
def flared(length, wide, waist=.62, n=30, m=9, folds=.05, print_=0):       # a skirt spun round the figure: from the waist down, wide enough for both legs
    def f(p, J, c, out):
        hip = J['upperleg01.L____head'][1]; T = tree(p, body(p, [], list(range(10)))['faces']); z0 = J['spine05____head'][2] if 'spine05____head' in J else 0; Y = np.linspace(hip + waist, hip + waist - length, m); a = np.arange(n) / n * 2 * np.pi; R = np.zeros((m, n)); kd = cKDTree(p); 
        for i, y in enumerate(Y):
            for j, g in enumerate(a):
                v = Vector((np.sin(g), 0, np.cos(g))); h = T.ray_cast(Vector((0, y, z0)) + v * 2.6, -v, 2.6); R[i, j] = 2.6 - h[3] if h[0] is not None else 0
            r = R[i]; r = np.where(np.abs(r) > 2.1, 0, r); r = np.max([np.roll(r, s) * np.cos(s * 2 * np.pi / n) for s in range(-5, 6)], 0) if i > 1 else np.maximum(r, np.median(r)); R[i] = np.mean([np.roll(r, s) for s in (-1, 0, 1)], 0)
        for i in range(1, m): R[i] = np.maximum(R[i], R[i - 1] * (1 + .0 * i))
        t = np.linspace(0, 1, m)[:, None]; R = R + .05 + wide * t ** 1.3 + folds * t * np.sin(a * 9)[None]; P = np.stack([np.sin(a)[None] * R, np.repeat(Y[:, None], n, 1), z0 + np.cos(a)[None] * R], -1).reshape(-1, 3); W_ = W[kd.query(P)[1]]; F = []; FU = []; UV = []; k = 0
        for i in range(m - 1):
            for j in range(n): q = [i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n]; F.append(np.array(q)); UV += [(j / n * .9 + .05, .9 - i / m * .5), (j / n * .9 + .05, .9 - (i + 1) / m * .5), ((j + 1) / n * .9 + .05, .9 - (i + 1) / m * .5), ((j + 1) / n * .9 + .05, .9 - i / m * .5)]; FU.append(np.arange(k, k + 4)); k += 4
        d = dict(name='skirt', kind='low', region='low', p=P, w=W_, faces=F, fuv=FU, uv=np.array(UV), hide=np.array([], int), im=Image.new('RGBA', (64, 64), (158, 158, 158, 255)), fit=None); y0 = Y[-1]
        def br(im, on, P, N, d_): g = GREY * (1 + .02 * noise(P, 24, 3) + .10 * np.sin(np.arctan2(P[..., 0], P[..., 2] - z0) * 9) * np.clip((Y[0] - P[..., 1]) / length, 0, 1)); g = g * (1 - .2 * band(P[..., 1], y0 + .12, .03)); t = np.arctan2(P[..., 0], P[..., 2] - z0) * 15; v_ = P[..., 1] * 7; g = g * (1 + print_ * (np.clip((np.sin(t + v_ * .5) * np.sin(t - v_ * .5) - .2) * 6, 0, 1) - .3)); im[on, :3] = g[on][:, None]; im[on, 3] = 1
        d['brush'] = br; return skirtweights(d, J)
    return f
def ringat(parts, y, off, n=28, h=.0):   # the outline of what is worn, at that height
    T = [tree(d['p'], d['faces']) for d in parts]; P = []; 
    for i in range(n):
        a = i / n * 2 * np.pi; v = Vector((np.sin(a), 0, np.cos(a))); r = .9
        for t in T:
            for dy in (-.12, 0, .12):
                q = Vector((0, y + dy, -.05)) + v * 3; k = t.ray_cast(q, -v, 2.9)
                if k[0] is not None and k[3] < 2.9: r = max(r, 3 - k[3])
        P.append(r + off)
    P = np.array(P); P = np.minimum(P, 1.9); 
    for _ in range(3): P = P * .5 + (np.roll(P, 1) + np.roll(P, -1)) * .25
    return P
def strap(name, parts, y, h, off, bone, col, n=28, **o):
    r = ringat(parts, y, off, n); V = []; F = []
    for dy, e in ((-h / 2, -.05), (-h / 2, 0), (h / 2, 0), (h / 2, -.05)):
        for i in range(n): a = i / n * 2 * np.pi; V.append([np.sin(a) * (r[i] + e), y + dy, -.05 + np.cos(a) * (r[i] + e)])
    for j in range(3):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; F.append([a, b, b + n, a + n])
    return solid(name, V, F, bone, col=col, stiff=1, fit=None, solid=1, edge=0, region='fix', **dict(dict(hides=0), **o)), r
def boxes(name, L, bone, **o):       # little things: (x0, y0, z0, x1, y1, z1, colour)
    V = []; F = []; uv = []; im = Image.new('RGB', (len(L) * 4, 4))
    for k, (x0, y0, z0, x1, y1, z1, col) in enumerate(L):
        b = len(V); V += [[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; F += [[b + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; uv += [[(k + .5) / len(L) + (.1 if i & 4 else -.1) / len(L), .4 + .2 * (i & 1)] for i in range(8)]; im.paste(col, (k * 4, 0, k * 4 + 4, 4))
    d = solid(name, V, F, bone, uv, region='fix', stiff=1, fit=None, solid=1, edge=0, hides=0, **o); d['im'] = im.convert('RGBA').resize((len(L) * 16, 16), Image.NEAREST); return d
def peaked(p):
    c, x, z, top = headbox(p); n = 26; rx, rz = x + .10, z + .13; y0 = top - .60; navy = (13, 17, 36); out = []
    def sq(a, r, y): f = np.cos(a); return [np.sin(a) * r * rx, y0 + y + .10 * f * (y > .3), c[2] + f * r * rz]
    P, F = lathe([(1.0, -.02), (1.0, .26), (1.22, .52), (1.18, .62), (.8, .70), (.05, .74)], n, sq); out.append(solid('cap', P, F, 'head', region='fix', col=navy, stiff=1, fit=None, solid=1, far=2, edge=0, hides=0))
    P, F = lathe([(1.015, .0), (1.02, .21)], n, sq, 0); out.append(solid('capband', P, F, 'head', region='fix', col=(8, 8, 12), stiff=1, fit=None, solid=1, edge=0, hides=0)); V = []; F = []
    for j in range(3):
        for i in range(13): a = (i / 12 - .5) * 2.3; k = j / 2; e = .62 * np.cos(a * .68) * k; V.append([np.sin(a) * (rx + e * .5), y0 + .02 - .22 * k * np.cos(a * .6), c[2] + np.cos(a) * (rz + e)])
    F = [[j * 13 + i, j * 13 + i + 1, j * 13 + i + 14, j * 13 + i + 13] for j in range(2) for i in range(12)]; out.append(solid('peak', V, F, 'head', region='fix', col=(6, 6, 9), stiff=1, fit=None, solid=1, edge=0, hides=0)); out.append(boxes('star', [(-.13, y0 + .30, c[2] + rz * 1.10, .13, y0 + .56, c[2] + rz * 1.10 + .14, (200, 160, 60))], 'head')); return out
def tie(im, shirt, col):         # the shirt with a tie: both in plain colours, the small white piece is the collar's lining
    a = np.asarray(im).astype('f4') / 255; H, V = a.shape[:2]; l = a[..., :3].mean(2, keepdims=True); o = np.zeros_like(a); o[..., 3] = 1; o[..., :3] = np.array(shirt); y, x = int(.28 * H), int(.49 * V); g = np.arange(V - x)[None, :, None] + np.arange(y)[:, None, None]; o[:y, x:, :3] = np.array(col) * (.85 + .6 * l[:y, x:] + .12 * (g // (V // 64) % 6 == 0)); m = np.clip((l - .3) / .2, 0, 1) * (np.arange(V)[None, :, None] < .4 * V) * (np.arange(H)[:, None, None] < .2 * H); o[..., :3] = o[..., :3] * (1 - m) + np.array(shirt) * 1.05 * m; return Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1'))
def police(p, J, c):
    t = wear(c.get('shirt', 'elvs_male_shirt_tie_tucked1'), p, 'fix', kind='top', fit=.04, pre=3200); t['im'] = tie(t['im'], c.get('blue', (.235, .315, .47)), (.05, .06, .11)); lo = wear('elvs_male_trouser', p, 'fix', kind='low', fit=None); lo['im'] = dye(lo['im'], 1, .6, (.055, .065, .12)); lo['brush'] = lambda im, on, P, N, d: lay(im, on, band(P[..., 2], .0, .16) * (np.abs(N[..., 0]) > .5) * (P[..., 1] < J['upperleg01.L____head'][1] - .2), (.03, .03, .05))
    sh = boots(p, 'mindfront_shoes_oxford_male', (.045, .04, .04), kind='shoes'); y = np.percentile(lo['p'][:, 1], 99) - .12; b, r = strap('belt', [t, lo], y, .46, .05, 'root', (14, 14, 16)); f = r[0] - .05; ch = joints(p)['spine01____head']; k = 7
    T = tree(t['p'], t['faces']); fr = lambda x, y: (lambda h: h[0].z if h[0] is not None else 1.)(T.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)), 6)); by = ch[1] + .25; z = fr(.72, by); zr = fr(-.8, by + .3); s = r[k] + 0
    ki = [(-.20, y - .19, f, .20, y + .19, f + .06, (150, 150, 150)), (-s - .20, y - .75, -.35, -s + .06, y + .20, .20, (12, 12, 14)), (-s - .16, y + .1, -.22, -s + .02, y + .42, .02, (22, 22, 25)), (s - .10, y - .20, -.30, s + .20, y + .28, .12, (14, 14, 16)), (.55, y - .2, r[4] * .80, .95, y + .22, r[4] * .80 + .25, (13, 13, 15))]; up = [(.58, by - .16, z - .02, .84, by + .16, z + .05, (205, 165, 60)), (-.92, by + .1, zr - .02, -.68, by + .52, zr + .16, (18, 18, 20)), (-.72, by + .5, zr + .02, -.68, by + .85, zr + .07, (18, 18, 20))]
    return [sh, lo, t, b, boxes('kit', ki, 'root'), boxes('kit2', up, 'spine01')] + peaked(p)
def ballcap(p, J, c, out):
    d = wear('toigo_maga_hat', p, 'out', kind='cap', fit=None, stiff=1, solid=1, pre=700, far=2); d['im'] = Image.new('RGBA', (32, 32), (158, 158, 158, 255)); return d
def belt(p, J, c, out): lo = [d for d in out if d['region'] == 'low' or d.get('kind') == 'low'][0]; return strap('belt', out, np.percentile(lo['p'][:, 1], 99) - .10, .34, .04, 'root', (50, 32, 22))[0]
