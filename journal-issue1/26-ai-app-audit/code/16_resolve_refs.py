"""Resolve every manuscript reference by DOI through CrossRef (api.crossref.org/works/<doi>) and arXiv ids through the arXiv API; compare first-author surname, year and journal fragment. Output results/references_resolved.json"""
import json, urllib.request, urllib.parse, os, re, time
from common import *
REFS = [  # key, doi, first author surname, year, journal fragment
 ("Tambon2025", "10.1007/s10664-025-10614-4", "Tambon", 2025, "Empirical Software"),
 ("Dobler2025", "10.1002/sim.70263", "Dobler", 2025, "Statistics in Medicine"),
 ("Salzmann2026", "10.1002/ksa.70379", "Salzmann", 2026, "Knee Surgery"),
 ("Azaad2026", "10.3758/s13428-026-03020-1", "Azaad", 2026, "Behavior Research"),
 ("Shin2024", "10.1007/s10928-024-09921-y", "Shin", 2024, "Pharmacokinetics"),
 ("Walters2023", "10.1038/s41598-023-41032-5", "Walters", 2023, "Scientific Reports"),
 ("Arredondo2026", "10.1007/s00228-026-04136-1", "Arredondo", 2026, "Clinical Pharmacology"),
 ("Viechtbauer2010", "10.18637/jss.v036.i03", "Viechtbauer", 2010, "Statistical Software"),
 ("Viechtbauer2005", "10.3102/10769986030003261", "Viechtbauer", 2005, "Educational and Behavioral"),
 ("DerSimonian1986", "10.1016/0197-2456(86)90046-2", "DerSimonian", 1986, "Controlled Clinical"),
 ("Hartung2001", "10.1002/sim.1009", "Hartung", 2001, "Statistics in Medicine"),
 ("IntHout2014", "10.1186/1471-2288-14-25", "IntHout", 2014, "BMC Medical Research"),
 ("IntHout2016", "10.1136/bmjopen-2015-010247", "IntHout", 2016, "BMJ Open"),
 ("Duval2000", "10.1111/j.0006-341X.2000.00455.x", "Duval", 2000, "Biometrics"),
 ("Egger1997", "10.1136/bmj.315.7109.629", "Egger", 1997, "BMJ"),
 ("Paule1982", "10.6028/jres.087.022", "Paule", 1982, "Research of the National Bureau"),
 ("Knapp2003", "10.1002/sim.1482", "Knapp", 2003, "Statistics in Medicine"),
 ("Veroniki2016", "10.1002/jrsm.1164", "Veroniki", 2016, "Research Synthesis"),
 ("Higgins2002", "10.1002/sim.1186", "Higgins", 2002, "Statistics in Medicine"),
 ("Wilson1927", "10.1080/01621459.1927.10502953", "Wilson", 1927, "Journal of the American Statistical"),
 ("Rover2015", "10.1186/s12874-015-0091-1", "R", 2015, "BMC Medical Research"),
 ("Handbook2019", "10.1002/9781119536604", "Higgins", 2019, ""),
]
UA = {"User-Agent": "ma-app-audit/1.0"}; out = []
for key, doi, au, yr, jr in REFS:
    for attempt in range(4):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers=UA), timeout=40))["message"]; break
        except Exception as e: j = None; err = str(e); time.sleep(4 * (attempt + 1))
    if j is None: out.append({"key": key, "doi": doi, "resolved": False, "error": err}); continue
    a = ((j.get("author") or j.get("editor") or [{}])[0]).get("family"); y = (j.get("issued", {}).get("date-parts") or [[None]])[0][0]; ct = (j.get("container-title") or [""])[0]
    out.append({"key": key, "doi": doi, "resolved": True, "first_author": a, "year": y, "container": ct, "volume": j.get("volume"), "issue": j.get("issue"), "page": j.get("page") or j.get("article-number"), "title": (j.get("title") or [""])[0],
                "author_match": (a or "").lower().startswith(au.lower()), "year_match": y == yr, "journal_match": (jr.lower() in ct.lower()) if jr else None, "n_authors": len(j.get("author") or [])})
    time.sleep(0.4)
for arx in ["2403.08937", "2606.28363"]:
    try:
        x = urllib.request.urlopen(urllib.request.Request("http://export.arxiv.org/api/query?id_list=" + arx, headers=UA), timeout=40).read().decode()
        t = re.search(r"<entry>.*?<title>(.*?)</title>", x, re.S).group(1).strip().replace("\n", " "); pub = re.search(r"<published>(.*?)</published>", x).group(1)
        au = re.findall(r"<author>\s*<name>(.*?)</name>", x); ab = re.search(r"<summary>(.*?)</summary>", x, re.S).group(1).strip().replace("\n", " ")
        out.append({"key": "arXiv" + arx, "arxiv": arx, "resolved": True, "title": t, "published": pub, "first_author": au[0], "n_authors": len(au), "abstract": ab[:900]})
    except Exception as e: out.append({"key": "arXiv" + arx, "resolved": False, "error": str(e)})
json.dump(out, open(os.path.join(RES, "references_resolved.json"), "w"), indent=1, ensure_ascii=False)
for o in out: print({k: o.get(k) for k in ("key", "resolved", "first_author", "year", "author_match", "year_match", "journal_match", "container", "volume", "page", "title")})
