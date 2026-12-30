"""What the pictures of the Rocketbox people become: no signs, badges, prints or names; cloth in light grey with a mask of what is dyed in the game; darker skin; grey hair and older skin."""
from rocket import *
# fill: something printed is painted over from round it. copy: the same cloth from (dx, dy) further
FIX = {
    'Male_Adult_04': [('fill', .46, .47, .57, .58)], 'Male_Adult_06': [('fill', .57, .80, .63, .845), ('fill', .47, .44, .53, .47)], 'Male_Adult_09': [('fill', .43, .50, .61, .68), ('fill', .52, .78, .63, .87), ('fill', .07, .72, .14, .85)], 'Male_Adult_17': [('fill', .50, .47, .60, .53)],
    'Female_Adult_08': [('fill', .41, .46, .60, .64)], 'Female_Adult_12': [('fill', .53, .55, .65, .66)], 'Female_Adult_03': [('fill', .25, .35, .33, .46)], 'Female_Party_02': [('fill', .27, .36, .33, .43)],
    'Construction_Female_01': [('fill', .84, .11, .90, .16)], 'Construction_Male_02': [('fill', .83, .11, .89, .17), ('fill', .62, .55, .68, .61)], 'Construction_Male_03': [('fill', .83, .11, .89, .17), ('fill', .40, .60, .46, .65)], 'Construction_Male_04': [('fill', .83, .11, .89, .17), ('fill', .45, .69, .56, .72)], 'Construction_Male_05': [('fill', .83, .10, .89, .17), ('fill', .60, .54, .67, .61)], 'Construction_Male_06': [('fill', .83, .10, .89, .17), ('fill', .43, .59, .49, .65)], 'Construction_Male_07': [('fill', .83, .10, .89, .17)], 'Construction_Male_08': [('fill', .83, .10, .89, .17)],
    'Police_Male_01': [('fill', .09, .48, .20, .57), ('fill', .80, .47, .91, .58), ('fill', .37, .34, .63, .405)], 'Security_Male_01': [('fill', .10, .47, .21, .58), ('fill', .81, .47, .92, .58)],
    'Sports_Male_02': [('copy', .35, .575, .66, .70, 0, .13), ('copy', .35, .50, .66, .578, 0, .20)], 'Sports_Male_03': [('copy', .35, .575, .66, .70, 0, .13), ('copy', .35, .50, .66, .578, 0, .20)],
}
HATFIX = {'f170_hat': [(.52, .75, .69, .84)], 'f168_hat': [(.0, .0, .16, .36)], 'f169_hat': [(.0, .0, .16, .36)], 'm167_head': [(.12, .58, .26, .78)], 'm169_head': [(.12, .58, .26, .78)]}
def fix(c, ops):
    S = c.shape[0]; r = np.random.default_rng(3)
    for op, x0, y0, x1, y1, *d in ops:
        x0, y0, x1, y1 = (int(v * S) for v in (x0, y0, x1, y1)); b = c[y0:y1, x0:x1].copy()
        if op == 'copy': dx, dy = (int(v * S) for v in d); h, w = b.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; f = ss(0, S * .006, np.minimum(np.minimum(yy, h - 1 - yy), 9e9))[..., None]; c[y0:y1, x0:x1] = (c[y0 + dy:y1 + dy, x0 + dx:x1 + dx] * f + b * (1 - f)).astype('u1'); continue
        L = cv2.cvtColor(b, cv2.COLOR_RGB2LAB).astype('f4'); rim = np.concatenate([L[:6].reshape(-1, 3), L[-6:].reshape(-1, 3), L[:, :6].reshape(-1, 3), L[:, -6:].reshape(-1, 3)]); med = np.median(rim, 0); sd = np.percentile(np.linalg.norm(rim - med, axis=1), 85); m = (np.linalg.norm(cv2.GaussianBlur(L, (0, 0), 1.2) - med, axis=2) > max(6, sd * 1.05)).astype('u1'); m[:4] = m[-4:] = 0; m[:, :4] = m[:, -4:] = 0; m = cv2.dilate(m, np.ones((S // 170, S // 170), 'u1')); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((S // 60, S // 60), 'u1')); o = cv2.inpaint(b, m, S // 200, cv2.INPAINT_TELEA).astype('f4')
        g = b.astype('f4') - cv2.GaussianBlur(b, (0, 0), S / 250); src = g[m == 0]; nz = src[r.integers(0, len(src), m.shape)] if len(src) else 0; f = cv2.GaussianBlur(m.astype('f4'), (0, 0), 2)[..., None]; c[y0:y1, x0:x1] = np.clip(cv2.GaussianBlur(o, (0, 0), 2.5) * f + b * (1 - f) + nz * f * .7, 0, 255).astype('u1')
    return c
def body(name, mat):
    c = texture(name, mat)[..., :3].copy(); return fix(c, FIX.get(name, []))
def gear(name, mat):
    a = texture(name, mat)
    if a is None: return None
    a = a.copy()
    for x0, y0, x1, y1 in HATFIX.get(mat, []):          # crowns and anchors become a plain dark band
        S, X = a.shape[:2]; b = a[int(y0 * S):int(y1 * S), int(x0 * X):int(x1 * X), :3]; g = b.mean(-1); dk = g < 70; b[:] = np.where((cv2.dilate((~dk).astype('u1'), np.ones((5, 5), 'u1')) > 0)[..., None], np.median(b[dk], 0) if dk.any() else 18, b)
    return a
# ---- what is cloth that can be dyed. area: 1 upper, 2 lower garment, 0 neither, for a picture of the size n
def areas(a, n=1024):
    U = a['U'][a['M'] == BODY]; T = a['T'][a['M'] == BODY]; W = a['W']; g = lambda *b: W[:, [N[x + s] for x in b for s in (('L', 'R') if x + 'L' in N else ('',))]].sum(1); hand = g('hand', 'fa', 'fb', 'fc', 'ta', 'tb'); foot = g('foot', 'toe'); c = U.mean(1); k = np.ones(len(T), int)
    if a['k'] == 'm': low = (np.abs(c[:, 0] - .5) > .19) & (c[:, 1] < (.56 if a['name'].startswith('Sports_Male_0') and a['name'][-1] in '23' else .425))
    else: low = (np.abs(c[:, 0] - .5) > .165) & (c[:, 1] > LOWY.get(a['name'], .53))
    k[low] = 2; leg = g('shin', 'foot'); k[leg[T].min(1) > .5] = 2; k[hand[T].min(1) > .5] = 0; k[foot[T].min(1) > .55] = 0; o = np.zeros((n, n), 'u1')
    for v in (1, 2, 0):
        if v: o[raster(U[k == v], n)] = v
    z = raster(U[k == 0], n) if (k == 0).any() else np.zeros((n, n), bool); o[z & (o == 0)] = 0; return o, k
KEEPSKIN = {'Female_Adult_05'}          # cloth as pink as skin: only the hands are skin
LOWY = {'Female_Adult_06': .60, 'Female_Adult_05': .53, 'Female_Adult_10': 2, 'Female_Adult_11': 2, 'Female_Adult_12': .49, 'Business_Female_03': .485, 'Pilot_Female_01': .52, 'Pilot_Female_02': .52, 'Medical_Female_02': .60}
def skinmask(c):
    h = cv2.cvtColor(cv2.GaussianBlur(c, (0, 0), 2), cv2.COLOR_RGB2HSV).astype('f4'); return ((h[..., 0] < 17) | (h[..., 0] > 176)) & (h[..., 1] > 40) & (h[..., 1] < 190) & (h[..., 2] > 85)
def skinof(a, c, n=1024):          # bare arms, legs, hands and necks: by where they are and by their colour, the hands' colour being the measure
    U = a['U'][a['M'] == BODY]; T = a['T'][a['M'] == BODY]; W = a['W']; hand = W[:, [N[b + s] for s in 'LR' for b in ('hand', 'fa', 'fb', 'fc', 'ta', 'tb')]].sum(1)[T].min(1) > .6; q = cv2.resize(c, (n, n), interpolation=cv2.INTER_AREA); H = raster(U[hand], n); L = cv2.cvtColor(q, cv2.COLOR_RGB2LAB).astype('f4'); m = H & skinmask(q)
    if a['name'] in GLOVES or m.sum() < 800: return np.zeros((n, n), 'f4'), None
    limb = W[:, [N[b + s] for s in 'LR' for b in ('uarm', 'farm', 'ftw', 'thigh', 'shin', 'foot', 'toe')]].sum(1)[T].min(1) > .35; H2 = H | (raster(U[limb], n) if a['k'] == 'm' else np.full((n, n), a['name'] not in KEEPSKIN))
    med = np.median(L[m], 0); d = L - med; e = np.hypot(d[..., 1], d[..., 2]); ok = (e < 13) & (np.abs(d[..., 0]) < 62) & (L[..., 0] > 60); return ok & skinmask(q) & H2 | H, med
GLOVES = {'Construction_Female_01', 'Construction_Male_08', 'Gardener_Male_01'}
def dye(a, c, cfg, n=1024):
    """cloth in light grey. gives the picture (n x n), the mask of dyed cloth and the first colours of both garments"""
    ar, _ = areas(a, n); q = cv2.resize(c, (n, n), interpolation=cv2.INTER_AREA); L = cv2.cvtColor(q, cv2.COLOR_RGB2LAB).astype('f4'); sk, med = skinof(a, c, n); on = raster(a['U'][a['M'] == BODY], n); mask = np.zeros((n, n), 'f4'); o = q.astype('f4') / 255; cols = [None, None]; sk2 = cv2.morphologyEx(cv2.morphologyEx(sk.astype('u1'), cv2.MORPH_OPEN, np.ones((7, 7), 'u1')), cv2.MORPH_CLOSE, np.ones((15, 15), 'u1')) > 0
    for v in (1, 2):
        w = cfg[v - 1]
        if not w: continue
        R = (ar == v) & on & ~sk2
        if R.sum() < 500: continue
        if w in ('all', 'flat'): m = R
        else:          # everything near the main colour of the garment (or near the one that is named)
            X = L[R]; X = X[np.random.default_rng(1).integers(0, len(X), 6000)]
            if isinstance(w, tuple): C = cv2.cvtColor(np.uint8([[w[:3]]]), cv2.COLOR_RGB2LAB).astype('f4')[0, 0]; tol = w[3]
            else:
                Z = X * [.55, 1, 1]; best = max(range(0, 6000, 25), key=lambda i: (np.linalg.norm(Z - Z[i], axis=1) < 11).sum()); C = np.median(X[np.linalg.norm(Z - Z[best], axis=1) < 11], 0); tol = 1
            d = L - C; ch = np.hypot(C[1] - 128, C[2] - 128); e = np.hypot(d[..., 1], d[..., 2]); f = e / (10 + .30 * ch) + np.maximum(0, np.abs(d[..., 0]) - 38) / 24; m = R & (cv2.GaussianBlur(f.astype('f4'), (0, 0), 1.2) < tol)
        if w == 'flat': nm = cv2.resize(texture(a['name'], next(x for x in a['mats'] if kind_of(x) == BODY), 'normal')[..., :3], (n, n), interpolation=cv2.INTER_AREA).astype('f4') / 127.5 - 1; flat = .62 * np.clip(1 + nm[..., 1] * .55 + nm[..., 0] * .25, .55, 1.3)
        m = cv2.morphologyEx(cv2.morphologyEx(m.astype('u1'), cv2.MORPH_CLOSE, np.ones((9, 9), 'u1')), cv2.MORPH_OPEN, np.ones((9, 9), 'u1')) > 0; m &= R
        if m.sum() < 400: continue
        y = o @ [.299, .587, .114]; mu = np.median(y[m]); col = np.median(o[m], 0); g = (np.clip(y, .02, 1) / mu) ** np.clip(.45 + mu * 1.1, .5, 1.); g = .62 * np.where(g > 1, 1 + (g - 1) * .75, g); g = flat if w == 'flat' else g; rest = on & ~cv2.dilate(m.astype('u1'), np.ones((9, 9), 'u1')).astype(bool); m = m | (R & ~cv2.dilate(rest.astype('u1'), np.ones((9, 9), 'u1')).astype(bool) & (cv2.dilate(m.astype('u1'), np.ones((13, 13), 'u1')) > 0)); bl = lambda x: cv2.GaussianBlur(x.astype('f4'), (0, 0), .6); mix = np.clip(bl(m * 1.) / np.maximum(bl(on * 1.), .1), 0, 1) * R; mask = np.maximum(mask, mix); o = o * (1 - mix[..., None]) + g[..., None] * mix[..., None]; cols[v - 1] = [round(float(x), 3) for x in col]
    out = (np.clip(o, 0, 1) * 255).astype('u1'); far = distance_transform_edt(~on, return_distances=False, return_indices=True); return out[far[0], far[1]], np.clip(mask, 0, 1)[far[0], far[1]], cols, sk2[far[0], far[1]], med
def tan(c, m, f):          # skin of another shade: c rgb 0..255, m where, f factors in linear light
    x = srgb(np.clip(lin(c.astype('f4') / 255) * np.array(f), 0, 1)) * 255; m = cv2.GaussianBlur(m.astype('f4'), (0, 0), 2)[..., None]; return np.clip(c * (1 - m) + x * m, 0, 255).astype('u1')
# ---- heads
def marks(a):          # where eyes, nose and mouth are on the picture of the head
    m = a['M'] == HEAD; T, U = a['T'][m], a['U'][m]; W = a['raw']; ey = (W['LEye'] + W['REye'])[T].min(1) > .9; V = T[~ey].ravel(); u = U[~ey].reshape(-1, 2); P = a['P'][V]; o = {}; face = (u[:, 1] < .62) | (u[:, 0] > .30)
    for n in ('LEyeBlinkTop', 'REyeBlinkTop', 'LEyeBlinkBottom', 'REyeBlinkBottom', 'LMouthCorner', 'RMouthCorner', 'MUpperLip', 'MBottomLip', 'MNose', 'LInnerEyebrow', 'RInnerEyebrow', 'LOuterEyebrow', 'ROuterEyebrow'):
        if n in W: w = W[n][V] * face; o[n] = (u * w[:, None]).sum(0) / max(w.sum(), 1e-6)
    o['eyeL'] = (o['LEyeBlinkTop'] + o['LEyeBlinkBottom']) / 2; o['eyeR'] = (o['REyeBlinkTop'] + o['REyeBlinkBottom']) / 2; o['mouth'] = (o['LMouthCorner'] + o['RMouthCorner']) / 2; return o
def eyes_uv(a):
    m = a['M'] == HEAD; T, U = a['T'][m], a['U'][m]; W = a['raw']; ey = (W['LEye'] + W['REye'])[T].min(1) > .9; u = U[ey].reshape(-1, 2); return u.min(0), u.max(0)
def facemap(a, k, n):          # soft masks: hair (everything that is as dark or as coloured as the hair), and the face
    pass
def hairness(c, mk, dark=None):
    S = c.shape[0]; b = cv2.GaussianBlur(c, (0, 0), S / 1400); L = cv2.cvtColor(b, cv2.COLOR_RGB2LAB).astype('f4'); e = (mk['eyeL'] + mk['eyeR']) / 2; pt = [(e * .45 + mk['mouth'] * .55) + [x, 0] for x in (-.075, .075)] + [e + [0, -.10]]; skin = np.median(np.concatenate([L[int(y * S) - S // 50:int(y * S) + S // 50, int(x * S) - S // 50:int(x * S) + S // 50].reshape(-1, 3) for x, y in pt]), 0); hr = np.median(np.concatenate([L[int(y * S) - S // 40:int(y * S) + S // 40, int(x * S) - S // 40:int(x * S) + S // 40].reshape(-1, 3) for x, y in ((.12, .16), (.88, .16), (.10, .24), (.90, .24))]), 0)
    ax = hr - skin; t = ((L - skin) @ ax) / max(ax @ ax, 1); h = ss(.22, .62, t); yy, xx = np.mgrid[0:S, 0:S] / S; keep = np.ones((S, S), 'f4')          # eyelids, nostrils and lips are dark too, but no hair
    for n, rx, ry in (('eyeL', .050, .021), ('eyeR', .050, .021), ('MNose', .045, .034), ('mouth', .062, .030)): q = mk[n]; keep *= 1 - np.exp(-np.maximum(0, (((xx - q[0]) / rx) ** 2 + ((yy - q[1]) / ry) ** 2)) ** 2 * .9)
    return (h * np.clip(keep * 1.15 - .1, 0, 1)).astype('f4'), skin, hr
def warp(img, A, B):          # moves the picture of one face so that its eyes, nose and mouth come where those of another are
    from scipy.interpolate import RBFInterpolator
    n = ['eyeL', 'eyeR', 'LMouthCorner', 'RMouthCorner', 'MNose', 'LInnerEyebrow', 'RInnerEyebrow', 'LOuterEyebrow', 'ROuterEyebrow']; p = np.array([A[x] for x in n] + [[0, 0], [1, 0], [0, .7], [1, .7], [.5, .06], [.5, .55], [0, 1], [1, 1]]); q = np.array([B[x] for x in n] + [[0, 0], [1, 0], [0, .7], [1, .7], [.5, .06], [.5, .55], [0, 1], [1, 1]]); g = np.linspace(0, 1, 65); X, Y = np.meshgrid(g, g); f = RBFInterpolator(q, p, kernel='thin_plate_spline', smoothing=1e-6)(np.stack([X.ravel(), Y.ravel()], 1)).reshape(65, 65, 2).astype('f4'); S = img.shape[0]; m = cv2.resize(f, (S, S), interpolation=cv2.INTER_CUBIC) * S; return cv2.remap(img, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def iris(c, a, col=(.36, .22, .13)):          # brown eyes
    lo, hi = eyes_uv(a); S = c.shape[0]; x0, y0, x1, y1 = int(lo[0] * S), int(lo[1] * S), int(hi[0] * S), int(hi[1] * S); b = c[y0:y1, x0:x1].astype('f4') / 255; h, w = b.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; g = b.mean(-1); m0 = np.hypot(xx - w / 2, yy - h / 2) < .30 * min(h, w); q = (g < .10) & m0; cx, cy = (xx[q].mean(), yy[q].mean()) if q.sum() > 20 else (w / 2, h / 2); r = np.hypot(xx - cx, yy - cy) / min(h, w); m = (1 - ss(.115, .150, r))[..., None]; y = b @ np.array([.299, .587, .114]); n = np.array(col) * (y / max(np.median(y[r < .13]), .05))[..., None] ** .9; c[y0:y1, x0:x1] = np.clip((b * (1 - m) + n * m) * 255, 0, 255); return c
OLDSKIN = {}
def wrinkles(S):          # the folds of an old face of the library, on their own: how much lighter and darker it is than round it
    if S not in OLDSKIN:
        a = avatar('Business_Male_07'); c = texture('Business_Male_07', 'm018_head')[..., :3]; c = cv2.resize(c, (S, S), interpolation=cv2.INTER_AREA).astype('f4') @ [.35, .45, .2]; d = np.log(np.maximum(cv2.GaussianBlur(c, (0, 0), S / 1700), 4)) - np.log(np.maximum(cv2.GaussianBlur(c, (0, 0), S / 55), 4)); n = texture('Business_Male_07', 'm018_head', 'normal')[..., :3]; OLDSKIN[S] = (d.astype('f4'), cv2.resize(n, (S, S), interpolation=cv2.INTER_AREA), marks(a))
    return OLDSKIN[S]
def lower(a, S):          # where the neck, and on some the skin above the chest, is on the picture of a head
    m = a['M'] == HEAD; w = a['W'][:, [N[x] for x in ('neck', 'chest', 'clavL', 'clavR')]].sum(1); t = a['T'][m]; return raster(a['U'][m][w[t].min(1) > .3], S)
def neckcolour(a, c):          # its colour in linear light
    S = c.shape[0]; m = a['M'] == HEAD; w = a['W'][:, [N[x] for x in ('neck', 'chest', 'clavL', 'clavR')]].sum(1); t = a['T'][m]; y = a['P'][:, 1]; o = raster(a['U'][m][(w[t].min(1) > .5)], S) & (c.max(-1) > 60); L = lin(c[o].astype('f4') / 255) if o.sum() > 500 else None; return None if L is None else np.median(L, 0)
def head(a, look):
    """picture, folds and shine of a head with another look. look: { tone: factors for the skin, grey: 0..1, old: 0..1, hair: colour, eyes }"""
    mat = next(m for m in a['mats'] if kind_of(m) == HEAD); tx = lambda q: texture(a['name'], mat, q); c = tx('color')[..., :3].copy(); nm = tx('normal')[..., :3].copy(); mk = marks(a); S = c.shape[0]
    if mat in HATFIX: c = gear(a['name'], mat)[..., :3]
    h, skin, hr = hairness(c, mk); yy, xx = np.mgrid[0:S, 0:S] / S; own = ~((xx < .37) & (yy > .60)) | (cv2.dilate(lower(a, S).astype('u1'), np.ones((5, 5), 'u1')) > 0)          # eyes and teeth have a corner of the picture for themselves, unless the neck needs it
    h = h * own; sk = np.clip(1 - h * 1.3, 0, 1) * own * (cv2.cvtColor(c, cv2.COLOR_RGB2LAB)[..., 0] > 26); info = dict(skin=skin, hair=hr)
    if look.get('hair') is not None or look.get('grey'):
        g = c.astype('f4') / 255 @ np.array([.3, .59, .11]); mu = max(np.median(g[h > .8]) if (h > .8).sum() > 500 else .1, .03); t = np.array(look.get('hair') or (.60, .59, .57)); r = np.random.default_rng(5); k = look.get('grey', 1)
        d = even(np.clip(g / mu, .15, 3) ** .5, h); n = np.clip(t * (.5 + .5 * d[..., None]), 0, .93); f = (h * k)[..., None]; c = np.clip((c / 255. * (1 - f) + n * f) * 255, 0, 255).astype('u1')
    if look.get('old'):
        d, on, om = wrinkles(S); d = warp(d, om, mk); on = warp(on, om, mk).astype('f4'); face = np.exp(-(((xx - .5) / .22) ** 2 + ((yy - (mk['eyeL'][1] + mk['mouth'][1]) / 2 - .01) / .24) ** 2) ** 2) * sk; k = look['old']; lab = c.astype('f4'); f = np.exp(np.clip(d, -.5, .25) * 1.25 * k * face)[..., None]; g = lab @ np.array([.3, .59, .11], 'f4'); lab = (lab * .86 + g[..., None] * .14 * np.array([1.06, 1., .93])) * f; r = np.random.default_rng(9); sp = cv2.GaussianBlur(r.random((S, S), 'f4'), (0, 0), S / 260); sp = (sp - sp.mean()) / sp.std(); lab *= (1 - .035 * k * np.maximum(0, sp - .6) * sk)[..., None]; m = (sk * k)[..., None]; c = np.clip(c * (1 - m) + lab * m, 0, 255).astype('u1'); w = (face * k * .9)[..., None]; nm = np.clip(nm + (on - 128) * w, 0, 255).astype('u1')
    if look.get('tone') is not None: c = tan(c, sk, look['tone'])
    if look.get('eyes'): c = iris(c, a)
    return c, nm, h, info
def even(d, h):          # the same lightness all over the hair, only the strands stay
    s = d.shape[0] / 14; b = lambda x: cv2.blur(cv2.blur(x.astype('f4'), (int(s), int(s))), (int(s), int(s))); return np.clip(d * b(h) / np.maximum(b(d * h), .02), .3, 1.8)
def strands(name, mat, look, hr):          # the see-through picture of the hair
    a = texture(name, mat).copy(); al = a[..., 3] if a.shape[2] > 3 else np.full(a.shape[:2], 255, 'u1'); c = a[..., :3]
    if look.get('hair') is not None or look.get('grey'): g = c.astype('f4') / 255 @ np.array([.3, .59, .11]); mu = max(np.median(g[al > 128]), .03); d = even(np.clip(g / mu, .15, 3) ** .5, (al > 128) * 1.); t = np.array(look.get('hair') or (.64, .63, .61)); k = look.get('grey', 1); c = np.clip((c / 255. * (1 - k) + np.clip(t * (.5 + .5 * d[..., None]), 0, .93) * k) * 255, 0, 255).astype('u1')
    return c, al
