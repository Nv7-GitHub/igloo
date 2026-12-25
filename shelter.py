"""Air, warmth and the load on the wood. Sizes in inches. The snow's strength is in snow_check.py.
Run: python3 shelter.py   -> saved to results.json"""
import os, json, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); G, IN, LB = 9.81, .0254, .45359237
LEG, LENGTH, W = 44., 80., 23.; H = np.sqrt(LEG**2-W**2)     # A-frame leg, tunnel length, half width, height: feet 46 in apart, room for one
RHO, SNOW = 400., 11.                                        # packed snow, kg/m3 (guess: weigh a bucket), and its average thickness square to the wall
VENT, BLOCK = 12.5, 1.5                                      # sawn off the door's tip; height of the blocks the door stands on
WOOD = 48.                                                   # lb/sq ft square to the roof: deepest snow on a leg plus 2 in spare before shaving, sideways push taken as half the weight

if __name__ == '__main__':
    out = {}
    leg = WOOD*20/12*(LEG/12)**2/8*12/3.06; pan = WOOD*(19.3/12)**2/8*12; out['wood'] = dict(psf=WOOD, leg_psi=leg, panel_inlb_ft=pan)
    print(f'wood, by hand: 2x4 legs {leg:.0f} psi (allowed about 1500), OSB {pan:.0f} in-lb/ft (allowed about 443)')
    def flow(ends, dT, low=True, Cd=.6):
        """Fresh air in, m3/s: warm air leaves high, cold air comes in low, with no wind."""
        h = VENT-BLOCK; z1 = (np.arange(400)+.5)/400*h; z2 = (np.arange(60)+.5)/60*BLOCK
        z = np.r_[32-h+z1, z2]*IN; a = np.r_[46*(h-z1)/32*h/400, np.full(60, 36.*BLOCK/60)*low]*IN**2*ends; lo, hi = 0., 32*IN
        for _ in range(60):                                  # find the height where air stops leaving and starts coming in
            n = (lo+hi)/2; v = Cd*np.sign(z-n)*np.sqrt(2*G*dT/268*abs(z-n)); lo, hi = (n, hi) if (v*a).sum() > 0 else (lo, n)
        return (v*a)[v > 0].sum()
    vol = 1.24; out['co2'] = {}                              # room air less the sleeper, m3. 13 L/h of CO2 per sleeper, 8 hours
    for name, k in {'all open': (2, 3), 'one end shut': (1, 3), 'both low gaps blocked': (2, 3, False),
                    'both low gaps blocked, one end shut': (1, 3, False), 'both low gaps blocked, one end shut, almost no warmth': (1, 1, False)}.items():
        q = flow(*k)*3600; out['co2'][name] = c = 420+13e3/q*(1-np.exp(-q/vol*8)); print(f'CO2, {name}: {c:.0f} ppm')
    out['co2']['sealed'] = c = 420+13e3*8/vol; print(f'CO2, sealed: {c:.0f} ppm')
    ks = 2.5e-6*RHO**2-1.23e-4*RHO+.024
    wall = 2*LEG*LENGTH*IN**2/(1/8+.011/.13+.15+SNOW*IN/ks+1/20); ends = 2*W*H*IN**2/(1/8+.011/.13+1/20); floor = 2*W*LENGTH*IN**2/(1/8+1+.3)*.5; dT = 3.
    for _ in range(50): vent = flow(2, dT)*1300; dT = .5*dT+.5*75/(wall+ends+floor+vent)
    out['warmer_F'] = dT*1.8; print(f'warmer inside by {dT*1.8:.0f} F'); json.dump(out, open(R+'/results.json', 'w'), indent=1, default=float)
