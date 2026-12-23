"""Owner's zone plan (23 Dec 2026), December, 0.01 each, NO stop loss, used to judge validity (owner: no figures shown).
Zone = the line broken at step 5 of a structure; it lasts until the next structure's break (another zone).
Sign = engulfing then 3 candles of that colour in a row (right after or later, within 2 h). The FIRST sign of a zone needs
the engulfing to touch the line (+-$1); later signs can be anywhere. Either direction may come first. The opposite (flip) sign also needs its engulfing at the line (owner: 'at the very zone').
On a sign: trade 1 at market (TP $10) + limit $20 away (TP $20) + limit $40 away (TP $20); limits only within $50.
No new set while trades/limits of that side are live (no replacing). Opposite sign: close all at market, take the other side.
Price $50 in our favour from the first entry of the side: play over (cancel limits). After all TPs: look for a new sign.
At zone end: limits cancelled, open trades kept running to their TP (no stop) and are reported as 'stuck'.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/plan_sim.py [--lead10]
--sl60 = close all at $60 against the set's first entry. Leftover trades after the zone run on (5 days) to TP or stop.
SLD=45..100 MONTH=2026-10..12 (23 Dec): no fixed stop is good in all 3 months: Oct and Nov lose with every stop, Dec wins at 60-80; no stop leaves trades open for days.
--flipany (23 Dec, SLD 50): flips 2-4x more often, many small losing closes, far fewer clean plays, fewer stops; Oct-Dec still loses (less than without it).
Dec 1-23: --lead10 gives one more clean play; plays with stuck trades unchanged (they hold trades in a loss, so the rule never applies)."""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
b = st.m5(load()); ix = b.index; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close'))
UP = lambda k: c[k-1] < o[k-1] and c[k] > o[k] and o[k] <= c[k-1] and c[k] >= o[k-1]
DN = lambda k: c[k-1] > o[k-1] and c[k] < o[k] and o[k] >= c[k-1] and c[k] <= o[k-1]
import os
SLD = float(os.environ.get('SLD', 60)); MONTH = os.environ.get('MONTH', '2026-12')
S = st.find(b, MONTH); S.sort(key=lambda s: s['done'])
LEAD10 = '--lead10' in sys.argv          # owner 23 Dec: a filled limit with NO other trade open (it leads) takes $10, not $20
import os
FLIPANY = '--flipany' in sys.argv        # owner 23 Dec: ANY opposite sign (not only at the line) closes the trades and flips
SL60 = '--sl60' in sys.argv              # owner 23 Dec: close ALL when price is $60 against the set's first entry
log = []                                                   # one row per zone play


def sign_at(t, x, start, L, need_line):
    """3 candles of colour x ending at t, preceded (after `start`) by an engulfing of colour x"""
    col = (lambda j: c[j] > o[j]) if x == 1 else (lambda j: c[j] < o[j]); eng = UP if x == 1 else DN
    if not all(col(j) for j in (t - 2, t - 1, t)): return False
    for e in range(max(start, t - 26), t - 2):
        if eng(e) and (not need_line or (l[e] <= L + 1 and h[e] >= L - 1)): return True
    return False


for n, s in enumerate(S):
    L = s['low'][1]; z0 = s['done']; z1 = S[n + 1]['done'] if n + 1 < len(S) else len(c) - 1
    side = None; P0 = None; E1 = None; pnl = 0.0; trades = []; limits = []; ev = dict(sl=0, zone=ix[z0], sets=0, flips=0, tp=0, closed_loss=0, run50=False, stuck=0, first=None)
    last = z0
    for t in range(z0 + 3, z1 + 1):
        for lm in limits[:]:                                # fill limits
            if (side == 1 and l[t] <= lm[0]) or (side == -1 and h[t] >= lm[0]): trades.append([lm[0], lm[1] if (trades or not LEAD10) else lm[0] + 10 * side]); limits.remove(lm)
        for tr in trades[:]:                                # take profits
            if (side == 1 and h[t] >= tr[1]) or (side == -1 and l[t] <= tr[1]): trades.remove(tr); ev['tp'] += 1; pnl += abs(tr[1] - tr[0]) - 0.2
        if SL60 and trades and ((side == 1 and l[t] <= E1 - SLD) or (side == -1 and h[t] >= E1 + SLD)):
            for tr in trades: pnl += (E1 - SLD * side - tr[0]) * side - 0.2
            trades, limits = [], []; ev['sl'] += 1; side = None; P0 = None; continue
        if side and ((side == 1 and h[t] >= P0 + 50) or (side == -1 and l[t] <= P0 - 50)): ev['run50'] = True; limits = []; break
        for x in (1, -1):
            if not sign_at(t, x, last, L, ev['sets'] == 0 or (side == -x and not FLIPANY)): continue
            if side == x and (trades or limits): continue
            if side == -x:
                for tr in trades: ev['closed_loss'] += ((c[t] - tr[0]) * side) < 0; pnl += (c[t] - tr[0]) * side - 0.2
                trades, limits = [], []; ev['flips'] += 1; P0 = None
            side = x; P0 = c[t] if P0 is None else P0; ev['sets'] += 1; ev['first'] = ev['first'] or ('with break' if x == -s['d'] else 'come-back')
            E1 = c[t]; trades.append([c[t], c[t] + 10 * x]); limits = [[c[t] - 20 * x, c[t]], [c[t] - 40 * x, c[t] - 20 * x]]; last = t; break
    left = len(trades); k = z1
    while trades and k < min(len(c) - 1, z1 + 1440):
        k += 1
        for tr in trades[:]:
            if SL60 and ((side == 1 and l[k] <= E1 - SLD) or (side == -1 and h[k] >= E1 + SLD)):
                pnl += (E1 - SLD * side - tr[0]) * side - 0.2; trades.remove(tr); ev['sl'] += 1 if not trades else 0
            elif (side == 1 and h[k] >= tr[1]) or (side == -1 and l[k] <= tr[1]): pnl += abs(tr[1] - tr[0]) - 0.2; trades.remove(tr)
    ev['stuck'] = left; ev['open5d'] = len(trades); ev['pnl'] = pnl; log.append(ev)
T = pd.DataFrame(log); P = T[T.sets > 0]
print('zones', len(T), 'with a trade', len(P), '| first sign with break / come-back', P['first'].value_counts().to_dict())
print('plays that ended clean (no stuck, no loss close)', ((P.stuck == 0) & (P.closed_loss == 0)).sum(), '| with a flip', (P.flips > 0).sum(),
      '| trades closed at a loss on a flip', P.closed_loss.sum(), '| plays leaving stuck trades', (P.stuck > 0).sum(), '| run $50', P.run50.sum())
print('stops hit', P.sl.sum(), 'plays with a stop', (P.sl > 0).sum(), 'still open after 5 days', P.open5d.sum(), 'net (internal)', round(P.pnl.sum()))
print('take profits', P.tp.sum(), 'sets', P.sets.sum(), 'trading days', P.zone.dt.date.nunique())
