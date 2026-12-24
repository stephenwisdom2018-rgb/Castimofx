"""Owner 24 Dec: pauses - stop NEW trades after big losses or after good profits. Ladder B no legs, max 5 open,
normal stops (corrected 2026 list to 23 Dec, research/mix_list_mid.py columns pnl/out). Open trades keep running.
Rules use CLOSED results known at the entry time. Prints 0.01 results and any-day $300 starts (ladder + lot plan)."""
import sys, numpy as np, pandas as pd
M = pd.read_csv('research/mix_mid_2026.csv', parse_dates=['t', 'out']).sort_values('t').reset_index(drop=True)
tt, oo, pp, ee = M.t.to_numpy(), M.out.to_numpy(), M.pnl.to_numpy(), M.eng.to_numpy()
day = M.t.dt.normalize().to_numpy(); wk = M.t.dt.to_period('W').astype(str).to_numpy()
NEED = {'m5': 0, 'g3': 250, 'chain': 250, 'main': 300}
def lot(b): return 1 if b < 500 else (2 if b < 1500 else int(b // 500))

def run(rule, S0=None, i0=0):
    bal = S0 if S0 else 0.0; low = bal; pend = []; dpl = {}; wpl = {}; streak = 0; pause_to = np.datetime64('1970-01-01')
    keep = []
    for j in range(i0, len(tt)):
        while pend and pend[0][0] <= tt[j]:
            o, p, d0, w0 = pend.pop(0); bal += p; low = min(low, bal); dpl[d0] = dpl.get(d0, 0) + p; wpl[w0] = wpl.get(w0, 0) + p
            streak = streak + 1 if p < 0 else 0
            if rule.get('streak') and streak >= rule['streak']: pause_to = o + np.timedelta64(rule['hrs'], 'h'); streak = 0
            if S0 and bal <= 0: return dict(blown=True, low=low, end=0)
        if S0 and bal < NEED[ee[j]]: continue
        if len(pend) >= 5: continue
        d = day[j]; sc = lot(bal) if S0 else 1; dp = dpl.get(d, 0) / sc; wp = wpl.get(wk[j], 0) / sc
        if rule.get('dl') and dp <= -rule['dl']: continue
        if rule.get('dp') and dp >= rule['dp']: continue
        if rule.get('wp') and wp >= rule['wp']: continue
        if rule.get('wl') and wp <= -rule['wl']: continue
        if tt[j] < pause_to: continue
        if rule.get('trail') and dp < rule['trail'][0] and max(0, 0) >= 0:
            pass
        p = pp[j] * sc; pend.append((oo[j], p, d, wk[j])); pend.sort(key=lambda q: q[0]); keep.append((oo[j], pp[j]))
    for o, p, d0, w0 in pend:
        bal += p; low = min(low, bal)
        if S0 and bal <= 0: return dict(blown=True, low=low, end=0)
    if S0: return dict(blown=False, low=low, end=bal)
    K = pd.DataFrame(keep, columns=['o', 'p']).sort_values('o'); eq = K.p.cumsum().to_numpy(); dd = (np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()
    dy = K.groupby(K.o.dt.normalize()).p.sum(); mo = K.groupby(K.o.dt.to_period('M')).p.sum()
    return dict(year=round(K.p.sum()), drop=round(dd), wday=round(dy.min()), green=int((mo > 0).sum()), wmonth=round(mo.min()))

starts = [int(np.searchsorted(tt, d)) for d in sorted(set(day))]
RULES = {'none': {}}
for x in (50, 75, 100, 150): RULES[f'day loss -{x} pause'] = dict(dl=x)
for x in (100, 150, 200, 300): RULES[f'day profit +{x} pause'] = dict(dp=x)
for x in (300, 500, 800): RULES[f'week profit +{x} pause'] = dict(wp=x)
for x in (200, 300): RULES[f'week loss -{x} pause'] = dict(wl=x)
for n, h in ((3, 2), (4, 4), (5, 4), (5, 12), (6, 24)): RULES[f'{n} losses in a row -> {h}h'] = dict(streak=n, hrs=h)
RULES['day -75 & +200'] = dict(dl=75, dp=200)
RULES['day -100 & +300'] = dict(dl=100, dp=300)
RULES['day -100 & 5 losses 4h'] = dict(dl=100, streak=5, hrs=4)
for name, r in RULES.items():
    a = run(r); B = [run(r, 300, i) for i in starts]
    print(f"{name:26} | {a['year']:+6} | drop {a['drop']:4} | worst day {a['wday']:5} | green {a['green']}/12 worst mo {a['wmonth']:+5} | $300 blown {sum(b['blown'] for b in B):2}/{len(B)} low<50 {sum(b['low'] < 50 for b in B):2}", flush=True)
# RESULTS 24 Dec (2026 only, 0.01): best = DAY LOSS -$100 PAUSE (+$11,463, drop 380, worst day -148, $300 blown 5/253)
#   and DAY -$100 + WEEK -$200 PAUSE (+$10,917, drop 413, $300 blown 1/253, $100 blown 72 vs 100). Profit pauses: no effect.
#   Loss-streak pauses: worse ($300 blown 16-31). Lot-scaled: limits are per 0.01 lot.
# $300 CLIENT VERSION (24 Dec, owner: "who has $1,000?"): MAIN + CHAIN only, max 3 open, both from any balance:
#   2026 +$7,243 at 0.01, drop $264, worst day -$136, worst week -$107, 12/12 green. Any-day starts: $300 1/250 blown,
#   $200 10, $100 58. Fresh $300/month: 0 blown, every month ends above $300 (Sep low $61). Max 5 open: +$8,629, $300 3 blown.
# LADDER C (24 Dec, owner: keep the $12k profit): below $500 = main + chain, max 3 open; from $500 = all (main, chain,
#   M5, 3-green), max 5 open (= +$11,509 at 0.01). Any-day $300 starts: 1/253 blown, 3 under $50 (old Ladder B: 7, 12).
#   Fresh $300/month: 0 blown, all end above $300 (Sep low $61). Switch at $300-$1,000 gives the same blown count.
