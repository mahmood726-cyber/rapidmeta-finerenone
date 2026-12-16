"""Post hoc. Records whose PubMed entry does not name the record's NCT number (22_citation_identity.py).
The first pass read titles only; every pair it marked 'unrelated' or 'unclear' was then checked against the PubMed
record and the ClinicalTrials.gov record (citation_verdicts.py). The first-pass lists are kept below so the change
can be traced. Pairs are keyed by NCT number AND PMID. Writes results/title_reading.csv/.json and
results/citation_pairs.csv. No human has checked the verdicts."""
import json, os, re, csv, collections
from common import *
from citation_verdicts import verdict, REPORT, SAME_TOPIC, NOT_VERIFIED
UNRELATED = """03657017 04157751 01647932 02632409 00415350 02100722 04388943 04224987 01803087 02796534 01757535 00307398
02619760 01373281 02728752 01629186 02327208 04034771 03543683 02564263 02321644 03164564 03533790 03012880 04557098
03224507 04003155 04093635 02706951 01206062 02124772 02842125 02657434 03037385 02273141 03073200 01710033 01550588
03014427 01200654 00355498 01616225 03249584 03090802 01446939 00033631 01700751 02497001 01756729 02619942 01920698
02371512 05178823 00814671 03700905 01953419 03021499 00026273 00466492 01090427 02292537 05210790 03782792""".split()
UNCLEAR = "00042289 00209274 02070757 03112603 01514461 00500656".split()
cache = json.load(open(os.path.join(WORK, "efetch_all.json"), encoding="utf-8"))
out, rows, pairs = {}, [], {}
for s in ("S1", "S2", "S3"):
    cnt = collections.Counter(); apps = collections.defaultdict(set)
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        p = json.loads(l)
        for r in p.get("recs", []):
            pm = str(r.get("pmid") or "").strip(); m = re.match(r"NCT(\d{8})", r["key"])
            c = cache.get(pm)
            if not pm or not m or not c or m.group(0) in set(c["databank"]) | set(c["abstract_nct"]): continue
            n8 = m.group(1)
            first = "unrelated" if n8 in UNRELATED else ("unclear" if n8 in UNCLEAR else "related")
            v = verdict(n8, pm) if first != "related" else "related_by_title_not_checked"
            if v is None: raise SystemExit(f"pair without a checked verdict: NCT{n8} {pm}")
            cnt[v] += 1; apps[v].add(p["app"]); cnt["first_" + first] += 1; apps["first_" + first].add(p["app"])
            if v.startswith("different"): cnt["not_a_report"] += 1; apps["not_a_report"].add(p["app"])
            y = r.get("year")
            if v == "different_subject" and isinstance(y, (int, float)) and str(c["year"]) == str(int(y)): cnt["different_subject_year_equals_cited"] += 1
            why = {**REPORT, **SAME_TOPIC, **NOT_VERIFIED}.get((n8, pm), "")
            rows.append([s, p["app"], r["key"], pm, v, first, why, c["title"][:160]])
            if first != "related": pairs.setdefault((n8, pm), {"v": v, "first": first, "why": why, "snap": set(), "title": c["title"]})["snap"].add(s)
    out[s] = {"records": dict(cnt), "apps": {k: len(v) for k, v in apps.items()}}
    print(s, out[s])
with open(os.path.join(RES, "title_reading.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["snapshot", "app", "trial_key", "pmid", "checked_verdict", "first_title_only_verdict_superseded", "reason", "pubmed_title"]); w.writerows(rows)
import collections as _c
json.dump({"pairs_checked": len(pairs), "first_unrelated_pairs": sum(v["first"] == "unrelated" for v in pairs.values()),
    "by_verdict_first_unrelated": dict(_c.Counter(v["v"] for v in pairs.values() if v["first"] == "unrelated")),
    "by_verdict_all": dict(_c.Counter(v["v"] for v in pairs.values())), "by_snapshot": out}, open(os.path.join(RES, "title_reading.json"), "w"), indent=1)
reg = {(r["nct"][3:], r["pmid"]): r["registry_lists_pmid_as"] for r in csv.DictReader(open(os.path.join(RES, "citation_registry.csv"), encoding="utf-8"))}
with open(os.path.join(RES, "citation_pairs.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["nct", "pmid", "checked_verdict", "first_title_only_verdict", "registry_lists_pmid_as", "snapshots", "reason", "pubmed_title"])
    for (n, p), v in sorted(pairs.items()): w.writerow(["NCT" + n, p, v["v"], v["first"], reg[(n, p)], " ".join(sorted(v["snap"])), v["why"], v["title"][:160]])
print(json.load(open(os.path.join(RES, "title_reading.json")))["by_verdict_first_unrelated"])
