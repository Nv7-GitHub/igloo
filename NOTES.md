# Design notes

## Starting over, for the least labor

| | Before | Now |
|---|---|---|
| Parts to make | 131 | 45 |
| Screws | 306 | 88, plus 20 temporary |
| Laser sheets | 27 | 7 |
| Filament | 1.9 kg | 1.97 kg |
| Hands-on hours, without machine time (guess) | about 20 | about 10 |
| Cost, buying filament | $357 | $195 |

- **Four frames, not six.** Four passed every strength check, for a third less work.
- **Boards can be 1 in off either way.** The legs never touch at the peak, so their push goes through the print and screws. A first, flat peak joint failed at this. The legs now lie against a solid wedge, with three screws a side driven from inside the V.
- **End walls came back, but only for packing.** With open ends the snow had nothing to be packed against. Two whole OSB sheets, 16 screws, taken off again before the wood comes out.
- Gone: permanent end walls, depth stakes, string and sag ruler, cutting guide, bed bridges, small roof panels.
- Snow: 12.5 in thick on top, 18.5 in at the ground, about 2,500 lb.

## Force checks
All calculated. Nothing has been built.

| Case | Result | Wanted | |
|---|---|---|---|
| Snow, its own weight | stands at 1.5 times | 1.5 | pass |
| Snow, 3 in melted off | stands at 1.5 times | 1.5 | pass |
| **Snow, 300 lb on a 16 x 48 in board** | **stands at 1.25 times, falls at 1.5** | 1.5 | **miss** |
| Wood leg under wet snow | 2.32 | 1.5 | pass |
| Printed foot, 3 days | 2.25 | 2 | pass |
| Printed peak, 3 days | 2.13 | 2 | pass |
| Printed foot, blocks being knocked out | 2.10 | 2 | pass, just |
| Printed peak, blocks being knocked out | 2.03 | 2 | pass, just |

- The snow uses the weakest igloo snow in the papers (cohesion 4.9 kPa, 33 degrees) at 400 kg/m3. Yours may be weaker.
- **A poor print of the peak would break at once at 0.87 times the knock-out load.** Print it with the settings in the file, and wear safety glasses.
- Knocking out blocks loads the frames still up, by at most 1.43 times. Doing the middle two rows first keeps it lowest.
- By hand only: peak screws carry about 41 lb each, 58 at knock-out, of roughly 90 to 100 allowed. The OSB is at about two thirds of its allowed bending.
- End walls, by hand: loose snow would push on each with about 230 to 330 lb. Eight 3 in screws should hold about 600 lb or more in pullout, at 1 in or so into the leg. Stamping hard beside a wall adds to the push and was not worked out. The sheet's low corners would bend a lot, about 11 MPa.
- **Not modeled:** sagging, cracks, warm snow, uneven packing, wind, PETG in the cold, and the feet of the snow sliding on ice. The snow model takes the feet as frozen down.

![Own weight](figures/1_own_weight.png)
![Weight test](figures/2_weight_test.png)
![Leg](figures/3_wood_leg.png)
![Foot](figures/4_printed_foot.png)
![Peak](figures/5_printed_peak.png)

## What the safety check changed
- The plastic comes out too. If it will not, nobody sleeps in it.
- The doors carry a warning and go on whenever nobody is with it. It is knocked down the last time you leave.
- Limits for the cold, blocked air holes, cracks and sag are in the [safety list](BUILD.md#safety).
- Still there: the snow misses its target with 300 lb on, and nothing would hold it up if it fell.

This check can miss things. Someone qualified should look at the design before it is used.

## Air (`shelter.py`)
One sleeper, 8 hours, no wind, in ppm of CO2. An estimate.

The CO2 alarm was dropped to save about $107. Nothing now warns the sleeper if the holes block, so the [safety list](BUILD.md#safety) asks for checks through the night instead.

| | 1 C warmer inside | 3 C | 5 C |
|---|---|---|---|
| All open | 940 | 720 | 650 |
| One end shut | 1,460 | 1,020 | 890 |
| Gaps above both doors shut | 2,000 | 1,330 | 1,130 |
| One end shut, low holes snowed in at the other | 4,280 | 2,650 | 2,140 |
| Everything sealed | **87,000, deadly** | | |

## Guesses
- That the wood drops and slides out, and that the plastic then peels off the snow. Nobody has tried either, or done it alone. The pull is not worked out: 120 lb of wood sliding on snow, plus whatever sticks.
- Packed snow at 400 kg/m3, 13 L/h of CO2, hands-on hours, and the prices marked GUESS.

## Run
```bash
pip install numpy scipy pandas gmsh scikit-fem pyamg
```
```bash
python3 snow_check.py && python3 shelter.py && python3 weather.py
```
`python3 snow_check.py stand` redoes the times-load check, which is slow. A plain run leaves those numbers out of `snow_check.json`. PDFs are kept out of git because the repo is public.
