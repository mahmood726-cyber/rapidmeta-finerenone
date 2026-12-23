"""Post hoc (22 Dec 2026). Where do the S2 records citing an article on another subject come from?
Classifies each S2 'different_subject' record (results/title_reading.csv) by what S1 held for the same app and trial key:
 - S1 year-flagged with the same PMID: the year rewrite (commit 48f9e529e) changed its year field;
 - in S1 with the same PMID but not year-flagged: its year already matched, so the rewrite did not touch it;
 - in S1 with a different PMID; or absent from S1 (record or app new in S2).
Reads results only. Writes results/s2_wrong_subject_origin.json and .csv."""
import csv, json, os, collections
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
tr = list(csv.DictReader(open(os.path.join(R, 'title_reading.csv'), encoding='utf-8')))
key = lambda r: (r['app'], r['trial_key'])
s1 = {key(r): r['pmid'] for r in tr if r['snapshot'] == 'S1'}
s1_all_pmid = {}
# S1 records whose PMID was identity-checked are only in title_reading if not naming the NCT; use parsed S1 for presence
for l in open(os.path.join(H, '..', 'work', 'S1_parsed.jsonl'), encoding='utf-8'):
    p = json.loads(l)
    for r in p.get('recs', []): s1_all_pmid[(p['app'], r['key'])] = str(r.get('pmid') or '').strip()
s1_apps = {json.loads(l)['app'] for l in open(os.path.join(H, '..', 'work', 'S1_parsed.jsonl'), encoding='utf-8')}
s2_year = {}
for l in open(os.path.join(H, '..', 'work', 'S2_parsed.jsonl'), encoding='utf-8'):
    p = json.loads(l)
    for r in p.get('recs', []): s2_year[(p['app'], r['key'])] = r.get('year')
pm_year = {}
for k, v in json.load(open(os.path.join(H, '..', 'work', 'efetch_all.json'), encoding='utf-8')).items(): pm_year[k] = str((v or {}).get('year'))
s1_year = {(r['app'], r['trial_key']): r['detail'] for r in csv.DictReader(open(os.path.join(R, 'pmid_findings_S1.csv'), encoding='utf-8')) if r['detector'] == 'D7b_year_mismatch'}
rows = []
for r in tr:
    if r['snapshot'] != 'S2' or r['checked_verdict'] != 'different_subject': continue
    k = key(r); old = s1_all_pmid.get(k)
    if old is None: cls = 'absent_from_S1_app_present' if r['app'] in s1_apps else 'absent_from_S1_app_new_in_S2'
    elif old != r['pmid']: cls = 'S1_different_pmid'
    elif k in s1_year: cls = 'S1_year_flagged_same_pmid'
    else: cls = 'S1_same_pmid_year_not_flagged'
    y = s2_year.get(k); eq = isinstance(y, (int, float)) and str(int(y)) == pm_year.get(r['pmid'])
    rows.append({'app': r['app'], 'trial_key': r['trial_key'], 'pmid': r['pmid'], 'origin': cls, 'year_equals_cited': eq})
c = collections.Counter(x['origin'] for x in rows)
out = {'s2_different_subject_records': len(rows), 'by_origin': dict(c), 'year_equals_cited_by_origin': {o: sum(x['year_equals_cited'] for x in rows if x['origin'] == o) for o in c}, 'year_equals_cited_total': sum(x['year_equals_cited'] for x in rows)}
json.dump(out, open(os.path.join(R, 's2_wrong_subject_origin.json'), 'w'), indent=1)
with open(os.path.join(R, 's2_wrong_subject_origin.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['app', 'trial_key', 'pmid', 'origin', 'year_equals_cited']); w.writeheader(); w.writerows(rows)
print(out)
