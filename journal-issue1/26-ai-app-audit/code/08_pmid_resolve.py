"""D7: resolve every PMID found in realData (S1 union S2) through NCBI E-utilities esummary. Cache: work/pmid_cache.json (restartable). Read-only HTTP GET; generic client name."""
import json, os, time, urllib.request, urllib.parse
from common import *
ids = set()
for s in ("S1", "S2"):
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        for x in json.loads(l).get("recs", []):
            if x.get("pmid"): ids.add(str(x["pmid"]).strip())
cp = os.path.join(WORK, "pmid_cache.json"); cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
todo = sorted(i for i in ids if i not in cache and i.isdigit()); print("unique", len(ids), "todo", len(todo), flush=True)
for a in range(0, len(todo), 100):
    batch = todo[a:a + 100]
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&tool=ma-app-audit&id=" + ",".join(batch)
    for attempt in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ma-app-audit/1.0"}), timeout=60)); break
        except Exception as e:
            print("retry", attempt, str(e)[:80], flush=True); time.sleep(3 * (attempt + 1)); j = None
    if j is None: continue
    for i in batch:
        r = j.get("result", {}).get(i)
        if not r or "error" in r: cache[i] = {"resolved": False}
        else: cache[i] = {"resolved": True, "title": r.get("title"), "pubdate": r.get("pubdate"), "year": (r.get("pubdate") or "")[:4], "source": r.get("source"), "pubtype": r.get("pubtype"), "first_author": (r.get("authors") or [{}])[0].get("name")}
    json.dump(cache, open(cp, "w", encoding="utf-8")); print(a, len(cache), flush=True); time.sleep(0.5)
