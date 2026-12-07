# Castimofx Sweep EA (`CastimofxSweep.mq5`)

The MT5 bot for the chosen strategy **C+3m+MZ+FE** (see `research/SWEEP_RESULTS.md`).

## Install
1. MT5 -> File -> Open Data Folder -> `MQL5/Experts` -> copy `CastimofxSweep.mq5` there.
2. Open MetaEditor (F4), open the file, press **Compile** (F7). Send any errors to Claude.
3. In MT5, open an **XAUUSDb** chart (any timeframe). The bot always works on M1 bars.
   Open an M1 chart once so MT5 downloads at least 31 days of M1 history.
4. Drag **CastimofxSweep** from the Navigator onto the chart, tick **Allow Algo Trading**,
   set the **Inputs**, press OK. The Experts tab shows "replayed ... M1 bars ... Live."

## Inputs
Everything is automatic. The only choice is the **account type**.
| Input | Meaning |
|---|---|
| Account type | **Normal** (default) or **Prop** |
| Prop start balance | Prop only. The lot is set automatically: 0.07 per $100,000 |
| Prop daily stop % / max drawdown stop % | Prop only: closes everything and stops for the day at the daily %, stops completely at the drawdown % |
| Magic number | Change it only if you run several copies on one account |
| History replayed | Days of M1 the bot replays at start (31) |
| Trading on | false = the bot only logs signals (good for a first check) |

Normal accounts: lot is automatic, with no maximum. Small-account modes below $1,000, then the lot grows with the
balance but more slowly on big accounts (less risk on money already made); half lot after 3 losses in a row.
| Balance | Lot |
|---|---|
| $1,000 - $3,999 | 0.01 |
| $4,000 / $6,000 / $10,000 | 0.02 / 0.03 / 0.05 |
| $30,000 / $50,000 | 0.10 / 0.15 |
| $100,000 / $250,000 / $500,000 | 0.21 / 0.40 / 0.71 |

## Account modes (Auto lot mode, normal account)
| Balance | Trades taken | Max open | Stop cap |
|---|---|---|---|
| below $200 | main, E-A zone, 3-micro after those, MZ | 1 | $10 |
| $200-399 | same | 1 | $15 |
| $400-999 | main + E-A zone (no stacked copies) | - | - |
| $1,000+ | everything (main, E-A, F-E, 3-micro, MZ) | - | - |
The bot keeps trading on any balance; it only skips a trade when the free margin is too small.

## How it trades
- Main, zone and zone re-entry trades use **pending stop orders** at the level (H) while the setup is armed;
  they are refreshed every minute and removed when the setup ends or a filter blocks it.
- 3-micro re-entries and MZ trades are **market orders** right after the signal candle closes.
- Filters: RSI 14 on the right side of 50, no new trades at 15:00 and 23:00 server time, no trades when the
  last hour is tight (< 0.6x normal) or when ADX(14) on M15 is between 25 and 35.
- A new main trade closes an open main trade in the other direction.
- Flip: when a main or zone trade hits its stop, the bot trades the other way at once (stop = half the stopped
  trade's risk, target = 1.5x that stop). **Switched OFF in v1.13** (flips lost in both EA tester runs);
  the code stays, set `FLIPS_ON = true` to bring them back.

## Differences from the Python backtest (expected small)
- The backtest ran several main-trade tracks in parallel (one per target size); the EA runs one main track.
- Filters for pending orders are checked on the last closed bar (the backtest used the trigger bar's close).
- Real fills, spread and slippage differ from bar-based fills.
Run it on **demo** first and compare with the backtest before real money.

## v1.29 (29 Nov 2026): ladder one by one - small legs always, $200 +Robust+, $300 +normal legs, $400 +3-green, $500 +chain (full). InpAllAt300=true = v1.28 way.

## v1.28 owner profile (29 Nov 2026)
- `CastimofxSweep_100.set`: live profile for any broker ($100 and up): ladder ON (below $300 small legs only, from $300 all
  modes; small legs always run), lot plan 0.01 < $500, 0.02 $500-$1,499, 0.03 at $1,500, +0.01 per $500 (InpFixedLot = 0),
  broker clock auto (InpBrokerUTC = -99).
- `CastimofxSweep_tester_HF.set`: same for the Strategy Tester on HF Markets (InpBrokerUTC = 2; the tester cannot detect it).
  Other brokers in the tester: set InpBrokerUTC to their winter offset (Exness 0 with InpBrokerDST false).
- The tester and the chart REMEMBER the last inputs you used. A fixed lot (InpFixedLot = 0.01) stays until you change it
  back to 0 or load one of these .set files.
- Any broker: symbol suffix is automatic (the EA trades the chart symbol), filling mode and lot step come from the broker,
  pending orders and stops respect the broker's minimum distance, and there is no minimum balance (margin is the only limit).

## CastimofxAF.mq5 (1 Dec 2026) - owner's A-F strategy, SEPARATE EA
Full mix of `research/OWNER_LEVELS_NOTES.md` (bottom): 4 MAIN engines (swings 35/65, 38/62, 32/68, C>=0), 3 FAIL sells
(break of C), AC-B / AC-E, order block M5, FVG M15, pyramid at +$15, no new trades 12-15 / 08 / 18 (HF time), MAIN
pause after 3 losses a day. Magic 730100 + engine (0-10), pyramid lots +100. Python 2026 at 0.01: +$6,807 (min $718).
Test: Strategy Tester, XAUUSD (any suffix), any chart timeframe (logic uses M1), 2026.01.01-2026.11.25, $1,000,
InpFixedLot 0.01, "Every tick based on real ticks". Positions opened before a restart are not trailed.

## v1.32 MIX (6 Dec 2026)
- New engine: **M5 structure** (magic +5), trades from any balance. M5 pivot high (3 bars each side) with M5 RSI >= 68 that is a higher high -> buy stop back at that high; stop $1 under the pull back low (max $20); from +$40 break-even + trail $40; one at a time; 8 h per setup. Sells mirror (RSI <= 32, lower low).
- `InpLadderB` (default on): M5 structure + normal legs from any balance; + 3-green + chain at $250; + main at $300.
- Prop: day/max stop keep closing on every tick until flat; the day-start equity is saved, so a restart during the day does not forget the loss.
- Profiles: `CastimofxMix_REAL.set (EA CastimofxMix_REAL.mq5)` (real account), `CastimofxMix_PROP_CHALLENGE.set + _FUNDED.set (EA CastimofxMix_PROP.mq5)` (prop $10K challenge: fixed 0.02, day stop 3%, max 5%; funded: InpFixedLot=0 -> 0.01). `CastimofxSweep_E8.mq5` = prop copy with the same defaults.
- Never run a fixed 0.02 lot on a $10K prop: the 2026 worst day at 0.02 is about -10%.

## v1.35 PROP (7 Dec 2026)
- `CastimofxMix_PROP.mq5` + `CastimofxMix_PROP_CHALLENGE.set` (trades 10% of the account: $100K -> 0.10) or `CastimofxMix_PROP_FUNDED.set` (5%: $100K -> 0.05). Lot = 0.01 per $1,000 of that share. Day stop 3%, max stop 5%. Other account size: change InpPropStart.
