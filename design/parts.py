"""Every laser-cut part, as flat outlines plus its place in 3D. Units: inches.
Part(name, material, polygon, qty, note). MESH() returns solid pieces in assembly coordinates for checks and pictures.
Measure your sheets first: change PLY and HB below, rerun design/cutfiles.py, and the slots follow."""
import numpy as np, trimesh
from collections import namedtuple
from shapely.geometry import Polygon, box, Point, LineString
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
from igloo import *

PLY, HB = 0.205, 0.115        # sheet thickness: 1/5 in underlayment plywood (measure it) and 1/8 in tempered hardboard (0.115 per Home Depot)
CLR = 0.012                   # slot clearance on top of the sheet thickness
RIM, LAP = 1.5, 0.75          # mold collar rim, notch depth in ribs
SLOT, SET = 0.5, 1.25         # notch depth in collars; how far a rib reaches in from the collar edge (it sticks out 0.25)
ZC = (0.6, 4.0, 7.4)          # height of the three collars above the inner face of the block
SW = PLY+CLR
Part = namedtuple('Part', 'name mat poly qty note marks', defaults=[()])
MESHES = {}                   # group -> list of (label, trimesh)

def solid(poly, t, M=np.eye(4)):
    """Extrude a flat outline by t (centred on its plane) and move it."""
    m = trimesh.creation.extrude_polygon(poly, t); m.apply_translation([0, 0, -t/2]); m.apply_transform(M); return m
def frame(o, x, y):
    x = np.array(x, float); y = np.array(y, float); x /= np.linalg.norm(x); y -= x*(x@y); y /= np.linalg.norm(y)
    M = np.eye(4); M[:3,0] = x; M[:3,1] = y; M[:3,2] = np.cross(x, y); M[:3,3] = o; return M

# ---------- molds ----------
def unroll_bed(k, th, n=33):
    """Flatten the cone patch of a bed face (straight lines run through the wall) to a flat hardboard outline."""
    h = np.pi/N[k]; ps = np.linspace(-h, h, n)
    P = lambda p, d: np.array([*local(k, p, th, d), d]); A = [P(p, 0) for p in ps]; B = [P(p, T) for p in ps]
    a = [np.zeros(2)]; b = [np.array([0, np.linalg.norm(B[0]-A[0])])]; L = np.linalg.norm
    def third(p, q, rp, rq):                                  # point at distance rp from p and rq from q, on the right of p->q
        d = L(q-p); x = (rp*rp-rq*rq+d*d)/(2*d); y = np.sqrt(max(rp*rp-x*x, 0)); e = (q-p)/d; return p+x*e+y*np.array([e[1], -e[0]])
    for i in range(1, n):
        a.append(third(a[-1], b[-1], L(A[i]-A[i-1]), L(A[i]-B[i-1])))
        b.append(left(b[-1], a[-1], L(B[i]-B[i-1]), L(B[i]-A[i])))
    pts = np.array(a+b[::-1]); c = pts-pts.mean(0); u = np.array(a[-1])-np.array(a[0]); ang = -np.arctan2(u[1], u[0])
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); return Polygon(c@R.T)
def left(p, q, rp, rq):
    d = np.linalg.norm(q-p); x = (rp*rp-rq*rq+d*d)/(2*d); y = np.sqrt(max(rp*rp-x*x, 0)); e = (q-p)/d; return p+x*e+y*np.array([-e[1], e[0]])

def side_panel(k):
    """Flat side of the block (a vertical plane through the dome axis). Trimmed to sit between the two bed panels."""
    h = np.pi/N[k]; lo, hi, _ = course_angles(k); P = lambda th, d: np.array([*local(k, h, th, d), d])
    A, B, C, D = P(lo, 0), P(hi, 0), P(hi, T), P(lo, T); M = frame(A, B-A, D-A); q = (np.linalg.inv(M)@np.column_stack([np.array([A, B, C, D]), np.ones(4)]).T)[:2].T
    trim = HB+.02; poly = Polygon(q)
    for (p, r) in ((q[0], q[3]), (q[1], q[2])): poly = poly.difference(LineString([p-(r-p), r+(r-p)]).buffer(trim, cap_style=2))
    if poly.geom_type != 'Polygon': poly = max(poly.geoms, key=lambda g: g.area)
    return poly, M

def mold(k):
    parts, ms = [], []; big = section(k, ZC[2]+PLY/2)
    x0, y0, x1, y1 = big[:,0].min()-RIM, big[:,1].min()-RIM, big[:,0].max()+RIM, big[:,1].max()+RIM
    X = [x0+.14*(x1-x0), (x0+x1)/2, x1-.14*(x1-x0)]; Y = [y0+.25*(y1-y0), y1-.25*(y1-y0)]
    slots = [(x, y0, 'b') for x in X]+[(x, y1, 't') for x in X]+[(x0, y, 'l') for y in Y]+[(x1, y, 'r') for y in Y]
    for i, z in enumerate(ZC):
        p = box(x0, y0, x1, y1).difference(Polygon(section(k, z+PLY/2)))
        for x, y, s in slots:
            p = p.difference(box(x-SW/2, y-SLOT-.01, x+SW/2, y+SLOT+.01) if s in 'bt' else box(x-SLOT-.01, y-SW/2, x+SLOT+.01, y+SW/2))
        parts.append(Part(f'M{k+1} collar {"ABC"[i]}', 'ply', p, 1, f'mold for course {k+1}; A = narrow end (inside face), C = wide end'))
        M = np.eye(4); M[2,3] = z; ms.append((f'collar {"ABC"[i]}', solid(p, PLY, M)))
    rib = box(0, 0, RIM, T)
    for z in ZC: rib = rib.difference(box(-.1, z-SW/2, LAP+.01, z+SW/2))      # notch opens toward the collar
    parts.append(Part('rib', 'ply', rib, len(slots), 'same for every mold'))
    for x, y, s in slots:
        o, d = {'b': ((x, y+SET, 0), (0, -1, 0)), 't': ((x, y-SET, 0), (0, 1, 0)), 'l': ((x+SET, y, 0), (-1, 0, 0)), 'r': ((x-SET, y, 0), (1, 0, 0))}[s]
        # rib sits with its notched edge pointing inward: rib x=0 is the inner edge
        ms.append(('rib', solid(rib, PLY, frame(o, d, (0, 0, 1)))))
    lo, hi, _ = course_angles(k); h = np.pi/N[k]
    for th, nm in ((lo, 'lower bed'), (hi, 'upper bed')):
        parts.append(Part(f'M{k+1} liner {nm}', 'hb', unroll_bed(k, th), 1, 'bends to the curve of the collars; smooth side in'))
        ps = np.linspace(-h, h, 13); sgn = 1 if nm[0] == 'l' else -1; V = []; F = []
        for d in (0, T):
            for p in ps:
                u, v = local(k, p, th, d); V += [(u, v, d), (u, v+sgn*HB, d)]
        n2 = len(ps)*2; quad = lambda a, b, c, e: [(a, b, c), (a, c, e)]
        for i in range(len(ps)-1):
            a = 2*i; F += quad(a, a+2, a+3, a+1)+quad(n2+a, n2+a+1, n2+a+3, n2+a+2)+quad(a, n2+a, n2+a+2, a+2)+quad(a+1, a+3, n2+a+3, n2+a+1)
        e = n2-2; F += quad(0, 1, n2+1, n2)+quad(e, n2+e, n2+e+1, e+1)
        m = trimesh.Trimesh(np.array(V), np.array(F), process=True); trimesh.repair.fix_normals(m); ms.append((f'liner {nm}', m))
    sp, M = side_panel(k); parts.append(Part(f'M{k+1} liner side', 'hb', sp, 2, 'one as drawn, one flipped'))
    inward = np.eye(4); s = M.copy(); nrm = M[:3,2]; s[:3,3] += nrm*(HB/2+.002)*(-1 if nrm[0] > 0 else 1); a = solid(sp, HB, s); ms.append(('liner side', a))
    b = a.copy(); b.apply_transform(np.diag([-1., 1, 1, 1])); trimesh.repair.fix_normals(b); ms.append(('liner side', b))
    MESHES[f'mold{k+1}'] = ms; return parts

# ---------- door liner (stays in the wall) and hatch ----------
DEEP = T+COLLAR; ZD = (.6, DEEP/2, DEEP-.6); RD = DOOR_W/2-HB; FW = 1.5
def door():
    out = Point(0, DOOR_SPRING).buffer(RD, 64).union(box(-RD, 0, RD, DOOR_SPRING)); out = out.intersection(box(-30, 0, 30, 40))
    inn = Point(0, DOOR_SPRING).buffer(RD-FW, 64).union(box(-RD+FW, -1, RD-FW, DOOR_SPRING))
    ring = out.difference(inn); ms = []; joint = DEEP and np.degrees((( 2*DOOR_SPRING+np.pi*(DOOR_W/2-HB/2))/3-DOOR_SPRING)/(DOOR_W/2-HB/2))
    ang = [joint, 180-joint]; legs = (1.5, 6.8); S_ = []
    for s in (-1, 1):
        for y in legs: S_.append((np.array([s*(RD-FW), y]), np.array([s, 0.])))
    for a in ang:
        d = np.array([np.cos(rad(a)), np.sin(rad(a))]); S_.append((np.array([0, DOOR_SPRING])+d*(RD-FW), d))
    for p, d in S_:                                           # stringer slots, open to the inside
        n = np.array([-d[1], d[0]])*SW/2; a, b = p-d*.3, p+d*(LAP+.01); ring = ring.difference(Polygon([a-n, b-n, b+n, a+n]))
    half = ring.intersection(box(0.005, DOOR_SPRING+.005, 40, 60)); leg = ring.intersection(box(0.005, -1, 40, DOOR_SPRING-.005)); knee = out.difference(inn).intersection(box(0, 8.0, 40, 14.0)); splice = out.difference(Point(0, DOOR_SPRING).buffer(RD-FW, 64)).intersection(box(-3, DOOR_SPRING, 3, 60))
    st = box(0, 0, FW, DEEP)
    for z in ZD: st = st.difference(box(LAP-.01, z-SW/2, FW+.1, z+SW/2))
    skinL = (2*DOOR_SPRING+np.pi*(DOOR_W/2-HB/2))/3
    # world: door axis = +x, frames in the y-z plane. Liner runs from x = 42 (inside) to x = 42+DEEP
    x0 = RM-E; W = lambda x: frame((x, 0, 0), (0, 1, 0), (0, 0, 1))
    for z in ZD:
        dz = (PLY+.002)*(1 if z < DEEP-1 else -1)
        for q, nm in ((half, 'door arc'), (leg, 'door leg'), (knee, 'door knee plate')):
            for m_ in (q, Polygon([(-x, y) for x, y in q.exterior.coords])): ms.append((nm, solid(m_, PLY, W(x0+z+(dz if nm[5] == 'k' else 0)))))
        ms.append(('door splice', solid(splice, PLY, W(x0+z+(PLY+.002)*(1 if z < DEEP-1 else -1)))))
    for p, d in S_:
        M = frame((x0, p[0], p[1]), (0, d[0], d[1]), (1, 0, 0)); ms.append(('door stringer', solid(st, PLY, M)))
    r = DOOR_W/2; skin = Point(0, DOOR_SPRING).buffer(r, 64).union(box(-r, 0, r, DOOR_SPRING)).intersection(box(-30, 0, 30, 40)); hole = Point(0, DOOR_SPRING).buffer(RD+.004, 64).union(box(-RD-.004, -1, RD+.004, DOOR_SPRING))
    ms.append(('door skin', solid(skin.difference(hole), DEEP, W(x0+DEEP/2))))
    MESHES['door'] = ms
    return [Part('door arc', 'ply', half, 6, '3 arches, each 2 arcs + 2 legs; flip every second one'), Part('door leg', 'ply', leg, 6, 'butts to the arc'), Part('door knee plate', 'ply', knee, 6, 'glue and screw across each leg-to-arc joint'), Part('door splice', 'ply', splice, 3, 'screw across the joint at the top of each arch'),
            Part('door stringer', 'ply', st, len(S_), 'half-laps into the 3 arches'), Part('door skin', 'hb', box(0, 0, skinL, DEEP), 3, 'end to end round the outside of the arches')]

# ---------- skylight ----------
def skylight():
    r = Point(0, 0).buffer(7.5, 64).difference(Point(0, 0).buffer(4.4, 64)); holes = unary_union([Point(4.85*np.cos(a), 4.85*np.sin(a)).buffer(.085, 8) for a in np.arange(8)*np.pi/4+np.pi/8])
    half = r.difference(holes).intersection(box(.01, -20, 20, 20)); v = unary_union([Point(2.9*np.cos(a), 2.9*np.sin(a)).buffer(.8, 32) for a in np.arange(5)*2*np.pi/5])
    disc = Point(0, 0).buffer(5.25, 64).difference(holes).difference(v); cap = Point(0, 0).buffer(6.0, 64).difference(holes); tie = box(0, 0, 4, 1.4)
    z = (RM+T)*np.sin(rad(72))+PLY/2; M = lambda dz: np.array([[1,0,0,0],[0,1,0,0],[0,0,1,z+dz],[0,0,0,1.]])
    MESHES['skylight'] = [('ring', solid(half, PLY, M(0))), ('ring', solid(rotate(half, 180, origin=(0, 0)), PLY, M(0))), ('acrylic disc', solid(disc, .093, M(PLY/2+.05))), ('rain cap', solid(cap, PLY, M(PLY/2+.1+1.5+PLY/2)))]
    return [Part('skylight half ring', 'ply', half, 2, 'sits on the snow round the top hole'), Part('ring tie', 'ply', tie, 2, 'screw under the two ring joints'), Part('skylight disc', 'acr', disc, 1, 'five 1.6 in vent holes'),
            Part('rain cap', 'ply', cap, 1, 'on four 1.5 in offcuts of furring strip, open all round')]

# ---------- placing jig, props, cleats, test gear ----------
def tools():
    bolt = lambda x, y, r=.13: Point(x, y).buffer(r, 16)
    arm = box(-1.25, -1.25, 15.25, 1.25).difference(unary_union([bolt(0, 0), bolt(14, 0), bolt(14, .8, .085), bolt(14, -.8, .085), bolt(12, .8, .085), bolt(12, -.8, .085)]))
    puck = Point(0, 0).buffer(3, 48).difference(unary_union([bolt(0, 0)]+[bolt(2.3*np.cos(a), 2.3*np.sin(a), .13) for a in np.arange(4)*np.pi/2]))
    prot = Point(0, 0).buffer(5.2, 64).intersection(box(-6, -1, 6, 6)).difference(bolt(0, 0))
    marks = tuple((np.array([[3.4*np.cos(rad(a)), 3.4*np.sin(rad(a))], [5.0*np.cos(rad(a)), 5.0*np.sin(rad(a))]]), str(i+1)) for i, a in enumerate((6, 18, 30, 42, 54, 66)))
    head = box(-5.2, 0, 5.2, 3).difference(unary_union([bolt(-.4, 1, .085), bolt(.4, 2, .085)])); 
    pad = box(0, 0, 4, 4).difference(unary_union([box(1.6-.375-SW+.55-.1, 1, 1.6-.375+.55-.1, 3), box(2.425, 1, 2.425+SW, 3)]))
    fin = Polygon([(0, 0), (3, 0), (3, 2.6), (1.9, 3.6), (1.1, 3.6), (0, 2.6)]).union(box(.51, -PLY, 2.49, .1)).difference(bolt(1.5, 2.4))
    teeth = [(0, 0)]+[q for i in range(6) for q in ((i*.5+.25, -.45), ((i+1)*.5, 0))]+[(3, 1.7)]+[q for i in range(6) for q in ((3-i*.5-.25, 2.15), (3-(i+1)*.5, 1.7))]
    cl = Polygon(teeth)
    P = [Part('jig arm', 'ply', arm, 1, 'turns on the centre bolt; holes exactly 14 in apart'), Part('jig centre plate', 'ply', puck, 1, 'spike to the ground at the dome centre'),
         Part('jig protractor', 'ply', prot, 1, 'engraved course angles', marks), Part('jig head', 'ply', head, 1, 'screw square across the far end of the 1x2'),
         Part('prop pad', 'ply', pad, 12, 'presses on the block'), Part('prop fin', 'ply', fin, 24, 'two per pad, 1x2 bolts between them'), Part('cleat', 'ply', cl, 52, 'half in each bed: two per block in courses 4 and 5, one per block in course 6'),
         Part('test mold side narrow', 'ply', box(0, 0, 5, 10), 2, '5 x 5 x 10 in test pillar'), Part('test mold side wide', 'ply', box(0, 0, 5+2*PLY, 10), 2, 'held by the two bands, no glue'),
         Part('test mold band', 'ply', box(0, 0, 8.4, 8.4).difference(box(1.5-.02, 1.5-.02, 1.5+5+2*PLY+.03, 1.5+5+2*PLY+.03)), 2, 'slides off to free the pillar'),
         Part('load tray', 'ply', box(0, 0, 13, 9).difference(unary_union([bolt(x, y, .25) for x in (1, 12) for y in (1, 8)])), 2, 'hangs under each end of the test beam; screw two furring battens under it'),
         Part('load pad', 'ply', box(0, 0, 11, 4.5), 4, 'glue in pairs; under the test beam'), Part('fit gauge', 'ply', box(0, 0, 5, 1.6).difference(unary_union([box(.4+i*.7, .8, .4+i*.7+w, 1.7) for i, w in enumerate((.195, .205, .215, .225, .235, .245))])), 1, 'cut first: pick the slot that slides on snugly')]
    fr = [(1.6-.375+.45-SW/2), 2.425+SW/2]; ms = [('prop pad', solid(pad, PLY))]
    for x in fr: ms.append(('prop fin', solid(fin, PLY, frame((x, .5, PLY/2), (0, 1, 0), (0, 0, 1)))))
    MESHES['prop'] = ms
    a, b = 5, 5+2*PLY; ms = []
    for s in (-1, 1):
        ms.append(('test side', solid(box(-2.5, 0, 2.5, 10), PLY, frame((0, s*(2.5+PLY/2+.001), 0), (1, 0, 0), (0, 0, 1)))))
        ms.append(('test side', solid(box(-b/2, 0, b/2, 10), PLY, frame((s*(2.5+PLY/2+.001), 0, 0), (0, 1, 0), (0, 0, 1)))))
    MESHES['testmold_raw'] = ms
    return P

def all_parts():
    P = [p for k in range(6) for p in mold(k)]+door()+skylight()+tools(); out = {}
    for p in P:
        out[p.name] = p._replace(qty=p.qty+out[p.name].qty) if p.name in out else p
    return list(out.values())

if __name__ == '__main__':
    for p in all_parts():
        b = p.poly.bounds; print(f'{p.name:24s} {p.mat:4s} x{p.qty:<3d} {b[2]-b[0]:5.2f} x {b[3]-b[1]:5.2f}  {p.poly.geom_type} valid={p.poly.is_valid}')
