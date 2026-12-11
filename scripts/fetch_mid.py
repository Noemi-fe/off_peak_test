"""Fetch Elexon Insights MID half-hourly, [2023-12-01T00:00Z, 2026-12-01T00:00Z).
API: from/to filter on startTime, BOTH ends inclusive, max span 7 days inclusive.
Chunks: from=D, to=D+7d-30min (336 half-hours each) -> no overlap, no gaps.
Raw responses saved unchanged; resumable (skips existing files)."""
import urllib.request, urllib.error, time, hashlib, csv, os, datetime as dt
BASE="https://data.elexon.co.uk/bmrs/api/v1/datasets/MID"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"raw","mid"); os.makedirs(OUT,exist_ok=True)
START=dt.datetime(2023,12,1); END=dt.datetime(2026,12,1)
fmt=lambda d:d.strftime("%Y-%m-%dT%H:%MZ")
man=os.path.join(OUT,"manifest.csv")
new=not os.path.exists(man)
mf=open(man,"a",newline=""); w=csv.writer(mf)
if new: w.writerow(["url","fetched_at_utc","http_status","bytes","sha256"])
d=START
while d<END:
    last=min(d+dt.timedelta(days=7)-dt.timedelta(minutes=30), END-dt.timedelta(minutes=30))
    fn=f"{fmt(d)}_{fmt(last)}.json"; path=os.path.join(OUT,fn)
    if not os.path.exists(path):
        url=f"{BASE}?from={fmt(d)}&to={fmt(last)}&format=json"
        for attempt in range(3):
            try:
                r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"offpeak-analysis/1.0"}),timeout=90)
                status,body=r.status,r.read()
            except urllib.error.HTTPError as e:
                status,body=e.code,e.read()
            except Exception as e:
                status,body=0,str(e).encode()
            ts=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([url,ts,status,len(body),hashlib.sha256(body).hexdigest()]); mf.flush()
            time.sleep(1.2)
            if status==200:
                open(path,"wb").write(body); break
            if status in (429,) or status>=500 or status==0: time.sleep(5*(attempt+1)); continue
            raise SystemExit(f"fatal {status} {url}")
        else: raise SystemExit(f"failed {url}")
    d=last+dt.timedelta(minutes=30)
print("done")
