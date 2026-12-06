import pickle,pandas as pd
X,Y=pickle.load(open('research/mix_2025.pkl','rb'))
T=X+Y
def lot(b):
    k=int(b//500); return 1 if k<1 else 2 if k<3 else min(k,100)
# 0.01 stats
s=sorted(T,key=lambda q:q[1]); bal=0;pk=0;dd=0
for q in s: bal+=q[2];pk=max(pk,bal);dd=max(dd,pk-bal)
d=pd.Series([q[2] for q in s],index=[q[1].normalize() for q in s]).groupby(level=0).sum()
print('0.01 total',round(bal),'closed drop',round(dd),'worst day',round(d.min()))
for nm,TT in (('main',X),('m5',Y),('mix',T)):
    mo=pd.Series([q[2] for q in TT],index=[q[1].month for q in TT]).groupby(level=0).sum()
    print(nm,[round(v) for v in mo.values])
print('Mo|End|Low|Drop%|Trades')
for m in range(2,8):
    tr=[q for q in T if q[0].month==m]
    ev=[(q[0],1,i) for i,q in enumerate(tr)]+[(q[1],0,i) for i,q in enumerate(tr)]
    ev.sort(key=lambda e:(e[0],e[1]))
    b=300.;k={};pk=300;low=300;dd=0;blown=False
    for t,typ,i in ev:
        if typ==1:
            if b>=5: k[i]=lot(b)
        elif i in k:
            b+=k[i]*tr[i][2]; pk=max(pk,b); low=min(low,b); dd=max(dd,(pk-b)/pk)
            if b<=0: blown=True;break
    print(m,round(b),round(low),round(dd*100),len(tr),'BLOWN' if blown else '')
