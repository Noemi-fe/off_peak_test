"""Independent recompute of the price figures added on 10 Dec 2026, written from the spec in
results/README.md only (analysis.py was not read). Run: python3 -I checks/recompute_price.py  -> writes checks/compare_price.json
Figures: mean_overlap_cheap, price_saving, price_saving_pct (Y3 months and year), from the per-day values of the
first independent recompute (checks/recompute_daily.csv, written by recompute.py), and mean_spearman_day (Y3 months
and year), recomputed here from the raw data: per day valid for both carbon and price (>=40 periods each), the
Spearman rank correlation (average ranks for ties) between CI and price over the half-hours that have both.
"""
import json, os
import numpy as np, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = pd.read_csv(f"{B}/checks/recompute_daily.csv", dtype={"date": str, "month": str})
D = D[D.year == "Y3"].copy()

# ---- Spearman per day, from the raw files
car = pd.read_csv(f"{B}/data/carbon_halfhourly.csv"); mid = pd.read_csv(f"{B}/data/mid_halfhourly.csv")
car["t"] = pd.to_datetime(car["start_utc"], utc=True); mid["t"] = pd.to_datetime(mid["start_utc"], utc=True)
car["ci"] = car["actual"].where(car["actual"].notna(), car["forecast"])
mid["price"] = mid["price_gbp_mwh"].where(mid["volume_mwh"] != 0)
g = pd.DataFrame({"t": pd.date_range("2025-11-30T00:00Z", "2026-12-01T00:00Z", freq="30min")})
g = g.merge(car[["t", "ci"]], on="t", how="left").merge(mid[["t", "price"]], on="t", how="left")
g["date"] = g["t"].dt.tz_convert("Europe/London").dt.strftime("%Y-%m-%d")
sp = {}
for d, x in g.groupby("date"):
    if not ("2025-12-01" <= d <= "2026-11-30"): continue
    ci = x["ci"].astype(float); pr = x["price"].astype(float)
    if ci.notna().sum() < 40 or pr.notna().sum() < 40: continue
    both = ci.notna() & pr.notna()
    a = ci[both].rank(method="average"); b = pr[both].rank(method="average")
    sp[d] = float(np.corrcoef(a, b)[0, 1])
D["spearman"] = D["date"].map(sp)

def agg(df):
    pc = df.dropna(subset=["p_W", "p_C"])
    ps = pc.p_W.mean() - pc.p_C.mean()
    return dict(mean_overlap_cheap=float(df.overlap_cheap.mean()), price_saving=float(ps),
                price_saving_pct=float(100 * ps / pc.p_W.mean()), price_saving_days=int(len(pc)),
                mean_spearman_day=float(df.spearman.mean()))

mine = {m: agg(x) for m, x in D.groupby("month")}
mine["year"] = agg(D)
r = json.load(open(f"{B}/results/results.json"))["years"]["Y3"]
n = 0; bad = []
for label, o in mine.items():
    th = r["year"] if label == "year" else next(x for x in r["months"] if x["month"] == label)
    for k, v in o.items():
        n += 1
        t = th[k]
        ok = (v == t) if isinstance(v, int) else (abs(round(v, 4) - t) < 1e-9 or abs(v - t) < 1e-6)
        if not ok: bad.append(dict(label=f"Y3 {label} {k}", recompute=v, results=t))
json.dump(dict(n_compared=n, mismatches=bad, recompute=mine), open(f"{B}/checks/compare_price.json", "w"), indent=1)
print("compared", n, "mismatches", len(bad))
for b in bad: print(b)
