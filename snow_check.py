"""Does the snow hold? Solves the snow shape from the 3D model (STEP files in shape/), with the wood lowered and holding nothing.
Quadratic tetrahedra, linear elastic, feet frozen to the ground. Snow is judged by Mohr-Coulomb: weak when pulled, stronger when squeezed.
Run: python3 snow_check.py        stress and sag, about a minute, saved to snow_check.json
     python3 snow_check.py stand  also raises all load step by step and takes out crumbled snow (over an hour)"""
import os, sys, json, numpy as np, gmsh, pyamg
from skfem import *; from skfem.helpers import *
R = os.path.dirname(os.path.abspath(__file__)); IN, LB, G, NU = .0254, .45359237, 9.81, .3
C, PHI = 4.9e3, np.radians(33)             # Handy 1973 p.279, snow of a real igloo: squeezed, it holds 18 kPa. The weakest igloo snow in the papers
WEAK_PULL = 1.5e3                          # weakest large samples: snow that also breaks at this much pull
SHAPES = {'full': ('snow.step', 415.3),    # 400 kg/m3 snow. The block lines are taken off as an even layer, so the rest is made heavier to keep the weight
          '3 in melted': ('snow_3in_melted.step', 400.)}
LOADS = {'own weight': None, '300 lb middle': (-40, 7), '300 lb middle, 28 in board': (-40, 14), '300 lb 24 in from end': (-24, 7), '300 lb at end': (-7, 7)}      # inches along the tunnel, half length of the 14 in wide board
LAM, MU = NU/((1+NU)*(1-2*NU)), 1/(2*(1+NU))                                                                # stiffness 1: stress does not depend on it
def crrel_viscosity(rho, Tc):
    """Viscosity, Pa.s: 1/B from ERDC/CRREL TR-20-4 eqs 8, 17, 19 and Table 1. The fit scatters a lot (R2 0.44)."""
    return 1/(3.693e76*rho**-27.80*np.exp(-1145.23e3*rho**-0.69/(1.987*(Tc+273.15))))
def mesh(step, h):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.model.occ.importShapes(step); gmsh.model.occ.synchronize()
    for k, v in dict(MeshSizeMax=h, MeshSizeMin=h*.4, Algorithm3D=10).items(): gmsh.option.setNumber('Mesh.'+k, v)
    gmsh.model.mesh.generate(3); t, x, _ = gmsh.model.mesh.getNodes(); m = np.zeros(int(t.max())+1, int); m[t.astype(int)] = np.arange(len(t))
    T = m[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1, 4); gmsh.finalize(); u, T = np.unique(T, return_inverse=True); return MeshTet((x.reshape(-1, 3)[u]*1e-3).T, T.reshape(-1, 4).T)
class Snow:
    def __init__(s, shape, h):
        f, s.rho = SHAPES[shape]; s.m = mesh(os.path.join(R, 'shape', f), h); s.B = B = Basis(s.m, ElementVector(ElementTetP2()), intorder=2); s.p0 = Basis(s.m, ElementTetP0(), intorder=2)
        s.share = B.dx.sum(1)/B.dx.sum(); s.W = LinearForm(lambda v, w: -s.rho*G*v[2]).assemble(B); n = B.N; s.free = np.setdiff1d(np.arange(n), B.get_dofs(lambda x: x[2] < 1e-6).flatten())
        x, y, z = B.doflocs; c = np.zeros(n, int); d = B.get_dofs(elements=np.arange(s.m.t.shape[1]))
        for j in range(3): c[d.all(f'u^{j+1}')] = j
        s.rigid = np.c_[c == 0, c == 1, c == 2, np.select([c == 0, c == 1], [-y, x], 0), np.select([c == 1, c == 2], [-z, y], 0), np.select([c == 0, c == 2], [z, -x], 0)][s.free].astype(float); s.stiff(np.ones(s.m.t.shape[1]))
    def stiff(s, a):
        K = BilinearForm(lambda u, v, w: w.a*(LAM*div(u)*div(v)+2*MU*ddot(sym_grad(u), sym_grad(v)))).assemble(s.B, a=s.p0.interpolate(a))
        s.ml = pyamg.smoothed_aggregation_solver(K[s.free][:, s.free].tocsr(), B=s.rigid, max_coarse=400)
    def load(s, at):
        """Snow's own weight, plus 300 lb spread over the part of the board that touches the snow."""
        if at is None: return s.W
        y0, L = np.multiply(at, IN); f = s.m.facets_satisfying(lambda x: (x[2] > s.m.p[2].max()-7*IN) & (abs(x[0]) < 7*IN) & (abs(x[1]-y0) < L), boundaries_only=True)
        fb = FacetBasis(s.m, s.B.elem, facets=f, intorder=4); on = lambda q: abs(q.n[2])*(abs(q.x[1]-y0) < L); area = Functional(on).assemble(fb)
        return s.W+LinearForm(lambda v, q: -300*LB*G/area*on(q)*v[2]).assemble(fb)
    def solve(s, F):
        """Displacement, principal stresses (pull is positive) and share of strength used in every element."""
        u = np.zeros(s.B.N); r = []; u[s.free] = s.ml.solve(F[s.free], tol=1e-8, accel='cg', maxiter=400, residuals=r); assert r[-1] < 1e-6*r[0]
        E = sym_grad(Basis(s.m, s.B.elem, quadrature=(np.full((3, 1), .25), np.array([1/6]))).interpolate(u))[:, :, :, 0]; T = 2*MU*E; T[[0, 1, 2], [0, 1, 2]] += LAM*(E[0, 0]+E[1, 1]+E[2, 2])
        p = np.linalg.eigvalsh(np.moveaxis(T, 2, 0)); return u, p, (p[:, 2]*(1+np.sin(PHI))-p[:, 0]*(1-np.sin(PHI)))/(2*C*np.cos(PHI))
    def stands(s, F, weak):
        """Takes out snow past its strength, worst first, until it settles (True) or an eighth of it is gone (False)."""
        alive = np.ones(len(s.share), bool); ok = False
        for i in range(60):
            if i: s.stiff(np.where(alive, 1, 1e-3))
            _, p, use = s.solve(F); use = np.maximum(use, p[:, 2]/WEAK_PULL) if weak else use; bad = np.where(alive & (use > 1))[0]
            if not len(bad): ok = True; break
            if s.share[~alive].sum() > .12: break
            alive[bad[np.argsort(-use[bad])][:max(1, len(alive)//100)]] = False
        s.stiff(np.ones(len(alive))); return ok
if __name__ == '__main__':
    out = {}
    for shape in SHAPES:
        for h in (100, 75):
            s = Snow(shape, h); print(f'{shape}, {h} mm mesh: {-s.W.sum()/G/LB:.0f} lb, {s.m.p[2].max()/IN:.1f} in tall')
            for name, at in LOADS.items():
                if shape != 'full' and name not in ('own weight', '300 lb middle'): continue
                F = s.load(at); u, p, use = s.solve(F); r = out.setdefault(shape, {}).setdefault(name, dict(use=0, pull_kPa=0, squeeze_kPa=0)); new = dict(use=use.max(), pull_kPa=p[:, 2].max()/1e3, squeeze_kPa=-p[:, 0].min()/1e3)
                for k, v in new.items(): r[k] = max(r[k], float(v))
                if at is None and shape == 'full':
                    top = -u[s.B.get_dofs(elements=np.arange(s.m.t.shape[1])).all('u^3')].min()
                    out['sag_in_per_day'] = {f'{T} C': float(top/crrel_viscosity(400, T)*86400/IN) for T in (-9, -3, -.5)}
                if 'stand' in sys.argv:
                    for weak in (False, True):
                        best = 0
                        for f in (.5, .75, 1, 1.25, 1.5):
                            if not s.stands(F*f, weak): break
                            best = f
                        k = 'stands_at_weak_pull' if weak else 'stands_at'; r[k] = min(r.get(k, 9), best)
                print(f'   {name:22s}', ' '.join(f'{a} {b:.2f}' for a, b in r.items()), flush=True)
    print('sag, in per day:', out['sag_in_per_day']); json.dump(out, open(R+'/snow_check.json', 'w'), indent=1)
