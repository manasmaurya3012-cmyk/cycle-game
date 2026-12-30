"""Light palms, but not light sides of the fingers: on dark skin those showed as pale patches on a closed fist. Only touches the picture of the arms and legs, where fingers and thumbs lie.
usage: python palms.py [name ...]   (once for each new assets/cast/<name>_b.webp)"""
import sys, json, os, numpy as np; from PIL import Image, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/cast'); D = json.load(open(OUT + '/cast.json')); names = [r[0] for r in D['rig']]
def half(a): return np.frombuffer(a.astype('<u2').tobytes(), '<f2').astype('f8')
for who in sys.argv[1:] or ['veer', 'maya']:
    n, ni = D['people'][who]['g']['limbs'][:2]; b = open(f'{OUT}/{who}_limbs.bin', 'rb').read(); o = n * 8; N = np.frombuffer(b, 'i1', n * 4, o).reshape(-1, 4)[:, :3] / 127.; U = half(np.frombuffer(b, '<u2', n * 2, o + n * 4)).reshape(-1, 2)
    bi = np.frombuffer(b, 'u1', n * 4, o + n * 8).reshape(-1, 4); bw = np.frombuffer(b, 'u1', n * 4, o + n * 12).reshape(-1, 4) / 255.; T = np.frombuffer(b, '<u2', ni, o + n * 16).reshape(-1, 3)
    im = Image.open(f'{OUT}/{who}_b.webp').convert('RGB'); A = np.asarray(im).astype('f8') / 255; H, W = A.shape[:2]; px = np.clip((U % 1) * [W, H], 0, [W - 1, H - 1]); c = A[px[:, 1].astype(int), px[:, 0].astype(int)]; lum = c.mean(1); top = bi[np.arange(n), bw.argmax(1)]
    keep = np.ones(n); hand = np.zeros(n, bool); dark = np.median(c[np.isin(top, [names.index('hand' + s) for s in 'LR']) & (lum < .33)], 0)
    for s in 'LR':
        for q in ('fa', 'fb', 'fc', 'ta', 'tb', 'hand'):
            m = top == names.index(q + s); hand |= m; li = m & (lum > .45)
            if q == 'hand' or not li.any(): continue
            d = N[li].mean(0); d /= np.linalg.norm(d); v = N[m] @ d; keep[m] = .45 * np.clip((v - .62) / .3, 0, 1) if q not in ('fc', 'tb') else np.maximum(np.clip((v - .62) / .3, 0, 1), np.clip((-.2 - v) / .2, 0, 1))      # the nails stay as they are
    f = sum(np.where(np.isin(bi, [names.index(q + s) for q in ('fa', 'fb', 'ta') for s in 'LR']), bw, 0).T); keep = np.minimum(keep, 1 - np.clip(f * 1.4, 0, 1) * (np.isin(top, [names.index(q + s) for q in ('hand', 'fa') for s in 'LR'])))      # where the fingers start the fold of a fist shows
    M = np.zeros((H, W)); K = np.zeros((H, W))      # where a finger lies on the picture, and how much of the palm's light stays there
    for t in T[hand[T].all(1)]:
        p, k = px[t], keep[t]; lo = np.floor(p.min(0)).astype(int); hi = np.ceil(p.max(0)).astype(int) + 1; X, Y = np.meshgrid(np.arange(lo[0], min(hi[0], W)), np.arange(lo[1], min(hi[1], H))); e = np.stack([p[1] - p[0], p[2] - p[0]], 1)
        if abs(np.linalg.det(e)) < 1e-9: continue
        w = np.linalg.solve(e, np.stack([X.ravel() + .5 - p[0, 0], Y.ravel() + .5 - p[0, 1]])); w = np.stack([1 - w.sum(0), *w]); q = w.min(0) > -.35; w = np.clip(w, 0, 1); y, x = Y.ravel()[q], X.ravel()[q]; v = k @ (w / w.sum(0))[:, q]; new = M[y, x] == 0; K[y, x] = np.where(new, v, np.minimum(K[y, x], v)); M[y, x] = 1
    off = np.asarray(Image.fromarray((M * (1 - K) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.2))) / 255. * (M > 0); L = A.mean(2); light = np.clip((L - .27) / .14, 0, 1); tone = dark * (.78 + .5 * np.clip(L, 0, .7))[..., None] / 1.02
    a = np.maximum(off, .22 * (M > 0)) * light; R = A * (1 - a[..., None]) + tone * a[..., None]; Image.fromarray((np.clip(R, 0, 1) * 255 + .5).astype('u1')).save(f'{OUT}/{who}_b.webp', quality=86, method=6); print(who, 'fingers', int(M.sum()), 'texels, changed', int((a > .05).sum()))
