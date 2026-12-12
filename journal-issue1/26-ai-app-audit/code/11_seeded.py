"""Seeded-defect test of the static detectors (PLAN section 6 i). 20 sampled apps; defects injected into in-memory copies; detectors re-run.
This measures implementation recall on KNOWN defect forms only. It cannot estimate sensitivity to unknown defects."""
import json, os, re, copy, subprocess, collections, importlib
from common import *
D = importlib.import_module("04_detectors"); X = importlib.import_module("01_extract"); F3 = importlib.import_module("03_static_flags")
sample = open(os.path.join(RES, "sample60.txt")).read().split()
def textflags(t):
    t = re.sub(r"\s+", "", t); return {k: len(c.findall(t)) for k, c in F3.CP.items()}
def parse(rdtxt):
    p = os.path.join(WORK, "seed"); os.makedirs(p, exist_ok=True); open(os.path.join(p, "rd.txt"), "w", encoding="utf-8").write(rdtxt)
    js = "const fs=require('fs'),vm=require('vm');const rd=vm.runInNewContext('('+fs.readFileSync(process.argv[1],'utf8')+')',Object.create(null));const o=[];for(const [k,v] of Object.entries(rd)){if(!v||typeof v!=='object')continue;const r={key:k};for(const f of ['tE','tN','cE','cN','publishedHR','hrLCI','hrUCI','estimandType','pmid','allOutcomes'])if(f in v)r[f]=v[f];o.push(r)}console.log(JSON.stringify({app:'x',recs:o}))"
    return json.loads(subprocess.run(["node", "-e", js, os.path.join(p, "rd.txt")], capture_output=True, text=True, check=True).stdout)
names = []; texts = {}
for n, s in iter_blobs("S2", sample): texts[n] = s
res = collections.defaultdict(lambda: [0, 0]); fa = collections.defaultdict(lambda: [0, 0])
used = collections.Counter()
for app in sample:
    t = texts[app]; f = X.extract(t); rd = f["realData_txt"]
    if rd:
        p = parse(rd); recs = p["recs"]; base = D.detect([p])
        has = lambda det: any(d == det for _, d, _, _ in base)
        # D1 seed
        if len(recs) >= 2 and not has("D1_ratio_nonpositive") and re.search(r"publishedHR:\s*[0-9.]+", rd) and used["D1"] < 20:
            rd2 = re.sub(r"publishedHR:\s*[0-9.]+", "publishedHR:-0.9", rd, count=1); p2 = parse(rd2)
            # the seeded record must not be a continuous (MD) record for the test to be fair
            res["D1"][1] += 1; res["D1"][0] += any(d == "D1_ratio_nonpositive" for _, d, _, _ in D.detect([p2])); used["D1"] += 1
        if len(recs) >= 2 and not has("D8_shared_control"):
            q = copy.deepcopy(p); q["recs"][1]["cE"], q["recs"][1]["cN"] = q["recs"][0].get("cE", 3), q["recs"][0].get("cN", 100) or 100
            q["recs"][0]["cN"] = q["recs"][0].get("cN") or 100; q["recs"][1]["cN"] = q["recs"][0]["cN"]; q["recs"][1]["cE"] = q["recs"][0].get("cE", 3)
            res["D8"][1] += 1; res["D8"][0] += any(d == "D8_shared_control" for _, d, _, _ in D.detect([q]))
        if len(recs) >= 1 and not has("D9_direction_contradiction"):
            q = copy.deepcopy(p); r = q["recs"][0]; r.update(tE=50, tN=100, cE=10, cN=100, publishedHR=0.4, hrLCI=0.3, hrUCI=0.5); r.pop("estimandType", None)
            res["D9"][1] += 1; res["D9"][0] += any(d == "D9_direction_contradiction" for _, d, _, _ in D.detect([q]))
        if len(recs) >= 2:
            q = copy.deepcopy(p); q["recs"] = q["recs"][:1]; res["D2"][1] += 1; res["D2"][0] += any(d == "D2_k_lt2" for _, d, _, _ in D.detect([q]))
    tf = textflags(t)
    if tf["tf_den_2k_plus_1"]:
        fixed = re.sub(r"(\(4\*T-k\*\(k\+1\)\))/\(2\*k\+1\)", r"\1/(2*k-1)", t); fx = textflags(fixed)
        fa["D3"][1] += 1; fa["D3"][0] += fx["tf_den_2k_plus_1"] > 0          # false alarm on corrected text
        re_inj = re.sub(r"(\(4\*T-k\*\(k\+1\)\))/\(2\*k-1\)", r"\1/(2*k+1)", fixed); res["D3"][1] += 1; res["D3"][0] += textflags(re_inj)["tf_den_2k_plus_1"] > 0
    if tf["dl_unguarded"] and not tf["dl_guarded"]:
        fixed = t.replace("tau2_dl=Q>df?", "tau2_dl=df>0&&Q>df?"); fx = textflags(fixed)
        fa["D5"][1] += 1; fa["D5"][0] += (fx["dl_unguarded"] > 0 and fx["dl_guarded"] == 0)
        re_inj = fixed.replace("tau2_dl=df>0&&Q>df?", "tau2_dl=Q>df?"); r2 = textflags(re_inj); res["D5"][1] += 1; res["D5"][0] += (r2["dl_unguarded"] > 0 and r2["dl_guarded"] == 0)
out = {"recall_on_seeded": {k: {"detected": v[0], "seeded": v[1]} for k, v in res.items()}, "false_alarm_on_corrected": {k: {"flagged": v[0], "tested": v[1]} for k, v in fa.items()}}
json.dump(out, open(os.path.join(RES, "seeded_test.json"), "w"), indent=1); print(json.dumps(out, indent=1))
