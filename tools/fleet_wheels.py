"""The wheels all cars of the fleet share, and what stands on their roofs. usage: python fleet_wheels.py [look <dir>]   makes assets/fleet/wheels.gltf.json (w0.. near, w0_.. far, hub) and tops.gltf.json
A wheel has radius .34 and half width .12; the game sizes it for each car. Outside is +x."""
import os, sys
sys.argv.insert(1, 'wheels'); HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'car.py')).read(); exec(SRC[:SRC.index("exec(open(os.path.join(HERE, 'car_' + NAME")]); exec(open(os.path.join(HERE, 'car_kit.py')).read()); exec(SRC[SRC.index('def thin('):SRC.index("MESH = dict(HI)")])
OUT = os.path.join(HERE, '..', 'assets', 'fleet'); os.makedirs(OUT, exist_ok=True); RW = .34; W_ = .12; OX = W_ * .96; sg = lambda n, lo=None: max(6, round(n * .62)) if FINE else (lo or max(5, n // 4)); C_ = (CAST, 0)
SIL = col(.56, .56, .57, .20, 1); GUN = col(.10, .10, .105, .28, 1); BLW = col(.020, .020, .021, .30, 1); WHT_ = col(.72, .72, .70, .30); CHR = col(.72, .72, .73, .10, 1); GOLD = col(.42, .26, .08, .28, 1); STL = col(.24, .24, .245, .45, 1); BRZ = col(.24, .13, .05, .30, 1)
def tyre_(n, rr, knob=False):
    s = [(rr - .012, .80), (rr + .004, .93), (rr + (RW - rr) * .25, 1.0), (rr + (RW - rr) * .60, 1.02), (RW - .022, .965), (RW - .006, .86), (RW, .55), (RW, 0)]; pr = [(a, b * W_) for a, b in s]; pr = pr + [(a, -b) for a, b in pr[::-1][1:]]; pr = pr if FINE else [pr[i] for i in (1, 3, 5, 9, 13)]; m = sg(64, 14)
    if knob and FINE: pr = [(a - (.012 if a > RW - .01 else 0), b) for a, b in pr]
    loft(n, spin_(pr, m), RUB, (RUBB, .9), cyc=True, ang=50)
    if not FINE: return
    if knob:
        for i in range(26):
            for s_, x, sk in ((1, .72, 0), (-1, .72, .5), (1, .24, .5), (-1, .24, 0)): a = TAU * (i + sk) / 26; M = Matrix.Translation((s_ * x * W_, (RW - .008) * math.sin(a), (RW - .008) * math.cos(a))) @ Matrix.Rotation(-a, 4, 'X'); bm_put(n, box((0, 0, 0), (W_ * .40, .036, .020), 0, 1, None), RUB, (RUBB, .9), mx=M)
    else:
        for x in (-.45, 0, .45): loft(n, spin_([(RW + .0006, x * W_ - .004), (RW + .0006, x * W_ + .004)], m), DARK, (RUBB, .1), cyc=True)
def rim_(n, rr, lip, k, dish=.70, barrel=None, lk=None):
    m = sg(56, 12); BK = col(.08, .08, .082, .40, 1) if barrel is None else barrel; loft(n, spin_([(rr - .012, -W_ * .9), (rr - .030, OX * .62), (lip, OX * dish)], m), BK, C_, cyc=True, ang=30) if FINE else None
    loft(n, spin_([(rr - .010, OX - .012), (rr + .004, OX - .002), (rr - .004, OX + .003), (lip, OX * .93), (lip - .006, OX * .60)] if FINE else [(rr + .002, OX), (lip, OX * .9)], m), k if lk is None else lk, C_, cyc=True, face=(9, 0, 0), ang=30)
def hub_(n, k, r=.058, x=.56, cap=BLK, nuts=5):
    bm_put(n, lathe([(r, OX * (x - .26)), (r, OX * (x - .08)), (r * .85, OX * (x - .02)), (r * .55, OX * x), (0, OX * x + .004)], sg(28, 6), 'x'), k, C_)
    if FINE: bm_put(n, lathe([(r * .48, OX * x + .002), (r * .45, OX * x + .010), (0, OX * x + .011)], 14, 'x'), cap, (LACQ, 0)); [bolt(n, (OX * (x - .01), r * .76 * math.sin(TAU * i / nuts), r * .76 * math.cos(TAU * i / nuts)), (1, 0, 0), .007, STEEL) for i in range(nuts)]
def back_(n, x=.5): None if FINE else loft(n, [[(OX * x, r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, TAU, 13)] for r in (.001, .25)], col(.02, .02, .021, .5), face=(9, 0, 0))
def w0(n):      # ten slim arms
    tyre_(n, .235); rim_(n, .235, .215, SIL); hub_(n, SIL); back_(n); [spoke(n, TAU * i / 10, (.045, .12, .218), (0, 0, 0), (OX * .52, OX * .66, OX * .90), (.015, .0115, .0155), SIL, thick=.030) for i in range(10)]
def w1(n):      # eight flat arms, white: for the rough stuff
    tyre_(n, .225); rim_(n, .225, .200, WHT_); hub_(n, WHT_, cap=col(.4, .03, .02, .4)); back_(n); [spoke(n, TAU * i / 8, (.045, .12, .205), (0, 0, 0), (OX * .60, OX * .70, OX * .88), (.021, .019, .026), WHT_, thick=.036, bev=.009) for i in range(8)]
def w2(n):      # fine chromed arms in pairs
    tyre_(n, .252); rim_(n, .252, .234, CHR); hub_(n, CHR); back_(n); [spoke(n, TAU * i / 10, (.045, .12, .236), (0, .010 * s, .026 * s), (OX * .52, OX * .66, OX * .92), (.010, .0075, .010), CHR, thick=.026) for i in range(10) for s in ((-1, 1) if FINE else (1,))]
def w3(n):      # five forked arms, dark with bright faces
    tyre_(n, .258); rim_(n, .258, .240, BLW, barrel=col(.02, .02, .021, .4, 1), lk=SIL); hub_(n, BLW, .054, .54); back_(n); [spoke(n, TAU * i / 5, (.040, .12, .185, .242), (.004 * s, .014 * s, .034 * s, .062 * s), (OX * .52, OX * .62, OX * .74, OX * .92), (.0185, .0135, .0115, .0140), BLW, face=SIL, thick=.034) for i in range(5) for s in (-1, 1)]
def w4(n):      # pressed steel with holes
    tyre_(n, .215); rim_(n, .215, .185, STL); m = sg(48, 12); loft(n, spin_([(.188, OX * .62), (.150, OX * .70), (.115, OX * .66), (.085, OX * .50), (.05, OX * .52), (.0, OX * .52)], m), STL, C_, cyc=True, face=(9, 0, 0), ang=40); hub_(n, STL, .05, .66)
    if FINE: [bm_put(n, lathe([(.017, 0), (0, .001)], 10, 'x', at=(OX * .705, .150 * math.sin(TAU * i / 12), .150 * math.cos(TAU * i / 12))), DARK) for i in range(12)]
def w5(n):      # five broad arms far inside a deep bright ring
    tyre_(n, .232); rim_(n, .232, .196, CHR, .40, CHR); hub_(n, GUN, .060, .44); back_(n, .24); [spoke(n, TAU * i / 5, (.045, .12, .200), (0, 0, 0), (OX * .40, OX * .46, OX * .48), (.030, .024, .034), GUN, thick=.036, bev=.008) for i in range(5)]
def w6(n):      # for mud: knobs, a ring of bolts, eight holes
    tyre_(n, .200, True); rim_(n, .200, .172, BLW); back_(n); hub_(n, BLW, .055, .66, STEEL); [spoke(n, TAU * i / 8, (.045, .10, .176), (0, 0, 0), (OX * .60, OX * .66, OX * .80), (.022, .017, .024), BLW, thick=.036, bev=.008) for i in range(8)]
    if FINE: [bolt(n, (OX * .97, .188 * math.sin(TAU * i / 16), .188 * math.cos(TAU * i / 16)), (1, 0, 0), .007, STEEL) for i in range(16)]
def w7(n):      # six wide arms in two tones
    tyre_(n, .240); rim_(n, .240, .222, GUN, lk=SIL); hub_(n, GUN); back_(n); [spoke(n, TAU * i / 6, (.045, .12, .224), (0, 0, 0), (OX * .54, OX * .68, OX * .92), (.024, .022, .042), GUN, face=SIL, thick=.034) for i in range(6)]
def w8(n):      # nearly closed, for the wind
    tyre_(n, .250); rim_(n, .250, .236, GUN); m = 12
    for i in range(m if FINE else 0):
        G = [[(OX * (.96 - .10 * ((.232 - r) / .232)) + (.0 if j < 3 else -.012), r * math.sin(TAU * (i + t + .55 * (.232 - r)) / m), r * math.cos(TAU * (i + t + .55 * (.232 - r)) / m)) for j, t in enumerate((.02, .3, .6, .86))] for r in np.linspace(.232, .055, 5)]; loft(n, G, SIL if i % 3 else GUN, C_, face=(9, 0, 0), ang=40)
    if not FINE: loft(n, [[(OX * .92, r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, TAU, 13)] for r in (.001, .238)], SIL, C_, face=(9, 0, 0))
    loft(n, spin_([(.236, OX * .7), (.05, OX * .74)], sg(40, 8)), DARK, cyc=True, face=(9, 0, 0)) if FINE else None; hub_(n, GUN, .058, .92)
def w9(n):      # old style: a chromed cap on painted steel, white wall
    tyre_(n, .205); loft(n, spin_([(.262, W_ * 1.012), (.222, W_ * .97)], sg(56, 12)), col(.62, .60, .56, .7), (RUBB, .5), cyc=True, face=(9, 0, 0)) if FINE else None; rim_(n, .205, .180, CHR); m = sg(48, 12)
    loft(n, spin_([(.184, OX * .70), (.165, OX * .62), (.130, OX * .66), (.118, OX * .90), (.100, OX * 1.0), (.060, OX * 1.02), (.050, OX * 1.10), (.020, OX * 1.16), (0, OX * 1.17)], m), CHR, C_, cyc=True, face=(9, 0, 0), ang=30)
    if FINE: [bm_put(n, box((0, 0, 0), (.010, .012, .035), .003, 1), DARK, mx=Matrix.Translation((OX * .65, .150 * math.sin(TAU * i / 14), .150 * math.cos(TAU * i / 14))) @ Matrix.Rotation(-TAU * i / 14, 4, 'X')) for i in range(14)]
def w10(n):      # thin wires
    tyre_(n, .240); rim_(n, .240, .222, CHR); back_(n); hub_(n, CHR, .034, .92, CHR, 3); N_ = 28 if FINE else 9
    for i in range(N_):
        for x0, x1, d in ((.86, .60, .16), (.30, .84, -.16)) if FINE else ((.8, .7, 0),): a, b = TAU * i / N_, TAU * i / N_ + d; bm_put(n, cyl((OX * x0, .034 * math.sin(a), .034 * math.cos(a)), (OX * x1, .228 * math.sin(b), .228 * math.cos(b)), .0030 if FINE else .008, 4), CHR, C_)
def w11(n):      # gold web
    tyre_(n, .250); rim_(n, .250, .232, GOLD, lk=CHR); hub_(n, GOLD, .050, .60); back_(n); [spoke(n, TAU * (i + .25 * s) / 8, (.050, .15, .234), (.0, -.020 * s, .030 * s), (OX * .56, OX * .72, OX * .92), (.0105, .0085, .0105), GOLD, thick=.026) for i in range(8) for s in ((-1, 1) if FINE else (1,))]
def heavy_(n, a, b, dish, out, k=SIL):      # for buses and lorries: a tyre from a to b (in half widths), pressed steel with hand holes; dish: where the plate lies, out: how far the hub stands out
    m = sg(64, 14); rr = .206; c, h = (a + b) / 2 * W_, (b - a) / 2 * W_; s = [(rr - .010, .84), (rr + .004, .95), (rr + .040, 1.0), (rr + .080, 1.0), (RW - .020, .95), (RW - .005, .84), (RW, .5), (RW, 0)]; pr = [(r, c + t * h) for r, t in s]; pr = pr + [(r, 2 * c - x) for r, x in pr[::-1][1:]]; pr = pr if FINE else [pr[i] for i in (1, 3, 5, 9, 13)]; loft(n, spin_(pr, m), RUB, (RUBB, .9), cyc=True, ang=50)
    if FINE: [loft(n, spin_([(RW + .0006, c + x * h - .004), (RW + .0006, c + x * h + .004)], m), DARK, (RUBB, .1), cyc=True) for x in (-.55, -.18, .18, .55)]
    if out is None: loft(n, spin_([(rr, c + h * .8), (.05, c + h * .6)], m), DARK, cyc=True, face=(9, 0, 0)); return
    X = lambda t: c + h * t; loft(n, spin_([(rr - .008, X(.84)), (rr + .003, X(.97)), (rr - .006, X(1.0)), (rr - .020, X(.90)), (rr - .026, X(dish + .10)), (rr - .044, X(dish))], m), k, C_, cyc=True, face=(9, 0, 0) if 0 else None, ang=35); loft(n, spin_([(rr - .044, X(dish)), (.130, X(dish + (.10 if out > dish else 0))), (.112, X(dish + (.16 if out > dish else 0)))], m), k, C_, cyc=True, face=(9, 0, 0), ang=40)
    loft(n, spin_([(.112, X(dish + (.16 if out > dish else 0))), (.072, X(dish + .14)), (.068, X(out - .10)), (.052, X(out)), (.02, X(out + .02)), (0, X(out + .02))], sg(40, 10)), k if FINE else SIL, C_, cyc=True, face=(9, 0, 0), ang=35)
    if FINE: [bolt(n, (X(dish + .17), .092 * math.sin(TAU * i / 10), .092 * math.cos(TAU * i / 10)), (1, 0, 0), .0075, STEEL) for i in range(10)]; [bm_put(n, lathe([(.0165, 0), (0, .001)], 12, 'x', at=(X(dish + (.055 if out > dish else 0)) + .0035, .147 * math.sin(TAU * (i + .5) / 10), .147 * math.cos(TAU * (i + .5) / 10))), DARK) for i in range(10)]; [bm_put(n, lathe([(.006, 0), (.006, .006), (0, .007)], 8, 'x', at=(X(out), .034 * math.sin(TAU * i / 8), .034 * math.cos(TAU * i / 8))), STEEL) for i in range(8)]
def w12(n): heavy_(n, -1, 1, .52, .92)      # lorry, front
def w13(n): heavy_(n, .06, 1, -.55, .10); heavy_(n, -1, -.06, 0, None)      # lorry, behind: two tyres side by side
WHEELS = [w0, w1, w2, w3, w4, w5, w6, w7, w8, w9, w10, w11, w12, w13]; M_ = {}
for i, w in enumerate(WHEELS):
    FINE = True; w('w%d' % i); FINE = False; w('w%d_' % i); FINE = True
disc('hub', .120, .200, .0); caliper('hub', .200, 0, -1.35, col(.42, .02, .015, .3), 1, .046)
MESH = {n: merge(L) for n, L in NODE.items()}; NODE.clear()
for n in list(MESH): goal = 420 if n.endswith('_') else 1300 if n == 'hub' else 3300; MESH[n] = thin(MESH[n], goal) if len(MESH[n][4]) > goal else MESH[n]
def shade_(m, far):      # light that finds its way in
    P, N = m[0], m[1]; _, i, w = np.unique(np.round(np.concatenate([P * 500, N * 2.5], 1)).astype(int), axis=0, return_index=True, return_inverse=True); k = ao(tree([m]), P[i], N[i], far, .004)[w.reshape(-1)]; k = .22 + .78 * np.clip(k, 0, 1); k = np.where(m[3][:, 3] > .99, 1, k); m[3][:, :3] = m[3][:, :3] * np.sqrt(k)[:, None]
[shade_(m, .12) for m in MESH.values()]
say('wheels', write(os.path.join(OUT, 'wheels.gltf.json'), MESH, {}, {}) if 0 else 0)
def sirens(w, d, h, blue=(1, -1)):      # a bar of lamps: red to the right, blue to the left
    n = 'bar'; bm_put(n, box((0, 0, .035), (w * 2, d, .03), .008, 1), BLK); [bm_put(n, box((s * x, 0, .05 + h / 2), (w * .29, d * .9, h), .018, 2), lampk(.50, .015, .01) if s > 0 else lampk(.01, .05, .55), (LAMP, .95)) for s in (1, -1) for x in (w * .36, w * .70)]; bm_put(n, box((0, 0, .05 + h * .45), (w * .32, d * .85, h * .9), .015, 2), WHITE, (LAMP, .05)); [bm_put(n, box((s * w * .8, 0, .010), (.05, d * .7, .05), .005, 1), BLK) for s in (1, -1)]
TOPS = {}; sirens(.56, .26, .085); TOPS['police'] = merge(NODE.pop('bar')); sirens(.70, .30, .11); TOPS['ambulance'] = merge(NODE.pop('bar'))
bm_put('bar', box((0, 0, .075), (.56, .16, .13), .035, 3), col(.70, .42, .02, .35), (LACQ, .6)); bm_put('bar', box((0, 0, .010), (.62, .20, .03), .008, 1), BLK); [word('bar', 'TAXI', .10, axes(V3((0, f * .082, .040)), (-f, 0, 0), (0, f, 0)), BLK, wide=1.15, deep=.004) for f in (1, -1)]; TOPS['taxi'] = merge(NODE.pop('bar'))
if 'look' in sys.argv:
    for i in range(len(WHEELS)):
        for j, n in enumerate(('w%d' % i, 'w%d_' % i)): m = MESH[n]; T = np.array(Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix())[:3, :3]; P = m[0] @ T.T + np.array([(i % 6 - 2.5) * .75, -.0, (1 - i // 6) * 1.45 + .0 + (1 - j) * .72 + .36]); NODE.setdefault('x', []).append([P, m[1] @ T.T, m[2], m[3], m[4]])
    for i, (n, m) in enumerate(TOPS.items()): NODE['x'].append([m[0] + np.array([(i - 1) * 1.6, 0, 3.0]), *m[1:]])
    preview({'wheels': ((1.2, -7.6, 1.9), (0, 0, 1.6), 38)}, sys.argv[-1], 1500, 1100, 8); sys.exit()
write(os.path.join(OUT, 'wheels.gltf.json'), MESH, {}, None); write(os.path.join(OUT, 'tops.gltf.json'), TOPS, {}, None); [say(f, os.path.getsize(os.path.join(OUT, f))) for f in ('wheels.gltf.json', 'tops.gltf.json')]
