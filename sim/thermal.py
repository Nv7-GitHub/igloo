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
def ua(t_in=8., vent=13.):       # t inches, vent m3/h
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
# 3. CO2, sleeping person 13 L/h
def co2(ach_m3h, hrs=8): 
    q = ach_m3h; g = 13e3; ss = g/q; return 420+ss*(1-np.exp(-q/V*hrs))
res['co2'] = {v: co2(v) for v in (.5,2,5,13)}; print('CO2 ppm after 8 h by vent flow m3/h', {a: round(b) for a,b in res['co2'].items()})
g=9.81; dT=4; h=1.2; Av=3*np.pi*(.5*IN)**2                      # 3 one-inch skylight holes, stack flow
flow = .6*Av/np.sqrt(1)*np.sqrt(2*g*h*dT/268)*3600; res['vent_flow']=flow; print(f'stack flow through 3x1 in holes {flow:.1f} m3/h -> CO2 {co2(flow):.0f} ppm'); res['co2_design']=co2(flow)
# 4. Melt off the outside: degree-day factor 4 mm water/C/day, exposed, and x0.35 under white tarp
for f in (35,40,45,50):
    m = 4*C(f)/RHO*1000/25.4; res.setdefault('melt',{})[f]=m; print(f'  day averaging {f}F: {m:.1f} in/day of wall lost bare, {m*.5:.1f} shaded')
json.dump(res, open('out/thermal.json','w'), indent=1)
