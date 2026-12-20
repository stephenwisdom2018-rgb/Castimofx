"""Best-of check for the 20 Dec zone ideas: net, closed drop, max trades open, red months."""
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'research')
import pandas as pd, numpy as np
from castimofx import load_csv
import zone_structure as z, zone_reentry as zr, zone_valid as zv
def stats(df,ev,label):
    ev=sorted(ev,key=lambda x:x[1]); c=0; cs=[]
    for a,b,p in ev: c+=p; cs.append(c)
    cs=np.array(cs); dd=(np.maximum.accumulate(cs)-cs).max()
    mo=pd.Series([p for a,b,p in ev],index=[df.index[b] for a,b,p in ev]).groupby(lambda x:x.strftime('%Y-%m')).sum()
    mx=0; opens=sorted([(a,1) for a,b,p in ev]+[(b,-1) for a,b,p in ev]); cur=0
    for _,s in opens: cur+=s; mx=max(mx,cur)
    print(f'  {label:34} trades {len(ev):4} net {c:+6.0f} closed drop {dd:5.0f} safe ~{1.5*dd+10*mx:5.0f} max open {mx:2} red months {(mo<0).sum()}/{len(mo)}')
for fp,start in (('data/XAUUSDb_M1_2025-12_2026-11.csv','2026-01-01'),('data/XAUUSDb_M1_2025-01_2025-08.csv','2025-01-01')):
    df=load_csv(fp); h,l=df.high.to_numpy(float),df.low.to_numpy(float); ph,pl=z.pivots(h,l,3); print(fp[22:29])
    # A: never-bought, one sweep, TP50 re B
    ev=[]
    for conf,d,lvl,kind,gi in z.zones(df):
        if kind!='G': continue
        end=min(len(df),conf+1+90*1440)
        if z.find_trade(conf+1,d,lvl,'OLD',h,l,ph,pl,end): continue
        tr=z.find_trade(conf+1,d,lvl,'G2',h,l,ph,pl,end)
        if not tr or df.index[tr[0]]<pd.Timestamp(start): continue
        p,k=zr.play(tr[0],d,tr[1],10,50,h,l); ev.append((tr[0],k,p))
        if p<0:
            r=zr.reentry(k,d,tr[1],'B',h,l,ph,pl)
            if r: p2,k2=zr.play(r[0],d,r[1],10,50,h,l); ev.append((r[0],k2,p2))
    stats(df,ev,'Never-bought, below G, TP50 + re B')
    # B: valid zone T2, TP40 re A
    ev=[]; seen=set()
    for t,d,e in sorted(zv.zone_entries(df,'T2')):
        if df.index[t]<pd.Timestamp(start) or (t,d) in seen: continue
        seen.add((t,d)); p,k=zr.play(t,d,e,10,40,h,l); ev.append((t,k,p))
        if p<0:
            r=zr.reentry(k,d,e,'A',h,l,ph,pl)
            if r: p2,k2=zr.play(r[0],d,r[1],10,40,h,l); ev.append((r[0],k2,p2))
    stats(df,ev,'Valid zone + structure, TP40 + re A')
