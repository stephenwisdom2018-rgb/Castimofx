"""Owner 23 Dec: 3 same-colour candles in a row in the break direction where the FIRST candle is AT the line (its range
touches the line +-$1), within 2 h of the break (step 5). With / without an engulfing at the line: the engulfing IS
the first of the 3, or an engulfing touched the line before it (from the break). Observation: from the close of the
3rd candle, does price move $10 that way before $10 against? Oct-Dec 2026, M5 PIV 5.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/three_at_line.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
from engulf_3candles import go, UP, DN, b, o, h, l, c, ix
rows = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        g = -s['d']; L = s['low'][1]; k = s['done']; col = (lambda j: c[j] > o[j]) if g == 1 else (lambda j: c[j] < o[j])
        eng = UP if g == 1 else DN; at = lambda j: l[j] <= L + 1 and h[j] >= L - 1
        for f in range(k, min(len(c) - 2, k + 24)):
            if at(f) and col(f) and col(f + 1) and col(f + 2):
                t3 = f + 2
                first_eng = eng(f); before = any(at(j) and eng(j) for j in range(k, f))
                kind = 'first candle is the engulfing' if first_eng else ('engulfing at line before' if before else 'no engulfing')
                rows.append(dict(kind=kind, when=ix[t3], ok=go(t3, g))); break
t = pd.DataFrame(rows); t = t[t.ok.notna()]
for kind, g in t.groupby('kind'):
    print(f"{kind:30s} {g.ok.mean()*100:.0f}% ({int(g.ok.sum())}/{len(g)})")
e = t[t.kind != 'no engulfing']; print(f"{'any engulfing':30s} {e.ok.mean()*100:.0f}% ({int(e.ok.sum())}/{len(e)})")
print(f"{'all 3-at-line':30s} {t.ok.mean()*100:.0f}% ({int(t.ok.sum())}/{len(t)})")
# engulfing at the line, then the VERY NEXT 3 candles the same colour (owner follow-up)
r2 = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        g = -s['d']; L = s['low'][1]; k = s['done']; col = (lambda j: c[j] > o[j]) if g == 1 else (lambda j: c[j] < o[j])
        eng = UP if g == 1 else DN
        e = next((j for j in range(k, min(len(c) - 4, k + 7)) if l[j] <= L + 1 and h[j] >= L - 1 and eng(j)), None)
        if e is not None and all(col(j) for j in (e + 1, e + 2, e + 3)):
            r2.append(go(e + 3, g))
r2 = [x for x in r2 if x is not None]
print(f"{'engulfing then next 3 at once':30s} {sum(r2)/len(r2)*100:.0f}% ({sum(r2)}/{len(r2)})")
