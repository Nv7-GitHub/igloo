# Design notes

## Why this shape
| | Old dome | Hand-cut tent | This |
|---|---|---|---|
| Blocks to cast | 76 plus 12 spares | 0 | 0 |
| Laser-cut parts | 226 | 0 | 50 |
| Filament | not counted | 0 | 1.8 kg |
| Sizes measured by hand | not counted | nearly all | none that matter |
| Snow in the shelter | 2,070 lb, molded | 2,010 lb | 2,010 lb, shoveled and shaved |
| Days on the field before sleeping | 9 | 3 | 3 |
| Peak pull, own weight | 3.5 kPa | 0.6 kPa | 0.6 kPa |
| Winters with a long enough cold spell | 22 of 47 | 34 of 47 | 34 of 47 |
| Cost | $197 | $181 | $226, or $268 with filament |

Also considered:
- Room for two (64 in wide, 96 in long): works, but needs 3,000 lb of snow and 5 sheets of OSB.
- Wooden end walls left on: simpler, but it looked like a shed. Now they are molds that come off, and the snow is shaved round.
- Four other rounded shapes at about the same weight: none did better with 300 lb on top.
- For the hand-cut tent, four frames instead of five: 3D Builds fails the roof sheet at its screw holes.
- A pile dug out by hand: no form, but someone digs under unproven snow.
- A raised bed with a low tunnel, as in a real igloo: the sloping walls leave no width for it.

## Made by machine
| Set by | What |
|---|---|
| Laser | Panel size, screw holes, frame spacing, snow depth (stakes), sag marks |
| Printer | Leg angles, where the ties go, screw holes, the saw guide |
| Handsaw in the guide | All 22 long boards, one length |
| By eye | End walls, doorways, spacers, door feet |

- **The legs push on each other, wood on wood.** A print carrying that push failed, so the printed peak only lines the legs up and holds the top edge of the roof.
- **Filament: 3.5 kg at first, 1.93 kg once the joints were redrawn and passed, 1.79 kg now.** Rounded inside corners let the parts be thinned again. Corners are left square only where wood or panels have to seat.
- The metal laser, lathe and mill are not needed.
- The snow is the same shape as before.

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

**The wood and prints, holding all the wet snow before it is lowered.** Checked in 3D Builds:

| Part | Safety factor | Wanted | Figure |
|---|---|---|---|
| Middle leg | 4.82 | 1.5 | [4](figures/4_wood_leg.png) |
| Printed foot | 2.13 | 2 | [5](figures/5_printed_foot.png) |
| Printed peak | 2.77 | 2 | [6](figures/6_printed_peak.png) |

- **The foot passes with little to spare.** Print it with the settings in the file.
- The prints are taken as typical ones, loaded for 3 days at room temperature. **Cold makes PETG more brittle, and that was not tested.** Nor were knocks or a bad print.
- The foot's result assumes it sits flat on its spacer and that contacts are slippery.
- The peak's result is only for the roof edge above it. The push between the legs is wood on wood, by hand calculation, and may crush the corners by a few millimeters.
- Hand calculations only: the roof panels (about 1,400 psi, sagging about 0.3 in) and the tie screws (about 29 lb each).
- Not checked: snow piled much higher on one side, snow falling onto the wood, the pull when it comes out.
- The allowed wood stresses are from memory of standard tables, not looked up.

![Its own weight](figures/1_own_weight.png)
![3 in melted off](figures/2_melted.png)
![300 lb of sandbags](figures/3_sandbag_test.png)
![Wood leg](figures/4_wood_leg.png)
![Printed foot](figures/5_printed_foot.png)
![Printed peak](figures/6_printed_peak.png)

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

**Correction:** these figures take about 84 sq in open above each door. The hand-cut doors really left about 300, not 84. The new doors leave about 95 above and beside them, plus a 1.5 in gap below, so the figures now fit better. The model was not rerun for the exact new shape.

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

After those reviews the plan changed: **the wood now comes out before the load test**, so nothing is left inside to stop falling snow. It was never shown to do that. The load test now tests the snow alone, which is also what the force figures assume. The doors lean on the snow. The machine-made version came after that, so parts of the lists above describe the older one.

This check can miss things. Someone qualified should look the design over before it is used.

## Guesses
- **That the wood lets go and slides out.** Two layers of plastic, the outer one loose, should slide, but this has not been tried, at home or on the field. On paper the lowered wood has about 3/4 in to spare along the roof, 1-1/2 in at the peak and at most 0.2 in at the bottom edges, less any wrinkles in the plastic. It slid out freely as one rigid piece in Try it, with smooth, straight snow. The pull, 30 to 45 lb, is a guess at friction of 0.3 to 0.5 on about 90 lb. If it does not drop or come out, nobody sleeps in it.
- Stamped snow at 400 kg/m3 (the bucket check), its stiffness, sideways push on the form at half the weight, snow staying put on the steep lower sides, 13 L/h of CO2, hours of work.
- Not simulated: wind, soft ground, uneven packing, the screws, snow falling onto the wood.
- That the laser cuts through the plywood you buy. Test-cut one panel first.
- That the depth stakes, left in the snow, do not start cracks. Nobody has tried it.
- The plywood price is from a search result, not a store page, and the filament price is a guess.
- Other prices came from a Washington state store page. The tape price is a guess, the CO2 monitor price is not live, and how cold it can get and still work is unknown.

## Run
```bash
pip install numpy scipy pandas gmsh scikit-fem pyamg
```
```bash
python3 snow_check.py && python3 shelter.py && python3 weather.py
```
`python3 snow_check.py stand` also does the crumbling-snow check, which takes over an hour. `shape/` holds the snow shapes from the 3D model.
PDFs are kept out of git because the repo is public.
