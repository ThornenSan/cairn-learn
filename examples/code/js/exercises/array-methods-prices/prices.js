const withTax = (prices, rate) => prices.map((p) => p * (1 + rate));
const under = (prices, limit) => prices.filter((p) => p < limit);

module.exports = { withTax, under };
