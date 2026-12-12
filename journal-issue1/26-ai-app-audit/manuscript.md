# Silent defects in AI-generated browser meta-analysis apps: an audit of one developer's repository against metafor and PubMed

**Article type:** Research (software audit with detector validation).

**Author:** [OWNER TO CONFIRM: full author list and order; if the author is a journal editor, consider not being sole or senior author]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM]

**Keywords:** meta-analysis; software validation; large language models; reproducibility; publication bias; quality control

## Abstract

**Background:** Large language models now write working statistical software, but its correctness is rarely checked at scale. This audit examines the author's own repository of single-file browser meta-analysis apps (`rapidmeta-finerenone`). The author is the developer and owner; the apps were generated with AI assistance under the author's direction; the defects reported here were found by systematic checks, not by users.

**Methods:** The plan was written before any detector ran (code/PLAN.txt, 9 December 2026, 16:58). Two git snapshots were read read-only: S1 (9 July 2026, 1,448 files) and S2 (the on-disk branch, 13 August 2026, 1,216 files). Real apps (over 5 KB) were counted apart from redirect stubs. Text and data detectors were run for defect classes. One representative of each distinct pooling engine was run in headless Chrome and compared with metafor 5.0-1. All 2,155 PubMed identifiers (PMIDs) were resolved. Detectors were validated on a random sample of 60 apps (browser re-run, adjudication of every record-level finding, seeded-defect test).

**Results:** S2 holds 447 stubs and 769 real apps (S1: 539 and 909), but the apps are instances of few templates: 6 distinct pooling functions and 2 inline trim-and-fill functions, so counts of apps are not counts of independent errors. The inline trim-and-fill code, present in 749 of 769 S2 apps, uses signed instead of absolute ranks and a wrong denominator (2k+1 for 2k-1); the ranking, not the denominator, causes most of the error. As shipped it disagreed with metafor's L0 estimator in 13 of 20 test cases, and agreed in 20 of 20 once patched. Four of six engine variants divide by zero for a single trial (505 of 3,000 random single-trial inputs gave an infinite between-study variance); a partial repair cut the share of apps with such an engine from 880 to 319. In 158 apps the page says "REML random-effects" while the count-based path uses DerSimonian-Laird. Where the estimator matches, pooled estimates, standard errors, Q, I-squared, normal intervals and Egger intercepts agreed with metafor to 1e-6 or better. A second reviewer re-ran 14 reference data sets against metafor and found the same pattern (shipped trim-and-fill wrong in 12 of 14; corrected form equal to metafor L0 in 14 of 14). A separate, third trim-and-fill routine in a shared funnel-diagnostics file (loaded by 756 apps) is not Duval-Tweedie either. Reach is limited: the median app has 3 trials and only 432 of 752 parsed apps have 3 or more. Citation checks flagged 380 apps (S1) and 12 apps (S2) whose PubMed year differs from the recorded year by more than one, and 32 S2 apps citing a design or protocol paper. In the sample the raw ratio-field rule had a positive predictive value of 1 of 24 records (4%), because most flagged values are mean or risk differences stored in a ratio-named field; the same-PMID rule had 0 of 12; and a regular-expression detector for the single-trial defect missed 11 of 25 affected apps.

**Conclusions:** Core pooling arithmetic is sound; side calculations fail silently and the data layer has citation faults. The defects trace to a handful of shared code templates, so the portfolio-level prevalence figures describe replication of a few root causes, not many independent errors. Cheap rules over-flag and under-flag. All checks were designed and adjudicated by an AI agent of the same vendor family as the generator; only metafor and PubMed are independent. Human review of the adjudications is still needed.

## Introduction

Meta-analysis software encodes many small choices: the between-study variance estimator, the interval method, the prediction interval and the publication-bias tools [1,2]. Language models can now write such software, and early evaluations are mixed. One validation had a chatbot reproduce random-effects calculations from published orthopaedic meta-analyses and found deviations in some outcomes [3]. A tutorial for biostatisticians warns that outputs need verification [4]. A study of code from language models built a taxonomy of bugs in general programming tasks [5]; a pharmacometrics evaluation found structural and syntax errors in model code [6]; language models fabricate bibliographic citations [7] and can help code study properties for meta-analysis [8]. Other evaluations test language models on statistical programming tasks in SAS, R, Python and Stata against reference code [16,17]. We found no published audit of a large family of AI-generated meta-analysis applications against an independent statistical reference.

The repository audited here holds single-file browser apps. Each page has an embedded data object (`realData`, one record per trial), an inline pooling engine and shared helper scripts. The apps were generated with AI assistance (Claude, Anthropic; the pages carry an AI-assistance notice) under the direction of the author, who is the developer and owner. We therefore audit the author's own product. Earlier AI sessions working for the author recorded defect classes in memory notes; some of those figures could not be reproduced here, and we say which. We aimed to establish, by our own recomputation, which defect classes exist, how many apps carry them before and after the author's repair work, how accurate the detectors are, and how far the engines agree with metafor.

**Prior work.** On 9 December 2026 we ran CrossRef, arXiv and PubMed queries (results/lit_search_log.md). We found work on bugs in code from language models [5], on language-model reproduction of meta-analytic calculations [3], on LLM statistical coding tasks scored against reference code [16,17], on coding of study properties [8], on software choices [2], and an LLM-agent pipeline for automated reviews that we read only as a preprint abstract [9]. We found no audit of the kind reported here. The search was not systematic (an SSRN item comparing LLM regression output with Stata surfaced in the search log but was not read in full and is not cited), and we claim no novelty beyond it.

## Methods

### Design and reporting

Descriptive audit with detector validation. The plan (code/PLAN.txt) was written on 9 December 2026 at 16:58, before any detector ran, after file counts and one app had been inspected (disclosed in the plan). Three amendments were logged with reasons: A1 (a refined ratio-field detector, stubs excluded), A2 (a PubMed check of same-PMID findings, a post hoc design-paper detector, a larger seeded test, and a sample drawn from real apps) and A3 (the REML-label detector redefined through the engine census). No protocol was registered. No published reporting guideline covers software audits; CHECKLIST.md gives the closest items and their real status.

### Population and snapshots

All access was read-only through git objects. S1 is commit a9fac2113 (9 July 2026). S2 is commit 456ed6a48, the checked-out branch on disk (13 August 2026). The unit is a root-level `*_REVIEW.html` file. A file under 5 KB with a redirect marker is a stub, not an app. Apps were classed by file name as `AUTO_FULL`, `AUTO` or curated.

### Detectors

All detectors were written in this project by the AI agent (Table 2). They read the embedded data object with Node's `vm` module, or the page text.

- D1 ratio field zero or negative, or interval unordered; D1r skips records labelled as mean, risk or standardised difference or proportion.
- D2 fewer than two trial records.
- D3 trim-and-fill denominator (2k+1) with signed ranking.
- D4 REML label without REML code (regular expression); D4b page text says "REML random-effects" while the count-based function has no REML scoring term.
- D5 single-trial division, regular expression; D5b engine variant (by hash of function text) that failed the single-trial stress test.
- D6 design features, not counted as defects: Hartung-Knapp variance floor, prediction interval on t(k-1), use of 1.96 for t, standard-error floor.
- D7 citations: PMID unresolved (a); PubMed year differs from the record by more than one (b); same PMID under two trial keys (c), checked against the PubMed DataBank list; PMID resolves to a design or protocol paper by title (d, post hoc).
- D8 same control counts in two records. D9 published ratio and count-based odds ratio point in opposite directions.

### Engine comparison with metafor

Distinct engines were identified by the SHA-256 of the whitespace-free text of `computeCore` (binary and ratio data) and of `ContinuousMDEngine.pool`, plus two vendor files. One app per variant was loaded in headless Chrome and the real function called; vendor files ran in a Node sandbox. Test cases were metafor example data sets and constructed cases (one trial, two trials, identical effects, a zero cell) and one simulated 35-trial set (seed 20261209), each as odds ratio and risk ratio (22 binary cases), and four continuous cases. metafor 5.0-1 [11] under R 4.6.0 supplied REML (tolerance 1e-12), DerSimonian-Laird [12], Paule-Mandel [13], Knapp-Hartung intervals with and without the floor max(1, q*), prediction intervals on k-1 degrees of freedom (the apps' convention), Egger's regression [15] and `trimfill` [14] (L0, left side). Agreement was an absolute difference of at most 1e-6, or 1e-4 for statistics that use a t-quantile, since the apps use their own t routine. For trim-and-fill we also patched the two defects in memory, to separate them from convention differences. A stress test passed 3,000 pseudo-random single-trial inputs through every variant.

### Citation checks

Every PMID in the embedded data was resolved through NCBI E-utilities. References in this paper were resolved through CrossRef and arXiv (code/16_resolve_refs.py).

### Validation of the detectors

A simple random sample of 60 real S2 apps was drawn once (Python `random.Random(20261209)`, results/sample60.txt). For each, live objects in headless Chrome (record counts, ratio fields, trim-and-fill source, single-trial stress test) were compared with the static detectors. Every record-level finding in the sample (30 apps carried one) was adjudicated true or false against the raw record, the outcome label and, for citations, the PubMed record. The adjudications were made by the AI agent, not a human, and not independently of the agent that wrote the detectors. Defects were also seeded in memory to test implementation recall on known forms only. Positive predictive value (PPV) intervals are Wilson 95% [10].

### Software

Python 3.13, Node, headless Chrome (Playwright), R 4.6.0 with metafor 5.0-1. Scripts are in `code/`; CHECKS.md maps every number to a file or command.

## Results

### How many apps there are

The repository root held 170 `*_REVIEW.html` files on 30 April, 1,034 on 14 May, 2,035 on 1 June, 1,521 on 30 June, 1,448 on 9 July and 1,216 on 13 August 2026 (Figure 1A). Between S1 and S2, 233 files were moved to a `delisted/` folder (141 of them real apps), none was deleted, and one is new. In S2, 447 of 1,216 files (36.8%) are redirect stubs; 769 are real apps (419 `AUTO_FULL`, 8 `AUTO`, 342 curated). "About 1,200 apps" therefore counts files and corresponds to 769 distinct apps (S1: 909 of 1,448). All 768 apps present in both snapshots changed between them.

**Table 1.** Snapshots and population.

| | S1 (9 Jul 2026, a9fac2113) | S2 (13 Aug 2026, 456ed6a48) |
|---|---|---|
| Root `*_REVIEW.html` files | 1,448 | 1,216 |
| Redirect stubs (under 5 KB) | 539 | 447 |
| Real apps | 909 | 769 |
| Real apps by class: AUTO_FULL / AUTO / curated | 513 / 10 / 386 | 419 / 8 / 342 |
| Real apps with the inline engine (`computeCore`) | 880 | 749 |

![Line plot of the number of root-level review files on six dates from 30 April to 13 August 2026 (170, 1,034, 2,035, 1,521, 1,448, 1,216), and stacked bars splitting 1,448 files in snapshot S1 into 909 real apps and 539 redirect stubs and 1,216 files in snapshot S2 into 769 real apps and 447 stubs.](figures/figure1_inventory.png)

**Figure 1.** Population. A: root-level `*_REVIEW.html` files over time. B: real apps and redirect stubs in the two snapshots.

### Defect classes and counts

Table 2 gives each class, its route of detection and its counts (Figure 2). Counts are apps flagged by detector output; they are confirmed defects only where the text and Table 4 say so.

**Table 2.** Detector output by snapshot (apps flagged; denominators 909 and 769 real apps).

| Class (detector) | Route | S1 | S2 |
|---|---|---|---|
| Trim-and-fill denominator and signed ranking (D3) | rule; confirmed against metafor | 880 | 749 |
| Single-trial division, regular expression (D5) | rule | 715 | 161 |
| Single-trial division, engine census (D5b) | census; confirmed by stress test | 880 | 319 |
| Text says REML, count-path tau-squared is DL (D4b) | census; confirmed against metafor | 165 | 158 |
| REML label without REML code, regular expression (D4) | rule | 0 | 0 |
| PubMed year differs by more than 1 year (D7b) | PubMed | 380 | 12 |
| PMID is a design or protocol paper (D7d) | PubMed, title | 45 | 32 |
| PMID does not resolve (D7a) | PubMed | 10 | 8 |
| Same PMID under two trial keys (D7c) | rule; PubMed DataBank | 110 | 117 |
| Fewer than 2 trial records (D2) | rule | 94 | 20 |
| Published ratio contradicts 2x2 counts (D9) | rule | 123 | 23 |
| Same control counts in two records (D8) | rule | 11 | 9 |
| Ratio field zero or negative, raw (D1) | rule | 225 | 134 |
| Ratio field zero or negative, refined (D1r) | rule | 3 | 3 |

![Horizontal grouped bars showing the percentage of real apps flagged by each of eleven detectors in snapshot S1 and snapshot S2, with counts beside the bars. Trim-and-fill reaches about 97 percent in both snapshots, the single-trial engine class falls from 97 to 41 percent, and the PubMed year mismatch falls from 42 to 1.6 percent.](figures/figure2_prevalence.png)

**Figure 2.** Apps flagged by each detector in S1 and S2, as a percentage of real apps. Counts are beside the bars. These are detector outputs; Table 5 gives accuracy.

**Trim-and-fill.** Every app that contains the trim-and-fill code has the denominator (2k+1) and signed ranking (880 of 880 in S1; 749 of 749 in S2). Project notes recorded a repair of this defect elsewhere; it is still present here. Against metafor's L0 estimator on 20 cases, the shipped function gave a different number of missing studies in 13 (for example 9 to 12 where metafor gives 0 or 1); the patched function agreed in all 20 (Figure 3B). The two defects are not equally important. In an independent re-check on 14 data sets (metafor example data and simulated sets, DerSimonian-Laird centre, left side), the shipped function differed from metafor L0 in 12; correcting only the denominator (2k-1) restored 1 of 14; using absolute ranks with the original 2k+1 restored 10 of 14; correcting both restored 14 of 14. The signed ranking is the main cause, and the shipped function reported about 30 to 50% of k as missing studies in 13 of the 14 sets whatever the funnel looked like (for example 5 where metafor gives 0 in the 13-trial BCG vaccine data). Exact reproduction of metafor's R0 estimator was not attempted by the apps and the apps always trim the high side. The 749 apps contain only two distinct inline implementations (593 and 156 apps; they differ only by an extra standard-error field), so this is one error replicated by template, not 749 errors. In addition, the shared file `vendor/funnel-diagnostics.js`, loaded by 756 of 769 apps, contains a different routine labelled as a Duval-Tweedie estimator that sets the number of missing studies to half the difference between the counts of studies below and above the pooled estimate; it also disagreed with metafor L0 in most of the 14 data sets and was not part of the Table 2 count.

**Single-trial division.** Four of six engine variants compute the DerSimonian-Laird tau-squared without a guard on the degrees of freedom. With one trial, rounding can leave Q slightly above zero while the divisor is zero, giving an infinite tau-squared and a missing pooled value: 505 of 3,000 random single-trial inputs (16.8%) failed in each of these four variants; none failed in the two guarded variants. The guard was added to the largest family only, which explains the fall from 880 to 319 apps. The practical reach is small: in S2 two apps have one record and 20 have none, although outcome-level subsets with a single trial were not counted and could reach the defect. A re-run by the second reviewer gave non-finite output in 474 (odds ratio) and 462 (risk ratio) of 3,000 other random single-trial inputs for every unguarded variant, and none for the guarded ones.

**Estimator labels.** The REML score in the engines includes the determinant term and matches metafor. The ML-for-REML defect recorded for other portfolio engines did not occur here, and D4 correctly found none. A different mismatch exists: in two variants (158 apps in S2) the count-based function uses DerSimonian-Laird for every k, while the methods table says "REML random-effects". Against metafor these two variants matched DerSimonian-Laird in all 22 cases and differed from REML in 14. The published-ratio function of the same pages uses REML, so the estimator a user sees depends on the estimand.

**Ratio fields.** The raw rule flags 225 apps (S1) and 134 (S2), but 361 of 380 flagged records in S1 and 244 of 257 in S2 carry a mean-difference label, 16 and 10 a risk-difference label, and only 3 in each snapshot a ratio-type label (results/breakdowns.json). The field named for the hazard ratio is a generic effect slot, so a mean difference stored there is not an impossible hazard ratio. The refined rule leaves 3 apps in each snapshot. The earlier figure of 89 ratio-corrupt apps was not reproduced. We did not test corruption that leaves a plausible ratio (wrong trial or counts), which needs source papers.

**Citations.** Of 2,805 records with a PMID in S1, 549 (380 apps) had a PubMed year more than one year from the recorded year; in S2 the figure is 15 records (12 apps) of 2,500. Ten apps (S1) and eight (S2) had unresolved PMIDs. Records citing a design or protocol paper fell from 51 (45 apps) to 38 (32 apps); all 32 distinct S2 titles were read and are design, rationale or protocol papers. The same-PMID rule fired in 140 S2 records, but in 128 the PubMed record itself lists both trial registry numbers, and in about 10 of the other 12 the title names two trials; one cites a design paper. These are mostly articles reporting two trials, so the earlier repository count of same-PMID misattribution is not supported.

**Other classes.** Fewer than two records: 94 apps (S1) and 20 (S2); the earlier figure of 686 was not reproduced. Shared control: 11 and 9 apps by the raw rule, but nearly all flagged records have a missing control event count, so this rule has little power. Direction contradiction: 123 and 23 apps. In S1 the flagged outcomes were 58 mean-difference, 48 odds-ratio, 35 hazard-ratio, 11 risk-difference and 2 risk-ratio; in S2, 15, 0, 7, 1 and 1. Most remaining flags concern outcomes for which a crude count odds ratio is not comparable to the published effect.

### Engine agreement with metafor

**Table 3.** Distinct in-page engines (apps S1 / S2).

| Label | Hash | Tau-squared | Single-trial guard | Apps S1 / S2 |
|---|---|---|---|---|
| A | 1fce9e877cbb | REML | yes | 0 / 419 |
| B | 1c5d08134830 | REML | no | 514 / 1 |
| C | c72542843e4d | REML | no | 201 / 160 |
| D | 7616cbdb2eb4 | REML | yes | 0 / 11 |
| E | 551b2c2d7fc1 | DL (count path) | no | 164 / 157 |
| F | 6fb28e389171 | DL (count path) | no | 1 / 1 |
| none | | | | 29 / 20 |

Seven continuous-engine variants and two vendor modules were also tested (results/engine_cont_comparison.csv, engine_vendor_comparison.csv).

**Table 4.** Agreement with metafor for the in-page engines (cases agreeing; tolerance 1e-6, or 1e-4 for t-quantile statistics).

| Statistic | A to D (REML) | E, F (DL) |
|---|---|---|
| Pooled estimate, standard error, own estimator | all cases | all cases (vs DL) |
| Tau-squared | all cases (max difference 3e-11) | matches DL; 14 of 22 differ from REML |
| Q, I-squared, normal interval, Egger intercept | all cases | all cases |
| Hartung-Knapp interval with floor | all cases | 30% of cases (see Figure 3A) |
| Prediction interval, t(k-1) | all cases | 20% of cases |
| Trim-and-fill k0 vs L0, as shipped | 35% of cases | 35% of cases |
| Trim-and-fill k0 vs L0, patched | 20 of 20 | 20 of 20 |

![Left: heatmap of the share of test cases in which each of six in-page engine variants agrees with metafor for eleven statistics; nearly all cells are 1.00 except Hartung-Knapp and prediction intervals for the two DerSimonian-Laird variants (0.30 and 0.20) and trim-and-fill k0 as shipped (0.35) for all variants. Right: scatter of the number of missing studies estimated by the app against metafor for 20 cases, as shipped (red, up to 12) and patched (blue, on the line of identity).](figures/figure3_engine.png)

**Figure 3.** Engine agreement. A: share of cases agreeing with metafor by statistic and variant. B: trim-and-fill missing-study counts, as shipped and patched.

Where the estimator matches, pooled estimates, standard errors, Q, I-squared, normal intervals and Egger intercepts agree to better than 1e-6, and REML tau-squared to about 3e-11. The Hartung-Knapp intervals in all variants use the floor max(1, q*), a deliberate departure from metafor's unfloored interval, so they differ from unfloored metafor when q* is below 1; we do not call this a defect. The vendor modules read t-quantiles from a table that returns 1.96 beyond 30 degrees of freedom; in the two cases with 34 and 36 degrees of freedom the intervals were too narrow by up to 3.6e-3 (Hartung-Knapp) and 1.1e-2 (prediction interval) on the log scale. The in-page engines do not have this fault. The table is copied into four vendor files, so it is one error, and it can matter only when more than 31 trials are pooled; the largest app in S2 has 18 records, so no shipped app reaches it with its own data. In one in-page variant (E, 157 apps) the small-df t-quantile is also slightly low (3.159 against 3.182 at 3 df). The vendor Paule-Mandel tau-squared differed from metafor by up to 3e-5, a solver tolerance.

### Apps, distinct implementations and reach

**Table 6.** Defect classes counted by distinct implementation and by the number of trials in the app (S2, 769 real apps; 752 with parseable data).

| Defect | Distinct implementations affected | Apps with the code | Reach note |
|---|---|---|---|
| Inline trim-and-fill (signed ranks, 2k+1) | 2 of 2 | 749 | Runs only for k of 3 or more: 432 of 752 apps; 52 have 10 or more |
| Vendor trim-and-fill (half the left-right count difference) | 1 | 756 | Same k limits |
| Single-trial division | 4 of 6 pooling functions | 319 | Needs one trial in the pooled set |
| REML label, DL computed | 2 of 6 pooling functions | 158 | Applies to every k of 2 or more |
| t-table returns 1.96 above 30 df | 1 table copied into 4 vendor files | 50 (pairwise-pool.js) and 755 (continuous-outcome.js) load a file | Needs more than 31 trials; largest app has 18 |

Records per app (S2): median 3; 300 apps have exactly 2 records, 182 have 3, 18 have none. These counts come from the parsed data in `work/S2_parsed.jsonl`. The prevalence in Table 2 therefore measures how widely a few templates were copied, and the number of apps in which a defect can change a displayed result is smaller.

### Validation of the detectors

**Table 5.** Detector accuracy in the random sample of 60 real S2 apps (adjudicated by the AI agent).

| Detector | Flagged (records; apps) | True positives | PPV (95% CI) | Note |
|---|---|---|---|---|
| D1 ratio field, raw | 24; 14 | 1 | 4% (1 to 20%) | 23 were mean or risk differences in the ratio slot |
| D1r refined | 1; 1 | 1 | 1 of 1 | too few to estimate |
| D2 fewer than 2 records | 1; 1 | 1 | 1 of 1 | |
| D7b year mismatch | 1; 1 | 1 | 1 of 1 | design paper cited for results |
| D7c same PMID | 12; 10 | 0 | 0% (0 to 24%) | each article reports both trials |
| D7d design paper (post hoc) | 8; 7 | 8 | 100% (68 to 100%) | title check only |
| D3 trim-and-fill | 60 apps | 60 | static and live agree 60 of 60 | no alarm on 60 corrected copies |
| D5 regular expression | 14 apps | 14 | no false positives | missed 11 of 25 apps that failed live |
| D5b engine census | 25 apps | 25 | agrees with live test in all 60 | |
| D8, D9 | none flagged | | not estimated | |

Static record counts equalled live counts in all 60 apps, and no sampled app threw a page error. The seeded test recovered 19 of 20 seeded ratio-field faults and every seeded D2, D8, D9, D3 and D5 fault, with no alarm on corrected copies; this tests implementation on known forms and says nothing about unknown defects. The detectors cannot see a wrong trial with consistent counts and a valid PMID, a wrongly extracted outcome, counts that do not match the paper, or code paths not exercised. D5 shows that a rule written without running the code under-detects (sensitivity 14 of 25, 56%); we have no sensitivity estimate for the other rules.

## Discussion

Where tested, the core pooling arithmetic matches metafor. The defects lie in the code around it, and they are silent: a trim-and-fill count wrong by up to 12 studies, an infinite variance for single-trial input, an estimator that is not the one the page names, and quantiles that narrow intervals for large k in the vendor modules. In the data layer the main finding is citation faults: in the earlier snapshot 380 apps cited an article published in a different year, and the author's repair work removed most of them. The defects that remained show how repairs fail: a guard added to one family only, and a trim-and-fill fix recorded in notes but not present in this repository.

The headline counts need care. Of 769 apps, 749 share the trim-and-fill defect only because they were generated from the same template; the repository holds 6 distinct pooling functions and 2 inline trim-and-fill functions, and a repair in the template would clear all of them. The unit that carries information is the implementation, and apps are best read as replicates. Three results correct earlier claims. The number of apps is 769 (909 before delisting), not 1,200 or 2,035. The ratio-field class is almost all mean or risk differences in a generic field. Most same-PMID cases are single articles that report two trials. Cheap rules also fail in both directions: regular expressions over-flagged (ratio field, same PMID) and under-flagged (single-trial guard), whereas a behavioural test against a reference and a census of function text did not.

These results fit reports that language models reproduce simple frequentist calculations but deviate in more complex settings [3], that code from them needs verification [4,5,6], and that citations they produce can be faulty [7]. The contribution here is a measurement on one large family, with metafor and PubMed as references and detector accuracy stated.

### Limitations

(1) The generator, earlier audits, detectors and adjudication all come from the same vendor family of AI systems; the only independent references are metafor and PubMed, and no human has verified the adjudications. (2) The audited product is the author's own, so findings may not generalise. (3) Engines were compared on 22 binary and 4 continuous cases, not on Cochrane analyses, and not for network, diagnostic, dose-response or survival modules. (4) Two snapshots only; the branch on disk is not `main`, which still holds 1,448 files; the live site was not examined. (5) The sample is 60 apps, so intervals are wide, D8 and D9 were not flagged in it and D1r has one case. (6) The data checks do not test whether counts and effects match the source papers. (7) D7d detects that a design paper is cited, not that data are wrong. (8) D1r, D4b, D5b and D7d were defined after seeing results (A1 to A3), so their accuracy is optimistic. (9) Stubs were excluded by decision. (10) The single-trial count is an engine-level count; few apps can reach it.

### What would settle it

A human statistician should review the adjudications in results/adjudication.csv on a larger sample, check counts against source papers for a random set of records, and re-run the engine tests after repair of the trim-and-fill estimator and the single-trial guard in all variants.

## Conclusions

In 769 real apps (1,216 files), the pooling arithmetic agrees with metafor, but trim-and-fill, single-trial handling, estimator labelling and large-k quantiles fail silently, and citation faults were common before repair. Detector rules not tested against reference output were wrong in both directions. The defects recur across apps because the apps share templates; that is one root cause per class, not many independent errors. For data corruption recurrence is supported only for citations. This is a self-audit of the author's own product by AI agents of the generating vendor family; it documents defects and their reach, and does not estimate how often AI-generated meta-analysis software is wrong in general.

## Abbreviations

DL, DerSimonian-Laird; PM, Paule-Mandel; PMID, PubMed identifier; PPV, positive predictive value; REML, restricted maximum likelihood.

## Declarations

**Author contributions (CRediT):** [OWNER TO CONFIRM: roles actually performed by each named author. The AI system is not an author.]

**Funding:** [OWNER TO CONFIRM: funding, or "No specific funding was received."]

**Competing interests:** The author developed the audited apps, directed their AI-assisted generation and owns the repository [OWNER TO CONFIRM]. [OWNER TO CONFIRM: whether the author holds an editorial role at the journal to which this is submitted; if so, handling by an independent editor, outside peer review, and no role in decisions on this paper.]

**Ethics approval and consent:** No human participants; public software and public bibliographic records only. [OWNER TO CONFIRM]

**Consent for publication:** Not applicable.

**Data availability:** Result files, sample list, adjudications and PubMed lookups are in `results/`. The audited repository was read at commits a9fac2113 and 456ed6a48. [OWNER TO CONFIRM: repository, DOI and licence.]

**Code availability:** Scripts are in `code/` (plan and amendments in `code/PLAN.txt`). [OWNER TO CONFIRM: public repository and archived DOI.]

**Use of AI:** A later review by a second AI agent (same vendor family) re-ran the trim-and-fill, single-trial and engine comparisons against metafor on its own data sets and checked references; see REVIEW.md. The audited apps were generated with AI assistance (Claude, Anthropic) under the author's direction. An AI agent (Claude, through Claude Code) then planned and ran this audit, wrote the detectors and scripts, ran the engine and citation checks, drew and adjudicated the sample and drafted this text. Earlier project notes and audit scripts were also written by earlier AI sessions. No human adjudication or peer review has taken place. AI is not an author. [OWNER TO CONFIRM wording, and that the author has checked the content and takes responsibility for it.]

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
9. Lin H-T, Yeh J-T. meta-pipe: an LLM-agent pipeline for end-to-end automated systematic review and meta-analysis. arXiv:2606.28363. 2026. Preprint, not peer reviewed; abstract read only.
10. Wilson EB. Probable inference, the law of succession, and statistical inference. J Am Stat Assoc. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953.
11. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3). doi:10.18637/jss.v036.i03.
12. DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7(3):177-188. doi:10.1016/0197-2456(86)90046-2.
13. Paule RC, Mandel J. Consensus values and weighting factors. J Res Natl Bur Stand. 1982;87(5):377. doi:10.6028/jres.087.022.
14. Duval S, Tweedie R. Trim and fill: a simple funnel-plot-based method of testing and adjusting for publication bias in meta-analysis. Biometrics. 2000;56(2):455-463. doi:10.1111/j.0006-341X.2000.00455.x.
15. Egger M, Davey Smith G, Schneider M, Minder C. Bias in meta-analysis detected by a simple, graphical test. BMJ. 1997;315(7109):629-634. doi:10.1136/bmj.315.7109.629.
16. Winberg D, Tsai Y-H, Tang J, Xuan Z. Can AI write your code? A case study of ChatGPT's statistical coding capabilities for quantitative research. Health Econ Rev. 2026;16:17. doi:10.1186/s13561-025-00714-8. [OWNER TO CONFIRM: author initials and list against the CrossRef record; only family names were checked]
17. Song X, Xie K, Lee L, et al. Performance evaluation of large language models in statistical programming. arXiv:2502.13117. 2025. Preprint, not peer reviewed; abstract read only.

References 3 to 8 and 10 to 15 were resolved against CrossRef and checked for title, journal, volume and pages by a second AI-agent review (REVIEW.md; same vendor family as the drafter, using CrossRef and PubMed records); reference 9 and 17 were resolved on arXiv. Reference 1 has no author list in CrossRef (editors as given).
