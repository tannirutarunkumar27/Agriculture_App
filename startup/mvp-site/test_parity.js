const fs = require('fs'); const T = require('./tokenscope_core.js');
const base = __dirname + '/../mvp/';
const py = JSON.parse(fs.readFileSync(base + 'sample/sample_findings.json'));
const recs = T.parseCSV(fs.readFileSync(base + 'sample/sample_usage.csv', 'utf8'), 'demo');
const s = T.summarize(recs), d = T.detect(s);
const close = (a, b) => Math.abs(a - b) < 0.01;
console.log('records', recs.length, '| total py/js', py.total.cost.toFixed(2), s.total.cost.toFixed(2));
console.log('potential py/js', py.potential_waste.toFixed(2), d.potential.toFixed(2));
console.log('findings py/js', py.findings.length, d.findings.length);
const key = f => f.kind + '|' + f.session; const pm = new Map(py.findings.map(f => [key(f), f.est_saving]));
let bad = 0; for (const f of d.findings) { if (!pm.has(key(f)) || !close(pm.get(key(f)), f.estSaving)) bad++; }
console.log('mismatched findings:', bad);
const pj = JSON.parse(fs.readFileSync(base + 'prices.json'));
console.log('prices match prices.json:', JSON.stringify(pj.models) === JSON.stringify(T.PRICES.models) && JSON.stringify(pj.default) === JSON.stringify(T.PRICES.default));
const ok = close(py.total.cost, s.total.cost) && close(py.potential_waste, d.potential) && py.findings.length === d.findings.length && bad === 0;
console.log(ok ? 'PARITY OK' : 'PARITY FAIL'); process.exit(ok ? 0 : 1);
