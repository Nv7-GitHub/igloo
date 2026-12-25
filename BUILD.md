# Build it: about a day of cutting, one day of shoveling, sleep on night 3

**Designed and simulated only. Nothing has been built yet.** By calculation the snow holds itself up. It does not hold a person on top with enough to spare, so **nobody stands on it**. See [the force figures](NOTES.md#force-checks).
**Passing the weight test on day 3 does not show that it is safe to sleep under.** Failing it shows that it is not. Have someone qualified look this over first.

You build a wooden tent from laser-cut panels and printed joints, shovel snow over it, let the snow harden, shave it round, then lower the wood 1.5 in and pull it out of one end, so the snow holds itself up.
**Nothing that matters is measured or drilled by hand.** The machines set every size, and stakes show how deep the snow goes.

- **[Open the 3D model](https://claude.ai/artifact/Fb7PPUVtUnxUd2PjVt5m4N)**: animated steps are in its Build it tab, and Try it lowers the wood and pulls it out.
- **[Shopping list](parts_list.csv)**: about $315 with tax if you have PETG filament, about $357 if you buy it. A CO2 alarm rated for the cold is $100 of that. That is over the $200 goal.
- **[Laser files](cut/)** and **[print files](print/)**.

**Sleeps one.** Inside: 80 in long, 46 in wide at the floor, about 38 in high at the peak. A way out at both ends. Get one helper.

![Finished](pics/01_finished_outside.png)

## 1. Make the parts
**Laser, 5 mm plywood.** Have the store cut three 4 x 8 ft sheets into 24 x 18 in blanks, 10 from each.
- **Stay beside the laser for every sheet.** Extraction and air assist on, and a fire extinguisher in reach. Never leave it cutting alone.
- **Test-cut one panel from the real sheet first.** Cheap plywood can have glue or filler that does not cut through.
- Run `cut/sheet-01.svg` to `sheet-27.svg`, one on each blank, face grain along the 16 in side of the panels. Red is cut, blue is holes, black is engraving. The SVGs already allow 0.15 mm for the beam, so add none. The `one_..._x4.dxf` files are one of each part at true size, with how many to cut.
- You get 26 panels (20 roof, 6 door), 20 depth stakes, 2 sag rulers and 2 guide strips.

**3D printer, PETG.** Print `print/plate-1.3mf` to `plate-9.3mf` with the settings in them: about 1.9 kg in all.
You get 6 peaks, 12 feet, 12 stake feet and 3 cutting guide parts.

**Cutting guide.** Push the end stop, two strips, splice and saw box together and clamp them to a bench.
![Cutting guide](pics/02_cutting_guide.png)

**Lumber, in the guide.** Push a 2x4 against the stop and saw in the slot. Cut 22, two from each of 11 studs, all the same: 12 legs, 6 ties, 4 door bars. Try the first in a peak and a foot before you cut the rest. Leave the 12th stud whole: it is the pole.

**Rough cuts by eye.** Being off here does no harm:
- Four of the leftover pieces (about 19 in) stay whole, for the doors to stand on.
- Saw six more into three each: 12 spacers (red in the pictures) and 6 feet for the bed bridges. Only the thickness of the wood matters.
- **End walls:** saw a strip a bit over a foot wide off the end of one OSB sheet. Cut the 14 x 28 in load-test board from that strip. The other sheet stays whole.
- **Doorways:** lay an end frame (next section) on each sheet, feet at the long edge, draw round the inside of the wood, and saw an inch or two inside the line. An inch or two off is fine as long as you stay clear of the legs. Keep the two pieces you saw out. Tape plastic over one face and cut it away at the doorway.

Wear safety glasses. Clamp short pieces, and never hold them by hand while sawing.

## 2. Screw it together
All screws are #8 x 1-1/4 in wood screws and go through holes the machines already made. No drilling. The bed bridges have no holes: just drive the screws.

![One end frame](pics/03_one_end_frame.png)

1. Push two legs into a peak until **their corners touch, wood on wood.** They must touch: that is what carries the load, not the print. Six screws.
2. Push a foot on each leg until it stops. Left and right are different. Three screws each.
3. Set the tie across the feet, against both stops. Four screws up into it at each end.
4. Make six. The two with flat-faced joints are the end frames.
5. **Doors, two:** lay two panels side by side and one above them, with a 2x4 bar across the bottom and one where the rows meet, on the outside. 15 screws each.

   ![Door](pics/03_door.png)
6. **Bed bridges, two:** stand three red offcuts on edge under each piece sawn out of a doorway, two near the wide edge and one in the middle further back. Two screws down into each. They keep a sagging pad from blocking the air on the last night.

   ![Bed bridge](pics/03_bed_bridge.png)
7. Sort the stakes by the names engraved on them. Push the side and ridge ones into their printed feet. The ground ones need no foot.

   ![Depth stakes and sag rulers](pics/02_depth_stakes_and_rulers.png)

## 3. Pick the day
Start when all of these are true, any day from January 5:
- 3 in or more of snow on the field. You need about 35 x 35 ft of it.
- Lows of 27 F or colder on nights 1 and 2, and **23 F or colder on night 3**, but no colder than your CO2 alarm is rated for.
- Firm ground with **no ice or standing water**. The feet of the snow push outward, and how well they grip wet or icy ground was not tested.
- No rain for 4 days, and no day averaging much above freezing.
- **No snow or strong wind forecast for the night you sleep in it.** Drifting snow can close the air gaps.

34 of the last 47 winters had such a cold stretch: 11 of 16 El Nino winters, 3 of 5 strong ones. That count leaves out snow and wind on night 3, so the real odds are lower. The December 24 outlook is warm through January 6, so watch for later.
Get MIT's permission in writing, including for sleeping there.

**Line up people to watch it, by name, before day 1.** Put a phone number on the sign.

| When | Who watches |
|---|---|
| Day 1 to day 3, wood still in | Someone looks every morning, before dark and late evening |
| Once the wood has dropped | Someone stays with it, or it is knocked down |
| While anyone sleeps in it | One person awake outside, all night. Two can split it |
| Each morning after | It is knocked down. For another night, build another |

## 4. Day 1: build and bury
1. Stamp a level patch about 9 x 9 ft. Move if you find ice or water. Rough it up with the shovel where the snow will stand, so it grips. Stand the six frames in a row, end frames at the ends with their flat faces out. Get them close: the panels set the spacing.
2. Screw on the lower roof panels, then the upper ones. Rest each on the lips below it, with its edges against the raised stops. Six screws each, heads flush so they cannot tear the plastic.

   ![Roof on](pics/05_roof_on.png)
3. Lift one side a little at a time with a helper, hands out from under it, and slide a spacer flat under each foot until its outer end is level with the outside of the foot. 12 in all.

   ![Where the spacers go, shown without the roof](pics/04_frames_on_spacers.png)
4. Drape **two sheets of plastic** over the roof.
   - **Inner sheet:** tape it to the wood at both ends. It comes out with the wood.
   - **Outer sheet:** lay it on top, loose, and tape it to nothing. The snow may freeze to it, so it has to slide off the inner one.

   Trim both with scissors, using the tent as the guide: a hand past each end, and just touching the ground. **No plastic under the snow, or its feet could slide outward.**
5. Tape the 20 depth stakes to the outer plastic, in four rows: one near each end (the "end" stakes) and one at each side of the middle panel (the "mid" stakes). Each row has one flat on the ground at each side, one on each slope where the panels meet, and one on the peak. Point the printed feet uphill, so each stake makes the smallest slit in the snow.
   **Their tips are where the finished snow ends.**

   ![Depth stakes on](pics/06_depth_stakes_on.png)
6. Stand an end wall across each open end, plastic face in. About twelve screws each, from outside, six into each leg. Anywhere along the legs will do, but leave the peak and feet alone. They come off again on day 3.

   ![End walls on](pics/06_end_walls_on.png)
7. Pile the snow in thin layers and beat each one down hard, but **press it in by hand next to the wood and the stakes.** Keep both sides level with each other to within about a foot, or it can push the wood over.
   **Stop when every stake is buried by about a hand's width.** It is about 2,500 lb of snow. Share it and take breaks: it is hard on hearts and backs.
   Before it freezes, look in from both ends and rake out any snow under the roof edge or round the spacers with the pole. Snow there would stop the wood dropping.

   ![Snow piled](pics/07_snow_piled.png)
8. Check the snow: pack a 5 gallon bucket the same way. The snow in it must weigh **15 lb or more**. If not, pack harder.
9. Put rope, a "Keep off" sign and a light at each end, all the way round, until the shelter comes down. **Nobody goes under it, and nobody ever climbs on it.** If nobody can keep up the checks in section 3, take it down.

## 5. Day 3: round it, take the wood out, then test it
After two cold nights, with the wood still up:
1. **Take off both end walls.** Take out all the screws from outside and pull each wall straight off. If one sticks, tap it all round with a hammer.
2. **Shave it round** with the edge of the shovel, from the ground, until the tip of every stake just shows. Stop there. **If the dark band near a tip shows, the snow is too thin:** pack more on and give it another cold night. Leave the stakes in. Whether they start cracks is not tested, so look at the snow round each one at every check.
   Tread the shavings into a low bank along the foot of both sides, to help stop the feet sliding out.
3. **Scratch in block lines** with a stick, no deeper than 1/2 in. Only for looks.

   ![Walls off and shaved](pics/08_walls_off_and_shaved.png)
4. Stand the two whole furring strips in packed mounds of snow, one each side. Stretch a string tight between them, across the top, about two feet from the middle. Push the sag ruler into the snow under it until **the string lines up with 0**. Now it shows any drop by itself. Each mark is 1/8 in.
   **The string is at neck height.** Tie a strip of bright tape on every foot or so, and a light at each post.
5. **Safety glasses on.** A print or a chip of wood can fly.
   - First tie the pull rope: one end of about 15 ft low round each leg of one end frame, just above the foot. Lay the loop out away from the shelter.
   - **Stay outside.** Lay the pole flat on the ground, slide it in under the ties, set it on a spacer and hit it with a hammer.
   - Middle two rows first. **Then stop and look for a gap between wood and snow there.** If the snow still sits on the wood, it is not holding itself: go no further, and knock the snow down from outside.
   - Then the next row out at each end, then the end rows, with no long stops. The rows still up carry extra until the last one drops.
6. The wood should drop 1.5 in and leave a gap all along the roof. Look in from both ends: **every foot must sit on the ground.** Wait 30 minutes and look for cracks.
   **If it hangs up,** push down on the ties with the pole. Never reach or crawl under. If any foot is still up, do not pull it, and do not sleep in it.

   | Before: wood holds the snow up | After: snow holds itself up |
   |---|---|
   | ![Before](pics/09_section_before_lowering.png) | ![After](pics/10_section_after_lowering.png) |
7. **Pull the wood out of one end** with the rope, right after the 30 minutes. Nobody goes inside at any point.
   - Take down the rope at that end. Rake all 12 spacers out with the pole first.
   - Stand well back at the end of the rope, not at the opening. You and your helper each take one side of the loop. Keep your hands low and walk backward. Pull straight and **keep it flat on the ground**: it has about 3/4 in to spare along the roof and very little at the bottom edges.
   - It weighs about 90 lb. My estimate is 30 to 45 lb of pull if it slides freely.
   - The inner plastic comes with it. Pull the outer plastic out too if it lets go. If it is frozen on, leave it and cut off what hangs down.
   - **If it sticks,** your helper pushes the far end with the pole. If it still will not come, nobody goes in: knock the snow down from outside.
   - Put the rope back, read the sag ruler, wait 30 minutes, and read it again. A crack, or two marks of drop (1/4 in) or more, is a fail.

   ![Pulling the wood out](pics/11_pull_the_wood_out.png)
8. **Load it with 300 lb, nobody inside and nobody on top.** The wood is out, so this tests the snow on its own.
   - Lay an end wall flat with a long edge against the snow. Mark a line along its far edge, 4 ft out, then take it away. **Nobody crosses that line until the bags are off.**
   - Tape the shovel to the third furring strip, so it reaches the top from behind the line. No ladder, and do not lean on the snow.
   - Do not cut into the top. If a stake sticks up there, saw it off level. Spread a couple of inches of fresh snow and press the 14 x 28 in board into it, long side along the top, until it sits level.
   - Set on 60 bags of 5 lb one at a time, four to a layer, starting in the middle. The pile ends up about 16 in tall.
   - Leave them 10 minutes, then drag them off with the shovel.

**A pass does not show that it is safe to sleep under.** 300 lb adds only about 15% to the 2,000 lb the snow already carries, only the middle is tested, and by my own figures snow about 20% weaker than I assumed could still pass.

**Pass:** no crack and less than 1/4 in of drop. **Fail, or a crack at any step:** nobody goes in. Knock it down from outside. Test again after any warm day.
Look at the underside from both ends too, without going in. Trust the ruler more than your eyes.

## 6. Sleep
![Finished, with the string posts](pics/12_finished.png)

- **Doors:** stand each on two short 2x4 pieces, bars outside, and lean it on the snow. Do not fasten them. Check that you can push both over from inside.
- **Bed:** set a bed bridge at each end, wide edge level with the end of the snow and point inward. Pack about 3 in of snow on the floor between them, no closer to the end than the back of the middle red block. Then lay an insulated pad, on the boards at both ends, and a 0 F bag.
- **Air:** the gaps above, beside and below each door are the only fresh air. Keep them open, and keep the space under the bridges clear to the ground.
- **CO2 alarm:** use one rated for colder than the forecast low. Many stop at 32 F. The one on the list is rated to 14 F.
  - Charge it full. Set it to sound at 2,000 ppm or as near as it goes, never above 3,000.
  - Leave it out in the cold for an hour, then breathe on it until it sounds. If it does not, or it would not wake you, or the person outside cannot hear it with the doors shut, do not sleep in the shelter.
  - Stand it level with your head but about 2 ft to the side of your face. Your breath can set it off closer in.
- Change into dry clothes first.

**Do not sleep in it if:**
- It has not passed the weight test, or anything has cracked since. Passing alone is not enough: have someone qualified look at it.
- **Snow, or wind strong enough to move snow, is forecast.** If either starts, get out.
- It will be warmer than 23 F, colder than the alarm is rated for, or rain is coming.
- The ground at the feet is wet or icy, or either side has moved outward.
- The dark band shows on any stake.
- The wood did not drop all the way, or is not all the way out.
- The ruler shows 1 in of drop in all, or more than 3/4 in in a day.
- An air gap is blocked, or the CO2 alarm is missing.
- Nobody is awake outside for the whole night.

**Overnight**
- **If the alarm sounds, get out at once:** push a door over. Never silence it and stay. Go back in only when the gaps are clear and it reads under 1,000 ppm.
- With both ends sealed, CO2 climbs by about 10,000 ppm an hour. It passes 3,000 in about 15 minutes and 5,000 about ten minutes later, and could kill you within hours.
- So the person outside looks at both ends every 15 minutes, clears the gaps, and gets you out if it snows, snow blows, or the alarm sounds.
- No stove, candle or heater. Keep a shovel, phone and light inside.

## 7. Take it down
Every time, the morning after you sleep in it, or sooner if it thaws or nobody can stay with it: check that it is empty. From outside, standing clear of the ends, knock the snow down with the long pole, from the top. Then pull any plastic out of the heap and take it away with the wood and the stakes.
**Once the wood is out, never leave it standing with nobody there.** Someone could climb on it or crawl in.
