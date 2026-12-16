"""Evidence for checking every NCT-PMID pair that the title reading marked 'unrelated' or 'unclear'.
For each pair: the PubMed record (title, abstract, journal, year, publication types, databank numbers) and the
ClinicalTrials.gov record (titles, acronym, conditions, interventions, secondary IDs, reference list with type).
Pairs are read from results/title_reading.csv of the previous version (argument 1; default results_pre_16dec).
Full text of abstracts goes to work/citation_evidence.json (not for shipping). results/citation_registry.csv holds
the registry facts only. Read-only HTTP GET."""
import csv, json, os, sys, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from common import *
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results_pre_16dec", "title_reading.csv")
pairs = {}
for r in csv.DictReader(open(src, encoding="utf-8")):
    if r["ai_title_verdict"] in ("unrelated", "unclear"):
        p = pairs.setdefault((r["trial_key"][:11], r["pmid"]), {"title_verdict": r["ai_title_verdict"], "snap": set(), "keys": set()})
        p["snap"].add(r["snapshot"]); p["keys"].add(r["trial_key"])
def get(url, data=None):
    for a in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "ma-app-audit/1.0"}), timeout=90).read()
        except Exception as e:
            last = e; time.sleep(3 * (a + 1))
    raise SystemExit(f"unavailable: {url} {last}")
cp = os.path.join(WORK, "citation_evidence.json")
ev = json.load(open(cp, encoding="utf-8")) if os.path.exists(cp) else {"pubmed": {}, "ctgov": {}, "retrieved": time.strftime("%Y-%m-%d")}
todo = sorted({p for _, p in pairs} - set(ev["pubmed"]))
if todo:
    x = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "tool": "ma-app-audit", "id": ",".join(todo)}).encode())
    for art in ET.fromstring(x).findall(".//PubmedArticle"):
        m = art.find("./MedlineCitation")
        txt = lambda e: "".join(e.itertext()) if e is not None else ""
        ev["pubmed"][m.findtext("PMID")] = {"title": txt(m.find("Article/ArticleTitle")),
            "abstract": " ".join(txt(a) for a in m.findall("Article/Abstract/AbstractText")),
            "journal": m.findtext("Article/Journal/ISOAbbreviation"),
            "year": m.findtext("Article/Journal/JournalIssue/PubDate/Year") or (m.findtext("Article/Journal/JournalIssue/PubDate/MedlineDate") or "")[:4],
            "types": [t.text for t in m.findall("Article/PublicationTypeList/PublicationType")],
            "databank": [a.text for a in m.findall("Article/DataBankList//AccessionNumber")]}
for n, _ in sorted(pairs):
    if n in ev["ctgov"]: continue
    j = json.loads(get(f"https://clinicaltrials.gov/api/v2/studies/{n}"))["protocolSection"]
    i = j.get("identificationModule", {})
    ev["ctgov"][n] = {"brief": i.get("briefTitle"), "official": i.get("officialTitle"), "acronym": i.get("acronym"),
        "org_id": i.get("orgStudyIdInfo", {}).get("id"), "secondary_ids": [s.get("id") for s in i.get("secondaryIdInfos", [])],
        "conditions": j.get("conditionsModule", {}).get("conditions", []),
        "interventions": [a.get("name") for a in j.get("armsInterventionsModule", {}).get("interventions", [])],
        "start": j.get("statusModule", {}).get("startDateStruct", {}).get("date"),
        "enrollment": j.get("designModule", {}).get("enrollmentInfo", {}).get("count"),
        "references": [{"pmid": r.get("pmid"), "type": r.get("type"), "citation": r.get("citation")} for r in j.get("referencesModule", {}).get("references", [])]}
    time.sleep(0.2)
json.dump(ev, open(cp, "w", encoding="utf-8"), indent=1)
with open(os.path.join(RES, "citation_registry.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["nct", "pmid", "title_verdict_12dec", "snapshots", "registry_lists_pmid_as", "registry_brief_title", "pubmed_year", "pubmed_journal", "pubmed_title", "retrieved"])
    for (n, p), v in sorted(pairs.items()):
        c, a = ev["ctgov"][n], ev["pubmed"].get(p, {})
        w.writerow([n, p, v["title_verdict"], " ".join(sorted(v["snap"])), " ".join(sorted({r["type"] for r in c["references"] if r["pmid"] == p})) or "not listed", c["brief"], a.get("year"), a.get("journal"), a.get("title"), ev["retrieved"]])
print("pairs", len(pairs), "missing pubmed", [p for _, p in pairs if p not in ev["pubmed"]])
