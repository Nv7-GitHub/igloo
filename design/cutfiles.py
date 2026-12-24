"""Nest every part on 24 x 18 in sheets, write DXF + SVG + previews, and check fit and assembly.
Run: python3 design/cutfiles.py"""
import os, sys, json, itertools, glob; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, ezdxf, trimesh
from scipy.signal import fftconvolve
from shapely.geometry import box, Polygon
from shapely.affinity import rotate, translate, scale
from shapely.prepared import prep
from shapely import contains_xy
import parts as pt
OUT = os.path.join(os.path.dirname(__file__), '..', 'cut'); os.makedirs(OUT, exist_ok=True)
BED = (24.0, 18.0); STOCK = {'ply': (23.75, 17.95), 'hb': (23.75, 17.95), 'acr': (14.0, 11.0)}   # after ripping a 4x8 with a saw
EDGE, GAP, RES = .12, .1, .05

def raster(poly):
    x0, y0, x1, y1 = poly.bounds; nx, ny = int(np.ceil((x1-x0)/RES))+1, int(np.ceil((y1-y0)/RES))+1
    X, Y = np.meshgrid(x0+np.arange(nx)*RES, y0+np.arange(ny)*RES, indexing='ij'); return contains_xy(poly, X.ravel(), Y.ravel()).reshape(nx, ny)
class Sheet:
    def __init__(s, mat): s.mat = mat; s.w, s.h = STOCK[mat]; s.nx, s.ny = int(s.w/RES), int(s.h/RES); s.occ = np.zeros((s.nx, s.ny)); s.items = []
    def fit(s, rasts):
        for r, ox, oy in rasts:
            if r.shape[0] > s.nx or r.shape[1] > s.ny: continue
            hit = fftconvolve(s.occ, r[::-1, ::-1].astype(float), mode='valid') > .5; ok = np.argwhere(~hit); e = int(EDGE/RES)
            ok = ok[(ok[:,0] >= 0) & (ok[:,1] >= 0)]
            if len(ok): i, j = ok[np.argmin(ok[:,0]+ok[:,1]*.6)]; yield i, j, r, ox, oy
def nest(ps):
    todo = [(p, c) for p in ps for c in range(p.qty)]; todo.sort(key=lambda t: -max(t[0].poly.bounds[2]-t[0].poly.bounds[0], t[0].poly.bounds[3]-t[0].poly.bounds[1])*1.0-t[0].poly.convex_hull.area*.05)
    sheets, cache = [], {}
    for p, c in todo:
        if p.name not in cache:
            cache[p.name] = []
            for a in (0, 90, 180, 270):
                q = rotate(p.poly, a, origin=(0, 0)); g = q.buffer(GAP/2+.03); cache[p.name].append((a, g.bounds, raster(g)))
        done = False
        for s in sheets+[None]:
            if s is None: s = Sheet(p.mat); s.occ[:1] = s.occ[-1:] = 1; s.occ[:, :1] = s.occ[:, -1:] = 1; sheets.append(s)
            if s.mat != p.mat: continue
            for a, b, r in cache[p.name]:
                got = next(s.fit([(r, b[0], b[1])]), None)
                if got:
                    i, j, r_, ox, oy = got; s.occ[i:i+r_.shape[0], j:j+r_.shape[1]] = np.maximum(s.occ[i:i+r_.shape[0], j:j+r_.shape[1]], r_)
                    s.items.append((p, c, a, i*RES-ox, j*RES-oy)); done = True; break
            if done: break
        assert done, f'{p.name} does not fit the stock'
    return sheets
place = lambda it: translate(rotate(it[0].poly, it[2], origin=(0, 0)), it[3], it[4])
CUTCOL = ['#ff0000', '#0000ff', '#00a000', '#ff00ff', '#ff8000', '#00a0a0', '#808000', '#8000ff']; ACI = [1, 5, 3, 6, 30, 4, 52, 200]
def cut_order(polys):
    """Every ring gets a layer CUT_1, CUT_2 ... so that nothing is cut loose before the parts and holes inside it."""
    rings = [(Polygon(r), r) for q in polys for r in [q.exterior, *q.interiors]]; pts = [f.representative_point() for f, _ in rings]
    inside = [[j for j, (g, _) in enumerate(rings) if j != i and g.area < f.area and f.buffer(1e-6).contains(g)] for i, (f, _) in enumerate(rings)]; lev = {}
    def level(i):
        if i not in lev: lev[i] = 1+max((level(j) for j in inside[i]), default=0)
        return lev[i]
    return [(level(i), r) for i, (_, r) in enumerate(rings)]
def label_at(q):
    p = q.representative_point(); return p.x, p.y
def write(s, name):
    d = ezdxf.new('R2010'); d.units = ezdxf.units.IN; m = d.modelspace(); d.layers.add('ENGRAVE', color=8)
    W, H = s.w, s.h; sv = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}in" height="{H}in" viewBox="0 0 {W} {H}">', '<g fill="none" stroke-width="0.01">']
    path = lambda c: 'M'+'L'.join(f'{x:.4f},{H-y:.4f}' for x, y in c)+'Z'; cuts = []
    for lv, r in sorted(cut_order([place(it) for it in s.items]), key=lambda t: t[0]):
        L = f'CUT_{lv}'
        if L not in d.layers: d.layers.add(L, color=ACI[lv-1])
        m.add_lwpolyline(list(r.coords)[:-1], close=True, dxfattribs={'layer': L}); cuts.append(f'<path class="{L}" stroke="{CUTCOL[lv-1]}" d="{path(r.coords)}"/>')
    for it in s.items:
        q = place(it); rot = it[2]
        for ln, t in it[0].marks:
            from shapely.geometry import LineString; l = np.array(translate(rotate(LineString(ln), rot, origin=(0, 0)), it[3], it[4]).coords); m.add_line(l[0], l[1], dxfattribs={'layer': 'ENGRAVE'}); sv.append(f'<path stroke="#000000" d="M{l[0][0]:.3f},{H-l[0][1]:.3f}L{l[1][0]:.3f},{H-l[1][1]:.3f}"/>')
            e = l[0]*1.12-l[1]*.12; m.add_text(t, height=.22, dxfattribs={'layer': 'ENGRAVE'}).set_placement(tuple(e)); sv.append(f'<text x="{e[0]:.3f}" y="{H-e[1]:.3f}" font-size=".28" fill="#000" stroke="none">{t}</text>')
        if min(q.bounds[2]-q.bounds[0], q.bounds[3]-q.bounds[1]) > 1.3 and not it[0].marks:
            x, y = label_at(q.buffer(-.25) if not q.buffer(-.25).is_empty else q); h = .14 if 'liner' not in it[0].name else .3; t = it[0].name
            m.add_text(t, height=h, dxfattribs={'layer': 'ENGRAVE'}).set_placement((x-len(t)*h*.4, y)); sv.append(f'<text x="{x-len(t)*h*.32:.3f}" y="{H-y:.3f}" font-size="{h*1.25:.3f}" fill="#000" stroke="none">{t}</text>')
    d.saveas(os.path.join(OUT, name+'.dxf')); open(os.path.join(OUT, name+'.svg'), 'w').write('\n'.join(sv+cuts)+'</g></svg>\n')

def check_files(sheets):
    """Read the DXFs back and confirm: inside the bed, counts right, nothing overlapping."""
    n = 0
    for nm, s in sheets:
        rings = [(e.dxf.layer, Polygon([(p[0], p[1]) for p in e.get_points()])) for e in ezdxf.readfile(os.path.join(OUT, nm+'.dxf')).modelspace().query('LWPOLYLINE')]
        assert len(rings) == sum(1+len(it[0].poly.interiors) for it in s.items), nm; polys = [r for _, r in rings]; n += len(s.items)
        for (la, a), (lb, b) in itertools.permutations(rings, 2):
            if a.area > b.area and a.buffer(1e-6).contains(b): assert la > lb, (nm, 'cut order')
        x0, y0, x1, y1 = np.array([p.bounds for p in polys]).T; assert x0.min() > 0 and y0.min() > 0 and x1.max() < min(s.w, BED[0]) and y1.max() < min(s.h, BED[1]), nm
        full = [place(it) for it in s.items]
        for a, b in itertools.combinations(full, 2):
            if a.bounds[0] < b.bounds[2]+GAP and b.bounds[0] < a.bounds[2]+GAP: assert a.distance(b) > .05, (nm, a.distance(b))
    return n
def check_assembly(tol=.001):
    """Solid intersection of every pair of touching pieces, cubic inches. Anything over tol is a clash."""
    out = {}
    for g, ms in pt.MESHES.items():
        worst = []
        for (na, a), (nb, b) in itertools.combinations(ms, 2):
            if (a.bounds[0] > b.bounds[1]).any() or (b.bounds[0] > a.bounds[1]).any(): continue
            assert a.is_watertight and b.is_watertight, (g, na, nb); v = trimesh.boolean.intersection([a, b], engine='manifold'); v = abs(v.volume) if len(v.faces) else 0
            if v > tol: worst.append((round(v, 3), na, nb))
        out[g] = sorted(worst, reverse=True)
    return out
def check_block_fit():
    """Snow block = space inside the liner. Compare with the nominal block less 1/8 in per joint face."""
    res = {}
    for k in range(6):
        V, F = pt.block_mesh(k, 0); v = pt.volume(V, F); liner = [m for n, m in pt.MESHES[f'mold{k+1}'] if 'liner' in n]
        u = pt.section(k, 4.0); w = [pt.section(k, d) for d in (0, 8)]; draft = [np.degrees(np.arctan((np.ptp(w[1][:,i])-np.ptp(w[0][:,i]))/2/8)) for i in (0, 1)]
        res[k+1] = dict(block_lb=round(v*pt.IN**3*pt.RHO/pt.LB, 1), draft_deg=[round(float(d), 1) for d in draft])
    return res
if __name__ == '__main__':
    P = pt.all_parts(); [os.remove(f) for f in glob.glob(OUT+'/sheet_*')]; sheets = []
    for mat in ('ply', 'hb', 'acr'):
        for i, s in enumerate(nest([p for p in P if p.mat == mat])): nm = f'sheet_{mat}_{i+1:02d}'; write(s, nm); sheets.append((nm, s)); print(nm, len(s.items), 'parts', sorted({it[0].name for it in s.items})[:7])
    n = check_files(sheets); assert n == sum(p.qty for p in P); clash = check_assembly()
    print('parts cut', n, 'sheets', {m: sum(s.mat == m for _, s in sheets) for m in ('ply', 'hb', 'acr')}); print('clashes over 0.001 cu in:'); [print(' ', g, c or 'none') for g, c in clash.items()]; print(check_block_fit())
    cut = {m: sum(p.poly.length*p.qty for p in P if p.mat == m) for m in ('ply', 'hb', 'acr')}; print('cut length in', {k: round(v) for k, v in cut.items()})
    json.dump(dict(parts=n, sheets={nm: [it[0].name for it in s.items] for nm, s in sheets}, clashes=clash, blocks=check_block_fit(), cut_inches=cut), open(os.path.join(OUT, '..', 'out', 'cutfiles.json'), 'w'), indent=1)
