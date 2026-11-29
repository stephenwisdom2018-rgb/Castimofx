"""Owner (29 Nov): $100 start, one by one from $200 (small legs always, $200 Robust+, $300 legs, $400 3-green, $500 chain)
vs ALL at $300 (small legs always). Lot plan v2 and fixed 0.01. Closed trades. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd, numpy as np
import research.ladder as LD, research.ladder_daily as LDD, research.day_stop as DS

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    for lot, mu in (('PLAN', 100), ('FIXED', 1)):
        for name, lad in (('one by one', 'stepsboth'), ('all at 300', 'both300')):
            r = LD.run(lad, 100, pd.Timestamp(DS.S), maxu=mu)
            al = [LD.run(lad, 100, m, maxu=mu) for m in mons]
            d, bal = LDD.daily(100, lad, maxu=mu)
            mo = [round(bal[bal.index.to_period('M') == p].iloc[-1]) for p in sorted(set(bal.index.to_period('M')))]
            print(DS.Y, lot, name, 'END', r['end'], 'LOW', r['low'], 'DD', r['dd'], 'SURV', f"{sum(not a['dead'] for a in al)}/{len(al)}",
                  'MEDIAN', round(float(np.median([a['end'] for a in al]))), 'HIT', r['hit'], 'MONTHS', mo,
                  'DAYS', dict(green=int((d > 0).sum()), red=int((d < 0).sum()), worst=round(d.min())), flush=True)
