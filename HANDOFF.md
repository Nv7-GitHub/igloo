# Handoff: igloo for Briggs Field

State when work was stopped: geometry, structure, thermal and weather scripts run. Mold parts,
laser files, pictures, animation and the build guide are **not started**. Nothing has been built or tested in snow.

## What the user asked for
- Igloo to sleep in: one person, 5'8", about 150 lb, with some room to move.
- Only 3-4 in of snow over a large field. Molds are filled with a shovel. Done in 2 weeks or less.
- Materials under $200 (Home Depot, Amazon, etc.), paid by the user.
- Must not collapse overnight: a physical strength test plus simulations, and a thermal check.
- Pictures of the designs and how they fit together, and ideally an assembly animation.

## What the user told us
- Briggs Field (MIT, Cambridge MA). The user says they have the OK.
- Start after Jan 5, possibly February, once there are 3-4 in of snow. El Nino winter.
- Wood/acrylic laser bed about 24 x 18 in. Also an xTool metal fiber laser and a 3D printer.
- Water is carried in buckets.

## Design so far (`design/igloo.py`, inches)
- Pointed dome: 84 in floor diameter, 54 in peak, 8 in wall. Inner arc radius 56, centre 14 past the axis.
- 6 courses of 12 degrees, 16/16/14/12/10/8 blocks = 76, about 31/29/29/27/23/14 lb each at 480 kg/m3.
- Beds are cones, so a course can sit at any rotation on the one below. `phases()` staggers the joints;
  courses 3-6 still have 4 joints each within 2 in of a joint below.
- About 2,000 lb of snow in total. Arched door 24 x 23 in. Skylight hole 6.6 in inside, 11.6 in outside.

## Why these choices
- **Ram and demold, not flood and freeze.** The user's idea was to fill molds, add water and freeze overnight. The
  freezing model says days per block in Boston, and it needs far more water than buckets can supply. Demolding
  at once also means one mold per course is enough.
- **Pointed dome, not a hemisphere.** Lower outward thrust and more headroom. Young snow may have almost no tensile
  strength, so the shape has to stand in compression alone.
- **Conical beds.** Courses with different block counts still mate at any rotation. Flat beds would leave gaps
  up to about 1 in in the upper courses.
- **12 degree courses and these block counts.** Each mold collar should fit the 24 x 18 bed in one piece, and blocks stay
  near 30 lb or less for one person, lighter toward the top where they are overhead.
- **Skylight, not a snow cap.** Removes the heaviest overhead lift and gives a place for vents.
- **Hang the test load from outside.** It proves the dome without anyone on or under it. Standing on the crown risks a fall.

## Planned, not modelled
- Process: ram moist snow (about 6% water), demold at once, let blocks harden on the ground.
- One mold per course: 1/8 in hardboard liner inside three laser-cut 1/4 in ply collars with half-lapped ribs.
  Collar openings equal the nominal block section, so the liner thickness becomes the 1/4 in slush joint.
  Ram wide side up, roll over, lift the mold off.
- Laser-cut ply cleats across beds of courses 3-6 to stop sliding; one furring-strip prop per block in courses 4-6
  until each ring closes; a 56 in trammel stick, pivoted 14 in past the axis, to place blocks.
- Ply door liner that stays in, so the exit stays open. Acrylic skylight disc instead of a heavy cap block.
- Block test: stand on a course 1 block spanning supports 14 in apart, about 25 kPa in bending by hand calculation.
- Dome test, nobody inside: rope over a 2x4 on the crown, about 315 lb hung from the two ends.

## Results (`out/*.json`)
Thrust line (assumes no tension and no hoop help), share of wall thickness needed:

| Case | Share |
|---|---|
| Own weight | 52% |
| 2 in melted off outside | 68% |
| 4 in melted off outside | 102%, fails this check |
| 315 lb on crown | 41% |
| 315 lb on crown, 2 in melted | 66% |

This check ignores the door. The elastic 3D model includes it: peak tension 4.4 kPa under own weight,
6.9 in the 315 lb test, 9.4 with a person above the door (19.9 with 3 in melted). Crown sag from creep: about
0.2 mm/day at 480 kg/m3 and -3 C, 4.3 at 350 kg/m3.

- Flooded 8 in block: 148 h to freeze at 25F, 87 h at 20F. Packed snow with 6% water: about 20 h and 12 h.
- Inside is only about 6F warmer than outside with one sleeper, so the sleeping bag and pad do the work.
- Wall loss, unshaded: about 1.5 in/day at a 40F daily mean, 2.4 at 45F.
- Usable 9-day window after 3 in of new snow: 22 of 47 winters (Logan, 1980-2026), by the rules in `sim/weather.py`.

## Known problems
- Strengths are unverified. A search summary of the Defence Science Journal paper gives tensile strength under
  10 kPa for sieved snow sintered under 10 days. FE peaks approach or pass that, so strength margins are unproven.
  The paper sites were blocked in the cloud session.
- Vents: three 1 in holes give about 7,000 ppm CO2 after 8 h by the model. Larger holes were chosen
  (five of 1.6 in, roughly 2,000 ppm by hand estimate) but `sim/thermal.py` still has the old ones.
- `sim/weather.py`: the El Nino list omits 1980, 1988 and 2020, so its El Nino count is wrong.
- `sim/thermal.py`: the melt comment says x0.35 under a tarp, the code uses 0.5. Neither is sourced.
- `sim/structure.py` saves FE arrays to a hard-coded cloud scratch path; change it before running locally.
- Prices: only 1/8 in hardboard was found, about $14-17 a sheet. No parts list or budget total exists.

## Remaining
1. Get the PDFs in `papers/papers.csv` into `papers/`, then check strength and viscosity against them.
2. Fix the known problems, rerun.
3. Mold parts and nested DXF/SVG for the 24 x 18 bed; door liner, cleats, trammel, skylight.
4. Parts list with prices, day-by-day build guide, go/no-go, test and do-not-sleep rules.
5. Renders and assembly animation, then a page collecting it all.

## Run
```bash
pip install numpy scipy pandas shapely ezdxf matplotlib
```
```bash
python3 design/igloo.py
```
```bash
python3 sim/structure.py
```
```bash
python3 sim/thermal.py
```
```bash
python3 sim/weather.py
```
