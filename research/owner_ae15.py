"""Owner drawing 23 Dec 2026 (research/owner_examples_23dec/), 1-minute chart. BUY (sell = mirror):
 highs A > B > C > D > E (each a leg where RSI reached 70+), lows 1 > 2 > 3 > 4 (RSI 30 or less), alternating
 A 1 B 2 C 3 D 4 E. E must be BELOW low 3. Then low 5 (RSI 30 or less, it is the leg after E) must stay ABOVE low 4.
 BUY when price breaks back above E. If price goes below 4 before breaking E -> no trade.
 Swings: research/picture_fresh.swings with RSI 70/30 (a high is known when RSI next reaches 30).
 VALIDITY ONLY (owner: no money figures yet).
python research/owner_ae15.py 2026-11  -> list of setups;  add 'draw' to draw the first few."""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import picture_fresh as pf
pf.HI, pf.LO = 70.0, 30.0

def load():
    import os
    df = pd.read_csv(os.environ.get('M1_FILE', 'data/XAUUSDb_M1_2025-12_2026-11.csv'), sep='\t')
    df.columns = [c.strip('<>').lower() for c in df.columns]
    df.index = pd.to_datetime(df.date + ' ' + df.time, format='%Y.%m.%d %H:%M:%S')
    return df

def find(df, month):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c)); out = []
    for k in range(8, len(sw)):
        s9 = sw[k - 8:k + 1]
        kinds = ''.join(x[0] for x in s9)
        for d, pat in ((1, 'HLHLHLHLH'), (-1, 'LHLHLHLHL')):
            if kinds != pat: continue
            P = [d * x[1] for x in s9]           # buy space: highs/lows flipped for sells
            A, n1, B, n2, C, n3, D, n4, E = P
            if not (A > B > C > D > E and n1 > n2 > n3 > n4): continue
            if not E < n3: continue
            t0 = s9[-1][3]                        # E known (RSI reached 30): the leg to 5 has started
            if df.index[t0].strftime('%Y-%m') != month: continue
            low5, i5 = None, None
            for t in range(t0, min(len(h), t0 + 3 * 1440)):
                lo = d * l[t] if d == 1 else d * h[t]; hi = d * h[t] if d == 1 else d * l[t]
                if low5 is None or lo < low5: low5, i5 = lo, t
                if low5 <= n4: break             # went below 4: no trade
                if hi > E and t > t0:
                    out.append(dict(d=d, pts={n: (x[2], x[1]) for n, x in zip(['A', '1', 'B', '2', 'C', '3', 'D', '4', 'E'], s9)},
                                    five=(i5, d * low5), buy=(t, d * E)))
                    break
    return out

if __name__ == '__main__':
    month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
    df = load(); S = find(df, month); ix = df.index
    print(f'{month}: {len(S)} setups ({sum(s["d"] == 1 for s in S)} buys, {sum(s["d"] == -1 for s in S)} sells)')
    for s in S:
        p = s['pts']
        print(('BUY ' if s['d'] == 1 else 'SELL'), 'A', ix[p['A'][0]].strftime('%d %b %H:%M'), '| E', ix[p['E'][0]].strftime('%H:%M'), f"{p['E'][1]:.2f}",
              '| 4', f"{p['4'][1]:.2f}", '| 5', ix[s['five'][0]].strftime('%H:%M'), f"{s['five'][1]:.2f}", '| entry', ix[s['buy'][0]].strftime('%d %b %H:%M'))
