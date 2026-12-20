"""Test of Meta AI's EA, version 2 (pasted by the owner, 20 Dec 2026), AS WRITTEN.

Faithful Python port. Swings from CLOSED M1 bars: RSI(14) of the closed bar >= 68 collects
the high, <= 32 collects the low; a high is confirmed when RSI reaches 32 (and mirror).
Ticks per bar: Open, then Low/High (Low first on an up bar), then Close. The new-bar block runs
on the Open tick. Buy fills at ask = bid + spread. Re-entry only after a stop (DEAL_REASON_SL).
Usage: python research/meta_ea_test2.py 2026.08
"""
import sys
import pandas as pd
from meta_ea_test import load

SL, TP, BRK, HI, LO, PER = 10.0, 40.0, 1.0, 68.0, 32.0, 14


class EA:
    def __init__(s):
        s.cH = s.cL = 0.0; s.hasH = s.hasL = False
        s.bV = [0.0] * 6; s.sV = [0.0] * 6; s.bStage = s.sStage = 0
        s.bG1 = s.sG1 = s.bG2 = s.sG2 = s.bH = s.sL = s.bSellLow = s.sBuyHigh = 0.0
        s.activeDir = 0
        s.posWasOpen = False; s.reArmed = False; s.reUsed = False
        s.reDir = 0; s.rePrice = 0.0; s.reExt = 0.0
        s.memArmed = False; s.memDir = 0; s.memPrice = 0.0
        s.lastDir = 0; s.lastEntry = 0.0; s.lastExt = 0.0
        s.pos = None; s.trades = []; s.log = []; s.lastReason = None

    def L(s, t, m): s.log.append((t, m))

    def on_swing(s, isHigh, p, t):
        if s.bStage < 6:
            needHigh = (s.bStage % 2 == 1)
            if isHigh == needHigh:
                ok = True
                if s.bStage == 2: ok = p > s.bV[0]
                if s.bStage == 3: ok = p > s.bV[1]
                if s.bStage == 4: ok = p > s.bV[2]
                if s.bStage == 5: ok = p > s.bV[3]
                if ok:
                    s.bV[s.bStage] = p; s.bStage += 1
                    if s.bStage == 6: s.activeDir = 1; s.sStage = 0; s.L(t, 'BUY A-F F=%.2f' % p)
                elif not isHigh:
                    s.bV[0] = p; s.bStage = 1
        elif s.bStage == 6 and not isHigh and p < s.bV[4]:
            s.bG1 = p; s.bStage = 7; s.L(t, 'BUY G1=%.2f' % p)
        elif s.bStage == 8 and not isHigh and p < s.bG1:
            s.bG2 = p; s.bStage = 9; s.L(t, 'BUY G2=%.2f' % p)
        elif s.bStage == 9 and isHigh:
            if p < s.bG2: s.bH = p; s.bStage = 10; s.L(t, 'BUY H=%.2f' % p)
        elif s.bStage == 10:
            if isHigh:
                if p < s.bH: s.L(t, 'BUY lower high: no trade'); s.bStage = 0; s.activeDir = 0
                else: s.bH = p
            else:
                s.bStage = 11; s.L(t, 'BUY I=%.2f' % p)
        elif s.bStage == 20 and not isHigh:
            s.bSellLow = p; s.bStage = 21
        elif s.bStage == 21 and isHigh and p > s.bV[5]:
            s.bStage = 22; s.L(t, 'M2 higher high, wait break %.2f' % s.bSellLow)

        if s.sStage < 6:
            needHigh = (s.sStage % 2 == 0)
            if isHigh == needHigh:
                ok = True
                if s.sStage == 2: ok = p < s.sV[0]
                if s.sStage == 3: ok = p < s.sV[1]
                if s.sStage == 4: ok = p < s.sV[2]
                if s.sStage == 5: ok = p < s.sV[3]
                if ok:
                    s.sV[s.sStage] = p; s.sStage += 1
                    if s.sStage == 6: s.activeDir = -1; s.bStage = 0; s.L(t, 'SELL A-F F=%.2f' % p)
                elif isHigh:
                    s.sV[0] = p; s.sStage = 1
        elif s.sStage == 6 and isHigh and p > s.sV[4]:
            s.sG1 = p; s.sStage = 7; s.L(t, 'SELL G1=%.2f' % p)
        elif s.sStage == 8 and isHigh and p > s.sG1:
            s.sG2 = p; s.sStage = 9; s.L(t, 'SELL G2=%.2f' % p)
        elif s.sStage == 9 and not isHigh:
            if p > s.sG2: s.sL = p; s.sStage = 10; s.L(t, 'SELL L=%.2f' % p)
        elif s.sStage == 10:
            if not isHigh:
                if p > s.sL: s.L(t, 'SELL higher low: no trade'); s.sStage = 0; s.activeDir = 0
                else: s.sL = p
            else:
                s.sStage = 11; s.L(t, 'SELL I=%.2f' % p)
        elif s.sStage == 20 and isHigh:
            s.sBuyHigh = p; s.sStage = 21
        elif s.sStage == 21 and not isHigh and p < s.sV[5]:
            s.sStage = 22; s.L(t, 'M2 lower low, wait break %.2f' % s.sBuyHigh)

    def open(s, d, bid, spr, t, why):
        if s.pos: return
        e = bid + spr if d > 0 else bid
        s.pos = dict(d=d, e=e, sl=e - d * SL, tp=e + d * TP, t=t, why=why)
        s.lastDir = d; s.lastEntry = e; s.lastExt = e; s.reUsed = False

    def broker(s, bid, spr, t):
        p = s.pos
        if not p: return
        px = bid if p['d'] > 0 else bid + spr
        hit = None
        if (px - p['sl']) * p['d'] <= 0: hit, why = p['sl'], 'SL'
        elif (px - p['tp']) * p['d'] >= 0: hit, why = p['tp'], 'TP'
        if hit is not None:
            s.trades.append(dict(open=p['t'], close=t, d=p['d'], why=p['why'], e=p['e'], x=hit,
                                 pnl=(hit - p['e']) * p['d'], end=why))
            s.lastReason = why; s.pos = None

    def new_bar(s, rsi, hi, lo, t):
        if rsi >= HI:
            s.cH = max(s.cH, hi) if s.hasH else hi; s.hasH = True
            if s.hasL: s.on_swing(False, s.cL, t); s.hasL = False
        if rsi <= LO:
            s.cL = min(s.cL, lo) if s.hasL else lo; s.hasL = True
            if s.hasH: s.on_swing(True, s.cH, t); s.hasH = False

    def tick(s, bid, spr, t):
        if s.pos:
            s.posWasOpen = True
            if s.lastDir > 0: s.lastExt = max(s.lastExt, bid)
            elif s.lastDir < 0: s.lastExt = min(s.lastExt, bid)
            return
        if s.posWasOpen:
            s.posWasOpen = False
            if s.lastReason == 'SL' and not s.reUsed and s.lastDir != 0:
                s.reArmed = True; s.reDir = s.lastDir; s.rePrice = s.lastEntry; s.reExt = s.lastExt
            s.lastDir = 0
        if s.memArmed and ((s.memDir > 0 and bid <= s.memPrice) or (s.memDir < 0 and bid >= s.memPrice)):
            s.memArmed = False; s.open(s.memDir, bid, spr, t, 'memory'); return
        if s.reArmed:
            same = (s.reDir > 0 and bid >= s.rePrice) or (s.reDir < 0 and bid <= s.rePrice)
            brk = (s.reDir > 0 and bid >= s.reExt + BRK) or (s.reDir < 0 and bid <= s.reExt - BRK)
            if same or brk:
                s.reArmed = False; s.open(s.reDir, bid, spr, t, 're-entry'); s.reUsed = True; return
        if s.activeDir == 1:
            if s.bStage == 7:
                if bid < s.bG1: s.bStage = 8; s.L(t, 'M1: G1 broke, wait G2')
                elif bid >= s.bV[5]: s.bStage = 20; s.L(t, 'M2: back to F')
            if s.bStage == 22 and bid <= s.bSellLow - BRK:
                s.memDir = 1; s.memPrice = s.bG1 - BRK; s.memArmed = True; s.bStage = 0; s.activeDir = 0
                s.open(-1, bid, spr, t, 'M2 sell above F'); return
            if s.bStage == 11 and bid >= s.bH + BRK:
                if bid < s.bG2: s.bStage = 0; s.activeDir = 0; s.open(1, bid, spr, t, 'buy below G2')
                else: s.L(t, 'buy not below G2: no trade'); s.bStage = 0; s.activeDir = 0
                return
        if s.activeDir == -1:
            if s.sStage == 7:
                if bid > s.sG1: s.sStage = 8; s.L(t, 'M1 sell: G1 broke, wait G2')
                elif bid <= s.sV[5]: s.sStage = 20; s.L(t, 'M2 sell: back to F')
            if s.sStage == 22 and bid >= s.sBuyHigh + BRK:
                s.memDir = -1; s.memPrice = s.sG1 + BRK; s.memArmed = True; s.sStage = 0; s.activeDir = 0
                s.open(1, bid, spr, t, 'M2 buy below F'); return
            if s.sStage == 11 and bid <= s.sL - BRK:
                if bid > s.sG2: s.sStage = 0; s.activeDir = 0; s.open(-1, bid, spr, t, 'sell above G2')
                else: s.L(t, 'sell not above G2: no trade'); s.sStage = 0; s.activeDir = 0
                return


def run(month):
    df, start = load(month)
    c = df.close
    d = c.diff()
    g = d.clip(lower=0); l = (-d).clip(lower=0)
    ag = g.copy() * float('nan'); al = ag.copy()
    ag.iloc[PER] = g.iloc[1:PER + 1].mean(); al.iloc[PER] = l.iloc[1:PER + 1].mean()
    A, B = ag.to_numpy(copy=True), al.to_numpy(copy=True); G, Lo = g.to_numpy(), l.to_numpy()
    for i in range(PER + 1, len(df)):
        A[i] = (A[i - 1] * (PER - 1) + G[i]) / PER; B[i] = (B[i - 1] * (PER - 1) + Lo[i]) / PER
    rsi = 100 - 100 / (1 + A / B)
    ea = EA(); peak = 0.0; maxdd = 0.0; low = 0.0
    for i, r in enumerate(df.itertuples()):
        if r.t < start or i == 0: continue
        spr = r.spread * 0.01
        wk = r.t.dayofweek <= 4
        path = [r.open, r.low, r.high, r.close] if r.close >= r.open else [r.open, r.high, r.low, r.close]
        for k, px in enumerate(path):
            ea.broker(px, spr, r.t)
            if not wk: continue
            if k == 0 and rsi[i - 1] == rsi[i - 1]:
                ea.new_bar(rsi[i - 1], df.high.iat[i - 1], df.low.iat[i - 1], r.t)
            ea.tick(px, spr, r.t)
            closed = sum(x['pnl'] for x in ea.trades)
            op = 0.0
            if ea.pos:
                p = ea.pos; op = (px - p['e']) if p['d'] > 0 else (p['e'] - px - spr)
            eq = closed + op; peak = max(peak, eq); maxdd = max(maxdd, peak - eq); low = min(low, eq)
    if ea.pos:
        p = ea.pos; last = df.close.iloc[-1]
        ea.trades.append(dict(open=p['t'], close=df.t.iloc[-1], d=p['d'], why=p['why'], e=p['e'],
                              x=last, pnl=(last - p['e']) * p['d'], end='open at end'))
    return ea, maxdd, low


if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else '2026.08'
    ea, maxdd, low = run(m)
    for t, msg in ea.log: print(t, msg)
    t = pd.DataFrame(ea.trades)
    if len(t):
        t['side'] = t.d.map({1: 'BUY', -1: 'SELL'})
        print(t[['open', 'side', 'why', 'e', 'x', 'pnl', 'end']].to_string(index=False, float_format='%.2f'))
        print('trades', len(t), 'wins', (t.pnl > 0).sum(), 'net %.2f' % t.pnl.sum(),
              'maxDD %.2f' % maxdd, 'lowest %.2f' % low)
    print('final bStage', ea.bStage, 'sStage', ea.sStage, 'activeDir', ea.activeDir)
