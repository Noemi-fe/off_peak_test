import json,glob,os,collections,datetime as dt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
recs={};dups=0;dis=[];prov=collections.Counter();other=0;nraw=0
for f in sorted(glob.glob(R+"/raw/mid/*.json")):
    for r in json.load(open(f))["data"]:
        nraw+=1;prov[r["dataProvider"]]+=1
        if r["dataProvider"]!="APXMIDP": continue
        k=r["startTime"];v=(r["settlementDate"],r["settlementPeriod"],r["price"],r["volume"])
        if k in recs:
            dups+=1
            if recs[k]!=v: dis.append((k,recs[k],v))
        else: recs[k]=v
keys=sorted(recs)
with open(R+"/data/mid_halfhourly.csv","w") as o:
    o.write("start_utc,settlement_date,settlement_period,price_gbp_mwh,volume_mwh\n")
    for k in keys:
        s,p,pr,vo=recs[k]; o.write(f"{k},{s},{p},{pr},{vo}\n")
P=lambda s:dt.datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
start=dt.datetime(2023,12,1);end=dt.datetime(2026,12,1)
exp=int((end-start).total_seconds()/1800)
have={P(k) for k in keys}
miss=[];t=start
while t<end:
    if t not in have: miss.append(t)
    t+=dt.timedelta(minutes=30)
extra=[k for k in keys if not(start<=P(k)<end)]
# group gaps
runs=[]
for m in miss:
    if runs and m-runs[-1][1]==dt.timedelta(minutes=30): runs[-1][1]=m
    else: runs.append([m,m])
vals=[(k,recs[k]) for k in keys]
zero=[k for k,v in vals if v[3]==0]
neg=[(k,v[2]) for k,v in vals if v[2]<0]
zp=[k for k,v in vals if v[2]==0]
mn=min(vals,key=lambda x:x[1][2]);mx=max(vals,key=lambda x:x[1][2])
# settlement-period consistency: SP should match local-time position
bad=0
import zoneinfo
L=zoneinfo.ZoneInfo("Europe/London")
for k,v in vals:
    u=P(k).replace(tzinfo=dt.timezone.utc).astimezone(L)
    sp=u.hour*2+u.minute//30+1
    # on clock-change days SP count differs; check date match only simply
    if u.strftime("%Y-%m-%d")!=v[0]: bad+=1
spmax=collections.Counter(v[1] for k,v in vals)
L2=[]
L2.append("# MID integrity (APXMIDP, Elexon Insights)\n")
L2.append(f"Window: [2023-12-01T00:00Z, 2026-12-01T00:00Z). Expected rows: {exp:,} (1,096 days x 48).\n")
L2.append(f"- Raw files: {len(glob.glob(R+'/raw/mid/*.json'))}; raw records: {nraw:,}; by provider: {dict(prov)}")
L2.append(f"- APXMIDP unique half-hours kept: **{len(keys):,}** (expected {exp:,}); outside window: {len(extra)}")
L2.append(f"- Missing half-hours: **{len(miss)}**" + ("" if not miss else "; runs: "+"; ".join(f"{a:%Y-%m-%dT%H:%MZ} to {b:%Y-%m-%dT%H:%MZ} ({int((b-a).total_seconds()/1800)+1})" for a,b in runs)))
L2.append(f"- Duplicate APXMIDP startTime records: {dups}; disagreements between duplicates: {len(dis)}"+("" if not dis else " e.g. "+str(dis[:3])))
L2.append(f"- Chunking: from/to filter on startTime, both ends inclusive, max 7 days inclusive; chunks are 336 half-hours with no overlap, so zero duplicates expected.")
L2.append(f"- Periods with volume 0: {len(zero)}"+("" if not zero else " ("+", ".join(zero[:20])+(" ..." if len(zero)>20 else "")+")"))
L2.append(f"- Periods with price exactly 0: {len(zp)}"+("" if not zp else " ("+", ".join(zp[:20])+(" ..." if len(zp)>20 else "")+")"))
L2.append(f"- Negative prices: {len(neg)}"+("" if not neg else "; "+", ".join(f"{k} {p}" for k,p in neg[:20])+(" ..." if len(neg)>20 else "")))
L2.append(f"- Min price: {mn[1][2]} GBP/MWh at {mn[0]} (vol {mn[1][3]}); max price: {mx[1][2]} GBP/MWh at {mx[0]} (vol {mx[1][3]})")
L2.append(f"- settlementDate matches Europe/London date of startTime: {len(vals)-bad:,} of {len(vals):,} ({bad} mismatches)")
L2.append(f"- Settlement period range: {min(spmax)}-{max(spmax)}; SP 47-50 counts: "+", ".join(f"{p}:{spmax.get(p,0)}" for p in (46,47,48,49,50)))
open(R+"/data/mid_integrity.md","w").write("\n".join(L2)+"\n")
print("\n".join(L2))
