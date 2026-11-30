import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
sys.argv = ['x', '2026']
import research.apostle as A, pandas as pd, numpy as np
m1 = A.load(); mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
df = pd.read_csv('research/owner_nov_signals_v5.csv', parse_dates=['time'])
out = []
for SL in (5, 8, 10, 15, 20, 25, 30):
    for TP in (5, 10, 15, 20, 30, 40, 60):
        busy = pd.Timestamp(0); pnl = []; w = 0
        for _, s in df.iterrows():
            if s.time < busy: continue
            d = 1 if s.side == 'BUY' else -1; j = mt.searchsorted(s.time); e = s.entry + (ms[j] if d == 1 else 0)
            sl, tp = e - d * SL, e + d * TP
            hs = (ml[j:] <= sl) if d == 1 else (mh[j:] + ms[j:] >= sl); ht = (mh[j:] >= tp) if d == 1 else (ml[j:] + ms[j:] <= tp)
            a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
            if a == b == 10**9: break
            if b < a: pnl.append(TP - 0.1); w += 1
            else: pnl.append(-SL - 0.1)
            busy = mt[j + min(a, b)]
        eq = np.cumsum(pnl); dd = -(eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min()
        out.append((SL, TP, len(pnl), w, round(100 * w / len(pnl)), round(sum(pnl)), round(dd)))
t = pd.DataFrame(out, columns=['SL', 'TP', 'trades', 'wins', 'win%', 'net', 'drop']).sort_values('net', ascending=False)
print(t.head(12).to_string(index=False)); print(t[(t.SL == 10) & (t.TP == 20)].to_string(index=False))
