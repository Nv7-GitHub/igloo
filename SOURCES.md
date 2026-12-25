# Where the numbers come from

- **Measured**: somebody measured it, on their snow. Papers are listed in [papers/papers.csv](papers/papers.csv).
- **Simulated**: our own `snow_check.py`, `shelter.py` and `weather.py`. No better than the numbers fed in.
- **Guess**: no source, or not yet checked on your snow.

**Tested on this shelter: nothing yet.** The checks in [BUILD.md](BUILD.md) are what turn guesses into facts.

## Strength
| Number | Value | Label and source |
|---|---|---|
| Snow in a real igloo, density | 430 kg/m3 | Measured, Handy p.278 |
| Its base stress | 5.5 kPa | Handy p.278 |
| Cohesion, friction | 4.9 kPa, 33 deg | Measured, Handy p.279. **Our "low" strength** |
| Crushing strength from those two | 18 kPa | Handy p.279 |
| Same snow, first test with a warm instrument | cohesion 33 kPa, crushing 127 kPa | Handy p.279. Not used: the instrument may have melted and refrozen the snow |
| Crushing strength as snow ages | 9-16 kPa at 30 min, 14-28 at 1 h, 18-40 at 2 h, 40-87 at about 3 days, 90-115 at 6 days | Fukue's data in CRREL 97-3, Fig. 2 p.4. Read off a plot, so +/-15% |
| Tension, sieved snow, 4 days at -20 C | mostly 20-30 kPa above 300 kg/m3, a few under 10 | Measured, Upadhyay 2007 pp.790-794, Fig. 8 |
| Tension, young snow | under 10 kPa | Keeler, cited in Upadhyay p.788 |
| Tension, large samples | about 1.5 kPa | McClung, cited in Upadhyay p.789. Big pieces are weaker than small ones |
| Shear, compacted snow, -5 to 0 C | about 70 kPa at 300 kg/m3, 170 at 500; far lower when loaded fast | Measured, Wei 2025 p.6, Fig. 9 p.8 |

The Handy PDF does not show its year or volume, so "1973, vol. 26" is unconfirmed.

## Creep (slow sagging)
| Number | Value | Label and source |
|---|---|---|
| Creep law | constants in Table 1 p.15, Q on p.9 | Measured fit, CRREL TR-20-4. Scatter is large: R2 0.44, p.13 |
| Viscosity in general | spans 4-5 powers of ten at one density | Mellor 1975 p.264 |
| Igloos shorten by creep | yes | Handy p.278 |

## Heat, air and melting
| Number | Value | Label and source |
|---|---|---|
| Heat loss through an igloo wall | 2.24 W/m2/C at 14.7 cm | Measured, Kershaw p.336 |
| Empty igloo vs outside | about 5 C warmer | Measured, Kershaw |
| Sleeper's CO2 | 13 L/h | Guess (textbook figure, not in `papers/`) |
| CO2 build-up, both ends sealed | about 10,000 ppm an hour | Worked out: 13 L/h into about 1.24 m3 of air |
| CO2 alarm, GasDog GD1000-BCM01 | 400-5,000 ppm, 14 to 122 F | Maker's page, gasdog.com/portable-co2-alarm. Not tested |
| Melt per degree-day | 2.74 mm/C/day typical, 1.6-6.0 range | USDA National Engineering Handbook 630 ch. 11. We plan with 4 |

## Weather
Logan Airport records, NOAA GHCN-Daily, 1980-2026. The rules are in `weather.py`.
