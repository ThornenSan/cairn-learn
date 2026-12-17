const test = require("node:test");
const assert = require("node:assert");
const { withTax, under } = require("./prices.js");

test("adds tax", () => assert.deepStrictEqual(withTax([100, 200], 0.5), [150, 300]));
test("keeps the cheap ones", () => assert.deepStrictEqual(under([5, 50, 15], 20), [5, 15]));
test("leaves the input alone", () => {
  const p = [100];
  withTax(p, 0.5);
  assert.deepStrictEqual(p, [100]);
});
