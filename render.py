"""Pictures and video of the build. Run: blender -b -P render.py -- stills   (or: -- anim, or: -- check for a quick look). Inches; 1 scene unit = 10 in."""
import bpy, sys, os, math, json
from mathutils import Vector, noise
R = os.path.dirname(os.path.abspath(__file__)); K = .1; MODE = sys.argv[-1]; os.makedirs(R+'/pics', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
LEG, W, L, CROWN, BASE, DROP, FOOT = 44., 23., 80., 10., 20., 3., 1.83; C6 = W/LEG; S6 = math.sqrt(1-C6**2); TOP = LEG*S6; APEX = TOP+FOOT+DROP; H = APEX+CROWN; YF = (0., 25.7, 51.3, 77.)
OW, OH = 20., 32.                          # door opening: half width, height
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; return m
SNOW, OSB, OSB2, WOOD, RED, BLUE, MAN, STEEL, CUTC, INK, PLA, PLB = [mat(n, c) for n, c in dict(snow=(.84,.9,.97), osb=(.75,.54,.29), osb2=(.62,.42,.2), wood=(.86,.7,.45), red=(.8,.12,.08), blue=(.15,.4,.75), man=(.12,.3,.5), steel=(.06,.06,.08), cut=(.9,.05,.03), ink=(.05,.05,.07), pa=(.1,.45,.95), pb=(.05,.75,.75)).items()]
def prism(name, poly, y0, y1, m):
    """Outline in x-z pushed from y0 to y1."""
    n = len(poly); V = [(x*K, y*K, z*K) for y in (y0, y1) for x, z in poly]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
def home(o): o['home'] = tuple(o.location); return o
def cap(a, b, r, m):
    a, b = Vector(a)*K, Vector(b)*K; bpy.ops.mesh.primitive_cylinder_add(radius=r*K, depth=(b-a).length, location=(a+b)/2); o = bpy.context.object; o.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); return home(o)
def ball(c, r, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r*K, location=Vector(c)*K, segments=24, ring_count=12); o = bpy.context.object; o.data.materials.append(m); return home(o)
def rod(p, d, r=.55, n=1.1): p, d = Vector(p), Vector(d).normalized(); return cap(p, p+d*n, r, STEEL)
def slab(s, a, b, t0, t1):
    """Strip along a leg: side s, a..b down from the peak, t0..t1 inward from the outer edge."""
    P = lambda d, t: (s*(d*C6-t*S6), TOP+FOOT-d*S6-t*C6); return [P(a, t0), P(b, t0), P(b, t1), P(a, t1)]
# ---- the form ----
legs, panels, blocks = [], [], []
for i, y in enumerate(YF):
    for j, s in enumerate((-1, 1)):
        legs.append(prism('leg', slab(s, 0, LEG, 0, 3.5), y+1.5*j, y+1.5*j+1.5, WOOD))
        for q in (0, 1): blocks.append(prism(f'block{q}', [(s*20.7-2.5, 1.5*q), (s*20.7+2.5, 1.5*q), (s*20.7+2.5, 1.5*q+1.5), (s*20.7-2.5, 1.5*q+1.5)], y-1+(i == 0)*1, y+2.5, RED))
    t = y+3 if i < 3 else y-.75; legs.append(prism('tie', [(-21, .2), (21, .2), (21, 2.7), (-21, 2.7)], t, t+.75, WOOD))
panels = [prism('panel', slab(s, 0, LEG, -.44, 0), 0, L, OSB if s < 0 else OSB2) for s in (-1, 1)]; form = legs+panels
def onleg(s, d, y): return (s*(d*C6+.44*S6), y, TOP+FOOT-d*S6+.44*C6)
pscrews = [rod(onleg(s, d, y+1.5*(s > 0)+.75), (s*S6, 0, C6)) for s in (-1, 1) for y in YF for d in (4, 13, 22, 31, 40)]
ends = [prism('end', [(-48, 0), (-OW, 0), (0, OH), (OW, 0), (48, 0), (48, 48), (-48, 48)], y, y+.44, OSB) for y in (-.5, L+.06)]
escrews = [rod((s*(d*C6-1.75*S6), -.5, TOP+FOOT+3-d*S6-1.75*C6), (0, -1, 0)) for s in (-1, 1) for d in (7, 14, 21, 28, 35, 41)]
DT = 25.; dw = OW*(1-DT/OH); DOOR = [(-OW, 0), (OW, 0), (dw, DT), (-dw, DT)]
doors = [q for y, d in ((-.5, -1), (L+.5, 1)) for q in (prism('door', [(x, z+1.5) for x, z in DOOR], y+d*.5-.22, y+d*.5+.22, OSB2), prism('dstrip', [(-17, 11), (17, 11), (17, 13.5), (-17, 13.5)], y+d*1.1-.37, y+d*1.1+.37, WOOD))]
film = [prism('film', slab(s, -.6, LEG+4, -.44-.45*(j+1), -.44-.45*j-.08), -.4, L+.4, m) for s in (-1, 1) for j, m in enumerate((PLA, PLB))]
# ---- the snow ----
def cutside(s, g=1.5): return prism('cut', [(s*x, z) for x, z in [(W+g, 0), (W+g, FOOT+DROP), (0, APEX+g*1.9), (0, H), (7, H), (W+BASE, 0)]], 0, L, SNOW)
cut = [cutside(1), cutside(-1)]
def field(name, xs, ys, z, m):
    V = [(x*K, y*K, max(z(x, y), -.2)*K) for y in ys for x in xs]; n = len(xs); F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m); return o
lump = lambda x, y, a=1.: a*noise.noise(Vector((x*.13, y*.13, 3.)))+.5*a*noise.noise(Vector((x*.35, y*.35, 7.)))
def pile(level): return field('pile', [-50+i*1.5 for i in range(68)], [L*j/52 for j in range(53)], lambda x, y: min(H, (W+BASE-abs(x))*H/(W+BASE-7), level, 49.5+.8*min(y, L-y))+lump(x, y, 1.1)-(3 if abs(x) > W+BASE+1 else 0), SNOW)
levels = [pile(h) for h in (6, 11, 16, 21, 26, 31, 36, 41, 46, 99)]; full = [levels[-1]]
heap = [field('heap', [-44+i*1.6 for i in range(56)], [-70+j*1.6 for j in range(31)], lambda x, q: 25*math.exp(-(x/25)**4)*math.exp(-((q+46)/9.)**2)-1+lump(x, q, 1.6), SNOW)]
shovel = [prism('shovel', [(-5, 0), (5, 0), (5, 1), (-5, 1)], -7, 7, RED), cap((0, 6, 1), (0, 44, 26), .8, WOOD), field('load', [-5+i for i in range(11)], [-7+i for i in range(15)], lambda x, y: 1+4*math.cos(x*.3)*math.cos(y*.21)+lump(x*3, y*3, .6), SNOW)]
sleeper = [prism('mat', [(-12, .1), (12, .1), (12, 3), (-12, 3)], 4, 76, BLUE), cap((0, 32, 7.5), (0, 60, 7.5), 5.5, RED), cap((0, 8, 6), (0, 34, 6), 4, RED), ball((0, 68, 7.5), 4.5, WOOD)]
M = L/2; stander = [prism('board', [(-7, H), (7, H), (7, H+.4), (-7, H+.4)], M-7, M+7, OSB2)]+[cap((x, M, H), (x, M, H+31), 2.6, MAN) for x in (-4, 4)]+[cap((0, M, H+31), (0, M, H+54), 6, RED), ball((0, M, H+62), 4.5, WOOD)]+[cap((s*7, M, H+52), (s*10, M, H+30), 1.8, RED) for s in (-1, 1)]
# ---- workshop pieces lying on the floor (x right, y away from the camera) ----
shop = []
def flat(poly, z0, z1, m):
    o = prism('flat', poly, 0, 1, m)
    for v in o.data.vertices: x, y, z = v.co; v.co = (x, z, (z0 if y < .5*K else z1)*K)
    o.data.update(); shop.append(o); return o
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def text(t, x, y, z=.6, size=5.):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size*K; c.align_x = c.align_y = 'CENTER'; o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); c.materials.append(INK); o.visible_shadow = False; o.location = (x*K, y*K, z*K); shop.append(home(o)); return o
def line(a, b, z=.9): o = cap((*a, z), (*b, z), .35, CUTC); shop.append(o); return o
def pin(x, y, z): o = rod((x, y, z), (0, 0, 1), .7, .8); shop.append(o); return o
r1 = [flat(rect(-48, -20, 32, 24), 0, .44, OSB), text('ROOF HALF\n80 x 44 in', -8, 2, .6, 6)]; r2 = [flat(rect(32, -20, 48, 24), 0, .44, OSB2)]; r3 = [flat(rect(-48, -24, 48, -20), 0, .44, OSB2)]; rl = [line((32, -26), (32, 26)), line((-50, -20), (50, -20))]
e1 = [flat([(-48, 0), (-OW, 0), (0, OH), (OW, 0), (48, 0), (48, 48), (-48, 48)], 0, .44, OSB), text('END BOARD (a whole 96 x 48 in sheet)', 0, 41, .6, 4.5)]; e2 = [flat([(-OW, 0), (OW, 0), (0, OH)], 0, .44, OSB2)]; el = [line((-OW, 0), (0, OH)), line((OW, 0), (0, OH))]; et = [text('40 in wide', 0, -5, .6, 4), text('32 in tall', 0, 12, .6, 4)]
d1 = [flat(DOOR, 0, .44, OSB2)]; d2 = [flat([(-dw, DT), (dw, DT), (0, OH)], 0, .44, OSB2)]; dl = [line((-7, DT), (7, DT))]; ds = [flat(rect(-17, 9.5, 17, 12), .45, 1.2, WOOD)]; dp = [pin(x, 10.75, 1.2) for x in (-10, -4, 4, 10)]
b1 = [flat(rect(-48, 6, -4, 9.5), 0, 1.5, WOOD), text('LEG 44 in', -26, 2, .6, 4)]; b2 = [flat(rect(-4, 6, 40, 9.5), 0, 1.5, WOOD), text('LEG 44 in', 18, 2, .6, 4)]; b3 = [flat(rect(40, 6, 48, 9.5), 0, 1.5, WOOD)]; bl = [line((-4, 4), (-4, 11.5), 1.9), line((40, 4), (40, 11.5), 1.9)]
b4 = [flat(rect(-44.5+5.6*i, -18, -39.5+5.6*i, -14.5), 0, 1.5, RED) for i in range(16)]; b5 = [text('16 SPACERS, 5 in each', 0, -23, .6, 4)]
dz = 18-TOP; P2 = lambda q: [(x, z-FOOT+dz) for x, z in q]
fl = [flat(P2(slab(-1, 0, LEG, 0, 3.5)), 0, 1.5, WOOD)]; fr_ = [flat(P2(slab(1, 0, LEG, 0, 3.5)), 1.5, 3, WOOD)]; ty = dz-FOOT; ti = [flat(rect(-21, ty+.2, 21, ty+2.7), 2.3, 3.05, WOOD)]; ti[0].rotation_euler = (0, -math.atan(1.5/40), 0)
cy = 18-3.5/C6/2; fx = [pin(x, cy+y, 3) for x, y in ((0, 1.5), (0, -1.5), (-1, 0), (1, 0))]; tx = [pin(s*x, ty+1.45, 2.4 if s < 0 else 3.9) for s in (-1, 1) for x in (18.2, 19.4, 20.5)]; fd = [text('46 in, outer corner to outer corner', 0, ty-5, .6, 3.6)]

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.003)); G = bpy.context.object; G.data.materials.append(mat('ground', (.78,.82,.87)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62,.74,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.6; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
def look(a, b, lens=45): cam.lens = lens; co.location = Vector(a)*K; co.rotation_euler = ((Vector(b)-Vector(a))*K).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; sc.view_settings.view_transform = 'Standard'
ALL = shop+form+pscrews+blocks+ends+escrews+doors+film+cut+levels+heap+shovel+sleeper+stander
halfcut = [cut[1]]+[panels[0]]+[o for i, o in enumerate(legs) if i % 3 != 1]
if MODE == 'stills':
    sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    def shot(n, *g):
        for o in ALL: o.hide_render = True
        for q in g:
            for o in q: o.hide_render = False
        sc.render.filepath = f'{R}/pics/{n}.png'; bpy.ops.render.render(write_still=True)
    def up(z): [setattr(o, 'location', Vector(o.get('home', (0, 0, 0)))+Vector((0, 0, z*K))) for o in form+pscrews+film]
    A, T = (-150, -165, 100), (0, 36, 20); up(3)
    look(A, T, 52); shot('1_frames', legs, blocks); look(A, T, 45); shot('2_form', form, blocks, ends, escrews, film)
    look((-165, -180, 115), T, 45); shot('3_snow_on', form, blocks, ends, full)
    look((0, -190, 34), (0, 0, 26), 50); shot('4_before_lowering', form, blocks, film, cut); [setattr(o, 'location', Vector(o.get('home', (0, 0, 0)))) for o in form]; shot('5_after_lowering', form, film, cut)
    look((-225, -245, 120), (0, 38, 44), 45); shot('6_stand_test', form, ends, full, stander)
    look((175, -90, 85), (-6, 40, 20), 46); shot('7_inside', halfcut, sleeper)
    look((-185, -225, 105), (0, 20, 20), 45); shot('8_finished', form, ends, full, doors, heap)
else:
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.fps = 24; f = 1; caps = []; O = (0, 0, 0); U = (0, 0, 3)
    def vis(g, on=True, at=None): [(setattr(o, 'hide_render', not on), o.keyframe_insert('hide_render', frame=at or f)) for o in g]
    def move(g, n, a, b, at=None):
        for o in g:
            h = Vector(o.get('home', O))
            for t, p in ((at or f, a), ((at or f)+n, b)): o.location = h+Vector(p)*K; o.keyframe_insert('location', frame=t)
    def view(a, b, l=45): look(a, b, l); [q.keyframe_insert(c, frame=f) for q, c in ((co, 'location'), (co, 'rotation_euler'), (cam, 'lens'))]
    say = lambda t: caps.append((f, t)); red = lambda q: [o for o in blocks if o.name.startswith(f'block{q}')]
    vis(ALL, False); shopview = ((0, -80, 160), (0, 2, 0), 42)
    # workshop
    view(*shopview); say('CUT 2 OSB sheets like this. Each gives one half of the roof.'); vis(r1+r2+r3); vis(rl, at=f+20); f += 44; vis(rl, False); move(r1, 10, O, (-2, 2, 0)); move(r2, 10, O, (6, 2, 0)); move(r3, 10, O, (0, -5, 0)); f += 52; vis(r1+r2+r3, False)
    view((0, -100, 165), (0, 4, 0), 42); say('DOORS: take 2 whole sheets. Saw a triangle out of the bottom edge of each.'); vis(e1+e2+et); vis(el, at=f+24); f += 72; vis(el+et, False)
    say('The sheet is an end wall. The triangle you sawed out is its door.'); move(e2, 20, O, (0, -42, 0)); f += 66
    vis(e2, False); vis(d1+d2+dl); D = (0, -42, 0); [move(g, 1, D, D) for g in (d1, d2, dl)]; say('Saw 7 in off the tip of the door. That gap lets fresh air in.'); f += 28; vis(dl, False); move(d2, 12, D, (22, -30, 0)); f += 44
    say('Screw a 34 in strip across it (four 1-1/4 in screws), so it cannot fall inward.'); vis(ds); move(ds, 12, (0, -42, 20), D); f += 20; vis(dp); move(dp, 10, (0, -42, 14), D); f += 64; vis(e1+d1+d2+ds+dp, False)
    view((0, -72, 118), (0, -3, 0), 42); say('Saw four 2x4s into 8 legs. Saw a fifth into 16 spacers.'); vis(b1+b2+b3+b4+b5); vis(bl, at=f+12); f += 36; vis(bl, False); move(b1, 10, O, (-2, 0, 0)); move(b3, 10, O, (3, 0, 0)); f += 60; vis(b1+b2+b3+b4+b5, False)
    view((0, -62, 100), (0, -2, 0), 42); say('FRAME: cross two legs at the top, with the feet 46 in apart.'); vis(fl+fr_+fd); move(fr_, 14, (0, 0, 25), O); f += 56
    say('Put four 2-1/2 in screws through the crossing.'); vis(fx); move(fx, 10, (0, 0, 16), O); f += 50
    say('Screw a 42 in strip across the feet, three 2-1/2 in screws each end. Make 4 frames.'); vis(fd, False); vis(ti); move(ti, 12, (0, 0, 20), O); f += 18; vis(tx); move(tx, 10, (0, 0, 16), O); f += 66; vis(fl+fr_+ti+fx+tx, False)
    # field
    out, mid = (-145, -160, 95), (0, 36, 20)
    view(out, mid, 47); say('1. ON THE FIELD: set out the spacers (shown red), two stacked under each foot.'); vis(blocks); f += 60
    say('2. Stand the 4 frames on the spacers.')
    for i in range(4): vis(legs[3*i:3*i+3]); move(legs[3*i:3*i+3], 12, (0, 0, 50), U); f += 16
    f += 24; say('3. Screw on the two roof halves with 1-1/4 in screws.')
    for p in panels: vis([p]); move([p], 12, (0, 0, 55), U); f += 18
    vis(pscrews); move(pscrews, 8, (0, 0, 14), U); f += 54
    say('4. Lay TWO layers of plastic over the wood. The snow freezes to the plastic, not the wood.')
    vis(pscrews, False, f+12)
    for m in (PLA, PLB): g = [o for o in film if o.data.materials[0] == m]; vis(g); move(g, 16, (0, 0, 45), U); f += 34
    f += 40; say('5. Screw an end wall to each end frame.'); vis(ends); move(ends, 14, (0, 0, 60), O); f += 22; vis(escrews); move(escrews, 8, (0, -14, 0), O); f += 60
    say('6. Shovel snow on and pack it down, layer by layer.'); view((-165, -170, 112), mid, 45); vis(shovel)
    for i, g in enumerate(levels):
        s_ = 1 if i % 2 else -1; h = min(8+5*i, 56); vis([shovel[2]]); move(shovel, 7, (s_*62, 34+6*(i % 4), h), (s_*max(34-3*i, 0), 34+6*(i % 4), h+6)); vis([shovel[2]], False, f+8); vis([g], at=f+8)
        if i: vis([levels[i-1]], False, f+8)
        f += 12
    vis(shovel, False); f += 14; say('7. Leave it for two cold nights. It hardens into one solid piece.'); f += 66
    say('Cut open, seen from the end: the wood is holding the snow up.'); view((0, -190, 34), (0, 0, 24), 48); vis(levels+ends+escrews+pscrews, False); vis(cut); f += 84
    say('8. Unscrew the end walls. From outside, knock out the top spacers with a pole.')
    def knock(q, at):
        for o in red(q): s_ = 1 if sum(v.co.x for v in o.data.vertices) > 0 else -1; move([o], 14, O, (-s_*13, 0, -1.5*q), at); vis([o], False, at+26)
    knock(1, f+30); f += 48; move(form, 5, U, (0, 0, 1.5)); f += 14; say('The wood drops 1.5 in and slides off the plastic.'); f += 60
    say('9. Knock out the bottom spacers. The wood drops again.'); knock(0, f+12); f += 32; move(form, 5, (0, 0, 1.5), O); f += 40
    view((24, -82, 46), (0, 0, 35), 48); say('Now there is a gap. The snow holds itself up, and nothing touches it.'); f += 96
    view((0, -190, 34), (0, 0, 24), 48); say('The wood stays in, 3 in below, as a safety net while you sleep.'); f += 70
    say('10. Test it with nobody inside: stand on the middle.'); view((-225, -245, 120), (0, 38, 44), 45); vis(cut+film, False); vis(full+ends+stander); f += 76
    vis(stander, False); say('11. Lean a door on each end. Leave the gaps open for air.'); view((-165, -215, 95), (0, 8, 20), 45); vis(doors); move(doors, 14, (0, 0, 40), O); f += 60
    say('12. Windbreak: just a heap of shoveled snow in front of the windier end.'); vis(heap+shovel)
    for t, z in ((f, .02), (f+66, 1.)): heap[0].scale = (1, 1, z); heap[0].keyframe_insert('scale', frame=t)
    for i in range(5): move(shovel, 7, (60, -65, 14), (11*(i-2), -65, 28)); vis([shovel[2]]); vis([shovel[2]], False, f+9); f += 13
    vis(shovel, False); f += 40
    say('Done. One person inside, wood still in place.'); vis(levels+ends+doors+heap+form, False); vis(halfcut+sleeper); view((175, -90, 85), (-6, 40, 20), 46); f += 84
    def curves(o): ac = o.animation_data.action; return ac.fcurves if hasattr(ac, 'fcurves') else ac.layers[0].strips[0].channelbags[0].fcurves
    for o in (co, cam):
        for c in curves(o):
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    sc.frame_end = f; os.makedirs(R+'/out/frames', exist_ok=True); [os.remove(f'{R}/out/frames/{x}') for x in os.listdir(R+'/out/frames')]; json.dump(caps, open(R+'/out/captions.json', 'w'))
    if MODE == 'check': sc.frame_step = 24; sc.render.resolution_percentage = 40
    sc.render.filepath = R+'/out/frames/f_'; bpy.ops.render.render(animation=True); print('frames', f)
