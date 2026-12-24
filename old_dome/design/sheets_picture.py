"""One picture of all nested sheets, read back from the DXF files."""
import glob, os, ezdxf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(__file__), '..'); fs = sorted(glob.glob(R+'/cut/sheet_*.dxf')); fs = [f for f in fs if 'ply' in f]+[f for f in fs if 'hb' in f]+[f for f in fs if 'acr' in f]
n = 6; m = -(-len(fs)//n); fig, ax = plt.subplots(m, n, figsize=(24, 3.2*m)); [a.axis('off') for a in ax.flat]
for a, f in zip(ax.flat, fs):
    a.add_patch(plt.Rectangle((0, 0), 24, 18, fc='#f4efe4' if 'ply' in f else '#e9dccb' if 'hb' in f else '#e4f1f7', ec='#999'))
    for e in ezdxf.readfile(f).modelspace():
        if e.dxftype() == 'LWPOLYLINE': p = [q[:2] for q in e.get_points()]; p.append(p[0]); a.plot(*zip(*p), lw=.9, c=dict(CUT_1='#b3261e', CUT_2='#1f4fbf', CUT_3='#1b7f3b', CUT_4='#a020a0').get(e.dxf.layer, '#c06a00'))
        elif e.dxftype() == 'LINE': a.plot([e.dxf.start.x, e.dxf.end.x], [e.dxf.start.y, e.dxf.end.y], c='k', lw=.5)
        elif e.dxftype() == 'TEXT': a.text(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text, fontsize=4.2)
    a.set_title(os.path.basename(f)[:-4], fontsize=9); a.set_aspect('equal'); a.set_xlim(-.3, 24.3); a.set_ylim(-.3, 18.3)
plt.tight_layout(); os.makedirs(R+'/pics', exist_ok=True); plt.savefig(R+'/pics/cut_sheets.png', dpi=85)
