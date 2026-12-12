"""Run the real in-page engine of one representative app per computeCore variant on the metafor test cases (PLAN section 5).
Output: results/engine_raw.json. One headless Chrome at a time. Restartable per variant (results cached)."""
import json, os, sys, subprocess, shutil, pathlib, collections
from common import *
from playwright.sync_api import sync_playwright
CASES = json.load(open(os.path.join(RES, "engine_truth.json"), encoding="utf-8"))
OUT = os.path.join(RES, "engine_raw.json"); raw = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
def reps():
    pick = {}
    for snap in ("S2", "S1"):
        for l in open(os.path.join(WORK, f"{snap}_features.jsonl"), encoding="utf-8"):
            r = json.loads(l); h = r.get("computeCore_sha")
            if h and h not in pick: pick[h] = (snap, r["app"])
    return pick
def stage(snap, app):
    d = os.path.join(WORK, "copy", f"{snap}_{app[:-5]}"); 
    if os.path.exists(os.path.join(d, app)): return d
    os.makedirs(d, exist_ok=True)
    tar = subprocess.run(["git", "-C", REPO, "archive", SNAP[snap], "--", app, "vendor", "assets"], capture_output=True)
    if tar.returncode: raise RuntimeError(tar.stderr.decode())
    subprocess.run(["tar", "-x", "-C", d], input=tar.stdout, check=True)
    # root-level js helpers
    names = git("ls-tree", "--name-only", SNAP[snap]).split("\n")
    js = [n for n in names if n.endswith(".js") or n.endswith(".css")]
    if js:
        t2 = subprocess.run(["git", "-C", REPO, "archive", SNAP[snap], "--"] + js, capture_output=True)
        subprocess.run(["tar", "-x", "-C", d], input=t2.stdout, check=True)
    return d
JS = """(c) => { const RM = window.RapidMeta; RM.state.effectMeasure = c.measure;
 const A = x => [].concat(x), tN = A(c.tN), cE = A(c.cE), cN = A(c.cN);
 const trials = A(c.tE).map((e,i)=>({id:'T'+i, data:{name:'T'+i, tE:e, tN:tN[i], cE:cE[i], cN:cN[i], year:2000, group:'g', rob:['low','low','low','low','low']}}));
 try { const r = AnalysisEngine.computeCore(trials); let tf = null;
   try { tf = TrimFillEngine.run(r.plotData, r.pLogOR); } catch(e) { tf = {err:String(e)}; }
   let tf2 = null; try { const src = TrimFillEngine.run.toString().replace('/(2*k+1)','/(2*k-1)').replace('deviations.sort((a,b)=>a.dev-b.dev)','deviations.sort((a,b)=>Math.abs(a.dev)-Math.abs(b.dev))'); const f = eval('({' + src + '})').run.bind(TrimFillEngine); tf2 = f(r.plotData, r.pLogOR); } catch(e) { tf2 = {err:String(e).slice(0,80)}; }
   const o = {}; for (const k of ['k','Q','df','I2','tau2','tau2_dl','tau2_reml','pLogOR','pSE','pOR','lci','uci','hksjLCI','hksjUCI','piLCI','piUCI']) o[k] = r[k]; o.tf2 = tf2 ? {k0: tf2.k0, adjustedOR: tf2.adjustedOR, available: tf2.available, err: tf2.err||null} : null;
   o.egger = r.eggerResult || null; o.tf = tf ? {k0: tf.k0, adjustedOR: tf.adjustedOR, available: tf.available, err: tf.err||null} : null; return {ok:true, o}; }
 catch(e) { return {ok:false, error:String(e).slice(0,200)}; } }"""
if __name__ == "__main__":
    pick = reps(); print(pick)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
        for h, (snap, app) in pick.items():
            if h in raw: continue
            d = stage(snap, app); pg = b.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e).split("\n")[0]))
            res = {"snap": snap, "app": app, "cases": {}}
            try:
                pg.goto(pathlib.Path(d, app).as_uri(), wait_until="domcontentloaded", timeout=60000)
                pg.wait_for_function("() => window.RapidMeta != null && typeof AnalysisEngine !== 'undefined'", timeout=30000)
                pg.wait_for_timeout(2500)
                for c in CASES:
                    res["cases"][c["case"] + "|" + c["measure"]] = pg.evaluate(JS, {"measure": c["measure"], "tE": c["tE"], "tN": c["tN"], "cE": c["cE"], "cN": c["cN"]})
            except Exception as e: res["fatal"] = str(e).split("\n")[0]
            res["pageErrors"] = errs; raw[h] = res; pg.close()
            json.dump(raw, open(OUT, "w", encoding="utf-8"), indent=1); print("done", h, snap, app, flush=True)
        b.close()
