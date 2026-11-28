"""All engines that pass the owner's $600 rule, each as its own engine (own magic, not in the day rule), 0.01:
Robust+ (day rule) + leg trades (research/leg_trades.py p3 steps1 tp10 cap10) + M5 3-green v2
(research/m5_three.py RSI 30, 3 green above SMA 10, M1 RSI 68, 5R, 1 re-entry 5R, trades may overlap)
+ M5 chain (research/m5_chain.py x3 re-entries 8R cap 15). Closed-trade drawdown. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import pandas as pd
import research.day_stop as DS, research.day_stop_report as R, research.reentry_v2 as RV, research.basket_hedge as BH
import research.m5_rsi_reentry as MR5, research.leg_trades as LT, research.m5_three as T, research.m5_chain as C

def engines():
    base = R.kept(BH.build()); L = []
    for fi in range(len(RV.prep)): L += LT.legs(fi, 'p3', 1, 10, 10)
    L = [(pd.Timestamp(a), pd.Timestamp(b), float(p)) for a, b, p in L if DS.S <= str(a) < DS.E]
    G3 = T.trades(30, '3g', 'above', 68, 5, None, re=1, rr_re=5, overlap=True)
    CH = [q[:3] for q in C.chains(3, 8, 15)]
    return base, L, G3, CH

if __name__ == '__main__':
    base, L, G3, CH = engines()
    for name, X in (('Robust+', base), ('legs', L), ('3green', G3), ('chain', CH), ('Robust+ legs', base + L),
                    ('Robust+ legs 3green', base + L + G3), ('ALL', base + L + G3 + CH)):
        print(DS.Y, name, MR5.stats(X), flush=True)
    s = pd.Series([q[2] for q in base + L + G3 + CH], index=[q[1] for q in base + L + G3 + CH]).sort_index()
    w = s.groupby(s.index.normalize()).sum().reindex(DS.DAYS, fill_value=0).resample('W-FRI').sum()
    print(DS.Y, 'WEEKS', [(str(k.date()), round(v)) for k, v in w.items()], flush=True)
