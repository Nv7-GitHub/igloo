"""Export the whole igloo as named meshes for the pictures (design/render.py reads out/scene.npz)."""
import os, sys, numpy as np, trimesh; sys.path.insert(0, os.path.dirname(__file__))
import parts as pt; from igloo import *
from shapely.geometry import box, Point
def tri(V, F):
    m = trimesh.Trimesh(V, [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], process=True); trimesh.repair.fix_normals(m); return m
def door_solid(grow=0.):
    p = Point(0, DOOR_SPRING).buffer(DOOR_W/2+grow, 48).union(box(-DOOR_W/2-grow, -5, DOOR_W/2+grow, DOOR_SPRING)); return pt.solid(p, 40, pt.frame((50, 0, 0), (0, 1, 0), (0, 0, 1)))
def build():
    pt.all_parts(); S = {}; ph = phases(); D = door_solid()
    for k in range(6):
        for i in range(N[k]):
            a = ph[k]+i*2*np.pi/N[k]; m = tri(*block_mesh(k, a, gap=.18, nu=9)); 
            if np.cos(a) > .5 and k < 3:
                m = trimesh.boolean.difference([m, D], engine='manifold')
                if len(m.faces) == 0 or abs(m.volume) < 40: continue
                m = max(m.split(only_watertight=False), key=lambda q: abs(q.volume))
            S[f'C{k+1}_{i:02d}'] = m
    th = np.radians(np.linspace(0, 40, 24)); o = [((RM+T+COLLAR)*np.cos(t)-E, (RM+T+COLLAR)*np.sin(t)) for t in th]; i_ = [((RM+T+.05)*np.cos(t)-E, (RM+T+.05)*np.sin(t)) for t in th[::-1]]
    ring = trimesh.creation.revolve(np.array(o+i_+[o[0]]), sections=180); near = pt.solid(Point(0, 0).buffer(DOOR_W/2+COLLAR_REACH, 48).intersection(box(-30, 0, 30, 30)).union(box(-DOOR_W/2-COLLAR_REACH, -1, DOOR_W/2+COLLAR_REACH, .1)), 60, pt.frame((50, 0, 11), (0, 1, 0), (0, 0, 1)))
    near = trimesh.boolean.union([near, trimesh.creation.box((60, DOOR_W+2*COLLAR_REACH, 11.2), trimesh.transformations.translation_matrix((50, 0, 5.6)))], engine='manifold')
    S['collar'] = trimesh.boolean.difference([trimesh.boolean.intersection([ring, near], engine='manifold'), D], engine='manifold')
    for g in ('door', 'skylight'):
        for j, (n, m) in enumerate(pt.MESHES[g]): S[f'{g}_{j:02d}_{n}'] = m
    for j, (n, m) in enumerate(pt.MESHES['mold1']): S[f'mold_{j:02d}_{n}'] = m
    V, F = block_mesh(0, 0); 
    v = []; h = np.pi/N[0]; lo, hi, _ = course_angles(0)                       # block 1 in mold coordinates
    for d in (0, T):
        for t in (lo+.12, hi-.12):
            for p in np.linspace(-h*.985, h*.985, 7): u, w = local(0, p, t, d); v.append((u, w, d))
    S['moldblock'] = tri(np.array(v), F)
    for j, (n, m) in enumerate(pt.MESHES['prop']): S[f'prop_{j:02d}_{n}'] = m
    return S
if __name__ == '__main__':
    S = build(); d = {}
    for k, m in S.items(): d['V|'+k] = m.vertices.astype('f4'); d['F|'+k] = m.faces.astype('i4')
    np.savez_compressed(os.path.join(os.path.dirname(__file__), '..', 'out', 'scene.npz'), **d); print(len(S), 'meshes; snow blocks', sum(k[0] == 'C' for k in S))
    w = sum(abs(m.volume) for k, m in S.items() if k[0] == 'C')*IN**3*RHO/LB; c = abs(S['collar'].volume)*IN**3*RHO/LB; print('blocks lb', round(w), 'collar lb', round(c))
