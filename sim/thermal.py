"""Freezing time of a flooded mold, comfort inside, CO2, melt rates. SI units, prints US."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'design'))
import numpy as np
from igloo import *
LF, RI, CI = 334e3, 917., 2100.
F = lambda c: c*1.8+32
C = lambda f: (f-32)/1.8
def k_snow(r): return 2.5e-6*r*r-1.23e-4*r+0.024       # Calonne et al. 2011
res = {}

# 1. How long does a block flooded with water take to freeze? 1D enthalpy model, cooled on both faces.
def freeze_hours(phi_water, Tair, d=0.2032, ply=0.0055, h=15., k=2.0, rho=900.):
    n = 40; dx = d/n; H = np.zeros(n); L = phi_water*1000*LF; cp = rho*CI; H[:] = L         # all water at 0C
    U = 1/(1/h+ply/0.13); dt = .2*dx*dx*cp/k; t = 0
    while t < 200*3600:
        Tm = np.where(H >= 0, 0., H/cp); q = -k*np.diff(Tm)/dx
        a = (Tm[0]-Tair)/(1/U+dx/2/k); b = (Tm[-1]-Tair)/(1/U+dx/2/k)
        H[1:-1] += dt/dx*(q[:-1]-q[1:]); H[0] += dt/dx*(-a-q[0]); H[-1] += dt/dx*(q[-1]-b); t += dt
        if H.max() <= 0: return t/3600
    return np.inf
print('Flooded 8 in block, both faces exposed through plywood'); res['freeze'] = {}
for tf in (25, 20, 10):
    h = freeze_hours(.45, C(tf)); w = freeze_hours(.06, C(tf)); res['freeze'][tf] = [h, w]
    print(f'  air {tf}F: flooded {h:.0f} h, packed snow with 6% water {w:.1f} h')

# 2. Overnight comfort: sleeper 75 W, wall conduction, floor, skylight, vent air
R = lambda z: (np.sqrt(RM**2-z**2)-E)*IN
z = np.linspace(0, np.sin(rad(72))*RM, 400); r = R(z); A = np.sum(2*np.pi*(r[1:]+r[:-1])/2*np.hypot(np.diff(r), np.diff(z)*IN)); V = np.trapezoid(np.pi*r*r, z*IN)
print(f'inside wall area {A:.1f} m2, volume {V:.2f} m3'); res['area'], res['vol'] = A, V
def ua(t_in=8., vent=6.):       # t inches, vent m3/h (see section 3)
    k = k_snow(RHO); lm = np.sqrt(1.25)     # mean-area correction for a thick shell
    wall = A/(1/8+t_in*IN/k/lm+1/20); floor = np.pi*(42*IN)**2/(1/8+0.0254/0.029+.3)*.5
    sky = np.pi*(4.5*IN)**2*3; door = 24*23*.0254**2*2.0; return wall, floor, sky, door, vent*.335
def night(tout_f, watts=75., **k): return F(C(tout_f)+watts/sum(ua(**k)))
res['ua'] = dict(zip(('wall','floor','sky','door','vent'), ua())); print('UA W/K', {a: round(b,1) for a,b in res['ua'].items()})
res['night'] = {t: night(t) for t in (0,10,20,30)}
for t in (0,10,20,30): print(f'  outside {t}F -> inside about {night(t):.0f}F')
# wind chill outside vs still air inside (NWS formula, 15 mph)
wc = lambda T,v: 35.74+.6215*T-35.75*v**.16+.4275*T*v**.16
res['windchill'] = {t: wc(t,15) for t in (0,10,20)}
# insulation needed: skin 33C, dry heat loss 40 W/m2 asleep
for t in (10,20,30):
    ti = C(night(t)); clo = (33-ti)/40/.155; res.setdefault('clo',{})[t] = clo; print(f'  outside {t}F: sleeper needs {clo:.1f} clo total')
# 3. CO2. Sleeping adult about 13 L/h (ASSUMPTION, textbook value, not from papers/).
NV, DV, HV = 5, 1.6, 1.2          # holes in the skylight disc, their diameter (in), height above the low inlet (m)
def co2(q, hrs=8, gen=13e3): return 420+gen/q*(1-np.exp(-q/V*hrs))
def stack(n=NV, dia=DV, dT=3.0, inlet_ratio=2.5, cd=.6):
    """Warm air out of the top holes, cold air in by the door vent. Two openings in series. m3/h."""
    a = n*np.pi*(dia/2*IN)**2; ai = a*inlet_ratio; ae = 1/np.sqrt(1/a**2+1/ai**2); return cd*ae*np.sqrt(2*9.81*HV*dT/268)*3600
res['co2'] = {v: co2(v) for v in (.5,2,5,13)}; res['co2_design'] = {}
for name, k in {'old: 3 holes of 1 in':dict(n=3,dia=1.), 'design: 5 holes of 1.6 in, 25 sq in low inlet':{}, 'design, 3 of 5 holes frosted shut':dict(n=2,inlet_ratio=6.25),
                'design, inlet 80% blocked by snow':dict(inlet_ratio=.5), 'design, only 1 C warmer inside':dict(dT=1.)}.items():
    q = stack(**k); res['co2_design'][name] = dict(flow=q, ppm=co2(q)); print(f'  {name}: {q:.1f} m3/h -> {co2(q):.0f} ppm after 8 h')
sealed = 13e3*8/V+420; res['co2_design']['sealed'] = sealed; print(f'  everything sealed, 8 h: {sealed:.0f} ppm = {sealed/1e4:.1f}% (dangerous)')
# check of the wall model: Kershaw et al. 1996 p.336 measured 2.24 W/m2/C through 14.7 cm walls (Table 3 density 377-416)
km = 1/(1/8+.147/k_snow(400)+1/20); res['wall_check'] = dict(model=km, measured=2.24); print(f'wall loss check: model {km:.2f}, Kershaw measured 2.24 W/m2/C')
# 4. Melt off the outside. Degree-day factor: USDA NEH Part 630 ch.11: 2.74 mm water/C/day typical, range 1.6 to 6.0. No credit for a tarp: no source.
for f in (35,40,45,50):
    m = {d: d*C(f)/RHO*1000/25.4 for d in (1.6, 2.74, 4.0, 6.0)}; res.setdefault('melt',{})[f] = m; print(f'  day averaging {f}F: {m[2.74]:.1f} in/day typical, {m[6.0]:.1f} worst (planning value {m[4.0]:.1f})')
json.dump(res, open(os.path.join(os.path.dirname(__file__), '..', 'out', 'thermal.json'), 'w'), indent=1)
