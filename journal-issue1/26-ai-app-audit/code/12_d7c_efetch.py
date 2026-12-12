"""For every D7c finding (same PMID under >=2 trial keys in one app): fetch the PubMed record (efetch XML) and check whether the paper itself lists the NCT ids of the keys (DataBank). Output results/d7c_check.csv. Cache work/efetch_cache.json."""
import json, os, re, csv, time, urllib.request, xml.etree.ElementTree as ET, collections
from common import *
cp = os.path.join(WORK, "efetch_cache.json"); cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
F = []
for s in ("S1", "S2"):
    for r in csv.DictReader(open(os.path.join(RES, f"findings_{s}.csv"), encoding="utf-8")):
        if r["detector"] == "D7c_pmid_repeat_in_app": F.append((s, r))
pm = sorted({r["detail"].split("=")[1] for _, r in F}); todo = [p for p in pm if p not in cache]; print(len(F), "findings", len(pm), "pmids", len(todo), "todo", flush=True)
for a in range(0, len(todo), 80):
    b = todo[a:a + 80]
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&tool=ma-app-audit&id=" + ",".join(b)
    x = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ma-app-audit/1.0"}), timeout=90).read()
    root = ET.fromstring(x)
    for art in root.findall(".//PubmedArticle"):
        pid = art.findtext(".//PMID"); acc = [e.text for e in art.findall(".//AccessionNumber")]
        ab = " ".join("".join(t.itertext()) for t in art.findall(".//AbstractText")); cache[pid] = {"nct": acc, "abstract": ab[:2500], "title": art.findtext(".//ArticleTitle")}
    json.dump(cache, open(cp, "w", encoding="utf-8")); time.sleep(0.5)
rows = []
for s, r in F:
    p = r["detail"].split("=")[1]; keys = r["trial_key"].split("|"); c = cache.get(p, {}); ncts = [k for k in keys if re.match(r"NCT\d{8}$", k)]
    listed = [k for k in ncts if k in (c.get("nct") or [])]
    status = "both_listed" if ncts and len(listed) == len(ncts) else ("some_listed" if listed else "none_listed")
    rows.append([s, r["app"], p, r["trial_key"], status, (c.get("title") or "")[:90]])
with open(os.path.join(RES, "d7c_check.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["snapshot", "app", "pmid", "trial_keys", "databank_status", "title"]); w.writerows(rows)
print(collections.Counter((r[0], r[4]) for r in rows))
