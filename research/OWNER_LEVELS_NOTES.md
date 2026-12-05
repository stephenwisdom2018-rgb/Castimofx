# Owner's level strategy - notes (building the rules together, 30 Nov 2026)

Status: RULES BEING COLLECTED. Nothing is coded or decided until the owner says we agree.
Stop loss / take profit: NOT decided yet. First prove there is a trade at the levels.
Prices: owner uses HFM XAUUSDr (MT4 / mobile); our data is HFM XAUUSDb (about $1.5-$2 lower). Times = HFM server time.

## Rules the owner gave (confirmed)
1. Lines are made ONLY on M5.
2. Swing LOW line: M5 RSI14 hooks DOWN to 32 or below -> the low of that swing is the line.
   Swing HIGH line: M5 RSI14 hooks UP to 68 or above -> the high of that swing is the line.
   ("As long as it has hooked up/down there, it has reached." Touching 68 / 32 counts.)
3. Lines stay in memory as long as needed (weeks). The line that matters is the one at the level price comes back to,
   however old (e.g. line 4068.59 from 29 Oct 03:20 used on 4 Nov).
4. Price leaves the line, comes back and must react: reversal or continuation.
5. Confirmation at the line: 3 GREEN candles -> BUY, 3 RED candles -> SELL; the first candles that form AT the line.
   MA10 rule (confirmed 30 Nov): BUY candles THROUGH or ABOVE the MA; SELL candles THROUGH or BELOW the MA.
   A signal away from any swing line is NOT a trade (wait until price reaches the swing line).
   FIRST CANDLE RULE (confirmed 30 Nov): the 1st of the 3 candles must touch BOTH the MA10 and the swing line.
   Candles 2 and 3 may also touch the MA (optional). 3 red candles under the MA that do not start at line + MA = no sell.
6. Look on M5 first; if no signal on M5, flip to M15 (same M5 line; RSI levels do not matter on M15).
   CONFIRMED 30 Nov: M5 if it gives a signal (even if M15 finished earlier); M15 only when M5 gives nothing.
   If M5 and M15 give nothing -> M30, then H1. A signal there is a STRONG trade (bullish or bearish), but price may
   already be far gone, so traders often take the PULLBACK there (entry rule for M30/H1 still to define).
7. Entry at the close of the 3rd candle.
8. Owner's claim to test first: ~80% of line visits give a trade (a move our way).

## Owner's examples
| Date (HFM) | Line | Owner verdict |
| 30 Nov ~16:00 | 3615.87 | BUY (sweep below, green back above line and MA) |
| 27-30 Nov | 3684.86 | SELL on M15 (red candles back below line and MA) |
| 26 Oct ~15:30 | 3996.88 | BUY ("C") |
| 4 Nov ~06:50 | 3970.00 | BUY (3 green break up through the line) |
| 3 Nov ~14:30 | 3970.00 | SELL (3 red down through MA from the line) |
| 3 Nov ~04:30 M15 | 3937.49 | SELL on M15 |
| 19 Nov | 3693.45 | NO TRADE: swing not complete (RSI did not hook to 68-70 after the low), candles red |
| 20 Nov ~22:00 M15 | 3514.24 | BUY on M15 (M5 gave nothing). Line from 20 Nov ~07:30 low (RSI <=30 ~05:00, hook to 68 ~10-13h) |
| 23 Nov ~02:50 M5 | 3594.92 | owner first said BUY; on re-check (30 Nov): NO BUY on 23 Nov (1st green does not touch the line) |
| 23 Nov 04:00-04:45 M15 | 3594.92 | VALID SELL (owner) - it went against us (a real losing signal) |
| 23 Nov 16:30 M15 BUY (line 3637.20) then 24 Nov 02:45 M15 BUY | 3637.20 | VALID: first buy lost ~$10, price came back to the point, second buy made ~$20 (owner hints stop ~$10, target ~$20) |
| 24 Nov ~08:00-08:55 | 3619.68 | valid signal that LOST (owner) |
| 24 Nov 15:45 M15 SELL | 3637.20 | VALID, 'beautiful sell' (price went up, RSI hooked, came back to the kept point) |
| 24 Nov 16:40 M5 BUY | 3619.68 | NOT taken: M5 'almost' gave a buy but the M15 sell was already confirmed (reason to confirm) |
| 24 Nov ~16:30-17:10 M5 SELL | 3619.68 | VALID sell at the point of interest just below |
| 25 Nov 04:00-04:10 M5 BUY (#27) | 3546.71 | VALID (came first): +$15 then -$44. Take it even if it hits the stop |
| 16 Nov 04:15 M5 BUY ~3884 (line 3867.21) and 08:40 M5 SELL ~3840 (line 3852.35) | - | BOTH VALID, both went against us (owner). The recent point holds (no newer swing): price came back to it and gave a BUY that worked after the two stop-outs |
| 4 Nov 04:50-05:05 M5 | 3937.66 | VALID SELL (M5, entry 3930.38; M15 also had one at 04:45) - price then rose ~$99 (losing) |
| 4 Nov ~09:45-10:30 and 18:55 (my signals) | - | NO TRADE: no swing line there; wait for price to reach the 29 Oct swing high 4068.59 |
| 4 Nov ~19:10-19:30 M5 | 4068.59 | BUY (owner's blue 'Buy'): first candles at the line green, through/above MA |
| 5 Nov 02:15-02:25 M5 | 4068.59 | BUY (owner): the SAME line can give a NEW signal on a later visit. 1st candle 02:15 touches line + MA, 3 green, entry 02:25 close |
| 20 Nov | - | there is NO sell on 20 Nov (my early list was wrong) |
| 20 Nov 20:35-21:00 M5 | 3514.19 | NO SELL: 3 red under the MA, but the 1st candle did not touch MA AND line together; next group mixed -> then M15 BUY ~22:00 |

10. While a trade is running, a VALID opposite signal SWITCHES the trade (close the buy, sell). On 4 Nov 22:35 there
    was NO valid sell (wrong line: the owner uses only the 29 Oct line 4068.59 there), so the buy kept running.
    Same-direction signals continue the trade.
11. Several lines close together: use the MOST RECENT line (owner, 30 Nov; 4 Nov used the 29 Oct line, not 28 Oct / 7 Oct).
    If price passes that line and reaches ANOTHER line (e.g. sell at 4068, price goes against to a line at 4071) and that
    line gives a valid opposite signal on M5 or M15 -> close the sell and buy. Rare.
12. LINES IN BETWEEN ARE FORGOTTEN (owner, 30 Nov): take the most recent swing high and the most recent swing low.
    Older lines BETWEEN them are forgotten (e.g. 4 Nov: 3937.66 from 2 Nov lies between the 3 Nov high 3971 and the
    3 Nov low 3917 -> no line). Lines OUTSIDE that range (above the recent high / below the recent low) stay: they are the
    most reachable, our points of interest.
    WHY (owner): a far M5 swing that price has not come back to was also a swing on M15, H1 and even H4, so it is
    STRONGER than the lines inside the range we are living in. It becomes the immediate level when price reaches it.
    If the far line gives NO signal and price comes back inside the range, we look at the recent (inside) lines again
    (owner, 30 Nov; exact handling to confirm).
13. TRADE WHAT COMES FIRST (owner, 30 Nov): at a visit the FIRST signal is the trade (e.g. M5 buy first -> take the
    buy even if M15 later shows a sell; keep it even if it hits the stop). No other signal at that point until price
    COMES BACK.
14. WHEN PRICE "COMES BACK": price must leave the line and the M5 RSI must FINISH a swing (reach 68 or 32, either
    direction: against us or in our favour), then return to the line. Only then can the line give a new signal.
    (Replaces my "$5 away" visit rule.)
9. A line is NOT used up: each new visit of price to the line can give a new signal (owner, 5 Nov).

## Open questions for the owner

## Run 2 (30 Nov): 1st candle touches MA10, any of the 3 touches the line (`research/owner_nov_signals_v2.csv`)
Nov 1-25: 150 signals (M5 + M15, 60-day line memory, new signal each visit). In the next 4 h: reached +$10 61%, +$20 38%,
+$30 24%; went -$10 against 61%, -$20 36%. Owner's examples: 5 Nov 02:20 BUY +$73 (ok), 21 Nov 00:00 M15 BUY +$92 (ok),
4 Nov 19:35 BUY +$2 / -$14, 23 Nov 03:15 BUY +$12 / -$43. 20 Nov 21:30 and 22:15 M5 SELLs still appear (owner: no sell).
=> the rule as coded still differs from the owner's eye. To discuss.

## Run 3 (30 Nov): STRICT 1st candle (touches MA AND line), M5 first, M15 only if M5 gave nothing (`owner_nov_signals_v3.csv`)
114 signals in Nov 1-25; +$10 63%, +$20 37%, +$30 23% within 4 h. Owner's examples: 20 Nov M5 sells gone (ok), 20 Nov M15
BUY 23:45 3538.27 found (+$92, ok), 5 Nov 02:15 BUY found (+$67, ok). Extra signals still come from many old lines close
together (e.g. 4 Nov: lines 4066.66 from 7 Oct, 4060.09 from 28 Oct next to the owner's 4068.59) -> ask which lines to keep.

## Run 4 (30 Nov): all rules so far (`research/owner_levels.py`, `research/owner_nov_signals_v4.csv`)
Most recent line within $10, strict 1st candle (MA AND line), M5 first, M15 only if M5 nothing, switch on opposite.
Nov 1-25: 60 signals; +$10 within 4 h 60%, +$20 37%. Stop-and-reverse (no TP/SL yet): 34 trades, -$129 (big wins
+$320 (17-21 Nov sell), +$169 (10-12 Nov sell), many small reversals lose). Problem dates sent to the owner:
4 Nov 04:50-05:05 M5 SELL at 3937.66 (price then ran up $99); 23 Nov 04:00-04:45 M15 SELL at 3594.96 (owner had a BUY at
~03:00 that my strict rule does not find: 1st green 03:00 high 3587.55 does not touch the line).

## Full 2026 with the owner's rules (30 Nov, `research/owner_2026_signals_firsthit.csv`)
1,333 signals (Jan-25 Nov). First to happen: +$10 before -$10 = 48% win / 50% lose; +$20 before -$20 = 36% / 40%.
Best hours (HFM): 00-02 (62-70% win at $10, few signals: 68), 12 (58%), 14 (56%), 16 (54%), 23 (58%).
Worst hours: 11 (38%), 17 (42%), 18 (38%), 21 (40%), 05 (42%), 09 (44%), 13 (44%). M15 52% vs M5 47%; SELL 53% vs BUY 44%.
=> Overall about a coin flip; the 80% is not there yet. Hours help a little.

## Run 5 (30 Nov): + forget lines between the recent swing high and low (`research/owner_nov_signals_v5.csv`)
Nov 1-25: 29 signals (was 60). +$10 within 4 h: 72% (was 60%), +$20: 48% (was 37%).
Stop-and-reverse (no TP/SL yet): 14 trades, +$298 at 0.01 (biggest: 17-21 Nov sell +$320, 9-12 Nov sell +$237).

## Run 6 (30 Nov): + rules 13/14 (one first signal per visit; new visit only after RSI 68/32 AND price left the line)
22 signals; +$10 64%, +$20 41% (worse than run 5: 72% / 48%). It LOST owner-confirmed signals: 5 Nov 02:15 BUY,
24 Nov 02:45 M15 BUY, 24 Nov 15:45 M15 SELL, 24 Nov 17:10 SELL; and KEPT 24 Nov 16:40 M5 BUY (owner: not taken).
Example 5 Nov: after the 4 Nov ~19:30 visit at 4068.59, M5 RSI stayed 40-65 until 02:15 (never 32/68) and price stayed
$0-15 below the line - yet the owner calls 02:15 a new BUY. => rule 14 as coded is wrong; ask the owner.

## First stop / target test (owner: stop $10, target $20), Nov 1-25, 0.01, one trade at a time (`research/owner_levels_sltp.py`)
Run 5 signals: 28 trades, 13 wins / 15 losses (46%), net +$107, biggest drop -$61 (safe ~$91). 8 losses in a row
12-17 Nov. Run 6 signals: 21 trades, 7 / 14, net -$2. Note run 5 still misses owner-valid 24 Nov 02:45 BUY and
24 Nov 15:45 SELL (dropped by the in-between rule).
SL/TP grid on run 5 (Nov 1-25, 0.01, `research/owner_levels_sltp_grid.py`): best SL $10 / TP $60 +$367 (26 trades, 35% win,
drop $61); SL $5 / TP $60 +$322 (drop $41); SL $15 / TP $30 +$208 (52% win); SL $10 / TP $20 +$107. Only 1 month / ~26 trades:
treat as a first look, not proof. Owner says many of the losses "are not true" -> check them on charts.
Double-lot M15 re-entry after an M5 loss (owner, `research/owner_levels_double.py`, Nov 1-25, 0.01 base):
SL10/TP20 +$107 -> +$177 (5 doubles, 3 won, drop $61 -> $81); SL10/TP60 +$367 -> +$387 (6 doubles, 2 won);
SL12/TP24 +$105 -> +$93; SL15/TP30 +$208 -> +$147 (3 doubles, 0 won); SL15/TP45 +$298 -> +$237. Mixed, only 3-6 trades.

## All data (Jan - 25 Nov 2026), run 5 rules, stop $10 (`research/owner_levels_year.py`, `owner_2026_signals_run5.csv`)
| target | trades | win % | net | biggest drop |
| $20 | 615 | 32% | -$362 | -$594 |
| $30 | 586 | 24% | -$279 | -$717 |
| $40 | 563 | 21% | +$114 | -$528 |
| $60 | 530 | 15% | +$37 | -$716 |
SL10/TP20 months: Jan -24, Feb +12, Mar -218, Apr -55, May -126, Jun +155, Jul -6, Aug -175, Sep -66, Oct +34, Nov +107.
=> November (the month we tuned on) is the best; the other months are mostly negative. The rules as coded do not yet
capture the owner's eye outside November. Next: check a losing month (e.g. March or August) by eye with the owner.

## 29 Oct 2026 check (owner, 30 Nov)
- Owner lines 4036.27 / 4028.07 / 4024.99 = ours 4036.38 (29 Oct 02:55 low) / 4028.12 (28 Oct 09:00 low) / 4025.03 (28 Oct 20:30 low).
  Owner KEEPS lines only $3 apart -> the "$10 newest wins" rule is wrong (code deleted 4028.12).
- M15 SELL 09:00-09:30 red, entry 4028.13 at 09:45 = ours. Went +$12.47 (10:45), spike 13:10 to 4039.34 (-$11.21, $10 stop hit),
  then 4005.48 at 20:32 (+$22.65). Owner: "a winner". => $10 stop too tight here.
- Yearly SL/TP test had a FAULT: it did not switch on a valid opposite signal (rule 9); an open trade blocked new ones.
- M5 BUY 08:45 (green 08:30-08:40, 1st touched 4025.03 + MA): owner says NOT valid - the candles ran into another line
  (4028.07) close above, "which invalidates the other one". Exact rule being confirmed.
- Owner (30 Nov, after 29 Oct check): KEEP ALL LINES (none die; check each on M5 and M15). A trade ends only when a valid
  signal forms at ANOTHER line in the opposite direction (however close the lines are). If no signal forms, the previous
  (dominant) signal stays. A new same-side signal while a trade runs = no new entry.
- Asked: (1) "touches the line and the RSI" = MA10? (2) candles 2-3 fully above MA (buy) / below (sell), not touching?
- Owner (30 Nov): "how do you expect buys in an already falling (sell) market without it forming other strong zones?"
  DOUBTFUL (older) levels: M5 must give the signal TWICE (enter on the 2nd M5 signal); ONE M15 signal is enough.
  (asked: which levels count as doubtful/older)
- Owner clarified: same direction as the running trend -> take a signal at once. REVERSAL against the trend (especially
  after a trending move) -> test the level more than once: 2 M5 signals (enter on the 2nd) or 1 M15 signal.
  E.g. 29 Oct 11:10 M5 BUY vs the running 09:45 SELL = a 1st M5 reversal signal only -> not taken yet (to confirm).
- 29 Oct 12:05 M5 BUY at 4028.12 line: NOT valid. Price had already reached the 4025 line (11:30 low 4024.28) before it,
  so 4025 is the most recent point of interest and it invalidates 4028 (owner). Confirming: active line = the line price
  touched last, among close lines?
- CONFIRMED: among close lines, the line PRICE TOUCHED LAST counts (it invalidates the others nearby).
- RULE: a line that has already given a signal cannot give the OPPOSITE signal; the first confirmed signal at a line is
  dominant. 29 Oct 12:15 M15 BUY at 4025 = NOT taken (owner: 4025 had already given a sell). Asked: time of that 4025 sell.
- RULE (owner, final): REVERSAL at a NOT-RECENT point (not the most recent swing high/low) -> test it TWICE (2 signals,
  enter on the 2nd), M5 or M15 ("15 may not work, test it twice"). With-trend signals: take at once.
- Owner's 29 Oct sells at 4025 = ours: M5 14:40-14:50 red, entry 4018.91 at 14:55; M15 17:45-18:15 red, entry 4014.14 at 18:30.
- "Tested twice" = 2 signals at the SAME point (same line); timeframe can differ.
- RULE: once a line has CONFIRMED the trend (the running trade's move went through it = continuation), we do NOT look
  for signals at that line again. 29 Oct: the 09:45 SELL went down through 4028 and 4025 -> the 11:10 / 12:15 BUYs at
  those lines are ignored; the SELL keeps running.

## 28 Oct 2026 check (owner chart, M5 19:30-00:35)
- Owner lines 4070.82 / 4060.26 / 4028.07 = ours 4070.85 (28 Oct 02:10 high) / 4060.09 (28 Oct 14:25 high) / 4028.12.
- BUY 1: M5 20:30-20:40 green (1st touches 4028 + MA), entry 4054.87 at 20:45 -> stop hit. Code had it.
- BUY 2: M5 21:00-21:10 green (21:00 low 4027.38 touches 4028.12 + MA), entry 4051.04 at 21:15. Code MISSED it (the $10
  "newest line wins" rule had deleted 4028.12) -> fixed by keeping all lines. Owner: after a stop, the 2nd buy can be
  bigger (double / +more) to recover.
- 21:55 BUY at 4060 = same side while buying -> ignored. 4070.82 (old zone): no sell signal, not tested twice -> no trade.
- SELL at 4060.26 (line still valid because the old zone gave nothing): ours M15 00:15-00:45 red, entry 4052.01 at 01:00.
  (M5 00:15 touched the line but not the MA.) Asked owner: M5 or M15.
- RULE (owner, 28 Oct M5 sell): a run can have many same-colour candles (even 7). Signal = ANY candle in the run that
  touches BOTH the line and the MA, followed by 2 more candles of the same colour. (Not only the first of the run.)
  28 Oct 00:00-00:30 M5 reds at 4060: in our data 00:10 touches MA (low 4062.66, line not), 00:15 touches line (high
  4064.00 vs MA 4065.68, $1.68 short). Owner's XAUUSDr likely touches both -> may need a small tolerance. Asked which candle.
- Owner: after a stop loss the next signal comes; on that re-entry use a bigger take profit (x2, x3 or x4, Claude may
  choose by testing) to recover.

## v2 code (`research/owner_levels2.py`, run `owner_levels2_run.py`), 1 Oct - 25 Nov 2026, stop $10, 0.01
All lines kept (rule 11 dropped: 28 Oct the 4028 line between newest low/high traded), any touching candle + 2 more,
same side ignored, opposite at the open trade's line / lines its move passed = blocked, reversal at a not-recent line = 2 signals.
| target (after a stop) | trades | win | net | min balance |
| 20 (20) | 181 | 35% | +$68 | $259 |
| 20 (30) | 154 | 27% | -$104 | $307 |
| 20 (40) | 134 | 23% | -$8 | $269 |
Weeks (TP 20): Oct 1-4 -51, Oct 5 +17, Oct 12 -127, Oct 19 +8, Oct 26 +58, Nov 2 +8, Nov 9 +128, Nov 16 +28, Nov 23-25 -1.
Differences vs owner on 28 Oct: extra 20:40 BUY at an old line he did not draw; 21:15 BUY stopped 2 min later by $0.48.
- NO STOP / NO TARGET, only the opposite signal closes (simulate(sl=1e6, tp=1e6)): 1 Oct - 25 Nov: 13 closed trades ALL
  lost (-$295, Oct 1-19), then a SELL from 19 Oct 21:35 at 4144.32 never got a valid BUY -> still open on 25 Nov at
  3447 = +$697 open (worst against it -$11). Total +$402, min balance ~$310. The "lines the trade's move passed give no
  opposite signal" rule blocks almost every buy once price trends far; needs the owner's check.
- GRID (`research/owner_grid.py`, run `owner_grid_run.py`): direction = no-stop switches; 10 levels x $4 ($40 range),
  each 0.01 with its own target, re-opens; opposite signal closes all. 1 Oct - 25 Nov:
  TP 20: 171 orders, 54% win, +$393, min balance $595 | TP 30: +$313, $525 | TP 40: +$25, $561.
  Almost all orders in October (long SELL from 19 Oct never came back up to its levels). Not better than no grid (+$402, ~$310).
- CONTINUATION ONLY (`research/owner_continue.py`, stop $10), 1 Oct - 25 Nov:
  A (same side as the dominant direction, after the switch): TP20 +$76 (135 tr, min $223), TP30 +$139, TP40 +$180 (min $195).
  B (BUY only at old swing-HIGH lines, SELL only at swing-LOW lines = breakout): TP20 +$114, TP30 +$238, TP40 +$260
  (98 trades, 26% win, min $234). Better than reversal + switch (+$68), still far below the $24k/yr bar.
- Owner CONFIRMED: continuation = BREAKOUT through the line (reading B). Full 2026 (5 Jan - 25 Nov, `owner_breakout_year.py`,
  stop $10): TP20 -$464 (1,243 tr, min $1,092) | TP30 -$355 | TP40 -$184 (939 tr, 20% win, min $1,155).
  TP40 months: Jan +26, Feb -392, Mar -474, Apr -100, May +38, Jun +133, Jul -29, Aug +243, Sep +111, Oct -156, Nov +416.
  Only November (the month we tuned on) is strong; Feb-Mar lose big.
- M1 VERSION (owner: lines from M1 RSI, signals M1 then M5, breakout, TP 10 pips = $1; `research/owner_m1_breakout.py`),
  1 Oct - 25 Nov: TP $1 loses with every stop: SL1 -$548 (44% win), SL2 -$420, SL3 -$286, SL5 -$176 (84% win, min $224),
  SL10 -$176 (91% win). Other: SL5/TP5 +$37, SL10/TP20 +$34. Every week negative at TP $1 / SL $5 except 2.
- Owner: "10 pips" = $10. M1 breakout TP $10, 1 Oct - 25 Nov: SL5 +$194 (865 tr, 35% win, min $163) | SL10 -$209 |
  SL15 +$163 | SL20 +$265 (345 tr, 70% win, min $337) | SL30 -$176. Oct loses, Nov wins.
- M1 breakout SL/TP grid (1 Oct - 25 Nov): best SL20/TP7 +$493 (451 tr, 78% win, min $234); SL5/TP30 +$406 (min $196);
  SL30/TP25 +$352; SL10/TP30 +$344; SL5/TP20 +$318 (min $173). Worst SL10/TP3 -$613. Neighbours jump a lot (noisy, overfit risk).
- M1 breakout SL20/TP7 over all 2026 (`research/owner_m1_year.py`): 4,171 trades, 75% win, +$214, min balance $735.
  Months: Jan +37, Feb -123, Mar -22, Apr +153, May -61, Jun +139, Jul -134, Aug -128, Sep -162, Oct +347, Nov +166.
  Jan-Sep (not used to pick the setting) = -$301. Far below the $24k/yr bar.

## New owner idea (30 Nov): RSI-30 reversal, run $20, sweep back, enter next candle (`research/owner_sweep_back.py`)
Zone validity only (no SL/TP), 2026 Jan-Nov, M5, mirrors for sells (RSI >= 70, 3 red):
- sweep of the swing LOW: 59 setups, +$10 before -$10 61%, +$20/-$20 51%, +$30/-$30 53%.
- sweep of the 3-candle ENTRY price: 107 setups, 58% / 59% / 53%.
- baseline (any candle close): 51% / 50% / 49%. Slightly better than chance, but few setups (5-10 a month).
Lists: owner_sweep_back_low.csv / owner_sweep_back_entry.csv. Asked owner which swept price he means + check 22 Oct BUY.
- 22 Oct owner chart (sweep-back idea): RSI <= 30 at 08:40-08:45 (low 4066.76), 3 green 08:50 / 08:55 / 09:00 (08:50 is
  BELOW the MA, 08:55 goes THROUGH it, 09:00 above) -> up to 4102.65 (+$29) -> back down, sweeps the point (owner line
  4072.76) at 14:10-14:20 -> next green 14:25 -> BUY ~4062.29 (owner's circle). My code missed it: it needed the 1st candle
  to touch the MA. Owner here: the MA only has to be inside the 3 candles. Asked: is the swept point the start (open) of
  the 3 green candles?
- Owner confirmed: MA inside the 3 candles; swept point = start (open) of the 3 candles. Code (key='start', ma='any',
  `owner_sweep_back_run2.py`) now finds the 22 Oct BUY exactly (4062.29 at 14:30). 2026 Jan-Nov: 112 setups (~10/month),
  +$10 before -$10 50%, +$20/-$20 50%, +$30/-$30 46% = no better than chance (baseline 49-51%).
- Owner: the return to the zone counts only after price FINISHED its own RSI (>= 70 for a buy setup) first
  (`owner_sweep_back_run3.py`, finish=70). 2026: run $20 only 112 setups 50/50/46% | RSI 70 only 55 setups 44/40/38% |
  RSI 70 + $20: 54 setups 44/41/37% | RSI 68: 67 setups 46/45/46%. Worse than chance. 22 Oct example: RSI only 63 before
  the return -> not taken under this rule.

## Owner idea 1 Dec 2026: M1 A-B-C-D-E-F drawing (`research/owner_abcdef.py`, run `owner_abcdef_run.py`)
BUY: A low (RSI<=30), B high (RSI>=70) = line, C low below A (RSI<=30), D breaks up through B, E high above B (RSI>=70),
F pullback UNDER the B line with RSI<=30, BUY when price comes back up to the B line. SELL mirror. Cancel below C.
Zone check 2026 Jan-Nov: 298 setups (~27/month); +$5/-$5 50% (chance 49%), +$10/-$10 50% (48%), +$20/-$20 54% (49%).
Not asked yet: the circled mark near C on the drawing.
- Owner 1 Dec: buy AT the B line before F only if RSI <= 30 was already met in the retracement; else wait for F and buy
  on the return. 298 setups: 114 "at line" (+$5/+$10/+$20 first: 46/50/57%), 184 "after F" (51/48/52%).
  All: 49/49/54% vs chance 49/48/49%.
- ENTRY CANDLE test (`research/owner_entry_candle.py`, wait 30 M1 bars after the line touch; +$5/+$10/+$20 first):
  AT LINE setups: touch 46/50/57 (114) | doji 55/47/55 | strong bull 54/52/59 | engulfing 54/55/55 |
  HAMMER 59/55/58 (114) | 3 green 52/53/52 | 3 green above MA 51/51/57 (77). All setups: every candle 48-54%.
  Best = hammer (lower wick >= 2x body) at the line, but ~100 setups -> differences within noise (+-5%).
- BUY AT F (`research/owner_buyF.py`): F zone = under the B line with RSI <= 30. +$5/+$10/+$20 first, 2026:
  rsi30 (400) 50/50/50 | hook back above 30 (312) 47/51/49 | hammer (310) 49/48/48 | strong bull (249) 47/53/51.
  = chance. Buying AT THE LINE when RSI was already met (57% for $20) stays the best entry.
- WHY TRADES LOST (`research/owner_af_why.py`, features in owner_af_features.csv; +$20 before -$20, 298 setups = 54%):
  losers more often (1) entered 12:00-15:59 or 20:00-23:59 server (35% of losers vs 24% of winners) and (2) C only a
  little below A (< $5: 38% of losers vs 30% of winners). Checked on Jan-Jun, confirmed on Jul-Nov:
  skip those hours + C at least $5 below A: Jan-Jun 64% (75) / Jul-Nov 61% (66) -> all year 141 setups, 62%.
  hour 04-11 + C >= $5 below A: 68% (41) / 64% (33). at line + skip hours + C >= $5: 63% (30) / 67% (24).
  Weak alone: sell only, H1 trend, E-B size, ATR.
- MORE WINNERS (`research/owner_af_more.py`, with the hour + C>=$5 filters; +$20 before -$20; Jan-Jun / Jul-Nov):
  base M1 swings 32/68: 74 @64% / 65 @60% | M1 35/65: 89 @65% / 72 @62% (more AND better) | 30/70: 50 @52% / 59 @59% |
  38/62: 65/52 | 40/60: 59/49 | M2 54/57 | M3 50/60 | M5 10 @60% / 17 @65% | wait 48 h 61/61 | C >= $3: 58/59 | F RSI 35: 57/56.
  UNION M1 35/65 + M3 35/65 + M5 (5-min dedupe): 125 @66% / 106 @61% = 231 setups (~21/month), ~64%.
- RE-ENTRIES at the same line (owner_af_more reentry=n: after price went `away` $ our way, next touch of the line).
  A first version gave 80% but it was a BUG (after an "after F" entry it bought at the line while price was $10 above
  it); fixed (under reset). Fake-line check (line moved +-$8) added. +$20 before -$20, real vs fake:
  2026: first entries only 161 @64% (fake 59-60%) | +2 re-entries ($10 away, skip 13-15) 416 @60% (fake 56-57%) |
        +5: 539 @57% | +10: 578 @57%.
  2025 (Jan-Jul): first only 49 @53% (fake 45-49%) | +2 re-entries 103 @51% (fake 48-49%) | +5/+10: 108 @53%.
  => the line adds ~3-5 points over a fake line; re-entries add trades but lower the win %. 2025 much weaker than 2026.
- PULLBACK FROM E (counter-trade back to B; `research/owner_e_pullback.py`, +$5/+$10/+$20 first):
  2026: RSI hook (129) 53/44/49 | 3 red (102) 45/41/43 | strong bear (129) 58/47/47; reaches the B line first 43-50%.
  2025: hook (38) 39/34/53 | 3 red (35) 40/40/46 | strong (42) 48/48/57. Mostly WORSE than chance: the move from C
  through B to E is strong, trading against it loses. Only a quick +$5 after a strong bear candle (58% 2026, 48% 2025).
- SELL THE PULLBACK AFTER THE BUY'S TAKE PROFIT (`research/owner_tp_pullback.py`; sell at the TP price when +tp came
  before -tp; +$5/+$10/+$20 first; back to B first): 2026 TP10 (99 sells) 33/41/42, back to B 41% | TP20 (103) 50/48/50,
  50% | TP30 (103) 41/47/50, 48%. 2025 TP10 (30) 47/47/48 | TP20 (26) 50/54/38 | TP30 (28) 32/29/54.
  = chance or worse: after the take profit price usually keeps going up.
- LET THE BUY RUN (option B; `research/owner_af_run.py`, M1 35/65 first entries, entry at B line, stop $20, one at a time,
  0.01, $0.10): 2026 / 2025(Jan-Jul) net, min balance:
  TP20 +$845 ($143) / +$56 ($119) | TP40 +$1,086 / +$116 | TP60 +$966 / +$176 | TP80 +$1,107 / -$23 |
  trail 20 after +20 (BE) +$1,230 ($132) / +$58 | trail 30 +$1,210 / +$217 | TRAIL 15 after +15: +$1,203 ($92, 68% win) /
  +$173 ($118, 64%). Best = trail $15. Far below the $24k/yr bar alone.
- BUG AUDIT (1 Dec): fixed in owner_af_more/owner_af_run: (1) FILL BUG: "after F" fired after a mere touch of the line and
  was filled AT the line even when the bar opened above it (too good a price). Now F = a bar CLOSED under the line, buy
  stop at the line, gaps fill at the open; "at line" limits also fill at the open on a gap. (2) after-F RSI check uses the
  previous bar (no look-ahead). (3) entries are checked before the C-cancel in the same bar. (4) sim: the stop can hit on
  the entry bar. Effect: the +$1,203 / 64% (trail 15, 2026) was INFLATED. Clean, M1 35/65, C >= $5:
  skip 12-15 & 20-23: 2026 162 setups 58% (fake lines 52-55%), TP20 +$525 (min $165), trail15 +$395 (min $210);
  2025 50 setups 50% (fake 42-49%), TP20 +$36, trail15 +$118.
  skip 12-15 only: 2026 189 setups 59%, TP20 +$582, trail15 +$606 (min $175); 2025 60 setups 50%, trail15 +$55.
  Clean hours 2026 (+$20 first): 00-04 54%, 04-08 67%, 08-12 57%, 12-16 32%, 16-20 53%, 20-24 63%.
- OPTION SEARCH on clean code (`research/owner_af_search.py`; nets 2026 H1 / 2026 H2 / 2025 Jan-Jul, trail 15 base):
  base +293/+313/+55 | stop 30 + trail 10 after +20: +679/+329/+196 | C beyond A >= $3: +371/+273/+235 |
  re-entry 2 ($10 away): +634/+486/+24 | F RSI 35: +394/+288/+74 | hours 04-11: +153/+230/+244 | M3/M5 charts lose |
  at line only +115/-4/+48 | C >= 8 or 12 worse | TP10 worse.
  BEST COMBO: M1 35/65, skip 12-15, C >= $3 beyond A, 2 re-entries ($10 away), stop $30, trail $10 after +$20:
  2026 271 trades, 67% win, +$1,361, min balance $191, ALL 11 months positive (Jan +205 Feb +363 Mar +133 Apr +146
  May +21 Jun +109 Jul +120 Aug +70 Sep +76 Oct +96 Nov +23); 2025 Jan-Jul 77 trades, 69%, +$505, min $89.
  Fake line +$8: 2026 +$1,363 / 2025 -$53; fake -$8: +$450 / +$430 -> the exact B line matters only partly.
- EXTRA ENTRIES BETWEEN THE B LINE AND P (take-profit point) (`research/owner_af_zoneP.py`; triggers RSI dip 40 hook,
  3 green with MA, hammer, MA touch; stop under B, target P): every style LOSES in all 3 periods (-$1,100 to -$8,300
  total). +$5/+$10/+$20 first: 2026 47-51%, 2025 45-53% = coin toss. The zone between B and P is not fertile in the data.
- PRECISION FIX (Nov check): the 24 h waiting window counted M1 bars, so over a weekend it lasted ~3 days (23 Nov sell used
  a 20 Nov line). Now real 24 h. Setups now keep the A/B/C/E points. Best combo after the fix: 2026 254 trades, 69% win,
  +$1,517, min balance $166 | Nov 17 trades, 12 wins, +$66, min $90 | 2025 Jan-Jul 71 trades, 70%, +$447, min $149.
  Nov list with A-E points checked; gap fills at the 01:00 reopen are real (19 Nov sell stop 3742.90 filled 3728.12).
- SMALLER STOPS (best combo setups, 2026 / 2025 Jan-Jul net): stop 5: -$79..+$74 / +$23..+$104 | stop 8 trail 8:
  +$415 / +$127 | stop 10 trail 10: +$468 / +$299 | stop 10 TP 30: +$400 / +$321 | stop 12 trail 12: +$717 (53% win,
  min $217) / +$286 | stop 20 trail 10: +$1,289 / - | stop 30 trail 10: +$1,517 / +$447. Wider stop = more profit.
- STOP UNDER F (after-F entries: stop $buf under the lowest low between E and the entry; at-line entries: fixed $30 or
  under C). Trail 10 after +20: F-$1: 2026 +$1,379 (61%, min $159) / 2025 +$351 (min $90) | F-$3: +$1,337 (62%, $168) /
  +$442 (58%, $84) | at-line under C: worse (+$1,075-1,128 / +$248-376, min ~$280-300). Median F stop $6.5-8.5.
  Fixed $30 stays a bit better (+$1,517 / +$447) but F-$3 is close and needs a smaller balance in 2025.
- RE-BUY AFTER THE F STOP (`research/owner_af_rebuy.py`: stop $3 under F; if hit, buy again when price is back at the
  B line, stop under the new F; inside 24 h from E). No re-buy: 2026 +$1,337 (min $168) / 2025 +$442 (min $84).
  1 re-buy, cancel if C breaks: 2026 +$1,506 (20 re-buys +$314, min $183) / 2025 +$367 (min $136). More re-buys: same
  (they never come). Without the C cancel: 2026 +$1,230-1,505 / 2025 +$233 (min $212). => helps 2026, hurts 2025.
- WHEN F-STOP vs FIXED $30? (`owner_af_rebuy.run(fmin, fmax)`, per-trade compare in owner_af_stopcompare.csv).
  Per trade: F stop better when the F stop is close (<= $6 incl. $3 buffer: 2025 +88 vs +21, 2026 +19 vs -53); fixed $30
  better when F is far (> $15: 2025 75 vs 84, 2026 786 vs 907); ATR and entry type: no steady pattern.
  As rules (2026 H1 / H2 / 2025): fixed30 1095/423/447 | F if <= $6 1095/386/425 | F <= 6 + re-buy 993/422/443 |
  F <= 8 + re-buy 993/431/476 (2025 min $84) | F always + re-buy 1190/316/367 | F if >= $10 1195/365/313.
  => all within ~$100: no condition clearly picks the better stop. Keep fixed $30 (simplest) unless a smaller balance matters.

## Worst month work: MAY 2026 (fixed $30, trail 10 after +20: 23 trades, -$1) (`research/owner_af_may.py`)
Months 2026 now: Jan +265 Feb +393 Mar +103 Apr +115 May -1 Jun +220 Jul +120 Aug +40 Sep +64 Oct +133 Nov +66.
Per-setup outcome by feature (owner_af_setup_features.csv): in May trades WITH the H1 trend lost (avg -$5.1, 33) and
AGAINST it won (+$13.1, 14); other months both win (+6.0 / +4.5). E-B <= $2: May -$19 avg, other months +$17.5.
=> May's losers come from a choppy month; each May fix is the opposite of what works elsewhere.
Tried (May / year): H1 trend only -179 / +909 | E-B >= 2 +46 / +1,432 | entry <= 6 h after E -100 / +857 |
BE+trail after +10 +63 / +1,110 | half off at +5..+15 -19..-95 / +463..+791 |
pause the rest of the day after 3 losses in a row +15 / +1,552 (only change that helps both a little).
- ORDER BUG fixed (1 Dec): sims took setups in E order, not entry-time order, so an earlier entry could be skipped.
  Now sorted by entry time (owner_af_run.sim, owner_af_rebuy.run). Corrected base (fixed $30, trail 10 after +20):
  2026 274 trades, 68%, +$1,434, min $275 (May -$84) | 2025 Jan-Jul 74 trades, +$383, min $149.
- PRICE-ACTION IDEAS (`research/owner_af_ideas.py`):
  CHOCH (after F, buy when a candle closes above the last 5 highs, replaces the buy stop at the line), stop $30:
  2026 280 trades, 70%, +$1,823, min $266, May -$45 | 2025 77 trades, 70%, +$466, min $151. Better in both years.
  CHOCH with stop $3 under F: 2026 +$1,333 (min $173, May +$44) / 2025 +$384 (min $82).
  DEEPER at-line limit ($1-5 beyond B): worse every time (2026 +$947..+$1,389).
  VOLUME at F (max tick vol vs 60-bar avg): 2026 high-vol third worst, 2025 low-vol worst -> no steady rule.
- On the CHOCH5 base (stop $30): + pause the rest of the day after 3 losses in a row: 2026 +$1,867 (min $222, May $0) /
  2025 +$496 (min $120) = better in both. CHOCH7 +$1,671/+$490, CHOCH10 +$1,649/+$464 (worse). CHOCH also for at-line
  setups instead of the limit: +$1,251/+$186 (worse); both at-line kinds together +$1,759/+$422 (worse).
- A-C ZONE ENTRY (`research/owner_af_aczone.py`: after E wait for the pullback into the A-C zone; limit at A, at the
  A-C middle, or CHOCH in the zone; stop $3 under C or $30): 2026 -$14 to -$608, 2025 -$273 to +$116. Loses.
  (May 2026 is +$40..+$85 with the limit entries: a choppy month likes deep pullbacks, the rest of the year does not.)
  When price falls that deep after E, the up-move has usually failed.
- A-C ZONE + NEXT HIGH BREAKOUT (`research/owner_af_acbreak.py`): after the pullback reaches A, buy the breakout of the
  last 15/30/60-candle high, of the B line, or of E. Alone (2026 / 2025): break back above B, stop $3 under the zone low,
  cancel at C: +$462 (90 tr, 64%, min $116) / +$83 | no C cancel +$667 / +$103 | break E stop $30 +$202 / +$213 |
  15/30/60-candle highs: about -$300..+$310, mostly losing in 2025.
  ADDED to the best (CHOCH + at line + pause): +break B 2026 +$1,945 (vs +$1,867) but 2025 +$378 (vs +$496); +break E
  +$1,670-1,752 / +$432-491. => no gain overall: these trades overlap the main ones. Not added.
- FAILED SHAPE = SELL (`research/owner_af_failsell.py`): when the pullback after E falls back to A / breaks C, trade the
  other way. Alone (2026 / 2025, trail): sell at A: -$144..-$420 / +$15..+$123 | SELL ON THE BREAK OF C, stop $30:
  +$376 (168 tr, 64%, min $216) / +$138 (min $135) | break of C, stop $3 above B: +$285 / +$41.
  ADDED to the best (CHOCH + at line + pause): 2026 +$1,916 (vs +$1,867, min $225, May -$59 vs $0),
  2025 +$629 (vs +$496, min $123). Small gain in both years (+$49 / +$133); May gets worse.
- MIX OF ENGINES (`research/owner_af_mix.py`, each engine one trade at a time, engines overlap, 0.01 each, combined min
  balance conservative). 2026 / 2025 Jan-Jul:
  main +$1,867 / +$496 | +failC (sell break of C) +$2,243 (min $278) / +$634 | +acB (break back above B after A)
  +$2,705 / +$717 | +acE +$2,445 / +$847 | main+failC+acB+acE = +$2,907 (593 tr, 67%, min $372) / +$931 (min $185);
  months 2026: +166 +700 +545 +337 -56 +500 +35 +61 +177 +192 +249; ~$12.5 per trading day.
  + rebuy engine = +$4,209 (min $630) / +$1,335 (min $232) BUT 153 of its 288 trades are the SAME entries as main
  (= doubling the lot on the same trades), so the honest new-trade mix is +$2,907 / +$931.
- MAY WORK (`research/owner_af_may2.py`, mix of main+failC+acB+acE, May -$56): bad week 11-17 May (-$171; 14 May: 3 failC
  losses + main loss). Day rules (pause per part / stop all after N losses or -$X): May -$90..$0, never +$100.
  Exit sweep per engine on May: main trail $15 after +$15 May +$177 (rest of 2026 +$1,500 vs +$1,867); stop under F
  version trail 15 May +$259 (rest +$1,120); failC best -$49; acB trail 15 -$40; acE +$54.
  MAY VERSION (main + acB exit = trail $15 after +$15, `owner_af_mix.engines(mx, bx)`): May +$142 (67 trades, 61%),
  2026 +$2,824 (613 tr, 69%, min $372; months +198 +508 +420 +362 +142 +449 -22 +59 +210 +256 +242),
  2025 Jan-Jul +$704 (vs +$931). May goal reached, the full years give back a little ($83 in 2026, $227 in 2025).
- +$4,000 MIX (`research/owner_af_more_engines.py` big_mix): 4-part May version + main A-F on swings 38/62, M2 chart,
  C>=0, swings 32/68 + fail-sell (break of C) on 38/62 and 32/68; each extra keeps only trades that do not copy one in
  the mix (same entry within 10 min). 0.01 each, engines overlap.
  2026: 1,057 trades, 70% win, +$4,233, min balance $422 (safe $633), ~$18/trading day, worst day -$180, 149 green /
  82 red days; months +412 +849 +469 +455 +243(May) +831 -244(Jul) +197 +285 +306 +429.
  2025 Jan-Jul: 378 trades, 67%, +$1,092, min $182; months +101 -1 +300 +274 +235 +239 -55.
  Caution: the extra engines were picked on 2026; 2025 (not used to pick) still positive for most of them.

## Toward $8,000 (1 Dec 2026), big mix base: 2026 +$4,233 (Jul -$244) / 2025 +$1,092
- July: losers = failC -$115, main C>=0 -$90, main 38/62 -$85, failC 38/62 -$73; 7 Jul -$180. Portfolio day rules
  (stop all after N losses / -$X, max open trades, per-part pause): July -$171..-$306, years lower. No fix.
- ATR-scaled exits ($ stop/trail x M15 ATR/ref): main alone 2026 +$1,814 vs +$1,678 (ref 10), whole mix worse
  (2026 +$4,097 / 2025 +$797). Not used.
- PYRAMID (owner_af_run.sim add_at=X: at +$X add a second 0.01 that closes with the first; both worst points counted):
  add at +$15: 2026 +$5,425 (min $626; Jul -$162) / 2025 +$1,431 (min $277) | at +$20: +$5,019 / +$1,083 |
  at +$25: +$4,872 / +$1,049. => adding to winners at +$15 is the best new technique so far.
- SMC ENGINES (`research/owner_smc.py`, run `owner_smc_run.py`; fractal pivots k=3; limit fills on the real M1 candle;
  trail 15 after +15 / or TP 20). Alone, trail (2026 / 2025 Jan-Jul): ORDER BLOCK M5 +$576 / +$388 | OB M15 +$559 / -$12 |
  OB M1 -$4 / +$156 | FVG M15 +$345 / +$183 | FVG M1 +$572 / -$49 | FVG M5 -$53 / -$7 | SWEEP M5 -$178 / +$299 |
  sweep M1/M15 lose | supply-demand base: few trades, ~0.
  ADDED (new trades only) to big mix + pyramid at +15: + OB M5 + FVG M15 = 2026 +$6,989 (2,906 trades, 31% win,
  min balance $922, ALL 11 months green: +934 +997 +768 +540 +328 +1124 +105 +189 +321 +373 +1309) /
  2025 +$2,324 (min $343). + OB M15 / FVG M1 / sweep M5 add little or mixed (up to +$7,729 2026, +$2,656 2025, min ~$1,075).
- BAD DAYS of the full mix (`research/owner_mix_baddays.py`; 2026 avg +$30/day, 132 green / 100 red days, worst day
  -$263, worst week -$449). Cause: CHOPPY days (close-open < 30% of the day's range): 2026 chop + quiet range days
  25 days -$1,232; trend days +$7,495 (wild trend days +$142 avg). Spread is NOT the cause (0.07-0.08 every group).
  On the bad days the SMC part (-$865) and fail-sells (-$916 all) lose most; hours 16, 08, 05, 07.
  Live-usable filters (H1/M15 ADX at entry, today's range so far, yesterday's trend): no bucket loses in both years ->
  chop can't be seen in advance with these. Hours 08 and 18 lose in both years: skipping them -> 2026 +$7,376
  (min $771, worst week -$322 vs -$449) / 2025 +$2,440 (min $291).
- SMALL ACCOUNT (`research/owner_small_account.py`: parts on/off, pyramid on/off, max trades open, day stop -$40;
  min balance = biggest drop with open trades). Full mix (skip 08/18): 2026 +$7,376 min $771 worst day -$246.
  Every single part alone already needs $88-$530. Best small options (2026 / 2025 Jan-Jul):
  all parts, no pyramid, 1 trade at a time: +$2,913 (min $290, worst day -$94) / +$922 (min $178).
  core (main, acB, acE, FVG M15, main 32/68, main M2, failC), no pyramid, 1 at a time: +$2,244 (min $258) / +$660 (min $97).
  small (main, acB, FVG M15, main 32/68), no pyramid, 1 at a time, day stop -$40: +$2,090 (min $183, safe $275, worst day
  -$55, 77 red / 119 green days) / +$363 (min $131).
  Smaller main stop ($15-20) does not lower the min balance below ~$180. The drop comes from RUNS of losing days, not
  one day. Safe at $200 / $100 is not reached with these at 0.01.

## OWNER CHOICE (1 Dec 2026): KEEP THE FULL MIX (no cutting) = the base for further work
A-F big_mix + pyramid at +$15 + order block M5 + FVG M15 (new trades only) + skip entry hours 08 and 18.
2026 +$7,376 at 0.01 (min balance $771, safe ~$1,160, worst day -$246, 136 green / 96 red days, avg green +$97 / red -$61).
2025 Jan-Jul +$2,440 (min $291). Trade lists: rebuild with owner_af_more_engines.big_mix + owner_smc (see 'parts' build).
- LOOK-AHEAD FIX (1 Dec, before building the EA): `choch` only used setups that LATER had an 'after F' entry (future
  info). New `owner_af_ideas.choch_all` scans every valid structure; engines use it now. Full mix (skip 08/18):
  2026 +$6,773 (was +$7,376; min $695, worst day -$261) / 2025 +$2,038 (min $319).
  Part "main M2" now LOSES in both years (-$34 / -$189) -> drop it: 2026 +$6,807 (min $718), 2025 +$2,227 (min $303).
  Also: `add_new` drops a trade if ANY mix trade is within +-10 min (also later ones = tiny look-ahead); the EA will
  only look back 10 min.
- MT5 v1.00 Oct 2026: -$760 vs Python +$156. Fixes in EA v1.01 (copies, pyramid gap). Python sim now has add_slip and
  fills the pyramid at the candle open when it gapped past +15: 2026 +$6,256 (min $748), Oct +$127; no pyramid +$4,539.
- LESS LOSS (owner 1 Dec: "reduce losses, more wins before mixing"). Per part, hours that LOST in BOTH 2026 and 2025
  (real pyramid fills): main 8,17,18 | main38 1,4,18 | mainC0 4,17 | main32 2,17 | failC 2,9,20,23 | failC38 5,17,19 |
  acB 8 | acE 4 | OB M5 11,17,18 | FVG M15 5,6. Skipping them: 2026 +$6,256 -> +$7,719 (min $748 -> $662, losses
  -$18,748 -> -$16,013, red days 99 -> 96); 2025 +$2,117 -> +$2,836 (min $316 -> $236, red days 84 -> 75, win 30 -> 33%).
  EA v1.02 has these hours. Order-block filters (H1/M15 trend, risk >= $5) did NOT help (2025 worse).
- $200 ACCOUNT (max drop $80 at 0.01) search (`research/owner_tiny.py`, owner_small_account.serial/dd1): all parts with
  stops capped at $12/$15, one trade at a time, per-part bad hours, day stop. Best set that stays <= $80 drop in BOTH
  years: fail-sell 32/68 + 38/62 (stop $12): 2026 +$170 (73 trades, drop $74) / 2025 +$79 (drop $47) = ~$3.5/week.
  Normal stops: main 32/68 alone 2026 +$201 (drop $70) / 2025 +$78. => a $200 account with a 40% max drop makes only
  ~$150-200 a year with this strategy.
- OWNER RULE BACK (2 Dec): "if RSI is not met at B, it continues to F and comes back up at B" = buy stop at B after F
  (a close under B). Main engine alone: owner rule 2026 +$1,453 (73%, min $163) / 2025 +$185 vs CHoCH +$1,061 (min $302)
  / +$61 (after the look-ahead fix CHoCH is worse). Full mix with the owner rule (real pyramid fills, per-part hours):
  2026 +$8,293 (min $608, worst day -$246, 141 green / 91 red days, ALL 11 months green: +1060 +532 +814 +748 +431
  +1350 +415 +146 +682 +993 +1124) / 2025 +$2,778 (min $243, worst day -$106, all 7 months green). EA v1.03.
- 3 GREEN ABOVE MA10 AT B, stop just under the 3 candles (owner 2 Dec, `research/owner_af_3green.py`; repeats allowed):
  stops are tiny (avg $4.3 in 2026, $2.3 in 2025) -> many stop-outs (win 14-30%). Best: with the RSI<=30 condition,
  trail 15: 2026 +$503 (707 trades, min $287) / 2025 -$68; trail 10: +$260 / +$119. Current main (at B / F->B, stop $30)
  2026 +$1,453 (min $163) / 2025 +$185 is clearly better. Not used.
- 3 GREEN ABOVE MA10 FIRST, then buy at that close, stop $30 / trail 15 (owner 2 Dec; G.entries(need_rsi=True,
  cap=1e9) with stop=NaN). NOVEMBER 2026 only (main engine): +$133 (15 trades, 87% win, min $59) vs current rule +$53
  (18 trades, 72%, min $110). The 3 greens skipped 3 of the 5 -$30 losers (17, 18, 19 Nov). Next: more months.
- FULL MIX, NOVEMBER 2026 only (`research/owner_af_mix3g.py`, pyramid real fills, per-part hours):
  current (main at B / F->B): +$1,177 (165 trades, 36% win, min $117, worst day -$54, 3 red days)
  3 greens first on ALL main parts: +$965 (min $152, 5 red days) - main better, the 38/62, C>=0, 32/68 parts worse
  3 greens first on MAIN (35/65) ONLY: +$1,315 (169 trades, 38% win, min $125, worst day -$60, 3 red / 15 green days;
  weeks +468 +202 +512 +133). Best in November.
- NOVEMBER add-ons to the "3 greens on main only" mix (+$1,315, min $125) (`research/owner_fib.py`, owner_smc kind='fib'):
  Fibonacci on the A-F shape (limit at 0.5 / 0.618 / 0.705 of C->E, stop under C): alone -$30..-$79, mix down to
  +$1,189..+$1,281 | Fib 0.618 of the BOS leg M5 / M15: mix +$1,338 / +$1,345 (min $161 / $191) | LIQUIDITY SWEEP M5:
  alone +$154, 85 new trades +$183 -> mix +$1,498 (min $159, worst day -$91) | sweep M15 -$170 | supply-demand M5 ~0 |
  order block M15 +$30 new (min $167). Best add in November = sweep M5 (in the full years before: 2026 ~+$10, 2025 +$396).
- NOVEMBER chosen mix (3g main + all parts + sweep M5): +$1,555, min $159, worst day -$91. Max drop 16-17 Nov.
  Owner: cut the bad hours of November. Skip hours that lost in Nov overall (01, 05, 17, 19): +$1,617, min $128,
  worst day -$49, 14 green / 4 red. Skip each part's losing hours in Nov: +$2,166, min $94, worst day -$12, 17 green /
  1 red - BUT picked by looking at November itself (in-sample); must be checked on other months.
- MAY 2026 check of the November choices: chosen mix (3g main + sweep M5) May +$461 (292 trades, 13.9/day, min balance
  $848, worst day -$149, 11 green / 11 red). With November's per-part bad hours cut: +$177 (188 trades, 9/day, min $479,
  worst day -$108, 9 green / 12 red). => the November hour cuts do NOT carry over to May (in-sample picks). Sweep M5 lost
  -$167 in May, A-C break B -$75, fail-sell -$40; main C>=0 +$286.
- WALK-FORWARD hour cuts (`research/owner_walkforward.py`; each 2026 month cut only with data before it: 2025 Jan-Jul +
  earlier 2026 months; chosen mix 3g main + sweep M5, NO fixed hour cuts):
  no cuts: +$7,971 (4,020 trades, min $1,243, worst day -$339, 122 green / 110 red)
  cut hours (all parts) that lost: +$6,838 (min $1,177) | cut part+hour < -$30: +$6,369 (min $812, worst -$296) |
  < $0: +$4,990 (min $906) | < -$60: +$7,009 (min $893, worst -$294, 122/110).
  => honest hour cuts LOWER the needed balance by ~30% but also cut profit; they do not add profit. The fixed in-sample
  cuts (v1.02, min ~$608) look better than reality.
- "3G-F" RULE (owner 2 Dec, `research/owner_af_3green2.py`, main shapes only, NOVEMBER 2026, no mixes): RSI <= 30 first,
  then at B 3 green above MA10 -> buy, stop $1 under the lowest low since E (F or deeper); stopped -> back at B + 3 green
  -> buy again; a win ends the shape. Trail 15 after +15.
  cancel at C: 12 trades, 58% win, +$72, min balance $36, stops avg $14 (max $21).
  no C cancel: 17 trades, 71% win, +$146, min balance $32, stops avg $24 (max $76).
  Re-entries after a stop worked (19 Nov -13.79 then +35.75; 20 Nov -13.52 then +25.03).
- 3G-F with a MAX STOP (Nov 2026, keep-going version): none / $40: +$146 (min $32) | $30: +$124 | $25: +$134 (min $28) |
  $20: +$163 (19 trades, 68%, min $34) | $15: +$157 (21 trades, min $40). Best in Nov = max stop $20.
- 3G-F in MAY 2026 (main only, no mixes): no cap -$154 (33 trades, 33% win, min $261) | cap $30 -$139 | $25 -$130 |
  $20 -$66 (39 trades, 38% win, min $209) | $15 -$143. Current rule (B / F->B, stop $30) May +$167 (31 trades, 68%,
  min $163). Bad days 13 May (5 losses) and 25 May (4 losses in a row). 3G-F fits November, not May.
- MAY PROBLEM of 3G-F (cap $20): 3rd/4th re-buys on the same shape lost (-$58) and entries more than 3-8 h after E lost
  (-$94); first tries +$23. Limits (G2.run(tries, hours)) MAY / NOV: none -$66 / +$163 | 2 tries -$4 / +$163 |
  2 tries + 8 h +$42 (min $118) / +$106 | 1 try + 8 h +$89 (min $100) / +$81 | <=2 tries + 3 h +$29 (min $50) / +$114 (min $34).
- MIX with the 3G-F main (2 tries, 3 h, cap $20) (`owner_af_mix3g.mix_gf`), MAY / NOV 2026:
  + extra lot + sweep M5: +$425 (min $634) / +$1,337 (min $172)
  + extra lot, no sweep: +$585 (min $468, worst day -$119, 11 green / 11 red) / +$1,136 (min $129, 15 green / 3 red)
  no extra lot, no sweep: +$336 (min $336) / +$767 (min $93).
  May parts (extra lot, no sweep): main C>=0 +259, main 38/62 +197, acE +76, ob +55, 3G-F main +46; acB -37, FVG -25.
  Sweep M5 hurts May (-$160) -> leave it out.
- $20 STOP ON ALL PARTS (May / Nov, mix_gf no sweep): with extra lot +$585 (min $521) / +$1,066 (min $200); no extra lot
  +$388 (min $324) / +$715 (min $117). Capping stops alone does NOT lower the min balance: the drop comes from MANY
  trades open together. ONE TRADE AT A TIME + $20 stops + no extra lot: May +$241 (139 trades, min $107, worst day -$58,
  13 green / 9 red) / Nov +$427 (114 trades, min $53, worst day -$37, 15/3). Max 2 open: +$298 (min $264) / +$637 (min $97).
- DROP LOSING PARTS (mix_gf, extra lot, no sweep). Full years (v1.03 lists): every part is positive in 2026 AND 2025.
  May+Nov together: acB -$26, failC 38/62 -$3 (only negatives). Dropping acB + failC 38/62: May +$598 (min $367, worst
  -$104) / Nov +$1,153 (min $129) vs all parts +$585 (min $468) / +$1,136. Also dropping failC 32/68 + main 32/68:
  May +$638 (min $300) / Nov +$1,028 (min $121).
- BALANCE vs PROFIT (owner: cater for $100 accounts). 3G-F main + up to 3 other parts, no extra lot, May + Nov 2026:
  3G-F alone: +$29 / +$114 (min $50 / $34).
  $100 ACCOUNT (min <= $67): 3G-F + main 32/68 + fail-sell 32/68 + FVG M15, ONE TRADE AT A TIME: +$69 / +$282, min $50
  (safe $75), total +$351.
  $150 (min <= $100): 3G-F + A-C break E + main C>=0 + FVG M15 (all open): +$244 / +$343, min $91 (safe $137), +$587.
  $225 (min <= $150): 3G-F + main 38/62 + OB M5 + FVG M15: +$201 / +$568, min $147 (safe $220), +$769.
  Full mix (extra lot, no sweep): +$585 / +$1,136, min $468 (safe $702).
- OWNER NAMES (2 Dec): MIN = 3G-F + main 32/68 + fail-sell 32/68 + FVG M15, one trade at a time, no extra lot
  (May +$69 / Nov +$282, min $50, safe $75). MAX = full mix with the 3G-F main, extra lot, no sweep
  (May +$585 / Nov +$1,136, min $468, safe $702).
- JUNE 2026: MIN +$66 (32 trades, min $101 = safe $152, worst day -$65, 7 green / 11 red); MAX +$1,169 (207 trades,
  min $291 = safe $437, worst day -$154, 17 green / 6 red). 3G-F main alone only 6 trades (+$3). MIN parts: main 32/68
  +45, fail-sell 32/68 +17, 3G-F +16, FVG -12. MAX best parts: OB M5 +417, main 38/62 +256, main C>=0 +160, failC +145.
- MIN / MAX JAN-NOV 2026 (0.01): MIN +$774 (354 trades, min $164 = safe $246, worst day -$81, worst week -$128,
  93 green / 86 red days, 28 of 47 green weeks; months +133 +38 -26 +25 +69 +66 +133 +71 +9 -27 +282).
  MAX +$7,632 (2,299 trades, min $613 = safe $920, worst day -$291, worst week -$275, 138 green / 94 red, 34 of 47
  green weeks; ALL 11 months green: +917 +345 +666 +699 +585 +1169 +581 +304 +472 +758 +1136).
- $100 LADDER (`research/owner_af_ladder.py`, lot 0.01 always): MIN under $300 (1 trade at a time), +main 38/62 & C>=0
  at $300, +fail-sells & A-C breaks at $500, +OB M5 at $700, +extra lot at $1,000. 2026 from $100 on 5 Jan -> $3,460
  (lowest $66). Starts on the 1st of each month: Jan $3,460, Feb-May ~$2,975-2,980, Jun $541, Jul $529, Aug $523,
  Sep BLOWN, Oct BLOWN, Nov (to 25th) $384 -> 9 of 11 starts survive. Sep/Oct: MIN lost ~$100 before growing.
- $100 FRESH EACH MONTH (ladder, one month each): Jan $233, Feb $138, Mar $74, Apr $125, May $169, Jun $166, Jul $233,
  Aug $171, Sep $109 (low $16), Oct BLOWN, Nov $384. 9 of 11 months end above $100; 1 blown, 1 down to $74.
- $200 FRESH EACH MONTH (ladder): Jan $394, Feb $238, Mar $174, Apr $225, May $269, Jun $266, Jul $365, Aug $241,
  Sep $209, Oct $173 (low $80), Nov $540. 0 blown, 9 of 11 in profit, total +$894 (~$3.85/day).
- $200 fresh each month, daily results: green 97 days avg +$23.51, red 88 avg -$15.76, worst -$81. Day rules
  (owner_af_ladder.run day_stop / day_losses): stop after -$15 closed: total +$860 (red avg -$15.16, worst -$48) |
  after 1 losing trade: +$517 (red avg -$9.79, worst -$30, lowest $121) | after 2 losses: +$632 (red -$13.18).
- CLIENT JOINS WITH $100 ON ANY DAY (owner_af_ladder.all_starts, 232 start days to 25 Nov): ladder now: 16% blown,
  80% end above $100, median end $548. Stop the day after 1 losing trade while under $300: 2% blown (starts 10-13 Aug,
  19 Oct), 97% end above $100, median $383. The killers are single -$30 stops (fail-sell 32/68, main 32/68) on a
  ~$40-70 balance -> next: cap small-account stops at $15 / $10.
- NEW $100 LADDER (STAGES updated): under $300 = 3G-F + FVG M15 + main 32/68 (fail-sell 32/68 at $300) + stop the day
  after 1 losing trade. 232 start days: 0 blown, 100% end above $100, median end $470 (Jan starts ~$3,800, Feb-May ~$540,
  later starts $240-470). BUT some starts dip very low (lowest $2 for a March start, $11-29 others) - a broker
  stop-out (~$9 equity at 0.01 gold) could close them. Capping stops at $15/$10 made it WORSE (more stop-outs).

## $100 client dip fix (2 Dec 2026, `research/owner_af_ladder2.py`)
Owner: a $100 start must not lose $98 before it grows. All 232 start days of 2026, 0.01:
- Old ladder (3G-F + FVG + main 32/68 under $300, stop day after 1 loss): lowest $2, 68 starts dip under $50, median end $470.
- FVG M15 ONLY until $150, then 3G-F + main 32/68 (rest of ladder unchanged): lowest $21, 36 under $50, 0 blown, median end $374.
- Tried and worse/no help: risk cap % of balance, shadow (trade only after a win), week stop $20/$30, day stop $15, floor $80, 2 losses/day.
- Limit: FVG itself has losing stretches (Feb, Aug), so a $100 start at 0.01 can still dip to ~$21. Safe start ~$120-$150.

## Fix losing months of a fresh $100 (2 Dec 2026, `research/owner_small_fvg.py` + `owner_af_ladder2.py`)
New FVG M15: trade only WITH the M15 EMA200 trend, trail $10 after +$10 (was: both sides, trail $15 after +$15).
Picked because it helped in BOTH years (FVG alone: 2026 +$328 -> +$369, 2025 +$214 -> +$192 but red months smaller).
Under $150: new FVG only, NO day rule (the 1-loss day rule hurt the new FVG). From $150 the ladder is unchanged.
Fresh $100 each month 2026: before +$388, 4 months < $100, lowest $46 -> after +$614, 2 months < $100 (Mar $99, Oct $87), lowest $61.
All 232 start days: 0 blown, lowest $26, 24 dip under $50 (was 36), median end $546 (was $374).

## Fix October (2 Dec 2026)
FVG under $150 also needs the H4 EMA50 trend (on top of M15 EMA200). FVG alone: 2026 +$369 -> +$308, 2025 +$192 -> +$220.
Fresh $100 each month 2026: Oct $87 -> $105; months < $100 still 2 (Feb $92, May $97); total +$614 -> +$458.
All 232 start days: lowest $26 -> $39, dips under $50 24 -> 11, median end $546 -> $407, 0 blown.
Tried, no help for Oct: gap size >= $5/$7, ADX filters, H1 EMA50, M5 EMA200, adding 3G-F or 32/68 under $150, ladder step at $120.

## Daily trades for $100 clients (2 Dec 2026, `research/owner_daily.py`)
Owner: 1-5 trades EVERY day (win 3, lose 1, ~$10 each). Tested FVG M5/M15, order block M5, sweep M5, EMA20 pullback M5/M15,
all with the trend (M15 EMA200 + H4 EMA50), targets/stops $5-$20, one trade at a time, 2026 AND 2025.
- Win rate just follows the target/stop size (1:1 -> 50%, stop 2x target -> 67%): no real edge on small fixed targets.
- Best: EMA20 pullback M15, stop $15, trail $15 after +$15: 2026 +$911 (3.8 trades/day, trades on 97% of days), 2025 +$300.
  M5 version: 2026 +$897 (5.9/day), 2025 +$412.
- Fresh $100 each month: M15 version goes BELOW $0 in 2026 Feb/Mar/Jun/Sep (lowest -$133); M5 version lowest -$373. Not usable at $100.
- Small stops $5-$7: 6-16 trades/day but losing or still below $0.
Verdict: daily trading at 0.01 needs roughly $350+ (M15 pullback). Not added.

## Daily engine v2: Pullback M15 + stop $10, break-even at +$5, day stop -$20 (2 Dec 2026)
$100 fresh each month: May $382 (low $83), Jun $323 (low $49), Nov $218 (low $45), Oct $79 (low -$15, FAILED).
WHY October failed: a quiet month with a weak trend. Day range $58 (other months $100-$130), M15 ATR $6.8 (vs $8-$9),
price only $37 from the H4 EMA50 (vs $63-$109). Across May/Jun/Oct/Nov the trades with price < $38 from the H4 EMA50 lost -$81, the rest won.
Filter "price at least $40 from the H4 EMA50 in the trade direction": May $362 (low $93), Jun $333 (low $75), Oct $180 (low $86),
Nov $130 (low $62); 45-87 trades a month. Must still be checked on the other months and 2025 (the $40 was picked looking at these 4).

## A-B-C, buy at D without E (3 Dec 2026, `research/owner_abcd.py`), November 2026 at 0.01
Rule as given (RSI 35/65, C >= $3 under A, buy stop at line B, stop $1 under C max $20): trail $15 -10 (34 trades, 50% win), target $10 +$29.
Stricter RSI 30/70: trail $15 +$102 (22 trades, 64% win, min bal $51); RSI 32/68 + target $10 +$101 (28 trades, 79% win).
Waiting for E (3G-F) in November: +$163. Not better yet; only one month (many variants tried = over-fit risk).

## A-B-C-D-E-F-G, break a low from G, buy back at that low (3 Dec 2026, `research/owner_abcdefg.py`), Nov 2026, 0.01
Buy whenever RSI >= 68 comes after the return (often $7-$26 above the line): 35 trades, -$60. Wrong: owner buys AT the line.
Buy only on the FIRST return to line L, closing within $5 of it with RSI >= 68 (near=5): 8 trades, 75% win, +$74 (trail $15), min bal $28.
Within $3: 7 trades, +$69. Few trades; must be checked on May next.

## Owner's drawing (3 Dec 2026): sweep a low from F, RSI <= 30 (G), back at the swept line -> buy when RSI >= 70
`research/owner_abcdefg.py` entries2. A low, B high, C low, D high > B, E low, F high > D; line = any low swept on the way down
from F; buy at the first RSI >= 70 after price is back at the line (inside or above). Stop $1 under G max $20. Nov 2026, 0.01:
- A-F swings RSI 45/55: 73 entries (58 taken one at a time), trail $15: +$217, 59% win, min bal $130. Target $10: +$98.
- RSI 40/60: 57 entries, +$103. RSI 35/65: 40 entries, -$27 (big swings = fewer, weaker).
Improvement (owner: "73 entries cannot make $217"): `filtered()` = sweep >= $3 + price >= $40 from the H4 EMA50 + stop max $15 + target $40.
Picked on Nov/May/Jun/Oct, then checked on Jul/Sep (fresh). At 0.01, base (all entries, trail $15) -> improved:
Nov +$217 (58t) -> +$334 (18t); May -$4 -> +$168; Jun +$237 -> +$218; Oct -$66 -> +$17; FRESH Jul +$152 -> -$17 (9t); Sep +$72 -> -$59 (20t, 20% win).
6 months: base +$608 / 368 trades ($1.7 a trade) -> improved +$661 / 107 trades ($6.2 a trade). Fresh months lost: partly over-fit.

## January only (3 Dec 2026, owner: one month at a time)
Drawing rule as given (entries2, swings 45/55, RSI 70, stop under G max $20, trail $15): 92 entries, 59 trades, 49% win, -$34.
SHORT pattern (entries3: any swing high F, sweep a low from the 4 h before F, RSI <= 30, back at the swept price, buy at RSI >= 70,
stop $10, trail $15): 169 entries, 121 trades, 35% win, avg win $18.4 / loss $9.8, -$7, min bal $204.
Entries on average $11 past the line; only those within $3 of the line: 21 trades, -$139.
Re-entry rule (chains): after a stop, no RSI 30 again -> buy back at the line; RSI 30 again -> pattern repeats (back at line, RSI 70).
January: 130 trades, 39% win, +$137 (avg win $18.1 / loss $10.0), min bal $141. 1st entries 68 -> +$187; re-entries 62 -> -$50.
Cut the losers (January): January was an up-trend, sells lost (-$332). Trade only WITH the H4 EMA50 trend (chains(trend='h4')):
130 trades +$137 (79 losers -$788) -> 91 trades +$416, 48% win (47 losers -$465), first +$220, re-entries +$196, min bal $73.
M15 trend: +$302; both: +$337. Other splits (ADX, hour, distance) too weak to trust.
Fewer losing trades (January, H4 trend): stop to break-even at +$8 then trail $15 (ex=dict(sl=30, trail=15, arm=8)):
89 trades = 30 wins / 30 break-even / 29 losses, +$407 (vs 43 wins / 46 losses, +$416), min bal $49 (vs $73).
Half at +$10 + BE: 53 wins / 36 losses, +$284. Target $10: 55 / 39, +$151. BE at +$5: 19 losses but +$232.

## Buy back at E (4 Dec 2026, `research/owner_af_buyE.py`)
Owner charts 1 Dec (RSI 32/68): E high RSI>=68 -> pull back F RSI<=32 -> BUY when price is back at E (sell = mirror).
Stop $1 beyond F (max $20), trail $15, 0.01, 2026: full A-F 0.9/day +$1,083; no C<A 2.4/day +$1,235;
SIMPLE E-F-E (owner's choice) 4.6/day +$1,591 (402 wins +$6,840 / 319 losses -$5,249, min bal $208, Oct -$7 only red).
Fixed $10 stop: +$676, 40% win (rejected). Owner: no loss-cutting filters (= trading the future). Not in an EA.
Owner option 2 (E must take out the previous high, then buy back at E; `second=True`): 2.4/day, 2026 +$1,235 (262 wins +$4,530 / 193 losses -$3,295, min bal $209, Jul & Oct red). Option 1 (any high) stays best: +$1,591.
M5 version (tf=5, higher highs/lower lows, RSI 32/68, stop under F max $20, trail $15): only 0.3 setups/day, 2026 +$161 (69 trades, 58% win, losses mostly the $20 cap, 5 red months). M1 stays better.
M5 re-check with owner chart 3 Dec (sell at 3726.28 after pull back RSI>=68): 'higher high' vs last price pivot (piv=3) = same as no HH rule: 0.57/day, 2026 +$349 (cap $30: +$559). Owner's chart itself shows 1 setup in ~19 h, so M5 is rare by nature.
Owner M5 charts 2-3 Dec: highs RSI>=68 making higher highs, pull back with ANY RSI (~37), buy at break of the last high. `entries_piv` (price pivot 3 bars, RSI>=68 at the high, higher high; stop under pull back max $20, trail $15): M5 5.9 setups/day, 2026 +$1,572 (838 trades, 53% win, min bal $339, Apr -$13 / Oct -$156 red). piv5 +$1,157; M1 piv5 27/day +$1,204 (min $579).
Owner 4 Dec (charts 6 Nov A/B): RSI extreme -> small higher highs on M5 (pivot 2) -> change of character (M5 close above the highest small high since the low) -> buy; sell mirror. `entries_choch`: finds both 6 Nov trades (buy 09:55 @4054.8, sell 13:00 @4064.3). 2026 at 0.01: 2.9/day, trail $15 +$32 (min bal $530), trail $40 +$272 (min $608); 1 higher high: -$658 / +$691 (min ~$1,050). Weak.

## Box structure (owner drawing 5 Dec, `research/owner_box.py`)
A low, B high, C higher low, D higher high, E pull back into box [C..B] = buy, stop under C (cap $25). M5 zigzag pivots.
October 2026 at 0.01, 5 entry ways (touch B, middle of box, M5 green close, M1 RSI<=32 then >50, M1 CHoCH), piv 3/5/8, trail 15/40:
all about break-even (-$312 to +$206). Best: piv 5 + RSI M1 + trail 40 = +$206 (23 trades, min $98); middle of box piv 8 trail 40 +$95.
Box 2026 (trail $40): piv5 RSI $256 (min $830, Oct best was luck); piv8 middle $793 (min $295); piv3 RSI $1,334 (min $602, 4 red months); piv8 RSI $219. All weaker than M5 structure ($2,037).
Box breakD (owner 5 Dec: after E pull back, buy stop at D, target $10), October 2026 at 0.01: -$117 to +$10 for all swing sizes / stops (win 35-61%, losses bigger than the $10 wins).
Box breakD 2026 (stop under C): best medium swings (piv 5) + TP $20 = +$910 (435 trades, 56% win, min $259, red Feb -$2 / Jul -$88). TP $40 (October's best) only +$109 to +$300 over the year. Small swings trail 40 +$1,001 but min $743.

## Rally-Base-Rally (owner 5 Dec, `owner_box.entries_rbr`)
Zone = base low C .. high of the base M5 candle; rally C->D >= 2x (B-C); buy first return to zone, stop $1 under C (cap $25).
March 2026 (worst month) at 0.01: zone top -$69 to -$250; middle of zone -$100 to +$58; RSI turn -$197 to $0. Win only 8-31% (stop under C too close). Weak.
RBR retry-until-win (owner: re-enter the zone after each stop, max 5 tries / 24 h, small stop, bigger TP; `rbr_retry`), March 2026: stop $3/$5/$8 x TP $20/30/40 = -$339 to +$15; win 4-28%. Small stops get hit by noise.
Search for genuine entries (5 Dec): RBR + trend filter (H1 EMA50 / H4 EMA50 / M15 EMA200), 2026: best +$571 (no filter, trail 40, min $328); filters give +$41 to +$510, win only 10-21%. Trend filter on M5 structure: +$1,700 to +$1,772 (vs +$2,037 without). BEST STAYS: M5 structure (entries_piv tf=5 piv=3, trail $40): 2026 +$2,037, min $321, 1 red month.

## Supply & demand zones (owner book pages, 5 Dec; `research/owner_snd.py`)
Base before a BOS rally = zone (base low .. base candle high); buy first return (limit at zone top), stop $0.5 under base, target 1:3. 'full' = zone on the old high B.
2026 at 0.01, all zones: M5 -$53, M15 +$164, M30 +$329, H1 -$400, H4 +$436 (only 18 trades), MIX -$384. 'full' zones: -$325 to +$106. Win 22-27% at 1:3 = break-even (no edge). March: -$343 to +$291.
SnD March 2026, stop/target grid (sl under zone / $5 / $10 / $15 x TP 1:1,1:2,1:3,$10,$20,$40): M30 best (stop under zone +$120..+$312 every TP; stop $15 TP $30 +$415); M15 mostly red (-$196..+$51); H1 small (-$62..+$73).
SnD M30 March break-even test: stop under zone 1:3 = $291 without BE, $291 BE at +1R (min bal $90 -> $54), $181 at +0.5R; $15/1:2 = $415 -> $235 / $205 with BE.
SnD M30 March search (192 settings: pivot 2/3/5, wick/body zone, top/mid entry, all/full, stop zone/$15, 1:2/1:3, BE): best = pivot 3, wick zone, MIDDLE entry, all zones, stop $15, TP 1:2 ($30), BE at +1R: +$430 (45 trades, 51% win, min $52). Median of all settings only +$40 -> must check other months.
SnD March-best settings on OCTOBER 2026 (M30): #1 mid/$15/$30/BE +$11 (43 t, 28% win); #2 top/$15/$30 +$101 (min $157); #3 mid no BE +$11; zone stop 1:3 BE -$73. March edge mostly gone.
SnD October 2026 grid (M30): top entry -$178..+$101 (best $15 stop / $30 TP); middle entry -$66..+$156 (best $20 stop / $20 TP). No setting good in both March and October except top $15/$30 (+$415 / +$101).
SnD top/$15/$30 M30 on JANUARY 2026: +$71 (40 trades, 38% win, min $121). March +$415, Oct +$101, Jan +$71.
SnD top/$15/$30 M30 MAY 2026: +$56 (44 trades, 36% win, min $93).
SnD top/$15/$30 M30 FULL 2026: +$644 (464 trades, 37% win, min $257, red Apr/Jul/Aug/Nov). Far below the $24k rule and below M5 structure (+$2,037).
MIX main bot + M5 structure (2026, 0.01, closed trades): main $13,022 (drop $673, worst day -$509, Jan red) + M5 $2,037 = $15,058, drop $670, worst day -$412, 0 red months (Jan -$36 -> +$760). Adds $2,037 < $24k rule.
Lot plan (InpLotPer 500, capped 1.00 lot), closed trades 2026: $300 start main ALONE falls to -$43 in Jan (blown) vs MIX low $147, Jan $895, Feb $9,533; $1,000 start: main Jan $488 (low $364) vs mix Jan $1,930 (low $742). Year-end numbers (~$0.9-1.2M) unrealistic (compounding).
