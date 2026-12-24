"""Two independent checks of the dome.
1. Thrust line (masonry limit analysis): assumes ZERO tensile strength everywhere and no hoop help.
2. 3D finite elements (elastic) with the doorway and skylight cut out, for stresses and creep sag.
"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'design'))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import reverse_cuthill_mckee
from scipy.linalg import cholesky_banded, cho_solve_banded
from scipy.optimize import linprog
from igloo import *
G = 9.81

# ---------- 1. thrust line ----------
def thrust(tw_in=0.0, tw_out=T, P=0.0, rho=RHO, n=72, sector=2*np.pi):
    """Wall occupies depth tw_in..tw_out. P = crown load (N, whole ring). Returns the smallest
    centred fraction of the wall that contains a thrust line (<1 means stable; 1/that = geometric SF)."""
    a, b = (RM+tw_in)*IN, (RM+tw_out)*IN; e = E*IN
    th = np.linspace(72, 0, n+1); W = [0.]; M = [0.]       # weight above, and its moment about arc centre (x arm)
    for i in range(n):
        t = rad((th[i]+th[i+1])/2); d = rad(th[i]-th[i+1])
        R = np.linspace(a, b, 21); R = (R[1:]+R[:-1])/2; dR = (b-a)/20
        r = R*np.cos(t)-e; w = rho*G*2*np.pi*r*R*d*dR
        W.append(W[-1]+w.sum()); M.append(M[-1]+(w*R*np.cos(t)).sum())
    W = np.array(W)+P; M = np.array(M)+P*((a+b)/2*np.cos(rad(72)))
    c, s = np.cos(rad(th)), np.sin(rad(th))
    # joint at angle th: normal force N = W cos + H sin ; resultant hits joint at distance (M + Q)/N, Q=H*y
    lo, hi = 0.0, 3.0
    def ok(f):
        m = (a+b)/2; h = (b-a)/2*f; rl, ru = m-h, m+h
        A = np.vstack([np.column_stack([rl*s, -np.ones(n+1)]), np.column_stack([-ru*s, np.ones(n+1)])])
        B = np.concatenate([M-rl*W*c, ru*W*c-M])
        res = linprog([1, 0], A_ub=A, b_ub=B, bounds=[(0, None), (0, None)]); return res
    if ok(hi).status != 0: return None
    for _ in range(30):
        m = (lo+hi)/2
        if ok(m).status == 0: hi = m
        else: lo = m
    H, Q = ok(max(hi, 1.0) if hi > 1 else 1.0).x; r1 = ok(hi*1.0001); H, Q = r1.x
    line = (M+Q)/(W*c+H*s)
    return dict(frac=hi, H=H/(2*np.pi), th=th, line=line/IN, W=W[-1])

# ---------- 2. 3D FE ----------
def hexB():
    g = 1/np.sqrt(3); s = np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
    pts = s*g; dN = np.array([[[s[a,j]*np.prod([1+s[a,m]*p[m] for m in range(3) if m != j])/8 for a in range(8)] for j in range(3)] for p in pts])
    Nn = np.array([[np.prod(1+s[a]*p)/8 for a in range(8)] for p in pts]); return dN, Nn
class Dome:
    def __init__(self, melt=0.0, nr=4, nt=36, npsi=144, door=True, collar=0.0, reach=12.0):
        """collar = extra snow packed on the outside round the doorway (in), out to `reach` in from the opening."""
        self.t = T-melt; dr = self.t/nr; nc = int(round(collar/dr)); nr0 = nr; nr += nc; R = RM+np.arange(nr+1)*dr; th = rad(np.linspace(0, 72, nt+1)); ps = np.linspace(0, 2*np.pi, npsi+1)[:-1]
        TT, PP, RR = np.meshgrid(th, ps, R, indexing='ij'); r = RR*np.cos(TT)-E
        X = np.stack([r*np.cos(PP), r*np.sin(PP), RR*np.sin(TT)], -1).reshape(-1, 3)
        idx = lambda i, j, k: (i*npsi+(j % npsi))*(nr+1)+k
        I, J, K = [q.ravel() for q in np.meshgrid(range(nt), range(npsi), range(nr), indexing='ij')]
        el = np.column_stack([idx(I,J,K),idx(I,J,K+1),idx(I,J+1,K+1),idx(I,J+1,K),idx(I+1,J,K),idx(I+1,J,K+1),idx(I+1,J+1,K+1),idx(I+1,J+1,K)])
        c = X[el].mean(1); keep = ~(in_door(c[:,1], c[:,2]) & (c[:,0] > 0)) if door else np.ones(len(el), bool)
        rc = np.hypot(np.hypot(c[:,0], c[:,1])+E, c[:,2]); near = (c[:,0] > 0) & (np.abs(c[:,1]) < DOOR_W/2+reach) & (c[:,2] < DOOR_H+reach)
        keep &= (rc < RM+self.t) | near
        el = el[keep]; used = np.unique(el); m = -np.ones(len(X), int); m[used] = np.arange(len(used))
        self.X = X[used]; self.el = m[el]; self.c = c[keep]; self.th = np.degrees(np.repeat(th, npsi*(nr+1)))[used]
        self.assemble()
    def assemble(self, nu=0.3):
        X = self.X*IN; dN, Nn = hexB(); D = np.zeros((6,6)); D[:3,:3] = nu; D[np.arange(3),np.arange(3)] = 1-nu
        D[np.arange(3,6),np.arange(3,6)] = (1-2*nu)/2; D /= (1+nu)*(1-2*nu); self.D = D        # unit modulus
        ne = len(self.el); Ke = np.zeros((ne,24,24)); fe = np.zeros((ne,8)); xe = X[self.el]
        for q in range(8):
            Jm = np.einsum('ja,eai->eji', dN[q], xe); det = np.linalg.det(Jm); g = np.linalg.solve(Jm, np.broadcast_to(dN[q], (ne,3,8)))
            B = self.B(g); Ke += np.einsum('eki,kl,elj,e->eij', B, D, B, np.abs(det), optimize=True); fe += np.abs(det)[:,None]*Nn[q]
        self.vol = fe.sum(); dof = (self.el[:,:,None]*3+np.arange(3)).reshape(ne,24)
        self.K = sp.csc_matrix((Ke.ravel(), (np.repeat(dof,24,1).ravel(), np.tile(dof,(1,24)).ravel())), shape=(X.size,X.size))
        self.w = np.bincount(self.el.ravel(), fe.ravel(), len(X)); self.dof = dof
        dc = np.array([[ (-1 if a in (0,3,4,7) else 1), (-1 if a in (0,1,4,5) else 1), (-1 if a < 4 else 1)] for a in range(8)]).T/8
        # derivative at the element centre
        Jm = np.einsum('ja,eai->eji', dN.mean(0), xe); self.Bc = self.B(np.linalg.solve(Jm, np.broadcast_to(dN.mean(0), (ne,3,8))))
        fix = np.where(self.th < 1e-6)[0]; self.free = np.setdiff1d(np.arange(X.size), (fix[:,None]*3+np.arange(3)).ravel())
        self.Ke = Ke; self.factor()
    def factor(self, alive=None):
        """alive: False = element has failed and carries (almost) nothing. Its weight still acts."""
        K = self.K
        if alive is not None:
            k = np.where(alive, 1.0, 1e-4)[:,None,None]*self.Ke; ne = len(k)
            K = sp.csc_matrix((k.ravel(), (np.repeat(self.dof,24,1).ravel(), np.tile(self.dof,(1,24)).ravel())), shape=self.K.shape)
        K = K[self.free][:,self.free]                      # ring-shaped mesh: small bandwidth after reordering, so banded Cholesky is fast
        if not hasattr(self, 'perm'): self.perm = reverse_cuthill_mckee(K.tocsr(), symmetric_mode=True)
        A = K[self.perm][:,self.perm].tocoo(); m = A.row >= A.col; bw = int((A.row-A.col)[m].max())
        ab = np.zeros((bw+1, K.shape[0])); ab[(A.row-A.col)[m], A.col[m]] = A.data[m]
        self.chol = cholesky_banded(ab, lower=True, overwrite_ab=True, check_finite=False)
    def back(self, f):
        x = np.empty_like(f); x[self.perm] = cho_solve_banded((self.chol, True), f[self.perm], check_finite=False); return x
    def B(self, g):
        B = np.zeros((len(g),6,24))
        for a in range(8):
            x, y, z = g[:,0,a], g[:,1,a], g[:,2,a]
            B[:,0,3*a]=x; B[:,1,3*a+1]=y; B[:,2,3*a+2]=z; B[:,3,3*a]=y; B[:,3,3*a+1]=x; B[:,4,3*a+1]=z; B[:,4,3*a+2]=y; B[:,5,3*a]=z; B[:,5,3*a+2]=x
        return B
    def solve(self, loads=(), rho=RHO):
        """loads: list of (point_in, radius_in, force_vector_N) pressed on outer-surface nodes."""
        f = np.zeros(self.X.size); f[2::3] = -self.w*rho*G
        rr = np.hypot(np.hypot(self.X[:,0], self.X[:,1])+E, self.X[:,2]); out = np.abs(rr-RM-self.t) < 1e-6
        for p, rad_, F in loads:
            s = np.where(out & (np.linalg.norm(self.X-np.array(p), axis=1) < rad_))[0]
            assert len(s) > 2, len(s)
            for i in range(3): f[s*3+i] += F[i]/len(s)
        u = np.zeros_like(f); u[self.free] = self.back(f[self.free])
        sg = np.einsum('kl,elj,ej->ek', self.D, self.Bc, u[self.dof]); S = np.zeros((len(sg),3,3))
        for (i,j),k in zip([(0,0),(1,1),(2,2),(0,1),(1,2),(0,2)], range(6)): S[:,i,j]=S[:,j,i]=sg[:,k]
        pr = np.linalg.eigvalsh(S); return u.reshape(-1,3), pr

def surf(th, psi, t=T):   # point on the outer surface
    R = RM+t; r = R*np.cos(rad(th))-E; return (r*np.cos(psi), r*np.sin(psi), R*np.sin(rad(th)))

# ---------- 3. material, all from papers/ (see docs/assumptions.md for pages) ----------
STRENGTH = {'low':  dict(c=4.9, phi=33.0),    # Handy 1973 p.279, snow of a real igloo: qu = 18 kPa. The design basis.
            'mid':  dict(c=9.8, phi=33.0)}    # same friction, cohesion doubled: qu = 36 kPa, about what Fukue measured after 2 h
def mohr(pr, c, phi):
    """Mohr-Coulomb use of strength (1 = failure). pr: principal stresses in Pa, tension positive, ascending."""
    s = np.sin(rad(phi)); return (pr[:,2]*(1+s)-pr[:,0]*(1-s))/(2*c*1e3*np.cos(rad(phi)))
def ft(c, phi): return 2*c*np.cos(rad(phi))/(1+np.sin(rad(phi)))    # tension implied by the same envelope (extrapolated)
def qu(c, phi): return 2*c*np.cos(rad(phi))/(1-np.sin(rad(phi)))

def crrel_viscosity(rho, Tc):
    """Axial (uniaxial) viscosity, Pa.s: 1/B from ERDC/CRREL TR-20-4 eqs 8, 17, 19 and Table 1. Fit scatter is large (R2 0.44)."""
    return 1/(3.693e76*rho**-27.80*np.exp(-1145.23e3*rho**-0.69/(1.987*(Tc+273.15))))
def crrel_primary(rho): return 4.808e18*rho**-9.39                  # K: delayed strain per Pa, gone in the first hours
def crocus_viscosity(rho, Tc): return 3*7.62237e6*(rho/250)*np.exp(-0.1*Tc+0.023*rho)   # old assumption, kept for comparison

def progressive(d, loads, factor, mat, steps=40):
    """Scale ALL load by `factor`, delete every element past its strength, repeat. Returns (stands, share of wall lost)."""
    alive = np.ones(len(d.el), bool); m = STRENGTH[mat]
    for it in range(steps):
        d.factor(alive); u, pr = d.solve([(p, r, np.array(F)*factor) for p, r, F in loads], rho=RHO*factor)
        new = alive & (mohr(pr, **m) > 1); lost = 1-alive.mean()
        if not new.any(): return True, lost
        # soften the worst first, at most 2% of the wall per step, so one step cannot overshoot
        k = max(1, int(.02*len(alive))); idx = np.where(new)[0]; idx = idx[np.argsort(-mohr(pr, **m)[idx])][:k]; alive[idx] = False
        if 1-alive.mean() > .15: return False, 1-alive.mean()
    return False, 1-alive.mean()

man = 150*LB*G
def person(th, psi, t=T): return [(surf(th, psi, t), 6.5, (0, 0, -man))]
def test_load(W=315, t=T): return [(surf(70, s*np.pi/2, t), 6, (0, 0, -W*LB*G/2)) for s in (1, -1)]
def stats(d, L):
    u, pr = d.solve(L); lo = mohr(pr, **STRENGTH['low']); q = lambda x: float(np.percentile(x, 99))
    w = np.argmax(lo)
    return dict(tension_kPa=pr[:,2].max()/1e3, tension99=q(pr[:,2])/1e3, comp_kPa=-pr[:,0].min()/1e3, comp99=q(-pr[:,0])/1e3,
                use_low=float(lo.max()), use_low99=q(lo), worst_at=[round(float(x),1) for x in d.c[w]], crown_u=-u[d.th > 65, 2].mean())

if __name__ == '__main__':
    res = dict(strength={k: dict(v, qu_kPa=qu(**v), ft_kPa=ft(**v)) for k, v in STRENGTH.items()})
    print('THRUST LINE (no tension, no hoop help, no door)'); TL = {}
    for name, kw in {'own weight, full wall':{}, 'melted: 2 in gone outside':dict(tw_out=6), 'melted: 3 in gone outside':dict(tw_out=5), 'melted: 4 in gone outside':dict(tw_out=4),
                     '315 lb on crown':dict(P=315*LB*G), '315 lb + 2 in melted':dict(P=315*LB*G,tw_out=6), '630 lb on crown':dict(P=630*LB*G)}.items():
        r = thrust(**kw); TL[name] = r['frac']; print(f"  {name:28s} uses {100*r['frac']:.0f}% of wall, H={r['H']:.0f} N/rad")
    res['thrust'] = TL
    print('FINITE ELEMENTS. "use" = share of the LOW strength used at the worst point; 99% = all but the worst 1% of elements')
    runs = {'plain': Dome(), 'collar': Dome(collar=COLLAR, reach=COLLAR_REACH), 'collar, 2 in melted': Dome(melt=2, nr=3, collar=COLLAR, reach=COLLAR_REACH)}
    for tag, d in runs.items():
        t = d.t; print(' ', tag, len(d.el), 'elements,', round(d.vol*RHO/LB), 'lb'); res['weight '+tag] = d.vol*RHO/LB
        for n, L in {'own weight': [], 'test load 315 lb': test_load(t=t), 'person above door': person(40, 0, t), 'person on side': person(45, np.pi/2, t),
                     'person falls on wall': [(surf(30, np.pi/2, t), 6.5, (0, -man, 0))]}.items():
            x = res[f'{tag}|{n}'] = stats(d, L)
            print(f"    {n:22s} tension {x['tension_kPa']:5.1f} (99%: {x['tension99']:4.1f})  compression {x['comp_kPa']:5.1f} (99%: {x['comp99']:4.1f}) kPa  use {x['use_low']:.2f} (99%: {x['use_low99']:.2f}) at {x['worst_at']}")
    print('MESH CHECK, collar, own weight'); d = Dome(collar=COLLAR, reach=COLLAR_REACH, nr=6, nt=54, npsi=216); x = res['fine mesh|own weight'] = stats(d, [])
    print(f"    tension {x['tension_kPa']:.1f} ({x['tension99']:.1f})  compression {x['comp_kPa']:.1f} ({x['comp99']:.1f})  use {x['use_low']:.2f} ({x['use_low99']:.2f})"); del d
    print('PROGRESSIVE FAILURE: largest multiple of all loads the dome survives with failed snow removed'); res['collapse'] = {}
    for tag, d in runs.items():
        for n, L in {'own weight': [], 'test load 315 lb': test_load(t=d.t)}.items():
            for mat in ('low', 'mid'):
                best = 0
                for f in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0):
                    ok, lost = progressive(d, L, f, mat)
                    if not ok: break
                    best = f
                res['collapse'][f'{tag}|{n}|{mat}'] = best; print(f"    {tag:20s} {n:18s} {mat} strength: stands at x{best}" + ('' if ok else f', not at x{f}'), flush=True)
        d.factor()
    print('CREEP SAG of crown, mm/day after the first hours (CRREL fit; old Crocus number in brackets)'); res['sag'] = {}; d = runs['collar']
    for rho in (400, 450, 480, 550):
        u, _ = d.solve([], rho=rho); U = -u[d.th > 65, 2].mean()
        for Tc in (-9, -3, -0.5):
            s = U/crrel_viscosity(rho, Tc)*86400*1000; o = U/crocus_viscosity(rho, Tc)*86400*1000; p = U*crrel_primary(rho)*1000
            res['sag'][f'{rho}|{Tc}'] = dict(mm_day=s, crocus=o, first_hours_mm=p); print(f'    {rho} kg/m3 {Tc} C: {s:.1f} ({o:.2f}), plus {p:.1f} mm once at the start')
    json.dump(res, open(os.path.join(os.path.dirname(__file__), '..', 'out', 'structure.json'), 'w'), indent=1)
