"""Owner (29 Nov): keep small legs (target $10, stop $3) alongside the normal legs (stop up to $10)? All engines at 0.01:
ALL (normal legs) / ALL with small legs instead / ALL with both. Closed trades. Arg: 2026 or 2025."""
import sys
sys.path.insert(0, '.')
sys.argv = sys.argv[:2]
import research.all_engines as A, research.small_mode as SM, research.m5_rsi_reentry as MR5, research.day_stop as DS
base, L, G3, CH = A.engines(); S = SM.small()
for name, X in (('normal legs', base + L + G3 + CH), ('small legs instead', base + S + G3 + CH), ('both legs', base + L + S + G3 + CH),
                ('legs alone', L), ('small alone', S), ('both alone', L + S)):
    print(DS.Y, name, {k: v for k, v in MR5.stats(X).items()}, flush=True)
