# Instructions for Claude

## Pull requests
- The repository owner wants pull requests **merged automatically**: after opening a PR for finished work,
  merge it into `main` without asking again (unless checks fail or there is a merge conflict, in which case
  report it instead).

## Replies
- ALL tests (Python and MT5) are done at a fixed 0.01 lot before any lot sizing (EA: InpFixedLot=0.01).
- Always include the minimum account balance at 0.01 (biggest $ drop with open trades; safe = 1.5x) when reporting a version. Owner goal: safe at $100.
- Keep replies to the user short and simple.
- OWNER RULE (28 Nov 2026): an idea is kept only if it adds at least $600 a year at 0.01 (full year 2026); otherwise drop it.
- Owner understands best this format: a long narrow table (e.g. every week: Week | Chosen | +Both), then a small Totals table (incl. min balance + safe), then 2-3 short "What it shows" bullets.
- Every new test must be run on BOTH versions: "Chosen" and "+Both" (chosen + F-E zone + double bottom $2, normal stops; `research/combo_hold.py`), and shown side by side in a narrow table (owner reads on a phone).

## Project notes
- MT5 Expert Advisors live in `mt5/`, the TradingView indicator in `tradingview/`, the Python backtester in `castimofx/`.
- Run `python -m pytest` before committing Python changes.
- The user tests MT5 code on XAUUSDb (broker suffix `b`) on M15, $1,000 demo account.
- Always report backtest results honestly, including losses.

## Castimofx gold sweep strategy (main project, read first)
- Full rules, final settings, all test results and decisions: `research/SWEEP_RESULTS.md`
- Strategy code: `castimofx/sweep.py`. Backtests: `research/`. Data: `data/` (XAUUSDb M15 2 years; M1 2026 in ONE continuous file `data/XAUUSDb_M1_2025-12_2026-11.csv` = Dec 2025 warm-up + 1 Jan-25 Nov 2026; use CASTIMO_FILES=that file)
- Student notes with diagrams (Claude Docs): https://claude.ai/artifact/MhcF2HYEdSP8kLX1wkwuBE
- The owner's server time is MT5 HF Markets (UTC+2 in winter); the owner is in Uganda (UTC+3).
- CHOSEN (27 Nov 2026) = "C+3m+MZ+FE" ($10,276, 41% win, PF 1.54, min balance $813, safe $1,219): C+3m+MZ plus the F-E zone (`research/micro3_reentry.py` FE list). Previous "C+3m+MZ": base C below + one 3-micro SMA 10 re-entry after each stop (2x risk; `research/micro3_reentry.py`) + 3-micro zone entries (`research/micro3_zone.py`, micro_zone(per=3, g_rsi=32)): $8,509, 44% win, PF 1.88, min balance $552 (safe $828). Base "C": main (stop $30, small-structure target, RSI re-entries with target = first target + $15) + E-A zone (up to 40 per structure, 20 days, 1 zone re-entry on a 3-candle high break, 2x risk, stacked copies KEPT) + RSI-50 side filter + skip 15:00 & 23:00 + consolidation filters (tight last hour, ADX M15 25-35). 2026 at 0.01: +$6,300, 46% win, PF 2.06, worst drop -17.5%, 3.3 trades/day. Code: `research/more_profit3.py` (zones(40, 20) + mains(sl=30, extra=15)). Owner target: +$10,000 at 0.01 before lot sizing, then +$20,000 with lot size before building the MT5 EA. Funded account rules: 4% daily, 10% max drawdown.
- EA v1.30 (29 Nov 2026) = v1.29 + PROP tradable balance 10% of the start (InpPropShare=10, owner lot plan on it, constant: 100k 0.20, 25k 0.05, 10k 0.02), -3% equity day = close all + pause, -8% stop (research/prop10.py --eq: 0 failed starts; peak drop 11.3%, trailing-DD firms use 6-8%). v1.29: owner chose ONE BY ONE (small legs always, $200 +Robust+, $300 +normal legs, $400 +3-green, $500 +chain; InpAllAt300 switch = v1.28 way). From $100 at 0.01: 2026 $13,536 (vs $12,958), 2025 $1,281 (vs $1,464); with lot plan 2025 $163 (vs $2,371). v1.28 = v1.27 + any broker (stops/freeze level respected) + profiles mt5/CastimofxSweep_100.set (live, InpBrokerUTC auto) and mt5/CastimofxSweep_tester_HF.set (tester, UTC 2). v1.27: small legs (stop $3, magic +4) ALWAYS run, normal legs (magic +1) join from $300 (research/legs_both.py: both together 2026 $13,548 drop $565 / 2025 $2,363 at 0.01; from $100 2025 -> $2,371, same survival). v1.26: InpLadder (owner: below $300 small legs only, stop $3; from $300 ALL modes: Robust+, legs, M5 3-green magic+2, M5 chain magic+3; prop = all on). From $100: 2026 46/47 starts survive, 2025 22/26; 2025 $100 -> $2,016 (one-by-one ladder only $162). v1.25 had the one-by-one ladder, InpG3, InpChain. Not compiled here; needs the MT5 test ($100 start, lot plan).
- MT5 TEST (29 Nov 2026, EA v1.30, 2026 Jan-Nov, lot plan): $100 start FAILED, $200 FAILED, $300 ran to ~$260,000. Owner: tell clients to start with $300 ($100 allowed, at their own risk); no code change. 2025 MT5 run still to do (Python 2025 was weak).
- MT5 TEST (29 Nov 2026, Sep 2026 only, $1,000, InpVersion=3 Robust, lot plan): -$766, 685 trades, 23.5% win, PF 0.72, drop 88%. Red flag; re-run with InpVersion=4 + fixed 0.01 to compare with Python.
- REJECTED (29 Nov 2026): lock/trail profit per trade (`research/lock_profit.py`): 2026 loses $1,400-$4,300 on Chosen/+Both/Robust (best lock 40/25 still -$1,800).
- REJECTED (29 Nov 2026): close all when open profit >= X% of balance (`research/equity_close.py`): 2026 -$550 to -$5,100 at 3-20%.
- CANDIDATE (29 Nov 2026): owner's APOSTLE AI EA on H1 WITHOUT its H1 EMA50/200 filter, as own engine (`research/apostle.py` run(htf=False)): adds 2026 +$1,733 / 2025 +$348 (Chosen $8,721 min $839 / +Both $9,080 min $1,089). Passes the $600 rule; not in our EA yet. WONDER single-trade version: too small, rejected.
- REJECTED (29 Nov 2026): owner's MA+RSI WONDER grid EA (`research/wonder.py`): 2026 -$5,398 / 2025 -$4,818 at 0.01.
- BIG FIND (29 Nov 2026): owner's APOSTLE improved on M5 (`research/apostle_mix.py` BEST5: EMA150 +-1.5 ATR, SL 2.5 ATR, no trail, flip exit, no HTF/AI, 12 per side): alone 2026 $12,533 / 2025 $5,145 (Feb-Jul), min bal $2,710 / $854; 3 per side $5,148 / $1,821 (min $1,313). Needs > $300 to be safe. Not in the EA. WONDER improved: rejected (2025 ~$0).
- APOSTLE $300 version (29 Nov 2026, see SWEEP_RESULTS): best safe-at-$300 setting makes 2026 $1,850 (min bal $111) / 2025 $310 (min $136). $10k needs ~$2,700.
- DAY STOP (29 Nov 2026, `research/month300.py`): account-wide -20%/-40% day stop looked good on monthly $300 starts but INCREASES blown Monday starts in 2026 ($300 1->4/47, $200 2->8/47, $100 6->14/47). Not built; needs an MT5 equity test. Cause of MT5 wipes: all side engines keep buying a big fall (1 Sep -$506 at 0.02).
- OWNER RULE (29 Nov 2026, from now on): advertise $100, but the bot must take trades at ANY balance the broker allows (margin for 0.01, e.g. $10 at max leverage). EA v1.25 has no minimum balance: below $200 small legs only; MarginOk is the only limit. Never add a minimum-balance block.
- OWNER DECISION (29 Nov 2026): smallest account = $100 (ladder from $100: 2026 46/47 starts survive, 2025 22/26; $160 = 47/47 + 26/26). Do not argue again; just state the numbers once when relevant.
- BEST PYTHON (28 Nov 2026, `research/all_engines.py`): Robust+ + legs + M5 3-green v2 + M5 chain = 2026 $11,483 / 2025 $2,004 at 0.01, closed drop $579 / $294. Not in the EA yet (3-green + chain).
- EA v1.24 (29 Nov 2026): owner lot plan = 0.01 below $500, 0.02 from $500 to $1,499 (clients see the jump and race to $1,000), 0.03 at $1,500, 0.04 at $2,000, +0.01 per $500 (InpLotPer=500). Best ladder (research/ladder.py): small legs < $200, + Robust+ at $200, legs at $300, 3-green at $400, chain at $500 (not in the EA yet); InpSafeLot now default OFF: lot never above 0.01 per $640 of balance; chart warns below the safe balance. Owner: NO cent accounts (forget them). A $10 standard account cannot survive at 0.01 (smallest safe start ~$123-$166 with legs only, stop $3, target $10; research/ten_dollar.py).
- FINAL BEST FOR NOW (28 Nov 2026): EA v1.23 defaults = Robust+ + InpLegs ON, quality hours, day rule: 2026 $8,988 / 2025 $1,078 at 0.01, min bal $426 / $502 (safe ~$640-$750).
- EA v1.23 (28 Nov 2026): InpLegs (now default ON) = leg trades inside the pattern (research/leg_trades.py, causal): alone 2026 +$1,381 / 2025 +$348 at 0.01, max drop ~$220; needs an MT5 test.
- EA v1.22 (28 Nov 2026): default version Robust+ = Robust + 3-micro after main and zone stops: 2026 $7,607 (min $437) / 2025 $731 (min $353). v1.21: one double-bottom entry per bar.
- OWNER CHOICE (28 Nov 2026): Robust + quality hours + day rule (stop new trades at +$20 day profit, or at break-even after a red start; restart at midnight), no flip, no copy/max-open limits. 2026 $7,325 / 2025 $474, max drawdown with open trades $435 / $494 (safe ~$650-$740). Coded in EA v1.18 (InpVersion=Robust, InpDayRule, InpDayTarget=20, InpLotPer=500).
- EA v1.17 (28 Nov 2026): InpQuality = no new trades 08:00-13:59 server (London morning loses in 2025+2026): 2026 Chosen $7,651 (min $845) / +Both $8,578 (min $1,007); 2025 $138 / $132.
- EA v1.16 (28 Nov 2026): input InpVersion = Chosen / +Both / +Both without F-E. TRUE 2026 at 0.01 (one continuous file, real fills): Chosen $7,043 (min $880), +Both $7,760 (min $1,026), +Both no F-E $6,774 (min $690). Rejected 28 Nov: small TP/SL, basket/grid (limits, stops, $1-$5), crash filters, day rules, reverse trading.
- FINAL LOT PLAN (27 Nov 2026, modes CORRECTED): 0.01 per $2,000 + half lot after 3 losses in a row; small accounts: $200-399 = C+3m+MZ, 1 trade at a time, stops <= $15 ($820/yr); $400-999 = C without copies ($4,378/yr); $1,000+ full 0.01; $100 accounts not supported (minimum $200). Prop (EA v1.19): constant lot = 0.01 per $500 of 4% of the funded start ($100k -> 0.08, $25k -> 0.02). See SWEEP_RESULTS.
- ON HOLD #2, remind the owner: double bottom $2 above E (+$1,029, total +$7,329, 41% win, 8 trades/day; `research/strong_base.py`). Maybe for the owner's own account.
- ON HOLD #3 close-on-opposite: REJECTED 28 Nov on true data (2026 +$1k-$2.9k with min balance $1.7k-$12k; see SWEEP_RESULTS).
- DROPPED (owner rule: keep only ideas adding >= $600 a year at 0.01): failed zones v3 = wait for price back at G2 (`research/failed_zone3.py` run("H","ghi",0,10,20,3,rr=5)): 2026 +$427 / 2025 +$284, max drop $92 / $50.
- ON HOLD #4 re-tested 28 Nov on true data + quality hours: Robust 2026 $6,902 / 2025 $225, min $549 (safe $823), worst day -$222; Max (CASTIMO_NO_CONS=1) 2026 $7,868 / 2025 $1,379, min $1,472 (`research/onhold_exact.py`). Not in the EA yet.
