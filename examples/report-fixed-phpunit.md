# Report — demo-app-phpunit-fixed (PHPUnit 12.5.33 / Infection 0.35.12)

- **Verdict: GO** (all three gates pass)
- **Run:** 30 Nov 2026, PHP 8.3.6, Xdebug 3.2.0
- **Harness:** `examples/run-test-gate.sh demo-app-phpunit-fixed` → exit 0
  (Infection PHAR downloaded on demand to `/tmp/ftg-work/infection.phar`)

## What was generated

Same `src/Discount.php` as the broken fixture. `tests/DiscountTest.php` with
exact values and both boundaries: 150 → 15.0, 100 → 10.0, 99.99 → 0.0,
50 → 0.0, 0 → 0.0.

## Gate 1 — assertion count

```
tests/DiscountTest.php — PASS (5 tests, 5 assertions)
```

## Gate 2 — execution

```
./vendor/bin/phpunit
  OK (5 tests, 5 assertions)     exit 0
```

## Gate 3 — mutation (Infection 0.35.12)

```
XDEBUG_MODE=coverage php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0
  exit 0
  Mutation Code Coverage: 100%
  Covered Code MSI:       100%
  6 mutations were generated:
  6 mutants were killed by Test Framework
```

Note: Infection generated **6 mutants** for the same function where Pest
generated **11** — different mutator sets, same conclusion (100%). Mutant
counts are not comparable across tools; the verdict is.
