"""Pictures and animation. Run: blender -b -P design/render.py -- stills   (or: -- anim)"""
import bpy, sys, os, numpy as np, math
from mathutils import Vector, Matrix
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); MODE = sys.argv[-1]; D = np.load(R+'/out/scene.npz'); K = .0254*4   # scene scale
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, c, rough=.8, alpha=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha; return m
SNOW = [mat(f'snow{i}', c) for i, c in enumerate([(.86,.91,.97), (.76,.85,.95), (.88,.92,.98), (.74,.83,.94), (.87,.92,.97), (.77,.86,.96)])]
M = dict(ply=mat('ply', (.72,.5,.27)), rib=mat('rib', (.55,.33,.14)), hb=mat('hb', (.3,.17,.09)), acr=mat('acr', (.55,.85,.95), .1, .35), collar=mat('collar', (.62,.78,.93)), ground=mat('ground', (.8,.84,.88)), wood=mat('wood', (.78,.6,.36)), blue=mat('bucket', (.9,.35,.06)), rope=mat('rope', (.1,.1,.12)), man=mat('man', (.12,.3,.5)))
def add(name, V, F, m):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    b = None; return o
O = {}
for k in [k[2:] for k in D.files if k[0] == 'V']:
    V, F = D['V|'+k]*K, D['F|'+k]
    m = SNOW[int(k[1])-1] if k[0] == 'C' else SNOW[0] if k == 'moldblock' else M['collar'] if k == 'collar' else M['acr'] if 'acrylic' in k else M['hb'] if 'liner' in k or 'skin' in k else M['rib'] if 'rib' in k or 'stringer' in k or 'fin' in k else M['ply']
    c = V.mean(0); o = add(k, V-c, F, m); c = [float(x) for x in c]; o.location = c; o['home'] = c; O[k] = o
def beam(name, p, q, w, h, m):
    p, q = Vector(p)*K, Vector(q)*K; d = q-p; bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = (w*K, h*K, d.length); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = (p+q)/2; o.data.materials.append(m); return o
def cyl(name, c, r, h, m, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r*K, radius2=(r2 or r)*K, depth=h*K, location=Vector(c)*K); o = bpy.context.object; o.name = name; o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=400*K, location=(0, 0, -.004)); G = bpy.context.object; G.data.materials.append(M['ground'])
# load test rig: doubled 2x4 on two pads, a bucket and blocks each side, 2 in off the ground
top = 64*math.sin(math.radians(72)); RIG = []
for s in (1, -1): RIG.append(beam('pad', (0, s*3.5, top+2.4), (0, s*3.5+s*5.5, top+2.4), 12, .8, M['ply']))
RIG.append(beam('beam', (0, -60, top+4.6), (0, 60, top+4.6), 3, 3.5, M['wood']))
for s in (1, -1):
    y = s*56.5; RIG.append(beam('tray', (0, y-4.5, 2.5), (0, y+4.5, 2.5), 13, 1, M['ply']))        # inner edge at 52 in, wall is at 50 in
    for i in range(3): RIG.append(beam('block', (-10+1.5*i, y, 10.2+14.2*i), (10-1.5*i, y, 10.2+14.2*i), 8, 14, SNOW[i % 2]))
    RIG.append(cyl('bucket', (0, y, 52.5), 4.6, 14, M['blue'], 5.6))
    for a in (-11, 11): RIG.append(beam('rope', (a, y, 2.5), (a*.12, y, top+4), .5, .5, M['rope']))
MAN = [beam('mat', (-34, 6, .8), (36, 6, .8), 22, 1.4, M['blue']), beam('body', (-14, 6, 5), (17, 6, 5), 15, 7, M['man']), beam('legs', (-34, 6, 4), (-14, 6, 4), 11, 5.5, M['man'])]
bpy.ops.mesh.primitive_uv_sphere_add(radius=4.3*K, location=Vector((23, 6, 5.5))*K); MAN.append(bpy.context.object); MAN[-1].data.materials.append(M['wood'])
def show(keys, on=True):
    for o in keys: o.hide_render = not on
ALL = list(O.values())+RIG+MAN
def reset():
    show(ALL, False)
    for o in O.values(): o.location = o['home']; o.rotation_euler = (0, 0, 0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62,.74,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.angle = .05; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(52), 0, math.radians(35)); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 45
def look(frm, to, lens=45): cam.lens = lens; co.location = Vector(frm)*K; co.rotation_euler = ((Vector(to)-Vector(frm))*K).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1400, 900
P = lambda s: [o for k, o in O.items() if k.startswith(s)]
SNOWP = [o for k, o in O.items() if k[0] == 'C']; molds = P('mold_')
def shot(n): sc.render.filepath = f'{R}/pics/{n}.png'; bpy.ops.render.render(write_still=True)
def explode_mold(f):
    for k, o in O.items():
        if not k.startswith('mold_'): continue
        c = Vector(o['home']); d = Vector((0, 0, 0))
        if 'collar' in k: d.z = {'A': 0, 'B': 14, 'C': 28}[k[-1]]*K
        elif 'liner' in k or 'rib' in k: h = Vector((c.x, c.y, 0)); a = 'x' if abs(c.x)/9 > abs(c.y)/6.5 else 'y'; s = (9 if 'liner' in k else 14)*K; d = Vector((math.copysign(s, c.x), 0, 14*K)) if a == 'x' else Vector((0, math.copysign(s, c.y), 14*K))
        o.location = c+d*f
if MODE == 'stills':
    reset(); show(SNOWP+P('collar')+P('door')+P('sky')); look((165, -95, 75), (4, 0, 24)); shot('01_finished')
    reset(); keep = [o for o in SNOWP+P('collar')+P('door')+P('sky') if not (o['home'][1] < -6*K)]; show(keep+MAN); look((25, -190, 62), (4, 0, 25)); shot('02_cutaway')
    reset(); show(SNOWP+P('door')+P('sky')+P('collar'))
    for k, o in O.items():
        if k[0] == 'C': n = int(k[1])-1; o.location = Vector(o['home'])+Vector((0, 0, n*13*K))
        elif k.startswith('sky'): o.location = Vector(o['home'])+Vector((0, 0, (80+5*int(k[9:11]))*K))
        elif k.startswith('door'): o.location = Vector(o['home'])+Vector((48*K, 0, 0))
        elif k == 'collar': o.location = Vector(o['home'])+Vector((22*K, 0, 0))
    look((275, -210, 130), (15, 0, 72), 40); shot('03_courses_exploded')
    G.hide_render = False; reset(); show(molds); explode_mold(1); look((52, -62, 62), (0, 0, 15), 45); shot('04_mold_exploded')
    reset(); show(molds); look((36, -42, 40), (0, 0, 3), 50); shot('05_mold_assembled')
    reset(); show(P('door')); 
    for o in P('door'):
        if 'skin' in o.name: o.location = Vector(o['home'])+Vector((0, 0, 22*K))
    look((112, -62, 48), (49, 0, 21), 48); shot('06_door_liner')
    reset(); show(P('sky')); 
    for o in P('sky'): o.location = Vector(o['home'])+Vector((0, 0, (-58+(9*(int(o.name[9:11])-1) if int(o.name[9:11]) > 1 else 0))*K))
    look((34, -40, 42), (0, 0, 14), 45); shot('07_skylight')
    reset(); show(SNOWP+P('collar')+P('door')+P('sky')[:2]+RIG); look((210, -120, 90), (0, 0, 32), 45); shot('08_load_test')
else:
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.fps = 24; f = 1
    def key(o, fr, loc=None):
        if loc is not None: o.location = loc
        o.keyframe_insert('location', frame=fr)
    def vis(o, fr, on):
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=fr)
    reset(); [vis(o, 1, False) for o in ALL]
    # 1. mold goes together (0-4 s), block comes out (4-7 s)
    for o in molds: vis(o, 1, True)
    explode_mold(1); [key(o, 1) for o in molds]; [key(o, 24) for o in molds]; explode_mold(0); [key(o, 84) for o in molds]; [key(o, 110) for o in molds]
    b = O['moldblock']; molds2 = [o for o in molds]; vis(b, 96, True); key(b, 96)
    for o in molds2: key(o, 118); key(o, 160, Vector(o['home'])-Vector((0, 0, 0))+Vector((0, 40*K, 0))+Vector((0, 0, 14*K)))
    for o in molds2+[b]: vis(o, 172, False)
    fr = 174; cut = fr
    # 2. door liner, then the courses one block at a time
    for o in P('door'): vis(o, fr, True)
    fr += 16
    for c in range(1, 7):
        for o in P(f'C{c}_'):
            h = Vector(o['home']); vis(o, fr, True); key(o, fr, h+Vector((h.x*.5, h.y*.5, 26*K))); key(o, fr+9, h); fr += 4
        fr += 10
    for o in P('collar'): vis(o, fr, True); key(o, fr, Vector(o['home'])+Vector((30*K, 0, 0))); key(o, fr+18, Vector(o['home']))
    fr += 26
    for o in P('sky'): vis(o, fr, True); key(o, fr, Vector(o['home'])+Vector((0, 0, 24*K))); key(o, fr+16, Vector(o['home'])); fr += 7
    fr += 40; capfr = fr
    # 3. load test (cap and disc off)
    for o in P('sky')[2:]: vis(o, fr, False)
    for o in RIG: h = o.location.copy(); vis(o, fr, True); key(o, fr, h+Vector((0, 0, 40*K))); key(o, fr+24, h)
    fr += 80; sc.frame_end = fr
    look((46, -54, 54), (0, 0, 13), 45); [co.keyframe_insert(p, frame=x) for p in ('location', 'rotation_euler') for x in (1, cut-1)]
    look((210, -120, 95), (4, 0, 28), 42); [co.keyframe_insert(p, frame=cut) for p in ('location', 'rotation_euler')]
    look((175, -165, 88), (4, 0, 28), 42); [co.keyframe_insert(p, frame=capfr) for p in ('location', 'rotation_euler')]; look((215, -120, 90), (0, 0, 32), 42); [co.keyframe_insert(p, frame=fr) for p in ('location', 'rotation_euler')]
    for o in [co]:
        for fc in (o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action, 'layers') and not hasattr(o.animation_data.action, 'fcurves') else o.animation_data.action.fcurves): 
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    os.makedirs(R+'/out/frames', exist_ok=True); sc.render.filepath = R+'/out/frames/f_'; print('frames', fr); bpy.ops.render.render(animation=True)
