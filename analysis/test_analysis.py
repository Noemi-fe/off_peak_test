"""Unit tests for analysis.py on small synthetic cases.  Run: python3 -I analysis/test_analysis.py"""

import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A  # noqa: E402

import pandas as pd  # noqa: E402

NORMAL = dt.date(2026, 6, 15)    # BST, 48 periods
SPRING = dt.date(2026, 3, 29)    # clocks forward at 01:00 GMT: 46 periods
AUTUMN = dt.date(2026, 10, 25)   # clocks back at 02:00 BST: 50 periods


def const(starts, v):
    return {t: v for t in starts}


def ramp(starts):
    """Value = 100 + index: strictly increasing, so the lowest 10 are the first 10."""
    return {t: 100.0 + i for i, t in enumerate(starts)}


def full_range(d):
    """Every UTC start from N(D)'s beginning to the end of day D."""
    return A.utc_range(A.night_starts(d)[0], A.day_starts(d)[-1] + A.HALF)


class TestGrid(unittest.TestCase):
    def test_day_sizes(self):
        self.assertEqual(len(A.day_starts(NORMAL)), 48)
        self.assertEqual(len(A.day_starts(SPRING)), 46)
        self.assertEqual(len(A.day_starts(AUTUMN)), 50)
        # winter day in GMT: local midnight == UTC midnight
        self.assertEqual(A.day_starts(dt.date(2026, 1, 10))[0],
                         dt.datetime(2026, 1, 10, 0, 0, tzinfo=A.UTC))
        # summer day in BST: local midnight == 23:00 UTC the day before
        self.assertEqual(A.day_starts(NORMAL)[0], dt.datetime(2026, 6, 14, 23, 0, tzinfo=A.UTC))

    def window(self, d):
        return [A.label_of(t) for t in A.day_starts(d) if A.in_window(A.label_of(t))]

    def test_window_normal(self):
        self.assertEqual(self.window(NORMAL), ["00:30", "01:00", "01:30", "02:00", "02:30",
                                               "03:00", "03:30", "04:00", "04:30", "05:00"])

    def test_window_spring_is_8(self):
        w = self.window(SPRING)
        self.assertEqual(len(w), 8)
        self.assertNotIn("01:00", w)
        self.assertNotIn("01:30", w)

    def test_window_autumn_is_12(self):
        w = self.window(AUTUMN)
        self.assertEqual(len(w), 12)
        self.assertEqual(w.count("01:00"), 2)
        self.assertEqual(w.count("01:30"), 2)

    def test_night_sizes_cross_midnight(self):
        N = A.night_starts(NORMAL)
        self.assertEqual(len(N), 28)                          # 14 hours
        self.assertEqual(A.label_of(N[0]), "18:00")
        self.assertEqual(N[0].astimezone(A.LON).date(), NORMAL - dt.timedelta(days=1))
        self.assertEqual(A.label_of(N[-1]), "07:30")
        self.assertEqual(len(A.night_starts(SPRING)), 26)
        self.assertEqual(len(A.night_starts(AUTUMN)), 30)


class TestDayMetrics(unittest.TestCase):
    def test_normal_day(self):
        S = A.day_starts(NORMAL)
        # CI: greenest 10 are exactly the window W -> overlap 1
        ci = const(full_range(NORMAL), 300.0)
        for t in S:
            if A.in_window(A.label_of(t)):
                ci[t] = 50.0
        # price: cheapest 10 are 11:00-15:30 -> overlap_cheap 0
        price = const(full_range(NORMAL), 80.0)
        for t in S:
            if "11:00" <= A.label_of(t) <= "15:30":
                price[t] = 10.0
        m, s = A.day_metrics(NORMAL, ci, price)
        self.assertTrue(m["carbon_valid"] and m["price_valid"])
        self.assertEqual(m["n_window"], 10)
        self.assertEqual(m["overlap_green"], 1.0)
        self.assertEqual(m["overlap_cheap"], 0.0)
        self.assertEqual(m["ci_W"], 50.0)
        self.assertEqual(m["ci_G"], 50.0)
        self.assertEqual(m["ci_C"], 300.0)
        self.assertEqual(m["p_W"], 80.0)
        self.assertEqual(m["p_C"], 10.0)
        self.assertEqual(m["p_G"], 80.0)
        self.assertEqual(m["best_block_start"], "00:30")
        self.assertEqual(m["best_block_ci"], 50.0)

    def test_spearman(self):
        S = A.day_starts(NORMAL)
        ci, price = ramp(S), ramp(S)
        m, _ = A.day_metrics(NORMAL, ci, price)
        self.assertAlmostEqual(m["spearman_day"], 1.0)
        price = {t: -v for t, v in price.items()}
        m, _ = A.day_metrics(NORMAL, ci, price)
        self.assertAlmostEqual(m["spearman_day"], -1.0)
        self.assertIsNone(A.spearman([1, 1, 1], [1, 2, 3]))

    def test_ties_go_to_earlier_start(self):
        rng = full_range(NORMAL)
        m, s = A.day_metrics(NORMAL, const(rng, 100.0), const(rng, 50.0))
        labels = sorted(s["labels"][t] for t in s["G"])
        self.assertEqual(labels, [f"{h:02d}:{mm:02d}" for h in range(5) for mm in (0, 30)])
        self.assertEqual(m["overlap_green"], 0.9)          # 00:30..04:30 in W, 00:00 not
        self.assertEqual(s["G"], s["C"])
        self.assertEqual(m["best_block_start"], "00:00")
        # overnight ties: earliest of N(D) = 18:00 on D-1 onwards, none in W
        self.assertEqual(m["overlap_green_night"], 0.0)

    def test_spring_day(self):
        S = A.day_starts(SPRING)
        ci = ramp(full_range(SPRING))
        price = ramp(full_range(SPRING))
        m, s = A.day_metrics(SPRING, ci, price)
        self.assertEqual(m["n_periods"], 46)
        self.assertEqual(m["n_window"], 8)
        # G = first 10 periods of the day: 00:00, 00:30, 02:00 .. 05:30 (no 01:00/01:30)
        g = [s["labels"][t] for t in S if t in s["G"]]
        self.assertEqual(g, ["00:00", "00:30", "02:00", "02:30", "03:00", "03:30",
                             "04:00", "04:30", "05:00", "05:30"])
        self.assertEqual(m["overlap_green"], 0.8)            # 00:30 + 02:00..05:00
        self.assertIsNotNone(m["ci_W"])                      # 8 W periods: just enough

    def test_spring_window_needs_all_8(self):
        S = A.day_starts(SPRING)
        ci = ramp(full_range(SPRING))
        w = [t for t in S if A.in_window(A.label_of(t))]
        del ci[w[0]]                                         # 7 W periods with data
        m, _ = A.day_metrics(SPRING, ci, ci)
        self.assertTrue(m["carbon_valid"])
        self.assertIsNone(m["ci_W"])
        self.assertIsNone(m["p_W"])

    def test_autumn_day(self):
        S = A.day_starts(AUTUMN)
        ci = const(full_range(AUTUMN), 200.0)
        W = [t for t in S if A.in_window(A.label_of(t))]
        for t in W[:10]:
            ci[t] = 10.0
        for t in W[10:]:
            ci[t] = 20.0
        m, s = A.day_metrics(AUTUMN, ci, ci)
        self.assertEqual(m["n_periods"], 50)
        self.assertEqual(m["n_window"], 12)
        self.assertEqual(m["overlap_green"], 1.0)
        self.assertAlmostEqual(m["ci_W"], (10 * 10 + 2 * 20) / 12)
        self.assertEqual(m["ci_G"], 10.0)

    def test_missing_values_and_validity(self):
        S = A.day_starts(NORMAL)
        ci = ramp(full_range(NORMAL))
        price = ramp(full_range(NORMAL))
        for t in S[-8:]:                                    # 40 left: still valid
            del ci[t]
        m, _ = A.day_metrics(NORMAL, ci, price)
        self.assertTrue(m["carbon_valid"])
        self.assertEqual(m["n_ci"], 40)
        del ci[S[-9]]                                       # 39 left: invalid
        m, _ = A.day_metrics(NORMAL, ci, price)
        self.assertFalse(m["carbon_valid"])
        self.assertIsNone(m["overlap_green"])
        self.assertIsNone(m["ci_C"])                        # mixed metric needs both
        self.assertIsNone(m["spearman_day"])
        self.assertIsNotNone(m["p_C"])                      # price side unaffected

    def test_missing_period_not_chosen_and_block_skips_gaps(self):
        S = A.day_starts(NORMAL)
        ci = ramp(full_range(NORMAL))
        del ci[S[0]]
        m, s = A.day_metrics(NORMAL, ci, ci)
        self.assertNotIn(S[0], s["G"])
        self.assertEqual(len(s["G"]), 10)
        self.assertEqual(m["best_block_start"], "00:30")

    def test_load_rules(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, "c.csv")
            with open(c, "w") as f:
                f.write("start_utc,end_utc,actual,forecast\n"
                        "2026-01-01T00:00Z,2026-01-01T00:30Z,100,90\n"
                        "2026-01-01T00:30Z,2026-01-01T01:00Z,,95\n"
                        "2026-01-01T01:00Z,2026-01-01T01:30Z,,\n")
            ci, st = A.load_carbon(c)
            self.assertEqual(len(ci), 2)
            self.assertEqual(st["forecast_fallbacks"], 1)
            self.assertEqual(st["both_null"], 1)
            p = os.path.join(d, "p.csv")
            with open(p, "w") as f:
                f.write("start_utc,settlement_date,settlement_period,price_gbp_mwh,volume_mwh\n"
                        "2026-01-01T00:00:00Z,2026-01-01,1,50.5,100\n"
                        "2026-01-01T00:30:00Z,2026-01-01,2,0.0,0.0\n"
                        "2026-01-01T01:00:00Z,2026-01-01,3,0.0,12\n")
            pr, st = A.load_mid(p)
            self.assertEqual(sorted(pr.values()), [0.0, 50.5])  # price 0 with volume kept
            self.assertEqual(st["zero_volume_treated_missing"], 1)


class TestOvernight(unittest.TestCase):
    def test_evening_greener_than_window(self):
        N = A.night_starts(NORMAL)
        rng = full_range(NORMAL)
        ci = const(rng, 200.0)
        evening = [t for t in N if t < A.day_starts(NORMAL)[0]]
        self.assertEqual(len(evening), 12)                  # 18:00..23:30 on D-1
        for t in evening:
            ci[t] = 10.0
        m, s = A.day_metrics(NORMAL, ci, const(rng, 50.0))
        self.assertTrue(m["night_carbon_valid"])
        self.assertTrue(s["Gn"] <= set(evening))
        self.assertEqual(m["overlap_green_night"], 0.0)
        self.assertEqual(m["ci_Gn"], 10.0)

    def test_night_validity(self):
        N = A.night_starts(NORMAL)
        rng = full_range(NORMAL)
        ci = const(rng, 100.0)
        for t in N[:5]:                                     # 23 of 28 left: invalid
            del ci[t]
        m, _ = A.day_metrics(NORMAL, ci, const(rng, 1.0))
        self.assertFalse(m["night_carbon_valid"])
        self.assertIsNone(m["overlap_green_night"])
        self.assertIsNone(m["ci_Cn"])
        self.assertTrue(m["night_price_valid"])


class TestHeatmap(unittest.TestCase):
    def test_double_label_and_missing_label(self):
        months = A.month_list(dt.date(2025, 12, 1))
        rows, sets = [], {}
        # October day: the second 01:00 and both 01:30 periods are greenest, plus others
        S = A.day_starts(AUTUMN)
        ci = const(full_range(AUTUMN), 200.0)
        lab = [A.label_of(t) for t in S]
        idx = [i for i, l in enumerate(lab) if l in ("01:00", "01:30")]   # 4 periods
        ci[S[idx[2]]] = 1.0          # second 01:00
        ci[S[idx[1]]] = 1.0          # first 01:30
        ci[S[idx[3]]] = 1.0          # second 01:30
        m, s = A.day_metrics(AUTUMN, ci, ci)
        rows.append(m)
        sets[m["date"]] = s
        # March day, plain ramp
        m2, s2 = A.day_metrics(SPRING, ramp(full_range(SPRING)), ramp(full_range(SPRING)))
        rows.append(m2)
        sets[m2["date"]] = s2
        h = A.heatmap(rows, sets, "G", "carbon_valid", months)
        oc, mar = months.index("2026-10"), months.index("2026-03")
        j01, j0130 = A.SLOTS.index("01:00"), A.SLOTS.index("01:30")
        # October: each double label counts once in numerator and once in denominator
        self.assertEqual(h["days"][oc][j01], 1)
        self.assertEqual(h["share"][oc][j01], 1.0)
        self.assertEqual(h["share"][oc][j0130], 1.0)
        # March: 01:00 and 01:30 do not exist -> no denominator, share None
        self.assertEqual(h["days"][mar][j01], 0)
        self.assertIsNone(h["share"][mar][j01])
        self.assertEqual(h["days"][mar][A.SLOTS.index("02:00")], 1)
        self.assertEqual(h["share"][mar][A.SLOTS.index("02:00")], 1.0)
        # Shares sum to 10 green periods on the March day (all labels distinct)
        self.assertAlmostEqual(sum(x or 0 for x in h["share"][mar]), 10.0)


class TestAggregate(unittest.TestCase):
    def test_saving_and_captured(self):
        df = pd.DataFrame({"ci_W": [100.0, 200.0, None], "ci_G": [50.0, 100.0, 1.0],
                           "ci_C": [75.0, 150.0, 1.0]})
        a, pct, n = A.saving(df, "ci_W", "ci_G")
        self.assertEqual((a, n), (75.0, 2))                 # same-days rule drops row 3
        self.assertAlmostEqual(pct, 50.0)
        r, n = A.captured(df, "ci_W", "ci_C", "ci_G")
        self.assertAlmostEqual(r, 0.5)


def frame(days):
    """Per-day DataFrame with the fixed-window columns, as main() builds it."""
    rows, fws = [], []
    for d, ci, price, fc in days:
        m, s = A.day_metrics(d, ci, price, fc)
        rows.append(m)
        fws.append(s["fw"])
    df = pd.DataFrame(rows)
    fw = pd.DataFrame(fws, columns=A.FW_COLS, index=df.index, dtype=float)
    return pd.concat([df, fw], axis=1)


class TestFixedWindow(unittest.TestCase):
    def test_starts(self):
        self.assertEqual(len(A.FIXED_STARTS), 39)
        self.assertEqual((A.FIXED_STARTS[0], A.FIXED_STARTS[-1]), ("00:00", "19:00"))

    def test_normal_day_and_w_equivalence(self):
        S = A.day_starts(NORMAL)
        ci = ramp(S)                                     # value = 100 + position in the day
        m, s = A.day_metrics(NORMAL, ci, ci)
        fw = s["fw"]
        for i, st in enumerate(A.FIXED_STARTS):          # ramp: mean of positions i..i+9
            self.assertAlmostEqual(fw[i], 100.0 + i + 4.5)
        self.assertAlmostEqual(fw[A.FIXED_STARTS.index("00:30")], m["ci_W"])
        self.assertEqual(len(S), 48)

    def test_spring_day_skips_missing_labels(self):
        S = A.day_starts(SPRING)
        ci = {t: float(i) for i, t in enumerate(S)}       # value = position in the day
        m, s = A.day_metrics(SPRING, ci, ci)
        fw = s["fw"]
        # 00:00 window: labels 00:00..04:30, 01:00/01:30 absent -> positions 0,1,2..7
        self.assertAlmostEqual(fw[0], sum(range(8)) / 8)
        self.assertAlmostEqual(fw[A.FIXED_STARTS.index("00:30")], m["ci_W"])
        # 02:00 window is unaffected: 10 periods, positions 2..11
        self.assertAlmostEqual(fw[A.FIXED_STARTS.index("02:00")], sum(range(2, 12)) / 10)

    def test_autumn_day_uses_both_occurrences(self):
        S = A.day_starts(AUTUMN)
        ci = {t: float(i) for i, t in enumerate(S)}
        m, s = A.day_metrics(AUTUMN, ci, ci)
        fw = s["fw"]
        self.assertAlmostEqual(fw[0], sum(range(12)) / 12)   # 00:00..04:30 = 12 periods
        self.assertAlmostEqual(fw[A.FIXED_STARTS.index("00:30")], m["ci_W"])
        self.assertAlmostEqual(fw[A.FIXED_STARTS.index("03:00")], sum(range(8, 18)) / 10)

    def test_window_with_too_few_periods_is_undefined(self):
        S = A.day_starts(NORMAL)
        ci = ramp(full_range(NORMAL))
        for t in S[22:25]:                                # 11:00, 11:30, 12:00 missing
            del ci[t]
        _, s = A.day_metrics(NORMAL, ci, ci)
        self.assertIsNone(s["fw"][A.FIXED_STARTS.index("11:00")])     # 7 left
        self.assertIsNotNone(s["fw"][A.FIXED_STARTS.index("12:30")])  # untouched

    def test_best_fixed_and_share(self):
        # Day 1: midday 11:00-15:30 at 50, rest 200. Day 2: the same but 12:00-16:30.
        days = []
        for d, lo, hi in ((NORMAL, "11:00", "15:30"),
                          (NORMAL + dt.timedelta(days=1), "12:00", "16:30")):
            ci = const(full_range(d), 200.0)
            for t in A.day_starts(d):
                if lo <= A.label_of(t) <= hi:
                    ci[t] = 50.0
            days.append((d, ci, ci, None))
        df = frame(days)
        r = A.best_fixed(df)
        # 11:00 -> (50 + 0.8*50+0.2*200)/2 = 65; 11:30 and 12:00 also 65 -> earliest wins
        self.assertEqual(r["fixedbest_start"], "11:00")
        self.assertAlmostEqual(r["ci_fixedbest"], 65.0)
        self.assertEqual(r["fixedbest_days"], 2)
        # ci_W = 200, ci_G = 50 -> share = (200 - 65) / 150
        self.assertAlmostEqual(r["fixedbest_share"], 135 / 150)
        self.assertAlmostEqual(r["fixedbest_saving"], 135.0)

    def test_best_fixed_is_w_when_w_is_greenest(self):
        ci = const(full_range(NORMAL), 200.0)
        for t in A.day_starts(NORMAL):
            if A.in_window(A.label_of(t)):
                ci[t] = 50.0
        r = A.best_fixed(frame([(NORMAL, ci, ci, None)]))
        self.assertEqual(r["fixedbest_start"], "00:30")
        self.assertEqual(r["fixedbest_saving"], 0.0)
        self.assertIsNone(r["fixedbest_share"])              # ci_W == ci_G: no denominator

    def test_fixed_schedule(self):
        df = pd.DataFrame({"ci_W": [100.0, 100.0], "ci_G": [50.0, 50.0],
                           "fw_00:00": [90.0, 60.0], "fw_10:00": [60.0, 95.0]})
        r = A.fixed_schedule(df, ["10:00", "00:00"])
        self.assertAlmostEqual(r["ci"], 60.0)
        self.assertAlmostEqual(r["share"], 0.8)
        self.assertEqual(r["days"], 2)


class TestForecastRanked(unittest.TestCase):
    def test_forecast_wrong_scored_on_actual(self):
        S = A.day_starts(NORMAL)
        ci = const(full_range(NORMAL), 200.0)              # actual: midday greenest
        for t in S:
            if "11:00" <= A.label_of(t) <= "15:30":
                ci[t] = 50.0
        fc = const(full_range(NORMAL), 200.0)              # forecast: night greenest
        for t in S:
            if A.in_window(A.label_of(t)):
                fc[t] = 10.0
        m, s = A.day_metrics(NORMAL, ci, ci, fc)
        self.assertEqual(m["ci_Gfc"], 200.0)               # scored on actual, not forecast
        self.assertEqual(m["ci_G"], 50.0)
        self.assertEqual(m["overlap_gfc_g"], 0.0)
        self.assertEqual(s["Gfc"], s["W"])
        m, s = A.day_metrics(NORMAL, ci, ci, ci)           # perfect forecast -> Gfc == G
        self.assertEqual(s["Gfc"], s["G"])
        self.assertEqual(m["ci_Gfc"], m["ci_G"])
        self.assertEqual(m["overlap_gfc_g"], 1.0)

    def test_forecast_validity(self):
        S = A.day_starts(NORMAL)
        ci = ramp(full_range(NORMAL))
        m, _ = A.day_metrics(NORMAL, ci, ci)               # no forecast given
        self.assertIsNone(m["ci_Gfc"])
        self.assertEqual(m["n_forecast"], 0)
        fc = dict(ci)
        for t in S[:9]:                                    # 39 forecasts left: invalid
            del fc[t]
        m, _ = A.day_metrics(NORMAL, ci, ci, fc)
        self.assertIsNone(m["ci_Gfc"])
        fc[S[0]] = ci[S[0]]                                # 40: valid
        m, _ = A.day_metrics(NORMAL, ci, ci, fc)
        self.assertIsNotNone(m["ci_Gfc"])

    def test_gfc_share_and_ratio_flag(self):
        days = []
        for i, gap in enumerate((30.0, 30.0)):
            d = NORMAL + dt.timedelta(days=i)
            S = A.day_starts(d)
            ci = const(full_range(d), 100.0)
            for t in S:
                lab = A.label_of(t)
                if A.in_window(lab):
                    ci[t] = 100.0 + gap                     # W dirtier than the rest
                elif "11:00" <= lab <= "15:30":
                    ci[t] = 100.0 - gap                     # G at 70
            fc = dict(ci)
            if i == 1:                                     # day 2: forecast picks 17:00-21:30
                for t in S:
                    if "17:00" <= A.label_of(t) <= "21:30":
                        fc[t] = 0.0
            days.append((d, ci, ci, fc))
        g = A.aggregate(frame(days))
        self.assertAlmostEqual(g["carbon_saving"], 60.0)   # 130 - 70
        self.assertAlmostEqual(g["mean_ci_Gfc"], 85.0)     # (70 + 100) / 2
        self.assertAlmostEqual(g["gfc_share"], 45 / 60)
        self.assertEqual(g["gfc_days"], 2)
        self.assertFalse(g["ratio_unstable"])
        # same shape with a 9 g gap -> saving 18 g < 20 -> flagged
        for d, ci, _, fc in days:
            for t in A.day_starts(d):
                lab = A.label_of(t)
                if A.in_window(lab):
                    ci[t] = fc[t] = 109.0
                elif "11:00" <= lab <= "15:30":
                    ci[t] = fc[t] = 91.0
        g = A.aggregate(frame(days))
        self.assertAlmostEqual(g["carbon_saving"], 18.0)
        self.assertTrue(g["ratio_unstable"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
