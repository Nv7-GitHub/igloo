"""How many Boston winters give a 4 day window for the shelter? NOAA daily records, Logan Airport, 1980-2026.
Day 1 pile snow, night 1 and 2 harden, day 3 lower the form and test, night 3 sleep."""
import os, sys, json, numpy as np, pandas as pd
src = sys.argv[1] if len(sys.argv) > 1 else 'https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/USW00014739.csv'
d = pd.read_csv(src, low_memory=False); d = d[d.Q_FLAG.isna() & d.ELEMENT.isin(['TMAX','TMIN','SNOW','PRCP'])]
p = d.pivot(index='DATE', columns='ELEMENT', values='DATA_VALUE'); p.index = pd.to_datetime(p.index.astype(str)); p = p.asfreq('D')
hi, lo = p.TMAX/10*1.8+32, p.TMIN/10*1.8+32; mean = (hi+lo)/2; snow = p.SNOW.fillna(0)/25.4; rain = (p.PRCP.fillna(0)/254).where(mean > 34, 0)
ELNINO = [1980,1983,1987,1988,1992,1995,1998,2003,2005,2007,2010,2015,2016,2019,2020,2024]      # CPC ONI, Dec-Feb
STRONG = [1983,1992,1998,2016,2024]                              # 1.5 or more
r = dict(starts={})
c = lambda ok, ys: (sum(bool(ok[y]) for y in ys), len(ys))
for sleepers, cold in ((1, 25), (2, 20)):                          # two people warm it more, so it must be colder outside to keep the snow face frozen
  ok = {}
  for y in range(1980, 2027):
      n = []
      for t in pd.date_range(f'{y}-01-05', f'{y}-02-25'):               # t = day 1
          D = lambda a, b: slice(t+pd.Timedelta(days=a), t+pd.Timedelta(days=b))
          if snow[D(-2, 0)].sum() < 3 or lo[D(0, 3)].isna().any(): continue
          # GHCN daily low falls near dawn, so night 1 = low of day 2, night 3 = low of day 4
          warm = (mean[D(1, 3)]-32).clip(lower=0).sum()
          if (lo[D(1, 2)] <= 27).all() and lo[D(3, 3)].iloc[0] <= cold and warm <= 8 and rain[D(0, 3)].sum() < .1: n.append(str(t.date()))
      ok[y] = n
  r[f'{sleepers} sleeping'] = dict(all=c(ok, list(ok)), elnino=c(ok, ELNINO), strong=c(ok, STRONG)); r['starts'][sleepers] = ok; print(sleepers, 'sleeping, night 3 at', cold, 'F or colder:', r[f'{sleepers} sleeping'])
json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weather.json'), 'w'))
