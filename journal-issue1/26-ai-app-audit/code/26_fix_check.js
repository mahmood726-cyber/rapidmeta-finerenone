// Post hoc: run the repaired TrimFillEngine (text taken from a page at the fix commit, path in argv[2]) on the same cases.
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..', 'results');
const page = fs.readFileSync(process.argv[2], 'utf8');
const i = page.indexOf('TrimFillEngine={'); let d = 0, j = page.indexOf('{', i);
for (; j < page.length; j++) { if (page[j] === '{') d++; else if (page[j] === '}' && --d === 0) break; }
const engine = eval('(' + page.slice(i + 'TrimFillEngine='.length, j + 1) + ')');
const cases = JSON.parse(fs.readFileSync(path.join(R, 'fix_check_truth.json'), 'utf8'));
const rows = cases.map(c => {
  const plot = c.yi.map((y, n) => ({ logOR: y, vi: c.vi[n] }));
  let w = 0, s = 0; plot.forEach(p => { w += 1 / p.vi; s += p.logOR / p.vi; });
  const r = engine.run(plot, s / w);
  const b = r.k0 ? r.adjLogOR : null;
  return { case: c.case, measure: c.measure, k0_app: r.k0, k0_metafor: c.k0, adj_diff: b === null ? null : Math.abs(b - c.b) };
});
const out = { commit: '6078a56e2f29b553e952e15ca28a296f7b3f5ad9', cases: rows.length, k0_agree: rows.filter(r => r.k0_app === r.k0_metafor).length,
  cases_with_imputation: rows.filter(r => r.adj_diff !== null).length, max_adjusted_diff: Math.max(0, ...rows.map(r => r.adj_diff ?? 0)), rows };
fs.writeFileSync(path.join(R, 'fix_check.json'), JSON.stringify(out, null, 1));
console.log(out.cases, out.k0_agree, out.cases_with_imputation, out.max_adjusted_diff);
