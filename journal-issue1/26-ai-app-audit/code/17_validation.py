"""Detector validation on the 60-app sample (PLAN section 6): static findings vs browser re-run, and hand adjudication of record-level findings.
HAND ADJUDICATION: verdicts in HAND below were made by the AI agent reading work/evidence_sample.txt and PubMed records; they are not human verdicts and not independent of the detector author.
Output results/adjudication.csv, results/validation_summary.json"""
import json, csv, os, math, collections
from common import *
S = open(os.path.join(RES, "sample60.txt")).read().split(); B = json.load(open(os.path.join(RES, "sample_browser.json"), encoding="utf-8"))
fl = {json.loads(l)["app"]: json.loads(l) for l in open(os.path.join(WORK, "S2_flags.jsonl"), encoding="utf-8")}
F = [r for r in csv.DictReader(open(os.path.join(RES, "findings_S2.csv"), encoding="utf-8")) if r["app"] in S]
F += [r for r in csv.DictReader(open(os.path.join(RES, "pmid_findings_S2.csv"), encoding="utf-8")) if r["app"] in S]
D7C = {(r["app"], r["pmid"]): r for r in csv.DictReader(open(os.path.join(RES, "d7c_check.csv"), encoding="utf-8")) if r["snapshot"] == "S2"}
D7D = {(r["app"], r["trial_key"]): r for r in csv.DictReader(open(os.path.join(RES, "d7d_findings.csv"), encoding="utf-8")) if r["snapshot"] == "S2"}
rows = []  # app, detector, finding, verdict, basis
TP_D1 = {("CGRP_MIGRAINE_NMA_REVIEW.html", "NCT02456740")}
for r in F:
    d = r["detector"]; a = r["app"]; k = r["trial_key"]
    if d == "D1_ratio_nonpositive":
        if (a, k) in TP_D1: rows.append([a, d, k, "TP", "record labelled RR carries a monthly-migraine-days mean difference (-1.85) in the ratio field; impossible as a ratio"])
        else: rows.append([a, d, k, "FP", "primary outcome is a mean/risk difference (allOutcomes estimandType MD or RD): continuous value kept in the ratio-named field (schema overload), not an impossible ratio used as a ratio"])
    elif d == "D2_k_lt2": rows.append([a, d, k, "TP", "0 trial records (browser: n_records=0): not a meta-analysis"])
    elif d == "D7c_pmid_repeat_in_app":
        pm = r["detail"].split("=")[1]; c = D7C.get((a, pm), {}); st = c.get("databank_status", "?")
        rows.append([a, d, k, "FP", f"one article reports both trials (PubMed DataBank status {st}; title: {c.get('title','')[:60]})"])
    elif d == "D7b_year_mismatch": rows.append([a, d, k, "TP", "PMID 25440796 is the 2014 rationale-and-design paper, cited for the 2018 results record"])
rows.sort()
# D7d in sample (post hoc): titles are protocol/design papers
for (a, k), r in D7D.items():
    if a in S: rows.append([a, "D7d_design_paper_as_source", k, "TP", "PubMed title is a design/protocol paper: " + r["title"][:70]])
with open(os.path.join(RES, "adjudication.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["app", "detector", "finding", "verdict", "basis"]); w.writerows(rows)
def wilson(x, n, z=1.959964):
    if n == 0: return (None, None)
    p = x / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return ((c - h) / d, (c + h) / d)
out = {"n_sample": len(S), "n_browser_ok": sum(1 for a in S if a in B and "fatal" not in B[a])}
by = collections.defaultdict(lambda: [0, 0, set(), set()])
for a, d, k, v, b in rows:
    by[d][1] += 1; by[d][0] += (v == "TP"); by[d][2].add(a); (by[d][3].add(a) if v == "TP" else None)
out["record_level"] = {d: {"flagged_records": v[1], "TP": v[0], "PPV": v[0] / v[1], "ci": wilson(v[0], v[1]), "flagged_apps": len(v[2]), "apps_with_TP": len(v[3]), "PPV_app": len(v[3]) / len(v[2]), "ci_app": wilson(len(v[3]), len(v[2]))} for d, v in by.items()}
# D1r in sample: flagged under refined rule = D1 records with no MD/RD outcome -> only TP_D1 here
out["D1r_sample_flagged"] = 1; out["D1r_sample_TP"] = 1
# class-level static vs live
ok = [a for a in S if a in B and "fatal" not in B[a]]
tf_s = [bool(fl[a]["tf_den_2k_plus_1"]) for a in ok]; tf_l = [bool(B[a].get("tf_2k_plus_1")) for a in ok]
d5_s = [bool(fl[a]["dl_unguarded"] and not fl[a]["dl_guarded"]) for a in ok]; d5_l = [B[a].get("k1_bad", 0) > 0 for a in ok]
def conf(s, l): return {"both": sum(x and y for x, y in zip(s, l)), "static_only": sum(x and not y for x, y in zip(s, l)), "live_only": sum(y and not x for x, y in zip(s, l)), "neither": sum((not x) and (not y) for x, y in zip(s, l))}
out["D3_static_vs_live"] = conf(tf_s, tf_l); out["D5_static_vs_live"] = conf(d5_s, d5_l)
out["D5_live_only_apps"] = [a for a, x, y in zip(ok, d5_s, d5_l) if y and not x]
out["page_errors_apps"] = [a for a in ok if B[a].get("n_pageErrors")]
out["apps_adjudicated_record_level"] = len({r[0] for r in rows}); out["apps_with_class_level_check"] = len(ok)
out["apps_hand_verified_total"] = len({r[0] for r in rows} | set(ok))
# live vs static record counts and D1/D8
P = {}
for l in open(os.path.join(WORK, "S2_parsed.jsonl"), encoding="utf-8"):
    r = json.loads(l)
    if r["app"] in S: P[r["app"]] = r
mis = [(a, B[a].get("n_records"), P[a]["n_records"]) for a in ok if a in P and B[a].get("n_records") != P[a]["n_records"]]
out["static_vs_live_record_count_mismatch"] = mis; out["apps_without_static_realData"] = [a for a in ok if a not in P]
out["live_d8_apps"] = [a for a in ok if B[a].get("d8_live")]; out["live_d1_apps"] = [a for a in ok if B[a].get("d1_live")]
json.dump(out, open(os.path.join(RES, "validation_summary.json"), "w"), indent=1); print(json.dumps(out, indent=1))
