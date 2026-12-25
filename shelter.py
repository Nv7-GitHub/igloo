"""Air inside with one sleeper, no wind, 8 hours. Sizes in inches. The snow's strength is in snow_check.py.
Run: python3 shelter.py   -> saved to results.json"""
import os, json, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); IN = .0254
PEAK, DOOR = 45.8, 36.0                    # top of the room, top of the leaning door
VOL, CO2 = 1.2, 13e3                       # room air less the sleeper, m3. A sleeper breathes out 13 L/h of CO2 (guess)
def holes(z, n, d=3., k=30):               # n round holes centered z up
    s = d*((np.arange(k)+.5)/k-.5); return (z+s)*IN, n*2*np.sqrt(d*d/4-s*s)*d/k*IN**2
def gap(k=200):                            # the open triangle above the door
    z = DOOR+(PEAK-DOOR)*(np.arange(k)+.5)/k; return z*IN, (PEAK-z)*1.156*(PEAK-DOOR)/k*IN**2
def flow(openings, dT, Cd=.6):
    """Fresh air in, m3/s: warm air leaves high, cold air comes in low."""
    z = np.concatenate([o[0] for o in openings]); a = np.concatenate([o[1] for o in openings]); lo, hi = z.min(), z.max()
    for _ in range(60):
        n = (lo+hi)/2; v = Cd*np.sign(z-n)*np.sqrt(2*9.81*dT/268*abs(z-n)); lo, hi = (n, hi) if (v*a).sum() > 0 else (lo, n)
    return (v*a)[v > 0].sum()
if __name__ == '__main__':
    low, high = holes(4, 6), holes(30, 2); out = {}
    for name, o in {'all open': [low, high, gap()]*2, 'one end shut': [low, high, gap()], 'gaps above both doors shut': [low, high]*2, 'one end shut, low holes snowed in at the other': [high, gap()]}.items():
        out[name] = {f'{dT} C warmer inside': 420+CO2/(q := flow(o, dT)*3600)*(1-np.exp(-q/VOL*8)) for dT in (1, 3, 5)}
    out['sealed'] = 420+CO2*8/VOL
    for k, v in out.items(): print(k, v if isinstance(v, float) else [round(x) for x in v.values()])
    json.dump(out, open(R+'/results.json', 'w'), indent=1, default=float)
