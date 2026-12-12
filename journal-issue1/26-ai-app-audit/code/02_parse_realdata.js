// Evaluate each extracted realData object literal in an empty vm sandbox; write compact per-app records to work/S?_parsed.jsonl
const fs = require('fs'), path = require('path'), vm = require('vm');
const WORK = path.join(__dirname, '..', 'work');
for (const snap of process.argv.slice(2).length ? process.argv.slice(2) : ['S1', 'S2']) {
  const dir = path.join(WORK, snap + '_realdata'); const out = fs.createWriteStream(path.join(WORK, snap + '_parsed.jsonl'));
  for (const f of fs.readdirSync(dir).sort()) {
    const app = f.replace(/\.txt$/, ''); const txt = fs.readFileSync(path.join(dir, f), 'utf8'); let rd;
    try { rd = vm.runInNewContext('(' + txt + ')', Object.create(null), { timeout: 5000 }); }
    catch (e) { out.write(JSON.stringify({ app, parse_error: String(e.message).slice(0, 120) }) + '\n'); continue; }
    const recs = [];
    for (const [key, v] of Object.entries(rd)) {
      if (!v || typeof v !== 'object') continue;
      const keep = {};
      for (const k of ['name', 'pmid', 'year', 'phase', 'group', 'tE', 'tN', 'cE', 'cN', 'publishedHR', 'hrLCI', 'hrUCI', 'estimandType', 'pubHR', 'pubHR_LCI', 'pubHR_UCI', 'isContinuous', 'mdE', 'mdC', 'md', 'sd', 'sourceUrl', 'outcome', 'primaryOutcome'])
        if (k in v) keep[k] = v[k];
      keep.key = key; keep.fields = Object.keys(v).length;
      if (Array.isArray(v.allOutcomes)) keep.allOutcomes = v.allOutcomes.map(o => { const r = {}; for (const k of ['shortLabel', 'tE', 'cE', 'tN', 'cN', 'type', 'pubHR', 'pubHR_LCI', 'pubHR_UCI', 'estimandType']) if (k in o) r[k] = o[k]; return r; });
      recs.push(keep);
    }
    out.write(JSON.stringify({ app, n_records: recs.length, recs }) + '\n');
  }
  out.end();
}
