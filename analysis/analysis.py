"""Off-peak window vs greenest / cheapest half-hours, GB, Dec 2023 to Nov 2026.

Tests two questions with open data:
  * Do the 5 lowest-carbon hours fall in the 00:30-05:30 off-peak window in winter,
    but usually outside it the rest of the year?
  * Does choosing the cheapest hours also bring lower carbon?

Inputs (built from the raw API responses by scripts/build_*.py):
  data/carbon_halfhourly.csv  NESO Carbon Intensity API, national, gCO2/kWh
  data/mid_halfhourly.csv     Elexon MID, APXMIDP only, GBP/MWh

Outputs (results/):
  results.json, daily_y3.json, daily_metrics_y3.csv  (keys documented in results/README.md)

Notation (all sets are sets of half-hour periods, identified by their UTC start):
  D      a local (Europe/London) calendar day: every period whose local start date is D
         (46 periods on the March clock-change day, 50 on the October one, 48 otherwise)
  W(D)   off-peak window: periods of D with local start clock time in [00:30, 05:30)
  G(D)   the 10 periods of D with the lowest CI     ("the 5 greenest hours")
  C(D)   the 10 periods of D with the lowest price  ("the 5 cheapest hours")
  N(D)   overnight plug-in window: local start in [18:00 on D-1, 08:00 on D)
  Gn, Cn the 10 greenest / cheapest periods inside N(D)
  Gfc    the 10 periods of D with the lowest NESO *forecast* CI, scored on actual CI
         (baseline added 10 Dec 2026, domain review should-1: no perfect hindsight on CI,
         but NESO's stored forecast is its latest one, not day-ahead, so still optimistic)
  F_s    fixed window starting at local clock label s (00:00 .. 19:00): the periods of D
         whose local start label is one of the 10 labels s .. s+4:30 (labels missing on
         the March change day are skipped, both occurrences used on the October one).
         For a month / season / year, the best fixed window is the s with the lowest mean
         over days of mean CI in F_s (domain review should-2). F_00:30 is exactly W.
Ties in G, C, Gn, Cn, Gfc, the best 5-hour block and the best fixed start go to the
earlier start.

Validity rules (spec, plus the two choices written down here):
  * carbon-valid day: >= 40 periods of D with CI; price-valid day: >= 40 with price.
  * Metrics that use only CI need a carbon-valid day; only price, a price-valid day;
    metrics that mix the two (ci_C, p_G, spearman_day) need a day valid for both.
    (Choice 1: the spec does not say which rule applies to mixed metrics.)
  * A W mean (ci_W, p_W) needs >= 8 periods of W with data.
  * Overnight metrics need >= 24 periods of N(D) with the quantity they rank on
    (CI for Gn, price for Cn); mixed ones (ci_Cn, p_Gn) need both.
  * Monthly / yearly savings and ratios are differences of means taken over the
    SAME set of days: the days on which every input of that statistic is defined.
    (Choice 2: so that, e.g., carbon_captured_by_price compares like with like.)

Run:  python3 -I analysis/analysis.py   (deterministic: no randomness, sorted iteration)
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import sys
from collections import Counter
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = os.environ.get("OFFPEAK_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the folder that holds data/ and results/
CARBON_CSV = os.path.join(ROOT, "data", "carbon_halfhourly.csv")
MID_CSV = os.path.join(ROOT, "data", "mid_halfhourly.csv")
OUT = os.path.join(ROOT, "results")

LON = ZoneInfo("Europe/London")
UTC = dt.timezone.utc
HALF = dt.timedelta(minutes=30)

K = 10                     # 10 half-hours = 5 hours
MIN_DAY_PERIODS = 40       # validity threshold for a day
MIN_W_PERIODS = 8          # a W mean needs at least 8 W periods with data
MIN_NIGHT_PERIODS = 24     # validity threshold for N(D)
RATIO_MIN_SAVING = 20.0    # g/kWh: below this ci_W - ci_G, ratios over it are flagged unstable
W_START, W_END = 30, 330   # off-peak window [00:30, 05:30) in minutes after local midnight

# Years run December to November (local calendar months). Y3 is the main year.
YEARS = {
    "Y1": (dt.date(2023, 12, 1), dt.date(2024, 11, 30)),
    "Y2": (dt.date(2024, 12, 1), dt.date(2025, 11, 30)),
    "Y3": (dt.date(2025, 12, 1), dt.date(2026, 11, 30)),
}
SLOTS = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]  # 48 clock labels
FIXED_STARTS = SLOTS[:SLOTS.index("19:00") + 1]   # 39 fixed-window starts, 00:00 .. 19:00
FW_COLS = ["fw_" + s for s in FIXED_STARTS]       # per-day fixed-window CI means
SEASONS = {"DJF": (0, 3), "MAM": (3, 6), "JJA": (6, 9), "SON": (9, 12)}  # month_keys slices


# ----------------------------------------------------------------------------
# 1. Loading
# ----------------------------------------------------------------------------

def parse_utc(s: str) -> dt.datetime:
    """'2023-12-01T00:00Z' or '2023-12-01T00:00:00Z' -> aware UTC datetime."""
    s = s.strip().rstrip("Z")
    fmt = "%Y-%m-%dT%H:%M:%S" if s.count(":") == 2 else "%Y-%m-%dT%H:%M"
    return dt.datetime.strptime(s, fmt).replace(tzinfo=UTC)


def load_carbon(path: str = CARBON_CSV):
    """Return ({utc_start: CI}, stats). CI = actual, else forecast (counted), else missing."""
    ci, fallbacks, both_null, rows = {}, [], 0, 0
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows += 1
            t = parse_utc(r["start_utc"])
            a, fc = r["actual"].strip(), r["forecast"].strip()
            if a not in ("", "null", "None"):
                ci[t] = float(a)
            elif fc not in ("", "null", "None"):
                ci[t] = float(fc)
                fallbacks.append(t)
            else:
                both_null += 1
    return ci, {"rows": rows, "forecast_fallbacks": len(fallbacks),
                "forecast_fallback_periods": [x.strftime("%Y-%m-%dT%H:%MZ") for x in fallbacks],
                "both_null": both_null}


def load_forecast(path: str = CARBON_CSV):
    """Return {utc_start: NESO forecast CI} for rows with a forecast (used only for Gfc)."""
    fc = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            v = r["forecast"].strip()
            if v not in ("", "null", "None"):
                fc[parse_utc(r["start_utc"])] = float(v)
    return fc


def load_mid(path: str = MID_CSV):
    """Return ({utc_start: price}, stats). Volume 0 = no trades = missing."""
    price, zero_vol, rows = {}, 0, 0
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows += 1
            t = parse_utc(r["start_utc"])
            if float(r["volume_mwh"]) == 0.0:
                zero_vol += 1
                continue
            price[t] = float(r["price_gbp_mwh"])
    return price, {"rows": rows, "zero_volume_treated_missing": zero_vol}


# ----------------------------------------------------------------------------
# 2. The local-time grid
# ----------------------------------------------------------------------------

def local_to_utc(d: dt.date, hh: int, mm: int) -> dt.datetime:
    """Local wall-clock time on date d -> UTC. Only used for 00:00, 08:00 and 18:00,
    which are never ambiguous or skipped in Europe/London (changes happen at 01:00-02:00)."""
    return dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=LON).astimezone(UTC)


def utc_range(a: dt.datetime, b: dt.datetime):
    """Half-hour UTC starts in [a, b)."""
    out, t = [], a
    while t < b:
        out.append(t)
        t += HALF
    return out


def label_of(t_utc: dt.datetime) -> str:
    """Local start clock label 'HH:MM' of a UTC period start."""
    return t_utc.astimezone(LON).strftime("%H:%M")


def minutes_of(label: str) -> int:
    return int(label[:2]) * 60 + int(label[3:])


def day_starts(d: dt.date):
    """All UTC period starts whose local start date is d (46 / 48 / 50 of them)."""
    return utc_range(local_to_utc(d, 0, 0), local_to_utc(d + dt.timedelta(days=1), 0, 0))


def night_starts(d: dt.date):
    """UTC starts of N(D): local [18:00 on d-1, 08:00 on d)."""
    return utc_range(local_to_utc(d - dt.timedelta(days=1), 18, 0), local_to_utc(d, 8, 0))


def in_window(label: str) -> bool:
    return W_START <= minutes_of(label) < W_END


# ----------------------------------------------------------------------------
# 3. Per-day metrics (pure functions, unit-tested in test_analysis.py)
# ----------------------------------------------------------------------------

def lowest_k(starts, values: dict, k: int = K):
    """The k starts with the lowest value among those with data; ties -> earlier start.
    Sorting on the pair (value, start) makes the tie rule explicit and deterministic."""
    cand = [(values[t], t) for t in starts if values.get(t) is not None]
    cand.sort()
    return set(t for _, t in cand[:k])


def mean_of(starts, values: dict, min_n: int = 1):
    xs = [values[t] for t in starts if values.get(t) is not None]
    return float(np.mean(xs)) if len(xs) >= min_n and xs else None


def spearman(x, y):
    """Spearman rank correlation = Pearson correlation of average ranks (ties averaged).
    Returns None if fewer than 3 pairs or one side is constant."""
    if len(x) < 3:
        return None
    rx = pd.Series(x).rank(method="average").to_numpy()
    ry = pd.Series(y).rank(method="average").to_numpy()
    if rx.std() == 0 or ry.std() == 0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def best_block(starts, ci: dict, k: int = K):
    """Run of k consecutive periods of the day (consecutive in real time, i.e. in the
    day's own period sequence) with the lowest mean CI; only runs where all k periods
    have CI. Ties -> earlier start. Returns (start_utc, mean_ci) or (None, None)."""
    best = (None, None)
    for i in range(len(starts) - k + 1):
        run = starts[i:i + k]
        vals = [ci.get(t) for t in run]
        if any(v is None for v in vals):
            continue
        m = float(np.mean(vals))
        if best[1] is None or m < best[1] - 1e-12:   # strict: earlier start wins ties
            best = (run[0], m)
    return best


def fixed_window_means(S, labels: dict, ci: dict, k: int = K, min_n: int = MIN_W_PERIODS):
    """Mean CI of F_s for every s in FIXED_STARTS on one day (list of 39, None if undefined).
    F_s = periods of the day whose local label is one of SLOTS[i:i+k]: a label missing on
    the March change day contributes nothing, a doubled October label contributes both
    periods. Same >= 8 periods rule as the W mean, so F_00:30 reproduces ci_W exactly."""
    out = []
    for i in range(len(FIXED_STARTS)):
        labs = set(SLOTS[i:i + k])
        out.append(mean_of([t for t in S if labels[t] in labs], ci, min_n))
    return out


def day_metrics(d: dt.date, ci: dict, price: dict, fc: dict | None = None) -> dict:
    """Every per-day quantity of the spec for local day d, plus the period sets.
    fc (NESO forecast CI) is optional; without it the Gfc keys are None."""
    S = day_starts(d)
    labels = {t: label_of(t) for t in S}
    W = [t for t in S if in_window(labels[t])]
    n_ci = sum(1 for t in S if ci.get(t) is not None)
    n_p = sum(1 for t in S if price.get(t) is not None)
    cv, pv = n_ci >= MIN_DAY_PERIODS, n_p >= MIN_DAY_PERIODS

    G = lowest_k(S, ci) if cv else set()
    C = lowest_k(S, price) if pv else set()
    Wset = set(W)

    m = {
        "date": d.isoformat(), "n_periods": len(S), "n_window": len(W),
        "n_ci": n_ci, "n_price": n_p, "carbon_valid": cv, "price_valid": pv,
        "overlap_green": len(G & Wset) / K if cv else None,
        "overlap_cheap": len(C & Wset) / K if pv else None,
        "ci_W": mean_of(W, ci, MIN_W_PERIODS) if cv else None,
        "ci_G": mean_of(G, ci) if cv else None,
        "ci_C": mean_of(C, ci) if (cv and pv) else None,
        "p_W": mean_of(W, price, MIN_W_PERIODS) if pv else None,
        "p_C": mean_of(C, price) if pv else None,
        "p_G": mean_of(G, price) if (cv and pv) else None,
    }
    if cv and pv:
        both = [t for t in S if ci.get(t) is not None and price.get(t) is not None]
        m["spearman_day"] = spearman([ci[t] for t in both], [price[t] for t in both])
    else:
        m["spearman_day"] = None
    bb_t, bb_ci = best_block(S, ci) if cv else (None, None)
    m["best_block_start"] = labels[bb_t] if bb_t is not None else None
    m["best_block_ci"] = bb_ci

    # Overnight variant: rank inside N(D), compare against W(D).
    N = night_starts(d)
    nn_ci = sum(1 for t in N if ci.get(t) is not None)
    nn_p = sum(1 for t in N if price.get(t) is not None)
    ncv, npv = nn_ci >= MIN_NIGHT_PERIODS, nn_p >= MIN_NIGHT_PERIODS
    Gn = lowest_k(N, ci) if ncv else set()
    Cn = lowest_k(N, price) if npv else set()
    m.update({
        "n_night": len(N), "n_night_ci": nn_ci, "n_night_price": nn_p,
        "night_carbon_valid": ncv, "night_price_valid": npv,
        "overlap_green_night": len(Gn & Wset) / K if ncv else None,
        "overlap_cheap_night": len(Cn & Wset) / K if npv else None,
        "ci_Gn": mean_of(Gn, ci) if ncv else None,
        "ci_Cn": mean_of(Cn, ci) if (ncv and npv) else None,
        "p_Cn": mean_of(Cn, price) if npv else None,
        "p_Gn": mean_of(Gn, price) if (ncv and npv) else None,
    })

    # Forecast-ranked greenest periods (should-1): rank on forecast, score on actual.
    n_fc = sum(1 for t in S if fc is not None and fc.get(t) is not None)
    fcv = cv and n_fc >= MIN_DAY_PERIODS
    Gfc = lowest_k(S, fc) if fcv else set()
    m.update({
        "n_forecast": n_fc,
        "ci_Gfc": mean_of(Gfc, ci) if fcv else None,
        "overlap_gfc_g": len(Gfc & G) / K if fcv else None,
    })
    fw = fixed_window_means(S, labels, ci) if cv else [None] * len(FIXED_STARTS)
    sets = {"S": S, "labels": labels, "W": Wset, "G": G, "C": C, "N": N, "Gn": Gn, "Cn": Cn,
            "Gfc": Gfc, "fw": fw}
    return m, sets


# ----------------------------------------------------------------------------
# 4. Aggregation
# ----------------------------------------------------------------------------

PER_DAY_MEANS = ["overlap_green", "overlap_cheap", "ci_W", "ci_G", "ci_C", "p_W", "p_G",
                 "p_C", "spearman_day", "best_block_ci", "overlap_green_night",
                 "overlap_cheap_night", "ci_Gn", "ci_Cn", "p_Cn", "p_Gn"]


def _mean(s: pd.Series):
    s = s.dropna()
    return float(s.mean()) if len(s) else None


def _paired(df, cols):
    """Rows where every column in cols is defined (the 'same set of days' rule)."""
    return df.dropna(subset=cols)


def saving(df, base, best):
    """mean(base) - mean(best) over days where both exist, absolute and % of mean(base)."""
    p = _paired(df, [base, best])
    if not len(p):
        return None, None, 0
    b, x = p[base].mean(), p[best].mean()
    pct = (b - x) / b * 100 if b != 0 else None
    return float(b - x), (float(pct) if pct is not None else None), int(len(p))


def captured(df, w, c, g):
    """(mean ci_W - mean ci_C) / (mean ci_W - mean ci_G) over days where all three exist:
    the share of the carbon saving available from carbon-optimal timing that you get
    anyway by price-optimal timing (1 = all of it, 0 = none, <0 = worse than off-peak)."""
    p = _paired(df, [w, c, g])
    if not len(p):
        return None, 0
    den = p[w].mean() - p[g].mean()
    return (float((p[w].mean() - p[c].mean()) / den) if den != 0 else None), int(len(p))


def best_fixed(df):
    """Best fixed 5-hour window over a set of days (should-2). Uses the days on which ci_W,
    ci_G and all 39 fixed-window means are defined; picks the start with the lowest mean
    (ties -> earlier start) and returns its mean CI, the saving over W and the share of
    the dynamic (G) saving it gets: (ci_W - ci_fixedbest) / (ci_W - ci_G)."""
    none = {"fixedbest_start": None, "ci_fixedbest": None, "fixedbest_saving": None,
            "fixedbest_share": None, "fixedbest_days": 0}
    if not all(c in df.columns for c in FW_COLS):
        return none
    p = _paired(df, ["ci_W", "ci_G"] + FW_COLS)
    if not len(p):
        return none
    means = p[FW_COLS].astype(float).mean().to_numpy()
    bi = 0
    for i in range(1, len(means)):
        if means[i] < means[bi] - 1e-12:          # strict: earlier start wins ties
            bi = i
    w, g, f = float(p["ci_W"].mean()), float(p["ci_G"].mean()), float(means[bi])
    den = w - g
    return {"fixedbest_start": FIXED_STARTS[bi], "ci_fixedbest": f, "fixedbest_saving": w - f,
            "fixedbest_share": (w - f) / den if den != 0 else None, "fixedbest_days": int(len(p))}


def fixed_schedule(df, start_by_row):
    """A fixed window that may differ by row (e.g. each season's best start): mean CI over
    the days on which ci_W, ci_G and that row's fixed-window mean are defined, the saving
    over W and the share of the G saving it gets."""
    vals = pd.Series([df.at[i, "fw_" + s] if s is not None else None
                      for i, s in zip(df.index, start_by_row)], index=df.index, dtype=float)
    p = df.assign(_fs=vals).dropna(subset=["ci_W", "ci_G", "_fs"])
    if not len(p):
        return {"ci": None, "saving": None, "share": None, "days": 0}
    w, g, f = float(p["ci_W"].mean()), float(p["ci_G"].mean()), float(p["_fs"].mean())
    return {"ci": f, "saving": w - f, "share": (w - f) / (w - g) if w != g else None,
            "days": int(len(p))}


def aggregate(df: pd.DataFrame) -> dict:
    """All spec aggregates over a set of days (one month, or one year)."""
    out = {
        "days_total": int(len(df)),
        "days_valid_carbon": int(df["carbon_valid"].sum()),
        "days_valid_price": int(df["price_valid"].sum()),
        "days_valid_both": int((df["carbon_valid"] & df["price_valid"]).sum()),
        "days_excluded_carbon": int((~df["carbon_valid"]).sum()),
        "days_excluded_price": int((~df["price_valid"]).sum()),
        "days_valid_night_carbon": int(df["night_carbon_valid"].sum()),
        "days_valid_night_price": int(df["night_price_valid"].sum()),
        "days_excluded_night_carbon": int((~df["night_carbon_valid"]).sum()),
        "days_excluded_night_price": int((~df["night_price_valid"]).sum()),
    }
    for c in PER_DAY_MEANS:
        out["mean_" + c] = _mean(df[c])
    og = df["overlap_green"].dropna()
    out["share_days_mostly_outside"] = float((og < 0.5).mean()) if len(og) else None
    oc = df["overlap_cheap"].dropna()
    out["share_days_cheap_mostly_outside"] = float((oc < 0.5).mean()) if len(oc) else None
    ogn = df["overlap_green_night"].dropna()
    out["share_days_mostly_outside_night"] = float((ogn < 0.5).mean()) if len(ogn) else None

    a, pc, n = saving(df, "ci_W", "ci_G")
    out.update(carbon_saving=a, carbon_saving_pct=pc, carbon_saving_days=n)
    a, pc, n = saving(df, "p_W", "p_C")
    out.update(price_saving=a, price_saving_pct=pc, price_saving_days=n)
    r, n = captured(df, "ci_W", "ci_C", "ci_G")
    out.update(carbon_captured_by_price=r, carbon_captured_days=n)

    a, pc, n = saving(df, "ci_W", "ci_Gn")
    out.update(carbon_saving_night=a, carbon_saving_night_pct=pc, carbon_saving_night_days=n)
    a, pc, n = saving(df, "p_W", "p_Cn")
    out.update(price_saving_night=a, price_saving_night_pct=pc, price_saving_night_days=n)
    r, n = captured(df, "ci_W", "ci_Cn", "ci_Gn")
    out.update(carbon_captured_by_price_night=r, carbon_captured_night_days=n)

    # --- Added 10 Dec 2026 (domain review should-1, -2, -4). Appended after the
    # original keys so that every earlier key and value is unchanged. ---------------
    out.update(best_fixed(df))
    if "ci_Gfc" in df.columns:
        out["mean_ci_Gfc"] = _mean(df["ci_Gfc"])
        out["mean_overlap_gfc_g"] = _mean(df["overlap_gfc_g"])
        a, _, _ = saving(df, "ci_W", "ci_Gfc")
        r, n = captured(df, "ci_W", "ci_Gfc", "ci_G")
        out.update(gfc_saving=a, gfc_share=r, gfc_days=n)
    out["ratio_unstable"] = (None if out["carbon_saving"] is None
                             else bool(out["carbon_saving"] < RATIO_MIN_SAVING))
    out["ratio_unstable_night"] = (None if out["carbon_saving_night"] is None
                                   else bool(out["carbon_saving_night"] < RATIO_MIN_SAVING))
    return out


def heatmap(day_rows, sets_by_date, key: str, valid_col: str, months):
    """12 x 48 share of valid days on which each local clock slot was in set `key`.
    October change day: a label occurring twice counts once, in the numerator if
    either of its periods is in the set. March change day: the labels that do not
    exist that day are left out of that slot's denominator."""
    num = np.zeros((12, 48), dtype=int)
    den = np.zeros((12, 48), dtype=int)
    for r in day_rows:
        if not r[valid_col]:
            continue
        mi = months.index(r["date"][:7])
        s = sets_by_date[r["date"]]
        present, hit = set(), set()
        for t in s["S"]:
            lab = s["labels"][t]
            present.add(lab)
            if t in s[key]:
                hit.add(lab)
        for lab in present:
            j = SLOTS.index(lab)
            den[mi, j] += 1
            if lab in hit:
                num[mi, j] += 1
    share = [[(round(num[i, j] / den[i, j], 4) if den[i, j] else None) for j in range(48)]
             for i in range(12)]
    return {"share": share, "days": den.tolist()}


def month_list(start: dt.date):
    out, y, m = [], start.year, start.month
    for _ in range(12):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def clean(x):
    """JSON-safe: NaN -> None, floats rounded to 4 decimals, recursively."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        x = float(x)
        return None if math.isnan(x) else round(x, 4)
    if isinstance(x, np.integer):
        return int(x)
    return x


# ----------------------------------------------------------------------------
# 5. Main
# ----------------------------------------------------------------------------

def main():
    ci, cstats = load_carbon()
    fc = load_forecast()
    price, pstats = load_mid()

    all_rows, all_sets = [], {}
    d = YEARS["Y1"][0]
    while d <= YEARS["Y3"][1]:
        m, s = day_metrics(d, ci, price, fc)
        all_rows.append(m)
        all_sets[m["date"]] = s
        d += dt.timedelta(days=1)
    df_all = pd.DataFrame(all_rows)

    results = {"meta": {
        "generated_by": "analysis/analysis.py",
        "generated_utc": None,  # left null on purpose so reruns are byte-identical
        "sources": {
            "carbon": {"file": "data/carbon_halfhourly.csv",
                       "provider": "NESO Carbon Intensity API (national, actual; forecast if actual null)",
                       "unit": "gCO2/kWh", "licence": "CC BY 4.0", **{k: v for k, v in cstats.items()}},
            "price": {"file": "data/mid_halfhourly.csv",
                      "provider": "Elexon Insights MID, data provider APXMIDP",
                      "unit": "GBP/MWh",
                      "licence": "Contains BMRS data (c) Elexon Limited copyright and database right 2026",
                      **pstats},
        },
        "periods_with_ci": len(ci), "periods_with_price": len(price),
        "days": int(len(df_all)),
        "rules": {"k": K, "min_day_periods": MIN_DAY_PERIODS, "min_w_periods": MIN_W_PERIODS,
                  "min_night_periods": MIN_NIGHT_PERIODS, "window_local": "[00:30, 05:30)",
                  "night_local": "[18:00 D-1, 08:00 D)", "timezone": "Europe/London",
                  "ratio_min_saving": RATIO_MIN_SAVING,
                  "fixed_window_starts": [FIXED_STARTS[0], FIXED_STARTS[-1]]},
        "exclusions": {
            "carbon_days": [r["date"] for r in all_rows if not r["carbon_valid"]],
            "price_days": [r["date"] for r in all_rows if not r["price_valid"]],
            "night_carbon_days": [r["date"] for r in all_rows if not r["night_carbon_valid"]],
            "night_price_days": [r["date"] for r in all_rows if not r["night_price_valid"]],
        },
        "clock_change_days": [r["date"] for r in all_rows if r["n_periods"] != 48],
    }, "slots": SLOTS, "years": {}}

    for y, (a, b) in YEARS.items():
        months = month_list(a)
        rows = [r for r in all_rows if a.isoformat() <= r["date"] <= b.isoformat()]
        dfy = pd.DataFrame(rows)
        fwy = pd.DataFrame([all_sets[r["date"]]["fw"] for r in rows], columns=FW_COLS,
                           index=dfy.index, dtype=float)
        dfy = pd.concat([dfy, fwy], axis=1)
        dfy["month"] = dfy["date"].str[:7]
        mlist = []
        for mo in months:
            dm = dfy[dfy["month"] == mo]
            agg = aggregate(dm)
            bb = Counter(dm["best_block_start"].dropna())
            agg["best_block_start_counts"] = dict(sorted(bb.items()))
            mlist.append({"month": mo, **agg})
        yagg = aggregate(dfy)
        yagg["best_block_start_counts"] = dict(sorted(Counter(dfy["best_block_start"].dropna()).items()))
        results["years"][y] = {
            "from": a.isoformat(), "to": b.isoformat(), "month_keys": months,
            "months": mlist, "year": yagg,
            "heatmap_green": heatmap(rows, all_sets, "G", "carbon_valid", months),
            "heatmap_cheap": heatmap(rows, all_sets, "C", "price_valid", months),
        }
        # Best fixed window per season, and the year scored with each season's own window.
        seasons, start_by_row = {}, pd.Series(None, index=dfy.index, dtype=object)
        for name, (i0, i1) in SEASONS.items():
            sel = dfy["month"].isin(months[i0:i1])
            bf = best_fixed(dfy[sel])
            seasons[name] = {"months": months[i0:i1], **bf}
            start_by_row[sel] = bf["fixedbest_start"]
        results["years"][y]["fixedbest_seasons"] = seasons
        results["years"][y]["fixedbest_seasonal_schedule"] = fixed_schedule(dfy, list(start_by_row))

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(clean(results), f, indent=1, sort_keys=False)

    # --- Y3 daily metrics CSV ---------------------------------------------------
    a, b = YEARS["Y3"]
    y3 = [r for r in all_rows if a.isoformat() <= r["date"] <= b.isoformat()]
    cols = list(y3[0].keys())
    with open(os.path.join(OUT, "daily_metrics_y3.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in y3:
            w.writerow(["" if r[c] is None else (round(r[c], 4) if isinstance(r[c], float) else r[c])
                        for c in cols])

    # --- Y3 day explorer (columnar, compact) ------------------------------------
    def num(v):
        return None if v is None else (int(v) if float(v).is_integer() else round(v, 2))

    days = []
    for r in y3:
        s = all_sets[r["date"]]
        S = s["S"]
        eve = [t for t in s["N"] if t < S[0]]          # the D-1 evening part of N(D)
        days.append({
            "date": r["date"],
            "t": [s["labels"][t] for t in S],
            "ci": [num(ci.get(t)) for t in S],
            "p": [num(price.get(t)) for t in S],
            "w": [int(t in s["W"]) for t in S],
            "g": [int(t in s["G"]) for t in S],
            "c": [int(t in s["C"]) for t in S],
            "gn": [int(t in s["Gn"]) for t in S],
            "cn": [int(t in s["Cn"]) for t in S],
            "eve": {"t": [label_of(t) for t in eve],
                    "ci": [num(ci.get(t)) for t in eve],
                    "p": [num(price.get(t)) for t in eve],
                    "gn": [int(t in s["Gn"]) for t in eve],
                    "cn": [int(t in s["Cn"]) for t in eve]},
        })
    with open(os.path.join(OUT, "daily_y3.json"), "w") as f:
        json.dump({"year": "Y3", "units": {"ci": "gCO2/kWh", "p": "GBP/MWh"}, "days": days},
                  f, separators=(",", ":"))

    yv = results["years"]
    for y in YEARS:
        g = yv[y]["year"]
        print(y, {k: (round(g[k], 3) if isinstance(g[k], float) else g[k]) for k in (
            "days_valid_carbon", "mean_overlap_green", "share_days_mostly_outside",
            "carbon_saving", "carbon_saving_pct", "price_saving", "carbon_captured_by_price",
            "mean_spearman_day", "carbon_captured_by_price_night", "share_days_mostly_outside_night",
            "fixedbest_start", "ci_fixedbest", "fixedbest_share", "mean_ci_Gfc", "gfc_share")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
