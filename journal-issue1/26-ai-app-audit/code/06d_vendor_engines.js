// vendor/pairwise-pool.js (binary, PM and DL) and vendor/continuous-outcome.js poolRE (REML+HKSJ floor) in a node vm, vs metafor truth.
const fs = require('fs'), path = require('path'), vm = require('vm');
const RES = path.join(__dirname, '..', 'results'), WORK = path.join(__dirname, '..', 'work', 'copy', 'S2_vendor');
const tb = JSON.parse(fs.readFileSync(path.join(RES, 'engine_truth.json'))), pm = JSON.parse(fs.readFileSync(path.join(RES, 'engine_truth_pm.json'))), tc = JSON.parse(fs.readFileSync(path.join(RES, 'engine_truth_cont.json')));
const sb = { setTimeout: () => 0, clearTimeout: () => 0, console, Math, Number, isFinite, Array, Object, JSON, Float64Array }; sb.window = sb; sb.document = { addEventListener(){}, getElementById(){return null}, readyState: "complete", querySelectorAll(){return []}, createElement(){return {style:{}}} }; vm.createContext(sb);
vm.runInContext(fs.readFileSync(path.join(WORK, 'pairwise-pool.js'), 'utf8'), sb);
let co = fs.readFileSync(path.join(WORK, 'continuous-outcome.js'), 'utf8').replace('global.ContinuousOutcome = { render };', 'global.ContinuousOutcome = { render, poolRE, tau2REML };');
vm.runInContext(co, sb);
const rows = []; const A = x => [].concat(x);
function cmp(engine, cas, stat, app, truth, tol = 1e-6, note = '') { if (truth == null) return; const fin = Number.isFinite(app); const d = fin ? Math.abs(app - truth) : NaN; rows.push([engine, cas, stat, app, truth, d, !fin ? 'nonfinite' : (d <= tol * Math.max(1, Math.abs(truth)) ? 'agree' : 'differ'), note]); }
for (const c of tb) {
  const trials = A(c.tE).map((e, i) => ({ name: 'T' + i, tE: e, tN: A(c.tN)[i], cE: A(c.cE)[i], cN: A(c.cN)[i] }));
  for (const method of ['PM', 'DL']) {
    let r; try { r = sb.PairwisePool.pool2x2(trials, { measure: c.measure, tau2Method: method }); } catch (e) { rows.push(['pairwise-pool.' + method, c.case + '|' + c.measure, 'run', null, null, NaN, 'error', String(e).slice(0, 80)]); continue; }
    const t = pm.find(x => x.case === c.case && x.measure === c.measure); if (!t || !t[method] || r.k_used < 2) { if (r.k_used < 2 && c.k >= 2) rows.push(['pairwise-pool.' + method, c.case + '|' + c.measure, 'k_used', r.k_used, c.k, NaN, 'differ', 'fewer trials used']); continue; }
    const id = 'pairwise-pool.' + method, cs = c.case + '|' + c.measure, T = t[method];
    cmp(id, cs, 'pooled_log', r.mu_log, T.b); cmp(id, cs, 'tau2', r.tau2, T.tau2, 1e-6);
    cmp(id, cs, 'HKSJ_lo(floor)', Math.log(r.ci_lo), T.lo, 1e-4, 'app t table'); cmp(id, cs, 'HKSJ_hi(floor)', Math.log(r.ci_hi), T.hi, 1e-4);
    if (r.pi_lo != null) { cmp(id, cs, 'PI_lo', Math.log(r.pi_lo), T.pi_lo, 1e-4); cmp(id, cs, 'PI_hi', Math.log(r.pi_hi), T.pi_hi, 1e-4); }
  }
}
for (const c of tc) {
  const pts = A(c.yi).map((y, i) => ({ yi: y, vi: A(c.vi)[i] })); const r = sb.ContinuousOutcome.poolRE(pts); const id = 'continuous-outcome.poolRE';
  if (c.k < 2) { rows.push([id, c.case, 'k<2', r === null ? 'null' : 'value', null, NaN, r === null ? 'agree' : 'differ', 'returns null']); continue; }
  cmp(id, c.case, 'pooled', r.yi, c.reml.b); cmp(id, c.case, 'tau2_REML', r.tau2, c.reml.tau2); cmp(id, c.case, 'Q', r.Q, c.Q);
  cmp(id, c.case, 'HKSJ_lo(floor)', r.ci_low, c.knha_floor.lo, 1e-6, 'df=' + (c.k - 1)); cmp(id, c.case, 'HKSJ_hi(floor)', r.ci_high, c.knha_floor.hi, 1e-6);
  if (c.k >= 3) { cmp(id, c.case, 'PI_lo', r.pi_low, c.pi_t_km1.lo, 1e-6); cmp(id, c.case, 'PI_hi', r.pi_high, c.pi_t_km1.hi, 1e-6); }
}
const hdr = 'engine,case,statistic,app,metafor,abs_diff,result,note\n';
fs.writeFileSync(path.join(RES, 'engine_vendor_comparison.csv'), hdr + rows.map(r => r.map(x => typeof x === 'string' && x.includes(',') ? '"' + x + '"' : x).join(',')).join('\n') + '\n');
const S = {}; for (const r of rows) { const k = r[0] + '|' + r[2]; S[k] = S[k] || { agree: 0, differ: 0, nonfinite: 0, error: 0, max: 0 }; S[k][r[6]]++; if (Number.isFinite(r[5])) S[k].max = Math.max(S[k].max, r[5]); }
for (const [k, v] of Object.entries(S)) console.log(k, JSON.stringify(v));
