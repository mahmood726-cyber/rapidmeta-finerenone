"""Static detectors D1,D2,D8,D9 on parsed realData + text flags D3-D6 -> results/findings_S?.csv, results/class_counts.csv.
Pre-specified in PLAN.txt section 3. A 'trial record' is a top-level realData entry."""
import json, math, csv, os, sys, collections
from common import *
def load(path): return [json.loads(l) for l in open(path, encoding="utf-8")]
def num(x): return x if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None
RATIO_SKIP = {"MD", "PROPORTION", "SMD", "RD"}
def count_or(r):
    tE, tN, cE, cN = (num(r.get(k)) for k in ("tE", "tN", "cE", "cN"))
    if None in (tE, tN, cE, cN) or tN <= 0 or cN <= 0 or tE < 0 or cE < 0 or tE > tN or cE > cN: return None
    adj = 0.5 if (tE == 0 or cE == 0 or tE == tN or cE == cN) else 0.0
    a, b, c, d = tE + adj, tN - tE + adj, cE + adj, cN - cE + adj
    return (a / b) / (c / d)
def detect(parsed):
    F = []  # (app, detector, trial_key, detail)
    for p in parsed:
        app = p["app"]
        if "parse_error" in p: F.append((app, "PARSE", "", p["parse_error"])); continue
        recs = p["recs"]
        if len(recs) < 2: F.append((app, "D2_k_lt2", "", f"records={len(recs)}"))
        for r in recs:
            est = r.get("estimandType")
            if est in RATIO_SKIP: continue
            e, lo, hi = num(r.get("publishedHR")), num(r.get("hrLCI")), num(r.get("hrUCI"))
            vals = [v for v in (e, lo, hi) if v is not None]
            if any(v <= 0 for v in vals): F.append((app, "D1_ratio_nonpositive", r["key"], f"HR={e} CI={lo},{hi} est={est}"))
            elif None not in (e, lo, hi) and not (lo <= e <= hi): F.append((app, "D1_ci_unordered", r["key"], f"HR={e} CI={lo},{hi}"))
            for o in r.get("allOutcomes", []) or []:
                oe, ol, oh = num(o.get("pubHR")), num(o.get("pubHR_LCI")), num(o.get("pubHR_UCI"))
                if o.get("estimandType") in RATIO_SKIP: continue
                if any(v is not None and v <= 0 for v in (oe, ol, oh)):
                    F.append((app, "D1_ratio_nonpositive", r["key"], f"allOutcomes {o.get('shortLabel')}: {oe},{ol},{oh}")); break
            co = count_or(r)
            if co and e and e > 0 and abs(math.log(co)) > 0.2 and abs(math.log(e)) > 0.2 and (math.log(co) * math.log(e) < 0):
                F.append((app, "D9_direction_contradiction", r["key"], f"publishedHR={e} countOR={co:.3f}"))
        ctl = collections.defaultdict(list)
        for r in recs:
            cE, cN = num(r.get("cE")), num(r.get("cN"))
            if cN and cN > 0: ctl[(cE, cN)].append(r["key"])
        for (cE, cN), ks in ctl.items():
            if len(ks) >= 2: F.append((app, "D8_shared_control", "|".join(ks), f"cE={cE} cN={cN}"))
        pm = collections.defaultdict(list)
        for r in recs:
            if r.get("pmid"): pm[str(r["pmid"])].append(r["key"])
        for k, ks in pm.items():
            if len(ks) >= 2: F.append((app, "D7c_pmid_repeat_in_app", "|".join(ks), f"pmid={k}"))
    return F
def flag_findings(flags):
    F = []
    for f in flags:
        if f["stub"]: continue
        a = f["app"]
        if f["tf_den_2k_plus_1"]: F.append((a, "D3_trimfill_2k+1", "", "denominator (2k+1)"))
        if f["tf_signed_sort"]: F.append((a, "D3b_trimfill_signed_ranking", "", "signed deviation ranking"))
        if f["dl_unguarded"] and not f["dl_guarded"]: F.append((a, "D5_k1_dl_unguarded", "", "tau2_dl without df>0 guard"))
        if f["label_REML"] and not f["reml_trace"] and not f["reml_fn_name"] and f["has_computeCore"]:
            F.append((a, "D4_REML_label_without_REML_score", "", f"REML label x{f['label_REML']}, engine DL only"))
        if f["hksj_floor"]: F.append((a, "D6a_hksj_floor_present", "", "design feature, not counted as defect"))
        if f["se_floor"]: F.append((a, "D6b_se_floor_pattern", "", f"x{f['se_floor']}"))
        if f["pi_t_k_minus_1"] or f["pi_t_k_minus_2"]: F.append((a, "D6c_pi_convention_k-1" if f["pi_t_k_minus_1"] else "D6c_pi_convention_k-2", "", "convention, not defect"))
        if f["z196_for_t"]: F.append((a, "D6d_z196_for_large_df", "", "z=1.96 instead of t for df>30"))
    return F
if __name__ == "__main__":
    summary = {}
    for snap in ("S1", "S2"):
        flags = load(os.path.join(WORK, f"{snap}_flags.jsonl")); parsed = load(os.path.join(WORK, f"{snap}_parsed.jsonl"))
        F = detect(parsed) + flag_findings(flags)
        with open(os.path.join(RES, f"findings_{snap}.csv"), "w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo); w.writerow(["app", "detector", "trial_key", "detail"]); w.writerows(F)
        real = [f for f in flags if not f["stub"]]
        by = collections.defaultdict(set); trials = collections.Counter()
        for a, d, k, _ in F: by[d].add(a); trials[d] += 1 if k else 0
        summary[snap] = {"files": len(flags), "stubs": len(flags) - len(real), "real_apps": len(real),
                         "with_realData": len(parsed), "by": {d: len(v) for d, v in sorted(by.items())}, "trial_level": dict(trials)}
        print(snap, json.dumps(summary[snap], indent=1))
    json.dump(summary, open(os.path.join(RES, "class_counts.json"), "w"), indent=1)
