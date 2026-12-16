"""Figures (300 dpi PNG) and the numbers behind the tables. Output figures/*.png, results/tables.json"""
import json, csv, os, collections, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common import *
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C1, C2, C3, GR = "#c0504d", "#4f81bd", "#9bbb59", "#7f7f7f"   # S1 red, S2 blue (distinct lightness also differs), accent
cc = json.load(open(os.path.join(RES, "class_counts.json"))); ex = json.load(open(os.path.join(RES, "extra_counts.json"))); pm = json.load(open(os.path.join(RES, "pmid_counts.json")))
inv = json.load(open(os.path.join(RES, "inventory.json"))); dates = list(csv.DictReader(open(os.path.join(RES, "file_counts_by_date.csv"))))
# ---- Figure 1
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
x = [d["date"] for d in dates]; y = [int(d["root_REVIEW_html"]) for d in dates]
ax[0].plot(range(len(y)), y, "-o", color=C2); [ax[0].annotate(str(v), (i, v), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8) for i, v in enumerate(y)]
ax[0].set_xticks(range(len(y))); ax[0].set_xticklabels(x, rotation=45, ha="right", fontsize=7); ax[0].set_ylabel("root-level *_REVIEW.html files"); ax[0].set_title("A. Files in the repository root over time", loc="left", fontsize=9); ax[0].set_ylim(0, 2300)
snaps = ["S1\n9 Jul (1,448 files)", "S2\n13 Aug (1,216 files)"]; real = [inv["S1_real"], inv["S2_real"]]; stub = [inv["S1_stubs"], inv["S2_stubs"]]
ax[1].bar(snaps, real, color=C2, label="real apps"); ax[1].bar(snaps, stub, bottom=real, color="#d9d9d9", label="redirect stubs (<5 KB)")
for i in range(2): ax[1].text(i, real[i] / 2, str(real[i]), ha="center", color="white", fontweight="bold"); ax[1].text(i, real[i] + stub[i] / 2, str(stub[i]), ha="center")
ax[1].set_ylabel("files"); ax[1].legend(frameon=False, fontsize=8, loc="upper right"); ax[1].set_title("B. Real apps and stubs", loc="left", fontsize=9); ax[1].set_ylim(0, 1700)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "figure1_inventory.png"), dpi=300); plt.close()
# ---- Figure 2 defect prevalence
n1, n2 = inv["S1_real"], inv["S2_real"]; b1, b2 = cc["S1"]["by"], cc["S2"]["by"]
d4b = json.load(open(os.path.join(RES, "d4b_counts.json")))
UNG = {"1c5d08134830", "c72542843e4d", "551b2c2d7fc1", "6fb28e389171"}
d5b = {sn: sum(1 for l in open(os.path.join(WORK, f"{sn}_features.jsonl"), encoding="utf-8") if (json.loads(l)["len"] >= 5000 and json.loads(l)["computeCore_sha"] in UNG)) for sn in ("S1", "S2")}
json.dump(d5b, open(os.path.join(RES, "d5b_counts.json"), "w"))
items = [("Trim-and-fill: signed ranks and 2k+1", b1.get("D3_trimfill_2k+1", 0), b2.get("D3_trimfill_2k+1", 0)),
         ("Pooling function can fail on a single trial", d5b["S1"], d5b["S2"]),
         ("Page says REML; DerSimonian-Laird computed", d4b["S1"]["of_which_text_claims_REML"], d4b["S2"]["of_which_text_claims_REML"]),
         ("Stored year differs >1 from PubMed year", pm["S1"]["apps_by"].get("D7b_year_mismatch", 0), pm["S2"]["apps_by"].get("D7b_year_mismatch", 0)),
         ("Cited title is a design or protocol paper", ex["S1"]["D7d_apps"], ex["S2"]["D7d_apps"]),
         ("PMID does not resolve", pm["S1"]["apps_by"].get("D7a_unresolved_pmid", 0), pm["S2"]["apps_by"].get("D7a_unresolved_pmid", 0)),
         ("Fewer than 2 trial records", b1.get("D2_k_lt2", 0), b2.get("D2_k_lt2", 0)),
         ("Ratio field zero or negative, refined", ex["S1"]["D1r_apps"], ex["S2"]["D1r_apps"]),
         ("Ratio field zero or negative, raw (mostly differences)", b1.get("D1_ratio_nonpositive", 0), b2.get("D1_ratio_nonpositive", 0))]
s3 = json.load(open(os.path.join(RES, "s3_counts.json"))); n3 = s3["real_apps"]; y3 = s3["year_field"]["S3"]
v3 = [s3["trimfill_2k_plus_1"], s3["single_trial_engine_D5b"], s3["reml_text_dl_count"], y3["year_mismatch_apps"], s3["D7d"], y3["unresolved_apps"], s3["D2_k_lt2"], s3["D1r"], s3["D1_raw"]]
fig, ax = plt.subplots(figsize=(8.8, 6.4)); yy = range(len(items)); h = 0.27
for off, vals, n, col, lab in ((-h, [a for _, a, _ in items], n1, C1, f"S1, 9 Jul (n={n1} real apps)"), (0, [b for _, _, b in items], n2, C2, f"S2, 13 Aug branch (n={n2})"), (h, v3, n3, C3, f"S3, public main 12 Dec, before fix (n={n3})")):
    ax.barh([i + off for i in yy], [100 * v / n for v in vals], h, color=col, label=lab)
    for i, v in enumerate(vals): ax.text(100 * v / n + 1, i + off, str(v), va="center", fontsize=6.5)
ax.set_yticks(list(yy)); ax.set_yticklabels([t for t, _, _ in items], fontsize=8); ax.invert_yaxis(); ax.set_xlabel("apps flagged (% of real apps; counts beside bars; detector output, not confirmed defects)"); ax.set_xlim(0, 112)
ax.legend(frameon=False, fontsize=8, loc="lower right"); plt.tight_layout(); plt.savefig(os.path.join(FIG, "figure2_prevalence.png"), dpi=300); plt.close()
# ---- Figure 3 engine agreement
eng = list(csv.DictReader(open(os.path.join(RES, "engine_comparison.csv")))); ven = list(csv.DictReader(open(os.path.join(RES, "engine_vendor_comparison.csv")))); cont = list(csv.DictReader(open(os.path.join(RES, "engine_cont_comparison.csv"))))
LAB = {"1fce9e877cbb": "A", "1c5d08134830": "B", "c72542843e4d": "C", "7616cbdb2eb4": "D", "551b2c2d7fc1": "E (DL)", "6fb28e389171": "F (DL)"}
GRP = [("pooled estimate", ["pooled_log_vs_REML", "pooled_log_vs_DL"]), ("standard error", ["se_vs_REML", "se_vs_DL"]), ("tau2 (own estimator)", ["tau2_used_vs_REML", "tau2_used_vs_DL"]), ("Q", ["Q"]), ("I2", ["I2_higgins"]),
       ("z CI", ["CI_z_lo", "CI_z_hi", "CI_z_lo_vs_DL", "CI_z_hi_vs_DL"]), ("HKSJ CI (floor)", ["HKSJ_lo_vs_floor", "HKSJ_hi_vs_floor"]), ("prediction interval", ["PI_t_km1_lo", "PI_t_km1_hi"]), ("Egger intercept", ["Egger_intercept"])]
cols = list(LAB.values()); M = []
for g, stats in GRP:
    row = []
    for var, lab in LAB.items():
        use = [r for r in eng if r["variant"] == var and r["statistic"] in stats and not (var in ("551b2c2d7fc1", "6fb28e389171") and r["statistic"] in ("pooled_log_vs_REML", "se_vs_REML", "tau2_used_vs_REML", "CI_z_lo", "CI_z_hi"))]
        if var not in ("551b2c2d7fc1", "6fb28e389171"): use = [r for r in use if not r["statistic"].endswith("_DL")]
        if var in ("551b2c2d7fc1", "6fb28e389171") and g in ("HKSJ CI (floor)", "prediction interval"):
            use = [r for r in eng if r["variant"] == var and r["statistic"] in [x + "_DL" for x in stats]]
        row.append(sum(r["result"] == "agree" for r in use) / len(use) if use else float("nan"))
    M.append(row)
import numpy as np
M = np.array(M, float)
fig, ax = plt.subplots(1, 2, figsize=(10.2, 5.0), gridspec_kw={"width_ratios": [1.15, 1]})
im = ax[0].imshow(M, vmin=0, vmax=1, cmap="Blues", aspect="auto"); ax[0].set_xticks(range(len(cols))); ax[0].set_xticklabels(cols, fontsize=8); ax[0].set_yticks(range(len(GRP))); ax[0].set_yticklabels([g for g, _ in GRP], fontsize=8)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if not np.isnan(M[i, j]): ax[0].text(j, i, f"{M[i,j]:.2f}", ha="center", va="center", fontsize=7, color="white" if M[i, j] > 0.6 else "black")
ax[0].set_title("A. Share of test cases agreeing with metafor", loc="left", fontsize=9); ax[0].set_xlabel("in-page engine variant (see Table 5)")
tfd = json.load(open(os.path.join(RES, "tf_default.json"))); ref = tfd["k0_metafor"]; h0 = sorted(tfd["engines"])[0]
rng = np.random.default_rng(1); jit = lambda v: np.array(v) + rng.uniform(-.15, .15, len(v))
ax[1].plot([-.5, 8.5], [-.5, 8.5], color=GR, lw=.8)
for key, mk, fc, ec, lab in (("shipped", "o", C1, C1, "as shipped"), ("ranks_denominator", "s", "none", C3, "ranks and denominator corrected"), ("all_three", "x", C2, C2, "all three faults corrected")):
    ax[1].scatter(jit(ref), jit(tfd["k0_by_case"][h0 + "|" + key]), s=28, marker=mk, facecolors=fc, edgecolors=None if mk == "x" else ec, label=lab)
ax[1].set_xlabel("missing studies, metafor (L0, side chosen by metafor)"); ax[1].set_ylabel("missing studies, application code (jittered)")
ax[1].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.17)); ax[1].set_title(f"B. Trim-and-fill, {len(ref)} test cases", loc="left", fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "figure3_engine.png"), dpi=300); plt.close()
json.dump({"fig2_items": items, "heatmap": {"rows": [g for g, _ in GRP], "cols": cols, "values": M.tolist()}}, open(os.path.join(RES, "tables.json"), "w"), indent=1, default=lambda x: None)
print("figures written"); print(items)
