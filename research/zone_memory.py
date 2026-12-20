"""Zone structure with long memory (5/30/90/400 days) and accuracy by wait time. Uses research/zone_structure.py."""
import sys, os; sys.path.insert(0,'.'); sys.path.insert(0,'research')
import pandas as pd, numpy as np
from castimofx import load_csv
import zone_structure as z
bk=[(0,24,'< 1 day'),(24,120,'1-5 days'),(120,720,'5-30 days'),(720,2160,'30-90 days'),(2160,1e9,'90+ days')]
for fp,start in (('data/XAUUSDb_M1_2025-12_2026-11.csv','2026-01-01'),('data/XAUUSDb_M1_2025-01_2025-08.csv','2025-01-01')):
    df=load_csv(fp)
    for days in (5,30,90,400):
        z.MAX_DAYS=days
        r=z.run(df)
        zs=z.zones(df); 
        # drop zones created in the warm-up month
        r=r[(r.found==0)|(r.time>=start)]
        print(f'\n{fp[22:29]} memory {days} days')
        for m in ('OLD','G1','F1'):
            x=r[r['mode']==m]; f=x[x.found==1]
            print(f'  {m}: zones {len(x)}, bought {len(f)} ({100*len(f)/len(x):.0f}%), win@TP20 {100*(f.tp20.dropna()>0).mean():.0f}%, win@TP10 {100*(f.tp10.dropna()>0).mean():.0f}%')
            if days==400 and m!='OLD':
                for a,b,lab in bk:
                    g=f[(f.wait_h>=a)&(f.wait_h<b)]
                    if len(g): print(f'      waited {lab:11}: {len(g):4} trades, win@TP20 {100*(g.tp20.dropna()>0).mean():.0f}%, win@TP10 {100*(g.tp10.dropna()>0).mean():.0f}%')
