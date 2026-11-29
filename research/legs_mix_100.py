"""Owner (29 Nov): $100 account at a FIXED 0.01, legs separate (v1.26: small legs below $300, normal legs from $300)
vs mixed (v1.27: small legs always + normal legs from $300). ALL other modes from $300. Closed trades. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd
import research.ladder as LD, research.ladder_daily as LDD, research.day_stop as DS

if __name__ == '__main__':
    mons = pd.date_range(DS.S, DS.E, freq='W-MON')
    for name, lad in (('separate', 'jump 300'), ('mixed', 'both300')):
        r = LD.run(lad, 100, pd.Timestamp(DS.S), maxu=1)
        surv = sum(not LD.run(lad, 100, m, maxu=1)['dead'] for m in mons)
        d, bal = LDD.daily(100, lad, maxu=1)
        print(DS.Y, name, 'END', r['end'], 'LOW', r['low'], 'DD', r['dd'], 'SURV', f'{surv}/{len(mons)}', 'HIT', r['hit'],
              'MONTHS', [round(bal[bal.index.to_period('M') == p].iloc[-1]) for p in sorted(set(bal.index.to_period('M')))],
              'DAYS', dict(green=int((d > 0).sum()), red=int((d < 0).sum()), avg=round(d.mean(), 1), best=round(d.max()), worst=round(d.min()),
                           red50=int((d <= -50).sum())), flush=True)
