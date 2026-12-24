"""Igloo geometry. Units: inches, degrees. Everything else in the repo imports this file.

Shape: a pointed dome. The wall section is an arc of radius RM whose centre sits E inches
past the central axis, so the dome is taller than a hemisphere of the same floor size.
Courses are separated by cones (constant angle TH from that arc centre). Because the beds
are cones, any course can be rotated to any position on the course below and still mate.
"""
import numpy as np
RM = 56.0            # inner arc radius
E = 14.0             # arc centre offset past the axis -> floor radius = RM-E = 42
T = 8.0              # wall thickness
DTH = 12.0           # course angle
N = [16, 16, 14, 12, 10, 8]   # blocks per course, bottom to top
JOINT = 0.25         # slush joint (1/8 per face = mold liner thickness)
RHO = 480.0          # design block density kg/m3
DOOR_W, DOOR_H, DOOR_SPRING = 24.0, 23.0, 11.0
COLLAR, COLLAR_REACH = 6.0, 12.0   # extra snow packed round the doorway outside: thickness, reach from the opening
IN = 0.0254
LB = 0.45359237
rad = np.radians

def course_angles(k):      # k = 0..5
    return DTH*k, DTH*(k+1), DTH*(k+.5)

def d_in():                # distance from arc centre to flat inner face (edges touch RM)
    return RM*np.cos(rad(DTH/2))

def point(k, psi, th, depth, shrink=0.0):
    """Point on course k at azimuth psi (rad), bed angle th (deg), depth from inner face."""
    m = rad(course_angles(k)[2]); t = rad(th); D = d_in()+depth
    r = (D-E*np.cos(m)-E*np.tan(t)*np.sin(m))/(np.cos(psi)*np.cos(m)+np.tan(t)*np.sin(m))
    return r, (r+E)*np.tan(t)          # radius, height

def local(k, psi, th, depth):
    """Block coordinates: u across, v up the face."""
    m = rad(course_angles(k)[2]); r, z = point(k, psi, th, depth)
    return r*np.sin(psi), -(r*np.cos(psi)+E)*np.sin(m)+z*np.cos(m)

def section(k, depth, n=25):
    """Closed outline of block k in the plane `depth` above its inner face."""
    lo, hi, _ = course_angles(k); h = np.pi/N[k]; p = np.linspace(-h, h, n)
    a = np.column_stack(local(k, p, lo, depth)); b = np.column_stack(local(k, p[::-1], hi, depth))
    return np.vstack([a, b])

def phases():
    """Rotate each course so its vertical joints miss the joints below by as much as possible."""
    ph = [np.pi/2/1 - np.pi/2]                 # course 1: a block centred on the door (azimuth 0)
    for k in range(1, 6):
        best = (-1, 0)
        for c in np.linspace(0, 2*np.pi/N[k], 181)[:-1]:
            a = ph[-1]+(np.arange(N[k-1])+.5)*2*np.pi/N[k-1]
            b = c+(np.arange(N[k])+.5)*2*np.pi/N[k]
            d = np.abs((a[:, None]-b[None]+np.pi) % (2*np.pi)-np.pi).min()
            if d > best[0]+1e-9: best = (d, c)
        ph.append(best[1])
    return ph

def block_mesh(k, psi0, gap=JOINT, nu=7, depth=T):
    """Vertices/quads of one block at azimuth psi0 in world coordinates (door toward +x)."""
    lo, hi, _ = course_angles(k); h = np.pi/N[k]; V = []
    rmid = point(k, 0, (lo+hi)/2, depth/2)[0]
    dth = np.degrees(gap/2/(RM+4)); hp = h-gap/2/rmid
    for d in (0, depth):
        for th in (lo+dth, hi-dth):
            for p in np.linspace(-hp, hp, nu):
                r, z = point(k, p, th, d); V.append((r*np.cos(psi0+p), r*np.sin(psi0+p), z))
    g = lambda d, b, i: d*2*nu+b*nu+i
    F = []
    for i in range(nu-1):
        F += [(g(0,0,i),g(0,1,i),g(0,1,i+1),g(0,0,i+1)), (g(1,0,i),g(1,0,i+1),g(1,1,i+1),g(1,1,i)),
              (g(0,0,i),g(0,0,i+1),g(1,0,i+1),g(1,0,i)), (g(0,1,i),g(1,1,i),g(1,1,i+1),g(0,1,i+1))]
    F += [(g(0,0,0),g(1,0,0),g(1,1,0),g(0,1,0)), (g(0,0,nu-1),g(0,1,nu-1),g(1,1,nu-1),g(1,0,nu-1))]
    return np.array(V), F

def volume(V, F):
    v = 0
    for f in F:
        for a, b in ((1, 2), (2, 3)): v += np.dot(V[f[0]], np.cross(V[f[a]], V[f[b]]))/6
    return abs(v)

def in_door(y, z):
    """Arched doorway: straight sides to DOOR_SPRING, then an ellipse to DOOR_H."""
    y = np.abs(y); a = DOOR_W/2; b = DOOR_H-DOOR_SPRING
    return (y < a) & ((z < DOOR_SPRING) | ((y/a)**2+(np.maximum(z-DOOR_SPRING, 0)/b)**2 < 1))

def face_line(k):
    """Inner face of course k on the block centre line: (r, z) at the bottom and top edge."""
    lo, hi, _ = course_angles(k); return np.array(point(k, 0, lo, 0)), np.array(point(k, 0, hi, 0))
def tape():
    """Distance from the centre screw (floor level) to the top inner edge of each course, mid-block."""
    return [float(np.hypot(*face_line(k)[1])) for k in range(6)]
def prop(k, foot):
    """Prop from the floor at radius `foot` to mid-face of course k: length, and bevel angle of its top end."""
    a, b = face_line(k); m = (a+b)/2; d = m-[foot, 0]; return float(np.hypot(*d)), float(np.degrees(np.arctan2(d[1], d[0]))-course_angles(k)[2])
def stand_height(r=6.0):
    a, b = face_line(5); return float(np.interp(r, [b[0], a[0]], [b[1], a[1]]))

def summary():
    out = []
    for k in range(6):
        V, F = block_mesh(k, 0); vol = volume(V, F)
        o = section(k, T); i = section(k, 0)
        out.append(dict(course=k+1, n=N[k], lb=vol*IN**3*RHO/LB, vol=vol, outer_w=np.ptp(o[:,0]), outer_h=np.ptp(o[:,1]),
                        inner_w=np.ptp(i[:,0]), inner_top=2*local(k,np.pi/N[k],course_angles(k)[1],0)[0],
                        z_top=RM*np.sin(rad(DTH*(k+1))), lean=course_angles(k)[2]))
    return out

if __name__ == '__main__':
    s = summary()
    for x in s: print({a: round(b, 1) for a, b in x.items()})
    tot = sum(x['lb']*x['n'] for x in s)
    print('blocks', sum(N), 'lb', round(tot), 'kg', round(tot*LB), 'floor dia', 2*(RM-E), 'peak', round(np.sqrt(RM**2-E**2),1))
    r = lambda z: np.sqrt(RM**2-z**2)-E
    print('radius at 6,12,24,36in', [round(r(z),1) for z in (6,12,24,36)])
    print('oculus inner/outer dia', [round(2*point(5,0,72,d)[0],1) for d in (0,8)])
    ph = phases()
    for k in range(1,6):
        a=ph[k-1]+(np.arange(N[k-1])+.5)*2*np.pi/N[k-1]; b=ph[k]+(np.arange(N[k])+.5)*2*np.pi/N[k]
        d=np.abs((a[:,None]-b[None]+np.pi)%(2*np.pi)-np.pi).min(0)*point(k,0,DTH*k,4)[0]; print('course',k+1,'min joint offset in',round(d.min(),1),'n<2in',(d<2).sum())
    print('tape, centre screw to top inner edge, in', [round(x,1) for x in tape()]); print('props: course 4 foot 6.7 in', prop(3, 6.7), ' course 5 foot 3.7 in', prop(4, 3.7)); print('crown stand height', round(stand_height(),1), 'course tops at height', [round(face_line(k)[1][1],1) for k in range(6)])
