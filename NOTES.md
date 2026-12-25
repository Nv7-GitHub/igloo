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
| Cost | $197 | $181 |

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

| Case | Strength used at the worst spot | Stands at | Figure |
|---|---|---|---|
| Its own weight | 0.78 | 1.5, pass | [1](figures/1_own_weight.png) |
| 3 in melted off | 0.70 | 1.5, pass | [2](figures/2_melted.png) |
| 300 lb sandbag test, 14 x 28 in board | 0.87 | **1.25, miss** | [3](figures/3_sandbag_test.png) |

- Each comes out the same with weaker snow, which also breaks at 1.5 kPa of pull.
- Loads were raised in steps of a quarter, up to 1.5.
- **The sandbag test may break it if your snow is weaker than in the papers.** That is why nobody is inside or on top for it.
- Earlier runs, on a 14 in square board, were worse: 300 lb near an end, or in the middle with 3 in melted off, falls at the real load or less if the snow is weak. So keep the bags in the middle, and nobody ever stands on it.
- The worse of two mesh sizes is shown. The worst-spot figure still rose with the finer mesh, so take it as rough. With the sandbags at 1.5 times, one mesh stood and one fell, so it counts as a miss.
- The melted shape uses less of its strength because it weighs less.
- The block lines are taken off as an even layer. Left out: sagging, cracks, warm snow, uneven packing, wind.

**Wood holding all the snow, 48 lb/sq ft:** the leg has a safety factor of 1.09 where 1 is wanted, a narrow estimated pass ([figure 4](figures/4_wood_leg.png)). The roof sheet came out at 1.38, a rough estimate and not a pass.
The allowed wood stresses are from memory of standard tables, not looked up. Resting snow only: a fall of snow onto the wood was not tested.

![Its own weight](figures/1_own_weight.png)
![3 in melted off](figures/2_melted.png)
![300 lb of sandbags](figures/3_sandbag_test.png)
![Wood leg](figures/4_wood_leg.png)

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

After those reviews the plan changed: **the wood now comes out before the load test**, so nothing is left inside to stop falling snow. It was never shown to do that. The load test now tests the snow alone, which is also what the force figures assume. The doors rest on the snow, on a strip across the back. This change has not had its own review.

This check can miss things. Someone qualified should look the design over before it is used.

## Guesses
- **That the wood lets go and slides out.** Two layers of plastic, the outer one loose, should slide, but this has not been tried, at home or on the field. On paper the lowered wood has about 3/4 in to spare along the roof, 1-1/2 in at the peak and at most 0.2 in at the bottom edges, less any wrinkles in the plastic. It slid out freely as one rigid piece in Try it, with smooth, straight snow. The pull, 35 to 55 lb, is a guess at friction of 0.3 to 0.5 on about 115 lb. If it does not drop or come out, nobody sleeps in it.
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
