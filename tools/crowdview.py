"""Pictures of the figures from crowd.py (front, back, head). usage: crowdview.py out.png kind,kind,... [size]"""
import sys, os, json; import numpy as np, bpy
S = os.environ['SCRATCH'] + '/folk/'; out = sys.argv[1]; ks = [int(x) for x in sys.argv[2].split(',')]; mode = sys.argv[3] if len(sys.argv) > 3 else 'body'; W = int(sys.argv[4]) if len(sys.argv) > 4 else 300
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .60, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
n = 0; step = 1.05 if mode == 'body' else .62
for k in ks:
    d = dict(np.load(S + f'{k}.npz')); d |= {a[2:]: d[a] for a in list(d) if a[:2] == os.environ['LV'] + '_'} if os.environ.get('LV') else {}; P = np.stack([d['p'][:, 0], -d['p'][:, 2], d['p'][:, 1]], 1); im = bpy.data.images.load(S + f'{k}.png'); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; nt.links.new(t.outputs[0], mx.inputs[0]); nt.links.new(at.outputs['Color'], mx.inputs[1]); nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .25
    pal = json.loads(str(d['pal'])); pv = pal[int(os.environ.get('PAL', 0)) % len(pal)]; lin = lambda x: np.where(np.asarray(x) < .04045, np.asarray(x) / 12.92, ((np.asarray(x) + .055) / 1.055) ** 2.4); tn = np.ones((5, 3))
    for i, r_ in enumerate(('skin', 'top', 'low', 'out', 'hair')):
        if r_ in pv: tn[i] = lin(pv[r_]) / (lin(.62) if r_ != 'hair' else 1)
    col = np.concatenate([tn[d['g']] * (.45 + .55 * d['ao'][:, None]), np.ones((len(P), 1))], 1)
    for a in ((0, 180) if mode == 'body' else (0, 40, 180)):
        q = np.radians(a); c, s = np.cos(q), np.sin(q); V = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); V = V + [n * step, 0, 0]
        if mode == 'head': V = V - [0, 0, V[:, 2].max()]
        me = bpy.data.meshes.new('f'); me.from_pydata(V.tolist(), [], d['t'].tolist()); u = me.uv_layers.new(); uu = d['u'].reshape(-1, 2).copy(); uu[:, 1] = 1 - uu[:, 1]; u.data.foreach_set('uv', uu.astype('f4').ravel()); me.shade_smooth(); me.attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col.astype('f4').ravel()); me.materials.append(m); o = bpy.data.objects.new('f', me); sc.collection.objects.link(o); n += 1
L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.6; L.angle = .1; lo = bpy.data.objects.new('s', L); lo.rotation_euler = (.9, .1, -.6); sc.collection.objects.link(lo); L = bpy.data.lights.new('s2', 'SUN'); L.energy = .8; lo = bpy.data.objects.new('s2', L); lo.rotation_euler = (1.1, .1, .9); sc.collection.objects.link(lo)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_euler = (1.5708, 0, 0); H = 2.0 if mode == 'body' else .52
co.location = ((n - 1) * step / 2, -5, .93 if mode == 'body' else -.22); cam.ortho_scale = max(n * step, H); sc.render.resolution_x = n * W; sc.render.resolution_y = int(n * W * H / (n * step)); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
