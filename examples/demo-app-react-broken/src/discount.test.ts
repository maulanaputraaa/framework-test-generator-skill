import { describe, expect, it } from "vitest";
import { calculateDiscount } from "./discount";

// STUB TESTS — deliberately weak. They pass, but they prove almost nothing:
// - the first test asserts only "> 0", so changing * to / still passes
// - no test uses exactly 100, so changing >= to > still passes
// - the third test is a tautology (asserts true)
// - the fourth test calls the code but asserts nothing — Vitest passes it
//   silently (no built-in assertion detection). The assertion-count gate
//   (scripts/assertion-count.py) is what catches it.
describe("calculateDiscount", () => {
  it("gives a discount for big orders", () => {
    expect(calculateDiscount(150)).toBeGreaterThan(0);
  });

  it("gives none for small orders", () => {
    expect(calculateDiscount(50)).toBe(0);
  });

  it("tautology placeholder", () => {
    expect(true).toBe(true);
  });

  it("calls the code but asserts nothing", () => {
    calculateDiscount(150);
  });
});
