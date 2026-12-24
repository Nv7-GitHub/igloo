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
| Cost | $197 | $183 |

Also considered:
- Room for two (64 in wide, 96 in long): works, but needs 3,000 lb of snow and 5 sheets of OSB.
- Thinner walls (8 in over the peak, 16 in at the foot): 1,420 lb, but a warm day costs much more of its strength.
- Four frames instead of five: 3D Builds fails the roof sheet at its screw holes.
- A pile dug out by hand: no form, but someone digs under unproven snow.
- A raised bed with a low tunnel, as in a real igloo: the sloping walls leave no width for it.

## Force checks
Two separate methods, **and they disagree**. Both use snow standing alone with both ends free, at 400 kg/m3, and the weakest igloo snow in the papers:
Handy, cohesion 4.9 kPa, 33 degrees. Sources with pages are in [SOURCES.md](SOURCES.md).

| Case | 3D Builds: safety factor (wants 1.5 for snow, 1 for wood) | `shelter.py`: share of strength used (over 1 fails) | Figure |
|---|---|---|---|
| Snow alone | **0.42, fails** | 0.44 | [1](figures/1_snow_alone.png) |
| 300 lb on top, middle | **0.30, fails** | 0.60 | [2](figures/2_stand_middle.png) |
| 300 lb, 24 in from an end | **0.30, fails** | 0.63 | [3](figures/3_stand_24in.png) |
| 300 lb right at an end | **0.17, fails** | **1.7 to 2.5, fails** | [4](figures/4_stand_at_end.png) |
| 3 in melted, 300 lb middle | **0.17, fails** | 0.69 | [5](figures/5_melted_stand_middle.png) |
| Wood leg under all the snow | 1.41, estimated pass | 0.27 of allowed | [6](figures/6_wood_leg.png) |
| Roof sheet under all the snow | 1.79, rough estimate | 0.37 of allowed | [7](figures/7_roof_sheet.png) |

**Why they disagree.** Snow is weak when pulled and several times stronger when squeezed. 3D Builds takes one strength number, so it was given the weak pull limit, 5.3 kPa.
Most of the stress here is squeeze, which `shelter.py` allows more of. `shelter.py` suits snow better, but by the 3D Builds rule it would fail these cases too.
**So neither one proves the snow is strong enough. The weight test on the field has to.** At an end, the range is for a load 3 in from the end and at the very end.

![Snow alone](figures/1_snow_alone.png)
![300 lb in the middle](figures/2_stand_middle.png)
![300 lb, 24 in from an end](figures/3_stand_24in.png)
![300 lb right at an end](figures/4_stand_at_end.png)
![3 in melted, 300 lb in the middle](figures/5_melted_stand_middle.png)
![Wood leg](figures/6_wood_leg.png)
![Roof sheet](figures/7_roof_sheet.png)

More from `shelter.py`:
- A finer mesh raises its numbers by up to about 11%. With 5 in melted, 300 lb 24 in from an end is **1.02, over the limit**.
- With failed snow removed step by step, it carries 1.5 times all loads with 300 lb on top, but only 1 time once 3 in has melted.
- Sag at 400 kg/m3: 0.2 in a day at 16 F, 0.4 at 27 F, 0.5 near melting.
- Allowed wood stresses are from memory of standard tables, not looked up. Loads on the wood are a hand estimate, resting snow only.

## Air and warmth (`shelter.py`)
One sleeper, 8 hours, no wind, 13 L/h of CO2. The alarm goes at 3,000 ppm or lower, and 5,000 means get out.

| Vents | CO2, ppm |
|---|---|
| All open | 700 |
| One end shut | 1,000 |
| Both low gaps blocked | 1,600 |
| Both low gaps blocked, one end shut | 2,800, or **4,500** if it is barely warmer inside |
| Everything sealed | **84,000, deadly** |

Warmth: about 5 F above outside. Bigger air gaps cost about half of the earlier 11 F.

## What the safety check changed
A separate review of the 3D model found these, and the design was changed:
- Filling the floor with snow could bury the low air gaps. Now there is a clear trench at each end, and the gap above each door is much bigger.
- End walls stood loose once unscrewed. Now they have braces.
- Two people on a small board for the first load test. Now it uses weights.
- The wood was called a safety net without being checked for falling snow. It now has a fifth frame and drops half as far, but is **still not shown to catch a fall**.
- Red spacers were half hidden behind the end walls. The openings are now 46 in wide.
- Plastic ran under the snow's feet, where they could slide. Now it is trimmed.

This check can miss things. Someone qualified should look the design over before it is used.

## Guesses
- **That the wood lets go.** Two loose layers of plastic should slide, but this has not been tried. Hence the home test.
- Stamped snow at 400 kg/m3 (the bucket check), its stiffness, sideways push on the form at half the weight, snow staying put at a 55 degree slope, 13 L/h of CO2, hours of work.
- Not simulated: wind, soft ground, uneven packing, the braces and screws, snow falling onto the wood.
- Prices came from a Washington state store page. The CO2 monitor price is not live, and how cold it can get and still work is unknown.

## Run
```bash
pip install numpy scipy pandas
```
```bash
python3 shelter.py && python3 weather.py
```
PDFs are kept out of git because the repo is public.
