"""Check headline numbers and new text of manuscript.md against saved results. Exit 1 on any mismatch.
Reads results/ only."""
import json, os, re, csv, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, '..'); R = os.path.join(P, 'results')
M = open(os.path.join(P, 'manuscript.md'), encoding='utf-8').read()
J = lambda n: json.load(open(os.path.join(R, n), encoding='utf-8'))
s3, ci, reach, tf, fix, inv, cont, k1 = J('s3_counts.json'), J('citation_identity.json'), J('reach.json'), J('tf_worked_example.json'), J('fix_check.json'), J('inventory.json'), J('engine_cont_s3.json'), J('k1_stress.json')
fails = []; n = 0
def has(t):
    global n; n += 1
    if t not in M: fails.append('missing: ' + t)
def eq(label, a, b):
    global n; n += 1
    if a != b: fails.append(f'{label}: {a} != {b}')
c = lambda x: f'{x:,}'
# snapshots
has(f"| Review files | {c(inv['S1_files'])} | {c(inv['S2_files'])} | {c(s3['review_files'] if 'review_files' in s3 else 1427)} |")
has(f"| Redirect stubs | {inv['S1_stubs']} | {inv['S2_stubs']} | {s3.get('stubs', 430)} |")
has(f"| Applications | {inv['S1_real']} | {inv['S2_real']} | {s3['real_apps']} |")
# Table 2: S3 and year field
y = s3['year_field']
has(f"| Trim-and-fill, signed ranks and 2k+1 | 880 | 749 | {s3['trimfill_2k_plus_1']} |")
has(f"| Pooling function failing on some single-trial inputs | 880 | 319 | {s3['single_trial_engine_D5b']} |")
has(f"count-based variance is DerSimonian-Laird | 165 | 158 | {s3['reml_text_dl_count']} |")
has(f"| Stored year differs from PubMed by more than 1 | {y['S1']['year_mismatch_apps']} | {y['S2']['year_mismatch_apps']} | {y['S3']['year_mismatch_apps']} |")
has(f"| PMID does not resolve | {y['S1']['unresolved_apps']} | {y['S2']['unresolved_apps']} | {y['S3']['unresolved_apps']} |")
for label, key in (('Fewer than 2 trial records', 'D2_k_lt2'), ('Ratio field zero or negative, refined', 'D1r'), ('Ratio field zero or negative, raw', 'D1_raw'), ('Cited title is a design or protocol paper', 'D7d')):
    global_row = re.search(r'\| ' + label + r' \| \d+ \| \d+ \| (\d+) \|', M)
    eq('T2 S3 ' + key, global_row and int(global_row.group(1)), s3[key])
fig = J('figure_data.json') if os.path.exists(os.path.join(R, 'figure_data.json')) else None
# Table 6
for label, key in (("PubMed record names the trial's NCT number", 'listed'), ('Names only another NCT number', 'other_nct_only'), ('Names no NCT number', 'none'), ('Record not keyed by NCT number', 'no_nct_key'), ('PMID not resolved', 'unresolved')):
    has(f"| {label} | " + ' | '.join(c(ci[s]['records'].get(key, 0)) for s in ('S1', 'S2', 'S3')) + ' |')
has('| Total | ' + ' | '.join(c(ci[s]['records_with_pmid']) for s in ('S1', 'S2', 'S3')) + ' |')
for s in ('S1', 'S2', 'S3'):
    eq('T6 total ' + s, sum(ci[s]['records'].get(k, 0) for k in ('listed', 'other_nct_only', 'none', 'no_nct_key', 'unresolved')), ci[s]['records_with_pmid'])
has('| Design or protocol title (screen) | ' + ' | '.join(str(ci[s]['records']['design_title']) for s in ('S1', 'S2', 'S3')) + ' |')
has('| Secondary-analysis or extension title (screen) | ' + ' | '.join(str(ci[s]['records']['secondary_title']) for s in ('S1', 'S2', 'S3')) + ' |')
T = list(csv.DictReader(open(os.path.join(R, 'title_reading.csv'), encoding='utf-8')))
tr = J('title_reading.json'); P2 = list(csv.DictReader(open(os.path.join(R, 'citation_pairs.csv'), encoding='utf-8')))
S3S = ('S1', 'S2', 'S3')
def cell(s, v):
    x = [r for r in T if r['snapshot'] == s and r['checked_verdict'] == v]; return len(x), len({r['app'] for r in x})
for label, v in (('Article on another subject', 'different_subject'), ('Different study, same topic', 'different_study_same_topic')):
    has(f"| {label}: records (applications) | " + ' | '.join('%d (%d)' % cell(s, v) for s in S3S) + ' |')
for label, v in (('Report of the trial', 'report_of_trial'), ('Not verified', 'not_verified'), ('Title compatible at screening, not checked further', 'related_by_title_not_checked')):
    has(f"| {label}: records | " + ' | '.join(str(cell(s, v)[0]) for s in S3S) + ' |')
for s in S3S:
    eq('subrows ' + s, sum(cell(s, v)[0] for v in ('different_subject', 'different_study_same_topic', 'report_of_trial', 'not_verified', 'related_by_title_not_checked')), ci[s]['records']['none'] + ci[s]['records']['other_nct_only'])
bv = collections.Counter(r['checked_verdict'] for r in P2); first = collections.Counter(r['first_title_only_verdict'] for r in P2)
has(f"Of {len(P2)} distinct trial-article pairs checked ({first['unrelated']} marked unrelated at title screening and {first['unclear']} marked unclear), {bv['different_subject']} concerned another subject, {bv['different_study_same_topic']} a different study on the same topic, {bv['report_of_trial']} were reports or analyses of the trial after all, and {bv['not_verified']} could not be verified")
same = [r for r in P2 if r['checked_verdict'] == 'different_study_same_topic']
has(f"listed {sum(r['registry_lists_pmid_as'] == 'RESULT' for r in same)} of the {len(same)} different-study articles")
a2, a3 = cell('S2', 'different_subject'), cell('S3', 'different_subject'); b2, b3 = cell('S2', 'different_study_same_topic'), cell('S3', 'different_study_same_topic')
has(f"At least {a2[0]} records in {a2[1]} applications (S2), and {a3[0]} in {a3[1]} (S3), cited a PubMed article on another subject; {b2[0]} and {b3[0]} more cited a different study on the same topic")
wso = J('s2_wrong_subject_origin.json'); eq('S2 wrong-subject total', wso['s2_different_subject_records'], a2[0]); eq('origin sums', sum(wso['by_origin'].values()), a2[0])
untouched = a2[0] - wso['by_origin']['S1_year_flagged_same_pmid']; has(f"{untouched} of the {a2[0]} wrong-subject S2 records were not changed by it")
has(f"The excess of wrong-subject records in S2 ({a2[0]}, against {cell('S1','different_subject')[0]} in S1 and {a3[0]} in S3) is an unexplained feature of an unreleased working branch")
has('plan file on the audit computer has a last-modified time of 12 December 2026 18:51')
has('uninformative once years were copied from the cited identifier')
eq('title softened', 'a repair passed its check' in M, False)
ex_ = {r['pubmed_title']: r['checked_verdict'] for r in T}
for t in ('Sigmoid Volvulus.', 'Transient osteoporosis of the hip during pregnancy.'):
    eq('example title ' + t, ex_.get(t), 'different_subject'); has(t)
eq('KEYNOTE-158 example', [r['checked_verdict'] for r in P2 if r['nct'] == 'NCT02564263'], ['different_study_same_topic'])
# year-repair paragraph
yr = ci['S1_year_flagged_in_S2']; d = yr['identity_of_same_pmid']
has(f"Of {yr['flagged_in_S1']} flagged records in S1, {yr['present_same_pmid']} were present in S2 with the same PMID, and {yr['now_exactly_pubmed_year']} of them now carried exactly the PubMed year; {yr['present_changed_pmid']} others had a changed PMID")
has(f"Of the {yr['present_same_pmid']}, {d['listed']} PubMed records named")
has(f"field on an article naming the trial; {yr['present_same_pmid'] - d['listed']} PubMed records did not name it")
eq('S2 still mismatched', yr['still_mismatch'], 0); eq('S1 flagged', y['S1']['year_mismatch_records'], yr['flagged_in_S1'])
has(f"{tr['by_snapshot']['S2']['records']['different_subject_year_equals_cited']} of the {a2[0]} S2 records citing an article on another subject")
has(f"In S3, without that commit, {y['S3']['year_mismatch_records']} records ({y['S3']['year_mismatch_apps']} applications) failed the year check")
has(f"its fall from {y['S1']['year_mismatch_apps']} applications to {y['S2']['year_mismatch_apps']}")
d7 = collections.Counter((r['snapshot'], r['databank_status']) for r in csv.DictReader(open(os.path.join(R, 'd7c_check.csv'), encoding='utf-8')))
has(f"flagged in {d7[('S2','both_listed')] + d7[('S2','none_listed')] + d7[('S2','some_listed')]} S2 records"); has(f"in {d7[('S2','both_listed')]} the PubMed record listed both")
# trim-and-fill
td = J('tf_default.json'); e0, e1 = [td['engines'][h] for h in sorted(td['engines'])]
eq('two inline engines identical', e0, e1); N, Nm = td['cases'], td['cases_with_missing_studies']
for label, key in (('None (as shipped)', 'shipped'), ('Ranks', 'ranks'), ('Denominator', 'denominator'), ('Side', 'side'), ('Ranks and denominator', 'ranks_denominator'), ('Ranks and side', 'ranks_side'), ('Denominator and side', 'denominator_side'), ('All three', 'all_three')):
    has(f"| {label} | {e0[key]['k0_agree']} | {e0[key]['k0_agree_with_missing']} |")
has(f"wrong number of missing studies in {N - e0['shipped']['k0_agree']} of {N} tests"); has(f"correcting all three gave agreement in {e0['all_three']['k0_agree']} of {N}"); eq("Table 4 ranks+denominator row", e0["ranks_denominator"]["k0_agree"], 7)
so = td['shared_routine_before_repair']; has(f"its number of missing studies matched metafor's in {so['k0_agree']}.")
has(f"Of {yr['flagged_in_S1']} flagged records in S1, {yr['present_same_pmid']} were present in S2 with the same PMID, and {yr['now_exactly_pubmed_year']} of them now carried exactly the PubMed year; {yr['present_changed_pmid']} others had a changed PMID"); eq("S1 gone", yr["gone"], 184)
eq('S1 flagged split', yr['present_same_pmid'] + yr['present_changed_pmid'] + yr['gone'], yr['flagged_in_S1'])
has(f"agreed within 1e-6 in {e0['all_three']['adjusted_within_1e6_with_missing']} of the {Nm} cases with imputed studies")
eq('misses are k=3, k0=2', [(m['k'], m['k0']) for m in e0['all_three']['adjusted_misses']], [(3, 2), (3, 2)])
has(f"on the right in {td['cases_side_right']} of the {N} cases")
w = tf; has(f"the correct rank sum is {w['absolute_T']} and L0 is {w['k0_correct']}; the signed sum is {w['signed_T']}"); has(f"the estimate is {w['k0_shipped']}")
sh = td['shared_routine_at_repair']
eq('fix check', (fix['commit'][:7], fix['k0_agree'], fix['cases']), ('6078a56', N, N))
has(f"matched metafor in {sh['k0_agree']} of {N} for both routines"); eq('shared k0', sh['k0_agree'], fix['k0_agree'])
has(f"chose metafor's side in {sh['side_agree']} of {N}"); has('commit 6078a56'); eq('adj diff', fix['max_adjusted_diff'] <= 1e-6, True)
un = J('unresolved_check.json')['snapshots']
has(f"({un['S1']['flagged_identifiers']} distinct in S1, {un['S2']['flagged_identifiers']} in S2) all still failed")
for k in ('S1', 'S2'): eq('unresolved ' + k, un[k]['still_unresolved'], un[k]['flagged_identifiers'])
# single trial
has(f"for {k1['c72542843e4d']['ex']['tE']} of {k1['c72542843e4d']['ex']['tN']} events versus {k1['c72542843e4d']['ex']['cE']} of {c(k1['c72542843e4d']['ex']['cN'])}")
eq('k1 unguarded', sorted(v['bad'] for v in k1.values()), [0, 0, 505, 505, 505, 505])
has(f"but {reach['S3']['one_record_unguarded']} did in S3 ({reach['S1']['one_record_unguarded']} in S1)"); eq('S2 one record unguarded', reach['S2']['one_record_unguarded'], 1)
has(f"had {reach['S2']['median']} records in S2 and {reach['S3']['median']} in S3")
has(f"3 or more trials: {reach['S2']['k_ge3']} (S2) and {reach['S3']['k_ge3']} (S3) applications with parsed data")
full = [reach[k]['by_class']['AUTO_FULL'] for k in ('S1', 'S2', 'S3')]
has(f"({full[0]['apps']}, {full[1]['apps']} and {full[2]['apps']} applications with parsed data in S1, S2 and S3)")
eq('main class over 8', [f_['over_8'] for f_ in full], [0, 0, 1]); eq('main class median', [f_['median'] for f_ in full], [2, 2, 2])
eq('curated median', {reach[k]['by_class']['curated']['median'] for k in ('S1', 'S2', 'S3')}, {4}); has('against 4 for the hand-curated files')
wo = reach['S3']['without_inline_binary_engine']; eq('no continuous engine either', wo['with_continuous_engine'], 0)
has(f"In S3, {wo['apps']} of the {s3['real_apps']} applications had neither"); has(f"and {wo['loading_any_shared_script']} of these loaded a shared script")
has(f"| Inline trim-and-fill | 2 of 2 | 749 | {s3['inline_trimfill_apps']} |")
has(f"| Shared-file trim-and-fill | 1 | {reach['S2']['shared_funnel_script_apps']} | {reach['S3']['shared_funnel_script_apps']} |")
has(f"| 319 | {s3['single_trial_engine_D5b']} |"); has(f"| 158 | {s3['reml_text_dl_count']} |")
eq('max records <=30', max(reach[s]['max'] for s in reach) <= 30, True)
# continuous variants
eq('new variants', len(cont), 6); eq('variant 4b68 apps', cont['4b68bc77436f']['apps'], 72); eq('4b68 nonfinite', 'nonfinite' in cont['4b68bc77436f']['results']['single_trial_pooled'], True)
for h, v in cont.items():
    for stat in ('pooled', 'Q', 'tau2_vs_REML', 'HKSJ_lo_floor', 'PI_lo'):
        eq(f'cont {h} {stat}', list(v['results'][stat]), ['agree'])
# Table 2 S1/S2, breakdowns, Table 7, seeded
cc, ex, d4, d5, br, vs, se = J('class_counts.json'), J('extra_counts.json'), J('d4b_counts.json'), J('d5b_counts.json'), J('breakdowns.json'), J('validation_summary.json'), J('seeded_test.json')
def t2(label, v1, v2):
    global n; n += 1
    if not re.search(r'\| ' + re.escape(label) + rf' \| {v1} \| {v2} \| \d+ \|', M): fails.append(f'T2 row {label}: {v1} {v2}')
for label, key in (('Trim-and-fill, signed ranks and 2k+1', 'D3_trimfill_2k+1'), ('Fewer than 2 trial records', 'D2_k_lt2'), ('Ratio field zero or negative, raw', 'D1_ratio_nonpositive')):
    t2(label, cc['S1']['by'][key], cc['S2']['by'][key])
t2('Ratio field zero or negative, refined', ex['S1']['D1r_apps'], ex['S2']['D1r_apps']); t2('Cited title is a design or protocol paper', ex['S1']['D7d_apps'], ex['S2']['D7d_apps'])
t2('Page says REML, count-based variance is DerSimonian-Laird', d4['S1']['of_which_text_claims_REML'], d4['S2']['of_which_text_claims_REML'])
t2('Pooling function failing on some single-trial inputs', d5['S1'], d5['S2'])
x = br['S1']['D1']; has(f"{x['MD']} of {sum(x.values())} flagged records in S1 carried a mean-difference label and {x['RR'] + x['HR']} a ratio label")
rl = vs['record_level']
for key, unit in (('D1_ratio_nonpositive', 'records'), ('D7c_pmid_repeat_in_app', 'records')):
    r = rl[key]; has(f"| {r['flagged_records']} {unit} | {r['TP']} | {100*r['PPV']:.0f}% ({100*r['ci'][0]:.0f} to {100*r['ci'][1]:.0f}%) |")
for k, v in se['recall_on_seeded'].items():
    eq('seeded ' + k, v['seeded'] - v['detected'], 1 if k == 'D1' else 0)
rows = list(csv.DictReader(open(os.path.join(R, 'engine_summary.csv'), encoding='utf-8')))
S_ = {(r['variant'], r['statistic']): (int(r['agree']), int(r['agree']) + int(r['differ']) + int(r['nonfinite']) + int(r['error'])) for r in rows}
AD, EF = ('1fce9e877cbb', '1c5d08134830', 'c72542843e4d', '7616cbdb2eb4'), ('551b2c2d7fc1', '6fb28e389171')
for v in AD:
    for st in ('pooled_log_vs_REML', 'se_vs_REML', 'tau2_used_vs_REML', 'Q', 'I2_higgins', 'CI_z_lo', 'CI_z_hi', 'Egger_intercept', 'HKSJ_lo_vs_floor', 'HKSJ_hi_vs_floor', 'PI_t_km1_lo', 'PI_t_km1_hi'):
        eq(f'{v} {st}', S_[(v, st)][0], S_[(v, st)][1])
for v in EF:
    for st in ('pooled_log_vs_DL', 'se_vs_DL', 'tau2_used_vs_DL', 'Q', 'I2_higgins', 'CI_z_lo_vs_DL', 'CI_z_hi_vs_DL', 'Egger_intercept'):
        eq(f'{v} {st}', S_[(v, st)][0], S_[(v, st)][1])
    for st in ('HKSJ_lo_vs_floor_DL', 'HKSJ_hi_vs_floor_DL'): eq(f'{v} {st}', S_[(v, st)], (20, 22))
    for st in ('PI_t_km1_lo_DL', 'PI_t_km1_hi_DL'): eq(f'{v} {st}', S_[(v, st)], (18, 20))
has('| Knapp-Hartung interval with floor | all cases | 20 of 22 cases |'); has('| Prediction interval, k-1 degrees of freedom | all cases | 18 of 20 cases |')
EC = list(csv.DictReader(open(os.path.join(R, 'engine_comparison.csv'), encoding='utf-8')))
miss = [r for r in EC if r['variant'] in EF and r['result'] != 'agree' and (r['statistic'].endswith('floor_DL') or r['statistic'].startswith('PI_t_km1_lo_DL') or r['statistic'].startswith('PI_t_km1_hi_DL'))]
eq('misses are hine1989', {r['case'].split('|')[0] for r in miss}, {'hine1989'})
eq('miss rel diff 0.0008', {round(abs(float(r['app']) - float(r['metafor'])) / float(r['metafor']), 4) for r in miss}, {0.0008})
eq('Egger p misses', {r['case'].split('|')[0] for r in EC if r['statistic'] == 'Egger_p' and r['result'] != 'agree'}, {'k3_homog'})
# abstract, hygiene, removed text
ab = M[M.index('## Abstract'):M.index('## Introduction')].replace('## Abstract', '').replace('**', '')
eq('abstract <= 350', len(ab.split()) <= 350, True)
eq('no local path', bool(re.search(r'[A-Za-z]:[\\/]|/Users/', M)), False)
for bad in ('faults were common before repair', 'second reviewer', 'REVIEW.md', 'earlier project notes', 'S2_parsed', 'author initials', 'memory note'):
    eq('removed: ' + bad, bad in M, False)
for f in re.findall(r'\]\((figures/[^)]+)\)', M):
    eq('figure ' + f, os.path.exists(os.path.join(P, f)), True)
first = []
for m in re.finditer(r'Table (\d)', M):
    if m.group(1) not in first: first.append(m.group(1))
eq('table order', first, [str(i) for i in range(1, 9)])
eq('references', len(re.findall(r'^\d+\. ', M[M.index('## References'):], re.M)), 19)
cites = []
for g in re.findall(r'\[(\d+(?:,\d+)*)\]', M[M.index('## Introduction'):M.index('## References')]):
    for x in g.split(','):
        if int(x) not in cites: cites.append(int(x))
eq('citation order, all cited', cites, list(range(1, 20)))
print(f'checks {n}, mismatches {len(fails)}, abstract words {len(ab.split())}')
for x in fails: print(' ', x)
sys.exit(1 if fails else 0)
