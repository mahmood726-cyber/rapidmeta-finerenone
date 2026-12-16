"""Compare each computeCore variant (in-page engine) with metafor truth. Output results/engine_comparison.csv (long) and results/engine_summary.csv (variant x statistic).
Agree = |app - truth| <= 1e-6 (absolute, or relative for CI limits on the ratio scale: 1e-6*max(1,|truth|))."""
import json, math, csv, os, collections
from scipy.stats import t as tdist
from common import *
T = {c["case"] + "|" + c["measure"]: c for c in json.load(open(os.path.join(RES, "engine_truth.json"), encoding="utf-8"))}
R = json.load(open(os.path.join(RES, "engine_raw.json"), encoding="utf-8"))
def dl_refs(t):
    """Knapp-Hartung (floored and raw) and t(k-1) prediction interval built on metafor's DerSimonian-Laird fit."""
    y, v, k, dl = t["yi"], t["vi"], t["k"], t["dl"]
    w = [1 / (vi + dl["tau2"]) for vi in v]; q = sum(wi * (yi - dl["b"]) ** 2 for wi, yi in zip(w, y)) / (k - 1); tc = tdist.ppf(.975, k - 1)
    ci = lambda se: (dl["b"] - tc * se, dl["b"] + tc * se)
    return {"floor": ci(math.sqrt(max(1, q) / sum(w))), "raw": ci(math.sqrt(q / sum(w))), "pi": ci(math.sqrt(dl["tau2"] + dl["se"] ** 2))}
def fin(x): return isinstance(x, (int, float)) and math.isfinite(x)
rows = []
def cmp(var, case, stat, app, truth, tol=1e-6, note=""):
    if truth is None: return
    if stat.startswith(("HKSJ_lo_vs_floor", "HKSJ_hi_vs_floor", "HKSJ_lo_vs_raw_DL", "HKSJ_hi_vs_raw_DL", "PI_")): tol = 1e-4   # app uses its own t-quantile routine
    if not fin(app): rows.append([var, case, stat, app, truth, "", "nonfinite", note]); return
    d = abs(app - truth); ok = d <= tol * max(1, abs(truth)); rows.append([var, case, stat, app, truth, d, "agree" if ok else "differ", note])
for var, v in R.items():
    for key, c in v["cases"].items():
        t = T[key]; case = key
        if not c.get("ok"): rows.append([var, case, "run", None, None, "", "error", c.get("error")]); continue
        o = c["o"]; k = t["k"]
        if k < 2:
            cmp(var, case, "pooled_log", o["pLogOR"], t["single"]["b"]); cmp(var, case, "se", o["pSE"], t["single"]["se"]); continue
        rm, dl = t["reml"], t["dl"]
        cmp(var, case, "pooled_log_vs_REML", o["pLogOR"], rm["b"]); cmp(var, case, "se_vs_REML", o["pSE"], rm["se"])
        cmp(var, case, "tau2_used_vs_REML", o["tau2"], rm["tau2"]); cmp(var, case, "tau2_dl_vs_DL", o.get("tau2_dl"), dl["tau2"]); cmp(var, case, "tau2_reml_vs_REML", o.get("tau2_reml"), rm["tau2"])
        if o.get("tau2_reml") is None:  # DL-only engine variant: also compare with DL truth
            cmp(var, case, "pooled_log_vs_DL", o["pLogOR"], dl["b"]); cmp(var, case, "se_vs_DL", o["pSE"], dl["se"]); cmp(var, case, "tau2_used_vs_DL", o["tau2"], dl["tau2"])
            cmp(var, case, "CI_z_lo_vs_DL", o["lci"], math.exp(dl["lo"])); cmp(var, case, "CI_z_hi_vs_DL", o["uci"], math.exp(dl["hi"]))
        if o.get("tau2_reml") is None:  # DerSimonian-Laird functions: interval references built on the DL fit
            r = dl_refs(t)
            for lab in ("floor", "raw"):
                cmp(var, case, f"HKSJ_lo_vs_{lab}_DL", o["hksjLCI"], math.exp(r[lab][0])); cmp(var, case, f"HKSJ_hi_vs_{lab}_DL", o["hksjUCI"], math.exp(r[lab][1]))
            if k >= 3: cmp(var, case, "PI_t_km1_lo_DL", o["piLCI"], math.exp(r["pi"][0])); cmp(var, case, "PI_t_km1_hi_DL", o["piUCI"], math.exp(r["pi"][1]))
        cmp(var, case, "Q", o["Q"], t["Q"]); cmp(var, case, "I2_higgins", o["I2"], t["I2_higgins"], 1e-6)
        cmp(var, case, "CI_z_lo", o["lci"], math.exp(rm["lo"])); cmp(var, case, "CI_z_hi", o["uci"], math.exp(rm["hi"]))
        for lab, kk in (("floor", "knha_floor"), ("raw", "knha_raw")):
            cmp(var, case, f"HKSJ_lo_vs_{lab}", o["hksjLCI"], math.exp(t[kk]["lo"]), note="qstar=%.4f" % t["qstar"]); cmp(var, case, f"HKSJ_hi_vs_{lab}", o["hksjUCI"], math.exp(t[kk]["hi"]))
        if k >= 3:
            cmp(var, case, "PI_t_km1_lo", o["piLCI"], math.exp(t["pi_t_km1"]["lo"])); cmp(var, case, "PI_t_km1_hi", o["piUCI"], math.exp(t["pi_t_km1"]["hi"]))
            eg = t.get("egger"); 
            if eg and fin(eg.get("int")) and o.get("egger"): cmp(var, case, "Egger_intercept", o["egger"].get("intercept"), eg["int"]); cmp(var, case, "Egger_p", o["egger"].get("pValue"), eg["pval"])
            tf = t.get("tf_L0"); 
            if tf and o.get("tf") and o["tf"].get("available"): 
                cmp(var, case, "trimfill_k0_vs_L0", o["tf"]["k0"], tf["k0"], 0.0)
                if o.get("tf2") and o["tf2"].get("available"): cmp(var, case, "trimfill_k0_vs_L0_patched(2k-1,abs)", o["tf2"]["k0"], tf["k0"], 0.0); cmp(var, case, "trimfill_adj_effect", math.log(o["tf"]["adjustedOR"]), tf["b"], 1e-6)
with open(os.path.join(RES, "engine_comparison.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["variant", "case", "statistic", "app", "metafor", "abs_diff", "result", "note"]); w.writerows(rows)
S = collections.defaultdict(lambda: collections.Counter()); mx = collections.defaultdict(float)
for var, case, stat, a, tr, d, res, note in rows:
    S[(var, stat)][res] += 1
    if isinstance(d, float): mx[(var, stat)] = max(mx[(var, stat)], d)
with open(os.path.join(RES, "engine_summary.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["variant", "statistic", "agree", "differ", "nonfinite", "error", "max_abs_diff"])
    for (var, stat), c in sorted(S.items()): w.writerow([var, stat, c["agree"], c["differ"], c["nonfinite"], c["error"], f"{mx[(var, stat)]:.3g}"])
for (var, stat), c in sorted(S.items()): print(var, stat, dict(c), f"{mx[(var, stat)]:.3g}")
