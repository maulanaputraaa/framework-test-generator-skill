import { describe, expect, it } from "vitest";
import { calculateDiscount } from "./discount";

// MEANINGFUL TESTS — exact values, both boundaries of the >= 100 rule.
// Each surviving mutant from the broken run is killed by one assertion here:
// - >= → >  dies on the exact-100 test (10)
// - * → /    dies on the exact-value test (150 → 15)
describe("calculateDiscount", () => {
  it("gives a 10 percent discount for big orders", () => {
    expect(calculateDiscount(150)).toBe(15);
  });

  it("gives the discount at exactly 100 (boundary)", () => {
    expect(calculateDiscount(100)).toBe(10);
  });

  it("gives none just below the threshold (boundary)", () => {
    expect(calculateDiscount(99.99)).toBe(0);
  });

  it("gives none for small orders", () => {
    expect(calculateDiscount(50)).toBe(0);
  });

  it("gives none for a zero total", () => {
    expect(calculateDiscount(0)).toBe(0);
  });
});
