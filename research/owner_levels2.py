"""Owner level strategy v2 (rules from the 28/29 Oct checks with the owner, 30 Nov 2026; see OWNER_LEVELS_NOTES.md).
LINES: M5 RSI14 swing lines (owner_levels.make_lines), ALL kept `days` days (no $10 merge, nothing forgotten: owner
"those lines are not dead"; 28 Oct the 4028 line between the newest low and high still traded).
SIGNAL (M5 and M15): a candle touches BOTH a line and the MA10, then 2 more candles of the same colour follow (through or
beyond the MA on the trade side). Entry = close of the 3rd candle.
TRADE: one at a time. Same-side signal while open = ignored. Opposite valid signal = close and reverse.
- The open trade's line and the lines its move went through (trend confirmed) give no opposite signal.
- Reversal (against the open / last trade) at a NOT-recent line (not the most recent swing high / low) needs 2 signals at
  that same line (separate candles); enter on the 2nd. With-trend or recent line: at once.
Stop $sl, target $tp; after a stop the next trade's target is $tp_after. 0.01 lot ($1 per $1), $0.10 cost, spread on buys."""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_levels as O

def signals(B, lines, S, E, days=60):
    out = []
    for tf in (5, 15):
        b = B[tf].loc[pd.Timestamp(S) - pd.Timedelta(hours=2):E]
        o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); ix = b.index
        for a in range(len(b) - 2):
            if np.isnan(m[a]) or not (l[a] <= m[a] <= h[a]): continue
            t_end = ix[a + 2] + pd.Timedelta(minutes=tf)
            if not (pd.Timestamp(S) <= t_end < pd.Timestamp(E)): continue
            for d in (1, -1):
                if not all((c[j] - o[j]) * d > 0 for j in range(a, a + 3)): continue
                if not all((l[j] <= m[j] <= h[j]) or ((l[j] > m[j]) if d == 1 else (h[j] < m[j])) for j in (a + 1, a + 2)): continue
                act = [x for x in lines if ix[a] - pd.Timedelta(days=days) < x[3] <= ix[a]]
                hi = max((x for x in act if x[0] == 'high'), key=lambda x: x[3], default=None)
                lo = max((x for x in act if x[0] == 'low'), key=lambda x: x[3], default=None)
                for x in act:
                    if l[a] <= x[1] <= h[a]:
                        out.append(dict(time=t_end, touch=ix[a], tf=tf, d=d, entry=c[a + 2], line=round(x[1], 2),
                                        recent=(x is hi or x is lo)))
    out.sort(key=lambda s: (s['time'], s['tf']))
    return out

def simulate(m1, sigs, sl=10.0, tp=20.0, tp_after=None, comm=0.10):
    tp_after = tp if tp_after is None else tp_after
    mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index
    cnt = {}; trades = []; pos = None; last_d = 0; last_stop = False
    def close(k, px, why):
        nonlocal pos, last_stop
        d = pos['d']; pnl = (px - pos['e']) * d - comm
        trades.append(dict(open=pos['t'], close=mt[k], side='BUY' if d == 1 else 'SELL', entry=round(pos['e'], 2),
                           exit=round(px, 2), pnl=round(pnl, 2), why=why, worst=round(pos['worst'], 2)))
        last_stop = why == 'stop'; pos = None
    def advance(j_to):                                  # run the open trade on M1 up to (not incl.) j_to
        if pos is None: return
        j0 = pos['j']; d = pos['d']
        if j_to <= j0: return
        hi, lo, sp = mh[j0:j_to], ml[j0:j_to], ms[j0:j_to]
        hs = (lo <= pos['sl']) if d == 1 else (hi + sp >= pos['sl'])
        ht = (hi >= pos['tp']) if d == 1 else (lo + sp <= pos['tp'])
        a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
        k = min(a, b)
        seg = slice(0, (k + 1) if k < 10**9 else None)
        adv = ((lo[seg] - pos['e']).min() if d == 1 else (pos['e'] - hi[seg] - sp[seg]).min())
        pos['worst'] = min(pos['worst'], adv)
        pos['ext'] = max(pos['ext'], hi[seg].max()) if d == 1 else min(pos['ext'], lo[seg].min())
        if k == 10**9: pos['j'] = j_to; return
        if a <= b: close(j0 + a, pos['sl'], 'stop')
        else: close(j0 + b, pos['tp'], 'target')
    for s in sigs:
        j = mt.searchsorted(s['time']); advance(j)
        L, d = s['line'], s['d']
        cur = pos['d'] if pos else last_d
        if pos and d == pos['d']: continue              # same side while open: ignore
        if pos:                                         # line confirmed by the open trade's move: no opposite signal
            top, bot = max(pos['e'], pos['line'], pos['ext']), min(pos['e'], pos['line'], pos['ext'])
            if bot <= L <= top: continue
        if cur and d != cur and not s['recent']:        # reversal at an old line: 2 signals at the same line
            c0 = cnt.get((L, d))
            if c0 is None or s['touch'] <= c0:
                cnt[(L, d)] = s['time']; continue
        if pos: close(j, s['entry'], 'switch')
        e = s['entry'] + (ms[j] if d == 1 and j < len(ms) else 0)
        t = tp_after if last_stop else tp
        pos = dict(t=s['time'], j=j, d=d, e=e, sl=e - d * sl, tp=e + d * t, worst=0.0, ext=e, line=L)
        last_d = d; cnt.pop((L, d), None)
    advance(len(mt))
    return pd.DataFrame(trades)

def report(tr):
    eq = tr.pnl.cumsum().to_numpy(); peak = np.maximum.accumulate(np.r_[0, eq])[:-1]
    open_dd = (peak - (np.r_[0, eq][:-1] + tr.worst.to_numpy())).max()   # drop incl. the open trade's worst point
    return dict(trades=len(tr), win=round(100 * (tr.pnl > 0).mean()), net=round(tr.pnl.sum()), min_bal=round(open_dd))

def signals_tf(B, lines, S, E, tfs=(1, 5), days=60):
    """Same signal rule on any timeframes (owner 30 Nov: lines from M1, signals M1 then M5). Fast line lookup.
    Returns dicts with the line kind (for the breakout reading)."""
    rt = np.array([x[3] for x in lines], dtype='datetime64[ns]'); lp = np.array([x[1] for x in lines])
    lk = np.array([x[0] == 'high' for x in lines]); order = np.argsort(rt); rt, lp, lk = rt[order], lp[order], lk[order]
    out = []; S, E = pd.Timestamp(S), pd.Timestamp(E); life = np.timedelta64(days, 'D')
    for tf in tfs:
        b = B[tf].loc[S - pd.Timedelta(hours=2):E]
        o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); ix = b.index.values
        for a in range(len(b) - 2):
            if np.isnan(m[a]) or not (l[a] <= m[a] <= h[a]): continue
            t_end = pd.Timestamp(ix[a + 2]) + pd.Timedelta(minutes=tf)
            if not (S <= t_end < E): continue
            for d in (1, -1):
                if not all((c[j] - o[j]) * d > 0 for j in range(a, a + 3)): continue
                if not all((l[j] <= m[j] <= h[j]) or ((l[j] > m[j]) if d == 1 else (h[j] < m[j])) for j in (a + 1, a + 2)): continue
                i1 = np.searchsorted(rt, ix[a], side='right'); i0 = np.searchsorted(rt, ix[a] - life, side='right')
                sel = (lp[i0:i1] >= l[a]) & (lp[i0:i1] <= h[a])
                for p, hk in zip(lp[i0:i1][sel], lk[i0:i1][sel]):
                    out.append(dict(time=t_end, touch=pd.Timestamp(ix[a]), tf=tf, d=d, entry=c[a + 2], line=round(p, 2),
                                    kind='high' if hk else 'low'))
    out.sort(key=lambda s: (s['time'], s['tf']))
    return out
