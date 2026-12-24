# Build guide: 13 days from first cut to first night

**Status: nothing has been cut, built or tested yet.** The simulations say this shape can work if the snow is strong enough. Only the
tests on days F4, F6 and F8 can show that yours is. If a test fails, nobody sleeps in it. Sources and guesses: [assumptions.md](assumptions.md).

- Pictures: [`pics/`](../pics), video: [`pics/assembly.mp4`](../pics/assembly.mp4), cut files: [`cut/`](../cut), shopping: [`parts_list.csv`](parts_list.csv)
- Two people whenever anyone is inside the dome or lifting above waist height. One stays outside with a phone and shovel.
- Helmets inside until the F8 tests have passed. **Nobody climbs on it, ever**: a person above the door is simulated at 1.4 times the low strength.
- Rope it off with a "Keep off, may collapse" sign whenever you are away. Other people use this field.
- Get MIT's permission in writing, including for sleeping there, and tell campus police the dates.

## When to start
Do the prep days (P1-P4) now. Then, from January 5 to February 20, check each morning. **Start F1 only if every line is true:**

1. At least 3 in of snow on the field, averaged over 5 spots.
2. Warmth budget from the [NWS forecast](https://forecast.weather.gov/MapClick.php?lat=42.36&lon=-71.10): for each day take (high + low) / 2 - 32 F, count
   negatives as zero, and add them up. The total must be **8 or less over the 7 forecast days**. (8 is about 1.5 in of wall melted, 11 is 2 in.)
3. No day with 0.25 in of rain or more.
4. At least 4 of the first 7 nights at 27 F or colder.
5. The [CPC 8-14 day outlook](https://www.cpc.ncep.noaa.gov/products/predictions/814day/) does not give more than 50% odds of above-normal temperature.

Recheck every morning of the build with real temperatures so far plus the new forecast. **Stop if the total through F8 will pass 8, or through F9 will pass 11.**

**As of December 24, 2026: do not plan on January 5.** The NWS forecast has rain, a 64 F high today and highs of 38-50 F through December 30.
CPC puts the Northeast among the areas with the highest odds of above-normal warmth (over 70-80%) for December 31 to January 6. In past
records 22 of 47 winters had a usable window, 8 of 16 El Nino winters and 2 of 5 strong ones. This winter may never offer one.

## Prep, indoors
**P1. Buy and check.** Measure both sheet thicknesses with calipers. Cut the fit gauge (`sheet_ply_06`) first and find the slot that slides on snugly.
If it is not the 0.215 slot, change `PLY` in `design/parts.py` and rerun `design/cutfiles.py`. Have the store cut sheets to 23.75 x 17.95 in.
Check the plywood glue cuts cleanly on your laser. Two sheets are nearly fully used, so a spoiled sheet costs $26 and breaks the $200 limit.

**P2. Cut.** 20 plywood, 12 hardboard and 1 acrylic piece. Run layers CUT_1, CUT_2 and so on in order: small parts sit inside big ones and must be cut first.

**P3. Assemble** (`pics/04`, `05`, `06`, `07`).
- Six molds: stack collars A, B, C (A is the narrow end), push in 10 ribs, slide in the 4 liners smooth side in, cover the liners with packing tape.
- Door: three arches from arcs, legs, knee plates and splices, glued and screwed; six stringers; hardboard skins outside.
- Skylight: two half rings joined by the ties. Disc and rain cap go on at the end.
- Test mold: four sides held by two bands, no glue.

**P4. Cut the wood.** From the 12 furring strips:

| Strips | Cut | For |
|---|---|---|
| 10 | one 48 in and one 43 in each | 10 props for course 5, 10 for course 4 |
| 1 | two 43 in | last 2 props for course 4 |
| 1 | four 20 in, four 1.5 in | leg extensions for the crown stand, rain cap spacers |

Cut one end of each prop at 18 degrees and screw a pad there. Screw the two 2x4s together into one beam and weigh it. Weigh the buckets full. Then do a dry run:
ram one block of damp sand or freezer frost to learn the mold.

## Field days
Each field day is a guess at about 6 hours for two people. You need roughly 38 x 38 ft of 3.5 in snow and 18 gal of water in all.

**F1. Site, first 24 blocks.** Pick level ground away from trees and paths. Stamp and wet a ring 10 ft across, level it to within 1/2 in, and let it freeze.
Freeze the centre plate at the middle and put a screw in its middle hole.

*Making a block:* narrow end down on a board. Fill in 2 in layers and ram each hard. If the snow will not make a firm snowball, mist it with up to 6% water
(about 3 cups a block). Strike off the top, roll the mold over so the wide side is down, and lift it off. Leave the block 20 h or more below 27 F, off the ground on loose snow.
Mark its course number and date.

*Weigh every block.* Reject any below the minimum:

| Course | Number | Target lb | Minimum lb |
|---|---|---|---|
| 1 | 16 | 31 | 29 |
| 2 | 16 | 29 | 27 |
| 3 | 14 | 29 | 27 |
| 4 | 12 | 27 | 25.5 |
| 5 | 10 | 23 | 21 |
| 6 | 8 | 13.5 | 12.7 |

Also make 3 test pillars (5 x 5 x 10 in, at least 4.1 lb each) today, and 3 more on each of F2 and F3.

**F2. 32 blocks. F3. The last 32**, which includes 12 spares of course 1-3 size. That is one block about every 11 minutes, so use several molds at once. If you fall behind,
course 5 and 6 blocks can be made on F4. Shade all blocks from the sun.

**F4. Test single blocks, then courses 1 and 2.** Run both tests below. If they pass, stand the door liner on the ring and set course 1 against it.
Saw blocks to fit round the liner. Wet each joint with slush. Hook the tape on the centre screw and set every block by the distance from the screw to its top inner edge:

| Course | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Tape, in | 42.4 | 43.6 | 45.4 | 47.8 | 50.5 | 53.4 |

Keep within 1/4 in. Offset the vertical joints from the course below.

**F5. Courses 3 and 4.** From course 4 up the beds are too steep to hold a block by friction. Push two cleats half into the bed under each block, slush it, set it,
and prop it with a 43 in prop: foot 6.7 in from the centre, in a notch in the floor. Do not leave a ring half finished overnight.

**F6. Test again, then course 5.** Test the F3 pillars before anyone works under the wall. Take out the course 4 props only if the ring is closed, frozen overnight and
silent when tapped. Set course 5 on two cleats a block with 48 in props, feet against the centre plate.

**F7. Course 6, skylight, collar.** Take out the course 5 props under the same rule. Build the crown stand: four used 43 in props lengthened with the 20 in pieces, feet about 36 in apart,
braced with other used props, and the rain cap disc on top at **52.1 in**. Set course 6 on one cleat a block, resting on the disc. Fill every joint with slush, inside and out.
Set the skylight ring. Pack the collar round the door: 6 in thick, 12 in past the opening. Leave the stand in overnight.

**F8. Finished-dome test.** See below. Then fit the disc and the rain cap on its four spacers, open all round.

**F9. Inspect, then the earliest first night.**

## Test 1: single blocks (F4 and F6)
**Crushing, 3 pillars.** Passing means 150 lb on a 5 x 5 in pillar for 15 minutes, which is 41 kPa. The design needs 36.
Use the beam as a lever, on its edge, so nobody stands on snow:
1. Set one end on a spare block (the pivot). Put the pillar, with a plywood scrap on top, 24 in from it. Raise both so the far end is about 20 in up.
2. Hang one full bucket from the beam. Its distance from the pivot is **(3600 - 60 x beam weight) / bucket weight**, in inches and pounds.
   With a 22 lb beam and a 43.7 lb bucket that is 52 in.
3. Keep feet and hands out from under it.

**Bending, 2 course 1 blocks.** Lay a block wide side up across two supports 14 in apart. Load the middle with two full buckets' weight (87 lb) for 15 minutes, using spare blocks and a bucket.
That is about 17 kPa of tension, roughly three times the highest simulated in the dome test.

**Pass:** all pillars and both blocks hold with no crack. **Any failure:** give the snow one more cold night and test fresh pieces. A second failure ends the build. Do not lower the load.

## Test 2: finished dome, nobody inside (F8)
Only if the pillars passed, melt is under 1.5 in and it is below 32 F.
1. Take out the crown stand. Hang a furring strip from the skylight ring to just above the centre plate, with a ruler beside it. Read it through the door with a phone zoom from 6 ft away.
2. **Check that the dome is empty.** One person keeps everyone 10 ft back. Loaders wear helmets and stand beyond the ends of the beam, never beside the wall.
3. Glue the load pads in pairs and set them on the crown, either side of the hole. Lay the beam across, in line with the sides, not over the door.
4. Hang a tray from each end by rope, 2 in off the ground, with the rope passed round battens cut from used props.
5. Add weight a little at a time, swapping sides, until each tray holds **about 146 lb**: one full bucket plus 3 or 4 weighed spare blocks. With the beam that is 315 lb.
6. Hold for 1 hour. Read the ruler at the start, every 10 minutes and at the end. Unload the same way.
7. Read again at 12 h.

**Pass:** no crack, no block moved, less than 1/4 in of drop during the hour, and less than 1/2 in more by F9 morning. The limits are guesses based on the creep model.

**Any failure:** nobody goes in. Knock it down from outside with a long pole. Do not patch and retest.

What a pass proves: that dome, on that day, held 315 lb on top for an hour. It does **not** prove it will hold when warmer, thinner or older. That is why the rules below apply every night.

## Do not sleep in it if any one of these is true
- Either test was skipped, failed or changed.
- The forecast is above **25 F at any hour you would be asleep**, or it has been above 32 F for more than 3 hours that day.
- Rain, freezing rain or sleet is forecast, or fell since the last inspection.
- The wall is under 6 in thick anywhere. Push a marked wire through at 8 spots, including the sunny side and above the door.
- Any crack, gap, dripping, soft patch or shifted block.
- The crown has dropped more than 1/2 in in 24 h, or 2 in in all since F8.
- Someone has climbed on it, or more than 3 in of new snow sits on it. Brush it off from the ground, then inspect again.
- A roof hole or the low door gap is blocked, or the CO2 monitor is missing, flat or untested.
- Wind over 30 mph is forecast (a guess: wind was not simulated).
- You are alone. Someone must know, stay reachable all night and check on you at a set time.
- You have been drinking, are ill, or do not have a bag rated for 0 F and an insulated pad. Inside is only about 7 F warmer than outside.

## During the night
- No stove, candle, heater or flame. The dome cannot vent carbon monoxide safely.
- Hang the blanket over the door with **the bottom 3 in open**. Never close the door with anything rigid. Keep it clear of your pack.
- CO2 monitor by your head, alarm on. About 2,400 ppm is expected. At **3,000** clear the holes and open the blanket. At **5,000** get out.
- Shovel, phone, headlamp and boots inside, within reach. Sleep with your head toward the door.
- Set an alarm every 3 hours: check the roof holes, the door gap and the ruler. **Dripping, a crack, or a creak followed by movement: get out first, look later.**

## Taking it down
Inspect again before every night. When the wall is under 6 in, or a thaw is forecast, empty it and push it in from outside with a long pole. Do not leave it standing for others to find.
Take all wood, plastic and screws away.
