/* FloodRisk Philly: FEMA flood-zone classification.
 *
 * Kept in its own file so it can be tested without a browser (tests/zones.test.js).
 *
 * Safety rules:
 *  - A point on a zone boundary can touch more than one FEMA polygon. Always report
 *    the MOST hazardous zone returned, never just the first one.
 *  - A zone code this tool doesn't recognize is never shown as "lower risk":
 *    anything FEMA marks as a Special Flood Hazard Area (SFHA_TF = "T"), or any
 *    A- or V-family code (A99, AR, A1-A30, V1-V30...), is treated as high risk;
 *    any other unrecognized code is "not determined".
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.FloodZones = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // Higher number = more hazardous.
  const RANK = { VE: 6, V: 6, AE: 5, A: 5, AO: 5, AH: 5, X500: 3, D: 2, X: 1, NONE: 0 };

  function classify(attrs) {
    const a = attrs || {};
    const raw = String(a.FLD_ZONE || "").toUpperCase().trim();
    const subtype = String(a.ZONE_SUBTY || "").toUpperCase();
    const sfha = String(a.SFHA_TF || "").toUpperCase().trim() === "T";

    if (!raw) return sfha ? "A" : "NONE";
    if (raw === "X" && /0\.2|500|MODERATE/.test(subtype)) return "X500";
    if (Object.prototype.hasOwnProperty.call(RANK, raw) && raw !== "NONE" && raw !== "X500") {
      // A plain code FEMA also flags as SFHA can't be lower than high risk.
      return sfha && RANK[raw] < RANK.A ? "A" : raw;
    }
    if (/^V(\d{1,2}|E)?$/.test(raw)) return "V";
    // A-family: A1-A30, A99, AR and AR/AE-style dual codes.
    if (/^A(\d{1,2}|99|R(\/\w+)?)$/.test(raw) || sfha) return "A";
    return "D";
  }

  function pickHighest(features) {
    let best = "NONE";
    for (const f of features || []) {
      const zone = classify(f && f.attributes);
      if (RANK[zone] > RANK[best]) best = zone;
    }
    return best;
  }

  return { RANK, classify, pickHighest };
});
