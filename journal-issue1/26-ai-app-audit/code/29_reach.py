"""Post hoc. How many applications can reach each defect, per snapshot (needs work/ from 01 to 03). Writes results/reach.json."""
import json, os
from common import *
UNGUARDED = {"1c5d08134830", "c72542843e4d", "551b2c2d7fc1", "6fb28e389171"}
load = lambda n: [json.loads(l) for l in open(os.path.join(WORK, n), encoding="utf-8")]
o = {}
for s in ("S1", "S2", "S3"):
    F = {r["app"]: r for r in load(f"{s}_features.jsonl")}; fl = {r["app"]: r for r in load(f"{s}_flags.jsonl")}
    P = [p for p in load(f"{s}_parsed.jsonl") if p["app"] in fl and not fl[p["app"]]["stub"] and "n_records" in p]
    ks = [p["n_records"] for p in P]
    o[s] = {"parsed": len(P), "one_record": sum(k == 1 for k in ks), "zero": ks.count(0), "k_ge3": sum(k >= 3 for k in ks), "k_ge10": sum(k >= 10 for k in ks), "max": max(ks),
            "one_record_unguarded": sum(p["n_records"] == 1 and F[p["app"]].get("computeCore_sha") in UNGUARDED for p in P), "median": sorted(ks)[len(ks) // 2], "exact2": ks.count(2), "exact3": ks.count(3)}
    # by file-name class (common.app_class): AUTO_FULL = name ends _AUTO_FULL_REVIEW.html, the main generated class
    byc = {}
    for p in P: byc.setdefault(F[p["app"]]["class"], []).append(p["n_records"])
    o[s]["by_class"] = {c: {"apps": len(v), "median": sorted(v)[len(v) // 2], "max": max(v), "over_8": sum(k > 8 for k in v)} for c, v in sorted(byc.items())}
    real = [F[a] for a, f in fl.items() if not f["stub"] and a in F]
    none_inline = [r for r in real if not r.get("computeCore_sha")]
    o[s]["shared_funnel_script_apps"] = sum("vendor/funnel-diagnostics.js" in r.get("vendor_scripts", []) for r in real)
    o[s]["without_inline_binary_engine"] = {"apps": len(none_inline), "with_continuous_engine": sum(bool(r.get("cont_engine_sha")) for r in none_inline),
                                            "loading_any_shared_script": sum(bool(r.get("vendor_scripts")) for r in none_inline)}
json.dump(o, open(os.path.join(RES, "reach.json"), "w"), indent=1); print(json.dumps(o))
