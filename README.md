# Pivot Boss Trading System

A trading-analysis system based on the concepts in *Secrets of a Pivot Boss* by
Franklin O. Ochoa, built incrementally stage by stage. **Market: Nifty.**
No broker integration — the goal is to develop and study the logic.

## Convention
- **D1 = present day** (the day being traded)
- **D0 = previous day** — its value area is carried forward as today's reference
  ("static") value area.

## Stage 1 — Value Area Bias + Open Entry Plan

Inputs: D1 value area (VAH/POC/VAL), D0 value area (VAH/POC/VAL) + D0 range
(PDH/PDL), and today's open.

It produces three read-outs:

1. **Bias** — the two-day Value Area Relationship (D1 vs D0): one of seven
   (Higher / Overlapping Higher / Lower / Overlapping Lower / Unchanged /
   Outside / Inside Value) → Very/Moderately Bullish/Bearish, Sideways, or Breakout.
2. **Open Context** — today's open vs D0's range (PDH-PDL) and value:
   - *In Range & In Value* → Balance Day (sideways/typical)
   - *In Range & Out of Value* → breakout for a trend/double-distribution day, else typical
   - *Out of Range & Out of Value* → Imbalance Day (breakout for trend/DD, else back to range = typical)
3. **Entry Plan** — concrete buy/sell levels off D0's value area:
   - **Bullish:** open above → Buy VAH/POC · inside → Buy VAL/POC · below → Sell VAL/POC (rejection)
   - **Bearish:** mirror of bullish
   - **Range / Sideways** (Outside, Unchanged) → fade the edges: Sell VAH, Buy VAL
   - **Breakout** (Inside Value) → break above VAH = trend up (long); break below VAL =
     trend down (short); no breakout → behaves like a Typical day (fade the edges)

The Bias and Open Context are computed independently and shown side by side.

## CPR width
With PDH, PDL and PDC entered, the Central Pivot Range width (TC − BC) is labelled
as a percentage of the pivot: **Narrow** below 0.10%, **Average** 0.10–0.20%,
**Wide** above 0.20%. These are starting values and may be tuned.

## Camarilla pivots
From the previous day's H/L/C: H1–H4 / L1–L4 = C ± (H − L) × 1.1 / (12, 6, 4, 2);
H5 = (H / L) × C; L5 = C − (H5 − C).

## Outlook for tomorrow
A summary table that needs no open: value area relationship, spot close vs D1
value, CPR width, Camarilla levels and the volume profile shape (picked by hand),
plus an overall line. PDH/PDL/PDC are those of the latest completed session, the
same day as D1. Direction comes from the value relationship (**Mixed** if a P or b
shape contradicts it); CPR width suggests range or trend.

## Files
- `value_area_relationship.py` — the Stage 1 engine (Python CLI).
- `stage1.html` — a self-contained interactive browser tool (JS mirrors the Python logic).

## Usage

```bash
# interactive prompt
python value_area_relationship.py

# run all demo scenarios
python value_area_relationship.py --demo
```

Or just open `stage1.html` in a browser — type the numbers and it computes live,
with one-click demo presets.

## Roadmap
- **Stage 2:** stops & targets; reconcile Bias vs Open Context when they disagree;
  then add the Central Pivot Range, Camarilla levels, the four reversal setups,
  signals, and backtesting.
