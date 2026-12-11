import json, glob, os, collections
import pandas as pd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=[]
for f in sorted(glob.glob(R+"/raw/carbon/*.json")):
    for p in json.load(open(f))["data"]:
        rows.append((p["from"],p["to"],p["intensity"].get("actual"),p["intensity"].get("forecast"),os.path.basename(f)))
df=pd.DataFrame(rows,columns=["start_utc","end_utc","actual","forecast","src"])
total_raw=len(df)
lo,hi="2023-12-01T00:00Z","2026-12-01T00:00Z"
inr=df[(df.start_utc>=lo)&(df.start_utc<hi)]
outr=df[~df.index.isin(inr.index)]
g=inr.groupby("start_utc")
dupgroups=g.size()[g.size()>1]
disagree=[]
for s in dupgroups.index:
    sub=inr[inr.start_utc==s]
    if sub[["end_utc","actual","forecast"]].astype(str).nunique().max()>1: disagree.append((s,sub.values.tolist()))
out=inr.drop_duplicates("start_utc",keep="first").sort_values("start_utc")[["start_utc","end_utc","actual","forecast"]]
exp=pd.date_range("2023-12-01",periods=1096*48,freq="30min",tz="UTC").strftime("%Y-%m-%dT%H:%MZ")
missing=sorted(set(exp)-set(out.start_utc)); extra=sorted(set(out.start_utc)-set(exp))
out["actual"]=out.actual.astype("Int64"); out["forecast"]=out.forecast.astype("Int64")
out.to_csv(R+"/data/carbon_halfhourly.csv",index=False)
out["m"]=out.start_utc.str[:7]
na=out[out.actual.isna()].groupby("m").size()
nf=int(out.forecast.isna().sum())
bad=out[(out.actual<0)|(out.actual>600)|(out.forecast<0)|(out.forecast>600)]
L=[]
L.append("# Carbon intensity data integrity\n")
L.append("Source: NESO Carbon Intensity API, /intensity/{from}/{to}, 110 ten-day chunks, raw files in raw/carbon/ (manifest.csv has url, time, status, bytes, sha256).\n")
L.append(f"- Range: [2023-12-01T00:00Z, 2026-12-01T00:00Z), expected rows 1,096 days x 48 = {len(exp)}")
L.append(f"- Raw periods across all responses: {total_raw}; outside range (the period just before 'from' returned by each call): {len(outr)}; in range before dedup: {len(inr)}")
L.append(f"- Final rows: {len(out)} ({'matches' if len(out)==len(exp) else 'DOES NOT MATCH'} expected)")
L.append(f"- Missing half-hour starts: {len(missing)}" + (" -> "+", ".join(missing[:50]) + (" ..." if len(missing)>50 else "") if missing else ""))
L.append(f"- Unexpected starts (not on the expected grid): {len(extra)}")
L.append(f"- Duplicate starts in range: {len(dupgroups)} (these are chunk-boundary overlaps); duplicates that disagree on end/actual/forecast: {len(disagree)}")
for s,v in disagree[:20]: L.append(f"  - {s}: {v}")
L.append(f"- Out-of-range duplicate periods (before 'from') dropped: {len(outr)}; of these, not already present in range: {len(set(outr.start_utc)-set(out.start_utc))}")
L.append(f"- Null forecasts: {nf}")
L.append(f"- Null actuals: {int(out.actual.isna().sum())}")
if len(na):
    L.append("\nNull actuals per month:\n\n| month | nulls |\n|---|---|")
    for m,c in na.items(): L.append(f"| {m} | {c} |")
else: L.append("  (no null actuals in any month)")
L.append(f"\n- Actual: min {out.actual.min()}, max {out.actual.max()}, mean {out.actual.mean():.1f} gCO2/kWh")
L.append(f"- Forecast: min {out.forecast.min()}, max {out.forecast.max()}")
L.append(f"- Rows with actual or forecast below 0 or above 600: {len(bad)}")
for _,r in bad.head(30).iterrows(): L.append(f"  - {r.start_utc} actual={r.actual} forecast={r.forecast}")
open(R+"/data/carbon_integrity.md","w").write("\n".join(L)+"\n")
print("\n".join(L))
