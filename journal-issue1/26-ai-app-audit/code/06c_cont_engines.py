"""ContinuousMDEngine variants (in-page) and vendor files pairwise-pool.js / continuous-outcome.js vs metafor. Output results/engine_cont_raw.json, results/engine_cont_comparison.csv"""
import json, os, math, csv, pathlib, subprocess, collections
from common import *
from playwright.sync_api import sync_playwright
import importlib; E = importlib.import_module("06_engine_test")
TC = json.load(open(os.path.join(RES, "engine_truth_cont.json"), encoding="utf-8")); TB = json.load(open(os.path.join(RES, "engine_truth.json"), encoding="utf-8"))
def cont_reps():
    pick = {}
    for snap in ("S2", "S1"):
        for l in open(os.path.join(WORK, f"{snap}_features.jsonl"), encoding="utf-8"):
            r = json.loads(l); h = r.get("cont_engine_sha")
            if h and h not in pick: pick[h] = (snap, r["app"])
    return pick
JSC = """(c) => { RapidMeta.state.confLevel = 0.95; const A = x => [].concat(x), v = A(c.vi);
 const trials = A(c.yi).map((y,i)=>({id:'T'+i, data:{name:'T'+i, md:y, se:Math.sqrt(v[i]), tN:50, cN:50, year:2000}}));
 try { const r = ContinuousMDEngine.pool('x', trials); if(!r) return {ok:false,error:'null'}; const o={}; for (const k of ['k','Q','tau2','tau2_reml','pLogOR','pSE','lci','uci','hksjLCI','hksjUCI','piLCI','piUCI']) o[k]=r[k]; return {ok:true,o}; } catch(e) { return {ok:false,error:String(e).slice(0,150)}; } }"""
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for h, (snap, app) in cont_reps().items():
        d = E.stage(snap, app); pg = b.new_page()
        try:
            pg.goto(pathlib.Path(d, app).as_uri(), wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_function("() => window.RapidMeta != null && typeof ContinuousMDEngine !== 'undefined'", timeout=30000); pg.wait_for_timeout(1500)
            out["MD:" + h] = {"app": app, "cases": {c["case"]: pg.evaluate(JSC, {"yi": c["yi"], "vi": c["vi"]}) for c in TC}}
        except Exception as e: out["MD:" + h] = {"app": app, "fatal": str(e).split("\n")[0]}
        pg.close(); print("MD", h, app, flush=True)
    b.close()
# vendor files in node via vm (pairwise-pool.js on binary cases; continuous-outcome.js internal poolRE exposure checked)
vend = os.path.join(WORK, "copy", "S2_vendor"); os.makedirs(vend, exist_ok=True)
for f in ("pairwise-pool.js", "continuous-outcome.js"):
    tgt = os.path.join(vend, f)
    if not os.path.exists(tgt): open(tgt, "wb").write(git("show", f"{SNAP['S2']}:vendor/{f}", text=False))
json.dump(out, open(os.path.join(RES, "engine_cont_raw.json"), "w"), indent=1)
