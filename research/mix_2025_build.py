# Run: CASTIMO_FILES=data/XAUUSDb_M1_2025-01_2025-08.csv CASTIMO_FILL=market CASTIMO_SKIP_HOURS=8-13 python research/mix_2025_build.py
import sys;sys.argv=['x','2025'];sys.path.insert(0,'/home/user/Castimofx')
import os;os.chdir('/home/user/Castimofx')
import pandas as pd,pickle
import research.all_engines as A
import research.owner_af_buyE as B, research.owner_af_run as R, research.owner_af_ideas as I
base,L,G3,CH=A.engines()
X=[(pd.Timestamp(q[0]),pd.Timestamp(q[1]),float(q[2]),'main') for q in base+L+G3+CH]
m=I.load('data/XAUUSDb_M1_2025-01_2025-08.csv')
st=B.entries_piv(m,'2025-02-01','2025-08-01',tf=5,piv=3)
r=R.sim(m,st,sl=30,tp=999,trail=40,arm=40)
print('M5',R.stats(r))
Y=[(pd.Timestamp(a),pd.Timestamp(b),float(p),'m5') for a,b,p in zip(r.t,r.out,r.pnl)]
pickle.dump((X,Y),open('research/mix_2025.pkl','wb'))
print(len(X),round(sum(q[2] for q in X)),len(Y),round(sum(q[2] for q in Y)))
