"""Accuracy check of the 'PMID does not resolve' flag: query esummary again, today, for every flagged identifier.
Writes results/unresolved_check.json. Read-only HTTP GET."""
import csv, json, os, time, urllib.request
from common import *
out = {"retrieved": time.strftime("%Y-%m-%d"), "snapshots": {}}
for s in ("S1", "S2"):
    ids = sorted({r["detail"].split("pmid=")[1].split()[0].rstrip(":") for r in csv.DictReader(open(os.path.join(RES, f"pmid_findings_{s}.csv"), encoding="utf-8")) if r["detector"] == "D7a_unresolved_pmid"})
    j = json.load(urllib.request.urlopen(urllib.request.Request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&tool=ma-app-audit&id=" + ",".join(ids), headers={"User-Agent": "ma-app-audit/1.0"}), timeout=60))["result"]
    bad = [i for i in ids if i not in j or "error" in j[i]]
    out["snapshots"][s] = {"flagged_identifiers": len(ids), "still_unresolved": len(bad), "resolved_today": [i for i in ids if i not in bad]}
    time.sleep(1)
json.dump(out, open(os.path.join(RES, "unresolved_check.json"), "w"), indent=1); print(out)
