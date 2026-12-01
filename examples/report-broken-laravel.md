# Report — demo-app-laravel-broken (Pest 4.7.8 / Laravel 12.74.0)

- **Verdict: NO-GO** (Gate 1 BLOCK, Gate 2 BLOCK, Gate 3 score 54.55%)
- **Run:** 30 Nov 2026, PHP 8.3.6, Xdebug 3.2.0, `COMPOSER_ALLOW_SUPERUSER=1`
- **Harness:** `examples/run-test-gate.sh demo-app-laravel-broken` → exit 1

## What was generated (the stub)

`app/Discount.php` — `calculate(float $total): float`: 10% when `$total >= 100`,
else 0.0. `tests/Unit/DiscountTest.php` (Pest) + `tests/Unit/DiscountPhpUnitTest.php`
(classic PHPUnit, also run by Pest) + skeleton `tests/Feature/ExampleTest.php`.

Broken tests: loose `toBeGreaterThan(0)` / `assertGreaterThan`, no boundary
test at exactly 100, one tautology (`expect(true)->toBeTrue()` /
`assertTrue(true)`), one assertion-less test.

## Gate 1 — assertion count

```
tests/Unit/DiscountTest.php — BLOCK (4 tests)
  PASS    line  12  1 assertion(s)  big orders get a discount
  PASS    line  16  1 assertion(s)  small orders get none
  BLOCK   line  20  1 assertion(s)  tautology placeholder [TAUTOLOGY]
  BLOCK   line  24  0 assertion(s)  calls the code but asserts nothing
tests/Unit/DiscountPhpUnitTest.php — BLOCK (4 tests)
  PASS    line  13  1 assertion(s)  test_big_orders_get_a_discount
  PASS    line  18  1 assertion(s)  test_small_orders_get_none
  BLOCK   line  23  1 assertion(s)  test_tautology_placeholder [TAUTOLOGY]
  BLOCK   line  28  0 assertion(s)  test_calls_the_code_but_asserts_nothing
```

## Gate 2 — execution

```
./vendor/bin/pest
  Tests:    2 risky, 7 passed (7 assertions)     exit 0
./vendor/bin/pest --fail-on-risky
  Tests:    2 risky, 7 passed (7 assertions)     exit 1  ← BLOCK
```

The suite is green without `--fail-on-risky`. The two risky tests are the
assertion-less ones (one Pest, one classic PHPUnit). Without the flag, the
stub ships.

## Gate 3 — mutation

```
XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0
  Mutations: 5 untested, 6 tested
  Score:     54.55%
  Duration:  1.94s
```

Survivors (all in `app/Discount.php`):

| Line | Mutant | Why it survived |
|---|---|---|
| 12 | `GreaterOrEqualToGreater` (`>=` → `>`) | no test uses exactly 100 |
| 12 | `DecrementInteger` (100 → 99) | no boundary test |
| 12 | `IncrementInteger` (100 → 101) | no boundary test |
| 13 | `MultiplicationToDivision` (`*` → `/`) | loose `> 0` assertion |
| 13 | `IncrementFloat` (0.1 → 1.1) | loose `> 0` assertion |

## What the fixed fixture changes

Exact values (`toBe(15.0)`), both boundaries (100 → 10.0, 99.99 → 0.0),
tautology and assertion-less tests removed. See `report-fixed-laravel.md`:
11 passed, `--fail-on-risky` exit 0, mutation 100.00% (11 tested).
