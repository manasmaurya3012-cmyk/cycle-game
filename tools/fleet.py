"""The fleet: the many cars of the town, each from a few numbers. usage: python fleet.py <name> [look <dir> f34,r34 [samples]]   makes assets/fleet/<name>.gltf.json
It uses the sheet metal of car.py and car_kit.py with coarser steps. A design (fleet_cars.py) gives the lines of the body: height of the sill, the shoulder and the middle by y, the plan, how nose
and tail lean, the glass house, then its lamps and openings. The paint is left white: the game tints it. Wheels are not in here, they come from wheels.py and are shared by all."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'car.py')).read(); exec(SRC[:SRC.index("exec(open(os.path.join(HERE, 'car_' + NAME")]); exec(open(os.path.join(HERE, 'car_kit.py')).read().replace('.0018)', '.0034)').replace('.0015) if FINE', '.0030) if FINE'))
OUT = os.path.join(HERE, '..', 'assets', 'fleet'); os.makedirs(OUT, exist_ok=True); GOAL = {'body': 13000, 'inside': 6400, 'steer': 700, 'door': 1900, 'glass': 1000}
sg = lambda n, lo=None: max(4, round(n * .6)) if FINE else (lo or max(3, n // 3))
PNT = col(1, 1, 1, .22); stripe_ = stripe; stripe = lambda *a, **k: stripe_(*a, **{'uv': (LACQ, .6), **k}); CLEAR = col(.45, .46, .48, .1); SK = col(.018, .018, .020, .40); PLATE = col(.55, .55, .50, .5); lerp = lambda a, b, t: a + (b - a) * t
def hit_(x, z, y, d):      # where the skin is, seen from the front or the back; a place beside the car moves in until it is on it
    x = max(abs(x), 1e-4)
    for dz in (0, -.02, .02, -.04, .04, -.07, .07, -.10, .10, -.15, .15):
        for i in range(40):
            r = BODY.tree.ray_cast(V3((max(1e-4, x - .01 * i), y, z + dz)), V3((0, d, 0)))[0]
            if r is not None and (y > 0 and r.y > S['F'] - S.get('wrap', .55) or y < 0 and r.y < S['R'] + S.get('wrapR', .45)): return r
def onend(L, f):      # a drawing on the nose (f 1) or the tail (-1), kept from running off along the flanks
    o = []
    for x, z in dense(L, .02): h = hit_(x, z, 4 * f, -f); q = BODY.uv((h.x, 4 * f, h.z), (0, -f, 0)); o.append(q)
    return clean(o)
frontat, backat = (lambda x, z: hit_(x, z, 4, -1)), (lambda x, z: hit_(x, z, -4, 1))
class Slid:      # a sheet as the cabin sees it, which is built as if the driver always sat in the same place
    def __init__(s, S, dy): s.S, s.dy, s.tree = S, dy, s
    def ray_cast(s, p, d, *a): r = s.S.tree.ray_cast(V3((p[0], p[1] + s.dy, p[2])), d, *a); return (r[0] - V3((0, s.dy, 0)), *r[1:]) if r[0] is not None else r
    def __getattr__(s, n): return getattr(s.S, n)
def slid(f, nodes):      # runs f with the driver where the kit has them, then moves what it made to this car's place
    g = globals(); n = {k: len(NODE.get(k, [])) for k in nodes}; b, t = BODY, TOP; g['BODY'], g['TOP'] = Slid(b, DY), Slid(t, DY); f(); g['BODY'], g['TOP'] = b, t
    for k, i in n.items():
        for d in NODE.get(k, [])[i:]: d[0][:, 1] += DY
def shape(S):
    """S: F, R nose and tail; AY, BY axles; RW wheel radius; WX places of the wheels; DZ, DY how far up and forward the driver sits; zb, zs, zc: heights by y; W: half width by y; nose, tail: [(height, how far back from the end)]"""
    g = globals(); g['S'] = S; g['AY'], g['BY'], g['RW'], g['DZ'], g['DY'] = S['AY'], S['BY'], S['RW'], S.get('DZ', 0), S.get('DY', 0); g['WX'] = {'F': S['WX'], 'R': S.get('WXR', S['WX'])}; g['FZ'] = .15 + DZ * .5; drv(S.get('eye', 0)); g['EYE'] = (EYE[0], EYE[1] + DY, EYE[2]); g['WHC'] = (WHC[0], WHC[1] + DY, WHC[2]); g['PIV'] = (S.get('px', .80), .598 + DY, .62 + DZ)
    F, R = S['F'], S['R']; zb, zs, zc, W = (cur(S[k]) for k in ('zb', 'zs', 'zc', 'W')); nose, tail = cur(S.get('nose', [(.2, .06), (.45, 0), (.6, .01), (.9, .14)])), cur(S.get('tail', [(.2, .08), (.5, 0), (.75, .01), (1.0, .05)])); sd = cur(S.get('side', [(0, .905), (.12, .957), (.3, .985), (.5, 1), (.7, .996), (.86, .980), (1, .950)])); Y = np.linspace(R, F, 15); rows = []
    ov = S.get('over', [(.94, .50), (.85, .74), (.60, .93), (.31, .985), (0, 1)]); cF, cR, nF, nR = S.get('cF', (.50, .66)), S.get('cR', (.42, .46)), S.get('nF', (3.4, 2.6)), S.get('nR', (3.6, 2.8)); ts = [0, .12, .28, .46, .64, .82, 1.]; n = len(ts) + len(ov)
    for i, q in enumerate(ts + ov):
        up = i >= len(ts); z = (lambda y: zs(y) + (zc(y) - zs(y)) * q[1]) if up else (lambda y: zb(y) + (zs(y) - zb(y)) * q); w = (lambda y: W(y) * sd(1) * q[0]) if up else (lambda y: W(y) * sd(q)); e = i / (n - 1); zf, zr = float(z(F - .1)), float(z(R + .1)); rows.append(Ring([(y, float(w(y))) for y in Y], [(y, float(z(y))) for y in Y], F - float(nose(zf)), R + float(tail(zr)), lerp(*nF, e), lerp(*nR, e), lerp(*cF, e), lerp(*cR, e)))
    a, b = R + .45, F - .55; U = [(u, a + (b - a) * (u - .13) / .73) for u in (.13, .3, .5, .7, .86)]; fl = S.get('flare', (.10, .15, .020)); fr = S.get('flareR', fl)
    def disp(G, N):
        x, y, z = G[..., 0], G[..., 1], G[..., 2]; o = flares(G, N, ((AY, RW, RW + fl[0], RW + fl[1], fl[2]), (BY, RW, RW + fr[0], RW + fr[1], fr[2])), up=S.get('fup', .2)); s_ = ss(.5, .85, N[..., 0])
        for L, h, w in S.get('lines', ()): zl = np.interp(y, *np.array(L, float).T); on_ = ss(L[0][0], L[0][0] + .25, y) * (1 - ss(L[-1][0] - .25, L[-1][0], y)); o[..., 0] += s_ * on_ * h * np.where(z < zl, np.exp(-((z - zl) / w) ** 2), np.exp(-((z - zl) / (w * .28)) ** 2))      # folds along the side: soft below, sharp above
        up = ss(.6, .95, N[..., 2])
        for x0, x1, y0, y1, h, w in S.get('folds', ()): xl = x0 + (x1 - x0) * (y - y0) / (y1 - y0); o[..., 2] += up * h * (1 - ss(0, w, np.abs(x - xl))) * ss(y0, y0 + .2, y) * (1 - ss(y1 - .25, y1, y))      # folds along the bonnet
        for x0, y0, a_, b_, h in S.get('humps', ()): o[..., 2] += up * h * np.exp(-((x - x0) / a_) ** 2 - ((y - y0) / b_) ** 2)
        return o
    g['BODY'] = Surf(rows, U, nu=560, nv=260, tight=S.get('tight', {2: 1}), disp=disp); T = S['top']; e = T.get('box', 0); F0, R0, F1, R1 = T['F0'], T['R0'], T['F1'], T['R1']; H = cur(T['H']); hb = cur(T['hb']) if 'hb' in T else (lambda y: float(zc(np.clip(y, R + .3, F - .3))) - .075); wb = cur(T['wb']); wt = T['wt']; Y = np.linspace(R0, F0, 13); gl = []
    A = lambda s, b: [lerp(p, q, e) for p, q in zip(s, b)]; zf = A([0, .14, .49, .77, .935, .975, .992, 1], [0, .10, .42, .72, .90, .965, .99, 1]); wf = A([0, .035, .25, .595, 1, 1, 1, 1], [0, .03, .22, .55, 1, 1, 1, 1]); wk = A([1, 1, 1, 1, 1, .82, .48, 0], [1, 1, 1, 1, 1, .88, .46, 0]); Ff = A([0, .085, .42, .76, 1, 1.09, 1.16, 1.19], [0, .09, .42, .74, 1, 1.11, 1.18, 1.21]); cf, cr = T.get('cF', (.68, .40)), T.get('cR', (.60, .40)); nf, nr = T.get('nF', (2.6, 2.8)), T.get('nR', (2.5, 2.6)); tl = min(1, abs(R1 - R0) / .5)
    for i in range(8):
        q = zf[i]; k = min(1, i / 5); Rr = R0 + (R1 - R0) * (Ff[i] if i < 5 else 1 + (Ff[i] - 1) * tl) + (.03 * (i - 4) if i > 4 else 0); Fr = lerp(F0, F1, Ff[i]); m_ = min(1, .84 * (Fr - Rr) / (lerp(*cf, k) + lerp(*cr, k))); gl.append(Ring([(y, lerp(float(wb(y)), wt, wf[i]) * wk[i]) for y in Y], [(y, lerp(float(hb(y)), float(H(y)), q)) for y in Y], Fr, Rr, lerp(*nf, k), lerp(*nr, k), lerp(*cf, k) * m_, lerp(*cr, k) * m_))
    a, b = R0 + cr[0], F0 - cf[0]; g['TOP'] = Surf(gl, [(u, a + (b - a) * (u - .17) / .62) for u in (.17, .35, .6, .79)], nu=300, nv=140, tight=T.get('tight', {})); say('shape', round(BODY.Lu, 2), round(BODY.Lv, 2))
# ---------------------------------------------------------- lines on the glass house, by share of the way round (u) or by place (y)
def row_(y, v): u = np.linspace(.12, .88, 90); q = TOP.at(np.stack([u * TOP.Lu, np.full(90, v)], 1))[:, 1]; return float(np.interp(y, q, u)) * TOP.Lu
def edge(e, v0, v1, n=9): V = np.linspace(v0, v1, n); return [((e[1] * TOP.Lu) if e[0] == 'u' else row_(e[1] + (e[2] * (v - v0) / (v1 - v0) if len(e) > 2 else 0), v), v) for v in V]
def loopy(E, r):      # a closed line from four sides, with round corners
    o = []; E = [np.array(e, float) for e in E]; n = len(E); r = r if isinstance(r, (list, tuple)) else [r] * n
    def trim(P, a, b): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; a, b = min(a, d[-1] * .45), min(b, d[-1] * .45); t = np.r_[a, d[(d > a + .004) & (d < d[-1] - b - .004)], d[-1] - b]; return np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)
    T = [trim(e, r[i], r[(i + 1) % n]) for i, e in enumerate(E)]
    for i in range(n): a, b, c = T[i][-1], E[(i + 1) % n][0], T[(i + 1) % n][0]; o += [*T[i], *[(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for t in (.2, .4, .6, .8)]]
    return clean(o)
def window(front_, rear_, lo, hi, r=.035):      # front_, rear_: ('u', share) or ('y', place, lean)
    v1 = VT + hi; f = lambda u: float(np.interp(u, BT[:, 0], BT[:, 1])) + lo; a = edge(front_, 0, v1); b = edge(rear_, 0, v1)
    def foot(E): E = np.array(E); d = E[:, 1] - np.array([f(u) for u in E[:, 0]]); j = int(np.argmax(d > 0)); t = d[j - 1] / (d[j - 1] - d[j]) if j else 0; p = E[max(j - 1, 0)] * (1 - t) + E[j] * t; return [tuple(p), *map(tuple, E[j:])]
    a, b = foot(a), foot(b); u0, u1 = a[0][0], b[0][0]; return loopy([[(u, f(u)) for u in np.linspace(u1, u0, 14)], a, [(u, v1) for u in np.linspace(a[-1][0], b[-1][0], 14)], b[::-1]], r)
def cutlines():
    g = globals(); T = S['top']; g['WZ'] = RW + .012; zl = S.get('low', .245); g['LOW'] = level(BODY, zl if callable(zl) else (lambda x, y: zl)); g['BT'], g['BB'] = belt(TOP, BODY); g['LU'], g['LV'] = BODY.Lu, BODY.Lv; q = TOP.N[:, TOP.nu // 2, 2]; g['VT'] = float(np.argmax(q > T.get('nz', .74)) / (TOP.nv - 1) * TOP.Lv)
    a = S.get('ub', .612) + DY; b = S.get('yb', -.575) + DY; z0 = S.get('dl', .25); lean = S.get('dlean', .015); D_ = [(a - lean, 1.9), (a + .014, .95 + DZ), (a + .014, z0 + .30), (a - .005, z0 + .055), (a - .05, z0 + .010), (a - .15, z0), (b + .10, z0), (b + .035, z0 + .020), (b + .005, z0 + .09), (b - .012, z0 + .32), (b - .012, 1.9)]; CL_ = {}
    ho = S.get('hood'); (CL_.__setitem__('bonnet', mid(opn([(0, T['F0'] - .12), (ho[0][0], T['F0'] - .30), *ho, (0, ho[-1][1] + .012)]))) if ho else None)
    if S.get('lid'): CL_['elid'] = mid(opn(S['lid']))
    if S.get('gate'): CL_['gate'] = behind(S['gate'])
    CL_['door'] = side(BODY, D_)
    if S.get('rdoor'):
        yr, k = S['rdoor'], RW + S.get('rarch', .125); e = lambda t: (BY + k * math.cos(t), WZ + k * math.sin(t)); t0 = math.asin(max(-1, min(1, (z0 - WZ) / k))); t1 = math.acos(max(-1, min(1, (yr - BY) / k))) if yr < BY + k else t0; CL_['rdoor'] = side(BODY, [(b - .018, 1.9), (b - .018, z0 + .32), (b - .002, z0 + .09), (b - .03, z0 + .02), (b - .09, z0), *[e(t) for t in np.linspace(max(t0, .02), t1, 8)], (yr, 1.9)] if yr < BY + k else [(b - .018, 1.9), (b - .018, z0 + .32), (b - .002, z0 + .09), (b - .03, z0 + .02), (b - .09, z0), (yr + .06, z0), (yr, z0 + .06), (yr, 1.9)])
    for n, (w, L) in S['cuts'].items(): CL_[n] = {'front': lambda L: onend(L, 1), 'back': lambda L: onend(L, -1), 'side': lambda L: side(BODY, L), 'top': lambda L: mid(opn(L)), 'tops': lambda L: opn(L)}[w](L)
    CL_['archF'] = wheelhole(BODY, AY, WZ, RW + S.get('ar', (.052, .056))[0]); CL_['archR'] = wheelhole(BODY, BY, WZ, RW + S.get('ar', (.052, .056))[1]); CL_['hole'] = mid(BB); g['CL'] = CL_
    uA, uS, uQ, uR = T.get('uA', .834), T.get('uS', .846), T.get('uQ', .27), T.get('uR', .125); yb = b + T.get('dyb', 0); CT_ = {}; sl = T.get('pil', .045); lo = T.get('lo', .022); four = T.get('rwin'); rk = T.get('brake', 0)
    if T.get('band'): CT_['pil'] = window(('u', uA + .006), ('u', uQ - .012), -.05, .022, .05)      # one dark band from end to end
    CT_['frame'] = window(('u', uA + .004), ('y', yb - .010, rk), -.05, .026, .03); CT_['win'] = window(('u', uA), ('y', yb + sl * .7, rk), lo, 0, [.02, .05, .03, .02])
    if four: CT_['rwin'] = window(('y', yb - sl, rk), ('y', four, T.get('rlean', .10)), lo, 0, .03)
    if uQ and not T.get('noq'): CT_['quart'] = window(('y', (four - .035) if four else yb - sl, T.get('rlean', .10) if four else rk), ('u', uQ), lo, T.get('hq', 0), [.02, .03, T.get('rq', .06), .03])
    vb = float(np.interp(TOP.Lu, BT[:, 0], BT[:, 1])); ve = VT + T.get('hs', .015); us = uS * TOP.Lu; f = lambda u: float(np.interp(u, BT[:, 0], BT[:, 1])) + .012; CT_['screen'] = loopy([[(u, f(min(u, TOP.Lu))) for u in np.linspace(us, TOP.Lu + .1, 9)], [(TOP.Lu + .1, vb), (TOP.Lu + .1, ve)], [(u, ve) for u in np.linspace(TOP.Lu + .1, us, 9)], [(us, v) for v in np.linspace(ve, f(us), 6)]], [.05, .001, .001, .06])
    if T.get('rear', 1): ur = uR * TOP.Lu; lo2, h2 = T.get('rl', .03), VT + T.get('hr', .01); f2 = lambda u: float(np.interp(max(u, 0), BT[:, 0], BT[:, 1])) + lo2; CT_['rear'] = loopy([[(u, f2(u)) for u in np.linspace(-.1, ur, 9)], [(ur, v) for v in np.linspace(f2(ur), h2, 6)], [(u, h2) for u in np.linspace(ur, -.1, 9)], [(-.1, h2), (-.1, f2(0))]], [.001, .05, .06, .001])
    if T.get('open'):      # no roof: only the frame of the windscreen stays
        yo = T['open']; u1 = [(u * TOP.Lu, v) for v in np.linspace(-.1, TOP.Lv + .1, 30) for u in [row_(yo, min(max(v, .001), TOP.Lv - .002)) / TOP.Lu]]; CT_['off'] = np.concatenate([u1, [(-.1, TOP.Lv + .1), (-.1, -.1)]])
    CT_['below'] = np.concatenate([BT, [(TOP.Lu + .1, BT[-1][1]), (TOP.Lu + .1, -1), (-.1, -1), (-.1, BT[0][1])]]); g['CT'] = CT_; g['PAINTED'] = tuple(n for n in ('bonnet', 'elid', 'gate', 'rdoor', *S.get('painted', ())) if n in CL_); g['FLAT'] = {**{n: S.get('flat', {}).get(n, (CLEAR, (0, 0)) if n.startswith('lamp') else (RED, (LAMP, .65)) if n.startswith('tail') else (DARK, (0, 0))) for n in S['cuts'] if n not in S.get('painted', ())}}; say('cut', list(CL_), list(CT_))
# ---------------------------------------------------------- what is behind the lines: lamps, grilles, plates
def fr(Q, r, k=WHITE, uv=(LAMP, .05), o=.012, S_=(1, -1)): [bm_put('body', tube([(p.x * s, p.y - o, p.z) for p in [frontat(x, z) for x, z in dense(Q, .05, False)]], r, 5, 1), k, uv) for s in S_]
def bk(Q, r, k=RED, uv=(LAMP, .65), o=.014, S_=(1, -1)): [bm_put('body', tube([(p.x * s, p.y + o, p.z) for p in [backat(x, z) for x, z in dense(Q, .05, False)]], r, 5, 1), k, uv) for s in S_]
def lampf(P, n='lamp', beams=(), day=None, ind=None, deep=.07, lens=None, rim=CHROME, back_=BLK, o=.012):      # a headlamp: a hollow, its cover, round lenses (x, z, r), lines of light
    pocket('body', BODY, P[n], deep, back_, DARK, d=(-.1, -1, -.03)); panel('glass', BODY, P[n], DARKG, (GLASS, .12) if lens is None else lens, .002, .003)
    for x, z, r in beams: p = frontat(x, z); b = Bowl(p + V3((-.004, -deep * .55, 0)), (1, -.15, 0), (.06, 1, 0)); b.lens([(r * 1.32, -.03), (r * 1.32, .010), (r * 1.15, .012), (r * 1.02, .002)], rim, seg=18); b.lens([(r, .002), (r * .6, r * .4), (0, r * .5)], WHITE, (LAMP, .25), seg=14)
    if day: [fr(q, .0065, o=o) for q in day]
    if ind: fr(ind, .0065, AMBER, (LAMP, .45), o)
def lampr(P, n='tail', on_=(), stop=(), ind=None, rev=None, deep=.045, r=.0075, k=None, o=.014): 
    pocket('body', BODY, P[n], deep, col(.03, .003, .003, .3) if k is None else k, col(.03, .003, .003, .2) if k is None else k, d=(0, 1, 0)); panel('glass', BODY, P[n], col(.10, .006, .006, .06), (GLASS, .35), .002, .003); [bk(q, r, o=o) for q in on_]; [bk(q, r * 1.4, uv=(LAMP, .75), o=o + .004) for q in stop]; bk(ind, r, AMBER, (LAMP, .45), o + .003) if ind else None; bk(rev, r, WHITE, (LAMP, .85), o + .003) if rev else None
def rounds(L, z0=.0, chrome=True, k=WHITE, uv=(LAMP, .25), at=None, deep=.03):      # round lamps that stand by themselves: (x, z, r)
    at = at or frontat; f = 1 if at is frontat else -1
    for x, z, r in L: p = at(x, z); b = Bowl(p + V3((0, -deep * f, 0)), (1, 0, 0), (.0, f, .0)); b.lens([(r * 1.16, -.04), (r * 1.16, deep + .012), (r * 1.10, deep + .020), (r, deep + .010), (r * .9, .004)], CHROME if chrome is True else chrome, seg=24); b.lens([(r * .97, deep + .006), (r * .7, deep + .017), (0, deep + .024)], k, uv, seg=20)
def mesh_(P, n, bars_=0, along='x', k=SATIN, size=(.006, .03), deep=.07, frame=None, inset=.015, uvf=(MESH_, 0), closed=True):
    pocket('body', BODY, P[n], deep, BLK, DARK, uvf=uvf); (bars(P[n], bars_, along, k, size, inset=inset) if bars_ else None); (trace(CL[n], .007, frame, off=.002, closed=closed) if frame is not None else None)
def plate(z, w=.24, h=.055, f=-1, y=None, k=PLATE):      # a number plate with nothing on it
    p = (backat if f < 0 else frontat)(.02, z); bm_put('body', box((0, p.y + f * .006, z), (w * 2, .012, h * 2), .004, 1), k); bm_put('body', box((0, p.y + f * .002, z), (w * 2 + .02, .010, h * 2 + .02), .004, 1), BLK)
def wing(y, z, w, chord=.24, rise=.0, k=BLK, uv=(CARB, 0), post=None, th=.022, end=None, xp=.42, bow=.0, lean=.0):      # a wing that stands on two posts, or lies on the body
    G = []
    for x in np.linspace(-w, w, sg(19, 7)): e = bow * (x / w) ** 2; q = lean * (abs(x) / w) ** 2; G.append([(x, y + chord * a - e, z - q + rise * (1 - a) + b * th) for a, b in ((1, 0), (.7, .75), (.3, .9), (.02, .45), (0, .1), (.3, -.05), (.7, -.15))])
    loft('body', G, k, uv, cyc=True, caps=(1, 1), ang=40)
    if post: [bm_put('body', box((s * xp, y + chord * .55, (z + post) / 2 + .005), (.014, chord * .55, z - post + .02), .003, 1), BLK) for s in (1, -1)]
    if end: [bm_put('body', box((s * (w + .004), y + chord * .5, z - end * .25), (.010, chord * 1.15, end), .003, 1), k, uv) for s in (1, -1)]
def roofwing(w, chord=.20, k=None, uv=(LACQ, .9), out=.09, th=.022):      # a small wing that carries the roof on over the back window
    y = S['top']['R1'] + chord - out; h_ = lambda x, y_: TOP.tree.ray_cast(V3((max(1e-4, abs(x)), y_, 3)), V3((0, 0, -1)))[0].z; zt = lambda x, y_: (lambda p, q: V3((x, y_, p + (p - q) / .12 * (y + .10 - y_))))(h_(x, y + .10), h_(x, y + .22)); G = []
    for x in np.linspace(-w, w, sg(19, 7)): e = .07 * (abs(x) / w) ** 3; r = zt(x, y); z = r.z if r is not None else S['top']['mz'] + .4; r1 = zt(x, y - chord * .5); z1 = min(z, r1.z if r1 is not None else z); G.append([(x, y, z - .004), (x, y - chord * .45, z1 + .010), (x, y - chord + e, z1 - .004), (x, y - chord + e, z1 - .004 - th), (x, y - chord * .55, z1 - .05), (x, y - .01, z - .035)])
    loft('body', G, PNT if k is None else k, uv, cyc=True, caps=(1, 1), ang=40); bm_put('body', tube([(x, y - chord + .004 + .07 * (abs(x) / w) ** 3, G[len(G) // 2][2][2] - th * .5) for x in np.linspace(-.14, .14, 7)], .006, 5, 1), RED, (LAMP, .75))
def arches(w, h, k, uv=(PLAIN, 0), r0=.0, sq=2.0, z0=None):      # broad mudguards round the wheel openings
    for y0, n in ((AY, 'F'), (BY, 'R')):
        r = RW + S.get('ar', (.052, .056))[0 if n == 'F' else 1] + r0; G = []; e = 2 / sq
        for t in np.linspace(-.10, math.pi + .10, sg(29, 11)): c, q = math.copysign(abs(math.cos(t)) ** e, math.cos(t)), math.copysign(abs(math.sin(t)) ** e, math.sin(t)); f = lambda a: V3((0, y0 + (r + a) * c, WZ + (r + a) * q)); p0, p1 = f(-.004), f(h); x0 = max((sideat(p.y, max(p.z, .30)) or V3((WX[n] + .05, 0, 0))).x for p in (p0, p1)); x1 = (sideat(p1.y, max(p1.z, .30)) or V3((x0, 0, 0))).x; G.append([(x0 - .06, p0.y, p0.z), (x0 + w, p0.y, p0.z), (x0 + w, *f(h * .35)[1:]), (x1 + w * .35, *f(h * .85)[1:]), (x1 - .02, p1.y, p1.z)])
        for s in (1, -1): loft('body', G, k, uv, mx=MIR if s < 0 else None, face=(3, y0, WZ + .3), ang=40)
def ufoot(y): u = np.linspace(.03, .97, 120); return float(np.interp(y, BODY.at(np.stack([u * BODY.Lu, np.full(120, .05)], 1))[:, 1], u))
def splitter(o=.05, z=.13, t=.018, k=BLK): blade(ufoot(AY + RW + .10), 1, o, z, t, k, sg(36, 12))
def skirt(o=.04, z=.15, t=.014, k=BLK, dz=0): blade(ufoot(BY + RW + .09), ufoot(AY - RW - .09), o, z, t, k, sg(28, 10), dz=dz)
def handle(y, z, k=PNT, uv=PU, l=.13, bar=False):
    o = sideat(y, z)
    for s in (1, -1): X = MIR if s < 0 else None; bm_put('body', box(o + V3((.004, 0, 0)), (.014, l, .024), .005, 1), k, uv, mx=X)
def liv(P): pass
# ---------------------------------------------------------- one car: the skin, the glass, the doors, the cabin
def build(S):
    T = S['top']; zb_, hb_ = cur(S['zb']), (cur(T['hb']) if 'hb' in T else cur([(y, z - .08) for y, z in S['zc']])); PAR['foot'] = lambda y: float(zb_(y)) + .012; PAR['rim'] = lambda y, z: (lambda h: h.x - .006 if h is not None else 0)(sideat(y, max(z, float(zb_(y)) + .03))); ys_ = [-1.20, -1.40, max(-1.75, T['R0'] - DY + .16)]; ys_ = ys_ if ys_[2] < -1.42 else [-1.20, (ys_[2] - 1.2) / 2, ys_[2]]; PAR['shelf'] = [(y, min(q, float(hb_(y + DY)) - DZ + .012)) for y, q in zip(ys_, (.862, .905, .925))]
    PAR['wallz'] = min(.93, float(hb_(-.9 + DY)) - DZ + (.02 if T.get('open') else .0))
    P = shell(PAINTED, FLAT, **{'ink': S.get('ink', True), 'skz': .14 + RW * .2, 'jz': .80 + DZ, 'archa': S.get('archa', .12), 'card': side(BODY, rnd([(.50 + DY, .72 + DZ), (.46 + DY, .42 + DZ), (-.36 + DY, .42 + DZ), (-.42 + DY, .74 + DZ), (-.10 + DY, .76 + DZ)], .06, 3)) if FINE else None, **S.get('shell', {})}); T = S['top']; op = T.get('open'); more = {}
    if T.get('band'): more['pil'] = (S.get('pilk', TRIM), (LACQ, .1))
    if op:
        c_ = cut; g = globals(); g['cut'] = lambda A, L, *a, **k: (lambda r: {**r, 'rest': r['rest'], **{n: (r[n][0], r[n][1][:0]) for n in r if n in ('win', 'quart', 'rwin', 'rear')}})(c_(A, L, *a, **k)); CTo = dict(CT)
        for n in ('win', 'quart', 'rwin', 'rear', 'frame', 'pil'): CT.pop(n, None)
        K = c_(TOP, CT, .055 if FINE else .16); FR = PNT if T.get('fk') is None else T['fk']; panel('body', TOP, K['rest'], FR, (LACQ, .9) if T.get('fk') is None else (LACQ, .1), 0, .02 if FINE else 0, back=TRIM if FINE else None, thick=.02); (panel('glass', TOP, K['screen'], DARKG, (GLASS, .5), 0, 0, off=-.006) if FINE else panel('body', TOP, K['screen'], DARKG, (GLASS, .9), 0, 0)); g['cut'] = c_; g['CT'] = CTo
        if FINE:
            for q in ('glassL', 'glassR'): put(q, [[0, 0, 0]] * 3, [[0, 0, 1]] * 3, [[0, 1, 2]], DARKG, (GLASS, .5))
    else: greenhouse(glass=tuple(n for n in ('win', 'rwin', 'quart', 'screen', 'rear') if n in CT), frame=T.get('fk'), more=more, rk=T.get('rk', (LACQ, .9)))
    if FINE:
        hb_c = cur(T['hb']) if 'hb' in T else cur([(y, z - .08) for y, z in S['zc']]); S['face'](P); D_ = {'mirror': (S['W'][len(S['W']) // 2][1] + .06, .53, S['top']['mz']), 'size': (.95, 1, .95), 'foot': (S['W'][len(S['W']) // 2][1] - .155, .57, S['top']['mz'] - .075), 'handle': (-.40, S.get('hz', .74)), 'sill': .842 + S.get('dsill', 0), **S.get('door', {})}; slid(lambda: door_parts(**D_), ('doorL', 'doorR'))
        for n in ('doorL', 'doorR'): pass
        slid(lambda: raised(lambda: (seats(**S.get('seats', {})), cabin(**{'zcowl': min(0, float(hb_c(S['top']['F0'] - .30)) + .045 - DZ - .905), 'ycowl': min(1, max(.08, (S['top']['F0'] - DY - .13 - .75) / .35)), **S.get('cabin', {})}), aft(**S['aft']) if 'aft' in S else None)), ('inside', 'mirror')); steering('steer', .178, S.get('rim', col(.022, .022, .024, .95)), S.get('spk', SATIN), STI, S.get('spokes', (math.pi, 0, math.pi * 1.5)))
        for k in ('dial', 'nav', 'mir'): PAR[k] = [PAR[k][0], PAR[k][1] + DY, *PAR[k][2:]]
    elif 'plain' in S: S['plain'](P)
    S.get('both', lambda P: None)(P)
def finish(S):
    global FINE; build(S); L_, T_ = S['lamp'], S['tlamp']; at = {'doorR': PIV, 'doorL': (-PIV[0], *PIV[1:])}; HI = {n: merge(L) for n, L in NODE.items()}; NODE.clear(); say('fine', {n: len(m[4]) for n, m in HI.items()}); FINE = False; build(S); LO = [m for L in NODE.values() for m in L]; exec(SRC[SRC.index('def thin('):SRC.index("MESH = dict(HI)")], globals())
    for n, m in HI.items():
        q = GOAL.get('door' if n.startswith('door') else n)
        if q and len(m[4]) > q: HI[n] = squeeze_(m, int(q * S.get('fat', 1)))
    MESH = dict(HI); big_ = lambda m: len(m[0]) and (np.linalg.norm(np.ptp(m[0], axis=0)) > .30 or m[3][0, 3] > .99); MESH['far'] = merge([slim_([[q.copy() for q in m] for m in LO if big_(m)], 560), wheels_far()]); MESH['lo'] = slim_(LO, 6000); g = globals(); SPOT = {'steer': Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X')}; g['SPOT'], g['MESH'], g['HI'] = SPOT, MESH, HI; exec(SRC[SRC.index('def place('):SRC.index("for n in MESH:\n")], globals())
    H = float(TOP.G[..., 2].max()) if not S['top'].get('open') else S['top'].get('Ho', S['top']['mz'] + .28); v3 = lambda p: [p[0], p[2], -p[1]]; yl, yt = -frontat(*L_).y - .01, -backat(*T_).y + .01
    E = {'L': float(max(-yl, 0) * 0 + BODY.G[..., 1].max() - BODY.G[..., 1].min()), 'mid': float(BODY.G[..., 1].max() + BODY.G[..., 1].min()) / 2, 'W': float(BODY.G[..., 0].max() * 2), 'H': H, 'wr': RW, 'axF': AY, 'axR': BY, 'xF': WX['F'], 'xR': WX['R'], 'eye': v3(EYE), 'steer': v3(WHC), 'tilt': WHT, 'grip': .178, 'pivot': v3(PIV), 'dial': PAR['dial'], 'nav': PAR['nav'], 'mir': PAR['mir'], 'gauge': PAR['gauge'], 'lamp': [L_[0], L_[1], yl], 'tail': [T_[0], T_[1], yt], 'handle': [float(sideat(-.42 + DY, S.get('hz', .74)).x), S.get('hz', .74), .42 - DY], 'seat': [-.36, .435 + DZ, .245 - DY], 'pull': [.72, .67 + DZ, -.20 - DY], 'open': 1.12, 'pedal': [.70 + DY, .27 + DZ], 'up': DZ, 'fwd': DY, 'line': float(BODY.at(BB[len(BB) // 2:len(BB) // 2 + 1])[0][2]), 'roof': H - .05, 'rw': S.get('rw', [.9, .9]), 'wheel': S.get('wheel', 0), 'open_': int(bool(S['top'].get('open'))), 'rows': 2 if S.get('rdoor') or S.get('back', 0) else 1, 'floor': .26 + DZ}
    for n in MESH: MESH[n] = pure(MESH[n]) if len(MESH[n][4]) > 4 else MESH[n]
    tot = write(os.path.join(OUT, NAME + '.gltf.json'), MESH, at, E); say('total', tot, os.path.getsize(os.path.join(OUT, NAME + '.gltf.json')))
def pure(m):      # one material to a triangle: after thinning, a corner may have that of the sheet next door
    P, N, U, K, F = m; kd_ = np.floor(U[:, 0] * 16); key = kd_ * 100 + np.where((kd_ == 6) | (kd_ == 12), np.round(U[:, 1] * 50), 0); k = key[F]; bad = np.where((k[:, 0] != k[:, 1]) | (k[:, 1] != k[:, 2]))[0]; F = F.copy(); A = []; n = len(P)
    for t in bad:
        a, b, c = k[t]; w = 0 if a == b or a == c else 1 if b == c else 0; src = F[t, w]
        for j in range(3):
            if k[t, j] != k[t, w]: o = F[t, j]; A.append((P[o], N[o], U[src], K[src])); F[t, j] = n; n += 1
    return [np.concatenate([q, np.array([a[i] for a in A], q.dtype)]) if A else q for i, q in enumerate((P, N, U, K))] + [F]
def wheels_far():      # four plain wheels for cars far down the street
    K = NODE.copy(); NODE.clear()
    for k, y in (('F', AY), ('R', BY)):
        for s in (1, -1):
            for r, x, c, uv in ((RW, .10, RUB, (RUBB, .9)), (RW * .70, .104, col(.30, .30, .31, .3), (CAST, 0))): loft('w', [[(s * (WX[k] + x), y + q * math.sin(a), RW + q * math.cos(a)) for a in np.linspace(0, TAU, 10)] for q in (.001, r)], c, uv, face=(9 * s, y, RW))
    m = merge(NODE['w']); NODE.clear(); NODE.update(K); return m
def smooth_(a, b):      # b is a thinned: its normals read off the old surface, blended across the old triangle, or wide paint looks crumpled
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    P, N, T = a[0], a[1], a[4]; V = [Vector(p) for p in P]; tr = BVHTree.FromPolygons(V, T.tolist()); F = b[4]; Q = b[0][F]; f = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); f /= np.linalg.norm(f, axis=1)[:, None] + 1e-12; I = F.reshape(-1); O = b[1][I].copy(); p0 = Q.reshape(-1, 3); mid = np.repeat(Q.mean(1), 3, 0) - p0; l = np.linalg.norm(mid, axis=1); p1 = p0 + mid * np.minimum(.6, .016 / (l + 1e-9))[:, None]; f = np.repeat(f, 3, 0)      # read a little inside the triangle: right at a panel gap the old surface already rolls over the edge
    for i in range(len(I)):
        best = None
        for c, fn, t, d in tr.find_nearest_range(tuple(p1[i]), .006) or [tr.find_nearest(tuple(p1[i]))]:
            if t is None: continue
            g = T[t]; w = poly_3d_calc([V[j] for j in g], c); m = sum(x * N[j] for x, j in zip(w, g)); q = np.linalg.norm(m); e = d - .004 * (m @ f[i]) / (q + 1e-9)
            if q > 1e-6 and (m @ f[i]) / q > .5 and (best is None or e < best[0]): best = (e, m / q)
        if best: O[i] = best[1]
    key = np.unique(np.round(p0 * 4000).astype(int), axis=0, return_inverse=True)[1].reshape(-1); R = O.copy(); G = {}
    for i, k in enumerate(key): G.setdefault(k, []).append(i)
    for L in G.values():      # corners that meet share one normal unless there is an edge between them
        M = O[L]; W = (M @ M.T) > .94; A = W @ M; R[L] = A / (np.linalg.norm(A, axis=1)[:, None] + 1e-9)
    A = np.concatenate([p0, R, b[2][I], b[3][I]], 1); U, w = np.unique(np.round(A, 4), axis=0, return_inverse=True); return [U[:, :3], U[:, 3:6], U[:, 6:8], U[:, 8:12], w.reshape(-1, 3).astype(F.dtype)]
def parts_(m):      # a sheet in pieces of one material and one colour each, so that thinning leaves the borders between them alone
    m = pure(m); F = m[4]; c = F[:, 0]; key = np.floor(m[2][c, 0] * 16) * 1000 + np.where(np.isin(np.floor(m[2][c, 0] * 16), (6, 12)), np.round(m[2][c, 1] * 20), 0) * 20 + (0 if m is None else np.round(m[3][c, :3].max(1) * 6)); out = []
    for k in np.unique(key): f = F[key == k]; u = np.unique(f); out.append([m[0][u], m[1][u], m[2][u], m[3][u], np.searchsorted(u, f)])
    return out
def squeeze_(m, goal):      # fewer triangles: letters and lamps keep theirs, wide sheets give
    L = parts_(m); kind = [int(q[2][0, 0] * 16) for q in L]; fix = sum(len(q[4]) for q, k in zip(L, kind) if k in (12, 13)); n = sum(len(q[4]) for q in L) - fix; r = max(.05, (goal - fix) / max(n, 1))
    return merge([q if k in (12, 13) or r >= 1 else smooth_(q, thin(q, int(len(q[4]) * r))) if len(q[4]) > 60 and k == 1 or len(q[4]) > 400 else thin(q, int(len(q[4]) * r)) for q, k in zip(L, kind)])
def slim_(L, goal): L = [p for m in L for p in (parts_(m) if len(m[4]) > 60 else [m])]; n = sum(len(m[4]) for m in L); t = [(q, thin(q, int(len(q[4]) * goal / n))) for q in L]; return merge([smooth_(q, w) if len(q[4]) > 60 and w is not q else w for q, w in t])
exec(open(os.path.join(HERE, 'fleet_cars.py')).read()); S = CARS[NAME]() if callable(CARS[NAME]) else CARS[NAME]
looks(PNT, S.get('lea', col(.045, .045, .047, .60)), S.get('lea2', col(.085, .083, .080, .70)), S.get('sti', col(.35, .35, .34, .7)), trim=S.get('inl', col(.10, .10, .105, .30, 1)), roof=S['top'].get('rk_', None), skirt=S.get('sk'), lining=S.get('lining', col(.055, .054, .052, .95)), mirror=S.get('mirk')); PAR.update(S.get('par', {})); shape(S); shapes_only(); cutlines()
if 'look' in sys.argv:
    build(S); PAR.clear() if 0 else None; say('built', {n: sum(len(d[4]) for d in L) for n, L in NODE.items()})
    for k, y in (('F', AY), ('R', BY)):
        for s in (1, -1): bm_put('w' + k, cyl((s * (WX[k] - .12), y, RW), (s * (WX[k] + .10), y, RW), RW, 40, .02), col(.02, .02, .02, .8)); bm_put('w' + k, cyl((s * (WX[k] - .10), y, RW), (s * (WX[k] + .104), y, RW), RW * .74, 40, .01), col(.4, .4, .4, .3, 1))
    for d in NODE.get('steer', []): q = Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X'); M = np.array(q); d[0] = d[0] @ M[:3, :3].T + M[:3, 3]; d[1] = d[1] @ M[:3, :3].T
    for n, L in NODE.items():      # a paint to judge the shape by
        for d in L: w = (d[3][:, :3].min(1) > .99) & (d[2][:, 1] > .5); d[3][w, :3] = np.sqrt(np.array(S.get('show', (.35, .03, .02))))
    a = sys.argv[sys.argv.index('look') + 1:]; k = max(1, S['F'] / 2.35); VIEWS = {n: (tuple(np.array(c) * k), t, f) for n, (c, t, f) in VIEWS.items()}; preview({q: VIEWS[q] for q in a[1].split(',')}, a[0], 640, 360, int(a[2]) if len(a) > 2 else 8); sys.exit()
finish(S)
