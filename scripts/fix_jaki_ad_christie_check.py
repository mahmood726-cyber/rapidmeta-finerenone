#!/usr/bin/env python
"""Correct JADE MONO-1/2 and MEASURE-UP 1/2 records in JAKI_AD_REVIEW.html.

Prompted by Christie Spinks's cross-check of the extraction cards against the
trial papers (15 Dec 2026). Every change below was re-checked against the
primary source before being applied:

  JADE MONO-1  Simpson EL, Lancet 2020;396:255-266 (accepted manuscript,
               White Rose eprint 165266): 154 randomised to 200 mg, 77 to
               placebo; IGA response 67/153 vs 6/76; nausea 31/154 (20%);
               headache 15/154 (10%); herpes zoster 2/154 (1%); 137/154
               completed treatment.
  JADE MONO-2  Silverberg JI, JAMA Dermatol 2020;156:863-873 (PMC7271424):
               IGA response 59/155 vs 7/77; risk difference 28.7%
               (18.6-38.8); nasopharyngitis 12/155 (7.7%); acne 9/155
               (5.8%); thrombocytopenia 5/155 (3.2%); 14/155 discontinued
               (141/155 = 91% completed).
  MEASURE UP   Guttman-Yassky E, Lancet 2021;397:2151-2168 (abstract,
               PMID 34023008): MU1 30 mg 177/285 vs 24/281, adjusted
               difference 53.6% (47.2-60.0); MU2 30 mg 147/282 vs 13/278,
               adjusted difference 47.4% (41.0-53.7); acne 49/285 (17%) and
               41/282 (15%).

None of the four papers reports a risk ratio, so the previous "published"
RRs (5.54, 4.25, 7.43, 11.16) are replaced by count-derived RRs (Katz log
CI, the same method the BREEZE-AD records already use) and the evidence
text now says so. The serious-infection figures for MEASURE UP 1/2 are
taken from the full paper as read by the checker; the full text is paywalled
and could not be re-opened here.

Object-scoped, asserting, idempotent (same pattern as
fix_jaki_ad_measureup.py).
"""
from __future__ import annotations
import importlib.util
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(REPO, "JAKI_AD_REVIEW.html")
_spec = importlib.util.spec_from_file_location(
    "dia", os.path.join(REPO, "scripts", "data_integrity_audit.py"))
dia = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dia)

EDITS = {
    "NCT03349060": [  # JADE MONO-1
        ("baseline:{n:232,", "baseline:{n:231,"),
        ("tE:67,tN:155,cE:6,cN:77", "tE:67,tN:153,cE:6,cN:76"),
        ("publishedHR:5.54,hrLCI:2.52,hrUCI:12.18",
         "publishedHR:5.55,hrLCI:2.52,hrUCI:12.21"),
        ("effect:5.54,lci:2.52,uci:12.18", "effect:5.55,lci:2.52,uci:12.21"),
        ("abrocitinib 200 mg (n=156), abrocitinib 100 mg (n=156)",
         "abrocitinib 200 mg (n=154), abrocitinib 100 mg (n=156)"),
        ("This app analyses the 200 mg vs placebo comparison (n=155 evaluable vs n=77).",
         "This app analyses the 200 mg vs placebo comparison (n=153 vs n=76 with week-12 IGA data; 154 vs 77 randomised)."),
        ('highlights:["387","155","77","abrocitinib 200 mg"',
         'highlights:["387","153","76","abrocitinib 200 mg"'),
        ("abrocitinib 200 mg 43.8% (67/155) vs placebo 7.9% (6/77); risk ratio 5.54 (95% CI 2.52-12.18; P<0.001).",
         "abrocitinib 200 mg 43.8% (67/153) vs placebo 7.9% (6/76); P<0.0001. Count-derived risk ratio 5.55 (95% CI 2.52-12.21); the paper does not report a risk ratio."),
        ('highlights:["43.8%","7.9%","RR 5.54","EASI-75 62.7%"]',
         'highlights:["43.8%","7.9%","5.55","EASI-75 62.7%"]'),
        ("Nausea 14% (200 mg), headache 10%, herpes zoster rare.",
         "Nausea 20% (31/154, 200 mg), headache 10% (15/154), herpes zoster 1% (2/154)."),
        ('highlights:["57%","15%","nausea 14%","zoster"]',
         'highlights:["57%","15%","Nausea 20%","zoster"]'),
        ("D3 LOW - 91% completion.", "D3 LOW - 89% completion (137/154 on 200 mg)."),
    ],
    "NCT03575871": [  # JADE MONO-2
        ("tE:59,tN:155,cE:7,cN:78", "tE:59,tN:155,cE:7,cN:77"),
        ("publishedHR:4.25,hrLCI:2.04,hrUCI:8.85",
         "publishedHR:4.19,hrLCI:2.01,hrUCI:8.73"),
        ("effect:4.25,lci:2.04,uci:8.85", "effect:4.19,lci:2.01,uci:8.73"),
        ("This app analyses the 200 mg vs placebo comparison (n=155 vs n=78).",
         "This app analyses the 200 mg vs placebo comparison (n=155 vs n=77 with week-12 IGA data; 155 vs 78 randomised)."),
        ('highlights:["391","155","78","200 mg"',
         'highlights:["391","155","77","200 mg"'),
        ("abrocitinib 200 mg 38.1% (59/155) vs placebo 9.1% (7/78); risk ratio 4.25 (95% CI 2.04-8.85; P<0.001).",
         "abrocitinib 200 mg 38.1% (59/155) vs placebo 9.1% (7/77); risk difference 28.7% (95% CI 18.6-38.8; P<0.001). Count-derived risk ratio 4.19 (95% CI 2.01-8.73); the paper does not report a risk ratio."),
        ('highlights:["38.1%","9.1%","RR 4.25","EASI-75 61.0%"]',
         'highlights:["38.1%","9.1%","4.19","EASI-75 61.0%"]'),
        ("PP-NRS >=4-point improvement: 55% (200 mg) vs 12% (placebo). Nausea 14%, nasopharyngitis 14%, acne 5%. Thrombocytopaenia transient.",
         "PP-NRS >=4-point improvement: 55.3% (200 mg) vs 11.5% (placebo). Nausea 14.2% (22/155), nasopharyngitis 7.7% (12/155), acne 5.8% (9/155). Thrombocytopenia 3.2% (5/155) on 200 mg (none on 100 mg or placebo); platelet counts fell to a week-4 nadir and returned toward baseline on treatment."),
        ('highlights:["55%","12%","nausea 14%"]',
         'highlights:["55.3%","11.5%","Nausea 14.2%"]'),
        ("D3 LOW - 89% completion.", "D3 LOW - 91% completion (141/155 on 200 mg)."),
    ],
    "NCT03569293": [  # MEASURE-UP 1
        ("publishedHR:7.43,hrLCI:4.99,hrUCI:11.08",
         "publishedHR:7.27,hrLCI:4.91,hrUCI:10.77"),
        ("effect:7.43,lci:4.99,uci:11.08", "effect:7.27,lci:4.91,uci:10.77"),
        ("This app analyses the 30 mg vs placebo comparison (n=281 evaluable).",
         "This app analyses the 30 mg vs placebo comparison (n=285 vs n=281)."),
        ("upadacitinib 30 mg 62% (171/281) vs placebo 8% (23/281); risk ratio 7.43 (95% CI 4.99-11.08; P<0.0001).",
         "upadacitinib 30 mg 62% (177/285) vs placebo 8% (24/281); adjusted difference 53.6% (95% CI 47.2-60.0; P<0.0001). Count-derived risk ratio 7.27 (95% CI 4.91-10.77); the paper does not report a risk ratio."),
        ('highlights:["62%","8%","RR 7.43","EASI-75 80%"]',
         'highlights:["62%","8%","7.27","EASI-75 80%"]'),
        ("Serious infection 1.1% vs 0.7%.", "Serious infection 1% (2/285) vs 0."),
    ],
    "NCT03607422": [  # MEASURE-UP 2
        ("publishedHR:11.16,hrLCI:6.49,hrUCI:19.18",
         "publishedHR:11.15,hrLCI:6.48,hrUCI:19.17"),
        ("effect:11.16,lci:6.49,uci:19.18", "effect:11.15,lci:6.48,uci:19.17"),
        ("This app analyses the 30 mg vs placebo comparison (n=276 evaluable).",
         "This app analyses the 30 mg vs placebo comparison (n=282 vs n=278)."),
        ("upadacitinib 30 mg 52% (144/276) vs placebo 5% (13/278); risk ratio 11.16 (95% CI 6.49-19.18; P<0.0001).",
         "upadacitinib 30 mg 52% (147/282) vs placebo 5% (13/278); adjusted difference 47.4% (95% CI 41.0-53.7; P<0.0001). Count-derived risk ratio 11.15 (95% CI 6.48-19.17); the paper does not report a risk ratio."),
        ('highlights:["52%","5%","RR 11.16","EASI-75 73%"]',
         'highlights:["52%","5%","11.15","EASI-75 73%"]'),
        ("Acne 13% (30 mg). Serious infection 2% vs 2%.",
         "Acne 15% (41/282, 30 mg). Serious infection 1% vs 1% (2 vs 2)."),
        ('highlights:["60%","9%","acne 13%"]', 'highlights:["60%","9%","Acne 15%"]'),
    ],
}


def main():
    data = open(PATH, "rb").read().decode("utf-8")
    total = 0
    seen = set()
    for key, obj in dia.find_trial_objects(data):
        nct = key.split("_")[0]
        edits = EDITS.get(nct)
        if not edits:
            continue
        seen.add(nct)
        new_obj = obj
        for old, new in edits:
            if old not in new_obj:
                assert new in new_obj, f"{nct}: neither old nor new present for {old!r}"
                continue
            assert new_obj.count(old) == 1, f"{nct}: {old!r} not unique in object"
            new_obj = new_obj.replace(old, new, 1)
        if new_obj != obj:
            assert data.count(obj) == 1, f"{nct}: object not unique in file"
            data = data.replace(obj, new_obj, 1)
            total += 1
            print(f"updated {nct}")
    assert seen == set(EDITS), f"missing trial objects: {set(EDITS) - seen}"
    open(PATH, "wb").write(data.encode("utf-8"))
    print(f"records updated: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
