"""Owner (1 Dec 2026): which ENTRY CANDLE works best at the A-F line (owner_abcdef setups)? From the moment price is back
at the B line, look up to `wait` M1 bars for the trigger (BUY side; SELL mirrors). Entry = close of the trigger candle.
Triggers: touch (no candle, entry at the line), doji, strong bull (body >= 70% of range and range >= 20-bar average),
engulfing, hammer (lower wick >= 2x body), 3 green, 3 green above MA10. Check: +X before -X from the entry (M1)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_abcdef as F
m1 = A.load(); o, h, l, c = (m1[x].to_numpy() for x in ('o', 'h', 'l', 'c')); t = m1.index
ma = pd.Series(c).rolling(10).mean().to_numpy(); rng = h - l; avg = pd.Series(rng).rolling(20).mean().to_numpy()
st = pd.read_csv('research/owner_abcdef_2026.csv', parse_dates=['entry_t'])

def trig(name, j, d):
    body = (c[j] - o[j]) * d; up = body > 0
    if name == 'doji': return abs(c[j] - o[j]) <= 0.1 * rng[j] and rng[j] > 0
    if name == 'strong': return up and body >= 0.7 * rng[j] and rng[j] >= avg[j]
    if name == 'engulf': return up and (c[j - 1] - o[j - 1]) * d < 0 and abs(c[j] - o[j]) > abs(c[j - 1] - o[j - 1])
    if name == 'hammer':
        wick = (min(o[j], c[j]) - l[j]) if d == 1 else (h[j] - max(o[j], c[j]))
        return wick >= 2 * abs(c[j] - o[j]) and wick > 0
    if name == '3green': return all((c[k] - o[k]) * d > 0 for k in (j - 2, j - 1, j))
    if name == '3green_ma': return all((c[k] - o[k]) * d > 0 and (c[k] - ma[k]) * d > 0 for k in (j - 2, j - 1, j))

def run(name, wait=30, sub=None):
    res = {5: [], 10: [], 20: []}; n = 0
    for r in st.itertuples():
        if sub and r.how != sub: continue
        j0 = t.searchsorted(r.entry_t)
        if name == 'touch': j, e = j0, r.line
        else:
            j = next((k for k in range(j0, min(j0 + wait, len(c))) if trig(name, k, r.d)), None)
            if j is None: continue
            e = c[j]
        n += 1
        for X in res:
            x = F.first_hit(m1, t[j], e, r.d, X)
            if x is not None: res[X].append(x)
    return n, [round(100 * np.mean(v)) if v else None for v in res.values()]

if __name__ == '__main__':
    for sub in (None, 'at line'):
        print('ALL' if sub is None else 'AT LINE only')
        for name in ('touch', 'doji', 'strong', 'engulf', 'hammer', '3green', '3green_ma'):
            print(' ', name, run(name, sub=sub))
