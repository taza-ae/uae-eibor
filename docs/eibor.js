/* What a move in EIBOR does to a UAE home-loan payment.
 * The same functions as python/uae_eibor.py: rates in percent a year, money in dirhams, terms in years.
 * Works in a browser (window.UaeEibor) and in Node (require). MIT licence, Taza (https://taza.ae).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.UaeEibor = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function round(x, d) { var p = Math.pow(10, d); return Math.round((x + Number.EPSILON) * p) / p; }

  function monthlyPayment(principal, ratePct, years) {
    if (principal < 0 || years <= 0) throw new Error('principal must not be negative and the term must be positive');
    var n = Math.round(years * 12), r = ratePct / 100 / 12;
    if (Math.abs(r) < 1e-12) return principal / n;
    return principal * r / (1 - Math.pow(1 + r, -n));
  }

  function loanRate(eiborPct, marginPct, floorPct) {
    var rate = eiborPct + marginPct;
    if (floorPct !== undefined && floorPct !== null && rate < floorPct) rate = floorPct;
    return rate;
  }

  function balanceAfter(principal, ratePct, years, monthsPaid) {
    var n = Math.round(years * 12), r = ratePct / 100 / 12;
    if (monthsPaid < 0 || monthsPaid > n) throw new Error('monthsPaid must be between 0 and the number of payments');
    if (Math.abs(r) < 1e-12) return principal * (1 - monthsPaid / n);
    var pay = monthlyPayment(principal, ratePct, years), g = Math.pow(1 + r, monthsPaid);
    return principal * g - pay * (g - 1) / r;
  }

  function onePointMove(principal, ratePct, years, movePp) {
    if (movePp === undefined) movePp = 1;
    var before = monthlyPayment(principal, ratePct, years);
    var after = monthlyPayment(principal, ratePct + movePp, years);
    var n = Math.round(years * 12);
    return {
      rate_before_pct: ratePct,
      rate_after_pct: ratePct + movePp,
      payment_before: round(before, 2),
      payment_after: round(after, 2),
      difference_per_month: round(after - before, 2),
      difference_per_year: round((after - before) * 12, 2),
      difference_pct: before ? round((after / before - 1) * 100, 2) : null,
      interest_over_term_before: round(before * n - principal, 2),
      interest_over_term_after: round(after * n - principal, 2)
    };
  }

  function rateLadder(principal, years, ratesPct) {
    return ratesPct.map(function (r) { return { rate_pct: r, payment: round(monthlyPayment(principal, r, years), 2) }; });
  }

  // rules: { 'cbuae.ltv': [...bands], 'cbuae.dbr_max': 0.5, 'cbuae.dbr_stress_test': {min_pp, max_pp}, ... }
  function ltvCap(price, buyer, home, rules) {
    var bands = rules['cbuae.ltv'];
    if (home === 'off_plan') return bands.filter(function (b) { return b.home === 'off_plan'; })[0].ltv_max;
    if (buyer !== 'uae_national' && buyer !== 'expatriate') throw new Error("buyer must be 'uae_national' or 'expatriate'");
    if (home !== 'first' && home !== 'second_or_investment') throw new Error("home must be 'first', 'second_or_investment' or 'off_plan'");
    var same = bands.filter(function (b) { return b.buyer === buyer && b.home === home; });
    var fits = same.filter(function (b) {
      if ('property_value_lte' in b && !(price <= b.property_value_lte)) return false;
      if ('property_value_lt' in b && !(price < b.property_value_lt)) return false;
      if ('property_value_gt' in b && !(price > b.property_value_gt)) return false;
      return true;
    });
    var pool = fits.length ? fits : same;
    return Math.min.apply(null, pool.map(function (b) { return b.ltv_max; }));
  }

  function maxLoan(price, buyer, home, rules) { return round(price * ltvCap(price, buyer, home, rules), 2); }

  function debtBurden(payment, monthlyIncome, otherDebtPayments, rules) {
    if (!(monthlyIncome > 0)) throw new Error('monthly income must be positive');
    var cap = rules['cbuae.dbr_max'], share = (payment + (otherDebtPayments || 0)) / monthlyIncome;
    return { share: round(share, 4), cap: cap, within_cap: share <= cap + 1e-12 };
  }

  function stressTest(principal, ratePct, years, monthlyIncome, otherDebtPayments, rules) {
    var band = rules['cbuae.dbr_stress_test'];
    return [['current', 0], ['stress_low', band.min_pp], ['stress_high', band.max_pp]].map(function (c) {
      var pay = monthlyPayment(principal, ratePct + c[1], years);
      var d = debtBurden(pay, monthlyIncome, otherDebtPayments, rules);
      return { case: c[0], rate_pct: ratePct + c[1], payment: round(pay, 2), share: d.share, cap: d.cap, within_cap: d.within_cap };
    });
  }

  // The most a lender may count of a year's rent from an investment property: at least two months are left out.
  function rentCounted(annualRent, rules) {
    if (!(annualRent >= 0)) throw new Error('rent must not be negative');
    return round(annualRent * (12 - rules['cbuae.dbr_rent_deduction']) / 12, 2);
  }

  return {
    monthlyPayment: monthlyPayment, loanRate: loanRate, balanceAfter: balanceAfter, onePointMove: onePointMove,
    rateLadder: rateLadder, ltvCap: ltvCap, maxLoan: maxLoan, debtBurden: debtBurden, stressTest: stressTest,
    rentCounted: rentCounted
  };
});
