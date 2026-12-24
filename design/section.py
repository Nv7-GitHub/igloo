"""Dimensioned section with the tape distances and the props."""
import os, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; sys.path.insert(0, os.path.dirname(__file__)); from igloo import *
fig, ax = plt.subplots(figsize=(14, 8.4)); c = plt.get_cmap('Blues')
def pt_(k, th, d): r, z = point(k, 0, th, d); return r, z
for k in range(6):
    lo, hi, m = course_angles(k); q = np.array([pt_(k, lo, 0), pt_(k, hi, 0), pt_(k, hi, T), pt_(k, lo, T)])
    for s in (1, -1): ax.fill(q[:,0]*s, q[:,1], fc=c(.12+.1*(k % 2)), ec='#345', lw=1.2)
    x = q.mean(0); ax.text(x[0], x[1], f'{k+1}', ha='center', va='center', weight='bold'); ax.text(-x[0], x[1], f'{N[k]}x', ha='center', va='center', fontsize=9)
ax.plot([-75, 75], [0, 0], c='#666', lw=2)
def dim(a, b, t, off=(0, 0), **k): ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color='#b3261e')); ax.text((a[0]+b[0])/2+off[0], (a[1]+b[1])/2+off[1], t, color='#b3261e', ha='center', va='center', bbox=dict(fc='w', ec='none', pad=1), fontsize=10)
dim((-42, -5), (42, -5), '84 in floor'); dim((-50, -11), (50, -11), '100 in outside'); dim((0, 0), (0, 53.2), '53 in to the skylight', (0, 12)); dim((42, 3), (50, 3), '8', (0, 0))
q = face_line(3)[1]; ax.plot([0, q[0]], [0, q[1]], c='#c06a00', lw=2.5); ax.plot(0, 0, 'ko', ms=7)
ax.text(57, 14, 'Tape measure hooked on the centre screw.\nCentre to top inner edge of each course (in):\n'+'\n'.join(f'  course {k+1}: {x:.1f}' for k, x in enumerate(tape())), color='#7a4300', fontsize=10, va='center'); ax.text(14, 20, 'tape', color='#7a4300', fontsize=10, ha='left', va='center')
for k, f in ((3, 6.7), (4, 3.7)): a_, b_ = face_line(k); q = (a_+b_)/2; ax.plot([-q[0], -f], [q[1], 0], c='#1b7f3b', lw=4)
ax.annotate('props: 43 in for course 4,\n48 in for course 5', (-14, 13.5), (-59, 50), color='#1b7f3b', fontsize=10, ha='center', arrowprops=dict(arrowstyle='-', color='#1b7f3b'))
ax.annotate('bed slopes: 12, 24, 36, 48, 60 deg.\nSnow friction is about 33 deg, so courses\n4 to 6 slide until propped and frozen', pt_(4, 48, 8), (57, 46), fontsize=10, arrowprops=dict(arrowstyle='->', color='#345'))
ax.set_aspect('equal'); ax.set_xlim(-76, 100); ax.set_ylim(-15, 66); ax.axis('off'); ax.set_title('Section through the dome (inches). Left: blocks per course. Right: course number.', fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(os.path.dirname(__file__), '..', 'pics', '09_section.png'), dpi=100)
