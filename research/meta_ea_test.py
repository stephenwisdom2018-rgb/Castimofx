"""Test of the EA written by Meta AI (pasted by the owner, 20 Dec 2026), AS WRITTEN.

Faithful Python port of its OnTick/OnSwing logic on real M1 bars.
Ticks per bar: Open, then Low/High (Low first on an up bar), then Close.
RSI 14 is the LIVE value of the forming bar (CopyBuffer shift 0), as in the EA.
Buy fills at ask = bid + spread (SPREAD column), SL/TP checked on bid (buy) / ask (sell).
Lot 0.01: $1 price move = $1.
Usage: python research/meta_ea_test.py 2026.08
"""
import sys
import pandas as pd

FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv'
LOT_SL, LOT_TP, BRK = 10.0, 40.0, 1.0
HI, LO, PER = 68.0, 32.0, 14


def load(month):
    df = pd.read_csv(FILE, sep='\t')
    df.columns = [c.strip('<>').lower() for c in df.columns]
    df['t'] = pd.to_datetime(df.date + ' ' + df.time, format='%Y.%m.%d %H:%M:%S')
    start = pd.Timestamp(month.replace('.', '-') + '-01')
    end = start + pd.offsets.MonthBegin(1)
    df = df[(df.t >= start - pd.Timedelta(days=10)) & (df.t < end)].reset_index(drop=True)
    return df, start


class EA:
    def __init__(s):
        s.swingMode = 0; s.swingExtreme = 0.0
        s.bV = [0.0] * 6; s.sV = [0.0] * 6; s.bStage = 0; s.sStage = 0
        s.bG1 = s.sG1 = s.bH = s.sL = 0.0; s.bRet = s.sRet = False
        s.activeDir = 0
        s.reArmed = False; s.reDir = 0; s.rePrice = 0.0; s.reExt = 0.0; s.reUsed = False
        s.memArmed = False; s.memDir = 0; s.memPrice = 0.0
        s.lastDir = 0; s.lastEntry = 0.0; s.lastExt = 0.0
        s.pos = None; s.trades = []; s.log = []

    # ---- OnSwing, line by line ----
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
                    if s.bStage == 6:
                        s.activeDir = 1; s.sStage = 0; s.sRet = False
                        s.log.append((t, 'BUY A-F done F=%.2f' % p))
                elif not isHigh:
                    s.bV[0] = p; s.bStage = 1
        elif s.bStage == 6 and not isHigh and p < s.bV[4]:
            s.bG1 = p; s.bStage = 7; s.bRet = False; s.log.append((t, 'BUY G1=%.2f' % p))
        elif s.bStage == 8 and isHigh:
            s.bH = p; s.bStage = 9; s.log.append((t, 'BUY H=%.2f' % p))
        elif s.bStage == 9 and not isHigh:
            s.bStage = 10; s.log.append((t, 'BUY I=%.2f' % p))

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
                    if s.sStage == 6:
                        s.activeDir = -1; s.bStage = 0; s.bRet = False
                        s.log.append((t, 'SELL A-F done F=%.2f' % p))
                elif isHigh:
                    s.sV[0] = p; s.sStage = 1
        elif s.sStage == 6 and isHigh and p > s.sV[4]:
            s.sG1 = p; s.sStage = 7; s.sRet = False; s.log.append((t, 'SELL G1=%.2f' % p))
        elif s.sStage == 8 and not isHigh:
            s.sL = p; s.sStage = 9; s.log.append((t, 'SELL L=%.2f' % p))
        elif s.sStage == 9 and isHigh:
            s.sStage = 10; s.log.append((t, 'SELL I=%.2f' % p))

    def open(s, d, bid, spr, t, why):
        if s.pos: return
        price = bid + spr if d > 0 else bid
        s.pos = dict(d=d, e=price, sl=price - d * LOT_SL, tp=price + d * LOT_TP, t=t, why=why)
        s.lastDir = d; s.lastEntry = price; s.lastExt = price; s.reUsed = False

    def check_close(s, bid, spr, t):
        p = s.pos
        if not p: return
        px = bid if p['d'] > 0 else bid + spr
        hit = None
        if p['d'] > 0:
            if px <= p['sl']: hit = p['sl']
            elif px >= p['tp']: hit = p['tp']
        else:
            if px >= p['sl']: hit = p['sl']
            elif px <= p['tp']: hit = p['tp']
        if hit is not None:
            s.trades.append(dict(open=p['t'], close=t, d=p['d'], why=p['why'], e=p['e'],
                                 x=hit, pnl=(hit - p['e']) * p['d']))
            s.pos = None

    # ---- OnTick, line by line ----
    def tick(s, bid, spr, rsi, t):
        s.check_close(bid, spr, t)
        if t.dayofweek > 4: return
        if rsi >= HI:
            if s.swingMode != 1: s.swingMode = 1; s.swingExtreme = bid
            s.swingExtreme = max(s.swingExtreme, bid)
        elif rsi <= LO:
            if s.swingMode != -1: s.swingMode = -1; s.swingExtreme = bid
            s.swingExtreme = min(s.swingExtreme, bid)
        else:
            if s.swingMode == 1: s.on_swing(True, s.swingExtreme, t)
            if s.swingMode == -1: s.on_swing(False, s.swingExtreme, t)
            s.swingMode = 0

        if s.pos:
            if s.lastDir > 0: s.lastExt = max(s.lastExt, bid)
            elif s.lastDir < 0: s.lastExt = min(s.lastExt, bid)
            return
        if s.lastDir != 0 and not s.reUsed and not s.memArmed:
            s.reArmed = True; s.reDir = s.lastDir; s.rePrice = s.lastEntry; s.reExt = s.lastExt; s.lastDir = 0
        if s.memArmed:
            if (s.memDir > 0 and bid >= s.memPrice) or (s.memDir < 0 and bid <= s.memPrice):
                s.memArmed = False; s.open(s.memDir, bid, spr, t, 'memory'); return
        if s.reArmed:
            same = (s.reDir > 0 and bid >= s.rePrice) or (s.reDir < 0 and bid <= s.rePrice)
            brk = (s.reDir > 0 and bid >= s.reExt + BRK) or (s.reDir < 0 and bid <= s.reExt - BRK)
            if same or brk:
                s.reArmed = False; s.reUsed = True; s.open(s.reDir, bid, spr, t, 're-entry'); s.reUsed = True; return

        if s.activeDir == 1:
            if s.bStage == 7:
                if bid >= s.bV[5]: s.bRet = True
                if bid < s.bG1:
                    s.bStage = 8 if s.bRet else 11
            if s.bStage == 11 and bid >= s.bV[5] + BRK:
                s.memDir = 1; s.memPrice = s.bV[5]; s.memArmed = True; s.bStage = 0; s.activeDir = 0
                s.open(-1, bid, spr, t, 'sell above F'); return
            if s.bStage == 10 and bid >= s.bH + BRK:
                s.bStage = 0; s.activeDir = 0; s.open(1, bid, spr, t, 'buy H break'); return
        if s.activeDir == -1:
            if s.sStage == 7:
                if bid <= s.sV[5]: s.sRet = True
                if bid > s.sG1:
                    s.sStage = 8 if s.sRet else 11
            if s.sStage == 11 and bid <= s.sV[5] - BRK:
                s.memDir = -1; s.memPrice = s.sV[5]; s.memArmed = True; s.sStage = 0; s.activeDir = 0
                s.open(1, bid, spr, t, 'buy below F'); return
            if s.sStage == 10 and bid <= s.sL - BRK:
                s.sStage = 0; s.activeDir = 0; s.open(-1, bid, spr, t, 'sell L break'); return


def run(month):
    df, start = load(month)
    ea = EA()
    ag = al = None; prev = None; seed = []
    eq_low = 0.0; closed = 0.0; peak = 0.0; maxdd = 0.0
    for r in df.itertuples():
        spr = r.spread * 0.01
        live = r.t >= start
        path = [r.open, r.low, r.high, r.close] if r.close >= r.open else [r.open, r.high, r.low, r.close]
        for px in path:
            if ag is None:
                rsi = 50.0
            else:
                ch = px - prev
                g = (ag * (PER - 1) + max(ch, 0)) / PER; l = (al * (PER - 1) + max(-ch, 0)) / PER
                rsi = 100.0 if l == 0 else 100 - 100 / (1 + g / l)
            if live:
                ea.tick(px, spr, rsi, r.t)
                closed = sum(x['pnl'] for x in ea.trades)
                op = 0.0
                if ea.pos:
                    p = ea.pos
                    op = (px - p['e']) if p['d'] > 0 else (p['e'] - (px + spr))
                eq = closed + op
                peak = max(peak, eq); maxdd = max(maxdd, peak - eq); eq_low = min(eq_low, eq)
        # close of bar -> update Wilder averages
        if prev is not None:
            ch = r.close - prev
            if ag is None:
                seed.append(ch)
                if len(seed) == PER:
                    ag = sum(max(c, 0) for c in seed) / PER; al = sum(max(-c, 0) for c in seed) / PER
            else:
                ag = (ag * (PER - 1) + max(ch, 0)) / PER; al = (al * (PER - 1) + max(-ch, 0)) / PER
        prev = r.close
    if ea.pos:  # close at month end
        p = ea.pos; last = df.close.iloc[-1]
        ea.trades.append(dict(open=p['t'], close=df.t.iloc[-1], d=p['d'], why=p['why'] + ' (open at end)',
                              e=p['e'], x=last, pnl=(last - p['e']) * p['d']))
    return ea, maxdd, eq_low


if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else '2026.08'
    ea, maxdd, low = run(m)
    t = pd.DataFrame(ea.trades)
    print('A-F done:', sum('A-F done' in x[1] for x in ea.log), ' G1:', sum('G1' in x[1] for x in ea.log))
    if len(t):
        t['side'] = t.d.map({1: 'BUY', -1: 'SELL'})
        print(t[['open', 'side', 'why', 'e', 'x', 'pnl']].to_string(index=False, float_format='%.2f'))
        w = (t.pnl > 0).sum()
        print('trades', len(t), 'wins', w, 'net %.2f' % t.pnl.sum(), 'maxDD %.2f' % maxdd, 'lowest %.2f' % low)
        print(t.groupby('why').pnl.agg(['count', 'sum']).to_string())
