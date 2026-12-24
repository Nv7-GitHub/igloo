# Design notes

## Why this shape
| | Old dome | This |
|---|---|---|
| Blocks to cast | 76 plus 12 spares | 0 |
| Laser-cut parts | 226 | 0 |
| Days on the field before sleeping | 9 | 3 |
| Sleeps | 1 | 2 |
| Peak tension, own weight | 3.5 kPa | 1.3 kPa |
| Winters with a long enough cold spell | 22 of 47 | 35 of 47 alone, 29 for two |
| Cost | $197 | $187 |

Also considered:
- A bowed roof: more tension when stood on. A steeper, 48 in wide version is stronger (0.51 instead of 0.68 with 300 lb on top) but fits one.
- A pile dug out by hand: no form, but someone digs under unproven snow.
- An inflatable form: probably sags unevenly.
- A raised bed with a low tunnel, as in a real igloo: the sloping walls take away about 1.4 in of width per inch of height, so two would no longer fit. Doors plus windbreaks do the job here.

## Simulated (`shelter.py`, `results.json`)
Snow standing alone, both ends free. Strength is the weakest igloo snow in the papers: Handy, cohesion 4.9 kPa, 33 degrees.
Sources with pages are in [old_dome/docs/assumptions.md](old_dome/docs/assumptions.md).

| Share of that strength used | Full | 4 in melted | 6 in melted |
|---|---|---|---|
| Own weight | 0.61 | 0.62 | 0.95 |
| 300 lb on top, middle | 0.68 | 0.77 | 0.99 |
| 300 lb, 24 in from an end | 0.78 | 0.83 | **1.07** |
| 300 lb right at an end | **1.45** | **1.80** | **2.28** |

- So stand only in the middle, 2 ft or more from the ends. A finer mesh raises these by up to about 10%.
- With failed snow removed step by step, it carries 1.5 times all loads at full thickness, but only 1 time with 300 lb on top and 4 in melted.
- Sag at 400 kg/m3: 0.3 in a day at 16 F, 0.65 at 27 F, 0.9 near melting.
- Warmth above outside: about 8 F with one sleeper, 15 F with two.
- CO2 after 8 h with two: 1,400 ppm; 2,400 with one end buried; 10,000 with the other end 80% blocked too; 90,000 sealed, which is deadly.
- The form carrying all the snow: 2x4 legs at 1,120 psi of about 1,500 allowed. OSB at 381 in-lb/ft of 385 allowed (443 with the usual snow allowance), so use nothing thinner.
  Allowed values are from memory of standard lumber and panel tables, not looked up. Loads are a hand estimate.

## Guesses
- Stamped snow at 400 kg/m3 (the bucket check), sideways push on the form at half the weight, snow staying put at a 52 degree slope, 13 L/h of CO2 each, hours of work.
- That the snow lets go cleanly when the wood drops. The plastic sheet is there for that.
- Not simulated: wind, including how well the windbreaks work, soft ground, uneven packing, the end boards.
- Prices came from a Washington state store page. The CO2 monitor price is not live.

## Run
```bash
pip install numpy scipy pandas shapely
```
```bash
python3 shelter.py && python3 weather.py
```
```bash
blender -b -P render.py -- stills
```
The video uses `-- anim`, then ffmpeg on `out/frames`. PDFs are kept out of git because the repo is public.
