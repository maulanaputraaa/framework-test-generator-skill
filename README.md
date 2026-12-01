# framework-test-generator

Generate tests that actually check something — and prove it with execution
plus mutation testing. A test that passes without asserting anything is a
stub, and this skill treats it as a BLOCK, not a pass.

**Recommended price: $7** (final price is set by the seller at submit time).

## What it does

Four modes, one hard rule:

| Mode | What it does |
|---|---|
| **T-generate** (default) | Generate tests for the code you point at |
| **T-first** | RED first, then GREEN, then mutate |
| **T-gap** | Fill only the missing tests; leave the good ones alone |
| **T-audit** | Score the existing suite; rewrite nothing without approval |

**Hard rule (G-07):** every test must contain ≥ 1 assertion. Enforced by
`scripts/assertion-count.py`, not by trust. Pest and PHPUnit call an
assertion-less test *risky* (it passes unless you run `--fail-on-risky`);
Vitest and flutter_test pass it **silently** — verified live on the demo
fixtures.

**Hard rule (Step 0):** read the real config first (`composer.json` +
`phpunit.xml` + `tests/Pest.php`; `package.json` + `vitest.config.ts`;
`pubspec.yaml` + `test/` layout). Never assume the framework version, the
runner, or the assertion library.

## The enforcer per framework

| Project | Runner | Mutation tool |
|---|---|---|
| Laravel + Pest | `./vendor/bin/pest` | `pest --mutate` |
| PHPUnit-only | `./vendor/bin/phpunit` | Infection 0.35.12 |
| React / Vite + Vitest | `npx vitest run` | StrykerJS 10.1.1 |
| Flutter / Dart | `flutter test` | **none** — assertion-count gate + `scripts/manual-mutant.py` |

- **Pest and Infection are not interchangeable.** Infection's
  `--test-framework` officially supports only `phpunit`, `phpspec`,
  `codeception`, `testo` — the Pest adapter was removed in 0.29.13. Pest
  projects mutate with `pest --mutate`; Infection needs a PHPUnit-only
  project. Plain `./vendor/bin/phpunit` in a Pest project fails (rc=255).
- **Coverage % is never a quality gate.** Measured: files at 100% line
  coverage scored MSI 0% / 81.82% / 66.67% under Stryker. Use coverage to
  find untested code; use mutation (or the assertion-count gate) to judge
  the tests.
- **No absolute MSI threshold.** The ratchet: measure first, set the break
  threshold just below the current score, raise it slowly. See
  `templates/ratchet-record.md`.

## Layout

```
SKILL.md                    the skill (read this first)
README.md                   this file
LICENSE                     MIT
references/
  step-0.md                 read the real config first (hard rule + verified traps)
  pest-phpunit.md           Pest 4 / PHPUnit 12 commands, API, traps
  vitest.md                 Vitest 5 commands, API, traps
  flutter-test.md           flutter_test commands, API, Mockito vs Mocktail
  mutation.md               how mutation testing works, the ratchet, per-tool runs
  patterns.md               G-01–G-08 worked examples
  comparison.md             which enforcer for which project
  resources.md              primary sources, verified vs not verified
templates/
  test-report.md            per-file report (verdict + pasted evidence)
  ratchet-record.md         mutation-score ratchet history
scripts/
  assertion-count.py        per-test assertion counter (PHP / JS-TS / Dart)
  manual-mutant.py          one-mutant-at-a-time negative control
examples/
  demo-app-laravel-broken/  Pest stub tests (mutation 54.55%)
  demo-app-laravel-fixed/   Pest meaningful tests (mutation 100.00%)
  demo-app-phpunit-broken/  PHPUnit stub tests (Infection blocked at initial run)
  demo-app-phpunit-fixed/   PHPUnit meaningful tests (MSI 100%, covered MSI 100%)
  demo-app-react-broken/    Vitest stub tests (Stryker 54.55%)
  demo-app-react-fixed/     Vitest meaningful tests (Stryker 100.00%)
  demo-app-flutter-broken/  flutter_test stub tests (static only)
  demo-app-flutter-fixed/   flutter_test meaningful tests (static only)
  run-test-gate.sh          the three-gate harness (assertion count + execution + mutation)
  report-broken-*.md        per-fixture reports with real harness output
  report-fixed-*.md
  validation-log.md         every run, every number, every correction
evals/
  evals.json                7 evals (prompt + expected outcome)
```

All eight demo fixtures test the same canonical subject —
`Discount::calculate`: 10% when total ≥ 100, else 0 — so the broken/fixed
contrast is comparable across frameworks.

## Validation (run live 30 Nov 2026)

| Fixture | Execution | Mutation |
|---|---|---|
| Laravel broken | pest: 2 risky, 7 passed; `--fail-on-risky` exit 1 | **54.55%** (5 untested / 6 tested) |
| Laravel fixed | pest: 11 passed; `--fail-on-risky` exit 0 | **100.00%** (11 tested) |
| PHPUnit broken | phpunit: 4 tests, 1 risky; `--fail-on-risky` exit 1 | **BLOCKED** — Infection refuses to run on a failing/risky suite |
| PHPUnit fixed | phpunit: OK (5 tests, 5 assertions) | **MSI 100%, covered MSI 100%** (6/6 killed) |
| React broken | vitest: 6 passed (stubs pass silently) | **54.55%** (6 killed / 3 survived / 2 NoCoverage) |
| React fixed | vitest: 8 passed | **100.00%** (11/11 killed) |
| Flutter broken | not run | not run — assertion gate BLOCKs (tautology + 0 assertions) |
| Flutter fixed | not run | not run — assertion gate PASSes |

`examples/run-test-gate.sh` reproduces the verdicts: broken Laravel →
NO-GO (exit 1), fixed Laravel → GO (exit 0). Full numbers, per-test kill
reports and the corrections found while building are in
`examples/validation-log.md`.

## Not validated locally

- **`flutter test` execution.** No Flutter/Dart SDK exists in the
  validation environment. All Flutter claims rest on the official docs.
  The Flutter demos are static-only and labelled Not Verified in their
  reports. `mutate4dart` / `dart_mutant` (0.x) were never installed or run.
- **Pest v5 / PHPUnit 13 / Laravel 13.x.** The demos run Pest 4.7.8 /
  PHPUnit 12.5.33 / Laravel 12.74.0. The newer majors are the documented
  current versions, not the validated ones. (Vitest 5.1.2 *is* Vitest v5.)
- Stryker with Vitest coverage enabled; Infection with a ratchet above 0.
- The exact contents of the default `test/widget_test.dart` from
  `flutter create`; whether `flutter test --coverage` includes files never
  imported by any test; `flutter drive` on web.

## Setup (demos)

Each demo is a normal project; install its dependencies before running the
gate:

```bash
# Laravel (Pest): needs composer remove phpunit/phpunit first on a fresh
# skeleton — see references/step-0.md for why
cd examples/demo-app-laravel-fixed
COMPOSER_ALLOW_SUPERUSER=1 composer install
./vendor/bin/pest

# PHPUnit-only (Infection): the PHAR is downloaded on demand by the gate
cd examples/demo-app-phpunit-fixed
COMPOSER_ALLOW_SUPERUSER=1 composer install
./vendor/bin/phpunit

# React: TypeScript is pinned to 5.9.x — Stryker 10.1.1 crashes on TS 7
cd examples/demo-app-react-fixed
npm install
npx vitest run
npx stryker run
```

`vendor/` and `node_modules/` are not shipped in the skill package; the
gate installs them on demand.
