/** @type {import('@stryker-mutator/api/core').PartialStrykerOptions} */
const config = {
  packageManager: "npm",
  reporters: ["progress", "clear-text", "html"],
  testRunner: "vitest",
  coverageAnalysis: "off",
  mutate: ["src/discount.ts", "src/Counter.tsx"],
  thresholds: { high: 80, low: 60, break: 0 },
};

export default config;
