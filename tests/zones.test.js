// Run: node --test tests/
const test = require("node:test");
const assert = require("node:assert");
const Z = require("../zones.js");

const f = (FLD_ZONE, ZONE_SUBTY = "", SFHA_TF = "F") => ({ attributes: { FLD_ZONE, ZONE_SUBTY, SFHA_TF } });

test("boundary point reports the most hazardous zone, not the first polygon", () => {
  assert.equal(Z.pickHighest([f("X"), f("AE", "", "T")]), "AE");
  assert.equal(Z.pickHighest([f("X", "0.2 PCT ANNUAL CHANCE FLOOD HAZARD"), f("X")]), "X500");
  assert.equal(Z.pickHighest([f("AE", "", "T"), f("VE", "", "T")]), "VE");
});

test("unrecognized FEMA codes are never shown as lower risk", () => {
  assert.equal(Z.classify({ FLD_ZONE: "A99", SFHA_TF: "T" }), "A");
  assert.equal(Z.classify({ FLD_ZONE: "AR", SFHA_TF: "T" }), "A");
  assert.equal(Z.classify({ FLD_ZONE: "A12" }), "A");
  assert.equal(Z.classify({ FLD_ZONE: "V5" }), "V");
  assert.equal(Z.classify({ FLD_ZONE: "AREA NOT INCLUDED" }), "D");
  assert.equal(Z.classify({ FLD_ZONE: "", SFHA_TF: "T" }), "A");
});

test("a code FEMA flags as a special flood hazard area is at least high risk", () => {
  assert.equal(Z.classify({ FLD_ZONE: "X", SFHA_TF: "T" }), "A");
  assert.equal(Z.classify({ FLD_ZONE: "D", SFHA_TF: "T" }), "A");
});

test("ordinary zones keep their meaning", () => {
  assert.equal(Z.classify({ FLD_ZONE: "AE", SFHA_TF: "T" }), "AE");
  assert.equal(Z.classify({ FLD_ZONE: "X", ZONE_SUBTY: "AREA OF MINIMAL FLOOD HAZARD" }), "X");
  assert.equal(Z.classify({ FLD_ZONE: "X", ZONE_SUBTY: "0.2 PCT ANNUAL CHANCE FLOOD HAZARD" }), "X500");
  assert.equal(Z.classify({ FLD_ZONE: "D" }), "D");
});

test("no polygons means no mapped zone", () => {
  assert.equal(Z.pickHighest([]), "NONE");
  assert.equal(Z.pickHighest(undefined), "NONE");
});
