"""D4b: methods text says 'REML random-effects' while computeCore has no REML score term. Output results/d4b_counts.json, work/S?_d4b.json"""
import json, os, re
from common import *
out = {}
for snap in ("S1", "S2"):
    feats = {json.loads(l)["app"]: json.loads(l) for l in open(os.path.join(WORK, f"{snap}_features.jsonl"), encoding="utf-8")}
    engtxt = {}
    for f in os.listdir(os.path.join(WORK, f"{snap}_engines")):
        if f.startswith("computeCore_"): engtxt[f[len("computeCore_"):-3]] = open(os.path.join(WORK, f"{snap}_engines", f), encoding="utf-8").read()
    noreml = {h for h, t in engtxt.items() if "_trP" not in t}
    apps = []; n_claim = 0
    for n, s in iter_blobs(snap, [a for a, r in feats.items() if r["len"] >= 5000 and r.get("computeCore_sha") in noreml]):
        claim = bool(re.search(r"REML random-effects", s)); n_claim += claim
        if claim: apps.append(n)
    out[snap] = {"engine_without_REML_term_apps": sum(1 for r in feats.values() if r["len"] >= 5000 and r.get("computeCore_sha") in noreml), "of_which_text_claims_REML": n_claim, "variants": sorted(noreml)}
    json.dump(apps, open(os.path.join(WORK, f"{snap}_d4b.json"), "w"))
json.dump(out, open(os.path.join(RES, "d4b_counts.json"), "w"), indent=1); print(out)
