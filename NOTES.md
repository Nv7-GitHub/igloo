# Design notes

## Why this shape
| | Old dome | This |
|---|---|---|
| Blocks to cast | 76 plus 12 spares | 0 |
| Laser-cut parts | 226 | 0 |
| Snow in the shelter | 2,070 lb, molded | 1,770 lb, shoveled |
| Days on the field before sleeping | 9 | 3 |
| Peak tension, own weight | 3.5 kPa | 0.8 kPa |
| Winters with a long enough cold spell | 22 of 47 | 34 of 47 |
| Cost | $197 | $157 |

Also considered:
- Room for two (64 in wide, 96 in long): works, but needs 3,000 lb of snow and 5 sheets of OSB.
- Thinner walls (8 in over the peak, 16 in at the foot): 1,420 lb, but a warm day costs much more of its strength.
- Three frames instead of four: overloads the roof sheets by about 30%.
- A pile dug out by hand: no form, but someone digs under unproven snow.
- A raised bed with a low tunnel, as in a real igloo: the sloping walls leave no width for it.

## Simulated (`shelter.py`, `results.json`)
Snow standing alone, both ends free. Strength is the weakest igloo snow in the papers: Handy, cohesion 4.9 kPa, 33 degrees.
Sources with pages are in [old_dome/docs/assumptions.md](old_dome/docs/assumptions.md).

| Share of that strength used | Full | 3 in melted | 5 in melted |
|---|---|---|---|
| Own weight | 0.45 | 0.46 | 0.60 |
| 300 lb on top, middle | 0.60 | 0.70 | 0.82 |
| 300 lb, 24 in from an end | 0.64 | 0.84 | **1.02** |
| 300 lb right at an end | **1.68** | **1.90** | **2.15** |

- So stand only in the middle, 2 ft or more from the ends. A finer mesh raises these by up to about 11%.
- With failed snow removed step by step, it carries 1.5 times all loads with 300 lb on top, but only 1 time once 3 in has melted.
- Sag at 400 kg/m3: 0.2 in a day at 16 F, 0.4 at 27 F, 0.55 near melting.
- Warmth: about 11 F above outside.
- CO2 after 8 h: 1,100 ppm; 1,800 with one end buried; 7,400 with the other end 80% blocked too; 92,000 sealed, which is deadly.
- The form carrying all the snow: 2x4 legs at 540 psi of about 1,500 allowed, OSB at 253 in-lb/ft of 385 allowed.
  Allowed values are from memory of standard lumber and panel tables, not looked up. Loads are a hand estimate.

## Guesses
- **That the wood lets go.** Two loose layers of plastic should slide, but this has not been tried. Hence the home test.
- Stamped snow at 400 kg/m3 (the bucket check), sideways push on the form at half the weight, snow staying put at a 55 degree slope, 13 L/h of CO2, hours of work.
- Not simulated: wind, including how well the windbreak works, soft ground, uneven packing, the end walls.
- Prices came from a Washington state store page. The CO2 monitor price is not live.

## Run
```bash
pip install numpy scipy pandas shapely pillow
```
```bash
python3 shelter.py && python3 weather.py
```
```bash
blender -b -P render.py -- stills
```
```bash
blender -b -P render.py -- anim && python3 captions.py
```
The video needs ffmpeg. PDFs are kept out of git because the repo is public.
