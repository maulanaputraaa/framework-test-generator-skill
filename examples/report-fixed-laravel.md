# Report — demo-app-laravel-fixed (Pest 4.7.8 / Laravel 12.74.0)

- **Verdict: GO** (all three gates pass)
- **Run:** 30 Nov 2026, PHP 8.3.6, Xdebug 3.2.0
- **Harness:** `examples/run-test-gate.sh demo-app-laravel-fixed` → exit 0

## What was generated

Same `app/Discount.php` as the broken fixture. `tests/Unit/DiscountTest.php`
(Pest) + `tests/Unit/DiscountPhpUnitTest.php` (classic PHPUnit) with exact
values and both boundaries of the `>= 100` rule:

- 150 → 15.0 (exact 10%)
- 100 → 10.0 (boundary: the `>=` side)
- 99.99 → 0.0 (boundary: the `<` side)
- 50 → 0.0, 0 → 0.0

## Gate 1 — assertion count

```
tests/Unit/DiscountTest.php — PASS (5 tests, 5 assertions)
tests/Unit/DiscountPhpUnitTest.php — PASS (5 tests, 5 assertions)
tests/Feature/ExampleTest.php — PASS (1 test, 1 assertion)
```

## Gate 2 — execution

```
./vendor/bin/pest
  Tests:    11 passed (11 assertions)     exit 0
./vendor/bin/pest --fail-on-risky
  Tests:    11 passed (11 assertions)     exit 0
```

## Gate 3 — mutation

```
XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0
  Mutations: 11 tested
  Score:     100.00%
  Duration:  2.07s
```

Every mutant from the broken run is killed: `>=` → `>` and 100 → 99/101 die
on the exact-100 test; `*` → `/` and 0.1 → 1.1 die on the exact-value test.

## Trap re-verified on this fixture

Plain `./vendor/bin/phpunit --testsuite=Unit` fails with rc=255
("An error occurred inside PHPUnit" — Pest's "Please run [./vendor/bin/pest]
instead" guard). Never run plain phpunit in a Pest project.
