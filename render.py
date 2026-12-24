"""Pictures and video of the build. Run: blender -b -P render.py -- stills   (or: -- anim). Sizes in inches, 1 scene unit = 10 in."""
import bpy, sys, os, math
from mathutils import Vector
R = os.path.dirname(os.path.abspath(__file__)); K = .1; MODE = sys.argv[-1]; os.makedirs(R+'/pics', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; LEG = 56.; C60 = 32/LEG; S60 = math.sqrt(1-C60**2); FOOT, DROP = 2., 3.; TOP = LEG*S60
def mat(n, c, a=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; b.inputs['Alpha'].default_value = a; return m
SNOW, OSB, OSB2, WOOD, RED, BLUE, MAN = mat('snow', (.84,.9,.97)), mat('osb', (.75,.54,.29)), mat('osb2', (.62,.42,.2)), mat('wood', (.86,.7,.45)), mat('red', (.8,.12,.08)), mat('blue', (.15,.4,.75)), mat('man', (.12,.3,.5))
def prism(name, poly, y0, y1, m):
    """Outline in x-z pushed from y0 to y1."""
    n = len(poly); V = [(x*K, y*K, z*K) for y in (y0, y1) for x, z in poly]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
def slab(s, a, b, t0, t1):
    """Strip along a leg: s = side, a..b distance down from the peak, t0..t1 depth inward from the outer edge."""
    P = lambda d, t: (s*(d*C60-t*S60), TOP+FOOT-d*S60-t*C60); return [P(a, t0), P(b, t0), P(b, t1), P(a, t1)]
form, legs, panels, blocks = [], [], [], []
for i, y in enumerate((0., 31., 62., 93.)):
    for j, s in enumerate((-1, 1)):
        legs.append(prism('leg', slab(s, 0, LEG, 0, 3.5), y+1.5*j, y+1.5*j+1.5, WOOD))
        for q in (0, 1): blocks.append(prism(f'block{q}', [(s*29-2.5, 1.5*q), (s*29+2.5, 1.5*q), (s*29+2.5, 1.5*q+1.5), (s*29-2.5, 1.5*q+1.5)], y-1, y+2.5, RED))
    legs.append(prism('tie', [(-30, .2), (30, .2), (30, 2.7), (-30, 2.7)], y+3, y+3.75, WOOD))
for s in (-1, 1):
    for k in range(3): panels.append(prism('panel', slab(s, 0, LEG, -.44, 0), 32*k+.1, 32*k+31.9, OSB if (k+(s > 0)) % 2 else OSB2))
form = legs+panels
ends, doors = [], []
for y, d in ((-.5, -1), (96.1, 1)):
    for s in (-1, 1): ends.append(prism('end', [(s*25, 0), (s*48, 0), (s*48, 64), (0, 64), (0, 36)], y, y+.44, OSB))
    doors.append(prism('door', [(-25, 1.5), (25, 1.5), (5.2, 30), (-5.2, 30)], y+d*.7, y+d*.7+.44, OSB2))
apex = TOP+FOOT+DROP; crown = apex+12
def snow(f, half=0):
    """f = how much is piled, 0-1. half = keep only the x<0 side."""
    ih = [(32, 0), (32, FOOT+DROP), (0, apex)]; oh = [(32+24*f, 0), (7*f, apex+12*f), (0, apex+12*f)]; m = lambda p: [(-x, z) for x, z in p][::-1]
    right = oh[::-1]+ih; left = [(-x, z) for x, z in right]; g = 9*f
    return [prism('snow', q, 0, 96, SNOW) for q in ((left,) if half else (left, right))]
full = snow(1.); stages = [snow(f) for f in (.25, .5, .75)]; cutaway = snow(1., 1)
def berm(y, d):
    me = bpy.data.meshes.new('berm'); V = [(x*K, (y+d*q)*K, z*K) for x, q, z in ((-36,30,0),(36,30,0),(36,58,0),(-36,58,0),(-26,40,28),(26,40,28),(26,47,28),(-26,47,28))]
    me.from_pydata(V, [], [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); o = bpy.data.objects.new('berm', me); sc.collection.objects.link(o); me.materials.append(SNOW); return o
berms = [berm(-.5, -1), berm(96.5, 1)]
def ball(c, r, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r*K, location=Vector(c)*K, segments=24, ring_count=12); o = bpy.context.object; o.data.materials.append(m); return o
def cap(a, b, r, m):
    a, b = Vector(a)*K, Vector(b)*K; bpy.ops.mesh.primitive_cylinder_add(radius=r*K, depth=(b-a).length, location=(a+b)/2); o = bpy.context.object; o.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return o
sleeper = [q for x, m in ((-13, MAN), (13, RED)) for q in (prism('mat', [(x-12, .1), (x+12, .1), (x+12, 3), (x-12, 3)], 12, 86, BLUE), cap((x, 40, 7.5), (x, 70, 7.5), 5.5, m), cap((x, 16, 6), (x, 42, 6), 4, m), ball((x, 77, 7.5), 4.5, WOOD))]
stander = [prism('board', [(-7, crown), (7, crown), (7, crown+.4), (-7, crown+.4)], 41, 55, OSB2)]+[cap((x, 48, crown), (x, 48, crown+31), 2.6, MAN) for x in (-4, 4)]+[cap((0, 48, crown+31), (0, 48, crown+54), 6, RED), ball((0, 48, crown+62), 4.5, WOOD)]+[cap((s*7, 48, crown+52), (s*10, 48, crown+30), 1.8, RED) for s in (-1, 1)]
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.003)); G = bpy.context.object; G.data.materials.append(mat('ground', (.78,.82,.87)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62,.74,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.6; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
def look(a, b, lens=45): cam.lens = lens; co.location = Vector(a)*K; co.rotation_euler = ((Vector(b)-Vector(a))*K).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
ALL = form+blocks+ends+doors+full+sum(stages, [])+cutaway+berms+sleeper+stander
def up(z): [setattr(o, 'location', (0, 0, z*K)) for o in form]
def show(*g):
    for o in ALL: o.hide_render = True
    for q in g:
        for o in q: o.hide_render = False
if MODE == 'stills':
    sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    def shot(n): sc.render.filepath = f'{R}/pics/{n}.png'; bpy.ops.render.render(write_still=True)
    A = (-150, -175, 105); T = (0, 45, 22)
    up(3); show(legs, blocks); look(A, T, 50); shot('1_frames')
    show(form, blocks, ends); look(A, T, 45); shot('2_form')
    show(form, blocks, ends, full); look((-200, -215, 135), T, 45); shot('3_snow_on')
    up(0); show(form, ends, full, doors, stander, berms); look((-250, -270, 140), (0, 45, 44), 45); shot('4_stand_test'); show(form, ends, full, doors, berms); look((-215, -230, 120), (0, 40, 25), 45); shot('6_finished')
    show(cutaway, [o for o in form if o.data.vertices[0].co.x < 0 or o.name.startswith('tie')], sleeper); look((200, -110, 95), (-8, 48, 24), 46); shot('5_inside')
else:
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.fps = 24; f = 1
    def vis(g, fr, on): [(setattr(o, 'hide_render', not on), o.keyframe_insert('hide_render', frame=fr)) for o in g]
    def fall(g, fr, base, dz=60, n=14): [(setattr(o, 'location', (0, 0, (base+dz)*K)), o.keyframe_insert('location', frame=fr), setattr(o, 'location', (0, 0, base*K)), o.keyframe_insert('location', frame=fr+n)) for o in g]
    vis(ALL, 1, False); vis(blocks, 6, True); f = 16
    for i in range(4): vis(legs[3*i:3*i+3], f, True); fall(legs[3*i:3*i+3], f, 3); f += 12
    for p in panels: vis([p], f, True); fall([p], f, 3); f += 8
    f += 8; vis(ends, f, True); fall(ends, f, 0); f += 26
    prev = None
    for g in stages+[full]:
        vis(g, f, True)
        if prev: vis(prev, f, False)
        prev = g; f += 20
    f += 16
    for q in (1, 0):                                   # pull one layer of blocks, the form drops 1.5 in
        g = [o for o in blocks if o.name.startswith(f'block{q}')]; vis(g, f, False)
        for o in form: o.location = (0, 0, 1.5*(q+1)*K); o.keyframe_insert('location', frame=f); o.location = (0, 0, 1.5*q*K); o.keyframe_insert('location', frame=f+4)
        f += 26
    vis(stander, f, True); f += 56; vis(stander, f, False); vis(doors, f, True); f += 20; vis(berms, f, True); f += 50; sc.frame_end = f
    for fr, a, b, l in ((1, (-150, -175, 105), (0, 45, 22), 48), (120, (-150, -175, 105), (0, 45, 22), 48), (190, (-190, -215, 115), (0, 45, 30), 46), (f, (-250, -270, 140), (0, 45, 44), 45)):
        look(a, b, l); co.keyframe_insert('location', frame=fr); co.keyframe_insert('rotation_euler', frame=fr); cam.keyframe_insert('lens', frame=fr)
    os.makedirs(R+'/out/frames', exist_ok=True); [os.remove(f'{R}/out/frames/{x}') for x in os.listdir(R+'/out/frames')]; sc.render.filepath = R+'/out/frames/f_'; bpy.ops.render.render(animation=True); print('frames', f)
