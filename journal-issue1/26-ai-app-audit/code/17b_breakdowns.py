"""Population-level breakdown (all S1/S2 real apps, automated, not hand-verified) of what the raw D1 and D9 findings are, by the estimand label of the record's first (primary) outcome. Output results/breakdowns.json"""
import json, os, csv, collections
from common import *
out = {}
for s in ("S1", "S2"):
    P = {}
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        p = json.loads(l); P[p["app"]] = {r["key"]: r for r in p.get("recs", [])}
    b = {"D1": collections.Counter(), "D9": collections.Counter()}
    for r in csv.DictReader(open(os.path.join(RES, f"findings_{s}.csv"), encoding="utf-8")):
        if r["detector"] not in ("D1_ratio_nonpositive", "D9_direction_contradiction"): continue
        rec = P[r["app"]].get(r["trial_key"]);
        if rec is None: continue
        prim = [o for o in (rec.get("allOutcomes") or []) if o.get("type") in ("PRIMARY", "CONTINUOUS")] or (rec.get("allOutcomes") or [{}])
        lab = (prim[0].get("estimandType") or rec.get("estimandType") or "unlabelled")
        b["D1" if r["detector"].startswith("D1") else "D9"][lab] += 1
    out[s] = {k: dict(v) for k, v in b.items()}
json.dump(out, open(os.path.join(RES, "breakdowns.json"), "w"), indent=1); print(json.dumps(out, indent=1))
