"""Resolve reference 19 (added 22 Dec 2026) through CrossRef; compare first author surname, year and journal. Writes results/ref19_resolved.json. Read-only HTTP GET."""
import json, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
doi, surname, year, jr = '10.1136/bmj.h5527', 'Bossuyt', 2015, 'BMJ'
m = json.load(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/' + doi, headers={'User-Agent': 'ma-app-audit/1.0'}), timeout=60))['message']
out = {'doi': doi, 'title': m['title'][0], 'journal': m['container-title'][0], 'year': m['issued']['date-parts'][0][0], 'first_author': m['author'][0]['family'],
       'author_match': m['author'][0]['family'] == surname, 'year_match': m['issued']['date-parts'][0][0] == year, 'journal_match': m['container-title'][0] == jr, 'article': m.get('article-number')}
assert out['author_match'] and out['year_match'] and out['journal_match'], out
json.dump(out, open(os.path.join(H, '..', 'results', 'ref19_resolved.json'), 'w', encoding='utf-8'), indent=1); print(out)
