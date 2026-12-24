// The JavaScript library against the same vectors as the Python one. Run: node tests/test_js.js
const assert = require('assert');
const path = require('path');
const E = require(path.join(__dirname, '..', 'js', 'eibor.js'));
const V = require('./vectors.json');
const rulesDoc = require(path.join(__dirname, '..', 'data', 'mortgage_rules.json'));
const rules = {};
rulesDoc.rules.forEach(r => { rules[r.id] = r.value; });

let n = 0;
for (const c of V.payment) { assert.ok(Math.abs(E.monthlyPayment(c.principal, c.rate_pct, c.years) - c.expected) < 0.006, JSON.stringify(c)); n++; }
for (const c of V.move) { assert.ok(Math.abs(E.onePointMove(c.principal, c.rate_pct, c.years, c.move_pp).difference_per_month - c.difference_per_month) < 0.011, JSON.stringify(c)); n++; }
for (const c of V.ltv) { assert.strictEqual(E.ltvCap(c.price, c.buyer, c.home, rules), c.expected, JSON.stringify(c)); n++; }
for (const c of V.debt_burden) {
  const got = E.debtBurden(c.payment, c.income, c.other, rules);
  assert.ok(Math.abs(got.share - c.share) < 1e-4); assert.strictEqual(got.within_cap, c.within_cap); n++;
}
assert.strictEqual(E.maxLoan(2000000, 'expatriate', 'first', rules), 1600000);
assert.strictEqual(E.loanRate(0.5, 1.5, 2.99), 2.99);
assert.ok(Math.abs(E.balanceAfter(1000000, 5.25, 25, 300)) < 0.01);
assert.deepStrictEqual(E.stressTest(1600000, 6.1, 25, 40000, 0, rules).map(r => r.case), ['current', 'stress_low', 'stress_high']);
for (const c of V.rent_counted) { assert.strictEqual(E.rentCounted(c.annual_rent, rules), c.expected); n++; }
// the page ships the same file
const fs = require('fs');
assert.strictEqual(fs.readFileSync(path.join(__dirname, '..', 'docs', 'eibor.js'), 'utf8'), fs.readFileSync(path.join(__dirname, '..', 'js', 'eibor.js'), 'utf8'));
console.log('ok: ' + (n + 5) + ' checks');
