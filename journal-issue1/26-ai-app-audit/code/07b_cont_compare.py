"""ContinuousMDEngine variants vs metafor (MD / generic yi-vi). Output results/engine_cont_comparison.csv"""
import json, os, math, csv, collections
from common import *
TC = {c["case"]: c for c in json.load(open(os.path.join(RES, "engine_truth_cont.json"), encoding="utf-8"))}
R = json.load(open(os.path.join(RES, "engine_cont_raw.json"), encoding="utf-8"))
def fin(x): return isinstance(x, (int, float)) and math.isfinite(x)
rows = []
def cmp(var, case, stat, app, truth, tol=1e-6):
    if truth is None: return
    if stat.startswith(("HKSJ", "PI")): tol = 1e-4
    if not fin(app): rows.append([var, case, stat, app, truth, "", "nonfinite"]); return
    d = abs(app - truth); rows.append([var, case, stat, app, truth, d, "agree" if d <= tol * max(1, abs(truth)) else "differ"])
for var, v in R.items():
    for case, c in v.get("cases", {}).items():
        t = TC[case]
        if not c.get("ok"): rows.append([var, case, "run", None, None, "", "error"]); continue
        o = c["o"]
        if t["k"] < 2: cmp(var, case, "pooled", o["pLogOR"] if fin(o.get("pLogOR")) else None, t["single"]["b"]); continue
        pl = o["pLogOR"] if fin(o.get("pLogOR")) else (o["lci"] + o["uci"]) / 2; cmp(var, case, "pooled", pl, t["reml"]["b"], 1e-6); cmp(var, case, "tau2_vs_REML", o["tau2"], t["reml"]["tau2"]); cmp(var, case, "tau2_vs_DL", o["tau2"], t["dl"]["tau2"])
        cmp(var, case, "Q", o["Q"], t["Q"]); cmp(var, case, "HKSJ_lo_floor", o["hksjLCI"], t["knha_floor"]["lo"]); cmp(var, case, "HKSJ_hi_floor", o["hksjUCI"], t["knha_floor"]["hi"])
        if t["k"] >= 3: cmp(var, case, "PI_lo", o["piLCI"], t["pi_t_km1"]["lo"]); cmp(var, case, "PI_hi", o["piUCI"], t["pi_t_km1"]["hi"])
with open(os.path.join(RES, "engine_cont_comparison.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["variant", "case", "statistic", "app", "metafor", "abs_diff", "result"]); w.writerows(rows)
S = collections.defaultdict(collections.Counter)
for r in rows: S[(r[0], r[2])][r[6]] += 1
for k, c in sorted(S.items()): print(k, dict(c))
