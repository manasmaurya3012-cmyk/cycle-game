"""Real folds: a pattern is laid round the body with some cloth to spare and left to fall (Blender's cloth simulation)."""
from base import *
def bm_mesh(name, p, faces, fuv=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata((np.asarray(p) * .1).tolist(), [], [list(map(int, f)) for f in faces])
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, 'f4')[np.concatenate(fuv)].ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def used(d):         # only the points that belong to a face
    u = np.unique(np.concatenate(d['faces'])); mp = -np.ones(len(d['p']), int); mp[u] = np.arange(len(u)); return dict(d, p=d['p'][u], w=d['w'][u], faces=[mp[f] for f in d['faces']], at={k: v[u] for k, v in d.get('at', {}).items()}, **({'O': d['O'][u]} if 'O' in d and len(d['O']) == len(d['p']) else {}))
def finer(d, n=1, simple=False):       # Catmull-Clark: positions, weights, texture coordinates
    d = used(d); at = d.get('at', {}); ob = bm_mesh('f', d['p'], d['faces'], d['fuv'], d['uv']); me = ob.data; ix = np.where(d['w'].max(0) > 0)[0]
    for i in ix: me.attributes.new(f'w{i}', 'FLOAT', 'POINT').data.foreach_set('value', d['w'][:, i].astype('f4'))
    for k, v in at.items(): me.attributes.new('a_' + k, 'FLOAT', 'POINT').data.foreach_set('value', v.astype('f4'))
    m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.subdivision_type = 'SIMPLE' if simple else 'CATMULL_CLARK'; m.boundary_smooth = 'PRESERVE_CORNERS'; m.uv_smooth = 'NONE'
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); N = len(e.vertices); P = np.zeros(N * 3, 'f4'); e.vertices.foreach_get('co', P); nl = len(e.loops); lv = np.zeros(nl, 'i4'); e.loops.foreach_get('vertex_index', lv); U = np.zeros(nl * 2, 'f4'); e.uv_layers[0].data.foreach_get('uv', U); ls = np.zeros(len(e.polygons), 'i4'); lt = ls.copy(); e.polygons.foreach_get('loop_start', ls); e.polygons.foreach_get('loop_total', lt); w = np.zeros((N, len(BN)))
    for i in ix: t = np.zeros(N, 'f4'); e.attributes[f'w{i}'].data.foreach_get('value', t); w[:, i] = t
    A_ = {}
    for k in at: t = np.zeros(N, 'f4'); e.attributes['a_' + k].data.foreach_get('value', t); A_[k] = t
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return dict(d, at=A_, p=P.reshape(-1, 3).astype('f8') * 10, w=w / np.maximum(w.sum(1, keepdims=True), 1e-9), faces=[lv[a:a + b] for a, b in zip(ls, lt)], fuv=[np.arange(a, a + b) for a, b in zip(ls, lt)], uv=U.reshape(-1, 2).astype('f8'))
def drape(d, body_p, body_f, rest=None, pin=None, frames=45, under=(), mass=.25, stiff=12., bend=.35, dist=.0045, selfc=.003, quality=5, shrink=None, air=1.5, gravity=1., damp=5., log=1):
    """d: the garment on the body (p in decimetres). rest: the shape its cloth was cut to (same points). pin: 0..1 how firmly a point stays."""
    import time; t0 = time.time(); sc = bpy.context.scene; ob = bm_mesh('cloth', d['p'], d['faces']); ob.shape_key_add(name='Basis'); 
    if rest is not None: k = ob.shape_key_add(name='rest'); k.data.foreach_set('co', (rest * .1).astype('f4').ravel()); k.value = 0
    cols = []
    for p, f in [(body_p, body_f)] + list(under):
        b = bm_mesh('body', p, f); b.modifiers.new('c', 'COLLISION'); b.collision.thickness_outer = .002; b.collision.thickness_inner = .02; b.collision.cloth_friction = 12; b.collision.use_culling = True; cols.append(b)
    m = ob.modifiers.new('cloth', 'CLOTH'); s = m.settings; c = m.collision_settings; s.quality = quality; s.mass = mass; s.air_damping = air; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .5; s.effector_weights.gravity = gravity
    if rest is not None: s.rest_shape_key = ob.data.shape_keys.key_blocks['rest']
    if pin is not None:
        g = ob.vertex_groups.new(name='pin'); 
        for q in range(1, 11):
            i = np.where(np.round(pin * 10) == q)[0]
            if len(i): g.add(i.tolist(), q / 10, 'REPLACE')
        s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.
    c.distance_min = dist; c.collision_quality = 3; c.use_self_collision = selfc > 0; c.self_distance_min = max(selfc, .001); c.self_friction = 5; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames; sc.frame_start = 1; sc.frame_end = frames; sc.gravity = (0, -9.81, 0); sc.use_gravity = True
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if log > 1 and f < 6 or f % 5 == 0: print(f, "%.1f" % (time.time() - t0), flush=True)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.zeros(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype('f8') * 10
    for o in [ob] + cols: bpy.data.objects.remove(o)
    if log: print('drape', d['name'], len(P), 'moved %.2f' % np.linalg.norm(P - d['p'], axis=1).mean(), '%.0fs' % (time.time() - t0), flush=True)
    return dict(d, p=P)
