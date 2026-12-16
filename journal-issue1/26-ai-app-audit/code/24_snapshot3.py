"""Post hoc. Re-run the static detectors on S3 (public main, 12 Dec 2026) with the functions used for S1 and S2.
Run after 01_extract.py S3, 02_parse_realdata.js S3, 03_static_flags.py S3 and 22_citation_identity.py.
Writes results/s3_counts.json."""
import json, os, re, importlib, collections, math
from common import *
det = importlib.import_module("04_detectors")
load = lambda n: [json.loads(l) for l in open(os.path.join(WORK, n), encoding="utf-8")]
flags, parsed, feats = load("S3_flags.jsonl"), load("S3_parsed.jsonl"), load("S3_features.jsonl")
F = det.detect(parsed) + det.flag_findings(flags)
by = collections.defaultdict(set)
for a, d, k, _ in F: by[d].add(a)
real = [f for f in flags if not f["stub"]]
realf = [r for r in feats if r.get("len", 0) >= 5000]
UNGUARDED = {"1c5d08134830", "c72542843e4d", "551b2c2d7fc1", "6fb28e389171"}
KNOWN = UNGUARDED | {"1fce9e877cbb", "7616cbdb2eb4"}
hashes = collections.Counter(r.get("computeCore_sha") for r in realf)
engtxt = {f[12:-3]: open(os.path.join(WORK, "S3_engines", f), encoding="utf-8").read() for f in os.listdir(os.path.join(WORK, "S3_engines")) if f.startswith("computeCore_")}
noreml = {h for h, t in engtxt.items() if "_trP" not in t}
claim = [n for n, s in iter_blobs("S3", [r["app"] for r in realf if r.get("computeCore_sha") in noreml]) if re.search(r"REML random-effects", s)]
old = {}
for s in ("S1", "S2"):
    for key in ("computeCore_sha", "trimfill_run_sha", "cont_engine_sha"):
        old.setdefault(key, set()).update(r.get(key) for r in load(f"{s}_features.jsonl"))
new_hashes = {key: sorted({r.get(key) for r in realf if r.get(key)} - old[key]) for key in old}
SKIP = {"MD", "PROPORTION", "SMD", "RD"}
num = det.num
d1r = set(); d7d = set()
cache = json.load(open(os.path.join(WORK, "efetch_all.json"), encoding="utf-8"))
RX = re.compile(r"rationale and design|design and rationale|study protocol|protocol for|trial protocol|design of the", re.I)
for p in parsed:
    for r in p.get("recs", []):
        if r.get("estimandType") in SKIP: continue
        bad = any(num(r.get(k)) is not None and num(r.get(k)) <= 0 for k in ("publishedHR", "hrLCI", "hrUCI"))
        ao = r.get("allOutcomes") or []
        skipo = any(o.get("estimandType") in SKIP for o in ao)
        obad = any(num(o.get(k)) is not None and num(o.get(k)) <= 0 for o in ao if o.get("estimandType") not in SKIP for k in ("pubHR", "pubHR_LCI", "pubHR_UCI"))
        if (bad and not skipo) or obad: d1r.add(p["app"])
        c = cache.get(str(r.get("pmid") or ""))
        if c and RX.search(c["title"]): d7d.add(p["app"])
ks = [p["n_records"] for p in parsed if "n_records" in p and p["app"] in {f["app"] for f in real}]
out = {"files": len(flags), "stubs": len(flags) - len(real), "real_apps": len(real),
       "computeCore_apps": sum(n for h, n in hashes.items() if h), "computeCore_hashes": {str(h): n for h, n in hashes.items()},
       "new_engine_hashes": new_hashes,
       "trimfill_2k_plus_1": len(by.get("D3_trimfill_2k+1", ())), "trimfill_2k_minus_1": sum(bool(f["tf_den_2k_minus_1"]) for f in real),
       "trimfill_signed": len(by.get("D3b_trimfill_signed_ranking", ())), "inline_trimfill_apps": sum(bool(r.get("trimfill_run_sha")) for r in realf),
       "single_trial_engine_D5b": sum(n for h, n in hashes.items() if h in UNGUARDED), "reml_text_dl_count": len(claim),
       "D1_raw": len(by.get("D1_ratio_nonpositive", ())), "D1r": len(d1r), "D2_k_lt2": len(by.get("D2_k_lt2", ())), "D8": len(by.get("D8_shared_control", ())),
       "D9": len(by.get("D9_direction_contradiction", ())), "D7d": len(d7d),
       "parsed_apps": len(ks), "median_records": sorted(ks)[len(ks)//2], "apps_k_ge3": sum(k >= 3 for k in ks)}
yr = {}
for sn in ("S1", "S2", "S3"):
    nrec = 0; apps = set(); unres = set(); urec = 0
    for p in load(f"{sn}_parsed.jsonl"):
        for r in p.get("recs", []):
            pm = str(r.get("pmid") or "").strip(); y = r.get("year"); c = cache.get(pm)
            if pm and not c: unres.add(p["app"]); urec += 1
            if c and isinstance(y, (int, float)) and str(c["year"]).isdigit() and abs(int(c["year"]) - y) > 1: nrec += 1; apps.add(p["app"])
    yr[sn] = {"year_mismatch_records": nrec, "year_mismatch_apps": len(apps), "unresolved_records": urec, "unresolved_apps": len(unres)}
out["year_field"] = yr
json.dump(out, open(os.path.join(RES, "s3_counts.json"), "w"), indent=1); print(json.dumps(out))
