"""Inventory: *_REVIEW.html at root by date (git ls-tree), flow S1 -> S2 (kept / moved to delisted/ / removed), stubs by snapshot. Output results/inventory.json, results/file_counts_by_date.csv"""
import json, os, csv, collections
from common import *
dates = ["2026-04-30", "2026-05-14", "2026-06-01", "2026-06-30", "2026-07-09", "2026-08-13"]; rows = []
for d in dates:
    h = git("rev-list", "-1", f"--before={d} 23:59", "HEAD").strip(); names = git("ls-tree", "--name-only", h).split("\n")
    rows.append([d, h[:9], sum(n.endswith("_REVIEW.html") for n in names), sum(n.endswith(".html") for n in names)])
with open(os.path.join(RES, "file_counts_by_date.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "commit", "root_REVIEW_html", "root_html"]); w.writerows(rows)
s1 = set(list_apps("S1")); s2 = set(list_apps("S2"))
deli = {n.split("/", 1)[1] for n in git("ls-tree", "-r", "--name-only", SNAP["S2"], "--", "delisted").split("\n") if n.startswith("delisted/")}
kept = s1 & s2; moved = {n for n in s1 - s2 if n in deli}; removed = s1 - s2 - moved; new = s2 - s1
fl = {s: [json.loads(l) for l in open(os.path.join(WORK, f"{s}_flags.jsonl"), encoding="utf-8")] for s in ("S1", "S2")}
st1 = {r["app"]: r["stub"] for r in fl["S1"]}; st2 = {r["app"]: r["stub"] for r in fl["S2"]}
inv = {"S1_files": len(s1), "S2_files": len(s2), "kept": len(kept), "moved_to_delisted": len(moved), "removed_other": len(removed), "new_in_S2": len(new),
       "S1_stubs": sum(st1.values()), "S2_stubs": sum(st2.values()), "S1_real": len(s1) - sum(st1.values()), "S2_real": len(s2) - sum(st2.values()),
       "moved_real": sum(1 for n in moved if not st1[n]), "removed_real": sum(1 for n in removed if not st1[n]), "kept_real_S1": sum(1 for n in kept if not st1[n]),
       "kept_unchanged_bytes": None,
       "class_S1": dict(collections.Counter(r["class"] for r in fl["S1"] if not r["stub"])), "class_S2": dict(collections.Counter(r["class"] for r in fl["S2"] if not r["stub"])),
       "delisted_dir_REVIEW_html_in_S2": len([n for n in deli if n.endswith("_REVIEW.html")])}
len1 = {r["app"]: r["len"] for r in fl["S1"]}; len2 = {r["app"]: r["len"] for r in fl["S2"]}
inv["kept_real_with_changed_size"] = sum(1 for n in kept if not st2[n] and len1[n] != len2[n])
json.dump(inv, open(os.path.join(RES, "inventory.json"), "w"), indent=1); print(json.dumps(inv, indent=1)); print(rows)
