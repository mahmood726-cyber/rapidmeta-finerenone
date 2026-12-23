"""Re-check reference 11 (arXiv 2606.28363) at export, 23 Dec 2026. Read-only HTTP GET. Writes results/ref11_recheck.json."""
import json, os, re, urllib.request, datetime
H = os.path.dirname(os.path.abspath(__file__))
x = urllib.request.urlopen(urllib.request.Request('https://export.arxiv.org/api/query?id_list=2606.28363', headers={'User-Agent': 'ma-app-audit/1.0'}), timeout=60).read().decode()
e = x[x.index('<entry>'):]
out = {'arxiv': '2606.28363', 'checked_utc_date': datetime.datetime.utcnow().strftime('%Y-%m-%d'),
       'id': re.search(r'<id>(.*?)</id>', e).group(1), 'title': re.search(r'<title>(.*?)</title>', e, re.S).group(1).strip(),
       'published': re.search(r'<published>(.*?)</published>', e).group(1), 'authors': re.findall(r'<name>(.*?)</name>', e)}
out['note'] = 'API lists v1 submission 2026-04-05; an identifier prefix 2606 would normally mean June 2026. Discrepancy not explained; reported as listed.'
assert out['title'].lower().startswith('meta-pipe'), out
json.dump(out, open(os.path.join(H, '..', 'results', 'ref11_recheck.json'), 'w', encoding='utf-8'), indent=1); print(out)
