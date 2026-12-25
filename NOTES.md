# Design notes

## Why this shape
| | Old dome | This |
|---|---|---|
| Blocks to cast | 76 plus 12 spares | 0 |
| Laser-cut parts | 226 | 0 |
| Snow in the shelter | 2,070 lb, molded | 2,010 lb, shoveled and shaved |
| Days on the field before sleeping | 9 | 3 |
| Peak pull, own weight | 3.5 kPa | 0.6 kPa |
| Winters with a long enough cold spell | 22 of 47 | 34 of 47 |
| Cost | $197 | $177 |

Also considered:
- Room for two (64 in wide, 96 in long): works, but needs 3,000 lb of snow and 5 sheets of OSB.
- Wooden end walls left on: simpler, but it looked like a shed. Now they are molds that come off, and the snow is shaved round.
- Four other rounded shapes at about the same weight: none did better with 300 lb on top.
- Four frames instead of five: 3D Builds fails the roof sheet at its screw holes.
- A pile dug out by hand: no form, but someone digs under unproven snow.
- A raised bed with a low tunnel, as in a real igloo: the sloping walls leave no width for it.

## Force checks
**Why the first check was wrong.** 3D Builds judges a part by one strength number. I had given it how easily snow pulls apart, but most of this snow is squeezed, and squeezed snow is several times stronger. I had also put the 300 lb on four small spots, not on the whole board.
Its stresses were fine: a separate solve of the same shape gave a peak of 12.9 kPa against its 12.6.

So the snow is now solved on the exact 3D model shape in [snow_check.py](snow_check.py), with a strength rule made for snow. The numbers are for the weakest igloo snow in the papers (Handy, cohesion 4.9 kPa, 33 degrees), at 400 kg/m3, with the wood holding nothing. Sources are in [SOURCES.md](SOURCES.md).
**The mark, set before solving: it still stands at 1.5 times all load, after crumbled snow is taken away.** Fixing the rule did not turn it into a pass with a person on top.

| Case | Strength used at the worst spot | Stands at, usual snow | Stands at, snow that pulls apart at 1.5 kPa | Figure |
|---|---|---|---|---|
| Snow alone | 0.78 | 1.5, pass | 1.5, pass | [1](figures/1_snow_alone.png) |
| 300 lb, middle | 0.87 | **1.25, miss** | **1.0, miss** | [2](figures/2_stand_middle.png) |
| 300 lb, 24 in from an end | 0.98 | **1.0, miss** | **0.75, falls** | [3](figures/3_stand_24in.png) |
| 300 lb at an end | 1.13 | **1.0, miss** | **0.5, falls** | [4](figures/4_stand_at_end.png) |
| 3 in melted, snow alone | 0.70 | 1.5, pass | 1.5, pass | [5](figures/5_melted_snow_alone.png) |
| 3 in melted, 300 lb middle | 0.81 | **1.25, miss** | **0.75, falls** | [6](figures/6_melted_stand_middle.png) |

- Loads were raised in steps of a quarter, up to 1.5. Under 1.0 means it falls at the real load.
- The table puts the 300 lb on a 14 in square board. The weight test uses a 14 x 28 in one, so the pile of bags stays low enough to load from the ground. That uses the same share of strength at the worst spot, 0.87, at the foot of the snow. It is gentler right under the board: at most 1.0 kPa of pull instead of 1.7. It stands at 1.25 times with either snow, still short of 1.5.
- **The 300 lb weight test may break it if your snow is weaker than in the papers.** That is why nobody is inside or on top for it.
- The worse of two mesh sizes is shown. The worst-spot figure still rose with the finer mesh, so take it as rough. With 300 lb in the middle at 1.5 times, one mesh stood and one fell, so it counts as a miss.
- The melted shape uses less of its strength because it weighs less.
- The block lines are taken off as an even layer. Left out: sagging, cracks, warm snow, uneven packing, wind.

| Wood holding all the snow, 48 lb/sq ft | 3D Builds safety factor, wants 1 | Figure |
|---|---|---|
| Leg | 1.09, a narrow estimated pass | [7](figures/7_wood_leg.png) |
| Roof sheet | 1.38, a rough estimate, not a pass | [8](figures/8_roof_sheet.png) |

The allowed wood stresses are from memory of standard tables, not looked up. Resting snow only: a fall of snow onto the wood was not tested.

![Snow alone](figures/1_snow_alone.png)
![300 lb in the middle](figures/2_stand_middle.png)
![300 lb, 24 in from an end](figures/3_stand_24in.png)
![300 lb at an end](figures/4_stand_at_end.png)
![3 in melted, snow alone](figures/5_melted_snow_alone.png)
![3 in melted, 300 lb in the middle](figures/6_melted_stand_middle.png)
![Wood leg](figures/7_wood_leg.png)
![Roof sheet](figures/8_roof_sheet.png)

Sag at 400 kg/m3: about 0.2 in a day at 16 F, 0.5 at 27 F, 0.6 near melting. The law behind it scatters a lot.

## Air and warmth (`shelter.py`)
One sleeper, 8 hours, no wind, 13 L/h of CO2. The alarm goes at 3,000 ppm or lower, and 5,000 means get out.

| Vents | CO2, ppm |
|---|---|
| All open | 700 |
| One end shut | 1,000 |
| Both low gaps blocked | 1,500 |
| Both low gaps blocked, one end shut | 2,500, or **4,100** if it is barely warmer inside |
| Everything sealed | **84,000, deadly** |

If drifting snow sealed both ends, going from the 3,000 ppm alarm to 5,000 would take only minutes. So nobody sleeps in it when snow or strong wind is forecast.
Warmth: about 5 F above outside.

## What the safety check changed
A separate review of the 3D model found these, and the design was changed:
- Filling the floor with snow could bury the low air gaps. Now there is a clear trench at each end, and the gap above each door is much bigger.
- End walls stood loose once unscrewed. Now they come off completely before the wood is lowered.
- Two people on a small board for the first load test. Now it uses weights.
- The wood was called a safety net without being checked for falling snow. It now has a fifth frame and drops half as far, but is **still not shown to catch a fall**.
- Red spacers were half hidden behind the end walls. The openings are now 46 in wide.
- Plastic ran under the snow's feet, where they could slide. Now it is trimmed.

A second review, of the rounded version, led to these:
- The windbreak could make snow drift over the air gaps and the way out. It is gone, and nobody sleeps in it when snow or strong wind is forecast.
- Nothing said how to take it down or get the wood back. Now there is a last step, done from outside.
- Standing on top meant stepping on bare snow first, and the strength misses its mark. That step is gone, and the weights go on from the ground.
- Snow packed under the roof edge could stop the wood dropping. Now it is raked out, and every foot is checked.
- Safety glasses were missing from the tools.
- 300 lb of small bags on a 14 in board would have made a pile reaching 7 ft up. The board is now twice as long.

This check can miss things. Someone qualified should look the design over before it is used.

## Guesses
- **That the wood lets go.** Two loose layers of plastic should slide, but this has not been tried, at home or on the field. If it does not drop, nobody sleeps in it.
- Stamped snow at 400 kg/m3 (the bucket check), its stiffness, sideways push on the form at half the weight, snow staying put on the steep lower sides, 13 L/h of CO2, hours of work.
- Not simulated: wind, soft ground, uneven packing, the screws, snow falling onto the wood.
- Prices came from a Washington state store page. The tape price is a guess, the CO2 monitor price is not live, and how cold it can get and still work is unknown.

## Run
```bash
pip install numpy scipy pandas gmsh scikit-fem pyamg
```
```bash
python3 snow_check.py && python3 shelter.py && python3 weather.py
```
`python3 snow_check.py stand` also does the crumbling-snow check, which takes over an hour. `shape/` holds the snow shapes from the 3D model.
PDFs are kept out of git because the repo is public.
