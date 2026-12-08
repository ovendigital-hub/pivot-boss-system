"""
Pivot Boss Trading System — Stage 1
===================================
Two-Day Value Area Relationship analyzer  +  open-based entry plan.

Based on Chapter 4 ("Advanced Money Zone Concepts") of *Secrets of a Pivot Boss*
by Franklin O. Ochoa.

CONVENTION
    D1 = present day     (the day being traded)
    D0 = previous day    (its value area is carried forward as today's
                          reference / "static" value area)

INPUTS
    For D0 and D1:  VAH (Value Area High), VAL (Value Area Low), POC.
    Plus: today's OPEN price.

STEP A — Bias
    Compare D1's value area to D0's → one of seven relationships → directional
    bias.  D1 higher than D0 = bullish; D1 lower = bearish.

STEP B — Entry plan
    Using the PREVIOUS day's (D0) value area as today's reference levels, and
    where today opened relative to that value area, output concrete entries.

Stage 1 = 2-day analysis. Designed to graduate to a 3-day analysis later.
"""

import math
from dataclasses import dataclass
from typing import List


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------
@dataclass
class ValueArea:
    """The Money Zone for a single session (optionally with the full session range)."""
    label: str
    vah: float
    val: float
    poc: float
    high: float = None   # session High  (for D0 = PDH, Previous Day High)
    low: float = None    # session Low   (for D0 = PDL, Previous Day Low)
    close: float = None  # session Close (for D0 = PDC, Previous Day Close)

    def __post_init__(self):
        if self.vah < self.val:
            raise ValueError(
                f"{self.label}: VAH ({self.vah}) cannot be below VAL ({self.val})."
            )
        if not (self.val <= self.poc <= self.vah):
            print(
                f"  ⚠  Warning [{self.label}]: POC ({self.poc}) is outside the "
                f"value area [{self.val}, {self.vah}]. Continuing, but double-check input."
            )
        if self.high is not None and self.low is not None:
            if self.high < self.vah or self.low > self.val:
                print(
                    f"  ⚠  Warning [{self.label}]: value area [{self.val}, {self.vah}] "
                    f"is not inside the range [{self.low}, {self.high}]. Double-check input."
                )

    @property
    def width(self) -> float:
        return self.vah - self.val

    @property
    def has_range(self) -> bool:
        return self.high is not None and self.low is not None


# --------------------------------------------------------------------------
# Relationship knowledge base (Chapter 4)
# --------------------------------------------------------------------------
# category drives the entry logic: bullish / bearish / range / breakout
RELATIONSHIPS = {
    "higher_value": {
        "name": "Higher Value", "bias": "Very Bullish", "category": "bullish",
        "desc": "D1 (present) value area is COMPLETELY higher than D0 (previous).",
    },
    "overlapping_higher_value": {
        "name": "Overlapping Higher Value", "bias": "Moderately Bullish", "category": "bullish",
        "desc": "D1 is higher than D0 but the two value areas OVERLAP on the upside.",
    },
    "lower_value": {
        "name": "Lower Value", "bias": "Very Bearish", "category": "bearish",
        "desc": "D1 (present) value area is COMPLETELY lower than D0 (previous).",
    },
    "overlapping_lower_value": {
        "name": "Overlapping Lower Value", "bias": "Moderately Bearish", "category": "bearish",
        "desc": "D1 is lower than D0 but the two value areas OVERLAP on the downside.",
    },
    "unchanged_value": {
        "name": "Unchanged Value", "bias": "Sideways / Breakout watch", "category": "range",
        "desc": "D1's value area is virtually UNCHANGED from D0's. Expect a range/typical "
                "day; 2-3 in a row warns of a breakout.",
    },
    "outside_value": {
        "name": "Outside Value", "bias": "Sideways", "category": "range",
        "desc": "D1's value area ENGULFS D0's (D1 is wider). Expect a range/typical day.",
    },
    "inside_value": {
        "name": "Inside Value", "bias": "Breakout (important)", "category": "breakout",
        "desc": "D1's value area is ENGULFED by D0's (D1 is narrower/coiled). "
                "Often precedes a Trend Day.",
    },
}


# --------------------------------------------------------------------------
# Step A — classify the relationship
# --------------------------------------------------------------------------
def classify_relationship(d0: ValueArea, d1: ValueArea,
                          unchanged_tol_pct: float = 0.05) -> str:
    tol = max(d0.width, 1e-9) * unchanged_tol_pct
    vah_unchanged = abs(d1.vah - d0.vah) <= tol
    val_unchanged = abs(d1.val - d0.val) <= tol

    if vah_unchanged and val_unchanged:
        return "unchanged_value"
    if d1.val > d0.vah:
        return "higher_value"
    if d1.vah < d0.val:
        return "lower_value"
    if d1.vah >= d0.vah and d1.val <= d0.val:
        return "outside_value"
    if d1.vah <= d0.vah and d1.val >= d0.val:
        return "inside_value"
    if d1.vah > d0.vah and d1.val > d0.val:
        return "overlapping_higher_value"
    if d1.vah < d0.vah and d1.val < d0.val:
        return "overlapping_lower_value"
    return "unchanged_value"


# --------------------------------------------------------------------------
# Step B — entry plan from the open
# --------------------------------------------------------------------------
def open_position(ref: ValueArea, open_price: float) -> str:
    """Where did the day open relative to the reference value area?"""
    if open_price > ref.vah:
        return "above"
    if open_price < ref.val:
        return "below"
    return "inside"


def build_entry_plan(category: str, ref: ValueArea, open_price: float) -> dict:
    """
    Return an entry plan: a list of (action, level_name, price) plus a rationale.
    `ref` is the reference value area (the previous day, D0).
    """
    pos = open_position(ref, open_price)
    entries: List[dict] = []
    note = ""

    def add(action, level_name, price, cond=""):
        entries.append({"action": action, "level": level_name,
                        "price": price, "cond": cond})

    if category == "bullish":
        if pos == "above":
            note = "Bullish bias confirmed (open above value) — buy the pullback."
            add("BUY", "VAH", ref.vah); add("BUY", "POC", ref.poc)
        elif pos == "inside":
            note = "Bullish bias (open inside value) — buy the dip toward the low/POC."
            add("BUY", "VAL", ref.val); add("BUY", "POC", ref.poc)
        else:  # below
            note = "Bullish bias REJECTED (open below value) — trade the rejection short."
            add("SELL", "VAL", ref.val); add("SELL", "POC", ref.poc)

    elif category == "bearish":
        if pos == "below":
            note = "Bearish bias confirmed (open below value) — sell the pullback."
            add("SELL", "VAL", ref.val); add("SELL", "POC", ref.poc)
        elif pos == "inside":
            note = "Bearish bias (open inside value) — sell the rally toward the high/POC."
            add("SELL", "VAH", ref.vah); add("SELL", "POC", ref.poc)
        else:  # above
            note = "Bearish bias REJECTED (open above value) — trade the rejection long."
            add("BUY", "VAH", ref.vah); add("BUY", "POC", ref.poc)

    elif category == "range":
        note = "Range / sideways day — fade the value-area edges."
        add("SELL", "VAH", ref.vah); add("BUY", "VAL", ref.val)

    elif category == "breakout":
        # Inside Value day has two paths:
        #  (a) a breakout beyond the value area => trending day (trade with it)
        #  (b) no breakout => behaves like a Typical day (fade the edges)
        note = ("Trade the value-area break; if it doesn't break, fade like a Typical day.")
        add("BUY (stop)", "break > VAH", ref.vah, "trend up")
        add("SELL (stop)", "break < VAL", ref.val, "trend down")
        add("SELL", "VAH", ref.vah, "no breakout → fade")
        add("BUY", "VAL", ref.val, "no breakout → fade")

    return {"open_position": pos, "entries": entries, "note": note}


# --------------------------------------------------------------------------
# Open in relation to RANGE (PDH-PDL) and VALUE  ->  expected day type
# (Chapter 4: "The Open in Relation to Value and Range")
# --------------------------------------------------------------------------
OPEN_CONTEXT = {
    "balance": {
        "name": "In Range & In Value (Balance Day)",
        "expect": "Market is in balance — mostly expect a SIDEWAYS or TYPICAL day. "
                  "Low risk & opportunity; fade the day's extremes or stand aside.",
    },
    "in_range_out_value": {
        "name": "In Range & Out of Value",
        "expect": "Slight shift in sentiment. Two paths: (a) a BREAKOUT of the prior "
                  "range → Trend or Double-Distribution day; (b) else a TYPICAL day "
                  "inside the range.",
    },
    "out_of_range": {
        "name": "Out of Range & Out of Value (Imbalance Day)",
        "expect": "Sentiment clearly changed — most risk & opportunity. Two paths: "
                  "(a) the gap holds / BREAKOUT → Trend or Double-Distribution day; "
                  "(b) else price falls back INTO the range → Typical day.",
    },
}

# --------------------------------------------------------------------------
# Pivot levels from the prior day's High / Low / Close
# --------------------------------------------------------------------------
def floor_pivots(h, l, c):
    pp = (h + l + c) / 3
    r1, s1 = 2 * pp - l, 2 * pp - h
    r2, s2 = pp + (h - l), pp - (h - l)
    r3, s3 = r1 + (h - l), s1 - (h - l)
    r4, s4 = r3 + (r2 - r1), s3 - (s1 - s2)
    return {"pp": pp, "r1": r1, "r2": r2, "r3": r3, "r4": r4,
            "s1": s1, "s2": s2, "s3": s3, "s4": s4}


# CPR width as a % of the pivot. Starting values, to be tuned later.
CPR_NARROW_BELOW_PCT = 0.10
CPR_WIDE_ABOVE_PCT = 0.20


def classify_cpr_width(width_pct):
    if width_pct < CPR_NARROW_BELOW_PCT:
        return "Narrow"
    if width_pct > CPR_WIDE_ABOVE_PCT:
        return "Wide"
    return "Average"


def central_pivot_range(h, l, c):
    pp = (h + l + c) / 3
    bc_raw = (h + l) / 2
    tc_raw = (pp - bc_raw) + pp
    tc, bc = max(tc_raw, bc_raw), min(tc_raw, bc_raw)
    width_pct = (tc - bc) / pp * 100
    return {"pp": pp, "tc": tc, "bc": bc, "width": tc - bc,
            "width_pct": width_pct, "width_label": classify_cpr_width(width_pct)}


def camarilla_pivots(h, l, c):
    rng = h - l
    levels = {}
    for n, divisor in ((1, 12), (2, 6), (3, 4), (4, 2)):
        levels[f"h{n}"] = c + rng * 1.1 / divisor
        levels[f"l{n}"] = c - rng * 1.1 / divisor
    levels["h5"] = (h / l) * c
    levels["l5"] = c - (levels["h5"] - c)
    return levels


# short, decision-style day-type labels
DAYTYPE_SHORT = {
    "balance":            "Balance → Sideways / Typical day",
    "in_range_out_value": "Typical day (Trending if it breaks the range)",
    "out_of_range":       "Imbalance → Trending / Double-Distribution day likely",
}


def classify_open_context(value_ref: ValueArea, high: float, low: float,
                          open_price: float) -> dict:
    """
    Classify today's open against the previous day's RANGE (PDH-PDL) and the
    value area we trade against (D1).  `value_ref` supplies VAH/VAL; high/low
    are the previous day's PDH/PDL.
    """
    if high is None or low is None:
        return None
    in_range = low <= open_price <= high
    in_value = value_ref.val <= open_price <= value_ref.vah

    if not in_range:               # out of range  => also out of value
        key = "out_of_range"
    elif in_value:
        key = "balance"
    else:                          # in range, outside value
        key = "in_range_out_value"

    info = OPEN_CONTEXT[key]
    return {"key": key, "name": info["name"], "expect": info["expect"],
            "in_range": in_range, "in_value": in_value}


# --------------------------------------------------------------------------
# Outlook for tomorrow (does not need tomorrow's open)
# H/L/C are from the latest completed session, the same day as D1.
# --------------------------------------------------------------------------
PROFILE_SHAPES = {
    "P":    ("P", "Volume bunched at the top: short covering or buying, bullish lean"),
    "b":    ("b", "Volume bunched at the bottom: long liquidation or selling, bearish lean"),
    "D":    ("D", "Balanced: range, wait for a breakout"),
    "B":    ("B", "Two distributions: the thin area between them is the key level"),
    "thin": ("Thin / elongated", "Trend day: expect continuation unless price moves back into value"),
}


def spot_vs_value(ref: ValueArea, close: float):
    if close > ref.vah:
        return "above value", "Buyers in control"
    if close < ref.val:
        return "below value", "Sellers in control"
    third = ref.width / 3
    if close > ref.vah - third:
        return "inside, near VAH", "Buyers holding up"
    if close < ref.val + third:
        return "inside, near VAL", "Sellers pressing"
    return "inside, mid value", "Balanced"


def overall_outlook(category: str, shape: str, width_label: str):
    """Direction from the value relationship (checked against shape); CPR width gives range/trend."""
    direction = {"bullish": "Bullish", "bearish": "Bearish",
                 "range": "Sideways", "breakout": "Breakout watch"}[category]
    if (category, shape) in (("bullish", "b"), ("bearish", "P")):
        direction = "Mixed"
    day = {"Narrow": "trend likely", "Wide": "range likely",
           "Average": "no strong range/trend signal"}.get(width_label, "range/trend unknown")

    if direction in ("Bullish", "Bearish"):
        up = direction == "Bullish"
        side, level = ("above", "H4") if up else ("below", "L4")
        if width_label == "Wide":
            action = f"{'Buy dips' if up else 'Sell rallies'}, don't chase unless {level} breaks"
        elif width_label == "Narrow":
            action = f"Look for {'longs' if up else 'shorts'}; a break {side} {level} confirms"
        else:
            action = (f"{'Buy dips near L3' if up else 'Sell rallies near H3'}; "
                      f"a break {side} {level} adds confidence")
    elif direction == "Breakout watch" or width_label == "Narrow":
        action = "Wait for a break above H4 or below L4"
    elif width_label == "Wide":
        action = "Fade H3 / L3; trade a breakout only beyond H4 / L4"
    else:
        action = "No clear edge; wait for the open"
    return f"{direction}, {day}", action


def build_outlook(r: dict, shape: str = None) -> list:
    """Rows of (factor, reading, what to expect)."""
    need = "enter PDH, PDL & PDC"
    rows = [("Value area, D1 vs D0", r["name"], r["bias"])]
    pivots = r["pivots"]
    width_label = None
    if pivots:
        close = r["d0"].close
        pos, meaning = spot_vs_value(r["d1"], close)
        cp, cam = pivots["cpr"], pivots["camarilla"]
        width_label = cp["width_label"]
        cpr_means = {"Narrow": "Trending day more likely", "Wide": "Sideways more likely",
                     "Average": "No strong signal"}[width_label]
        rows += [
            ("Spot close vs D1 value", f"{fmt(close)}, {pos}", meaning),
            ("CPR width", f"{width_label} ({cp['width_pct']:.2f}%)", cpr_means),
            ("Camarilla", f"H3 {fmt(cam['h3'])} / L3 {fmt(cam['l3'])}",
             f"Fade these; trend only beyond H4 {fmt(cam['h4'])} or L4 {fmt(cam['l4'])}"),
        ]
    else:
        rows += [(f, "-", need) for f in ("Spot close vs D1 value", "CPR width", "Camarilla")]
    name, meaning = PROFILE_SHAPES.get(shape, ("-", "pick the profile shape"))
    rows.append(("Profile shape", name, meaning))
    rows.append(("OVERALL",) + overall_outlook(r["category"], shape, width_label))
    return rows


# --------------------------------------------------------------------------
# Full analysis
# --------------------------------------------------------------------------
def analyze(d0: ValueArea, d1: ValueArea, open_price: float = None,
            unchanged_tol_pct: float = 0.05, shape: str = None) -> dict:
    key = classify_relationship(d0, d1, unchanged_tol_pct)
    info = RELATIONSHIPS[key]
    # Buy/sell levels come from the PRESENT day (D1). D0 is only for the bias.
    # The open is read against D1's value area and the previous day's range (PDH/PDL).
    if open_price is None:
        plan = {"open_position": None, "entries": [], "note": ""}
        open_ctx = None
    else:
        plan = build_entry_plan(info["category"], ref=d1, open_price=open_price)
        open_ctx = classify_open_context(d1, d0.high, d0.low, open_price)
    pivots = None
    if d0.high is not None and d0.low is not None and d0.close is not None:
        pivots = {"floor": floor_pivots(d0.high, d0.low, d0.close),
                  "cpr": central_pivot_range(d0.high, d0.low, d0.close),
                  "camarilla": camarilla_pivots(d0.high, d0.low, d0.close)}
    result = {
        "key": key, "name": info["name"], "bias": info["bias"],
        "category": info["category"], "desc": info["desc"],
        "plan": plan, "open_context": open_ctx, "pivots": pivots,
        "d0": d0, "d1": d1, "open_price": open_price,
    }
    result["outlook"] = build_outlook(result, shape)
    return result


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
def fmt(v: float) -> str:
    """Display prices as whole numbers (halves round up, as in stage1.html)."""
    return str(math.floor(v + 0.5))


def print_report(r: dict) -> None:
    d0, d1 = r["d0"], r["d1"]
    line = "=" * 66
    print()
    print(line)
    print("  PIVOT BOSS — STAGE 1   ·   Value Area Bias + Open Entry Plan")
    print(line)
    pdh = f"PDH={fmt(d0.high)} PDL={fmt(d0.low)}" if d0.has_range else ""
    print(f"  D1 (present)   VAH={fmt(d1.vah):<9} POC={fmt(d1.poc):<9} VAL={fmt(d1.val):<9}  {pdh}   <- trade levels")
    print(f"  D0 (previous)  VAH={fmt(d0.vah):<9} POC={fmt(d0.poc):<9} VAL={fmt(d0.val):<9}  (bias comparison only)")
    has_open = r["open_price"] is not None
    print(f"  Today's OPEN   {fmt(r['open_price']) if has_open else '(not yet)'}")
    print("-" * 66)
    print("  OUTLOOK FOR TOMORROW")
    for factor, reading, expect in r["outlook"]:
        print(f"    {factor:<24} {reading}")
        print(f"    {'':<24} -> {expect}")
    print("-" * 66)
    daytype = DAYTYPE_SHORT.get(r["open_context"]["key"], "") if r.get("open_context") else "(enter PDH/PDL and the open)"
    print(f"  DECISION : {r['bias'].upper()}   ·   {daytype}")
    opened = f", opened {r['plan']['open_position'].upper()} value" if has_open else ""
    print(f"             {r['name']}{opened}")
    print("  TRADES:" if has_open else "  TRADES: enter the open to see them")
    for e in r["plan"]["entries"]:
        cond = f"   [{e['cond']}]" if e.get("cond") else ""
        print(f"      {e['action']:<11} @ {e['level']:<14} {fmt(e['price'])}{cond}")
    if r.get("pivots"):
        fp = r["pivots"]["floor"]
        cp = r["pivots"]["cpr"]
        print("-" * 66)
        print(f"  FLOOR PIVOTS  R: {fmt(fp['r1'])}  {fmt(fp['r2'])}  {fmt(fp['r3'])}  {fmt(fp['r4'])}")
        print(f"                PP: {fmt(fp['pp'])}")
        print(f"                S: {fmt(fp['s1'])}  {fmt(fp['s2'])}  {fmt(fp['s3'])}  {fmt(fp['s4'])}")
        print(f"  CPR           TC {fmt(cp['tc'])}  PP {fmt(cp['pp'])}  BC {fmt(cp['bc'])}  (width {fmt(cp['width'])})")
        print(f"  CPR WIDTH     {cp['width_label'].upper()}  ({cp['width_pct']:.2f}% of pivot)")
        cam = r["pivots"]["camarilla"]
        print(f"  CAMARILLA     H1-H5: " + "  ".join(f"{fmt(cam[f'h{n}'])}" for n in range(1, 6)))
        print(f"                L1-L5: " + "  ".join(f"{fmt(cam[f'l{n}'])}" for n in range(1, 6)))
    print(line)
    print()


# --------------------------------------------------------------------------
# Interactive input
# --------------------------------------------------------------------------
def _ask_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("   Please enter a number (e.g. 22150.5).")


def get_value_area(label: str) -> ValueArea:
    print(f"\n--- Value Area for {label} ---")
    vah = _ask_float("  Value Area High (VAH): ")
    poc = _ask_float("  Point of Control (POC): ")
    val = _ask_float("  Value Area Low  (VAL): ")
    return ValueArea(label=label, vah=vah, val=val, poc=poc)


def run_interactive():
    print("\nPivot Boss Stage 1 — Value Area Bias + Open Entry Plan")
    d1 = get_value_area("D1 (present day)")
    d0 = get_value_area("D0 (previous day)")
    # Previous day's full range (PDH/PDL) — used for the open-context / day-type read.
    print("\n--- High/Low/Close of the latest completed session (same day as D1) ---")
    d0.high = _ask_float("  Previous Day High (PDH): ")
    d0.low = _ask_float("  Previous Day Low  (PDL): ")
    d0.close = _ask_float("  Previous Day Close (PDC): ")
    shape = input("\nVolume profile shape (P / b / D / B / thin, Enter to skip): ").strip()
    while shape and shape not in PROFILE_SHAPES:
        shape = input("  Type P, b, D, B or thin (case matters), or Enter to skip: ").strip()
    while True:
        raw = input("Today's OPEN price (Enter if not open yet): ").strip()
        try:
            open_price = float(raw) if raw else None
            break
        except ValueError:
            print("   Please enter a number (e.g. 22150.5).")
    print_report(analyze(d0, d1, open_price, shape=shape or None))


# --------------------------------------------------------------------------
# Demo / self-test
# --------------------------------------------------------------------------
def _demo():
    # D0 reference (previous day): VAH 22200 / POC 22150 / VAL 22100, range 22260-22050, close 22150
    D0 = (22200, 22150, 22100, 22260, 22050, 22150)   # vah, poc, val, PDH, PDL, PDC
    cases = [
        # title, D1(vah,poc,val), open
        ("Bullish bias, open out-of-range (imbalance)", (22320, 22280, 22240), 22300),
        ("Bullish bias, open in-range out-of-value", (22320, 22280, 22240), 22230),
        ("Bullish bias, open in balance", (22320, 22280, 22240), 22150),
        ("Bullish bias, open below value (rejection)", (22320, 22280, 22240), 22080),
        ("Bearish bias, open out-of-range below", (21950, 21900, 21850), 22000),
        ("Bearish bias, open in balance", (21950, 21900, 21850), 22150),
        ("Range (Outside) day, fade edges", (22300, 22150, 22000), 22150),
        ("Breakout (Inside) day", (22170, 22150, 22130), 22150),
    ]
    for title, d1v, op in cases:
        d1 = ValueArea("D1 (present day)", vah=d1v[0], poc=d1v[1], val=d1v[2])
        d0 = ValueArea("D0 (previous day)", vah=D0[0], poc=D0[1], val=D0[2],
                       high=D0[3], low=D0[4], close=D0[5])
        print(f"\n### Scenario: {title}")
        print_report(analyze(d0, d1, op))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        _demo()
    else:
        run_interactive()
