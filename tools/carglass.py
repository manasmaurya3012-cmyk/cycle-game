"""Which triangles of the plain cars are window. usage: python tools/carglass.py     run after drive.py. Reads assets/cars.gltf.json and the masks car_<kind>_m.webp, writes two bit lists per car into assets/cars.json:
gl: some of it is glass, gf: all of it is glass (src/inside.js takes those out of the body)"""
import json, base64, os, numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); G = json.load(open(f'{A}/cars.gltf.json')); J = json.load(open(f'{A}/cars.json')); B = [base64.b64decode(b['uri'].split(',', 1)[1]) for b in G['buffers']]
def acc(i):
    a = G['accessors'][i]; v = G['bufferViews'][a['bufferView']]; t = {5120: 'i1', 5121: 'u1', 5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or np.dtype(t).itemsize * n
    return np.stack([np.frombuffer(B[v['buffer']], t, n, o + s * k) for k in range(a['count'])]) if s != np.dtype(t).itemsize * n else np.frombuffer(B[v['buffer']], t, a['count'] * n, o).reshape(-1, n)
w = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b < 1.001])
for n in ('sedan', 'suv', 'hatch', 'van', 'sedan_taxi'):
    p = G['meshes'][next(q['mesh'] for q in G['nodes'] if q.get('name') == n)]['primitives'][0]; uv, k, I = acc(p['attributes']['TEXCOORD_0']), acc(p['attributes']['COLOR_0']), acc(p['indices']).reshape(-1, 3).astype(int)
    c, m = (np.asarray(Image.open(f'{A}/car_{n}{q}.webp').convert('RGB')).astype(int) for q in ('', '_m')); glass = (m[..., 0] < 70) & (m[..., 1] < 40) & (c.max(2) < 45)
    x = (np.einsum('qc,tcx->tqx', w, uv[I]) * 1024).astype(int).clip(0, 1023); g = glass[x[..., 1], x[..., 0]] & (k[I][:, 0, 3] < 4)[:, None]
    for key, r in (('gl', g.any(1)), ('gf', g.all(1))): J['spec'][n][key] = base64.b64encode(np.packbits(r, bitorder='little').tobytes()).decode()
    print(n, len(I), 'some', int(g.any(1).sum()), 'all', int(g.all(1).sum()))
json.dump(J, open(f'{A}/cars.json', 'w'), separators=(',', ':'))
