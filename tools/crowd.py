"""Everybody in the city: thirty-odd people with their own faces, ages, bodies and clothes -> $SCRATCH/folk/<k>.npz + .png, packed by crowdpack.py
usage: SCRATCH=dir python crowd.py [numbers]      Clothes: MakeHuman community packs, see CREDITS in README"""
from wardrobe import *
import time, json
# ---------------------------------------------------------------- who
from crowdcfg import CFG
def brows(p, c, body_part, im):       # eyebrows are painted into the skin, so they are there at any distance
    pass
def make(k, c, show=False):
    t0 = time.time(); p = shape(c); J = joints(p); c['_top'] = cap_top(p); q = p[BASE['regions'] == 0]; c['_front'] = q[:, 2].max(); mo = [v for kk, v in J.items() if 'oris' in kk.lower()]; c['_mouth'] = J['jaw____tail'] if not mo else np.mean(mo, 0)
    L = c['wear'](p, J, c); H = hairs(p, c); H = H if not c.get('hairy') else [only(h, lambda q, f: q[1] < c['_top'] - c['hairy']) for h in H[:1]] + H[1:]; E = [eyes(p, c.get('eye', 'brown'))]; br = [dict(wear_eb(p, c), solid=1)] if c.get('brow', 1) else []
    parts, J, st = assemble(p, E + br + L + H, skin=skinpic(c), open_=c.get('open', ())); M0, JP = finish(parts, J)
    p2 = skin(p, W, M0)
    for d in parts: posed(d, M0)
    wr = {1: JP['handL'], -1: JP['handR']}; el = {1: JP['farmL'], -1: JP['farmR']}
    # budget: the face counts most
    B = c.get('tris', {}); T = dict(body=2300, eyes=9999, brows=60, hair=900, helmet=9999, vest=1000, collar=200, hood=420, tee=360, boots=460, shoes=400, low=700, top=1000, out=900, glasses=170, cap=260, beard=420); mo = (M0[BN.index('head')] @ np.append(c['_mouth'], 1))[:3]; top = (M0[BN.index('head')] @ np.append([0, c['_top'], 0], 1))[1]; c['_mouth'] = mo; c['_top'] = top; c['_front'] = c['_front']
    fc = lambda q: np.clip(.55 + .4 * (q[:, 2] > mo[2] - .75), 0, 1) * (q[:, 1] > mo[1] - .8) * (np.abs(q[:, 0]) < .8)
    ey = [d for d in parts if d['name'] == 'eyes'][0]['p']; ec = [((q := ey[np.sign(ey[:, 0]) == s]).max(0) + q.min(0)) / 2 for s in (1, -1)]; er = np.ptp(ey[ey[:, 0] > 0][:, 1]) / 2; ey[:, 2] -= er * .07
    bo = [d for d in parts if d['name'] == 'body'][0]; rim = lids(bo, ec, er); fg = lambda q: np.maximum(fc(q), rim)      # the edge of the eyelids stays as it is, or the socket shows under the eye
    out = []
    for d in parts:
        key = d.get('kind') or ('hair' if d['region'] == 'hair' else d['name']); d['_wr'], d['_el'] = wr, el; d = simplify(d, B.get(key, T.get(key, 700)), fg if d['name'] == 'body' else d.get('rim')); out.append(d)
    dens = lambda d: d.get('dens', {'body': 1.0, 'eyes': 2.2, 'brows': 3.0, 'hair': 1.2, 'vest': .62, 'helmet': .35}.get('hair' if d['region'] == 'hair' else d['name'], .62))
    # skin: only the head is needed in full detail
    hd = [d for d in out if d['name'] == 'body'][0]; zc = hd['P'][hd['T']].mean(1); isH = (zc[:, 1] > JP['neck'][1] - .9) & (np.abs(zc[:, 0]) < 1.3); hands = np.abs(zc[:, 0]) > 1.2; two = []
    for nm, m, w in (('body', isH, 2.6), ('hands', ~isH & (zc[:, 1] < JP['handL'][1] + .8) & hands, 1.4), ('limbs', None, .5)):
        if m is None: m = ~isH & ~((zc[:, 1] < JP['handL'][1] + .8) & hands)
        if m.any(): two.append(dict(hd, name=nm, T=hd['T'][m], U=hd['U'][m], dens=w))
    i = out.index(hd) if False else [j for j, d in enumerate(out) if d is hd][0]; out[i:i + 1] = two
    im, dn = atlas(out, A, dens); 
    for d in out: d['uv_'] = d['U2']
    c['_im'] = im; im = paint(c, out, im, J, p); browpaint(c, out, im, JP); sockets(out, im)
    P = []; N = []; T_ = []; U = []; W_ = []; G = []; K = []; n0 = 0
    for i, d in enumerate(out): d['rank'] = ranks(d, i)
    lay = [d for d in out if d['name'] != 'brows']; Q = np.concatenate([d['P'] for d in lay]); at = np.cumsum([0] + [len(d['P']) for d in lay]); TT = np.concatenate([d['T'] + a for d, a in zip(lay, at)]); rk = np.concatenate([np.full(len(d['P']), d['rank']) for d in lay]); st1 = np.concatenate([np.full(len(d['P']), bool(d.get('stiff'))) for d in lay])
    np.savez(SCRATCH + f'/folk/pre{k}.npz', Q=Q, T=TT, W=np.concatenate([d['W'] for d in lay]), r=rk, s=st1, J=json.dumps({a: list(map(float, b)) for a, b in JP.items()}), n=[d['name'] for d in lay], at=at); pins = firm(Q, rk, JP['neck'][1]); Q, poke = settle(Q, TT, np.concatenate([d['W'] for d in lay]), rk, st1, JP, pins=pins)
    for d, a in zip(lay, at): d['P'] = Q[a:a + len(d['P'])].astype('f4')
    for d in lay:
        K.append(np.full(len(d['P']), d['rank'] * 2 + bool(d.get('stiff')))); n = normals(d['P'].astype('f8'), list(d['T'])); P.append(d['P']); N.append(n); T_.append(d['T'] + n0); U.append(d['U2']); W_.append(d['W']); G.append(np.full(len(d['P']), REG[d['region']] if not callable(d['region']) else 0)); n0 += len(d['P'])
    P = np.concatenate(P); N = np.concatenate(N); T_ = np.concatenate(T_); U = np.concatenate(U); W_ = np.concatenate(W_); G = np.concatenate(G); K = np.concatenate(K)
    # the parts of the skin share their points: same normal on both sides of a cut
    kd = {}; 
    us = np.unique(T_); mp = -np.ones(len(P), int); mp[us] = np.arange(len(us)); P, N, W_, G, K, T_ = P[us], N[us], W_[us], G[us], K[us], mp[T_]
    y0 = P[:, 1].min(); ey = [d for d in out if d['name'] == 'eyes'][0]['P']; ec = [(q.max(0) + q.min(0)) / 2 for q in (ey[ey[:, 0] > 0], ey[ey[:, 0] < 0])]; er = np.ptp(ey[ey[:, 0] > 0][:, 1]) / 2; lid = []
    for e in ec: v = P - e; l = np.linalg.norm(v, axis=1); near = (K // 2 == 0) & (l < er * 1.45) & (v[:, 2] > 0); lid.append((near, (K // 2 == 0) & (l >= er * 1.45) & (l < er * 2.4) & (v[:, 2] > er * .6))); v = v / np.maximum(l, 1e-6)[:, None] + [0, 0, 1.2]; N = np.where(near[:, None], v / np.linalg.norm(v, axis=1, keepdims=True), N)       # both sides of an eyelid take the light like its outside
    ao = shade(P, N, T_)
    for near, ring in lid: ao[near] = np.maximum(ao[near], np.median(ao[ring]) * .92 if ring.any() else 0)
    P = P.copy(); P[:, 1] -= y0; JP = {a: (b - [0, y0, 0]) * .1 for a, b in JP.items()}
    os.makedirs(SCRATCH + '/folk', exist_ok=True); np.savez(SCRATCH + f'/folk/{k}.npz', p=P * .1, n=N, w=W_, g=G, k=K, ao=ao, t=T_, u=U, J=json.dumps({a: b.tolist() for a, b in JP.items()}), name=c['id'], pal=json.dumps(c.get('pal', [{}]))); Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).save(SCRATCH + f'/folk/{k}.png')
    print(k, c['id'], 'tris', len(T_), {d['name']: len(d['T']) for d in out}, 'through', poke, 'height %.2f' % (P[:, 1].max() * .1), 'texel/dm %.0f' % dn, st, '%.0fs' % (time.time() - t0), flush=True)
def lids(d, ec, er):          # takes the pocket behind the eyelids away (it can only show where it should not) and gives 1 for the points on their edge
    p = d['p']; F = d['faces']; k = np.full(len(F), -1.); seed = []; edge = {}
    for i, f in enumerate(F):
        q = p[f]; m = q.mean(0); e = ec[0] if m[0] > 0 else ec[1]; v = e - m; l = np.linalg.norm(v)
        if l > er * 2: continue
        n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(f) > 3 else 0); k[i] = n @ v / max(l * np.linalg.norm(n), 1e-12)
        if k[i] > .1:
            for x, y in zip(f, np.roll(f, -1)): edge.setdefault((min(x, y), max(x, y)), []).append(i)
            if m[2] < e[2] and l < er * 1.7 and k[i] > .5: seed.append(i)
    got = set(seed); q = list(seed)
    for i in q:
        for x, y in zip(F[i], np.roll(F[i], -1)):
            for j in edge.get((min(x, y), max(x, y)), ()):
                if j not in got: got.add(j); q.append(j)
    a = np.zeros(len(p), bool); b = a.copy()
    for i, f in enumerate(F): (a if i in got else b)[f] = True
    d['faces'] = [f for i, f in enumerate(F) if i not in got]; d['fuv'] = [f for i, f in enumerate(d['fuv']) if i not in got]; print('socket faces', len(got), 'edge', (a & b).sum()); return (a & b) * 1.0
def sockets(parts, im):       # what lies behind the eyelids gets the colour of the lid in shadow, not raw red
    ey = [d for d in parts if d['name'] == 'eyes'][0]['P']; bd = [d for d in parts if d['name'] == 'body'][0]; on, P, N = maps(bd, A, 1)
    for s in (1, -1):
        q = ey[np.sign(ey[:, 0]) == s]; e = (q.max(0) + q.min(0)) / 2; er = np.ptp(q[:, 1]) / 2; v = e - P; l = np.maximum(np.linalg.norm(v, axis=-1), 1e-6); k = (N * v).sum(-1) / l
        skin_ = on & (l < er * 1.9) & (l > er * 1.3) & (k < -.5) & (P[..., 2] > e[2] + er * .3); m = on & (l < er * 1.9) & (k > np.where(l < er * 1.15, -.3, -.05)) & (l < er * np.where(P[..., 2] > e[2] + er * .5, 1.32, 1.9))
        if not skin_.any(): continue
        c = np.median(im[skin_][:, :3], 0); red = lambda q: (q[..., 0] - q[..., 1]) / np.maximum(q[..., 0], .02); m |= on & (l < er * 1.7) & (red(im) > red(c) + .07) & (red(c) < .5); im[m, :3] = c * .92
def wear_eb(p, c):
    n = c.get('brows', 'eyebrow001'); d = glob.glob(PK + f'*/eyebrows/{n}')[0]; g = wear_dir(d, p); return dict(g, name='brows', region='skin', fit=None, hides=0, stiff=1)
def wear_dir(d, p):
    nm = os.path.basename(d); g = wear(nm, p, 'skin'); return g
def browpaint(c, parts, im, JP):
    b = [d for d in parts if d['name'] == 'brows']; bd = [d for d in parts if d['name'] == 'body']
    if not b or not bd: return
    b, bd = b[0], bd[0]; on, P, N = maps(bd, A, 0); T = BVHTree.FromPolygons(b['P'].tolist(), b['T'].tolist()); S = np.asarray(b['im']).astype('f4') / 255; H, V = S.shape[:2]; y0, y1 = b['P'][:, 1].min() - .05, b['P'][:, 1].max() + .05; z0 = b['P'][:, 2].min() - .3; m = on & (P[..., 1] > y0) & (P[..., 1] < y1) & (P[..., 2] > z0) & (np.abs(P[..., 0]) < np.abs(b['P'][:, 0]).max() + .05); col = np.array(c.get('browcol', c['hair'][1] if c.get('hair') else (.2, .15, .1))) * .8
    for y, x in zip(*np.where(m)):
        q = P[y, x]; l, n, i, dd = T.find_nearest(Vector(q), .25)
        if l is None: continue
        t = b['T'][i]; A3 = b['P'][t]; v0, v1, v2 = A3[1] - A3[0], A3[2] - A3[0], np.array(l) - A3[0]; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; D = d00 * d11 - d01 * d01
        if abs(D) < 1e-12: continue
        v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D; u = b['U'][i][0] * (1 - v - w) + b['U'][i][1] * v + b['U'][i][2] * w; a = S[min(H - 1, max(0, int((1 - u[1] % 1) * H))), min(V - 1, max(0, int(u[0] % 1 * V))), 3] * np.clip(1.4 - dd / .12, 0, 1) * .9; im[y, x, :3] = im[y, x, :3] * (1 - a) + col * a
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); ks = [int(x) for x in sys.argv[1:]] or range(len(CFG))
    for k in ks: make(k, dict(CFG[k]))
