import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import pandas as pd
import research.owner_smc as SMC, research.owner_af_run as R, research.owner_af_ideas as I
for f, a, b in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
    m = I.load(f)
    for kind in ('ob', 'fvg', 'sweep', 'sd'):
        for tf in (1, 5, 15):
            s = SMC.signals(m, a, b, kind=kind, tf=tf)
            if not len(s): print(a[:4], kind, tf, 'none'); continue
            for ex in (dict(sl=30, trail=15, arm=15), dict(sl=30, tp=20)):
                t = R.sim(m, s, **ex)
                print(a[:4], f'{kind:5s} M{tf:<2d} {list(ex)[1]:5s}', R.stats(t), 'risk', round((s.e - s.stop).abs().median(), 1))
