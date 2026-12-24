"""3D finite-element solver and snow material laws used by shelter.py. Sources with pages: SOURCES.md."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import reverse_cuthill_mckee
from scipy.linalg import cholesky_banded, cho_solve_banded
G, IN, LB, rad = 9.81, 0.0254, 0.45359237, np.radians

def hexB():
    g = 1/np.sqrt(3); s = np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
    pts = s*g; dN = np.array([[[s[a,j]*np.prod([1+s[a,m]*p[m] for m in range(3) if m != j])/8 for a in range(8)] for j in range(3)] for p in pts])
    Nn = np.array([[np.prod(1+s[a]*p)/8 for a in range(8)] for p in pts]); return dN, Nn
class Solid:
    """Elastic brick mesh. A subclass sets X (nodes, in), el (elements), th (0 = fixed to the ground), then calls assemble()."""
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

STRENGTH = {'low':  dict(c=4.9, phi=33.0),    # Handy 1973 p.279, snow of a real igloo: qu = 18 kPa. The design basis.
            'mid':  dict(c=9.8, phi=33.0)}    # same friction, cohesion doubled: qu = 36 kPa, about what Fukue measured after 2 h
def mohr(pr, c, phi):
    """Mohr-Coulomb use of strength (1 = failure). pr: principal stresses in Pa, tension positive, ascending."""
    s = np.sin(rad(phi)); return (pr[:,2]*(1+s)-pr[:,0]*(1-s))/(2*c*1e3*np.cos(rad(phi)))

def crrel_viscosity(rho, Tc):
    """Axial (uniaxial) viscosity, Pa.s: 1/B from ERDC/CRREL TR-20-4 eqs 8, 17, 19 and Table 1. Fit scatter is large (R2 0.44)."""
    return 1/(3.693e76*rho**-27.80*np.exp(-1145.23e3*rho**-0.69/(1.987*(Tc+273.15))))
