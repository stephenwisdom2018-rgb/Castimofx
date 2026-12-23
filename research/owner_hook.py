"""Owner picture 23 Dec 2026, final words: everything is RSI HOOKS (1-minute, RSI 14). A low = a leg where RSI hooked
at 30 or below, a high = a leg where RSI hooked at 70 or above (research/picture_fresh.swings, 70/30). No length/time.
BUY (sell = mirror):
 1. Fall: high C, low 3, LOWER high D, LOWER low 4  ->  zone = everything below low 3. The zone STAYS until it is used.
 2. Inside the zone (any time later, price may leave and come back): a low (30 hook), a high (70 hook) below level 3,
    then a new down leg whose RSI hooks at 30 again but stays ABOVE that low (higher low).
 3. A 1-minute candle CLOSES above that high (cuts it) -> BUY. If price goes below the low first: no trade.
One trade per formation; it uses up only the newest zone it sits in (older zones stay). VALIDITY ONLY (owner: no money yet).
python research/owner_hook.py 2026-11 [draw N]"""
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'research')
import numpy as np, pandas as pd
import picture_fresh as pf
from owner_ae15 import load
pf.HI, pf.LO = 70.0, 30.0

def find(df, month):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = pf.swings(h, l, pf.rsi(c)); ix = df.index; out = []; zones = []
    for k in range(4, len(sw)):
        # a new fall/rise finished at sw[k-1] (known at sw[k-1][3]) -> new zone
        q = sw[k - 4:k]
        for d, pat in ((1, 'HLHL'), (-1, 'LHLH')):
            if ''.join(x[0] for x in q) == pat:
                C, n3, D, n4 = (d * x[1] for x in q)
                if D < C and n4 < n3:
                    zones.append(dict(d=d, lvl=n3, t=q[3][3], pts=[(x[2], x[1]) for x in q]))
        Hs = sw[k - 1]; La = sw[k - 2]                           # candidate formation: low a, high H, then leg 5
        for d in (1, -1):
            if Hs[0] != ('H' if d == 1 else 'L'): continue
            a, H = d * La[1], d * Hs[1]
            zs = [z for z in zones if z['d'] == d and z['t'] <= La[3] and H < z['lvl'] and a < z['lvl']]
            if not zs: continue
            t0 = Hs[3]                                             # leg 5 has hooked at 30 here
            t1 = sw[k + 1][3] if k + 1 < len(sw) else len(h)   # until the next high is known (RSI back at 30)
            lo5 = d * (l[Hs[2]:t0 + 1].min() if d == 1 else h[Hs[2]:t0 + 1].max())
            if lo5 <= a: continue
            for t in range(t0 + 1, min(t1 + 1, len(h))):
                lo = d * l[t] if d == 1 else -h[t]
                if lo <= a: break
                lo5 = min(lo5, lo)
                if d * c[t] > H:
                    if ix[t].strftime('%Y-%m') == month:
                        z = max(zs, key=lambda z: z['t'])
                        out.append(dict(d=d, z=z, a=(La[2], La[1]), H=(Hs[2], Hs[1]), five=(None, d * lo5), buy=(t, c[t]), nz=len(zs)))
                    zones.remove(max(zs, key=lambda z: z['t']))   # one formation uses one zone (the newest); older zones stay
                    break
    return out

def draw(df, s, path):
    ix = df.index; z = s['z']; i0 = max(0, min(z['pts'][0][0], s['a'][0]) - 30); i1 = min(len(df) - 1, s['buy'][0] + 40)
    if i1 - i0 > 2500: i0 = s['a'][0] - 300                     # very old zone: show the end only
    h, l = df.high.to_numpy()[i0:i1], df.low.to_numpy()[i0:i1]; n = i1 - i0
    W, H_, pad = 1100, 520, 50; ymax, ymin = h.max() + 2, l.min() - 2
    X = lambda i: pad + (i - i0) * (W - 2 * pad) / n; Y = lambda p: pad + (ymax - p) * (H_ - 2 * pad) / (ymax - ymin)
    bars = ''.join(f'<line x1="{X(i0+j):.1f}" y1="{Y(h[j]):.1f}" x2="{X(i0+j):.1f}" y2="{Y(l[j]):.1f}" stroke="#335"/>' for j in range(n))
    up = s['d'] == 1; lab = ''
    def T(i, p, txt, col, top):
        if i < i0: return ''
        return f'<text x="{X(i)-6:.1f}" y="{Y(p)+(-8 if top else 18):.1f}" font-size="14" font-weight="bold" fill="{col}">{txt}</text>'
    for nm, (i, p) in zip(['C', '3', 'D', '4'] if up else ['C', '3', 'D', '4'], z['pts']):
        top = nm.isalpha() == up; lab += T(i, p, nm, '#c22' if nm.isalpha() else '#22c', top)
    lab += T(s['a'][0], s['a'][1], 'low' if up else 'high', '#22c', not up)
    lab += T(s['H'][0], s['H'][1], 'high' if up else 'low', '#c22', up)
    bi, bp = s['buy']; side = 'BUY' if up else 'SELL'; lv = s['d'] * z['lvl']
    svg = f'''<svg width="{W}" height="{H_+40}" xmlns="http://www.w3.org/2000/svg" font-family="Arial"><rect width="100%" height="100%" fill="#fff"/>
<text x="20" y="26" font-size="17" font-weight="bold">{side} {ix[bi]:%a %d %b %Y %H:%M} (server), 1-minute</text>
<line x1="{X(max(i0, z['pts'][1][0])):.1f}" y1="{Y(lv):.1f}" x2="{W-pad}" y2="{Y(lv):.1f}" stroke="#888" stroke-dasharray="6,4"/>
<text x="{W-pad-110}" y="{Y(lv)-5:.1f}" font-size="12" fill="#555">level 3 {lv:.2f}</text>
<line x1="{X(s['H'][0]):.1f}" y1="{Y(s['H'][1]):.1f}" x2="{X(bi)+30:.1f}" y2="{Y(s['H'][1]):.1f}" stroke="#0a7" stroke-width="2" stroke-dasharray="5,3"/>
{bars}{lab}<circle cx="{X(bi):.1f}" cy="{Y(bp):.1f}" r="6" fill="#0a7"/>
<text x="{X(bi)+12:.1f}" y="{Y(bp)+(-12 if up else 24):.1f}" font-size="14" font-weight="bold" fill="#0a7">{side}</text>
<text x="20" y="{H_+30}" font-size="12" fill="#555">{ix[i0]:%d %b %H:%M} to {ix[i1]:%d %b %H:%M}</text></svg>'''
    open(path, 'w').write('<html><body style="margin:0">' + svg + '</body></html>')

if __name__ == '__main__':
    month = sys.argv[1] if len(sys.argv) > 1 else '2026-11'
    df = load(); S = find(df, month); ix = df.index
    print(f'{month}: {len(S)} setups ({sum(s["d"] == 1 for s in S)} buys, {sum(s["d"] == -1 for s in S)} sells)')
    for k, s in enumerate(S):
        print(k + 1, 'BUY ' if s['d'] == 1 else 'SELL', ix[s['buy'][0]].strftime('%a %d %b %H:%M'), '| level 3', f"{s['d']*s['z']['lvl']:.2f}",
              '| low', f"{s['a'][1]:.2f}", '| high', f"{s['H'][1]:.2f}", '| zone age', f"{(s['buy'][0]-s['z']['t'])/1440:.1f} d")
    if 'draw' in sys.argv:
        N = int(sys.argv[sys.argv.index('draw') + 1])
        for k, s in enumerate(S[:N]): draw(df, s, f'research/owner_examples_23dec/hook_{month}_{k+1}.html')
