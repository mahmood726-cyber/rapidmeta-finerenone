"""Post hoc. ContinuousMDEngine variants that exist only in S3 vs metafor (same cases and tolerances as 06c/07b).
Writes results/engine_cont_s3.json."""
import json, os, math, pathlib, importlib, collections
from common import *
from playwright.sync_api import sync_playwright
E = importlib.import_module("06_engine_test")
TC = json.load(open(os.path.join(RES, "engine_truth_cont.json"), encoding="utf-8"))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "06c_cont_engines.py"), encoding="utf-8").read()
JSC = src.split('JSC = """', 1)[1].split('"""', 1)[0]
new = json.load(open(os.path.join(RES, "s3_counts.json")))["new_engine_hashes"]["cont_engine_sha"]
reps, napps = {}, collections.Counter()
for l in open(os.path.join(WORK, "S3_features.jsonl"), encoding="utf-8"):
    r = json.loads(l); h = r.get("cont_engine_sha")
    if h in new and r["len"] >= 5000: napps[h] += 1; reps.setdefault(h, r["app"])
fin = lambda x: isinstance(x, (int, float)) and math.isfinite(x)
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for h, app in reps.items():
        pg = b.new_page(); cnt = collections.defaultdict(collections.Counter)
        try:
            pg.goto(pathlib.Path(E.stage("S3", app), app).as_uri(), wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_function("() => window.RapidMeta != null && typeof ContinuousMDEngine !== 'undefined'", timeout=30000); pg.wait_for_timeout(1500)
            for t in TC:
                c = pg.evaluate(JSC, {"yi": t["yi"], "vi": t["vi"]})
                if not c.get("ok"): cnt["run"]["error"] += 1; continue
                o = c["o"]
                def cmp(stat, a, truth, tol=1e-6):
                    cnt[stat]["agree" if fin(a) and abs(a - truth) <= tol * max(1, abs(truth)) else ("nonfinite" if not fin(a) else "differ")] += 1
                if t["k"] < 2: cmp("single_trial_pooled", o.get("pLogOR"), t["single"]["b"]); continue
                pl = o["pLogOR"] if fin(o.get("pLogOR")) else (o["lci"] + o["uci"]) / 2
                cmp("pooled", pl, t["reml"]["b"]); cmp("Q", o["Q"], t["Q"]); cmp("tau2_vs_REML", o["tau2"], t["reml"]["tau2"]); cmp("tau2_vs_DL", o["tau2"], t["dl"]["tau2"])
                cmp("HKSJ_lo_floor", o.get("hksjLCI"), t["knha_floor"]["lo"], 1e-4); cmp("HKSJ_hi_floor", o.get("hksjUCI"), t["knha_floor"]["hi"], 1e-4)
                if t["k"] >= 3: cmp("PI_lo", o.get("piLCI"), t["pi_t_km1"]["lo"], 1e-4)
        except Exception as e: cnt["run"]["fatal: " + str(e).split("\n")[0][:80]] += 1
        pg.close(); out[h] = {"apps": napps[h], "representative": app, "cases": len(TC), "results": cnt}; print(h, napps[h], app, dict((k, dict(v)) for k, v in cnt.items()), flush=True)
    b.close()
json.dump(out, open(os.path.join(RES, "engine_cont_s3.json"), "w"), indent=1)
