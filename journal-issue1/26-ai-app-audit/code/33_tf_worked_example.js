// Worked example for the rank-sum fault (deviations -0.9,-0.8,0.1,0.2,0.3). Deterministic; no case file needed.
// Replaces the worked_example block of the superseded results/tf_decompose_SUPERSEDED_20case.json. Writes results/tf_worked_example.json
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..', 'results');
const ex = [-0.9, -0.8, 0.1, 0.2, 0.3], k = ex.length, L0 = (T, d) => Math.max(0, Math.round((4 * T - k * (k + 1)) / d));
const rank = key => [...ex].sort((a, b) => key(a) - key(b)).map((v, i) => [v, i + 1]).filter(p => p[0] > 0).reduce((s, p) => s + p[1], 0);
const out = { deviations: ex, signed_T: rank(v => v), absolute_T: rank(Math.abs), k0_shipped: L0(rank(v => v), 2 * k + 1), k0_correct: L0(rank(Math.abs), 2 * k - 1) };
fs.writeFileSync(path.join(R, 'tf_worked_example.json'), JSON.stringify(out, null, 1)); console.log(JSON.stringify(out));
