"""Post hoc. Citation identity that does not depend on the stored year: for every record with an NCT key and a PMID,
does the PubMed record (DataBank accession list, else abstract text) name that NCT number?
listed / other_nct_only / none. Also: what the S1 year-mismatch records became in S2 and S3.
Usage: python 22_citation_identity.py S1 S2 S3. Cache work/efetch_all.json (restartable). Read-only HTTP GET."""
import json, os, re, sys, csv, time, collections, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from common import *
SNAPS = sys.argv[1:] or ["S1", "S2", "S3"]
NCT = re.compile(r"NCT\d{8}")
DESIGN = re.compile(r"rationale and design|design and rationale|study protocol|protocol for|trial protocol|design of the", re.I)
SECOND = re.compile(r"post[- ]hoc|secondary analysis|subgroup|exploratory analysis|extension|sub-?study|pooled analysis|pooled data|in patients with .* from the", re.I)
def recs(s):
    for l in open(os.path.join(WORK, f"{s}_parsed.jsonl"), encoding="utf-8"):
        p = json.loads(l)
        for r in p.get("recs", []):
            yield p["app"], r
cp = os.path.join(WORK, "efetch_all.json"); cache = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {}
ids = sorted({str(r["pmid"]).strip() for s in SNAPS for _, r in recs(s) if str(r.get("pmid") or "").strip().isdigit()})
todo = [i for i in ids if i not in cache]; print("pmids", len(ids), "todo", len(todo), flush=True)
for a in range(0, len(todo), 150):
    b = todo[a:a + 150]
    data = urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "tool": "ma-app-audit", "id": ",".join(b)}).encode()
    for attempt in range(4):
        try:
            x = urllib.request.urlopen(urllib.request.Request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", data=data, headers={"User-Agent": "ma-app-audit/1.0"}), timeout=120).read(); break
        except Exception as e:
            print("retry", str(e)[:60], flush=True); time.sleep(4 * (attempt + 1)); x = None
    if x is None: raise SystemExit("PubMed unavailable; rerun to resume")
    for art in ET.fromstring(x).findall(".//PubmedArticle"):
        pid = art.findtext("./MedlineCitation/PMID")
        acc = sorted({m for e in art.findall("./MedlineCitation/Article/DataBankList//AccessionNumber") for m in NCT.findall(e.text or "")})
        ab = " ".join("".join(t.itertext()) for t in art.findall("./MedlineCitation/Article/Abstract/AbstractText"))
        t = art.find("./MedlineCitation/Article/ArticleTitle")
        py = art.findtext("./MedlineCitation/Article/Journal/JournalIssue/PubDate/Year") or (art.findtext("./MedlineCitation/Article/Journal/JournalIssue/PubDate/MedlineDate") or "")[:4]
        cache[pid] = {"databank": acc, "abstract_nct": sorted(set(NCT.findall(ab))), "title": "".join(t.itertext()) if t is not None else "", "year": py}
    for i in b: cache.setdefault(i, None)
    json.dump(cache, open(cp, "w", encoding="utf-8")); time.sleep(0.5)
def classify(key, c):
    if c is None: return "unresolved"
    named = set(c["databank"]) | set(c["abstract_nct"])
    if key in named: return "listed"
    return "other_nct_only" if named else "none"
out = {}; rows = []; S = {}
for s in SNAPS:
    cnt = collections.Counter(); apps = collections.defaultdict(set); n_pm = 0; S[s] = {}
    for app, r in recs(s):
        pm = str(r.get("pmid") or "").strip()
        if not pm: continue
        n_pm += 1
        m = NCT.match(r["key"])
        S[s][(app, r["key"])] = (pm, r.get("year"))
        if not m: cnt["no_nct_key"] += 1; continue
        c = cache.get(pm); k = classify(m.group(0), c); cnt[k] += 1; apps[k].add(app)
        title = (c or {}).get("title", "")
        tag = "design" if DESIGN.search(title) else ("secondary" if SECOND.search(title) else "")
        if tag: cnt[f"{tag}_title"] += 1; cnt[f"{tag}_title_{k}"] += 1; apps[f"{tag}_title"].add(app)
        if k in ("other_nct_only",) or tag: rows.append([s, app, r["key"], pm, k, tag, title[:160]])
    out[s] = {"records_with_pmid": n_pm, "records": dict(cnt), "apps": {k: len(v) for k, v in apps.items()}}
    print(s, json.dumps(out[s]))
def yr_bad(pm, y):
    c = cache.get(pm)
    return bool(c and isinstance(y, (int, float)) and str(c["year"]).isdigit() and abs(int(c["year"]) - y) > 1)
flag = [k for k, (pm, y) in S.get("S1", {}).items() if yr_bad(pm, y)]
for s in SNAPS:
    if s == "S1" or "S1" not in S: continue
    same = [k for k in flag if k in S[s] and S[s][k][0] == S["S1"][k][0]]
    exact = sum(str(cache[S[s][k][0]]["year"]) == str(S[s][k][1] and int(S[s][k][1])) for k in same)
    ident = collections.Counter(classify(NCT.match(k[1]).group(0), cache[S[s][k][0]]) for k in same if NCT.match(k[1]))
    out[f"S1_year_flagged_in_{s}"] = {"flagged_in_S1": len(flag), "present_same_pmid": len(same), "now_exactly_pubmed_year": exact,
        "still_mismatch": sum(yr_bad(*S[s][k]) for k in same), "present_changed_pmid": sum(k in S[s] and S[s][k][0] != S["S1"][k][0] for k in flag),
        "gone": sum(k not in S[s] for k in flag), "identity_of_same_pmid": dict(ident), "secondary_or_design_title": sum(bool(DESIGN.search(cache[S[s][k][0]]["title"]) or SECOND.search(cache[S[s][k][0]]["title"])) for k in same)}
    print(s, out[f"S1_year_flagged_in_{s}"])
json.dump(out, open(os.path.join(RES, "citation_identity.json"), "w"), indent=1)
with open(os.path.join(RES, "citation_identity_review.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["snapshot", "app", "trial_key", "pmid", "identity", "title_screen", "title"]); w.writerows(rows)
