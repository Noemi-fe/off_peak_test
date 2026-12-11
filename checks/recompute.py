"""Independent recompute of the off-peak analysis, written from the spec alone.
Run: python3 -I checks/recompute.py   (writes checks/recompute_out.json and checks/compare.json)
"""
import json, math, os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ = "Europe/London"
K = 10

# ---------------- load ----------------
car = pd.read_csv(f"{BASE}/data/carbon_halfhourly.csv")
mid = pd.read_csv(f"{BASE}/data/mid_halfhourly.csv")
car["t"] = pd.to_datetime(car["start_utc"], utc=True)
mid["t"] = pd.to_datetime(mid["start_utc"], utc=True)
car["ci"] = car["actual"].where(car["actual"].notna(), car["forecast"])
n_fallback = int((car["actual"].isna() & car["forecast"].notna()).sum())
n_ci_missing = int(car["ci"].isna().sum())
mid["price"] = mid["price_gbp_mwh"].where(mid["volume_mwh"] != 0)

grid = pd.DataFrame({"t": pd.date_range("2023-12-01T00:00Z", "2026-11-30T23:30Z", freq="30min")})
grid = grid.merge(car[["t", "ci"]], on="t", how="left").merge(mid[["t", "price"]], on="t", how="left")
loc = grid["t"].dt.tz_convert(TZ)
grid["date"] = loc.dt.strftime("%Y-%m-%d")
grid["clock"] = loc.dt.strftime("%H:%M")
grid["mins"] = loc.dt.hour * 60 + loc.dt.minute
grid["loc"] = loc
grid["inW"] = (grid["mins"] >= 30) & (grid["mins"] < 330)
grid["ci"] = grid["ci"].astype(float)
grid["price"] = grid["price"].astype(float)

def year_of(date):
    y, m = int(date[:4]), int(date[5:7])
    ys = y if m == 12 else y - 1   # year starting Dec of ys
    return {2023: "Y1", 2024: "Y2", 2025: "Y3"}[ys]

def lowest(vals, idx_mask=None):
    """indices (positions in vals) of the K lowest non-NaN values, ties -> earlier."""
    ok = np.where(~np.isnan(vals))[0]
    order = ok[np.argsort(vals[ok], kind="stable")]
    return order[:K]

def mean_or_nan(x):
    x = np.asarray(x, float)
    return float(np.nanmean(x)) if np.any(~np.isnan(x)) else float("nan")

rows = []
by_date = {d: g.reset_index(drop=True) for d, g in grid.groupby("date", sort=True)}
dates = sorted(by_date)
# Heatmap accumulators: (year, month_key, slot) -> [count_in_G, denom]
hm_g = {}
hm_c = {}

for d in dates:
    g = by_date[d]
    n = len(g)
    ci = g["ci"].values; pr = g["price"].values; W = g["inW"].values
    n_ci = int((~np.isnan(ci)).sum()); n_pr = int((~np.isnan(pr)).sum())
    cv = n_ci >= 40; pv = n_pr >= 40
    r = dict(date=d, year=year_of(d), month=d[:7], n=n, nW=int(W.sum()), n_ci=n_ci, n_pr=n_pr,
             carbon_valid=cv, price_valid=pv)
    Gi = lowest(ci) if cv else None
    Ci = lowest(pr) if pv else None
    if cv:
        gm = np.zeros(n, bool); gm[Gi] = True
        r["overlap_green"] = (gm & W).sum() / K
        r["ci_G"] = float(ci[Gi].mean())
        wci = ci[W]
        r["ci_W"] = float(np.nanmean(wci)) if (~np.isnan(wci)).sum() >= 8 else np.nan
        # heatmap G (labels): label counts once if either period in G
        lab_in = {}
        for lab, flag in zip(g["clock"].values, gm):
            lab_in[lab] = lab_in.get(lab, False) or bool(flag)
        for lab, flag in lab_in.items():
            a = hm_g.setdefault((r["year"], r["month"], lab), [0, 0]); a[0] += int(flag); a[1] += 1
    if pv:
        cm = np.zeros(n, bool); cm[Ci] = True
        r["overlap_cheap"] = (cm & W).sum() / K
        r["p_C"] = float(pr[Ci].mean())
        wp = pr[W]
        r["p_W"] = float(np.nanmean(wp)) if (~np.isnan(wp)).sum() >= 8 else np.nan
        lab_in = {}
        for lab, flag in zip(g["clock"].values, cm):
            lab_in[lab] = lab_in.get(lab, False) or bool(flag)
        for lab, flag in lab_in.items():
            a = hm_c.setdefault((r["year"], r["month"], lab), [0, 0]); a[0] += int(flag); a[1] += 1
    if cv and pv:
        r["ci_C"] = float(ci[Ci].mean()); r["p_G"] = float(pr[Gi].mean())
    # overnight
    dt = pd.Timestamp(d)
    lo = (dt - pd.Timedelta(days=1) + pd.Timedelta(hours=18)).tz_localize(TZ)
    hi = (dt + pd.Timedelta(hours=8)).tz_localize(TZ)
    gl = grid["loc"]
    nm = ((gl >= lo) & (gl < hi)).values
    # N(D) comes from the full grid (can include previous day's evening)
    nci = grid["ci"].values[nm]; npr = grid["price"].values[nm]
    nW = (grid["date"].values[nm] == d) & grid["inW"].values[nm]   # W(D): periods of D in window
    r["n_night"] = int(nm.sum())
    ncv = (~np.isnan(nci)).sum() >= 24; npv = (~np.isnan(npr)).sum() >= 24
    r["night_carbon_valid"] = bool(ncv); r["night_price_valid"] = bool(npv)
    if ncv:
        Gn = lowest(nci); m = np.zeros(len(nci), bool); m[Gn] = True
        r["overlap_green_night"] = (m & nW).sum() / K
        r["ci_Gn"] = float(nci[Gn].mean())
    if npv:
        Cn = lowest(npr); m2 = np.zeros(len(npr), bool); m2[Cn] = True
        r["overlap_cheap_night"] = (m2 & nW).sum() / K
        r["p_Cn"] = float(npr[Cn].mean())
    if ncv and npv:
        r["ci_Cn"] = float(nci[Cn].mean()); r["p_Gn"] = float(npr[Gn].mean())
    rows.append(r)

D = pd.DataFrame(rows)
for c in ["overlap_green","overlap_cheap","ci_W","ci_G","ci_C","p_W","p_C","p_G","overlap_green_night",
          "overlap_cheap_night","ci_Gn","ci_Cn","p_Cn","p_Gn"]:
    if c not in D: D[c] = np.nan

def agg(df):
    o = {}
    o["days_total"] = int(len(df))
    o["days_valid_carbon"] = int(df.carbon_valid.sum())
    o["days_valid_price"] = int(df.price_valid.sum())
    o["days_valid_both"] = int((df.carbon_valid & df.price_valid).sum())
    o["days_excluded_carbon"] = int((~df.carbon_valid).sum())
    o["days_excluded_price"] = int((~df.price_valid).sum())
    o["mean_overlap_green"] = df.overlap_green.mean()
    o["mean_ci_W"] = df.ci_W.mean(); o["mean_ci_G"] = df.ci_G.mean()
    o["mean_p_W"] = df.p_W.mean(); o["mean_p_C"] = df.p_C.mean()
    cd = df.dropna(subset=["ci_W", "ci_G", "ci_C"])
    o["carbon_captured_by_price"] = (cd.ci_W.mean() - cd.ci_C.mean()) / (cd.ci_W.mean() - cd.ci_G.mean())
    o["share_days_mostly_outside"] = float((df.overlap_green[df.carbon_valid] < 0.5).mean())
    o["mean_overlap_green_night"] = df.overlap_green_night.mean()
    o["days_valid_night_carbon"] = int(df.night_carbon_valid.sum())
    return o

out = {"meta": {"n_fallback_ci": n_fallback, "n_ci_missing_rows": n_ci_missing, "days": len(D)}, "Y3_months": {}, "years": {}}
y3 = D[D.year == "Y3"]
for m, g in y3.groupby("month", sort=True):
    out["Y3_months"][m] = agg(g)
for y in ["Y1", "Y2", "Y3"]:
    out["years"][y] = agg(D[D.year == y])

slots = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]
def hm_row(store, y, m):
    return [ (store[(y, m, s)][0] / store[(y, m, s)][1]) if (y, m, s) in store else None for s in slots ]
out["heatmap_green_Y3"] = {m: hm_row(hm_g, "Y3", m) for m in ["2026-01", "2026-06"]}
out["heatmap_cheap_Y3"] = {m: hm_row(hm_c, "Y3", m) for m in ["2026-01", "2026-06"]}

def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list): return [clean(v) for v in o]
    if isinstance(o, float) and math.isnan(o): return None
    if isinstance(o, (np.floating,)): return None if np.isnan(o) else float(o)
    if isinstance(o, (np.integer,)): return int(o)
    return o
out = clean(out)
json.dump(out, open(f"{BASE}/checks/recompute_out.json", "w"), indent=1)
D.to_csv(f"{BASE}/checks/recompute_daily.csv", index=False)

# ---------------- compare ----------------
res = json.load(open(f"{BASE}/results/results.json"))
mism = []; n_cmp = 0; n_exact = 0; n_round_only = 0
KEYS = ["days_valid_carbon","days_valid_price","days_valid_both","mean_overlap_green","mean_ci_W","mean_ci_G",
        "mean_p_W","mean_p_C","carbon_captured_by_price","share_days_mostly_outside","mean_overlap_green_night"]

def cmp(label, mine, theirs):
    global n_cmp, n_exact, n_round_only
    n_cmp += 1
    if mine is None and theirs is None: n_exact += 1; return
    if mine is None or theirs is None:
        mism.append((label, mine, theirs)); return
    tol = 1e-6 * max(abs(mine), abs(theirs), 1e-300)
    if abs(mine - theirs) <= tol or mine == theirs: n_exact += 1; return
    if abs(round(mine, 4) - theirs) < 1e-9: n_round_only += 1; return   # results.json is rounded to 4 dp by design
    mism.append((label, mine, theirs))

for m, mine in out["Y3_months"].items():
    th = next(x for x in res["years"]["Y3"]["months"] if x["month"] == m)
    for k in KEYS: cmp(f"Y3 {m} {k}", mine[k], th[k])
for y in ["Y1", "Y2", "Y3"]:
    ks = KEYS if y == "Y3" else ["mean_overlap_green", "carbon_captured_by_price"]
    for k in ks: cmp(f"{y} year {k}", out["years"][y][k], res["years"][y]["year"][k])
mk = res["years"]["Y3"]["month_keys"]
for store_name, rk in (("heatmap_green_Y3", "heatmap_green"), ("heatmap_cheap_Y3", "heatmap_cheap")):
    for m, row in out[store_name].items():
        th = res["years"]["Y3"][rk]["share"][mk.index(m)]
        for s, a, b in zip(slots, row, th): cmp(f"Y3 {rk} {m} {s}", a, b)
json.dump(dict(n_compared=n_cmp, n_exact=n_exact, n_match_after_4dp_rounding=n_round_only,
               mismatches=[dict(label=a, recompute=b, results=c) for a, b, c in mism]),
          open(f"{BASE}/checks/compare.json", "w"), indent=1)
print("compared", n_cmp, "exact(1e-6)", n_exact, "match only after 4dp rounding", n_round_only, "mismatches", len(mism))
for x in mism: print(x)
print(json.dumps(out["meta"]))
