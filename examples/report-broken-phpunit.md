# Report — demo-app-phpunit-broken (PHPUnit 12.5.33 / Infection 0.35.12)

- **Verdict: NO-GO** (Gate 1 BLOCK, Gate 2 BLOCK, Gate 3 BLOCKED at the initial run)
- **Run:** 30 Nov 2026, PHP 8.3.6, Xdebug 3.2.0
- **Setup:** minimal composer project, no Pest installed — the project
  Infection actually runs against.

## What was generated (the stub)

`src/Discount.php` (namespace `Acme`) — same behaviour as the Laravel demo.
`tests/DiscountTest.php` — classic PHPUnit: loose `assertGreaterThan(0, …)`,
no boundary test at exactly 100, one tautology (`assertTrue(true)`), one
assertion-less test.

## Gate 1 — assertion count

```
tests/DiscountTest.php — BLOCK (4 tests)
  PASS    line  13  1 assertion(s)  test_big_orders_get_a_discount
  PASS    line  18  1 assertion(s)  test_small_orders_get_none
  BLOCK   line  23  1 assertion(s)  test_tautology_placeholder [TAUTOLOGY]
  BLOCK   line  28  0 assertion(s)  test_calls_the_code_but_asserts_nothing
```

## Gate 2 — execution

```
./vendor/bin/phpunit
  OK, but there were issues!
  Tests: 4, Assertions: 3, Risky: 1.     exit 0
./vendor/bin/phpunit --fail-on-risky
  Tests: 4, Assertions: 3, Risky: 1.     exit 1  ← BLOCK
```

## Gate 3 — mutation (Infection 0.35.12)

```
XDEBUG_MODE=coverage php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0
  exit 1
  [ERROR] Project tests must be in a passing state before running Infection.
          Tests: 4, Assertions: 3, Risky: 1.
```

Infection generates its own PHPUnit config for the initial run with
`failOnRisky="true"` + `stopOnDefect="true"` + `executionOrder="defects,random"`,
so the risky assertion-less test **blocks mutation testing before any mutant
is created**. No MSI is produced. This is the no-stub rule working as
designed: fix the stub first, then mutate. See `report-fixed-phpunit.md`.
