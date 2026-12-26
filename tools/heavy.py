"""Buses, lorries and the fire engine. usage: python heavy.py <name> [look <dir> f34,r34 [samples]]   makes assets/fleet/<name>.gltf.json
Same parts and the same kinds of paint as the cars of the fleet (fleet.py), so the game draws and opens them the same way. The designs are in heavy_all.py.
A body is a box with round edges, given by its plan at every height; doors, windows and lamps are cut out of its sheet, on each side for itself. x right, y forward, z up, metres."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); F_ = open(os.path.join(HERE, 'fleet.py')).read(); exec(F_[:F_.index("exec(open(os.path.join(HERE, 'fleet_cars.py'")])
GOAL = {'body': 24000, 'inside': 11000, 'steer': 700, 'door': 1500, 'glass': 1300, 'mirror': 400}; LINE = col(.30, .30, .29, .85); FLR = col(.055, .055, .058, .9); YEL = col(.72, .44, .02, .35); BLG = col(.006, .006, .007, .10); GRY = col(.20, .20, .205, .6); ZINC = col(.42, .43, .44, .42, 1); FRAME = col(.028, .028, .030, .65)
frontat, backat = (lambda x, z: hit_(x, z, 12, -1)), (lambda x, z: hit_(x, z, -12, 1))
class Sheet(Surf):
    def __init__(s, G):
        s.G = G; s.nv, s.nu = G.shape[:2]; nu, nv = s.nu, s.nv; s.nrm(); s.Lu = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max(); s.Lv = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).max(); s.F = [(a, a + 1, a + nu + 1, a + nu) for j in range(nv - 1) for a in range(j * nu, j * nu + nu - 1)]; s.tree = BVHTree.FromPolygons(G.reshape(-1, 3).tolist(), s.F)
def hull(F, R, W, zb, zt, rF=.28, rR=.16, front=((0, 0), (5, 0)), rear=((0, 0), (5, 0)), tuck=((0, 0), (5, 0)), bow=.06, bowR=.02, ro=.16, crown=.05, low=.03, kF=1., n=(14, 8, 150, 12, 18)):
    f, r, t = cur(front), cur(rear), cur(tuck); Z = [(zb, low), (zb + low * .3, low * .3), *[(z, 0) for z in np.linspace(zb + low, zt - ro, 40)], *[(zt - ro + ro * math.sin(a), ro * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 11)[1:]]]; Wt = W - float(t(zt)); Z += [(zt + crown * (1 - ((Wt - i) / (Wt - ro)) ** 2), i) for i in np.linspace(ro, Wt, 20)[1:]]; G = []
    for z, i in Z:
        w = max(0, W - float(t(z)) - i); yF, yR = F - float(f(z)) - i * kF, R + float(r(z)) + i; a, b = min(w, max(rF - i, .02)), min(w, max(rR - i, .02)); P = [(x, yR + bowR * (x / max(w - b, 1e-6)) ** 2) for x in np.linspace(0, w - b, n[0])]; c = yR + bowR * (w > 0) + b; P += [(w - b + b * math.sin(q), c - b * math.cos(q)) for q in np.linspace(0, math.pi / 2, n[1] + 1)[1:]]; e = yF - bow * (w > 0) - a; P += [(w, y) for y in np.linspace(c, e, n[2])[1:]]; P += [(w - a + a * math.cos(q), e + a * math.sin(q)) for q in np.linspace(0, math.pi / 2, n[3] + 1)[1:]]; P += [(x, yF - bow * (x / max(w - a, 1e-6)) ** 2) for x in np.linspace(w - a, 0, n[4])[1:]]; G.append([(x, y, z) for x, y in P])
    return Sheet(np.array(G))
def use(B, F=None, R=None): g = globals(); g['BODY'] = B; g['S'] = {'F': float(B.G[..., 1].max()) if F is None else F, 'R': float(B.G[..., 1].min()) if R is None else R}; g['LU'], g['LV'] = B.Lu, B.Lv
R_ = lambda y0, y1, z0, z1, r=.05, n=3: rnd([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, n)      # a window with round corners in side view
sd_ = lambda P, st=.05: side(BODY, P, st, 9.)
def halfway(L, end, st=.04):      # a drawing on the nose (1) or the tail (-1) from the middle out: x, z. Closes itself along the middle
    o = []
    for x, z in dense(L, st, False):
        h = BODY.tree.ray_cast(V3((max(x, 1e-4), 12 * end, z)), V3((0, -end, 0))); o.append(BODY.inv(h[0], h[2]) if h[0] is not None else None)
    o = clean(o); m = BODY.Lu + .1 if end > 0 else -.1; return np.concatenate([o, [(m, o[-1][1]), (m, o[0][1])]])
def shut(L, end, st=.03): return clean([(lambda h: BODY.inv(h[0], h[2]) if h[0] is not None else None)(BODY.tree.ray_cast(V3((max(x, 1e-4), 12 * end, z)), V3((0, -end, 0)))) for x, z in dense(L, st)])      # the same for a closed drawing beside the middle
def archcut(y0, r, z0=None): z0 = RW if z0 is None else z0; P = [(lambda h: BODY.inv(h[0], h[2]) if h[0] is not None else None)(BODY.tree.ray_cast(V3((9, y0 + r * math.cos(t), z0 + r * math.sin(t))), V3((-1, 0, 0)))) for t in np.linspace(-.9, math.pi + .9, 60)]; P = clean(P); return np.concatenate([P, [(P[-1][0], -.1), (P[0][0], -.1)]])
def archline(y0, r, w=.05, k=BLK, sides=(1, -1)):      # a rubber lip and a dark house round a wheel
    for s in sides:
        T_ = np.linspace(-.42, math.pi + .42, sg(34, 10)); X = [(lambda h: h[0].x if h[0] is not None else HW)(BODY.tree.ray_cast(V3((9, y0 + r * math.cos(t), max(RW + r * math.sin(t), ZB + .02))), V3((-1, 0, 0)))) for t in T_]; f = lambda a, dx: [(s * (x + dx), y0 + (r + a) * math.cos(t), max(ZB, RW + (r + a) * math.sin(t))) for x, t in zip(X, T_)]
        loft('body', [f(w, -.004), f(w * .7, .016), f(.004, .016), f(-.006, 0), f(-.006, -.06)], k, face=(s * 9, y0, RW + .4), ang=50); loft('body', [f(-.004, -.01), [(s * .42, y0 + (r - .004) * math.cos(t), max(ZB, RW + (r - .004) * math.sin(t))) for t in T_]], DARK, face=(s * .8, y0, RW)); bm_put('body', cyl((s * .42, y0, RW), (s * .415, y0, RW), r, 20), DARK)
def lined(node, *a, **k): panel(node, *a, **k); (NODE[node][-1][2].__setitem__(slice(None), (PLAIN, 0)) if k.get('back') is not None else None)      # a sheet whose inner skin is not painted
def skins(L, one, what, lining=LINE, thick=.045, step=.07, box=None):
    """cuts the sheet for the right (1) and the left (-1). L: outlines on both sides, one: {side: outlines there only}, what: {name: (kind, options)}
    kinds: glass, band (a dark gloss sheet), door, doorglass, pocket (depth), gap (a panel of paint with a line round it), (colour, uv), hole"""
    P = {}
    for s in (1, -1):
        Q = {**L, **one.get(s, {})}; ord_ = sorted(Q, key=lambda n: what.get(n, ('',))[0] not in ('band', 'door')); p = cut(BODY, {n: Q[n] for n in ord_}, step if FINE else .30, box=box); P[s] = p; lk = dict(gap=0, lip=.012 if FINE else 0)
        lined('body', BODY, p['rest'], PNT, PU, 0, .014 if FINE else 0, sides=(s,), back=lining if FINE else None, thick=thick)
        for n in Q:
            if not len(p[n][1]): continue
            k, *o = what.get(n, ('gap',)); o = o[0] if o else None; D_ = 'door' + 'LR'[s > 0] if FINE else 'body'; H_ = 'glass' + 'LR'[s > 0]
            if k == 'glass': panel('glass', BODY, p[n], DARKG, (GLASS, .5), 0, 0, off=-.004, sides=(s,)) if FINE else panel('body', BODY, p[n], DARKG, (GLASS, .9), 0, 0, sides=(s,))
            elif k == 'doorglass': panel(H_, BODY, p[n], DARKG, (GLASS, .5), 0, 0, off=-.004, sides=(s,)) if FINE else panel('body', BODY, p[n], DARKG, (GLASS, .9), 0, 0, sides=(s,))
            elif k == 'band': lined('body', BODY, p[n], BLG if o is None else o, (LACQ, .1), 0, .012 if FINE else 0, sides=(s,), back=lining if FINE else None, thick=thick)
            elif k == 'door': lined(D_, BODY, p[n], PNT if o is None else o, PU if o is None else (LACQ, .1), .005, .034 if FINE else 0, sides=(s,), back=GRY if FINE else None, thick=.036, lipk=BLK)
            elif k == 'pocket': pocket('body', BODY, p[n], o or .06, BLK, DARK, sides=(s,))
            elif k == 'gap': panel('body', BODY, p[n], PNT, PU, .004 if FINE else 0, .014 if FINE else 0, sides=(s,), lipk=DARK)
            elif k == 'sheet': panel('body', BODY, p[n], *o, .003 if FINE else 0, .012 if FINE else 0, sides=(s,), lipk=DARK)
            elif k == 'jamb': pass
    return P
def B(c, s, k, r=.01, uv=(PLAIN, 0), node='inside', mx=None, seg=1): bm_put(node, box(c, s, min(r, min(s) * .45) if FINE else 0, seg, mx), k, uv)
def T(P, r, k, uv=(PLAIN, 0), node='body', seg=8, res=5): bm_put(node, tube([tuple(p) for p in P], r, sg(seg, 4), sg(res, 2)), k, uv)
def both_(f): f(1); f(-1)
def lampbox(c, w, h, k, uv, d=(0, 1, 0), t=.03, rim=BLK, node='body'):      # a lamp on the sheet: a dark frame and its lens
    c, d = V3(c), V3(d).normalized(); M = axes(c, V3((0, 0, 1)).cross(d) if abs(d.z) < .9 else (1, 0, 0), d); bm_put(node, box((0, 0, 0), (w + .03, h + .03, t), .006 if FINE else 0, 1), rim, mx=M); bm_put(node, box((0, 0, t * .5), (w, h, .012), .004 if FINE else 0, 1), k, uv, mx=M)
def roundlamp(x, z, r, y=None, k=WHITE, uv=(LAMP, .25), s_=(1, -1)):
    for s in s_: p = frontat(x, z) if y is None else V3((x, y, z)); b = Bowl(V3((s * p.x, p.y, p.z)) + V3((0, -.02, 0)), (1, 0, 0), (0, 1, 0)); b.lens([(r * 1.2, -.02), (r * 1.2, .030), (r * 1.1, .040), (r, .030), (r * .9, .01)], CHROME, seg=22, uv=(CAST, 0)) if 0 else b.lens([(r * 1.2, -.02), (r * 1.2, .030), (r * 1.1, .040), (r, .030), (r * .9, .01)], CHROME, seg=22); b.lens([(r * .97, .026), (r * .7, .036), (0, .042)], k, uv, seg=18)
def headlamps(z, x0, x1, h, day=True, ind=True):      # behind a clear cover: a line of daylight, two round beams, a blinker outside
    xm = (x0 + x1) / 2; P = shut(rnd([(x0, z - h / 2), (x1, z - h / 2 + .02), (x1, z + h / 2 + .02), (x0, z + h / 2)], h * .3, 3), 1); return P
def driver(hy, fl, x=-.60, up=.45, big=.225, wh=-.80, fwd=.49, rise=.35):      # hy: hips from the middle, fl: the floor of the cabin
    g = globals(); g['HIP'] = (x, hy, fl + up); g['FL'] = fl; g['EYE'] = (x, hy, fl + up + .643); g['WHC'] = (x, hy + fwd, fl + up + rise); g['WHT'] = wh; g['BIG'] = big
def seat1(x, y, z, k=None, w=.48, h=.62, sus=True):      # the driver's: on a sprung foot, high back
    k = LEA if k is None else k; B((x, y + .02, z - .075), (w, .50, .13), k, .045, (HIDE, 0), seg=3); M = Matrix.Translation((x, y - .26, z - .02)) @ Matrix.Rotation(-.14, 4, 'X').inverted(); bm_put('inside', box((0, 0, h * .5), (w - .02, .11, h), .04 if FINE else 0, 3), k, (HIDE, 0), mx=M); bm_put('inside', box((0, -.01, h + .10), (.26, .08, .16), .03 if FINE else 0, 2), k, (HIDE, 0), mx=M)
    if FINE: both_(lambda s: (bm_put('inside', box((s * (w * .42), .045, h * .46), (.07, .07, h * .72), .03, 2), LEA2, (HIDE, 0), mx=M), bm_put('inside', cyl((s * .06, -.01, h - .03), (s * .06, -.01, h + .06), .008, 6), STEEL, mx=M)))
    B((x, y - .02, (z - .14 + FL) / 2), (.30, .34, z - .14 - FL), BLK, .03)
def pair(x, y, z, k, w=.86, h=.64, head=0, dir=1, flr=None, base=True):      # two seats side by side for passengers. z: the cushion
    f = lambda c, s, r, q=k, uv=(CARPET, 0), n=2: B(c, s, q, r, uv, seg=n); f((x, y, z - .05), (w, .42, .10), .035); M = Matrix.Translation((x, y - dir * .21, z - .02)) @ Matrix.Rotation(dir * .16, 4, 'X')
    for s in ((-1, 1) if FINE else (0,)): bm_put('inside', box((s * w * .25, 0, h / 2), (w * (.48 if FINE else 1), .07, h), .03 if FINE else 0, 2), k, (CARPET, 0), mx=M); (bm_put('inside', box((s * w * .25, dir * .01, h - .06), (w * .36, .085, .17), .03, 2), LEA2, (HIDE, 0), mx=M) if head and FINE else None)
    if FINE: bm_put('inside', box((0, -dir * .040, h * .5), (w * .98, .012, h * .92), .004, 1), GRY, mx=M); T([(x - w * .42, y - dir * .10, z + h * .9), (x - w * .40, y - dir * .10, z + h + .05), (x + w * .40, y - dir * .10, z + h + .05), (x + w * .42, y - dir * .10, z + h * .9)], .011, YEL, node='inside', seg=6, res=2) if not head else None
    if base: B((x, y, (z - .10 + (flr if flr is not None else 0)) / 2), (.07, .30, z - .10 - (flr or 0)), GRY, .01)
def dash(w0, w1, y0, y1, zt, zb, nav=True, tall=.0):      # from x w0 to w1; y0: its edge towards the driver, y1: below the windscreen
    y0, zt, dz = HIP[1] + .72, EYE[2] - .34, EYE[2] - .225; c = V3(WHC); x = c.x; bm_put('inside', solid(grid([[(q, y0, zb), (q, y0 - .03, zt - .16), (q, y0 + .01, zt - .03), (q, y0 + .07, zt), (q, y1, zt + tall), (q, y1, zb)] for q in (w0, w1)], caps=(1, 1))), SATIN, (HIDE, 0), 25)
    dy = y0 - .035; bm_put('inside', solid(grid([[(x + s * (.235 - .02 * (i == 3)), y0 + a, b) for s, a, b in ((-1, -.028, dz - .085), (1, -.028, dz - .085), (1, -.05, dz + .065), (-1, -.05, dz + .065))] if 0 else [(x - .235, y0 - .028 + q, dz - .085), (x + .235, y0 - .028 + q, dz - .085), (x + .225, y0 - .05 + q, dz + .070), (x - .225, y0 - .05 + q, dz + .070)] for i, q in enumerate((0, .20))], caps=(1, 1))), BLK, (HIDE, 0), 30)
    PAR['gauge'] = [[-.156, .030], [-.083, .034], [0, .043], [.083, .034], [.156, .030]]; PAR['dial'] = [x, dy - .012 - .018, dz - .005, .40, .10, 0.]; nx = x + .47; B((nx, y0 - .02, dz - .02), (.27, .03, .16), BLK, .01); PAR['nav'] = [nx, y0 - .040, dz - .02, .24, .13]; PAR['mir'] = [0, S['F'] - .3, ZT - .3, .232, .064]
    if FINE:
        for i in range(8): B((x - .30 + i * .058 + (.20 if i > 3 else 0), y0 - .034, zt - .095), (.036, .012, .022), [GRY, BLK, GRY, col(.5, .03, .02, .4)][i % 4], .004)
        T([c + V3((0, .05, -.03)), c + V3((0, .22, -.30)), (x, y0 + .04, zb + .10)], .035, BLK, node='inside', seg=10, res=3); both_(lambda s: T([c + V3((0, .06, -.045)), c + V3((s * .10, .05, -.03)), c + V3((s * .17, .02, -.005))], .008, BLK, node='inside', seg=6, res=3))
def pedals(): x, y, z = HIP; [B((x + a, y + .66, FL + .11), (.06, .03, .11), BLK, .008, mx=None) for a in (-.02, .10)] if FINE else None
def mirrors(x, y, z, h=.42, w=.20, out=.20, fwd=.10, hang=True, small=True):      # on arms, as buses and lorries have them. A looking glass on 'mirror'
    for s in (1, -1):
        c = V3((s * (x + out), y + fwd, z)); q = V3((s * x, y, z + (h * .75 if hang else h * .35)))
        T([q, q.lerp(c, .55) + V3((0, .02, .04 if hang else .02)), c + V3((0, .02, h * .5))], .017, BLK, seg=8); T([V3((s * x, y, z - h * .1)), c + V3((0, .03, -h * .15))], .012, BLK, seg=6) if not hang else None
        M = Matrix.Translation(c) @ Matrix.Rotation(-s * .14, 4, 'Z'); bm_put('body', box((0, .035, 0), (w, .07, h), .028 if FINE else 0, 3), BLK, (LACQ, .1), mx=M)
        if FINE:
            for z0, z1 in ((-h * .20, h * .46), (-h * .46, -h * .23)) if small else ((-h * .46, h * .46),):
                P = [(-w * .43, -.002, z0), (w * .43, -.002, z0), (w * .43, -.002, z1), (-w * .43, -.002, z1)]; X = np.array([tuple(M @ V3(p)) for p in P]); t = (np.array([-1, 1, 1, -1]) * s + 1) / 2; u = (.66 + .32 * t) if s < 0 else (.34 - .32 * t); U = np.stack([(13.01 + .98 * u) / 16, np.array([.08, .08, .92, .92])], 1); n = np.tile(np.array(M.to_3x3() @ V3((0, -1, 0))), (4, 1)); f = np.array([[0, 1, 2], [0, 2, 3]]); put('mirror', X, n, f if np.dot(np.cross(X[1] - X[0], X[2] - X[0]), n[0]) > 0 else f[:, ::-1], MIRR, U)
def wiper(xs, z, l, end=1, tilt=.35):      # (x of the pivot, which way it lies)
    if not FINE: return
    for x, d in xs:
        P = [frontat(abs(x + d * l * t), z + l * tilt * t) for t in (0, .33, .66, 1)]; T([V3((x + d * l * t, p.y + .030, z + l * tilt * t)) for t, p in zip((0, .33, .66, 1), P)], .009, BLK, seg=6, res=3); P = [frontat(abs(x + d * l * t), z + l * tilt * t + .05) for t in (.35, .7, 1.25)]; T([V3((x + d * l * t, p.y + .014, z + l * tilt * t + .05)) for t, p in zip((.35, .7, 1.25), P)], .008, BLK, (RUBB, .1), seg=5, res=3)
def flat(P, c, x, n, k, uv=(PLAIN, 0), t=.006, node='body'):      # a flat sign: outline P (across, up) on a plane at c that looks along n
    M = axes(c, x, n); bm_put(node, solid(grid([[(a, b, z) for a, b in P] for z in (0, t)], caps=(1, 1))), k, uv, mx=M)
def sign(text, c, size, n=(0, 1, 0), k=WHITE, uv=(LAMP, .05), wide=1.05, deep=.004, node='_ink'):      # flat letters; kept as they are when the rest is thinned out
    if not FINE and size < .15: return
    q = bpy.data.curves.new('t', 'FONT'); q.body = text; q.size = size; q.align_x = 'CENTER'; q.space_character = wide; q.resolution_u = (2 if size > .3 else 1) if FINE else 1; o = bpy.data.objects.new('t', q); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    M = axes(V3(c) + V3(n) * deep, V3((0, 0, 1)).cross(V3(n)), n); P = np.array([tuple(M @ v.co) for v in me.vertices]);
    if n[1] and abs((frontat if n[1] > 0 else backat)(c[0], c[2] + size * .3).y - c[1]) < .05:      # round the bow of the nose
        for v in P: v[1] = (frontat if n[1] > 0 else backat)(v[0], v[2]).y + n[1] * (deep + .002)
    me.calc_loop_triangles(); F = np.array([t.vertices for t in me.loop_triangles]); nn = np.array(n, float); a = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) @ nn; F[a < 0] = F[a < 0][:, ::-1]; F = F[np.abs(a) > 1e-9]; put(node, P, np.tile(nn, (len(P), 1)), F, k, uv)
def inward(m, P):      # where the light at a corner is measured: a little way into its largest face, or a wide sheet goes dark from what stands at its edges
    F = m[4]; p = m[0][F]; a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1); o = np.argsort(a); best = np.zeros(len(P), int); best[F[o].reshape(-1)] = np.repeat(o, 3); d = p.mean(1)[best] - P; l = np.linalg.norm(d, axis=1)[:, None] + 1e-9; return P + d * np.minimum(.6, .22 / l)
def rails_(P, r, k, node='body', seg=6): [T(p, r, k, node=node, seg=seg, res=1) for p in P]
def tailset(x, z, h=.34, w=.13, y=None):      # upright cluster at the back: blinker, stop, tail, reverse
    for s in (1, -1):
        p = backat(x, z) if y is None else V3((x, y, z)); p = V3((s * p.x, p.y, p.z)); bm_put('body', box(p, (w + .03, .05, h + .03), .012 if FINE else 0, 1), BLK); q = h / 4
        for i, (k, v) in enumerate(((AMBER, .45), (RED, .75), (RED, .65), (WHITE, .85))): bm_put('body', box(p + V3((0, -.027, h * .375 - i * q)), (w, .014, q * .86), .004 if FINE else 0, 1), k, (LAMP, v))
def chassis(y0, y1, z=.72, x=.40, h=.22): [bm_put('body', box((s * x, (y0 + y1) / 2, z), (.075, y1 - y0, h), .008 if FINE else 0, 1), FRAME) for s in (1, -1)]; [bm_put('body', box((0, y, z), (x * 2, .07, h * .7), 0), FRAME) for y in np.linspace(y0 + .2, y1 - .2, 5 if FINE else 2)]
def axle(y): bm_put('body', cyl((-WX['R'], y, RW), (WX['R'], y, RW), .065, 10), FRAME); bm_put('body', lathe([(0, -.17), (.12, -.14), (.17, 0), (.12, .14), (0, .17)], sg(16, 6), 'x', at=(0, y, RW)), FRAME)
def wheels_far():
    K = NODE.copy(); NODE.clear(); hub = lambda a: ((0, a - .001, col(.30, .30, .31, .3), (CAST, 0)),)
    for x0, y in ((WX['F'] + .165, AY), *[(WX['R'] + .29, b) for b in (BY, *meta.get('axles', []))]):
        for s in (1, -1):
            for r, x, c, uv in ((RW, x0, RUB, (RUBB, .9)), (RW * .62, x0 + .004, col(.30, .30, .31, .3), (CAST, 0))): loft('w', [[(s * x, y + q * math.sin(a), RW + q * math.cos(a)) for a in np.linspace(0, TAU, 10)] for q in (.001, r)], c, uv, face=(9 * s, y, RW))
    m = merge(NODE['w']); NODE.clear(); NODE.update(K); return m
def finish_(meta, path=None):
    global FINE; g = globals(); at = {'doorR': PIV, 'doorL': (-PIV[0], *PIV[1:])}; build(); ink = NODE.pop('_ink', []); HI = {n: merge(L) for n, L in NODE.items()}; NODE.clear(); say('fine', {n: len(m[4]) for n, m in HI.items()}); FINE = False; build(); ink2 = NODE.pop('_ink', []); LO = [m for L in NODE.values() for m in L]; exec(SRC[SRC.index('def thin('):SRC.index("MESH = dict(HI)")], globals())
    for n in ('doorL', 'doorR', 'glassL', 'glassR'):
        if n not in HI: HI[n] = [np.zeros((3, 3)), np.tile([0., 0, 1], (3, 1)), np.zeros((3, 2)), np.zeros((3, 4)), np.array([[0, 1, 2]])]
    for n, m in HI.items():
        q = GOAL.get('door' if n.startswith('door') else n)
        if q and len(m[4]) > q: HI[n] = squeeze_(m, int(q * meta.get('fat', 1)))
    if ink: HI['body'] = merge([HI['body'], *ink]); say('letters', sum(len(m[4]) for m in ink), sum(len(m[4]) for m in ink2))
    big_ = lambda m: len(m[0]) and (np.linalg.norm(np.ptp(m[0], axis=0)) > .55 or m[3][0, 3] > .99); MESH = dict(HI); say('low', sum(len(m[4]) for m in LO)); plain = lambda m: len(m[4]) <= 16 and np.linalg.norm(np.ptp(m[0], axis=0)) > 1.6; boxes = [[q.copy() for q in m] for m in LO if len(m[0]) and plain(m)]; MESH['far'] = merge([slim_([[q.copy() for q in m] for m in LO if big_(m) and not plain(m)], meta.get('far', 760)), *boxes, wheels_far()]); MESH['lo'] = merge([slim_([m for m in LO if not (len(m[0]) and plain(m))], meta.get('lo', 7000) - sum(len(m[4]) for m in ink2)), *[m for m in LO if len(m[0]) and plain(m)], *ink2]); g['SPOT'] = {'steer': Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X')}; g['MESH'], g['HI'] = MESH, HI; exec(SRC[SRC.index('def place('):SRC.index("for n in MESH:\n")].replace('P, N = q[0], q[1]\n', 'P, N = q[0], q[1]\n    P = inward(m, P)\n'), globals()); v3 = lambda p: [float(p[0]), float(p[2]), -float(p[1])]
    lo = np.concatenate([m[0] for n, m in MESH.items() if n == 'body']); hx, hy, hz = HIP; yl, yt = -frontat(*LAMPS[0]).y - .01 if len(LAMPS[0]) < 3 else -LAMPS[0][2], -backat(*LAMPS[1]).y + .01 if len(LAMPS[1]) < 3 else -LAMPS[1][2]; H = meta.pop('H', ZT + .06)
    E = {'big': 1, 'L': 2 * F_L, 'mid': 0., 'W': HW * 2, 'H': H, 'wr': RW, 'axF': AY, 'axR': BY, 'xF': WX['F'], 'xR': WX['R'], 'eye': v3(EYE), 'steer': v3(WHC), 'tilt': WHT, 'grip': BIG, 'pivot': v3(PIV), 'dial': PAR['dial'], 'nav': PAR['nav'], 'mir': PAR['mir'], 'gauge': PAR['gauge'], 'lamp': [LAMPS[0][0], LAMPS[0][1], yl], 'tail': [LAMPS[1][0], LAMPS[1][1], yt], 'seat': [hx, hz, -hy], 'pull': [HW - .10, SILL - .10, -(PIV[1] - .55)], 'open': 1.15, 'pedal': [hy + .64, FL + .14], 'up': hz - .435, 'fwd': .245 + hy, 'line': SILL, 'roof': H - .1, 'rw': [1, 1], 'wheel': 12, 'open_': 0, 'rows': 1, 'floor': FL, 'lift': FL, 'far': 0, **meta}; E.pop('far'); E.pop('lo', 0); E.pop('fat', 0)
    for n in MESH: MESH[n] = pure(MESH[n]) if len(MESH[n][4]) > 4 else MESH[n]
    tot = write(os.path.join(OUT, NAME + '.gltf.json'), MESH, at, E); say('total', tot, os.path.getsize(os.path.join(OUT, NAME + '.gltf.json')))
looks(PNT, col(.030, .030, .032, .60), col(.075, .072, .070, .70), col(.35, .35, .34, .7), trim=col(.10, .10, .105, .30, 1), roof=None, skirt=None, lining=LINE, mirror=BLK)
exec(open(os.path.join(HERE, 'heavy_all.py')).read()); D = globals()[NAME](); build = D['build']; meta = D.get('meta', {})
if 'look' in sys.argv:
    build(); say('built', {n: sum(len(d[4]) for d in L) for n, L in NODE.items()})
    for k, y in [('F', AY), *[('R', b) for b in (BY, *[-a for a in []])]]:
        for s in (1, -1): bm_put('w' + k, cyl((s * (WX[k] - .15), y, RW), (s * (WX[k] + .15), y, RW), RW, 40, .03), col(.02, .02, .02, .8)); bm_put('w' + k, cyl((s * (WX[k] - .1), y, RW), (s * (WX[k] + .154), y, RW), RW * .62, 40, .01), col(.4, .4, .4, .3, 1))
    for d in NODE.get('steer', []): q = Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X'); M = np.array(q); d[0] = d[0] @ M[:3, :3].T + M[:3, 3]; d[1] = d[1] @ M[:3, :3].T
    NODE.setdefault('body', []).extend(NODE.pop('_ink', []))
    for n, L in NODE.items():
        for d in L: w = (d[3][:, :3].min(1) > .99) & (d[2][:, 1] > .5); d[3][w, :3] = np.sqrt(np.array(D.get('show', (.35, .03, .02))))
    a = sys.argv[sys.argv.index('look') + 1:]; V_ = {'f34': ((7.2, 11.5, 3.0), (0, .6, 1.45), 48), 'fl34': ((-7.2, 11.5, 3.0), (0, .6, 1.45), 48), 'r34': ((7.4, -11.5, 3.4), (0, -.6, 1.45), 48), 'side': ((17, 0, 1.8), (0, 0, 1.6), 62), 'left': ((-17, 0, 1.8), (0, 0, 1.6), 62), 'front': ((0, 15, 1.9), (0, 0, 1.6), 90), 'eye': (tuple(EYE), (HIP[0] + .12, F_L + 2, EYE[2] - 1.0), 17), 'in': ((0, F_L - .6, 2.5), (0, -F_L, 1.2), 18), 'cab': ((-3.2, HIP[1] + 2.0, 2.2), (-.6, HIP[1], 1.6), 40)}; preview({q: V_[q] for q in a[1].split(',')}, a[0], 640, 400, int(a[2]) if len(a) > 2 else 8); sys.exit()
finish_(meta)
