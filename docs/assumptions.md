# Where every number comes from

Three labels are used here and in the build guide:

- **Measured (paper)**: somebody measured it, on their snow. Page given. PDFs are listed in `papers/papers.csv`.
- **Simulated**: our own scripts in `sim/`. No better than the numbers fed in.
- **Guess**: no source, or not yet checked on your snow.

**Tested on this igloo: nothing yet.** No part has been cut and no block has been made. The tests in
[build_guide.md](build_guide.md) are what turn guesses into facts.

## Strength
| Number | Value | Label and source |
|---|---|---|
| Snow in a real igloo, density | 430 kg/m3 | Measured, Handy p.278 |
| Its base stress | 5.5 kPa | Handy p.278 |
| Cohesion, friction | 4.9 kPa, 33 deg | Measured, Handy p.279. **Our "low" strength** |
| Crushing strength from those two | 18 kPa | Handy p.279 |
| Same snow, first test with a warm instrument | cohesion 33 kPa, crushing 127 kPa | Handy p.279. Not used: the instrument may have melted and refrozen the snow |
| Crushing strength as snow ages | 9-16 kPa at 30 min, 14-28 at 1 h, 18-40 at 2 h, 40-87 at about 3 days, 90-115 at 6 days | Fukue's data in CRREL 97-3, Fig. 2 p.4. Read off a plot, so +/-15% |
| "Mid" strength | cohesion 9.8 kPa, 33 deg, crushing 36 kPa | Guess: twice Handy, about Fukue at 2 h. **Blocks must prove it before anyone relies on it** |
| Tension, sieved snow, 4 days at -20 C | mostly 20-30 kPa above 300 kg/m3, a few under 10 | Measured, Upadhyay 2007 pp.790-794, Fig. 8 |
| Tension, young snow | under 10 kPa | Keeler, cited in Upadhyay p.788 |
| Tension, large samples | about 1.5 kPa | McClung, cited in Upadhyay p.789. Big pieces are weaker than small ones |
| Shear, compacted snow, -5 to 0 C | about 70 kPa at 300 kg/m3, 170 at 500; far lower when loaded fast | Measured, Wei 2025 p.6, Fig. 9 p.8 |

The Handy PDF does not show its year or volume, so "1973, vol. 26" is unconfirmed.

### What this did to the design
With the low strength, simulated stress reaches or passes strength in some cases:

| Case (simulated) | Peak tension | Peak compression | Share of low strength |
|---|---|---|---|
| Own weight, no collar | 4.4 kPa | 14.3 kPa | 0.82 |
| Own weight, collar | 3.5 | 13.0 | 0.66 |
| 315 lb test, no collar | 6.9 | 27.3 | **1.29** |
| 315 lb test, collar | 5.2 | 27.5 | 0.99 |
| 315 lb test, collar, 2 in melted | 5.9 | 35.8 | **1.37** |
| Person standing above the door, collar | 7.6 | 19.5 | **1.44** |

Two things changed: a **6 in snow collar** is packed round the door, reaching 12 in past it, and **pillar tests must show at least
36 kPa** before the load test or a night inside. No strength was raised to get a pass.

How much total load the simulated dome survives when failed snow is removed step by step:

| Case, with collar | Low strength | Mid strength |
|---|---|---|
| Own weight | 1.5x, fails at 2x | 3x or more |
| Own weight, 2 in melted | 1.5x, fails at 2x | 3x or more |
| 315 lb test | 1.0x, fails at 1.25x | 2x, fails at 2.5x |
| 315 lb test, 2 in melted | **fails at 1x** | 1.25x, fails at 1.5x |

Thrust line (assumes no tension at all, ignores the door), share of wall needed: own weight 52%, 2 in melted 68%, 3 in 82%,
4 in 102% (fails), 315 lb on crown 41%, with 2 in melted 66%.

**Not modelled:** joints between blocks, badly fitting blocks, ground that softens or settles, wind, and the half-built dome.
Peak stress at the door top is not settled: it rose about 20% with a finer mesh. Factors above are therefore not safety factors you can lean on.

## Creep (slow sagging)
| Number | Value | Label and source |
|---|---|---|
| Creep law | constants in Table 1 p.15, Q on p.9 | Measured fit, CRREL TR-20-4. Scatter is large: R2 0.44, p.13 |
| Viscosity in general | spans 4-5 powers of ten at one density | Mellor 1975 p.264 |
| Igloos shorten by creep | yes | Handy p.278 |

Simulated crown sag, mm/day. The old viscosity was 10-30 times too stiff, so earlier sag numbers were far too low.

| Density | -9 C | -3 C | -0.5 C |
|---|---|---|---|
| 400 kg/m3 | 7.2 | 15.7 | 21.5 |
| 450 | 4.7 | 9.7 | 12.9 |
| 480 (target) | 3.4 | 6.8 | 8.9 |
| 550 | 1.4 | 2.6 | 3.4 |

So a crown dropping about 1/4 in a day is expected. More than 1/2 in a day means light or warm snow: do not sleep.

## Heat, air and melting
| Number | Value | Label and source |
|---|---|---|
| Heat loss through an igloo wall | 2.24 W/m2/C at 14.7 cm | Measured, Kershaw p.336. Our model says 1.76, so it is **too optimistic** |
| Empty igloo vs outside | about 5 C warmer | Measured, Kershaw |
| Inside with one sleeper | about 7 F warmer than outside | Simulated |
| Sleeper's CO2 | 13 L/h | Guess (textbook figure, not in `papers/`) |
| CO2 after 8 h, vents clear | 2,400 ppm | Simulated |
| 3 of 5 roof holes frosted | 5,000 ppm | Simulated |
| Door gap 80% blocked by snow | 4,500 ppm | Simulated |
| Old three 1 in holes | 8,600 ppm | Simulated, rejected |
| Everything sealed | 35,000 ppm, **dangerous** | Simulated |
| Melt per degree-day | 2.74 mm/C/day typical, 1.6-6.0 range | USDA National Engineering Handbook 630 ch. 11. We plan with 4 |
| Wall lost at a 40 F daily mean | 1.0 in/day typical, 1.5 planned, 2.2 worst | Simulated |
| Tarp cuts melt | no credit taken | No source found |
| Freezing a flooded 8 in block | 148 h at 25 F, 87 h at 20 F | Simulated. Why blocks are rammed, not flooded |
| Freezing a rammed block, 6% water | 21 h at 25 F, 12 h at 20 F | Simulated |

30 F outside gives about 37 F inside, which melts the inner face. That is where the 25 F limit comes from.

## Weather
Logan Airport records (NOAA GHCN-Daily), 1980-2026: a usable 9-day window came in **22 of 47 winters**, 8 of 16 El Nino winters and
2 of 5 strong ones. The rules are in `sim/weather.py`; the melt part is simulated. NOAA's 10 December 2026 outlook puts a strong
or very strong El Nino in January-March 2027 above 81%. **It is about an even bet, possibly worse, that this winter offers a window at all.**

## Still guesses until you measure them
- Block density 480 kg/m3 and 6% water: weigh the blocks.
- That Briggs Field snow, rammed by hand, gets near these strengths: pillar and beam tests.
- Hours of work per day, blocks per hour, blocks broken.
- That cleats, props and slush joints hold each course while it freezes. Nothing here has been simulated.
- Plywood 0.205 in and hardboard 0.115 in thick: measure, then cut the fit gauge first.
