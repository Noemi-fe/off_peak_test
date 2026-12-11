"""Independent recompute of the best-fixed-window (and forecast-ranked) figures, written from the spec only
(analysis.py was not read). Run: python3 -I checks/recompute_fixed.py  -> writes checks/recompute_fixed_out.json
Spec used: fixed window = 10 consecutive half-hour slots, local clock start s in 00:00..19:00 (39 starts);
a day's window mean needs >=8 CI values; a day counts only if ci_W (off-peak 00:30-05:30, >=8 values),
ci_G (ten lowest CI of the day, >=40 CI values) and all 39 window means exist. Month best start = lowest mean
over those days. saving = mean(ci_W) - mean(ci_fixed) over the same days; share = saving / (mean ci_W - mean ci_G).
Forecast-ranked: ten lowest forecast values (day needs >=40 forecasts and >=40 actuals), scored on actual CI.
"""
import json, os
import numpy as np, pandas as pd
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
car = pd.read_csv(f"{BASE}/data/carbon_halfhourly.csv")
car["t"] = pd.to_datetime(car["start_utc"], utc=True)
g = pd.DataFrame({"t": pd.date_range("2023-12-01T00:00Z", "2026-11-30T23:30Z", freq="30min")}).merge(
    car[["t", "actual", "forecast"]], on="t", how="left")
loc = g["t"].dt.tz_convert("Europe/London")
g["date"] = loc.dt.strftime("%Y-%m-%d"); g["mins"] = (loc.dt.hour * 60 + loc.dt.minute).values
starts = list(range(0, 19 * 60 + 1, 30))
rows = []
for d, x in g.groupby("date", sort=True):
    if not ("2025-12-01" <= d <= "2026-11-30"): continue
    a = x["actual"].values.astype(float); f = x["forecast"].values.astype(float); m = x["mins"].values
    r = {"date": d, "month": d[:7]}
    ok_a = ~np.isnan(a)
    W = (m >= 30) & (m < 330)
    r["ci_W"] = a[W & ok_a].mean() if (W & ok_a).sum() >= 8 else np.nan
    if ok_a.sum() >= 40:
        r["ci_G"] = np.sort(a[ok_a])[:10].mean()
        # ties do not matter for a mean of the ten lowest values
    else:
        r["ci_G"] = np.nan
    for s in starts:
        sel = (m >= s) & (m < s + 300) & ok_a
        r[f"w{s}"] = a[sel].mean() if sel.sum() >= 8 else np.nan
    if ok_a.sum() >= 40 and (~np.isnan(f)).sum() >= 40:
        # rank on forecast, ties -> earlier half-hour, score on actual (actual may be missing at a pick: use nanmean)
        idx = np.where(~np.isnan(f))[0]
        pick = idx[np.argsort(f[idx], kind="stable")][:10]
        r["ci_Gfc"] = np.nanmean(a[pick]) if (~np.isnan(a[pick])).any() else np.nan
    else:
        r["ci_Gfc"] = np.nan
    rows.append(r)
D = pd.DataFrame(rows)
wcols = [f"w{s}" for s in starts]
D["valid"] = D[["ci_W", "ci_G"] + wcols].notna().all(axis=1)
lab = lambda s: f"{s//60:02d}:{s%60:02d}"

def best(df):
    df = df[df.valid]
    means = df[wcols].mean()
    s = int(means.idxmin()[1:])
    ci_f = float(means.min()); ciw = df.ci_W.mean(); cig = df.ci_G.mean()
    return dict(start=lab(s), ci_fixedbest=ci_f, ci_W=ciw, ci_G=cig, saving=ciw - ci_f,
                carbon_saving=ciw - cig, share=(ciw - ci_f) / (ciw - cig), days=int(len(df)))

out = {"months": {}, "year": best(D)}
for mth, df in D.groupby("month"): out["months"][mth] = best(df)
seasons = {"DJF": ["2025-12", "2026-01", "2026-02"], "MAM": ["2026-03", "2026-04", "2026-05"],
           "JJA": ["2026-06", "2026-07", "2026-08"], "SON": ["2026-09", "2026-10", "2026-11"]}
out["seasons"] = {k: best(D[D.month.isin(v)]) for k, v in seasons.items()}
# seasonal schedule over the year: each day scored with its season's own best window
dv = D[D.valid].copy(); sched = []
for k, v in seasons.items():
    sub = dv[dv.month.isin(v)]; sc = "w" + str(int(out["seasons"][k]["start"][:2]) * 60 + int(out["seasons"][k]["start"][3:]))
    sched.append(sub[sc])
sched = pd.concat(sched); ciw = dv.ci_W.mean(); cig = dv.ci_G.mean()
out["seasonal_schedule"] = dict(ci=float(sched.mean()), saving=float(ciw - sched.mean()),
                                share=float((ciw - sched.mean()) / (ciw - cig)), days=int(len(sched)))
# forecast-ranked share over the year (days with all of ci_W, ci_G, ci_Gfc)
fv = D.dropna(subset=["ci_W", "ci_G", "ci_Gfc"])
out["gfc_year"] = dict(mean_ci_Gfc=float(fv.ci_Gfc.mean()), saving=float(fv.ci_W.mean() - fv.ci_Gfc.mean()),
                       share=float((fv.ci_W.mean() - fv.ci_Gfc.mean()) / (fv.ci_W.mean() - fv.ci_G.mean())), days=int(len(fv)))
json.dump(out, open(f"{BASE}/checks/recompute_fixed_out.json", "w"), indent=1)
for k in ("2026-06", "2026-01"): print(k, out["months"][k])
print("year", out["year"]); print("sched", out["seasonal_schedule"]); print("gfc", out["gfc_year"])
