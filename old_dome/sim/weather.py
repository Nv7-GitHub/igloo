"""How often does Boston give a usable window? NOAA GHCN-Daily, Logan Airport, 1980-2026.
A window opens Jan 5 - Feb 20 on the day after >=3 in of new snow in 2 days. The wall then melts by degree-days."""
import sys, os, json, urllib.request, io
import numpy as np, pandas as pd
src = sys.argv[1] if len(sys.argv) > 1 else 'https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/USW00014739.csv'
d = pd.read_csv(src, low_memory=False); d = d[d.Q_FLAG.isna() & d.ELEMENT.isin(['TMAX','TMIN','SNOW','PRCP'])]
p = d.pivot(index='DATE', columns='ELEMENT', values='DATA_VALUE'); p.index = pd.to_datetime(p.index.astype(str)); p = p.asfreq('D')
hi, lo = p.TMAX/10, p.TMIN/10; mean = (hi+lo)/2; snow = p.SNOW.fillna(0)/25.4; rain = np.where(mean > 1, p.PRCP.fillna(0)/254, 0)
melt = 4*mean.clip(lower=0)/480*1000/25.4 + rain*25.4*4186*np.maximum(mean,0)/334e3/480*1000/25.4      # in/day, bare
rain = pd.Series(rain, p.index)
# Winters (named by their January) with Dec-Feb ONI >= +0.5 C, NOAA CPC oni.ascii.txt, read 2026-12-24.
ONI = {1980:.62,1983:2.14,1987:1.18,1988:.63,1992:1.54,1995:.88,1998:2.22,2003:.90,2005:.62,2007:.62,2010:1.47,2015:.73,2016:2.50,2019:.99,2020:.71,2024:1.84}
EN = set(ONI)
rows = []
for y in range(1980, 2027):
    best = None
    for day in pd.date_range(f'{y}-01-05', f'{y}-02-20'):
        if snow[day-pd.Timedelta(days=1):day].sum() < 3: continue
        w = slice(day+pd.Timedelta(days=1), day+pd.Timedelta(days=9)); m = melt[w]
        if m.isna().any(): continue
        # days 1-7 make + build, 8 tests, 9 first night: need <1.5 in melt before the tests, <2 in total, no big rain
        c = m.cumsum().values; good = c[7] < 1.5 and c[8] < 2.0 and rain[w].max() < .25 and (lo[w].iloc[:7] <= -3).sum() >= 4
        if good: best = str(day.date()); break
    rows.append((y, best, y in EN))
r = pd.DataFrame(rows, columns=['year','start','elnino']); n = r.start.notna()
print(r[n].to_string()); print('winters with a usable 9-day window:', n.sum(), 'of', len(r)); print('El Nino winters:', (n & r.elnino).sum(), 'of', r.elnino.sum())
strong = r.year.map(lambda y: ONI.get(y, 0) >= 1.5); print('strong El Nino winters (ONI >= 1.5):', (n & strong).sum(), 'of', strong.sum())
j = p[(p.index.month == 1) & (p.index.year >= 1996)]; print('Jan mean hi/lo F since 1996', round(j.TMAX.mean()/10*1.8+32,1), round(j.TMIN.mean()/10*1.8+32,1))
json.dump(dict(n=int(n.sum()), total=len(r), en=int((n&r.elnino).sum()), en_total=int(r.elnino.sum()), strong=int((n&strong).sum()), strong_total=int(strong.sum()), years=[[int(a),b,bool(c)] for a,b,c in rows]), open(os.path.join(os.path.dirname(__file__), '..', 'out', 'weather.json'), 'w'))
