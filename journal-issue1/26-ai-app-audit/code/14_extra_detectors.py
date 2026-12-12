"""D1r (refined ratio-field detector, A1) and D7d (design/protocol paper cited as the trial source, A2) on both snapshots. Output results/extra_counts.json, results/d7d_findings.csv"""
import json, os, re, csv, math, collections
from common import *
SKIP = {"MD", "PROPORTION", "SMD", "RD"}
num = lambda x: x if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None
cache = json.load(open(os.path.join(WORK, "pmid_cache.json"), encoding="utf-8"))
RX = re.compile(r"rationale and design|design and rationale|study protocol|protocol for|trial protocol|design of the", re.I)
out = {}; rows = []
for s in ("S1", "S2"):
    d1r = set(); d1r_rec = 0; d7d = set(); d7d_rec = 0; allbad = set()
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        p = json.loads(l)
        for r in p.get("recs", []):
            if r.get("estimandType") in SKIP: continue
            vals = [num(r.get(k)) for k in ("publishedHR", "hrLCI", "hrUCI")]; bad = any(v is not None and v <= 0 for v in vals)
            skipo = any(o.get("estimandType") in SKIP for o in (r.get("allOutcomes") or []))
            obad = any(any(num(o.get(k)) is not None and num(o.get(k)) <= 0 for k in ("pubHR", "pubHR_LCI", "pubHR_UCI")) for o in (r.get("allOutcomes") or []) if o.get("estimandType") not in SKIP)
            if (bad and not skipo) or obad: d1r.add(p["app"]); d1r_rec += 1
            pm = str(r.get("pmid") or ""); c = cache.get(pm)
            if c and c.get("resolved") and RX.search(c.get("title") or ""): d7d.add(p["app"]); d7d_rec += 1; rows.append([s, p["app"], r["key"], pm, c["title"][:140]])
    out[s] = {"D1r_apps": len(d1r), "D1r_records": d1r_rec, "D7d_apps": len(d7d), "D7d_records": d7d_rec}
json.dump(out, open(os.path.join(RES, "extra_counts.json"), "w"), indent=1); print(out)
with open(os.path.join(RES, "d7d_findings.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["snapshot", "app", "trial_key", "pmid", "title"]); w.writerows(rows)
for r in rows:
    if r[0] == "S2": print(r[1][:34], r[2], r[3], r[4][:100])
