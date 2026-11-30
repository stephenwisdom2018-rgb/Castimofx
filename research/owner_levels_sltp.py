import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
sys.argv = ['x', '2026']
import research.apostle as A, pandas as pd, numpy as np
m1 = A.load(); mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
for name in ('v5', 'v6'):
    df = pd.read_csv(f'research/owner_nov_signals_{name}.csv', parse_dates=['time'])
    rows = []; busy = pd.Timestamp(0)
    for _, s in df.iterrows():
        if s.time < busy: rows.append((s.time, s.side, s.tf, 'skipped (trade open)', 0.0)); continue
        d = 1 if s.side == 'BUY' else -1; j = mt.searchsorted(s.time); e = s.entry + (ms[j] if d == 1 else 0)
        sl, tp = e - d * 10, e + d * 20
        hs = (ml[j:] <= sl) if d == 1 else (mh[j:] + ms[j:] >= sl); ht = (mh[j:] >= tp) if d == 1 else (ml[j:] + ms[j:] <= tp)
        a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
        res = ('WIN', 20.0) if b < a else ('LOSS', -10.0); k = min(a, b); busy = mt[j + k]
        rows.append((s.time, s.side, s.tf, res[0], res[1] - 0.1, mt[j + k]))
    t = pd.DataFrame([r[:5] for r in rows], columns=['time', 'side', 'tf', 'result', 'pnl']); t['bal'] = t.pnl.cumsum()
    eq = t.pnl.cumsum().to_numpy(); dd = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
    tk = t[t.result.isin(['WIN', 'LOSS'])]
    print(name, 'trades', len(tk), 'wins', (tk.result == 'WIN').sum(), 'losses', (tk.result == 'LOSS').sum(), 'skipped', (t.result.str.startswith('skip')).sum(), 'net', round(t.pnl.sum(), 1), 'max drop', round(dd, 1))
    if name == 'v5': print(t.to_string())
