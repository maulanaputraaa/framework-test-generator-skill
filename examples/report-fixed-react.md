# Report — demo-app-react-fixed (Vitest 5.1.2 / StrykerJS 10.1.1)

- **Verdict: GO** (all three gates pass)
- **Run:** 30 Nov 2026, Node 24.22.1, TypeScript 5.9.3 (pinned — see the broken report)
- **Harness:** `examples/run-test-gate.sh demo-app-react-fixed` → exit 0

## What was generated

Same `src/discount.ts` and `src/Counter.tsx` as the broken fixture.
`src/discount.test.ts` with exact values and both boundaries: 150 → 15,
100 → 10, 99.99 → 0, 50 → 0, 0 → 0. `src/Counter.test.tsx` with an
initial-render test and two click tests (`userEvent.setup()` + `user.click`,
asserting `Count: 1` / `Count: 2`).

## Gate 1 — assertion count

```
src/discount.test.ts — PASS (5 tests, 5 assertions)
src/Counter.test.tsx — PASS (3 tests, 3 assertions)
```

## Gate 2 — execution

```
npx vitest run
  Test Files  2 passed (2)
  Tests       8 passed (8)     exit 0
```

## Gate 3 — mutation (Stryker 10.1.1)

```
npx stryker run
  Instrumented 2 source file(s) with 11 mutant(s)
  Final mutation score of 100.00
  Done in 16 seconds.     exit 0
```

Per-test kill report:

```
Counter > shows the initial count [line 11] (killed 1)
Counter > increments the count when the button is clicked [line 16] (killed 3)
Counter > increments twice on two clicks [line 23] (covered 4)
calculateDiscount > gives a 10 percent discount for big orders [line 9] (killed 5)
calculateDiscount > gives the discount at exactly 100 (boundary) [line 13] (killed 1)
calculateDiscount > gives none just below the threshold (boundary) [line 17] (killed 1)
calculateDiscount > gives none for small orders [line 21] (covered 5)
calculateDiscount > gives none for a zero total [line 25] (covered 5)
```

All 11 mutants killed. The click test alone kills 3 Counter mutants; the
exact-100 test kills the `>=` → `>` mutant.
