"""Live spot check: 6 seeded random half-hours (2 per year), re-fetched from both APIs. Run: python3 -I checks/spotcheck.py"""
import json, os, random, time, urllib.request, urllib.error
import pandas as pd
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{BASE}/raw/spotcheck", exist_ok=True)
UA = {"User-Agent": "offpeak-analysis/1.0"}
car = pd.read_csv(f"{BASE}/data/carbon_halfhourly.csv")
mid = pd.read_csv(f"{BASE}/data/mid_halfhourly.csv")
car["t"] = pd.to_datetime(car.start_utc, utc=True); mid["t"] = pd.to_datetime(mid.start_utc, utc=True)
m = car.merge(mid, on="t", how="inner"); m = m[(m.volume_mwh > 0) & m.actual.notna()]
rng = random.Random(20261210)
picks = []
for lo, hi in (("2023-12-01", "2024-12-01"), ("2024-12-01", "2025-12-01"), ("2025-12-01", "2026-12-01")):
    pool = m[(m.t >= pd.Timestamp(lo, tz="UTC")) & (m.t < pd.Timestamp(hi, tz="UTC"))].reset_index(drop=True)
    for i in rng.sample(range(len(pool)), 2): picks.append(pool.iloc[i])
last = [0.0]
def get(url, path):
    for attempt in range(3):
        wait = 1.2 - (time.time() - last[0])
        if wait > 0: time.sleep(wait)
        last[0] = time.time()
        try:
            body = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            open(path, "wb").write(body); return json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500: time.sleep(2 ** (attempt + 1)); continue
            raise
    raise RuntimeError("failed " + url)
fmt = lambda t: t.strftime("%Y-%m-%dT%H:%MZ")
results = []; allok = True
for p in picks:
    t = p.t; t2 = t + pd.Timedelta(minutes=30); tag = t.strftime("%Y%m%dT%H%MZ")
    cj = get(f"https://api.carbonintensity.org.uk/intensity/{fmt(t)}/{fmt(t2)}", f"{BASE}/raw/spotcheck/carbon_{tag}.json")
    mj = get(f"https://data.elexon.co.uk/bmrs/api/v1/datasets/MID?from={fmt(t)}&to={fmt(t)}&dataProviders=APXMIDP&format=json", f"{BASE}/raw/spotcheck/mid_{tag}.json")
    cr = [x for x in cj["data"] if x["from"] == fmt(t)]
    mr = [x for x in mj["data"] if x["dataProvider"] == "APXMIDP" and x["startTime"].startswith(t.strftime("%Y-%m-%dT%H:%M"))]
    live_a = cr[0]["intensity"]["actual"] if cr else None; live_f = cr[0]["intensity"]["forecast"] if cr else None
    live_p = mr[0]["price"] if mr else None; live_v = mr[0]["volume"] if mr else None
    ok = (live_a == p.actual and live_f == p.forecast or (live_a == p.actual and pd.isna(p.forecast) and live_f is None)) \
         and live_p is not None and abs(live_p - p.price_gbp_mwh) < 1e-9 and abs(live_v - p.volume_mwh) < 1e-9
    allok &= bool(ok)
    results.append(dict(start_utc=fmt(t), csv_actual=int(p.actual), live_actual=live_a, csv_forecast=None if pd.isna(p.forecast) else int(p.forecast),
        live_forecast=live_f, csv_price=float(p.price_gbp_mwh), live_price=live_p, csv_volume=float(p.volume_mwh), live_volume=live_v,
        n_mid_rows_returned=len(mr), match=bool(ok)))
json.dump(dict(all_match=allok, seed=20261210, samples=results), open(f"{BASE}/checks/spotcheck_results.json", "w"), indent=1)
for r in results: print(r)
print("ALL MATCH" if allok else "MISMATCH")
