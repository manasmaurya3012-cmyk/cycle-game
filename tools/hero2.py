"""The player: a young man with a face of his own, wavy brown hair, beige sweatshirt over a white T-shirt, navy joggers, white trainers. Kit: folk.py, wardrobe.py
-> assets/man.bin + man.json (figure, hair, bones with fingers), man.webp, man_n.webp, man_r.webp, manhair.webp
usage: SCRATCH=dir python hero2.py [hair]      hair: only the hair again. Clothes: MakeHuman community packs, see CREDITS in README"""
import sys, time, json; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import folk, wardrobe
from wardrobe import *
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt
from scipy.spatial import cKDTree
from hero_man import hairline
T0 = time.time(); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets/'); A = wardrobe.A = 2048; HA = 1024; bpy.ops.wm.read_factory_settings(use_empty=True)
# ---- bones: like the crowd's, plus collarbones and fingers
end = lambda s: [b for b in BN if b.endswith('.' + s)]
HR = [('hips', None, 'pelvis.L', ['root', 'pelvis.L', 'pelvis.R', 'spine05']), ('spine', 'hips', 'spine04', ['spine04', 'spine03']), ('chest', 'spine', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R']), ('neck', 'chest', 'neck01', ['neck01', 'neck02']), ('head', 'neck', 'neck03', None)]
for s in 'LR':
    f = lambda *n: [f'finger{a}-{b}.{s}' for a in range(2, 6) for b in n]
    HR += [(f'clav{s}', 'chest', f'clavicle.{s}', [f'clavicle.{s}', f'shoulder01.{s}']), (f'uarm{s}', f'clav{s}', f'upperarm01.{s}', [f'upperarm01.{s}', f'upperarm02.{s}']), (f'farm{s}', f'uarm{s}', f'lowerarm01.{s}', [f'lowerarm01.{s}', f'lowerarm02.{s}']),
           (f'hand{s}', f'farm{s}', f'wrist.{s}', [f'wrist.{s}'] + [b for b in end(s) if b.startswith('metac')]), (f'fa{s}', f'hand{s}', f'finger3-1.{s}', f(1)), (f'fb{s}', f'fa{s}', f'finger3-2.{s}', f(2)), (f'fc{s}', f'fb{s}', f'finger3-3.{s}', f(3)), (f'ta{s}', f'hand{s}', f'finger1-1.{s}', [f'finger1-1.{s}']), (f'tb{s}', f'ta{s}', f'finger1-2.{s}', [f'finger1-2.{s}', f'finger1-3.{s}']),
           (f'thigh{s}', 'hips', f'upperleg01.{s}', [f'upperleg01.{s}', f'upperleg02.{s}']), (f'shin{s}', f'thigh{s}', f'lowerleg01.{s}', [f'lowerleg01.{s}', f'lowerleg02.{s}']), (f'foot{s}', f'shin{s}', f'foot.{s}', [f'foot.{s}']), (f'toe{s}', f'foot{s}', f'toe3-1.{s}', [b for b in end(s) if b.startswith('toe')])]
HN = [r[0] for r in HR]; RH = np.zeros((len(BN), len(HR)))
for i, r in enumerate(HR):
    for b in (r[3] or []): RH[BN.index(b), i] = 1
RH[RH.sum(1) == 0, HN.index('head')] = 1; TO19 = np.zeros((len(HR), 19))
for i, n in enumerate(HN): TO19[i, RN.index(n if n in RN else 'chest' if n.startswith('clav') else 'hand' + n[-1])] = 1
folk.R = RH
# ---- who
BEIGE = (.735, .665, .545); NAVY = (.128, .155, .228)
C = dict(sex='male', race='caucasian', old=.02, muscle=.56, weight=.42, height=.42, face={'head/head-oval': .45, 'head/head-scale-horiz': -.10, 'forehead/forehead-scale-vert': .10, 'nose/nose-scale-vert': .12, 'nose/nose-scale-horiz': -.28, 'nose/nose-hump': .12, 'nose/nose-point-width': -.20, 'nose/nose-base': .15, 'chin/chin-prominent': .18, 'chin/chin-width': .10, 'chin/chin-bones': .40, 'chin/chin-height': .10, 'cheek/cheek-bones': .45, 'cheek/cheek-volume': -.35, 'eyes/eye-scale': .16, 'eyes/eye-height2': .10, 'mouth/mouth-scale-horiz': .06, 'mouth/mouth-lowerlip-volume': .25, 'mouth/mouth-upperlip-volume': .12, 'mouth/mouth-angles': .42, 'eyebrows/eyebrows-trans': .10, 'eyebrows/eyebrows-angle': -.25, 'ears/ear-scale': -.12},
         skin='young_caucasian_male', tone=(.95, .885, .83), brows='eyebrow009', browcol=(.17, .115, .08), stubble=(.17, (.26, .19, .15)), hair=None)
def ribbed(col, seed): 
    g = fleece(col, seed=seed)
    def f(im, on, P, N, d):
        g(im, on, P, N, d); z = J['neck01____head']; r = np.hypot(P[..., 0], P[..., 2] - z[2]); y = P[..., 1]; m = np.clip((d['_ney'] - .0) / .02, 0, 1) if 0 else d['_col'](P); an = np.arctan2(P[..., 0], P[..., 2] - z[2]); k = 1 - .10 * m * (.5 + .5 * np.sin(an * 90)); im[on, :3] *= k[on][:, None]; e = d['_edge'](P); im[on, :3] *= (1 - .22 * e)[on][:, None]
    return f
def joggers(im, on, P, N, d):
    y0 = d['P'][:, 1].min(); y = P[..., 1]; g = 1 + .035 * noise(P, 24, 4) + .02 * np.random.default_rng(4).normal(0, 1, y.shape); c = np.clip((y0 + .40 - y) / .03, 0, 1); lx = np.abs(P[..., 0]) - np.interp(y, [y0, y0 + 4, y0 + 8], [.75, .95, 1.0]); an = np.arctan2(lx, P[..., 2]); g = g * (1 - .12 * c * (.5 + .5 * np.sin(an * 44))) * (1 - .25 * band(y, y0 + .40, .04)); side = band(np.arctan2(np.abs(P[..., 0]) - .9, P[..., 2] + .1), 1.57, .05, .02) * (y > y0 + .4) * (np.abs(P[..., 0]) > 1.0); g = g * (1 - .28 * side); hip = J['upperleg01.L____head'][1]
    a, b = np.array([1.05, hip + 1.05]), np.array([1.62, hip - .05]); v = b - a; q = np.stack([np.abs(P[..., 0]), y], -1); t = np.clip(((q - a) @ v) / (v @ v), 0, 1); dd = np.linalg.norm(q - a - t[..., None] * v, axis=-1); fr = N[..., 2] > -.1; g = g * (1 - .45 * fr * np.clip((.030 - dd) / .015, 0, 1)) * (1 - .15 * fr * band(dd, .085, .02)); fly = (N[..., 2] > .2) * band(P[..., 0], 0, .025, .01) * (y > hip - .3); g = g * (1 - .35 * fly); im[on, :3] = np.clip(np.array(NAVY)[None] * g[on][:, None], 0, 1); im[on, 3] = 1
def trainers(im, on, P, N, d):
    l = im[..., :3].mean(2); y0 = d['P'][:, 1].min(); im[on, :3] = (l[on, None] / max(.1, np.percentile(l[on], 80)) * .5 + .5) * np.array([.83, .81, .765]); y = P[..., 1] - y0; s = np.sign(P[..., 0]); z = P[..., 2]; F = J['foot.L____head']; u = (z - F[2]) / 1.5; k = band(y, .62 + .22 * np.sin(u * 2.4 + .3), .085, .02) * (np.abs(N[..., 0]) > .45) * np.clip((u + .45) / .05, 0, 1) * np.clip((.62 - u) / .05, 0, 1); lay(im, on, k, (.11, .11, .12)); sole = np.clip((.26 - y) / .03, 0, 1); lay(im, on, sole, (.88, .86, .82)); lay(im, on, band(y, .27, .03), (.45, .44, .42)); lay(im, on, np.clip((y - (F[1] - y0) - .12) / .03, 0, 1), (.90, .90, .89)); im[on, 3] = 1
p = shape(C); J = joints(p); q = p[BASE['regions'] == 0]; C['_top'] = cap_top(p); C['_front'] = q[:, 2].max(); C['_mouth'] = J['jaw____tail'] if not [k for k in J if 'oris' in k.lower()] else np.mean([v for k, v in J.items() if 'oris' in k.lower()], 0)
NK = J['neck01____head'][1]; ank = J['foot.L____head'][1]; print('neck', NK, 'ankle', ank, 'mouth', C['_mouth'])
def wearing():
    sh = wear('punkduck_tennis_shoes', p, 'fix', kind='shoes', fit=None, stiff=1, pre=4000); sh['brush'] = trainers
    lo = wear('toigo_wool_pants', p, 'low', kind='low', fit=None, pre=9000); lo['im'] = Image.new('RGBA', (64, 64), (255, 255, 255, 255)) if 0 else dye(lo['im'], GREY, .3); n = normals(lo['p'], lo['faces']); O = lo['p']; y = O[:, 1]; y0 = y.min(); hip = J['upperleg01.L____head'][1]; kn = J['lowerleg01.L____head'][1]
    loose = np.interp(y, [y0, y0 + .36, y0 + .55, y0 + 1.1, kn, kn + 1.6, hip + .2, hip + 1.2], [.0, .02, .17, .20, .12, .13, .08, .03]); q = O + n * loose[:, None]; c = (y < y0 + .42)       # full legs, gathered at the ankle
    lo['p'] = q; lo['brush'] = joggers
    # sweatshirt and T-shirt: cut from MakeHuman's helper surface, straight through the faces, so that every edge is clean
    wr = J['wrist.L____head']; el = J['lowerarm01.L____head']; sh_ = J['upperarm01.L____head']; v = wr - el; L = np.linalg.norm(v); hip = J['upperleg01.L____head'][1]; z0 = J['neck01____head'][2]
    ax = lambda q: np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1); alongarm = lambda q: ((ax(q) - el) @ v) / L ** 2; onarm = lambda q: np.clip((np.abs(q[:, 0]) - 1.75) / .5, 0, 1)
    nc = np.array([0, NK + .02, z0 + .10]); neckl = lambda q, R: np.where((np.abs(q[:, 0]) < 1.5) & (q[:, 1] > NK - 1.6), np.minimum(np.linalg.norm((q - nc) * [1, 1, .94], axis=1) - R, 4 * (NK + .12 - q[:, 1])), 1.)      # the neckline: a ball round the root of the neck is cut away
    def cloth(name, off, hem, dy, cuff, region, ease):
        d = shell(p, lambda c, q: c[1] > -3.2 and c[1] < 8, lambda q, O: np.full(len(q), .02), 0, name=name, region=region, kind=name, fit=None, pre=99999); q = d['p']; t = alongarm(q); arm = onarm(q); n = normals(q, d['faces']); trunk = np.interp(q[:, 1], [hem, hem + .42, hem + .75, hem + 1.7, NK - 1.6, NK - .7, NK], [.05, .07, .24, .20, .13, .07, .03]); sl = np.interp(t, [-1.5, -.6, 0, .6, .74, .84, .94], [.09, .15, .16, .18, .20, .03, .0]); pit = np.exp(-((np.abs(q[:, 0]) - 1.75) / .35) ** 2 - ((q[:, 1] - (sh_[1] - .75)) / .5) ** 2)
        d['p'] = q + n * ((trunk * (1 - arm) + sl * arm + .05 * pit) * ease + off)[:, None]; nb = [set() for _ in q]
        for f in d['faces']:
            for a, b in zip(f, np.roll(f, 1)): nb[a].add(int(b)); nb[b].add(int(a))
        nb = [np.array(sorted(x)) for x in nb]
        for _ in range(7):         # cloth bridges the hollows of the body
            m = np.array([d['p'][x].mean(0) if len(x) else d['p'][i] for i, x in enumerate(nb)]); keepn = np.clip((NK - .5 - d['p'][:, 1]) / .5, .15, 1)[:, None]; d['p'] = d['p'] + (m - d['p']) * .5 * keepn
        d = cut(d, lambda q: q[:, 1] - hem); d = cut(d, lambda q: neckl(q, dy)); d = cut(d, lambda q: np.where(np.abs(q[:, 0]) > 2.4, cuff - alongarm(q), 1.)); return unfold(d, sh_, el, wr)
    hem = hip + .30; te = cloth('tee', .0, hem - .13, .80, .2, 'fix', .30); te['brush'] = lambda im, on, P, N, d: im.__setitem__((on, slice(0, 4)), np.concatenate([np.array([.90, .89, .865]) * (1 + .02 * noise(P, 22, 5)[..., None]), np.ones(P.shape[:-1] + (1,))], -1)[on]); to = cloth('top', .05, hem, .90, .94, 'top', 1);
    nd = lambda P: (lambda q: np.where((np.abs(q[:, 0]) < 1.6) & (q[:, 1] > NK - 1.9), np.linalg.norm((q - nc) * [1, 1, .94], axis=1) - .90, 9.))(P.reshape(-1, 3)).reshape(P.shape[:-1]); to['_col'] = lambda P: np.clip((.27 - nd(P)) / .02, 0, 1); to['_edge'] = lambda P: band(nd(P), .28, .035); te['far'] = to['far'] = .3; rim = lambda R, h, c: lambda q: .9 * ((np.abs(neckl(q, R)) < .10) | (np.abs(q[:, 1] - h) < .07) & (np.abs(q[:, 0]) < 2.2) | (np.abs(q[:, 0]) > 2.4) & (np.abs(alongarm(q) - c) < .035)); to['rim'] = rim(.90, hem, .94); te['rim'] = rim(.80, hem - .13, 2); to['brush'] = ribbed(BEIGE, 0); return [sh, lo, te, to]
def lip(d, w):        # open edges turn inwards, so the cloth has a thickness
    T, U = d['T'], d['U']; e = {}
    for t, u in zip(T, U):
        for i in range(3): a, b = int(t[i]), int(t[(i + 1) % 3]); e.setdefault((min(a, b), max(a, b)), []).append((a, b, u[i], u[(i + 1) % 3]))
    n = normals(d['P'].astype('f8'), list(T)); P = list(d['P']); Ws = list(d['W']); new = {}; X = []; Y = []
    for l in e.values():
        if len(l) != 1: continue
        a, b, ua, ub = l[0]
        for x in (a, b):
            if x not in new: new[x] = len(P); P.append(d['P'][x] - n[x] * w); Ws.append(d['W'][x])
        X += [[b, a, new[a]], [b, new[a], new[b]]]; Y += [[ub, ua, ua], [ub, ua, ub]]
    return dict(d, P=np.array(P, 'f4'), W=np.array(Ws), T=np.concatenate([T, X]), U=np.concatenate([U, np.array(Y, U.dtype)]))
if 'hair' not in sys.argv:
    L = wearing(); ey_ = eyes(p, 'brown'); ey_['im'] = grade(ey_['im'], .62, .95); parts, J, st = assemble(p, [ey_, dict(wear(C['brows'], p, 'skin'), name='brows', region='skin', fit=None, hides=0, stiff=1, solid=1)] + L, skin=skinpic(C), open_=('wrists',)); print(st, len(parts), '%.0fs' % (time.time() - T0))
    mo = C['_mouth']; fc = lambda q: np.clip(.45 + .5 * (q[:, 2] > mo[2] - .75), 0, 1) * (q[:, 1] > mo[1] - .8) * (np.abs(q[:, 0]) < .8); T = dict(body=7000, eyes=9999, brows=60, shoes=2200, low=2900, tee=900, top=3800); out = []
    for d in parts: d['_wr'] = {1: J['wrist.L____head'], -1: J['wrist.R____head']}; d['_el'] = {1: J['lowerarm01.L____head'], -1: J['lowerarm01.R____head']}; out.append(simplify(d, T.get(d.get('kind') or d['name'], 1000), (lambda q: np.maximum(fc(q), .5 * (np.abs(q[:, 0]) > 4))) if d['name'] == 'body' else (lambda q, g=d.get('rim'): g(q)) if d.get('rim') else None))
    out = [lip(d, .05 if d.get('kind') == 'top' else .03) if d.get('kind') in ('top', 'tee') else d for d in out]
    for i, d in enumerate(out): d['rank'] = ranks(d, i)
    lay_ = [d for d in out if d['name'] != 'brows']; Q = np.concatenate([d['P'] for d in lay_]).astype('f8'); at = np.cumsum([0] + [len(d['P']) for d in lay_]); TT = np.concatenate([d['T'] + a for d, a in zip(lay_, at)]); rk = np.concatenate([np.full(len(d['P']), d['rank']) for d in lay_]); st1 = np.concatenate([np.full(len(d['P']), bool(d.get('stiff'))) for d in lay_]); W19 = np.concatenate([d['W'] for d in lay_]) @ TO19
    # the crowd's movements start from hanging arms, this figure from raised ones
    JR = {r[0]: J[r[2] + '____head'] for r in RIG}; JR['hips'] = JR['hips'] * [0, 1, 1]; AD = {n: np.eye(3) for n in RN}
    for s, x in (('L', 1), ('R', -1)):
        for n, m in (('uarm', 'farm'), ('farm', 'hand'), ('thigh', 'shin'), ('shin', 'foot')): AD[n + s] = arc(JR[m + s] - JR[n + s], np.array(DIR[n]) * [x, 1, 1])
        AD['hand' + s] = AD['farm' + s]
    from scipy.spatial.transform import Rotation as Ro
    fr = [None]
    for f in frames()[1:]: q4 = np.stack([(np.linalg.inv(AD[r[1]]) if r[1] else np.eye(3)) @ Ro.from_quat(f[2][i] / np.linalg.norm(f[2][i])).as_matrix() @ AD[r[0]] for i, r in enumerate(RIG)]); fr.append((f[0], f[1], Ro.from_matrix(q4).as_quat()))
    wr_, el_ = J['wrist.L____head'], J['lowerarm01.L____head']; ta = ((Q * np.where(Q[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]) - el_) @ (wr_ - el_)) / ((wr_ - el_) @ (wr_ - el_)); pins = np.where(rk == 0, np.maximum(np.clip((1.02 - np.linalg.norm((Q - [0, NK + .02, J['neck01____head'][2] + .10]) * [1, 1, .94], axis=1)) / .14 + np.clip((Q[:, 1] - NK - .3) / .2, 0, 1), 0, 1), np.where(np.abs(Q[:, 0]) > 2.4, np.clip((ta - .55) / .2, 0, 1), 0)), 0.); Q, poke = settle(Q, TT, W19, rk, st1, JR, fr=fr[::2], pins=pins, rounds=2); print('through', poke, '%.0fs' % (time.time() - T0))
    for d, a in zip(lay_, at): d['P'] = Q[a:a + len(d['P'])].astype('f4')
    # the skin in three: head, hands, the rest
    hd = [d for d in out if d['name'] == 'body'][0]; zc = hd['P'][hd['T']].mean(1); isH = (zc[:, 1] > NK - .9) & (np.abs(zc[:, 0]) < 1.3); hands = np.abs(zc[:, 0]) > 3; two = [dict(hd, name=n, T=hd['T'][m], U=hd['U'][m], dens=w) for n, m, w in (('body', isH, 2.6), ('hands', hands, 1.5), ('limbs', ~isH & ~hands, .4)) if m.any()]; i = [j for j, d in enumerate(out) if d is hd][0]; out[i:i + 1] = two
    im, dn = atlas(out, A, lambda d: d.get('dens', dict(eyes=2.4, brows=.3, top=.95, low=.8, shoes=1.1, tee=.3).get(d.get('kind') or d['name'], .6))); print('texel/dm %.0f %.0fs' % (dn, time.time() - T0))
    for d in out: d['uv_'] = d['U2']
    paint(C, out, im, J, p); from crowd import browpaint; browpaint(C, out, im, J)
    # ---- folds, weave and pores: height in tenths of a millimetre -> normals
    H = np.zeros((A, A), 'f4'); RO = np.full((A, A), .88, 'f4'); K_ = np.zeros((A, A), bool); LUM = {}
    for d in out:
        if d['name'] == 'brows': continue
        on, P, N = maps(d, A); K_ |= on; k = d.get('kind') or d['name']; w = np.random.default_rng(3).normal(0, 1, (A, A)).astype('f4'); fine = blur(w, .7); fine /= fine.std()
        def ridge(P, f, seed): v = noise(P, f, seed); return (1 - np.abs(np.clip(v, -1.5, 1.5))) ** 3
        if k == 'top':
            wr, el = d['_wr'], d['_el']; y0 = d['P'][:, 1].min(); h = np.zeros((A, A), 'f4')
            for s in (1, -1):
                v = wr[s] - el[s]; L = np.linalg.norm(v); t = ((P - el[s]) @ v) / L ** 2; arm = np.clip((P[..., 0] * s - 1.5) / .4, 0, 1); a = P - el[s] - t[..., None] * v; tw = a[..., 1] * 1.3 + a[..., 2] * .8; f1 = np.exp(-((t - .02) / .22) ** 2) * np.maximum(0, np.sin(t * 31 + tw * 2.2 + 1.2 * noise(P, 1.6, 11 + s))) ** 2; f2 = np.exp(-((t - .78) / .13) ** 2) * np.maximum(0, np.sin(t * 46 + tw * 1.8 + noise(P, 2, 13 + s))) ** 2; f3 = np.exp(-((t + 1.05) / .25) ** 2) * ridge(P * [1, 2.2, 1], 1.3, 15 + s); h += arm * (f1 * 1.3 + f2 * 1.2 + f3 * .9)
            b = np.clip((1.9 - np.abs(P[..., 0])) / .3, 0, 1); h += b * (ridge(P * [1.7, .5, 1], 1.1, 21) * .8 * np.clip((NK - 1.2 - P[..., 1]) / 1.5, .15, 1) + np.exp(-((P[..., 1] - y0 - .72) / .22) ** 2) * np.maximum(0, np.sin(P[..., 1] * 15 + np.abs(P[..., 0]) * 2.5 + 1.5 * noise(P, 1.4, 23))) ** 2 * 1.0); hb = np.clip((y0 + .52 - P[..., 1]) / .03, 0, 1) * b; h = h * (1 - .8 * hb) + .10 * fine * .8
        elif k == 'low':
            y0 = d['P'][:, 1].min(); y = P[..., 1]; kn = J['lowerleg01.L____head'][1]; hip = J['upperleg01.L____head'][1]; x = np.abs(P[..., 0]); g = lambda c, w: np.exp(-((y - c) / w) ** 2); wob = 1.4 * noise(P, 1.5, 31); h = g(kn, .7) * np.maximum(0, np.sin(y * 12 + x * 2 + wob)) ** 2 * 1.2 + g(y0 + .85, .42) * np.maximum(0, np.sin(y * 17 + x * 1.5 + wob)) ** 2 * 1.5 + g(hip - .1, .5) * np.maximum(0, np.sin(y * 8 - x * 7 + wob)) ** 2 * 1.1 + ridge(P * [1.4, .4, 1], 1.0, 33) * .6 + .08 * fine; RO[on] = .84
        elif k in ('body', 'hands', 'limbs'): l = im[..., :3].mean(2); h = (blur(l, .8) - blur(l, 5)) * 3.0 + .05 * fine; RO[on] = .55
        elif k == 'eyes': h = np.zeros((A, A), 'f4'); RO[on] = .22
        elif k == 'shoes': l = im[..., :3].mean(2); h = (blur(l, .7) - blur(l, 6)) * 2.0 + .04 * fine; RO[on] = .62
        else: h = .08 * fine + ridge(P, 1.2, 41) * .4
        H[on] = h[on]
        lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); LUM[k] = round(float(np.median(lin(im[on, :3]) @ [.3, .55, .15])), 4)
    # a little of the folds also in the colour: they shade themselves
    sm_ = blur(H, 9); im[..., :3] *= np.clip(1 + .05 * (H - sm_), .88, 1.08)[..., None]
    ii = distance_transform_edt(~K_, return_distances=False, return_indices=True); H = H[ii[0], ii[1]]; im = im[ii[0], ii[1]]; px = dn * 1.0; gy, gx = np.gradient(H); s = .15; Nn = np.stack([-gx * s * px / 10, gy * s * px / 10 * -1, np.ones_like(H)], -1); Nn[..., 1] = -gy * s * px / 10 * -1; Nn /= np.linalg.norm(Nn, axis=2, keepdims=True)
    P = []; N = []; T_ = []; U = []; W_ = []; G = []; n0 = 0; GR = dict(top=1, low=2, tee=3, shoes=4)
    for d in out:
        if d['name'] == 'brows': continue
        P.append(d['P']); N.append(normals(d['P'].astype('f8'), list(d['T']))); T_.append(d['T'] + n0); U.append(d['U2']); W_.append(d['W']); G.append(np.full(len(d['P']), GR.get(d.get('kind'), 0))); n0 += len(d['P'])
    P, N, T_, U, W_, G = [np.concatenate(x) for x in (P, N, T_, U, W_, G)]; us = np.unique(T_); mp = -np.ones(len(P), int); mp[us] = np.arange(len(us)); P, N, W_, G, T_ = P[us], N[us], W_[us], G[us], mp[T_]; ao = shade(P, N, T_, 32, 2.2); print('shade %.0fs' % (time.time() - T0))
    np.savez(SCRATCH + '/hero2.npz', P=P, N=N, T=T_, U=U, W=W_, G=G, ao=ao, p=p, lum=json.dumps(LUM)); print('lum', LUM)
    sv = lambda a, f, q, s=None: (lambda m: (m.resize((s, s), Image.LANCZOS) if s else m).save(OUT + f, quality=q, method=5))(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')))
    sv(im[..., :3], 'man.webp', 88); sv(Nn * .5 + .5, 'man_n.webp', 88, 1024); sv(np.stack([np.ones_like(RO), RO[ii[0], ii[1]], np.zeros_like(RO)], -1), 'man_r.webp', 84, 512)
# ---------------------------------------------------------------- hair: a dense undercoat and a few hundred wavy locks that fall from a soft side parting, over the ears and into the neck
D = np.load(SCRATCH + '/hero2.npz'); hreg = BASE['regions'] == 0; B = body(p, [], list(range(10))); O = POS0; kv = np.where((O[:, 1] > 5.2) & (np.abs(O[:, 0]) < 1.6))[0]; kd = cKDTree(p[kv]); df = (O - p)[kv]
def std(q): dd, ii = kd.query(q, k=5); w = 1 / (dd + .01) ** 2; return q + (df[ii] * w[..., None]).sum(-2) / w.sum(-1)[..., None]       # back to the standard head, where the hairline is known
HF = [np.array(f) for f in B['faces'] if O[f][:, 1].min() > 5.6 and np.abs(O[f][:, 0]).max() < 1.5]; ht = tree(p, HF); skull = [f for f in HF if np.abs(O[f][:, 0]).max() < .82 or O[f][:, 1].min() > 7.5]; st_ = tree(p, skull); rg = np.random.default_rng(12); top = C['_top']; cen = np.array([0, top - 1.05, p[kv][:, 2].mean() * .5 + .25]); hv = p[[i for f in skull for i in f]]; cen[2] = (hv[:, 2].min() + hv[:, 2].max()) / 2 - .12; PART = .22
def flow(q):          # which way hair wants to lie at a point of the head
    s = np.sign(q[0] - PART) or 1; fr = np.clip((q[2] - cen[2] - .15) / .8, 0, 1); bk = np.clip((cen[2] - q[2]) / .8, 0, 1); up = np.clip((q[1] - (top - .55)) / .5, 0, 1); return np.array([s * (1.0 - .75 * bk), -.65 + .55 * up * 0 - .5 * (1 - up), -.18 - .8 * bk + .10 * fr])
P = []; F = []; U = []; HN_ = []; TILES = 8
fs_ = [f for f in HF if (O[f][:, 1] > hairline(O[f][:, 0], O[f][:, 2]) - .10).all() and (np.abs(O[f][:, 0]).max() < .80 or O[f][:, 1].min() > 7.46)]; nb = normals(p, HF)
capv = np.unique(np.concatenate(fs_)); mp = {int(v): i for i, v in enumerate(capv)}; e_ = np.clip((O[capv, 1] - hairline(O[capv, 0], O[capv, 2])) / .35, 0, 1); P += list(p[capv] + nb[capv] * (.015 + .16 * e_)[:, None])
def capuv(f): x, y, z = O[f].T; a = np.arctan2(x, z - .45); a = a[0] + (a - a[0] + np.pi) % (2 * np.pi) - np.pi; return np.stack([np.clip(a / 7 + .5, 0, 1), np.clip(.06 + .92 * (y - hairline(x, z) + .10) / 1.4, .06, 1)], 1)
Tn = []; Uv = []
def tri(i, u):
    for k in range(1, len(i) - 1): Tn.append([i[0], i[k], i[k + 1]]); Uv.append([u[0], u[k], u[k + 1]])
for f in fs_: c = capuv(f); tri([mp[int(v)] for v in f], np.stack([c[:, 0], .5625 + c[:, 1] * .4375], 1))      # v up; the undercoat has the top of the picture
ncap = len(P); locks = 0; tries = 0; roots = []
while locks < 330 and tries < 30000:
    tries += 1; d = rg.normal(0, 1, 3); d /= np.linalg.norm(d); h = st_.ray_cast(Vector(cen + d * 3), Vector(-d), 4)
    if h[0] is None: continue
    r = np.array(h[0]); o = std(r); hl = hairline(o[0], o[2])
    if o[1] < hl + .04 or (abs(o[0]) > .80 and o[1] < 7.5): continue
    front = o[2] > .75 and o[1] < hl + .35; 
    if roots and min(np.linalg.norm(r - x) for x in roots) < (.105 if locks < 240 else .06): continue
    roots.append(r); L = rg.uniform(1.15, 1.55) if o[1] > 7.7 else rg.uniform(.75, 1.1) * np.clip((o[1] - 6.2) / 1.0, .45, 1); K = 7; q = r.copy(); vol = rg.uniform(.15, .36) * (.45 + .55 * min(1, abs(r[0] - PART) / .45)); ph = rg.uniform(0, 6.28); wv = rg.uniform(.10, .19); fq = rg.uniform(6.2, 8.6); wd = rg.uniform(.15, .23); s = 1 if q[0] > PART else -1; pts = []; dirp = None; tl = int(rg.integers(TILES)); lay = rg.uniform(0, 1)
    for k in range(K + 1):
        t = k / K; lo = st_.find_nearest(Vector(q)); n = np.array(lo[1]); rad = q - cen; rad /= np.linalg.norm(rad); n = n * .4 + rad * .6; n /= np.linalg.norm(n); fl = flow(q) + (np.array([s * .10, .55, .42]) * (1 - t) ** 3 + np.array([-s * .45, -.55, .25]) * t if front else 0); fl = fl - n * (fl @ n); fl /= max(np.linalg.norm(fl), 1e-6); fl = fl if dirp is None else fl * .5 + dirp * .5; fl /= np.linalg.norm(fl); side = np.cross(n, fl); side /= np.linalg.norm(side)
        lift = (.05 + vol * np.sin(np.pi * min(1, t * .8 + .10)) ** .8 + .06 * lay) * (1 if o[1] > 7.5 else .5); ear = np.exp(-((abs(q[0]) - .9) / .35) ** 2 - ((q[1] - (top - 1.55)) / .4) ** 2) * .10
        w1 = wv * np.sin(ph + t * fq) * min(1, t * 3); w2 = wv * .8 * np.cos(ph + t * fq) * min(1, t * 3); base = np.array(lo[0]); c = base + n * (lift + ear + .02 + w2) + side * w1; pts.append((c, side, n, fl)); q = base + n * .02 + fl * (L / K); dirp = fl
        if q[1] < top - (1.95 if q[2] < cen[2] else 1.62) or (abs(q[0]) < .62 and q[2] > cen[2] + .75 and q[1] < top - (.74 if abs(q[0] - PART) < .28 else 1.0)): break
    if len(pts) < 4: continue
    if o[1] > 7.35:        # finer where the eye looks
        a_ = np.array(pts); e = np.concatenate([2 * a_[:1] - a_[1:2], a_, 2 * a_[-1:] - a_[-2:-1]]); mid = (-e[:-3] + 9 * e[1:-2] + 9 * e[2:-1] - e[3:]) / 16; b_ = np.empty((2 * len(a_) - 1,) + a_.shape[1:]); b_[::2] = a_; b_[1::2] = mid; b_[:, 1:] /= np.linalg.norm(b_[:, 1:], axis=2, keepdims=True); pts = [tuple(x) for x in b_]
    n0 = len(P); m = len(pts) - 1
    for k, (c, sd, n, fl) in enumerate(pts):
        t = k / m; w = wd * (1 - .55 * t ** 2) * (.55 + .45 * min(1, t * 4)); tw = .35 * np.sin(ph + t * 4); sd2 = sd * np.cos(tw) + n * np.sin(tw); P += [c - sd2 * w - n * .035, c + n * .035, c + sd2 * w - n * .035]
        if k:
            a, b = n0 + 3 * (k - 1), n0 + 3 * k; v0, v1 = 1 - (k - 1) / m, 1 - t; u0 = tl / TILES
            for j in range(2): x0, x1 = u0 + (.02 + j * .48) / TILES, u0 + (.02 + (j + 1) * .48) / TILES; tri([a + j, a + j + 1, b + j + 1, b + j], np.array([[x0, v0 * .4375], [x1, v0 * .4375], [x1, v1 * .4375], [x0, v1 * .4375]]))
    locks += 1
P = np.array(P); Tn = np.array(Tn); Uv = np.array(Uv, 'f4'); N = np.zeros_like(P); fn = np.cross(P[Tn[:, 1]] - P[Tn[:, 0]], P[Tn[:, 2]] - P[Tn[:, 0]]); rad = P - cen; rad /= np.linalg.norm(rad, axis=1, keepdims=True); fl = (fn * rad[Tn].mean(1)).sum(1) < 0; Tn[fl] = Tn[fl][:, [0, 2, 1]]; Uv[fl] = Uv[fl][:, [0, 2, 1]]; fn[fl] *= -1
for i in range(3): np.add.at(N, Tn[:, i], fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9))
N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) * .42 + rad * .75; N /= np.linalg.norm(N, axis=1, keepdims=True); ncT = len(Tn)
# lashes
la = proxy(next(x for x in CAT['eyelashes'] if x['id'] == 'eyelashes01')['file'], p); ey = eyes(p)['p'][:, 1]; ec = (ey.min() + ey.max()) / 2; nl = normals(la['p'], [np.array(f) for f in la['faces']]); b0 = len(P); P = np.concatenate([P, la['p']]); N = np.concatenate([N, nl * .3 + np.array([0, .3, .8])]); X = [Tn]; Y = [Uv]
for f, u in zip(la['faces'], la['fuv']):
    if la['p'][f][:, 1].mean() < ec + .01: continue
    c = la['uv'][u]; c = np.stack([c[:, 0] * .5, .4375 + c[:, 1] * .125], 1)
    for k in range(1, len(f) - 1): X.append(np.array([[f[0] + b0, f[k] + b0, f[k + 1] + b0]])); Y.append(np.array([[c[0], c[k], c[k + 1]]], 'f4'))
Tn, Uv = np.concatenate(X), np.concatenate(Y); print('locks', locks, 'cap', ncap, 'hair tris', len(Tn), '%.0fs' % (time.time() - T0)); hW = np.zeros((len(P), len(HR))); hW[:, HN.index('head')] = 1
# light on the locks: roots and what lies under others is darker
Tr = BVHTree.FromPolygons(P.tolist(), Tn[:ncT].tolist()); hao = np.ones(len(P)); ds = [np.array(v) / np.linalg.norm(v) for v in ((0, 1, 0), (.8, .6, 0), (-.8, .6, 0), (0, .6, .8), (0, .6, -.8), (.9, 0, .4), (-.9, 0, .4), (0, 0, 1), (0, -.1, -1), (.9, 0, -.4), (-.9, 0, -.4))]
for i in range(b0): hh = [Tr.ray_cast(Vector(P[i] + N[i] * .03), Vector(v), 1.2)[0] is not None for v in ds if v @ N[i] > -.1]; hao[i] = 1 - .75 * np.mean(hh) if hh else 1
# ---- its picture: strands
h = np.zeros((HA, HA, 4), 'f4'); r2 = np.random.default_rng(9); ns = lambda s, seed: (lambda v: v / v.std())(blur(np.random.default_rng(seed).normal(0, 1, (HA, HA)), s, mode='wrap')); DK, LT = np.array([.085, .052, .034]), np.array([.315, .205, .135]); H1 = int(HA * .4375); s1 = .5 + .22 * ns((40, .9), 1) + .16 * ns((60, 3), 2); h[..., :3] = DK + np.clip(s1, 0, 1.3)[..., None] * (LT - DK) * .8; vv = np.arange(H1)[::-1, None] / H1; h[:H1, :, 3] = np.clip((vv - .10 - .035 * ns((4, 1.0), 3)[:H1]) / .05, 0, 1)
a = np.asarray(Image.open(MH + 'textures/eyelashes_eyelashes01.png').convert('RGBA').resize((HA // 2, HA // 8), Image.LANCZOS)).astype('f4') / 255; h[H1:H1 + HA // 8, :HA // 2, :3] = .035; h[H1:H1 + HA // 8, :HA // 2, 3] = a[..., 3]; h[H1:H1 + HA // 8, HA // 2:, 3] = 0; y1 = H1 + HA // 8; Hh = HA - y1; W8 = HA // TILES; yy = np.linspace(0, 1, Hh)
for t in range(TILES):
    blk = np.zeros((Hh, W8, 4), 'f4'); xs = np.arange(W8) + .5; order = np.sort(r2.random(150))
    for dep in order:
        r0 = r2.uniform(.03, .97); r1 = .5 + (r0 - .5) * r2.uniform(.35, .95) + r2.normal(0, .05); ln = r2.uniform(.78, 1.0) if abs(r0 - .5) < .38 else r2.uniform(.55, .9); xc = (r0 + (r1 - r0) * yy ** 1.6 + .018 * np.sin(yy * r2.uniform(6, 11) + r2.random() * 6)) * W8; wdt = r2.uniform(1.6, 3.6) * np.clip((ln - yy) / .30, 0, 1) ** .7; al = np.clip(wdt[:, None] - np.abs(xs[None] - xc[:, None]) + .4, 0, 1)[..., None]; br = np.clip(.25 + .75 * dep + r2.normal(0, .12), 0, 1.25) * (.62 + .38 * yy); col = DK + br[:, None] * (LT - DK); rim = 1 - .35 * np.clip(np.abs(xs[None] - xc[:, None]) / np.maximum(wdt[:, None], .5), 0, 1); blk[..., :3] = blk[..., :3] * (1 - al) + (col[:, None] * rim[..., None]) * al; blk[..., 3] = np.maximum(blk[..., 3], al[..., 0])
    h[y1:, t * W8:(t + 1) * W8] = blk
al = h[..., 3] > .35; ii = distance_transform_edt(~al, return_distances=False, return_indices=True); h[..., :3] = h[..., :3][ii[0], ii[1]]; Image.fromarray((np.clip(h, 0, 1) * 255).astype('u1'), 'RGBA').save(OUT + 'manhair.webp', quality=88, method=5)
# ---------------------------------------------------------------- one file: figure and hair, points on the seams of the picture doubled
def pack_mesh(P, N, T, U, W_, G, ao):
    key = np.concatenate([T.reshape(-1, 1).astype('f8'), np.round(U.reshape(-1, 2) * 16384)], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = T.reshape(-1)[ix]; uv = U.reshape(-1, 2)[ix].copy(); I = inv.reshape(-1, 3); a = np.argsort(-W_[v], 1)[:, :4]; w = np.take_along_axis(W_[v], a, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); from crowdpack import order_tris
    I = order_tris(I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]); ga = np.zeros((len(v), 4), 'u1'); ga[:, 0] = G[v]; ga[:, 1] = np.clip(ao[v], 0, 1) * 255; nn = np.zeros((len(v), 4), 'i1'); nn[:, :3] = np.round(N[v] / np.maximum(np.linalg.norm(N[v], axis=1, keepdims=True), 1e-9) * 127); b = (P[v] * .1).astype('<f4').tobytes() + nn.tobytes() + ga.tobytes() + np.round(np.clip(uv, 0, 1) * 65535).astype('<u2').tobytes() + a.astype('u1').tobytes() + q.astype('u1').tobytes(); i = I.astype('<u2').tobytes(); return b + i + b'\0' * (-len(i) % 4), len(v), I.size
y0 = D['P'][:, 1].min(); off = np.array([0, y0, 0]); a, na, ia = pack_mesh(D['P'] - off, D['N'], D['T'], D['U'], D['W'], D['G'], D['ao']); Uh = Uv.copy(); Uh[..., 1] = 1 - Uh[..., 1]; b, nb_, ib = pack_mesh(P - off, N, Tn, Uh, hW, np.zeros(len(P), int), hao)
JP = {r[0]: (J[r[2] + '____head'] - off) * .1 for r in HR}; JP['hips'] = JP['hips'] * [0, 1, 1]; EX = {k: (J[f'{q}____{e}'] - off) * .1 for k, q, e in [('tipL', 'finger3-3.L', 'tail'), ('tipR', 'finger3-3.R', 'tail'), ('ttL', 'finger1-3.L', 'tail'), ('ttR', 'finger1-3.R', 'tail'), ('toeEndL', 'toe3-1.L', 'tail'), ('toeEndR', 'toe3-1.R', 'tail'), ('crown', 'head', 'tail'), ('idxL', 'finger2-1.L', 'head'), ('idxR', 'finger2-1.R', 'head'), ('pinL', 'finger5-1.L', 'head'), ('pinR', 'finger5-1.R', 'head')]}
rd = lambda d: {n: [round(float(x), 4) for x in v] for n, v in d.items()}; json.dump(dict(joints=rd(JP), ends=rd(EX), rig=[[r[0], r[1]] for r in HR], mesh=[[0, na, ia], [len(a), nb_, ib]], lum=json.loads(str(D['lum']))), open(OUT + 'man.json', 'w'), separators=(',', ':')); open(OUT + 'man.bin', 'wb').write(a + b); print('man', na, ia // 3, 'hair', nb_, ib // 3, len(a) + len(b), 'height', (P[:, 1].max() - y0) * .1, '%.0fs' % (time.time() - T0))
