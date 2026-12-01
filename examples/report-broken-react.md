# Report — demo-app-react-broken (Vitest 5.1.2 / StrykerJS 10.1.1)

- **Verdict: NO-GO** (Gate 1 BLOCK, Gate 2 passes silently — that is the problem, Gate 3 score 54.55%)
- **Run:** 30 Nov 2026, Node 24.22.1, TypeScript 5.9.3 (pinned — see trap below)
- **Harness:** `examples/run-test-gate.sh demo-app-react-broken` → exit 1

## What was generated (the stub)

`src/discount.ts` — `calculateDiscount(total)`: 10% when `total >= 100`,
else 0. `src/Counter.tsx` — counter widget with an Increment button.
`src/discount.test.ts` (loose `toBeGreaterThan(0)`, no boundary test at
exactly 100, one tautology, one assertion-less test) and
`src/Counter.test.tsx` (one render-only assertion-less test, one
initial-render-only test).

## Gate 1 — assertion count

```
src/discount.test.ts — BLOCK (4 tests)
  PASS    line  12  1 assertion(s)  gives a discount for big orders
  PASS    line  16  1 assertion(s)  gives none for small orders
  BLOCK   line  20  1 assertion(s)  tautology placeholder [TAUTOLOGY]
  BLOCK   line  24  0 assertion(s)  calls the code but asserts nothing
src/Counter.test.tsx — BLOCK (2 tests)
  BLOCK   line  11  0 assertion(s)  renders without crashing
  PASS    line  15  1 assertion(s)  shows the initial count
```

## Gate 2 — execution

```
npx vitest run
  Test Files  2 passed (2)
  Tests       6 passed (6)     exit 0
```

**Vitest passes all six tests, including the two assertion-less ones.**
There is no built-in assertion detection and no `--fail-on-risky`
equivalent. The execution gate cannot see the stub — only Gate 1 and
Gate 3 can.

## Gate 3 — mutation (Stryker 10.1.1)

```
npx stryker run
  Instrumented 2 source file(s) with 11 mutant(s)
  Final mutation score of 54.55
  Done in 17 seconds.     exit 0 (break threshold 0)
```

11 mutants: **6 killed, 3 survived, 2 NoCoverage.**

Survivors:

| File | Mutant | Why it survived |
|---|---|---|
| `src/Counter.tsx:9` | ArrowFunction — `onClick={() => setCount(...)}` → `onClick={() => undefined}` | no test clicks the button |
| `src/discount.ts:3` | EqualityOperator — `>=` → `>` | no test uses exactly 100 |
| `src/discount.ts` | ArithmeticOperator — `*` → `/` (presumed; see log) | loose `> 0` assertion |

NoCoverage (lines no test executes with an assertion behind it):

| File | Mutant |
|---|---|
| `src/Counter.tsx:9` | ArrowFunction — `setCount((c) => c + 1)` → `setCount(() => undefined)` |
| `src/Counter.tsx:9` | ArithmeticOperator — `c + 1` → `c - 1` |

Per-test kill report (the evidence that matters):

```
Counter > renders without crashing [line 11] (covered 2)     ← covered, killed 0
Counter > shows the initial count [line 15] (killed 1)
calculateDiscount > gives a discount for big orders [line 12] (killed 4)
calculateDiscount > gives none for small orders [line 16] (killed 1)
calculateDiscount > tautology placeholder [line 20] (covered 0)
calculateDiscount > calls the code but asserts nothing [line 24] (covered 7)  ← covered 7, killed 0
```

A test can cover a mutant and still not kill it. Coverage of a mutant is
not the same as checking it.

## Trap found while building this fixture

The Vite scaffold installs **TypeScript 7.0.2**. Stryker 10.1.1 crashes on
it: `TypeError: ts.parseConfigFileTextToJson is not a function`
(TSConfigPreprocessor). Fix applied and verified: `npm install -D
typescript@~5.9.3`. Pin TypeScript 5.9.x in any project that runs Stryker 10
until Stryker ships TypeScript 7 support.

Two more setup traps, both verified live and fixed in the fixture:
- `@testing-library/jest-dom` v6 with `globals: false`: the bare import
  fails with `ReferenceError: expect is not defined`. The fixture imports
  `@testing-library/jest-dom/vitest`.
- With `globals: false`, Testing Library's auto-cleanup never registers, so
  render output leaks between tests (`getByText` finds duplicates). The
  fixture registers `afterEach(() => cleanup())` explicitly in
  `src/setupTests.ts`.
- `--reporter=basic` is not a valid reporter in Vitest 5.1.2 (startup error).
  The fixture uses the default reporter.
