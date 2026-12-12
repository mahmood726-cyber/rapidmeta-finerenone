"""D7a/D7b from the PMID cache: unresolved PMIDs; PubMed year differing from the record year by more than 1 (records give a publication year per PLAN). Output results/pmid_findings_S?.csv and prints counts."""
import json, os, csv, collections
from common import *
cache = json.load(open(os.path.join(WORK, "pmid_cache.json"), encoding="utf-8"))
out = {}
for s in ("S1", "S2"):
    F = []; flags = {json.loads(l)["app"]: json.loads(l) for l in open(os.path.join(WORK, f"{s}_flags.jsonl"), encoding="utf-8")}
    nrec = 0
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        p = json.loads(l)
        for r in p.get("recs", []):
            pm = str(r.get("pmid") or "").strip()
            if not pm: continue
            nrec += 1; c = cache.get(pm)
            if not c or not c.get("resolved"): F.append((p["app"], "D7a_unresolved_pmid", r["key"], f"pmid={pm}")); continue
            y, py = r.get("year"), c.get("year")
            if isinstance(y, (int, float)) and py and py.isdigit() and abs(int(py) - y) > 1: F.append((p["app"], "D7b_year_mismatch", r["key"], f"record year {int(y)}, PubMed {py}, pmid={pm}: {c['title'][:70]}"))
    with open(os.path.join(RES, f"pmid_findings_{s}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["app", "detector", "trial_key", "detail"]); w.writerows(F)
    by = collections.defaultdict(set)
    for a, d, k, _ in F: by[d].add(a)
    out[s] = {"records_with_pmid": nrec, "apps_by": {d: len(v) for d, v in by.items()}, "records_by": dict(collections.Counter(d for _, d, _, _ in F))}
    print(s, out[s])
json.dump(out, open(os.path.join(RES, "pmid_counts.json"), "w"), indent=1)
