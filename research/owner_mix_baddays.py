"""Owner (1 Dec 2026): why does the full mix lose big on some days / weeks? Daily P&L of the full mix (A-F mix + pyramid +
order block M5 + FVG M15) vs the market that day: range, trend (efficiency = |close-open| / range), range vs the 20-day
average (consolidation < 0.7), average spread, weekday, and which parts / hours lost."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.owner_af_ideas as I

def day_table(m, t):
    dd = m.resample('D').agg(dict(o='first', h='max', l='min', c='last', sp='mean')).dropna()
    dd['range'] = dd.h - dd.l; dd['eff'] = (dd.c - dd.o).abs() / dd.range; dd['rel'] = dd.range / dd.range.rolling(20).mean().shift(1)
    dd['sp'] = dd.sp.round(2); dd['dow'] = dd.index.dayofweek
    pnl = t.groupby(t.out.dt.normalize()).pnl.sum(); dd['pnl'] = pnl.reindex(dd.index).fillna(0)
    dd['n'] = t.groupby(t.out.dt.normalize()).size().reindex(dd.index).fillna(0)
    return dd

if __name__ == '__main__':
    P = '/tmp/claude-0/-home-user-Castimofx/bb4daf09-92ef-5dc5-8860-591d9d13dcd4/scratchpad/'
    for y, f in (('2026', 'data/XAUUSDb_M1_2025-12_2026-11.csv'), ('2025', 'data/XAUUSDb_M1_2025-01_2025-08.csv')):
        m = I.load(f); t = pd.read_pickle(P + f'full{y}.pkl'); dd = day_table(m, t)
        dd = dd[(dd.index >= t.t.min().normalize()) & (dd.index <= t.out.max())]
        dd['grp'] = pd.cut(dd.pnl, [-1e9, -100, 0, 100, 1e9], labels=['bad (<-100)', 'red', 'green', 'big (>100)'])
        print(y, dd.groupby('grp', observed=True)[['range', 'eff', 'rel', 'sp', 'n']].mean().round(2).assign(days=dd.groupby('grp', observed=True).size()))
        dd['trend'] = pd.cut(dd.eff, [0, 0.3, 0.6, 1.01], labels=['chop', 'mixed', 'trend']); dd['size'] = pd.cut(dd.rel, [0, 0.7, 1.3, 9], labels=['quiet', 'normal', 'wild'])
        print(dd.groupby(['trend', 'size'], observed=True).pnl.agg(['count', 'mean', 'sum']).round(1))
        print('weekday', dd.groupby('dow').pnl.agg(['count', 'mean']).round(1).to_dict('index'))
        bad = dd[dd.pnl < -100].index
        tb = t[t.out.dt.normalize().isin(bad)]
        if 'part' in tb: print('parts on bad days', tb.groupby(tb.part.fillna('smc')).pnl.sum().round().sort_values().to_dict())
        print('hours on bad days', tb.groupby(tb.t.dt.hour).pnl.sum().round().sort_values().head(6).to_dict())
        red = (dd.pnl < 0).astype(int); runs = red.groupby((red != red.shift()).cumsum()).agg(['sum', 'size'])
        streak = dd.pnl.groupby((red != red.shift()).cumsum()).sum()[runs['sum'] >= 3]
        print('red streaks >= 3 days:', len(streak), 'worst', [round(x) for x in sorted(streak)[:5]])
