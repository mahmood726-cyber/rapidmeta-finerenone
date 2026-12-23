// SUPERSEDED (22 Dec 2026): this 20-case design (metafor forced to the code side) is not used in the manuscript. Output renamed by hand to results/tf_decompose_SUPERSEDED_20case.json. Current: 31_tf_default.js (19 cases) and 33_tf_worked_example.js.
// Post hoc: which of the two faults in the shipped inline trim-and-fill causes the disagreement with metafor L0 (left side)?
// Runs the S2 engine text (work/S2_engines) as shipped, with each fault corrected alone, and with both. Writes results/tf_decompose.json
const fs = require('fs'), path = require('path');
const W = path.join(__dirname, '..', 'work', 'S2_engines'), R = path.join(__dirname, '..', 'results');
const cases = JSON.parse(fs.readFileSync(path.join(R, 'engine_truth.json'), 'utf8')).filter(c => c.tf_L0 && c.reml);
const den = s => s.replace('/(2*k+1)', '/(2*k-1)');
const abs = s => s.replace('deviations.sort((a,b)=>a.dev-b.dev)', 'deviations.sort((a,b)=>Math.abs(a.dev)-Math.abs(b.dev))');
const out = { cases: cases.length, engines: {} };
for (const f of fs.readdirSync(W).filter(f => f.startsWith('trimfill_run_')).sort()) {
  const src = fs.readFileSync(path.join(W, f), 'utf8'); const body = src.slice(src.indexOf('{'));
  const res = {};
  for (const [name, fix] of [['shipped', s => s], ['denominator_only', den], ['absolute_ranks_only', abs], ['both', s => abs(den(s))]]) {
    const text = fix(body); if (name !== 'shipped' && text === body) throw new Error('patch did not apply ' + name);
    const engine = eval('(' + text + ')');
    res[name] = cases.filter(c => engine.run(c.yi.map((y, i) => ({ logOR: y, vi: c.vi[i] })), c.reml.b).k0 === c.tf_L0.k0).length;
  }
  out.engines[f.slice(13, -3)] = res;
}
const ex = [-0.9, -0.8, 0.1, 0.2, 0.3], k = ex.length, L0 = (T, d) => Math.max(0, Math.round((4 * T - k * (k + 1)) / d));
const rank = key => [...ex].sort((a, b) => key(a) - key(b)).map((v, i) => [v, i + 1]).filter(p => p[0] > 0).reduce((s, p) => s + p[1], 0);
out.worked_example = { deviations: ex, signed_T: rank(v => v), absolute_T: rank(Math.abs), k0_shipped: L0(rank(v => v), 2 * k + 1), k0_correct: L0(rank(Math.abs), 2 * k - 1) };
fs.writeFileSync(path.join(R, 'tf_decompose.json'), JSON.stringify(out, null, 1)); console.log(JSON.stringify(out));
