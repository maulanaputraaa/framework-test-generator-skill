# Comparison — which enforcer for which project

## Decision table

| Your project | Runner | Mutation tool | Assertion-count gate | Notes |
|---|---|---|---|---|
| Laravel + Pest | `./vendor/bin/pest` | `pest --mutate` | `assertion-count.py` | Never plain `phpunit` in a Pest project |
| Laravel / PHP + PHPUnit only | `./vendor/bin/phpunit` | Infection 0.35.12 | `assertion-count.py` | Infection blocks on risky tests before mutating |
| React / Vite + Vitest | `npx vitest run` | StrykerJS 10.1.1 | `assertion-count.py` | Pin TypeScript 5.9.x; TS 7 breaks Stryker 10.1.1 |
| Flutter / Dart | `flutter test` | **none** — manual-mutant.py | `assertion-count.py` | No mutation tool; manual mutants + assertion gate |

## Tool comparison

| | pest --mutate | Infection 0.35.12 | StrykerJS 10.1.1 | manual-mutant.py |
|---|---|---|---|---|
| Language | PHP (Pest) | PHP (PHPUnit) | JS/TS | any (hand-written mutants) |
| Mutants | auto-generated | auto-generated | auto-generated | hand-written, 2–5 per function |
| Coverage driver needed | yes (Xdebug/PCOV) | yes (Xdebug/PCOV) | no (uses test run) | no |
| Reports | console + `--min` gate | console + text log + MSI | console + HTML report | console + JSON |
| Score | mutation score % | MSI + covered MSI | mutation score % | killed / total |
| Speed on the demo | ~2 s (11 mutants) | ~1 s (6 mutants) | ~17 s (11 mutants) | ~2 s per mutant (test time) |
| What it cannot do | run on PHPUnit-only projects | run on Pest projects | run on Dart | scale beyond a handful of mutants |

## What mutation testing does not do

- It does not find missing features. A mutant changes existing code; it
  cannot tell you a behaviour was never implemented.
- It does not judge test *design*. A suite can kill every mutant and still
  be slow, brittle, or unreadable. The G-rules judge design; mutation
  judges assertion strength.
- It does not replace the assertion-count gate for the cheapest failure:
  a test with no assertion at all. Pest and PHPUnit call it *risky*;
  Vitest and flutter_test pass it silently. The gate catches it in
  milliseconds; mutation testing catches it only by accident (a mutant the
  test covers but does not kill).
- It is slow on large codebases. Run it on the files you changed, not the
  whole project, in day-to-day work. Full-project runs belong in CI on a
  schedule, with the ratchet as the gate.

## Cost / benefit in one paragraph

For a single function, mutation testing costs seconds and proves the tests
check the behaviour. For a whole project it costs minutes to hours and
proves the same thing at scale — which is why the ratchet exists: measure
once, break only on regression, raise slowly. The assertion-count gate
costs milliseconds and catches the most common stub (zero assertions)
before any runner starts. Use both: the gate on every run, mutation on
every change that touches behaviour.
