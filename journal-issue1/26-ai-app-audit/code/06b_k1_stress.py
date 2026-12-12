"""k=1 stress: 3000 pseudo-random single-trial inputs (LCG seed 20261209) through each variant's computeCore; count non-finite tau2/pooled values. Output results/k1_stress.json"""
import json, os, pathlib
from common import *
from playwright.sync_api import sync_playwright
import importlib; E = importlib.import_module("06_engine_test")
JS = """() => { RapidMeta.state.effectMeasure='OR'; let s=20261209; const rnd=()=>{s=(s*1664525+1013904223)>>>0; return s/4294967296;};
 let bad=0, badTau=0, n=3000, ex=null;
 for (let i=0;i<n;i++){ const tN=20+Math.floor(rnd()*3000), cN=20+Math.floor(rnd()*3000); const tE=1+Math.floor(rnd()*(tN-2)), cE=1+Math.floor(rnd()*(cN-2));
  const t=[{id:'T0',data:{name:'T0',tE,tN,cE,cN,year:2000,group:'g',rob:['low','low','low','low','low']}}];
  try{ const r=AnalysisEngine.computeCore(t); const bt=!Number.isFinite(r.tau2)||!Number.isFinite(r.pLogOR)||!Number.isFinite(r.pSE);
    if(bt){bad++; if(!ex) ex={tE,tN,cE,cN,tau2:String(r.tau2),pLogOR:String(r.pLogOR),tau2_dl:String(r.tau2_dl)};} }catch(e){bad++; if(!ex) ex={err:String(e).slice(0,100)};}}
 return {n,bad,ex}; }"""
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for h, (snap, app) in E.reps().items():
        d = E.stage(snap, app); pg = b.new_page()
        pg.goto(pathlib.Path(d, app).as_uri(), wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_function("() => window.RapidMeta != null && typeof AnalysisEngine !== 'undefined'", timeout=30000); pg.wait_for_timeout(2000)
        out[h] = dict(app=app, **pg.evaluate(JS)); print(h, out[h], flush=True); pg.close()
    b.close()
json.dump(out, open(os.path.join(RES, "k1_stress.json"), "w"), indent=1)
