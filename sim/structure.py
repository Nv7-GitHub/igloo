"""Two independent checks of the dome.
1. Thrust line (masonry limit analysis): assumes ZERO tensile strength everywhere and no hoop help.
2. 3D finite elements (elastic) with the doorway and skylight cut out, for stresses and creep sag.
"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'design'))
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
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
    def __init__(self, melt=0.0, nr=4, nt=36, npsi=144, door=True):
        self.t = T-melt; R = (RM+np.linspace(0, self.t, nr+1)); th = rad(np.linspace(0, 72, nt+1)); ps = np.linspace(0, 2*np.pi, npsi+1)[:-1]
        TT, PP, RR = np.meshgrid(th, ps, R, indexing='ij'); r = RR*np.cos(TT)-E
        X = np.stack([r*np.cos(PP), r*np.sin(PP), RR*np.sin(TT)], -1).reshape(-1, 3)
        idx = lambda i, j, k: (i*npsi+(j % npsi))*(nr+1)+k
        I, J, K = [q.ravel() for q in np.meshgrid(range(nt), range(npsi), range(nr), indexing='ij')]
        el = np.column_stack([idx(I,J,K),idx(I,J,K+1),idx(I,J+1,K+1),idx(I,J+1,K),idx(I+1,J,K),idx(I+1,J,K+1),idx(I+1,J+1,K+1),idx(I+1,J+1,K)])
        c = X[el].mean(1); keep = ~(in_door(c[:,1], c[:,2]) & (c[:,0] > 0)) if door else np.ones(len(el), bool)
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
        self.lu = sla.splu(self.K[self.free][:,self.free], permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True))
    def B(self, g):
        B = np.zeros((len(g),6,24))
        for a in range(8):
            x, y, z = g[:,0,a], g[:,1,a], g[:,2,a]
            B[:,0,3*a]=x; B[:,1,3*a+1]=y; B[:,2,3*a+2]=z; B[:,3,3*a]=y; B[:,3,3*a+1]=x; B[:,4,3*a+1]=z; B[:,4,3*a+2]=y; B[:,5,3*a]=z; B[:,5,3*a+2]=x
        return B
    def solve(self, loads=(), rho=RHO):
        """loads: list of (point_in, radius_in, force_vector_N) pressed on outer-surface nodes."""
        f = np.zeros(self.X.size); f[2::3] = -self.w*rho*G
        rr = np.hypot(np.hypot(self.X[:,0], self.X[:,1])+E, self.X[:,2]); out = rr > RM+self.t-1e-6
        for p, rad_, F in loads:
            s = np.where(out & (np.linalg.norm(self.X-np.array(p), axis=1) < rad_))[0]
            assert len(s) > 2, len(s)
            for i in range(3): f[s*3+i] += F[i]/len(s)
        u = np.zeros_like(f); u[self.free] = self.lu.solve(f[self.free])
        sg = np.einsum('kl,elj,ej->ek', self.D, self.Bc, u[self.dof]); S = np.zeros((len(sg),3,3))
        for (i,j),k in zip([(0,0),(1,1),(2,2),(0,1),(1,2),(0,2)], range(6)): S[:,i,j]=S[:,j,i]=sg[:,k]
        pr = np.linalg.eigvalsh(S); return u.reshape(-1,3), pr

def surf(th, psi, t=T):   # point on the outer surface
    R = RM+t; r = R*np.cos(rad(th))-E; return (r*np.cos(psi), r*np.sin(psi), R*np.sin(rad(th)))

def viscosity(rho, Tc):   # Crocus snowpack model (Vionnet et al. 2012), Pa.s
    return 7.62237e6*(rho/250)*np.exp(0.1*(-Tc)+0.023*rho)

if __name__ == '__main__':
    res = {}
    print('THRUST LINE (no tension, no hoop help)')
    TL = {}
    for name, kw in {'own weight, full wall':{}, 'melted: 2 in gone outside':dict(tw_out=6), 'melted: 4 in gone outside':dict(tw_out=4),
                     '315 lb on crown':dict(P=315*LB*G), '315 lb + 2 in melted':dict(P=315*LB*G,tw_out=6), '630 lb on crown':dict(P=630*LB*G)}.items():
        r = thrust(**kw); TL[name] = r['frac']; print(f"  {name:28s} uses {100*r['frac']:.0f}% of wall, H={r['H']:.0f} N/rad")
    res['thrust'] = TL
    man = 150*LB*G; person = lambda th, psi: [(surf(th,psi), 6.5, (0,0,-man))]
    cases = {'self': [], 'strap test 315 lb': [(surf(70,np.pi/2),5,(0,0,-315*LB*G/2)),(surf(70,-np.pi/2),5,(0,0,-315*LB*G/2))],
             'you stand on crown edge 150 lb': person(66,0), 'you stand on side 150 lb': person(45,np.pi/2), 'you stand above door 150 lb': person(40,0),
             'you fall against wall 150 lb sideways': [(surf(30,np.pi/2),6.5,(0,-man,0))],
             'drifted heavy snow, one side': [(surf(45,p),9,(0,0,-man)) for p in (.9,1.57,2.2)]}
    d = Dome(); print('elements', len(d.el), 'volume m3', round(d.vol,3), 'weight lb', round(d.vol*RHO/LB)); res['weight_lb']=d.vol*RHO/LB
    for tag, dome in (('8in', d), ('5in', Dome(melt=3))):
        for n, L in cases.items():
            if tag == '5in' :
                L=[((np.array(p)*[1,1,1]).tolist() if False else surf(np.degrees(np.arcsin(p[2]/(RM+T))),np.arctan2(p[1],p[0]),5),r+1,F) for p,r,F in L]
            u, pr = dome.solve(L); w = u[:,2]
            q = lambda x, p: np.percentile(x, p)
            top = dome.th > 65
            res[f'{tag}|{n}'] = dict(tension_kPa=pr[:,2].max()/1e3, tension99=q(pr[:,2],99)/1e3, comp_kPa=-pr[:,0].min()/1e3, crown_u=-w[top].mean())
            print(f"  {tag} {n:40s} max tension {pr[:,2].max()/1e3:5.1f} (99% below {q(pr[:,2],99)/1e3:4.1f}) kPa, max compression {-pr[:,0].min()/1e3:5.1f} kPa")
            if tag=='8in': np.savez(f'/tmp/claude-0/s/862869327566/scratchpad/fe_{list(cases).index(n)}.npz', X=dome.X, el=dome.el, pr=pr, u=u)
    print('CREEP SAG of crown (E -> 3*viscosity), mm/day'); res['sag'] = {}
    for rho in (350, 400, 480):
        for Tc in (-8,-3,-0.5):
            u, _ = d.solve([], rho=rho); s = -u[d.th > 65,2].mean()/(3*viscosity(rho,Tc))*86400*1000
            res['sag'][f'{rho}|{Tc}'] = s; print(f'  density {rho}, {Tc} C: {s:.2f}')
    json.dump(res, open('out/structure.json','w'), indent=1)
