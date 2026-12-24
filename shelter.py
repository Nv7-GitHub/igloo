"""Snow shelter: a straight tunnel with an A-shaped inside, piled over a wooden form. All sizes in inches.
Run: python3 shelter.py   -> strength, warmth, air and weather checks, saved to results.json"""
import os, sys, json, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R+'/old_dome/sim', R+'/old_dome/design']
from structure import Dome, STRENGTH, mohr, crrel_viscosity, G, LB, IN      # same solver and paper strengths as the dome
LEG, LENGTH, DROP = 56., 96., 3.0          # A-frame leg, tunnel length, how far the form is lowered
FOOT = 2.0                                 # square-cut feet hold the bottom edge of the panels this far off the ground
CROWN, BASE, TOPW = 12., 24., 7.           # snow over the ridge, snow at the foot, half width of the flat top
W = 32.; H = np.sqrt(LEG**2-W**2)          # half width and height of the A: feet 64 in apart, room for two
RHO = 400.                                 # shovelled and stamped snow, kg/m3 (guess: weigh a bucket)

def resample(P, n):
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, s[-1], n+1)
    return np.c_[np.interp(t, s, P[:,0]), np.interp(t, s, P[:,1])]
def outline(melt=0.):
    """Half section of the snow after the form drops: inner and outer line, foot to top."""
    top = H+FOOT+DROP+CROWN-melt
    return [[W, 0], [W, FOOT+DROP], [0, H+FOOT+DROP]], [[W+BASE-melt, 0], [TOPW-.3*melt, top], [0, top]]
class Vault(Dome):
    """Snow standing alone, form lowered, both ends free. x across, y along, z up."""
    def __init__(s, melt=0., nr=6, na=28, nz=24):
        i, o = outline(melt); s.H = o[-1][1]; i, o = resample(i, na), resample(o, na)
        I, O = (np.vstack([q, q[-2::-1]*[-1, 1]]) for q in (i, o)); m = len(I); f = np.linspace(0, 1, nr+1)
        s.X = np.array([[p[0], y, p[1]] for y in np.linspace(0, LENGTH, nz+1) for a, b in zip(I, O) for p in (a*(1-g)+b*g for g in f)])
        ix = lambda j, a, k: (j*m+a)*(nr+1)+k; J, Q, K = [q.ravel() for q in np.meshgrid(range(nz), range(m-1), range(nr), indexing='ij')]
        s.el = np.column_stack([ix(J+d, Q+b, K+c) for d in (0, 1) for b, c in ((0, 0), (0, 1), (1, 1), (1, 0))]); s.c = s.X[s.el].mean(1); s.th = s.X[:,2]; s.assemble()
    def solve(s, loads=(), rho=RHO):
        f = np.zeros(s.X.size); f[2::3] = -s.w*rho*G
        for y, F in loads:                                        # F newtons on a board 14 in across, y inches from the end
            q = np.where((abs(s.X[:,2]-s.H) < 1e-6) & (np.hypot(s.X[:,0], s.X[:,1]-y) < 7.1))[0]; assert len(q) > 1; f[q*3+2] -= F/len(q)
        u = np.zeros_like(f); u[s.free] = s.back(f[s.free]); g = np.einsum('kl,elj,ej->ek', s.D, s.Bc, u[s.dof]); T = np.zeros((len(g), 3, 3))
        for (i, j), k in zip([(0,0),(1,1),(2,2),(0,1),(1,2),(0,2)], range(6)): T[:,i,j] = T[:,j,i] = g[:,k]
        return u.reshape(-1, 3), np.linalg.eigvalsh(T)
def survives(d, loads, mat, factors=(1, 1.5, 2, 3, 4, 5)):
    """Largest multiple of ALL load carried with failed snow removed step by step."""
    best = 0
    for F in factors:
        alive = np.ones(len(d.el), bool); ok = False
        for _ in range(40):
            d.factor(alive); m = mohr(d.solve([(y, p*F) for y, p in loads], RHO*F)[1], **STRENGTH[mat]); bad = np.where(alive & (m > 1))[0]
            if not len(bad): ok = True; break
            alive[bad[np.argsort(-m[bad])][:max(1, len(alive)//50)]] = False
            if alive.mean() < .85: break
        if not ok: break
        best = F
    d.factor(); return best

if __name__ == '__main__':
    out = {}; P = 300*LB*G
    print('SNOW ALONE, form lowered. use = share of the weakest paper strength (Handy) at the worst point')
    for name, k in {'full': {}, '4 in melted': dict(melt=4.), '6 in melted': dict(melt=6.), 'fine mesh': dict(nr=9, na=42)}.items():
        d = Vault(**k); out[name] = r = dict(lb=d.vol*RHO/LB, m3=d.vol); print(f' {name}: {r["lb"]:.0f} lb, {d.H:.0f} in tall')
        for n, L in {'own weight': [], '300 lb mid': [(48, P)], '300 lb 24 in from end': [(24, P)], '300 lb 12 in from end': [(12, P)], '300 lb at end': [(3, P)]}.items():
            u, pr = d.solve(L); m = mohr(pr, **STRENGTH['low']); r[n] = dict(tension=pr[:,2].max()/1e3, compression=-pr[:,0].min()/1e3, use=m.max())
            if name in ('full', '4 in melted') and n in ('own weight', '300 lb mid'): r[n]['survives'] = survives(d, L, 'low')
            print(f'   {n:22s}', ' '.join(f'{a} {b:.2f}' for a, b in r[n].items()), flush=True)
    d = Vault(); out['sag'] = {}
    for rho in (350, 400, 450):
        U = -d.solve([], rho)[0][abs(d.X[:,2]-d.H) < 1e-6, 2].mean()
        for T in (-9, -3, -.5): out['sag'][f'{rho}|{T}'] = s = U/crrel_viscosity(rho, T)*86400e3; print(f' sag {rho} kg/m3 {T} C: {s:.1f} mm/day')
    # the wooden form carrying all the snow (before lowering, or if the snow ever fails)
    q = max((np.interp(x, [TOPW, W+BASE], [d.H, 0])-(H+FOOT+DROP)*(1-x/W))*IN*RHO*G for x in np.linspace(TOPW, W-2, 40))*(.25+.5*.75)/47.88   # psf square to the panel; sideways push taken as half the weight
    leg = q*32/12*(LEG/12)**2/8*12/3.06; pan = q*(30.5/12)**2/8*12; out['form'] = dict(psf=q, leg_psi=leg, panel_inlb_ft=pan)
    print(f' form: {q:.0f} psf, 2x4 legs {leg:.0f} psi (allowed about 1500: No.2 SPF 875 x 1.5 size x 1.15 snow), OSB {pan:.0f} in-lb/ft (7/16 in is allowed about 385, 443 for snow)')
    # warmth
    ks = 2.5e-6*RHO**2-1.23e-4*RHO+.024; i, o = outline(); ft2 = .0929
    t = 15*IN                                                     # average snow thickness square to the wall
    wall = 2*LEG*LENGTH*IN**2/(1/8+.011/.13+.15+t/ks+1/20); ends = 2*W*H*IN**2/(1/8+.011/.13+1/20); floor = 2*W*LENGTH*IN**2/(1/8+1+.3)*.5; vent = 12*.335
    tot = wall+ends+floor+vent; out['warmer_F'] = {n: 75*n/tot*1.8 for n in (1, 2)}
    print(f' heat loss W/K: snow walls {wall:.1f}, wooden ends {ends:.1f}, floor {floor:.1f}, air {vent:.1f} -> warmer inside by {out["warmer_F"][1]:.0f} F alone, {out["warmer_F"][2]:.0f} F with two')
    # air: each end has a triangle 6 in tall above the door and a 1.5 x 48 in gap below it. 13 L/h of CO2 per sleeper
    vol = W*H*LENGTH*IN**3; top = 6*6*W/H*IN**2; bot = 72*IN**2; out['co2'] = {}
    for n in (1, 2):
        for name, (a, b, dT) in {'all open': (2*top, 2*bot, 3), 'one end buried': (top, bot, 3), 'one end buried, almost no warmth': (top, bot, 1), 'one end buried, other 80% blocked': (.2*top, .2*bot, 3)}.items():
            q = .6/np.sqrt(1/a**2+1/b**2)*np.sqrt(2*9.81*.75*dT/268)*3600; c = 420+13e3*n/q*(1-np.exp(-q/vol*8)); out['co2'][f'{n}|{name}'] = c; print(f' CO2 after 8 h, {n} sleeping, {name}: {c:.0f} ppm')
        out['co2'][f'{n}|sealed'] = c = 420+13e3*n*8/vol; print(f' CO2 after 8 h, {n} sleeping, sealed: {c:.0f} ppm')
    json.dump(out, open(R+'/results.json', 'w'), indent=1, default=float)
