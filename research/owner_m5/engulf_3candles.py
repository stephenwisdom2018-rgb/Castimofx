"""Owner 23 Dec: continuation sign at the zones. After the break (step 5) an engulfing IN the break direction touching
the line (within 30 min of the break), then ANYWHERE after it (within 2 h) 3 candles of that colour in a row
(3 green for up, 3 red for down) closing on the break side of the line. Entry idea = close of the 3rd candle.
Observation only: does price move $10 in that direction before $10 against (within 1 day)?
Compared with: the same 3 candles WITHOUT an engulfing first, and the engulfing alone (from its close).
M5, PIV 5 structures, Oct-Dec 2026. M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/engulf_3candles.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
b = st.m5(load()); ix = b.index; o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close'))
UP = lambda k: c[k-1] < o[k-1] and c[k] > o[k] and o[k] <= c[k-1] and c[k] >= o[k-1]
DN = lambda k: c[k-1] > o[k-1] and c[k] < o[k] and o[k] >= c[k-1] and c[k] <= o[k-1]
MOVE = 10.0


def go(t, g):
    """from the close of candle t, direction g (+1 up / -1 down): $10 with before $10 against?"""
    e = c[t]
    for k in range(t + 1, min(len(c), t + 288)):
        if (g == 1 and l[k] <= e - MOVE) or (g == -1 and h[k] >= e + MOVE): return False
        if (g == 1 and h[k] >= e + MOVE) or (g == -1 and l[k] <= e - MOVE): return True
    return None


def three(start, g, L, end):
    """first index where 3 candles of colour g in a row end, closing on the break side of L"""
    for t in range(start + 2, end):
        if all((c[k] > o[k]) if g == 1 else (c[k] < o[k]) for k in (t - 2, t - 1, t)) and (c[t] > L if g == 1 else c[t] < L):
            return t
    return None


if __name__ == '__main__':
  rows = []
  for m in ('2026-10', '2026-11', '2026-12'):
      for s in st.find(b, m):
          g = -s['d']                                   # direction of the break at step 5 (drawing breaks DOWN)
          L = s['low'][1]; k = s['done']
          eng = next((t for t in range(k, min(len(c), k + 7)) if l[t] <= L + 1 and h[t] >= L - 1 and (UP(t) if g == 1 else DN(t))), None)
          if eng is not None:
              rows.append(dict(kind='engulfing alone', when=ix[eng], ok=go(eng, g)))
              t3 = three(eng + 1, g, L, min(len(c), eng + 25))
              if t3 is not None: rows.append(dict(kind='engulfing + 3 candles', when=ix[t3], ok=go(t3, g)))
          else:
              t3 = three(k + 1, g, L, min(len(c), k + 31))
              if t3 is not None: rows.append(dict(kind='3 candles, no engulfing', when=ix[t3], ok=go(t3, g)))
  t = pd.DataFrame(rows); t = t[t.ok.notna()]
  for kind, g in t.groupby('kind', sort=False):
      print(f"{kind:26s} moved $10 first: {g.ok.mean()*100:.0f}% ({int(g.ok.sum())}/{len(g)})")
  print(t[t.kind == 'engulfing + 3 candles'].assign(when=lambda x: x.when.dt.strftime('%d %b %H:%M')).to_string(index=False))
