"""Compare checks/recompute_fixed_out.json (independent) with results.json. Run: python3 -I checks/compare_fixed.py"""
import json, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = json.load(open(f"{B}/checks/recompute_fixed_out.json")); r = json.load(open(f"{B}/results/results.json"))['years']['Y3']
n = 0; bad = []
def c(label, mine, theirs, nd=4):
    global n; n += 1
    ok = (mine == theirs) if isinstance(mine, str) or isinstance(mine, int) else abs(round(mine, nd) - theirs) < 1e-9 or abs(mine - theirs) < 1e-6
    if not ok: bad.append((label, mine, theirs))
def one(label, mine, th, mapping):
    for mk, tk in mapping.items(): c(f"{label} {mk}", mine[mk], th[tk])
mp = {"start": "fixedbest_start", "ci_fixedbest": "ci_fixedbest", "saving": "fixedbest_saving", "share": "fixedbest_share", "days": "fixedbest_days"}
for m in r['months']: one(m['month'], o['months'][m['month']], m, mp)
one('year', o['year'], r['year'], mp)
for k, v in r['fixedbest_seasons'].items(): one(k, o['seasons'][k], v, mp)
one('seasonal schedule', o['seasonal_schedule'], r['fixedbest_seasonal_schedule'], {"ci": "ci", "saving": "saving", "share": "share", "days": "days"})
one('gfc year', o['gfc_year'], r['year'], {"mean_ci_Gfc": "mean_ci_Gfc", "saving": "gfc_saving", "share": "gfc_share", "days": "gfc_days"})
for k in ("2026-06", "2026-01"):
    m = o['months'][k]; t = next(x for x in r['months'] if x['month'] == k)
    print(k, "recompute:", m['start'], round(m['ci_fixedbest'], 4), round(m['saving'], 4), round(m['share'], 4), m['days'],
          "| results:", t['fixedbest_start'], t['ci_fixedbest'], t['fixedbest_saving'], t['fixedbest_share'], t['fixedbest_days'])
print("compared", n, "mismatches", len(bad))
json.dump({"n_compared": n, "mismatches": [list(map(str, b)) for b in bad]}, open(f"{B}/checks/compare_fixed.json", "w"), indent=1)
for b in bad: print(b)
