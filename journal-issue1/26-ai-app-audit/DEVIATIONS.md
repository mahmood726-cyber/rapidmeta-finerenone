# Paper 26: deviations (23 December 2026)

Real deviations from the analysis plan (code/PLAN.txt) and from the process, as recorded in the manuscript. Prepared by an AI agent; no human has checked this list.

1. Plan amendments logged before results: refined ratio-field detector; PubMed check of repeated identifiers, design-paper detector and larger seeded test; redefined estimator-label detector.
2. Post hoc additions (not in the plan): snapshot S3 (12 Dec public main branch), citation-identity check, title reading, check of each doubtful citation against PubMed and ClinicalTrials.gov, trim-and-fill decomposition, check of the later repair (commit 6078a56), reference 19 and the STARD items.
3. Replaced analyses: the 20-case trim-and-fill comparison (metafor forced to the code's side) was superseded by the 19-case comparison with metafor's own side (results/tf_decompose_SUPERSEDED_20case.json kept, marked); title-only citation judgement was replaced by the checked reading.
4. Plan date: stated 9 Dec 2026 16:58 inside code/PLAN.txt; the file's last-modified time is 12 Dec 2026 18:51 and the folder is outside git. No external evidence for the date.
5. 23 Dec 2026 revision (F items): title, abstract, Discussion and Conclusions reworded (F5, F6); Design and Limitation 10 extended (F7); references 18 and 19 swapped (F2); reference 11 date note added (F4); verify_numbers.py repointed and expectations updated (F1); code/body.md synchronised to manuscript.md because it was stale; docx rebuilt (F3). No analysis was re-run except the read-only arXiv check (code/36_recheck_ref11.py).
6. Reference 11: the arXiv record's listed submission date (5 Apr 2026) does not fit its 2606 identifier; unresolved, reported as listed.
