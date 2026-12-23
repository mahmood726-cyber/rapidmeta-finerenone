# Silent defects in one repository of AI-assisted meta-analysis applications: an audit against metafor, PubMed and ClinicalTrials.gov

**Article type:** Research (software audit of one repository).

**Author:** [OWNER TO CONFIRM: full author list and order; if the author is a journal editor, consider not being sole or senior author]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM]

**Keywords:** meta-analysis; software validation; large language models; reproducibility; publication bias; quality control

## Abstract

**Background:** Language models can write working statistical software whose errors produce plausible output. We audited one family of single-file browser meta-analysis applications that the author developed with AI assistance.

**Methods:** We examined snapshots of 9 July (S1), 13 August (S2, a working branch) and 12 December 2026 (S3, the public main branch, added post hoc). Pooling and trim-and-fill code was compared with metafor, and stored PubMed identifiers with PubMed and ClinicalTrials.gov records. An AI system wrote and adjudicated all checks; no human has verified them.

**Results:** The publication-bias (trim-and-fill) code gave the wrong number of missing studies in 18 of 19 tests against metafor. It had three faults; correcting all three gave agreement in 19 of 19. It was in 749 of 769 applications (S2) and 744 of 997 (S3), as copies of two functions. The engine comparisons do not cover 253 of the 997 S3 applications, which have no inline engine of the kind tested. At least 46 records in 41 applications (S2), and 24 in 21 (S3), cited a PubMed article on another subject; 8 and 3 more cited a different study on the same topic. A commit that set each stored publication year from the cited identifier made the year check uninformative about whether the article was the right one; it was not aimed at citations, and 44 of the 46 wrong-subject S2 records were not changed by it. Four of six pooling functions divided by zero for some single-trial inputs, and two computed DerSimonian-Laird on pages saying REML. With the estimator matched, pooled estimates agreed with metafor. Trial selection was not assessed.

**Conclusions:** In this codebase core pooling arithmetic agreed with the reference, but side calculations and citations did not. A year-consistency check became uninformative once years were copied from the cited identifier, and wrong citations remained. These findings describe one developer's repository and do not estimate error rates in AI-generated software generally.

## Introduction

Meta-analysis software encodes many choices: the between-study variance estimator, interval method, prediction interval and publication-bias tools [1,2]. Language models can write such software, and early evaluations are mixed: one found deviations when a chatbot reproduced published random-effects calculations [3]; a tutorial warns that outputs need verification [4]; studies of generated code describe recurring bug types and structural errors [5,6]; models fabricate citations [7] yet can help code study properties [8]. Others test statistical programming against reference code [9,10].

The repository audited (`rapidmeta-finerenone`) holds single-file browser applications, each with embedded trial records, an inline pooling engine and shared scripts. They were generated with AI assistance (Claude, Anthropic) under the direction of the author, who owns the repository. This is therefore a self-audit. We asked which defects exist, how many applications carry them, how far the implementations agree with metafor, and whether an automated check keeps its meaning after a change alters the field it reads.

**Prior work.** On 9 December 2026 we searched CrossRef, arXiv and PubMed. We found the work above and an agent pipeline for automated reviews read only as a preprint abstract [11], but no audit of this kind. The search was not systematic; we claim a case series on one codebase and no more.

## Methods

### Design

Descriptive audit. A plan was written on 9 December 2026, after file counts and one application had been inspected and before any detector ran. Its date is the author's own record: no commit fixes it, and we hold no timestamped deposit or registration of it [OWNER TO CONFIRM whether one exists], so a reader cannot check from outside that it preceded the detectors. The plan file on the audit computer has a last-modified time of 12 December 2026 18:51, later than the 9 December 16:58 written inside it, and the folder is outside git; we cannot say why. Three amendments were logged: a refined ratio-field detector; a PubMed check of repeated identifiers, a design-paper detector and a larger seeded test; and a redefined estimator-label detector. No protocol was registered.

We later added, post hoc: snapshot S3, the citation-identity check, the reading of titles, the check of each doubtful citation against PubMed and ClinicalTrials.gov, the decomposition of the trim-and-fill error and the check of the later repair. Two of our own earlier checks proved inadequate and were replaced: a trim-and-fill reference in which metafor was forced to one side, and a judgement of citations from titles alone.

### Population

S1 is commit a9fac2113 (9 July). S2 is commit 456ed6a48, the branch then checked out on the author's computer (13 August). S3 is commit 20413dcc, the public main branch on 12 December; its review files and shared scripts were the same as in the site build served that day (549cda06d). S3 did not contain the S2 branch's later commits, including a correction of publication years. The unit is one review page (an HTML file); a redirect file under 5 KB is a stub, not an application.

### Detectors and reference

Text and data detectors were written by the AI system. Distinct implementations were identified by a hash of the function text. One application per pooling variant was run in headless Chrome and compared with metafor 5.0-1 [12] under R 4.6.0: restricted maximum likelihood (REML) [13], DerSimonian-Laird [14], Knapp-Hartung intervals [15] with and without the floor max(1, q*), prediction intervals on k-1 degrees of freedom (the applications' convention), and Egger regression [16]. Interval references used the same variance estimator as the function being tested. Cases were metafor data sets and constructed cases as odds and risk ratios (22 binary) plus four continuous ones. Agreement was within 1e-6, or 1e-4 for statistics using a t-quantile. Each pooling variant also received 3,000 pseudo-random single-trial inputs.

Trim-and-fill [17] was compared with metafor `trimfill` (L0 estimator, DerSimonian-Laird) with the side chosen by metafor, on the 19 cases with at least three studies for which metafor converged; 14 of them had at least one study imputed. Each fault was corrected alone and in combination, with metafor's side supplied to the application code for the side correction.

### Citations

PubMed identifiers (PMIDs) were resolved through NCBI E-utilities. (a) *Year:* the stored year differed from the PubMed year by more than one. This tests the stored year field, not whether the right article is cited. (b) *Identity:* for records keyed by a ClinicalTrials.gov number (NCT), whether the PubMed record names that number in its databank list or abstract. Absence does not show a wrong citation, since older articles often omit it. (c) *Checked reading:* for records failing (b), the AI system first screened titles and marked doubtful ones. Each distinct trial-article pair so marked was then compared with the PubMed record (journal, publication type, abstract) and the ClinicalTrials.gov record (titles, conditions, interventions, reference list), and classed as: another subject; a different study on the same topic; a report or analysis of this trial; or not verified. Only the first two count as wrong citations. A listing in the registry's reference list was not taken as proof either way. Records passing (b), and titles judged compatible at screening, were not checked further.

### Reporting guideline

No reporting guideline was written for audits of software, and none fits this design. The detector validation is a diagnostic-accuracy question, so we followed these STARD 2015 items [18] where they apply: the aim and the sampling (a random sample with a stated seed), the index tests (the detectors), the reference standard (the raw record, PubMed and ClinicalTrials.gov), who read the standard (the same AI system, not blinded to the detector output), and positive predictive value with Wilson intervals. We did not follow the items that need a flow diagram or sensitivity and specificity, because only flagged records were adjudicated and no sample of unflagged records was read. ADEMP, the structure for simulation studies, was not used: the only simulated inputs were the 3,000 single-trial inputs and the seeded faults.

### Detector validation

A random sample of 60 S2 applications (seed 20261209) was run in headless Chrome; record-level findings were adjudicated against the raw record and PubMed; known defects were seeded into copies. Every unresolved identifier in S1 and S2 was queried again on 16 December. The adjudicator was the same AI system that wrote the detectors. Positive predictive value (PPV) intervals are Wilson 95% [19].

## Results

### Population

The repository root held 170 review files on 30 April, 2,035 on 1 June and 1,216 on 13 August (Figure 1). Many files are stubs, so file counts overstate applications (Table 1).

**Table 1.** Snapshots.

| | S1 (9 Jul) | S2 (13 Aug, branch) | S3 (12 Dec, main) |
|---|---|---|---|
| Review files | 1,448 | 1,216 | 1,427 |
| Redirect stubs | 539 | 447 | 430 |
| Applications | 909 | 769 | 997 |
| With the inline pooling engine | 880 | 749 | 744 |

![Line plot of root-level review files on six dates from April to August 2026, and stacked bars dividing the files of snapshots S1 and S2 into applications and redirect stubs.](figures/figure1_inventory.png)

**Figure 1.** A: review files over time. B: applications and stubs in S1 and S2.

### Detector output

Table 2 counts applications flagged (Figure 2). A flag is not a confirmed defect; detector accuracy is reported at the end of this section. Two further screens (a published ratio opposite in direction to the crude counts, and identical control counts in two records) were not adjudicated, and their flags are not reported as results.

**Table 2.** Applications flagged.

| Detector | S1 (n = 909) | S2 (n = 769) | S3 (n = 997) |
|---|---|---|---|
| Trim-and-fill, signed ranks and 2k+1 | 880 | 749 | 744 |
| Pooling function failing on some single-trial inputs | 880 | 319 | 301 |
| Page says REML, count-based variance is DerSimonian-Laird | 165 | 158 | 159 |
| Stored year differs from PubMed by more than 1 | 380 | 12 | 258 |
| Cited title is a design or protocol paper | 45 | 32 | 32 |
| PMID does not resolve | 10 | 8 | 10 |
| Fewer than 2 trial records | 94 | 20 | 141 |
| Ratio field zero or negative, refined | 3 | 3 | 3 |
| Ratio field zero or negative, raw | 225 | 134 | 137 |

![Grouped horizontal bars of the percentage of applications flagged by nine detectors in three snapshots. Trim-and-fill is flagged in most applications in all three; the year mismatch is high in S1, near zero in S2 and high again in S3.](figures/figure2_prevalence.png)

**Figure 2.** Detector output by snapshot.

### Citations and the year check

Commit 48f9e529e (12 July, on the S2 branch, not on the public main branch) set the stored year to the publication year of the cited PMID wherever the two differed by two years or more. Its message records that a wrong PMID would then carry a matching year and left identifiers to a later fix. Of 549 flagged records in S1, 349 were present in S2 with the same PMID, and 348 of them now carried exactly the PubMed year; 16 others had a changed PMID. Of the 349, 328 PubMed records named the trial's NCT number, so most had had a wrong year field on an article naming the trial; 21 PubMed records did not name it. A matching year does not show that the article is the right one: 31 of the 46 S2 records citing an article on another subject carried that article's year (for 2 of the 31 the rewrite had set it). The year check therefore cannot detect them, and its fall from 380 applications to 12 is not evidence that citations became correct. In S3, without that commit, 383 records (258 applications) failed the year check.

Table 3 shows the identity check and the checked reading. Of 69 distinct trial-article pairs checked (63 marked unrelated at title screening and 6 marked unclear), 50 concerned another subject, 9 a different study on the same topic, 5 were reports or analyses of the trial after all, and 5 could not be verified. Title screening alone had therefore counted correct citations as wrong. The registry listed 8 of the 9 different-study articles among the trial's result publications, so a registry listing did not establish the citation either.

**Table 3.** Citation identity, records with a PMID.

| | S1 | S2 | S3 |
|---|---|---|---|
| PubMed record names the trial's NCT number | 2,443 | 2,266 | 1,914 |
| Names only another NCT number | 9 | 9 | 8 |
| Names no NCT number | 128 | 173 | 129 |
| Record not keyed by NCT number | 221 | 44 | 247 |
| PMID not resolved | 4 | 8 | 4 |
| Total | 2,805 | 2,500 | 2,302 |
| Article on another subject: records (applications) | 24 (21) | 46 (41) | 24 (21) |
| Different study, same topic: records (applications) | 4 (4) | 8 (8) | 3 (3) |
| Report of the trial: records | 3 | 5 | 1 |
| Not verified: records | 6 | 4 | 4 |
| Title compatible at screening, not checked further: records | 100 | 119 | 105 |
| Design or protocol title (screen) | 49 | 41 | 35 |
| Secondary-analysis or extension title (screen) | 102 | 76 | 57 |

Records not keyed by NCT number are counted in that row whether or not the PMID resolved, so unresolved totals here are smaller than in Table 2. The five rows below the total subdivide the records that name another or no NCT number. Title-screen rows overlap the identity rows.

Of the 46 S2 records on another subject, 2 had been year-flagged in S1 with the same PMID (the year rewrite changed their year field), 19 were in S1 with the same PMID and a year that already matched, and 25 had no record under the same application and trial key in S1, although the application was present there. The rewrite therefore does not explain the larger S2 count: 44 of the 46 were not touched by it. Why S2 holds more of them than S1 or S3 was not established; the 25 absent from S1 are consistent with records added or re-keyed on the working branch, which we did not examine.

Examples of citations on another subject are "Sigmoid Volvulus." stored for the STOPDAPT-2 antiplatelet trial and "Transient osteoporosis of the hip during pregnancy." for a trial of a Janus kinase inhibitor in rheumatoid arthritis. An example of the second class is the report of a different pembrolizumab trial (KEYNOTE-158) stored for KEYNOTE-181.

A repeated PMID under two trial keys, flagged in 140 S2 records, was mostly legitimate: in 128 the PubMed record listed both NCT numbers.

### Trim-and-fill

Duval and Tweedie's L0 estimator ranks studies by their absolute distance from the centre and sums the ranks of those on one side [17]. The shipped code sorted signed distances. Every study above the centre then takes the highest ranks whatever its distance: with p of k studies above, the rank sum is always p(2k-p+1)/2. The estimate depended only on how many studies lay above the centre at each iteration, not on how far. For example, with distances -0.9, -0.8, 0.1, 0.2 and 0.3, the correct rank sum is 6 and L0 is 0; the signed sum is 12, and with the shipped denominator the estimate is 2. The third fault was the assumption that missing studies always lay on the left. metafor placed them on the right in 14 of the 19 cases.

**Table 4.** Cases (of 19) in which the number of missing studies matched metafor, by faults corrected in the inline code.

| Faults corrected | All cases | Cases with imputed studies (of 14) |
|---|---|---|
| None (as shipped) | 1 | 0 |
| Ranks | 7 | 2 |
| Denominator | 1 | 0 |
| Side | 4 | 3 |
| Ranks and denominator | 7 | 3 |
| Ranks and side | 12 | 7 |
| Denominator and side | 5 | 4 |
| All three | 19 | 14 |

With all three corrected the adjusted estimate agreed within 1e-6 in 12 of the 14 cases with imputed studies. The two exceptions had three studies with two trimmed, where the code stops because fewer than two would remain. The two inline implementations (593 and 156 applications in S2, differing by one field) behaved identically. A shared script loaded by 756 S2 applications held a third routine labelled Duval-Tweedie that set the number of missing studies to half the difference between the numbers of studies above and below the pooled estimate, and mirrored the most extreme residuals. On the same 19 cases, its number of missing studies matched metafor's in 2.

### Single trial and estimator label

Four of six pooling functions computed the DerSimonian-Laird variance with no guard on degrees of freedom. With one trial, rounding can leave Q just above zero while the divisor is zero: for 454 of 462 events versus 368 of 1,569, the variance was infinite and the pooled value missing. This happened in 505 of 3,000 random inputs for each unguarded function and none for the guarded two. Exposure needs a one-trial analysis. Only one S2 application combined a single record with an unguarded function, but 26 did in S3 (85 in S1). Outcome-level subsets with one trial were not counted.

Two functions (158 applications in S2) used DerSimonian-Laird for count data while the methods table said "REML random-effects". They matched DerSimonian-Laird in all 22 cases and differed from REML in 14.

### Agreement with metafor

Six pooling functions occurred (Table 5). S3 introduced no new one, so the binary comparisons apply to it unchanged.

**Table 5.** In-page pooling functions (applications).

| Label | Hash | Variance estimator | Single-trial guard | S1 | S2 | S3 |
|---|---|---|---|---|---|---|
| A | 1fce9e877cbb | REML | yes | 0 | 419 | 422 |
| B | 1c5d08134830 | REML | no | 514 | 1 | 0 |
| C | c72542843e4d | REML | no | 201 | 160 | 142 |
| D | 7616cbdb2eb4 | REML | yes | 0 | 11 | 21 |
| E | 551b2c2d7fc1 | DerSimonian-Laird | no | 164 | 157 | 158 |
| F | 6fb28e389171 | DerSimonian-Laird | no | 1 | 1 | 1 |

**Table 6.** Agreement with metafor, each function against its own variance estimator.

| Statistic | A to D (REML) | E and F (DerSimonian-Laird) |
|---|---|---|
| Pooled estimate, standard error, variance | all cases | all cases |
| Q, I-squared, normal interval, Egger intercept | all cases | all cases |
| Knapp-Hartung interval with floor | all cases | 20 of 22 cases |
| Prediction interval, k-1 degrees of freedom | all cases | 18 of 20 cases |

![Left, heat map of the share of test cases agreeing with metafor for nine statistics across six pooling functions, near 1 everywhere. Right, scatter of the number of missing studies from the application code against metafor: the shipped code and the code with ranks and denominator corrected lie mostly off the diagonal, and the code with all three faults corrected lies on it.](figures/figure3_engine.png)

**Figure 3.** A: agreement by statistic and pooling function. B: trim-and-fill.

The four exceptions for E and F are one data set (hine1989, as odds and as risk ratios), with a relative difference of about 0.0008. Egger p values disagreed only for the constructed case with identical odds ratios, where the regression has no residual variation. The floor is a deliberate departure from metafor's default, not counted as a defect. Two shared scripts read t-quantiles from a table returning 1.96 above 30 degrees of freedom, which narrowed intervals in two large test cases; no application held more than 30 records in any snapshot. Variants of the continuous-outcome engine present only in S3 (six) agreed with metafor REML on the pooled estimate, Q, variance, floored Knapp-Hartung interval and lower prediction limit in up to four multi-trial cases; one, in 72 applications, returned no value for a single trial.

### Reach

**Table 7.** Defects by distinct implementation (S2 and S3; 752 and 757 applications with parsed data).

| Defect | Implementations affected | Applications with the code, S2 | S3 | When it can change output |
|---|---|---|---|---|
| Inline trim-and-fill | 2 of 2 | 749 | 744 | 3 or more trials: 432 (S2) and 369 (S3) applications with parsed data |
| Shared-file trim-and-fill | 1 | 756 | 751 | 3 or more trials |
| Single-trial division | 4 of 6 pooling functions (3 of 5 in S3) | 319 | 301 | one trial pooled |
| REML label, DerSimonian-Laird computed | 2 pooling functions | 158 | 159 | 2 or more trials |

In S3, 253 of the 997 applications had neither the inline binary engine nor an inline continuous engine, and 16 of these loaded a shared script. We did not determine how these applications produce their displayed results, and the engine comparisons do not cover them.

The median application had 3 records in S2 and 2 in S3. Application counts measure how widely a template was copied, not how often a displayed result was wrong.

### Trial selection

We did not assess whether applications contain the right trials. The repository records a severe failure here: a comment in the generator script and its commit (b177bad3e, 1 July 2026) state that its earlier search took the first matches in file order, up to 8, and missed many pivotal trials; the script was changed to rank candidates and allow 20. We did not re-measure this. The main generated class is the files whose names end in _AUTO_FULL_REVIEW.html (513, 419 and 422 applications with parsed data in S1, S2 and S3). None of them held more than 8 records in S1 or S2 and one did in S3; their median was 2 in all three, against 4 for the hand-curated files. The commit states that it changed no live page, and we did not establish that applications were rebuilt with the corrected search.

### Later repair

After the measurements above, commit 6078a56 (12 December 2026, 18:44 UTC), whose parent is S3, replaced the inline and shared-script trim-and-fill routines. No review page at that commit contains the old denominator or the signed sort. On the same 19 cases, with the side chosen by each program, the number of missing studies matched metafor in 19 of 19 for both routines; the adjusted estimate of the inline routine agreed within 1e-6, and the shared routine chose metafor's side in 18 of 19. The commit message reports agreement on 3,000 random data sets, which we did not re-run. The shared script's on-screen text still names the R0 estimator. The commit concerns trim-and-fill; the other findings were not re-measured after it. We did not establish that the served pages had been rebuilt from it.

### Other detector classes and accuracy

In the raw ratio-field rule, most flagged values were mean or risk differences held in a ratio-named field: 361 of 380 flagged records in S1 carried a mean-difference label and 3 a ratio label. The identifiers flagged as unresolved (9 distinct in S1, 8 in S2) all still failed to resolve when queried again.

**Table 8.** Detector accuracy in 60 sampled S2 applications (AI adjudication).

| Detector | Flagged | True | PPV (95% CI) | Note |
|---|---|---|---|---|
| Ratio field, raw | 24 records | 1 | 4% (1 to 20%) | mostly differences |
| Ratio field, refined † | 1 record | 1 | 1 of 1 | |
| Fewer than 2 records † | 1 record | 1 | 1 of 1 | |
| Year mismatch † | 1 record | 1 | 1 of 1 | |
| Repeated PMID | 12 records | 0 | 0% (0 to 24%) | article reports both trials |
| Design-paper title | 8 records | 8 | 100% (68 to 100%) | title only |
| Trim-and-fill | 60 applications | 60 | | agreed with live code |
| Single trial, regular expression | 14 applications | 14 | | missed 11 of 25 affected |
| Single trial, function census | 25 applications | 25 | | agreed with live test in all 60 |

The seeded test recovered 19 of 20 ratio-field faults and every other seeded fault; this tests known forms only. The year rule's single "true" finding confirms only that the field was wrong. † One flagged record: no estimate of accuracy is possible, and these rows are shown for completeness, not as evidence that the detector works.

## Discussion

The main transferable observation is that a check can lose its meaning when a change alters the field it reads. Setting years from the cited identifier made the year detector uninformative about whether the article was the right one; 2 of the 46 wrong-subject S2 records were among those it changed. The commit did not set out to repair citations (its message left identifiers to a later fix), so this is not a failed repair; the fall in year mismatches simply stopped being evidence about citations. A check should use information the change did not write, such as registry numbers, titles or abstracts.

The excess of wrong-subject records in S2 (46, against 24 in S1 and 24 in S3) is an unexplained feature of an unreleased working branch. It is three snapshots of one repository, not a trend, and we offer no explanation for it.

The same applied to the audit. Our first trim-and-fill comparison told the reference to assume the same side as the code under test, so that correcting two faults appeared sufficient and the largest fault was hidden. Our first citation judgement used titles only and counted some correct reports as wrong. Both were found only when the checks were tested against an independent answer. An automated check, whether of software or of an audit, needs such a test.

Two further points may apply to similar work, though one repository cannot establish them. The informative unit is the implementation: hundreds of applications shared two inline trim-and-fill functions. And findings about a repository should name the commit and whether it is the one served, because a fix on one branch here did not reach the public branch.

## Limitations

Each limitation carries a class: F, fixed in this version; H, needs a person, with the step named; X, fundamental to the design and not fixable by editing.

1. Trial selection completeness was not assessed, and the repository records a severe failure of it. Class X: needs a separate audit.
2. Counts, effects and outcomes were not checked against source publications. Class X: outside the design.
3. The audit, detectors, citation checks and adjudication were all done by an AI system from the same vendor family as the generator; metafor, PubMed and ClinicalTrials.gov are the independent references. No human has verified anything, including any individual citation listed as wrong. Class H: a person should adjudicate a random subset (30 to 50 suggested) of the 69 citation pairs and of the 60-application sample and report agreement.
4. The wrong-citation counts cover only records failing the identity check and doubted at title screening. Class X.
5. The author audited the author's own product, and may also hold an editorial role at the journal of submission. Class H: an independent handling editor and outside peer review must be arranged, and the author's position on the byline decided [OWNER TO CONFIRM].
6. Comparisons used few constructed and textbook cases; network, diagnostic, dose-response and survival modules were not examined. Class X.
7. The sample for detector accuracy was 60 applications, and several detectors have almost no positives in it. Class X; a larger sample would need new work.
8. Several detectors and all S3, citation-identity and trim-and-fill decomposition analyses were defined after seeing results. Class X: this is labelled post hoc in the Methods and cannot be undone.
9. The single-trial counts are of one-record applications, not of every outcome subset. Class X.
10. The date of the analysis plan has no external evidence, and the plan file's last-modified time (12 December 2026 18:51) differs from the stated 9 December 16:58 (see Design). Class H: a dated deposit, if one exists, would settle it.
11. The public repository and site may state things this paper contradicts, such as citations listed here as wrong. Class H: for the repository owner to correct or annotate; not edited here.

## Conclusions

In this developer's applications, trim-and-fill, single-trial handling, estimator labelling and a set of citations were wrong while core pooling arithmetic agreed with metafor, and a year check became uninformative once years were copied from the cited identifier. The trim-and-fill code was replaced after the audit. The other findings need repair and human review, and trial selection needs its own audit.

## Abbreviations

NCT, ClinicalTrials.gov registry number; PMID, PubMed identifier; PPV, positive predictive value; REML, restricted maximum likelihood.

## Declarations

**Author contributions (CRediT):** [OWNER TO CONFIRM: roles actually performed. The AI system is not an author.]

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** The author developed the audited applications, directed their AI-assisted generation and owns the repository [OWNER TO CONFIRM]. [OWNER TO CONFIRM: whether the author holds an editorial role at the journal of submission; if so, an independent editor, outside peer review and no role in decisions.]

**Ethics approval and consent:** No human participants; software and public bibliographic records only. [OWNER TO CONFIRM]

**Consent for publication:** Not applicable.

**Data availability:** The repository is public at github.com/mahmood726-cyber/rapidmeta-finerenone and holds the audited commits and the repair. Result files, the sample list, adjudications, the citation verdicts for each trial-article pair and the registry facts used are supplied with the audit files. Parsed records and cached PubMed and registry texts are not deposited; they are rebuilt from the three commits and from PubMed and ClinicalTrials.gov by the scripts, and may differ if those records change (registry records were retrieved on 16 December 2026). An earlier 20-case trim-and-fill file (metafor forced to the side of the code under test) is kept in the audit files and marked superseded; every trim-and-fill result here comes from the 19-case file. [OWNER TO CONFIRM: deposit, DOI and licence; whether the public site has since been rebuilt from the repair.]

**Code availability:** The scripts and the analysis plan are supplied with the audit files. [OWNER TO CONFIRM: deposit and DOI.]

**Use of AI:** The audited applications were generated with AI assistance (Claude, Anthropic). An AI system (Claude, through Claude Code) planned and ran this audit, wrote the detectors, ran the comparisons, read the titles, checked the citations, adjudicated the sample and drafted and revised the text. Drafts were reviewed by AI panels (not peer review). No human adjudication or peer review has taken place. AI is not an author. [OWNER TO CONFIRM wording and responsibility for the content.]

**Acknowledgements:** [OWNER TO CONFIRM]

## References

1. Higgins JPT, Thomas J, Chandler J, et al., editors. Cochrane Handbook for Systematic Reviews of Interventions. 2nd ed. Wiley; 2019. doi:10.1002/9781119536604.
2. Arredondo Montero J. Reporting and interpreting meta-analysis software choices: practical guidance for researchers, reviewers, and editors. Eur J Clin Pharmacol. 2026;82(8):205. doi:10.1007/s00228-026-04136-1.
3. Salzmann M, Ramadanov N, Prill R, Hable R, Becker R. Large language models are comparable with commonly used statistical software: a validation of GPT 5.1 for frequentist meta-analysis in orthopaedics. Knee Surg Sports Traumatol Arthrosc. 2026;34(8):3002-3010. doi:10.1002/ksa.70379.
4. Dobler D, Binder H, Boulesteix A-L, Igelmann J, Köhler D, Mansmann U, et al. ChatGPT as a tool for biostatisticians: a tutorial on applications, opportunities, and limitations. Stat Med. 2025;44(23-24):e70263. doi:10.1002/sim.70263.
5. Tambon F, Moradi-Dakhel A, Nikanjam A, Khomh F, Desmarais MC, Antoniol G. Bugs in large language models generated code: an empirical study. Empir Softw Eng. 2025;30(3):65. doi:10.1007/s10664-025-10614-4. (Preprint: arXiv:2403.08937.)
6. Shin E, Yu Y, Bies RR, Ramanathan M. Evaluation of ChatGPT and Gemini large language models for pharmacometrics with NONMEM. J Pharmacokinet Pharmacodyn. 2024;51(3):187-197. doi:10.1007/s10928-024-09921-y.
7. Walters WH, Wilder EI. Fabrication and errors in the bibliographic citations generated by ChatGPT. Sci Rep. 2023;13:14045. doi:10.1038/s41598-023-41032-5.
8. Azaad S. AI-accelerated meta-analysis in psychology: large language models code study properties with high accuracy. Behav Res Methods. 2026;58(6):143. doi:10.3758/s13428-026-03020-1.
9. Winberg D, Tsai E, Tang T, Xuan D, Marchi N, Shi L. Can AI write your code? A case study of ChatGPT's statistical coding capabilities for quantitative research. Health Econ Rev. 2026;16:17. doi:10.1186/s13561-025-00714-8.
10. Song X, Xie K, Lee L, et al. Performance evaluation of large language models in statistical programming. arXiv:2502.13117. 2025. Preprint, not peer reviewed; abstract read only.
11. Lin H-T, Yeh J-T. meta-pipe: an LLM-agent pipeline for end-to-end automated systematic review and meta-analysis. arXiv:2606.28363. 2026. Preprint, not peer reviewed; abstract read only. Re-checked 23 December 2026: the arXiv record resolves and lists version 1 as submitted 5 April 2026, a date that does not fit a 2606 identifier; we report it as listed and could not explain it.
12. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3). doi:10.18637/jss.v036.i03.
13. Viechtbauer W. Bias and efficiency of meta-analytic variance estimators in the random-effects model. J Educ Behav Stat. 2005;30(3):261-293. doi:10.3102/10769986030003261.
14. DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7(3):177-188. doi:10.1016/0197-2456(86)90046-2.
15. Knapp G, Hartung J. Improved tests for a random effects meta-regression with a single covariate. Stat Med. 2003;22(17):2693-2710. doi:10.1002/sim.1482.
16. Egger M, Davey Smith G, Schneider M, Minder C. Bias in meta-analysis detected by a simple, graphical test. BMJ. 1997;315(7109):629-634. doi:10.1136/bmj.315.7109.629.
17. Duval S, Tweedie R. Trim and fill: a simple funnel-plot-based method of testing and adjusting for publication bias in meta-analysis. Biometrics. 2000;56(2):455-463. doi:10.1111/j.0006-341X.2000.00455.x.
18. Bossuyt PM, Reitsma JB, Bruns DE, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ. 2015;351:h5527. doi:10.1136/bmj.h5527.
19. Wilson EB. Probable inference, the law of succession, and statistical inference. J Am Stat Assoc. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953.
