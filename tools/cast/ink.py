# the tattoo sleeve: waves, a sun, a palm and bands, drawn by us. Round the arm (x, repeats) and along it (y, shoulder on top). Usage: python ink.py
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, S = 512, 1024, 2; im = Image.new('L', (W * S * 3, H * S), 0); d = ImageDraw.Draw(im); R = np.random.default_rng(5)
def each(f):
    for k in range(3): f(k * W)
P = lambda L, o: [((x + o) * S, y * S) for x, y in L]
line = lambda L, w=5, c=235: each(lambda o: d.line(P(L, o), fill=c, width=int(w * S), joint='curve'))
disc = lambda x, y, r, c=235: each(lambda o: d.ellipse(((x + o - r) * S, (y - r) * S, (x + o + r) * S, (y + r) * S), fill=c))
poly = lambda L, c=235: each(lambda o: d.polygon(P(L, o), fill=c))
# sun with rays on the shoulder
cx, cy = 200, 190
for i in range(28):
    a = i / 28 * 2 * np.pi; r1, r2 = 92, 150 if i % 2 else 128; q = .055; poly([(cx + np.cos(a - q) * r1, cy + np.sin(a - q) * r1), (cx + np.cos(a) * r2, cy + np.sin(a) * r2), (cx + np.cos(a + q) * r1, cy + np.sin(a + q) * r1)])
disc(cx, cy, 80); disc(cx, cy, 70, 0)
for i in range(6): y = cy - 20 + i * 15; h = np.sqrt(max(0, 66 ** 2 - (y - cy) ** 2)); line([(cx - h, y), (cx + h, y)], 3 + i)
# a palm opposite
line([(430 + 14 * np.sin(t * 2), 330 - 190 * t) for t in np.linspace(0, 1, 20)], 9)
for a in np.linspace(-.3, 3.45, 8):
    L = [(443 + np.cos(a) * 85 * t, 140 - np.sin(a) * 60 * t + 62 * t * t) for t in np.linspace(0, 1, 14)]; line(L, 4)
    for x, y in L[3:]: line([(x, y), (x + np.cos(a) * 5, y + 20)], 3, 210)
# rows of rolling waves
def wave(y, r, n, w=5):
    for i in range(n):
        x = (i + .5) * W / n
        for k in range(4): rr = r * (1 - k * .23); line([(x + np.cos(a) * rr, y - np.sin(a) * rr) for a in np.linspace(0, np.pi, 24)], w - k * .8)
for j in range(5): wave(420 + j * 34, 50, 5) if j % 2 else [line([((i + 0) * W / 5 + np.cos(a) * 50 * (1 - k * .23), 420 + j * 34 - np.sin(a) * 50 * (1 - k * .23)) for a in np.linspace(0, np.pi, 24)], 5 - k * .8) for i in range(5) for k in range(4)]
# bands, diamonds, dots down to the wrist
for y, w in ((590, 12), (612, 4), (742, 4), (760, 12), (930, 14), (950, 4)): line([(0, y), (W, y)], w)
for i in range(8):
    x = (i + .5) * W / 8; poly([(x, 628), (x + 28, 677), (x, 726), (x - 28, 677)]); poly([(x, 646), (x + 16, 677), (x, 708), (x - 16, 677)], 0); disc(x, 677, 7); disc(x + W / 16, 636, 5); disc(x + W / 16, 718, 5)
for i in range(6):          # leaves
    x = (i + .5) * W / 6; line([(x, 780), (x, 912)], 4)
    for k in range(6):
        y = 795 + k * 19
        for s in (-1, 1): poly([(x, y + 12), (x + s * 16, y - 2), (x + s * 32, y - 8), (x + s * 20, y + 8)])
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)).resize((W * 3, H), Image.LANCZOS)).astype('f4')[:, W:2 * W]; g = np.repeat(np.repeat(R.random((H // 8, W // 8)), 8, 0), 8, 1); a *= .88 + .12 * g; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/cast/ink.webp'); Image.fromarray(a.clip(0, 255).astype('u1')).convert('RGB').save(out, 'WEBP', quality=70, method=6); print(os.path.getsize(out))
