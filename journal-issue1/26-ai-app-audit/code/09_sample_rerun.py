"""Draw the validation sample (PLAN section 6) and re-run detectors by a second mechanism: load each sampled app in headless Chrome and read the live objects.
Sample: random.Random(20261209).sample(sorted real (non-stub) S2 apps, 60). Output results/sample60.txt, results/sample_browser.json (restartable per app)."""
import json, os, random, pathlib, sys
from common import *
from playwright.sync_api import sync_playwright
import importlib; E = importlib.import_module("06_engine_test")
flags = [json.loads(l) for l in open(os.path.join(WORK, "S2_flags.jsonl"), encoding="utf-8")]
real = sorted(f["app"] for f in flags if not f["stub"])
sample = random.Random(20261209).sample(real, 60)
sp = os.path.join(RES, "sample60.txt")
if not os.path.exists(sp): open(sp, "w").write("\n".join(sample) + "\n")
else: assert open(sp).read().split() == sample, "sample file differs from the seeded draw"
JS = r"""() => { const RM = window.RapidMeta, out = {};
 const rd = RM && RM.realData ? RM.realData : null; out.has_realData = !!rd;
 const skip = new Set(['MD','PROPORTION','SMD','RD']); let d1 = 0, d1r = 0, d9 = 0, d8 = 0; const recs = rd ? Object.entries(rd).filter(([k,v]) => v && typeof v === 'object') : []; out.n_records = recs.length;
 const cm = {};
 for (const [key, r] of recs) { const est = r.estimandType; const sk = skip.has(est); const outSk = (r.allOutcomes||[]).some(o => skip.has(o.estimandType));
   const vals = [r.publishedHR, r.hrLCI, r.hrUCI].filter(v => typeof v === 'number' && isFinite(v)); const bad = vals.some(v => v <= 0);
   if (!sk && bad) { d1++; if (!outSk) d1r++; }
   const c = r.cN > 0 ? r.cE + '/' + r.cN : null; if (c) cm[c] = (cm[c] || 0) + 1; }
 out.d1_live = d1; out.d1r_live = d1r; out.d8_live = Object.values(cm).filter(n => n >= 2).length;
 try { const s = TrimFillEngine.run.toString().replace(/\s+/g, ''); out.tf_2k_plus_1 = /\(4\*\w+-\w+\*\(\w+\+1\)\)\/\(2\*\w+\+1\)/.test(s); out.tf_signed = s.includes('deviations.sort((a,b)=>a.dev-b.dev)'); } catch (e) { out.tf_err = String(e).slice(0, 60); }
 try { RM.state.effectMeasure = 'OR'; let s = 20261209; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; let bad = 0; const n = 400;
   for (let i = 0; i < n; i++) { const tN = 20 + Math.floor(rnd()*3000), cN = 20 + Math.floor(rnd()*3000), tE = 1 + Math.floor(rnd()*(tN-2)), cE = 1 + Math.floor(rnd()*(cN-2));
     try { const r = AnalysisEngine.computeCore([{id:'T0', data:{name:'T0', tE, tN, cE, cN, year:2000, group:'g', rob:['low','low','low','low','low']}}]); if (!Number.isFinite(r.tau2) || !Number.isFinite(r.pLogOR)) bad++; } catch (e) { bad++; } }
   out.k1_bad = bad; out.k1_n = n; } catch (e) { out.k1_err = String(e).slice(0, 60); }
 return out; }"""
JS2 = """() => { const r = (window.RapidMeta && RapidMeta.state && RapidMeta.state.results) || {}; return { k: r.k, tau2: r.tau2, pOR: r.pOR, lci: r.lci, uci: r.uci, hksjLCI: r.hksjLCI, nTrials: (RapidMeta.state.trials||[]).length }; }"""
OUT = os.path.join(RES, "sample_browser.json"); res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for i, app in enumerate(sample):
        if app in res: continue
        d = E.stage("S2", app); pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e).split("\n")[0][:100]))
        try:
            pg.goto(pathlib.Path(d, app).as_uri(), wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_function("() => window.RapidMeta != null", timeout=30000); pg.wait_for_timeout(2500)
            pg.evaluate("() => { try { AnalysisEngine.run(); } catch(e) {} }"); pg.wait_for_timeout(2500)
            r = pg.evaluate(JS); r["results"] = pg.evaluate(JS2)
        except Exception as e: r = {"fatal": str(e).split("\n")[0][:160]}
        r["pageErrors"] = errs[:5]; r["n_pageErrors"] = len(errs); res[app] = r; pg.close()
        json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1); print(i, app, {k: r.get(k) for k in ("n_records", "d1_live", "k1_bad", "fatal", "n_pageErrors")}, flush=True)
    b.close()
