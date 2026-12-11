import urllib.request, urllib.error, time, hashlib, os, csv, datetime as dt
BASE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"raw","carbon"); os.makedirs(BASE,exist_ok=True)
start=dt.datetime(2023,12,1); end=dt.datetime(2026,12,1)
fmt=lambda d:d.strftime("%Y-%m-%dT%H:%MZ")
man=os.path.join(BASE,"manifest.csv")
if not os.path.exists(man):
    open(man,"w").write("url,fetched_at_utc,http_status,bytes,sha256\n")
d=start
while d<end:
    e=min(d+dt.timedelta(days=10),end)
    fn=os.path.join(BASE,f"{fmt(d)}_{fmt(e)}.json")
    if os.path.exists(fn): d=e; continue
    url=f"https://api.carbonintensity.org.uk/intensity/{fmt(d)}/{fmt(e)}"
    for attempt in range(3):
        status=None; body=b""
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"offpeak-analysis/1.0","Accept":"application/json"})
            with urllib.request.urlopen(req,timeout=60) as r:
                status=r.status; body=r.read()
        except urllib.error.HTTPError as ex:
            status=ex.code; body=ex.read()
        except Exception as ex:
            status=0
        time.sleep(1.2)
        if status==200: break
        if status in (429,) or status>=500 or status==0:
            time.sleep(3*(attempt+1)); continue
        break
    ts=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(man,"a") as m:
        m.write(f"{url},{ts},{status},{len(body)},{hashlib.sha256(body).hexdigest()}\n")
    if status==200:
        open(fn,"wb").write(body)
    else:
        print("FAILED",url,status)
    d=e
print("done")
