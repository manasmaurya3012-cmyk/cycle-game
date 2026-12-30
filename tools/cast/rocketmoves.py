"""How the two test characters stand, walk and run: recordings of the Microsoft Rocketbox library (MIT), made for this very skeleton -> assets/cast/rbm_moves.json, rbf_moves.json (as assets/moves.json, see tools/mocap.py).
usage: python rocketmoves.py <folder of Assets> [m f]"""
import sys, os, json, base64, glob, bpy, numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'assets', 'cast'); K = 1.04; NF = 32
A, WHO = sys.argv[1], sys.argv[2:] or ['m', 'f']; NAMES = json.load(open(OUT + '/../moves.json'))['bones']
SET = dict(m=dict(idle='m_idle_neutral_01', slow='m_walk_slow_01', walk='m_walk_neutral', brisk='m_walk_fast_02', jog='m_run_slow_02', run='m_run_neutral'), f=dict(idle='f_idle_neutral_01', slow='f_walk_slow_01', walk='f_walk_neutral_02', brisk='f_walk_fast_02', jog='f_run_slow_01', run='f_run_neutral'))
FROM = dict(hips='Pelvis', spine='Spine', chest='Spine2', neck='Neck', head='Head'); PAR = dict(json.load(open(OUT + '/cast.json'))['rig'])
for s in 'LR': FROM.update({a + s: f'{s} {b}' for a, b in dict(clav='Clavicle', uarm='UpperArm', farm='Forearm', hand='Hand', thigh='Thigh', shin='Calf', foot='Foot').items()})
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); rot = lambda m: (lambda u, s, v: u @ v)(*np.linalg.svd(C @ np.array(m.to_3x3()) @ C.T)); pos = lambda m: C @ np.array(m.translation) / K
def rig(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); return next(o for o in bpy.data.objects if o.type == 'ARMATURE')
def person(k):
    D = json.load(open(OUT + '/rb.json'))['rb' + k]; J = {n: np.array(v) for n, v in D['J'].items()}; g = D['src']; a = rig(f'{A}/Avatars/Adults/{g}/Export/{g}.fbx'); R0 = {n: rot(a.matrix_world @ a.data.bones['Bip01 ' + b].matrix_local) for n, b in FROM.items()}; p0 = pos(a.matrix_world @ a.data.bones['Bip01 Pelvis'].matrix_local); rest = {n: np.array(D['rest'].get(n, np.eye(3).ravel())).reshape(3, 3) for n in FROM}; hip0 = J['hips'] + [0, D['y0'], 0] - p0; clips = {}
    def load(n):
        a = rig(glob.glob(f'{A}/Animations/*/{n}.max.fbx')[0]); sc = bpy.context.scene; f0, f1 = map(int, a.animation_data.action.frame_range); G = {b: [] for b in NAMES}; h = []
        for i in range(f0, f1 + 1):
            sc.frame_set(i); 
            for b in NAMES: m = a.matrix_world @ a.pose.bones['Bip01 ' + FROM[b]].matrix; G[b].append(rot(m) @ R0[b].T @ rest[b].T)
            m = a.matrix_world @ a.pose.bones['Bip01 Pelvis'].matrix; h.append(pos(m) + rot(m) @ R0['hips'].T @ hip0)
        return np.array(h) - [0, D['y0'], 0], {b: Ro.from_matrix(np.array(v)) for b, v in G.items()}
    def fk(h, G):
        at = {'hips': h}
        def p(j):
            if j not in at: q = PAR[j]; at[j] = p(q) + G[q].apply(np.tile(J[j] - J[q], (len(h), 1)))
            return at[j]
        o = {}
        for s in 'LR': f = J['foot' + s]; o[s] = {n: p('foot' + s) + G['foot' + s].apply(np.tile(v - f, (len(h), 1))) for n, v in dict(heel=np.array([f[0], 0, f[2] - .045]), ball=np.array([J['toe' + s][0], 0, J['toe' + s][2]])).items()}
        return at, o
    def put(name, h, G, **o):
        q = np.stack([G[n].as_quat() for n in NAMES], 1)
        for i in range(1, len(q)): q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
        clips[name] = dict(n=len(h), own=1, **o, hip=np.round(h * 1e4).astype(int).tolist(), q=base64.b64encode(np.round(q * 32767).astype('<i2').tobytes()).decode())
    sub = lambda h, G, t: (np.stack([np.interp(t, np.arange(len(h)), h[:, i]) for i in range(3)], 1), {n: Slerp(np.arange(len(h)), r)(t) for n, r in G.items()})
    for name, src in SET[k].items():
        h, G = load(src); n = len(h) - 1
        if name == 'idle':
            t = np.arange(0, n - 1e-6, 3); h, G = sub(h, G, t); at, o = fk(h, G); m = (at['footL'] + at['footR']) / 2; h = h - m.mean(0) * [1, 0, 1] + [0, 0, .02]; _, o = fk(h, G); lo = np.min([o[s][c][:, 1] for s in 'LR' for c in ('heel', 'ball')], 0); h[:, 1] -= lo.mean(); put(name, h, G, v=0, dur=round(n / 30, 4), hz=10, loop=1); print(k, name, src, len(t), 'frames, feet move', np.ptp(at['footL'], 0).round(3)); continue
        d = h[-1, 2] - h[0, 2]; h[:, 2] -= np.linspace(h[0, 2], h[0, 2] + d, n + 1); at, _ = fk(h, G); i0 = int(np.argmax(at['footL'][:n, 2] - h[:n, 2])); r = lambda x: np.concatenate([x[:n], x[:n], x[:1]]); h2, G2 = sub(r(h), {b: Ro.from_quat(r(q.as_quat())) for b, q in G.items()}, i0 + np.arange(NF) * n / NF); h2[:, [0, 2]] -= h2[:, [0, 2]].mean(0); dur = n / 30; fly = name in ('jog', 'run')
        _, o = fk(h2, G2); low = np.min([o[s][c][:, 1] for s in 'LR' for c in ('heel', 'ball')], 0)
        if fly: h2[:, 1] -= np.percentile(low, 12)
        else: h2[:, 1] -= low; h2[:, 1] = np.real(np.fft.ifft(np.fft.fft(h2[:, 1]) * (np.abs(np.fft.fftfreq(NF, 1 / NF)) < 7)))
        _, o = fk(h2, G2); con = {}; vs = []; w = {}
        for s in 'LR': cy = lambda x: np.gradient(np.r_[x[-1:], x, x[:1]])[1:-1] / (dur / NF); lo = np.minimum(o[s]['heel'][:, 1], o[s]['ball'][:, 1]); vz = np.minimum(cy(o[s]['heel'][:, 2]), cy(o[s]['ball'][:, 2])); w[s] = vz; m = lo < .025; con[s] = m; vs.append(-np.median(vz[m]))
        v = np.mean(vs); con = {s: [int(x) for x in con[s] & (w[s] < -.35 * v)] for s in 'LR'}; put(name, h2, G2, v=round(d / dur * K, 3), dur=round(dur, 4), con=con); print(k, name, src, 'path %.2f feet %.2f' % (d / dur * K, v * K), 'L', ''.join(map(str, con['L'])), 'R', ''.join(map(str, con['R'])))
    f = f'{OUT}/rb{k}_moves.json'; json.dump(dict(bones=NAMES, hz=30, clips=clips), open(f, 'w'), separators=(',', ':')); print(os.path.getsize(f) // 1024, 'KB')
for k in WHO: person(k)
