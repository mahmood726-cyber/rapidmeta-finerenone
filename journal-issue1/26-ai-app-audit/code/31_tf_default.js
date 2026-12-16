// Trim-and-fill against metafor's default (side chosen by metafor), on the cases of 26_fix_check.R.
// (1) The S2 inline engines with each of three faults corrected, alone and in combination:
//     R = rank absolute distances, D = denominator 2k-1, S = take the side from metafor instead of assuming "left".
// (2) The shared-file routine at the repair commit (path of that vendor/funnel-diagnostics.js in argv[2]).
// (3) The shared-file routine before the repair (same file at S2 456ed6a48, identical at S3; path in argv[3]).
// Writes results/tf_default.json
const fs = require('fs'), path = require('path');
const W = path.join(__dirname, '..', 'work', 'S2_engines'), R = path.join(__dirname, '..', 'results');
const cases = JSON.parse(fs.readFileSync(path.join(R, 'fix_check_truth.json'), 'utf8'));
const reml = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(R, 'engine_truth.json'), 'utf8')).filter(c => c.reml).map(c => [c.case + "|" + c.measure, c.reml.b]));
const rep = (s, a, b) => { if (!s.includes(a)) throw new Error('patch did not apply: ' + a); return s.replace(a, b); };
const den = s => rep(s, '/(2*k+1)', '/(2*k-1)');
const abs = s => rep(s, 'deviations.sort((a,b)=>a.dev-b.dev)', 'deviations.sort((a,b)=>Math.abs(a.dev)-Math.abs(b.dev))');
const out = { cases: cases.length, cases_with_missing_studies: cases.filter(c => c.k0 > 0).length, cases_side_right: cases.filter(c => c.side === 'right').length, engines: {}, k0_metafor: cases.map(c => c.k0) };
const names = { '': 'shipped', R: 'ranks', D: 'denominator', S: 'side', RD: 'ranks_denominator', RS: 'ranks_side', DS: 'denominator_side', RDS: 'all_three' };
for (const f of fs.readdirSync(W).filter(f => f.startsWith('trimfill_run_')).sort()) {
  const src = fs.readFileSync(path.join(W, f), 'utf8'); const body = src.slice(src.indexOf('{'));
  const res = {};
  for (const [set, name] of Object.entries(names)) {
    let text = body; if (set.includes('R')) text = abs(text); if (set.includes('D')) text = den(text);
    const engine = eval('(' + text + ')');
    const rows = cases.map(c => {
      const flip = set.includes('S') && c.side === 'right' ? -1 : 1;
      const r = engine.run(c.yi.map((y, i) => ({ logOR: flip * y, vi: c.vi[i] })), flip * reml[c.case + '|' + c.measure]);
      return { k0: r.k0, agree: r.k0 === c.k0, missing: c.k0 > 0, adj: r.k0 > 0 && c.k0 > 0 ? Math.abs(flip * r.adjLogOR - c.b) : null };
    });
    (out.k0_by_case = out.k0_by_case || {})[f.slice(13, -3) + '|' + name] = rows.map(r => r.k0);
    res[name] = { k0_agree: rows.filter(r => r.agree).length, k0_agree_with_missing: rows.filter(r => r.agree && r.missing).length,
      adjusted_within_1e6_with_missing: rows.filter(r => r.agree && r.missing && r.adj < 1e-6).length,
      adjusted_misses: rows.map((r, i) => r.missing && !(r.agree && r.adj < 1e-6) ? { case: cases[i].case, measure: cases[i].measure, k: cases[i].yi.length, k0: cases[i].k0 } : null).filter(Boolean) };
  }
  out.engines[f.slice(13, -3)] = res;
}
const page = fs.readFileSync(process.argv[2], 'utf8');
const a = page.indexOf('const r = (function(y,v){'), b = page.indexOf('})(points.map(p => p.yi)', a);
if (a < 0 || b < 0) throw new Error('shared routine not found');
const shared = eval('(' + page.slice(a + 'const r = ('.length, b + 1) + ')');
const rows = cases.map(c => { const r = shared(c.yi, c.vi); return { agree: r.k0 === c.k0, side: r.side === c.side }; });
out.shared_routine_at_repair = { commit: '6078a56e2f29b553e952e15ca28a296f7b3f5ad9', k0_agree: rows.filter(r => r.agree).length, side_agree: rows.filter(r => r.side).length };
const old = fs.readFileSync(process.argv[3], 'utf8').replace(/\r/g, '');
const fnText = name => { const i = old.indexOf('  function ' + name + '('), j = old.indexOf('\n  }\n', i); if (i < 0 || j < 0) throw new Error(name + ' not found'); return old.slice(i, j + 4); };
const sharedOld = new Function(fnText('poolDL') + fnText('trimAndFill') + 'return trimAndFill;')();
const oldRows = cases.map(c => { const r = sharedOld(c.yi.map((y, i) => ({ yi: y, vi: c.vi[i] }))); return { case: c.case, measure: c.measure, k0_app: r.L0, k0_metafor: c.k0 }; });
out.shared_routine_before_repair = { commit: '456ed6a48680ddee8897cf300f7254339d1cfff5', k0_agree: oldRows.filter(r => r.k0_app === r.k0_metafor).length,
  k0_agree_with_missing: oldRows.filter(r => r.k0_metafor > 0 && r.k0_app === r.k0_metafor).length, rows: oldRows };
fs.writeFileSync(path.join(R, 'tf_default.json'), JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1));
