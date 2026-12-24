# Handoff: igloo for Briggs Field (replaced: see ../README.md)

State on 2026-12-24: design, simulations, cut files, parts list, build guide, pictures and animation are done.
**Nothing has been cut, built or tested in snow.** Start with [docs/build_guide.md](docs/build_guide.md); sources are in
[docs/assumptions.md](docs/assumptions.md), prices in [docs/parts_list.csv](docs/parts_list.csv).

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

## Changes since the first handoff
- **Snow collar** round the door, 6 in thick, reaching 12 in past the opening. Real snow can be weaker than the simulated stress there.
- **Pillar tests of at least 36 kPa** are required before the load test or sleeping.
- Vents: five 1.6 in holes in the skylight and a 3 in gap under a door blanket. No hatch, so nothing can jam.
- Blocks are placed with a tape from a centre screw, which replaced the trammel jig. Lengths come from `tape()` in `design/igloo.py`.
- Props on courses 4 and 5 (43 and 48 in), a crown stand 52.1 in high under course 6, cleats under courses 4-6.
- The door liner is 14 in deep and stays in the wall.

## Results (`out/*.json`)
- Thrust line, share of wall needed: own weight 52%, 2 in melted 68%, 4 in melted 102% (fails), 315 lb on crown 41%.
- Share of the low (Handy) strength used, with collar: own weight 0.66, 315 lb test 0.99, test with 2 in melted 1.37, person above the door 1.44.
- Crown sag at 480 kg/m3: 3.4 mm/day at -9 C, 6.8 at -3 C, 8.9 at -0.5 C. The old viscosity was 10-30 times too stiff.
- CO2 after 8 h: 2,400 ppm clear, 5,000 with 3 of 5 holes frosted, 35,000 sealed.
- Usable 9-day window: 22 of 47 winters, 8 of 16 El Nino, 2 of 5 strong El Nino.
- 226 laser-cut parts on 33 pieces, all inside the bed. No clash over 0.001 cu in in the molds, door, skylight and test mold.
- Cost $197.04 with 6.25% tax.

## Not known or not checked
- Real strength and density of Briggs Field snow. Nothing physical has been tested.
- Joints between blocks, poor block fit, settling ground, wind, and the half-built dome are not simulated.
- Peak stress at the door top still rises with a finer mesh.
- Props, crown stand, cleats and load trays are hand-sized and not in the 3D clash check.
- Prices came from the Home Depot site set to a Washington state store. The CO2 monitor price ($33) is from a review site. Confirm both.
- Sheet thicknesses are catalogue values. Cut the fit gauge first.
- Handy's year and volume are not shown in the PDF.

## Papers
The repo is public, so the PDFs are kept out of git (`papers/*.pdf` is ignored). Links are in `papers/papers.csv`.

## Run
```bash
pip install numpy scipy pandas shapely ezdxf matplotlib trimesh manifold3d pillow mapbox_earcut networkx rtree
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
Cut files, then the pictures (needs Blender and ffmpeg):
```bash
python3 design/cutfiles.py && python3 design/sheets_picture.py && python3 design/section.py && python3 design/scene.py
```
```bash
blender -b -P design/render.py -- stills
```
```bash
blender -b -P design/render.py -- anim && ffmpeg -y -framerate 24 -i out/frames/f_%04d.png -c:v libx264 -crf 22 -pix_fmt yuv420p pics/assembly.mp4
```
