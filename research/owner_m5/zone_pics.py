"""Owner 23 Dec: are the zones valid? Pictures only, NO numbers: each 5-minute structure (1 high, 2 low, 3 break up,
4 higher high, 5 break of the low) and the next ~5 hours, so the owner can see how price behaves when it comes back to
the two lines (the zones). M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/zone_pics.py N1 N2 ..."""
import sys, re; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st
from owner_ae15 import load
b = st.m5(load()); S = st.find(b, '2026-12')
for n in map(int, sys.argv[1:]):
    s = dict(S[n - 1]); real = s['done']; s['done'] = min(len(b) - 1, real + 50)      # show 5 h after the break
    p = f'research/owner_m5/zone_{n}.html'; st.draw(b, s, p); t = open(p).read()
    t = re.sub(r' -?\d{4}\.\d\d<', '<', t)                                        # drop prices from labels
    # the '5 break' marker must stay on the real break candle
    open(p, 'w').write(t)
    s['done'] = real; st.draw(b, s, '/tmp/claude-0/s/377397500405/scratchpad/x.html')
    x = open('/tmp/claude-0/s/377397500405/scratchpad/x.html').read()
    m5 = re.search(r'<circle[^>]*r="7"[^>]*/><text[^>]*>5 break</text>', x)
    t = re.sub(r'<circle[^>]*r="7"[^>]*/><text[^>]*>5 break</text>', '', t)
    open(p, 'w').write(t)
