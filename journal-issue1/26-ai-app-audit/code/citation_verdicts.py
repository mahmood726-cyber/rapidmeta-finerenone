"""Verdicts from checking each NCT-PMID pair marked 'unrelated' or 'unclear' by the first title reading against the
PubMed record (title, journal, publication type, abstract) and the ClinicalTrials.gov record (titles, interventions,
conditions, reference list). Evidence: 30_citation_evidence.py. Read by an AI system; no human has checked them.
different_subject: the article is about another subject, or cannot be a report of this trial.
different_study_same_topic: same drug, disease or field, but verifiably not a report of this trial.
report_of_trial: the article reports this trial or an analysis of its data (the first reading was wrong).
not_verified: linked or possibly linked, or the record is too thin to decide. Not counted as an error."""
P = lambda s: [tuple(x.split(":")) for x in s.split()]
REPORT = {  # NCT:PMID -> reason
 ("00026273", "19451425"): "PETACC-3 primary paper; registry secondary ID PETACC-3 and RESULT reference",
 ("00042289", "16470119"): "abstract names the P1026s study",
 ("01803087", "25808292"): "three-way crossover in adolescent asthma with the registered formulation",
 ("02327208", "27054679"): "Arctic military training supplementation trial; RESULT reference",
 ("03249584", "33129427"): "OPuS One named in title; RESULT reference"}
NOT_VERIFIED = {
 ("00033631", "17825932"): "planning study on the RTOG 0126 protocol, not the trial report",
 ("00209274", "16305903"): "surgical revision series after clip repair; patient overlap unknown",
 ("00500656", "17073887"): "icatibant article without abstract; may summarise this trial",
 ("02070757", "26096377"): "dose justification for the phase 3 programme",
 ("03112603", "34080802"): "meeting abstract collection; content not read"}
SAME_TOPIC = {
 ("00466492", "10816184"): "Kress 2000 daily-interruption trial; published before this trial started",
 ("00814671", "16141439"): "mouse study; registry trial is in patients",
 ("01629186", "21513991"): "retrospective laser supraglottoplasty series",
 ("02564263", "31682550"): "KEYNOTE-158, another pembrolizumab trial",
 ("03021499", "21943027"): "PROMISE, voclosporin in kidney transplantation",
 ("03533790", "26289641"): "DEP regimen study registered in China; other regimen",
 ("03543683", "27959700"): "AURA3 (NCT02151981), another osimertinib trial",
 ("03700905", "19156911"): "2009 narrative review",
 ("05178823", "24060558"): "in vitro antiseptic study"}
DIFFERENT = set(P("""00307398:17615311 00355498:21791717 00415350:23715074 01090427:26431581 01200654:21982001
01206062:28028821 01373281:25005549 01446939:30403611 01514461:26461763 01550588:29773159 01616225:29874196
01647932:36129036 01700751:30898215 01710033:32098496 01756729:30765211 01757535:32805049 01920698:30215933
01953419:27108754 02100722:34735696 02124772:33555917 02273141:29653469 02292537:29466842 02321644:31694807
02371512:39213188 02497001:30343029 02619760:31237646 02619942:33971151 02632409:34037414 02657434:33181344
02706951:31151808 02728752:36349903 02796534:33105069 02842125:29874143 03012880:34474595 03014427:33075345
03037385:33857391 03073200:32533851 03090802:33148812 03164564:35594553 03224507:34534476 03657017:36018917
03782792:34758253 04003155:36754086 04034771:42084858 04093635:36996349 04157751:35379973 04224987:38913641
04388943:34425068 04557098:35829003 05210790:39530341"""))
def verdict(nct8, pmid):
    k = (nct8, pmid)
    if k in DIFFERENT: return "different_subject"
    for d, v in ((SAME_TOPIC, "different_study_same_topic"), (REPORT, "report_of_trial"), (NOT_VERIFIED, "not_verified")):
        if k in d: return v
    return None
