# Validation log — framework-test-generator skill

Every run below was executed live on 30 Nov 2026 in this VM. Nothing in
this log is claimed from documentation alone; docs-only claims are listed
under "Not validated locally".

## Environment

- PHP 8.3.6, composer 2.7.1 (apt), Xdebug 3.2.0 (apt), MariaDB 10.11.14
  (running, unused by the demos)
- Node 24.22.1, npm 10.9.4
- Python 3.12 (stdlib only for the skill scripts)
- No Dart / Flutter SDK anywhere in the VM
- A runtime restart during the build wiped `/tmp` and removed PHP/composer
  from the image; both were reinstalled via apt and the Laravel/PHPUnit
  demos were rebuilt inside `~/workspace/` (persistent). The numbers below
  are from the post-restart rebuild and reproduce the pre-restart numbers
  exactly.

## Versions verified live

| Tool | Version |
|---|---|
| Laravel skeleton | 12.74.0 |
| Pest | 4.7.8 (PHPUnit 12.5.33 underneath) |
| Infection | 0.35.12 (PHAR, 1,485,724 bytes) |
| Vitest | 5.1.2 |
| @stryker-mutator/core / vitest-runner | 10.1.1 / 10.1.1 |
| TypeScript (pinned for Stryker) | 5.9.3 (scaffold ships 7.0.2 — breaks Stryker) |
| @testing-library/react / jest-dom | installed via npm (jest-dom v6 behaviour verified) |

## Run log

### Laravel / Pest — broken (`demo-app-laravel-broken`)

| Command | Exit | Result |
|---|---|---|
| `./vendor/bin/pest` | 0 | 2 risky, 7 passed (7 assertions) |
| `./vendor/bin/pest --fail-on-risky` | 1 | 2 risky, 7 passed |
| `XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0` | 0 | **54.55%** — 5 untested, 6 tested, 1.94 s |
| `./vendor/bin/phpunit --testsuite=Unit` | 255 | "An error occurred inside PHPUnit" (Pest guard) |

Survivors: `>=`→`>`, 100→99, 100→101 (line 12); `*`→`/`, 0.1→1.1 (line 13).

### Laravel / Pest — fixed (`demo-app-laravel-fixed`)

| Command | Exit | Result |
|---|---|---|
| `./vendor/bin/pest` | 0 | 11 passed (11 assertions) |
| `./vendor/bin/pest --fail-on-risky` | 0 | 11 passed (11 assertions) |
| `XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0` | 0 | **100.00%** — 11 tested, 0 untested, 2.07 s |
| `./vendor/bin/phpunit --testsuite=Unit` | 255 | same Pest guard as above |

### PHPUnit-only — broken (`demo-app-phpunit-broken`)

| Command | Exit | Result |
|---|---|---|
| `./vendor/bin/phpunit` | 0 | "OK, but there were issues!" — 4 tests, 3 assertions, 1 risky |
| `./vendor/bin/phpunit --fail-on-risky` | 1 | same counts |
| `XDEBUG_MODE=coverage php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0` | 1 | **[ERROR] Project tests must be in a passing state before running Infection.** Blocked at the initial run (risky test vs Infection's generated `failOnRisky` + `stopOnDefect`) |

### PHPUnit-only — fixed (`demo-app-phpunit-fixed`)

| Command | Exit | Result |
|---|---|---|
| `./vendor/bin/phpunit` | 0 | OK (5 tests, 5 assertions) |
| `XDEBUG_MODE=coverage php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0` | 0 | **MSI 100%, covered MSI 100%** — 6 mutants generated, 6 killed |

### React / Vitest — broken (`demo-app-react-broken`)

| Command | Exit | Result |
|---|---|---|
| `npx vitest run` | 0 | 2 files passed, 6 tests passed — **including the 2 assertion-less tests** |
| `npx stryker run` | 0 | **54.55%** — 11 mutants: 6 killed, 3 survived, 2 NoCoverage, 17 s |

Stryker per-test: tautology "covered 0"; assertion-less discount test
"covered 7" killed 0; render-only Counter test "covered 2" killed 0.
Survivors: Counter `onClick` ArrowFunction, discount `>=`→`>`, discount
ArithmeticOperator. NoCoverage: Counter `setCount` ArrowFunction +
ArithmeticOperator.

### React / Vitest — fixed (`demo-app-react-fixed`)

| Command | Exit | Result |
|---|---|---|
| `npx vitest run` | 0 | 2 files passed, 8 tests passed |
| `npx stryker run` | 0 | **100.00%** — 11 mutants, all killed, 16 s |

Per-test: discount 150→15 killed 5; exact-100 killed 1; 99.99 killed 1;
Counter click killed 3; initial render killed 1.

### Flutter — broken + fixed (`demo-app-flutter-broken`, `demo-app-flutter-fixed`)

No execution. `flutter test` was never run (no SDK). Static gate only:

| File | assertion-count.py | Verdict |
|---|---|---|
| broken `test/counter_test.dart` | BLOCK (tautology + 0 assertions) | BLOCK |
| broken `test/widget_test.dart` | BLOCK (0 assertions, pump-only) | BLOCK |
| fixed `test/counter_test.dart` | PASS (4 tests, 4 assertions) | PASS |
| fixed `test/widget_test.dart` | PASS (2 tests, 4 assertions) | PASS |

### Scripts

| Script | Check | Result |
|---|---|---|
| `scripts/assertion-count.py` | `py_compile` | OK |
| `scripts/assertion-count.py` | all 8 demo test files (broken → BLOCK, fixed → PASS) | correct on all 8 |
| `scripts/assertion-count.py` | double-count fix for `->assert*` (PHPUnit classic) | fixed live: 1 assertion per `assertSame` |
| `scripts/manual-mutant.py` | `py_compile` | OK |
| `scripts/manual-mutant.py` | Laravel fixed, 2 mutants (`>=`→`>`, `*`→`/`), pest cmd | **2/2 KILLED**, exit 0, files restored |
| `scripts/manual-mutant.py` | Laravel broken, same 2 mutants | **0/2 SURVIVED**, exit 1, files restored |
| `examples/run-test-gate.sh` | `bash -n` | OK |
| `examples/run-test-gate.sh` | Laravel broken → NO-GO (exit 1), fixed → GO (exit 0) | correct |

### PHP lint

`php -l` on every `.php` fixture file (Discount sources + all test files):
0 errors. (Run during final verification — see below.)

## Corrections found against the research report while building

1. **Pest install on a fresh Laravel 12 skeleton** requires removing
   `phpunit/phpunit` first (skeleton ships `^11.5`; Pest 4.7 needs `^12.5`).
   Plain `composer require pestphp/pest` fails on a version conflict.
2. **Composer-as-root disables plugins** — without `COMPOSER_ALLOW_SUPERUSER=1`,
   `vendor/pest-plugins.json` is never written and `pest --mutate` is an
   unknown option. The report did not mention this.
3. **`pest --mutate` requires a scope** (`covers()` / `--everything` /
   `--path=` / `--class=`). Without one it errors, even `--mutate --help`.
4. **`toBe()` is type-strict on floats**: `expect(0.0)->toBe(0)` fails.
5. **Plain phpunit cannot run in a Pest project** (rc=255, Pest guard) —
   verified on both Laravel fixtures.
6. **Infection's initial run enforces `failOnRisky` + `stopOnDefect`**,
   so a stub (risky) test blocks mutation testing before it starts. The
   report described Infection's gating but not this specific block.
7. **Stryker 10.1.1 + TypeScript 7 is broken** (`ts.parseConfigFileTextToJson
   is not a function`). The current Vite scaffold installs TS 7.0.2. Pin
   `typescript@~5.9.3`. The report listed current versions but did not flag
   this incompatibility.
8. **jest-dom v6 + Vitest `globals: false`**: bare
   `import "@testing-library/jest-dom"` fails (`expect is not defined`); use
   `@testing-library/jest-dom/vitest`.
9. **Testing Library auto-cleanup needs a global `afterEach`**; with
   `globals: false` it never registers and render output leaks between
   tests. Register `afterEach(() => cleanup())` explicitly.
10. **`--reporter=basic` is not valid in Vitest 5.1.2** (startup error).
11. **Vitest has no `--fail-on-risky` equivalent** and no built-in
    assertion detection — the broken React fixture passes 6/6 silently.
    The report stated this in general terms; the run proves it.

## Not validated locally

- `flutter test` execution (no Flutter/Dart SDK in the VM). All Flutter
  claims rest on the official docs, not on a run. The Flutter demos are
  static-only and labelled Not Verified in their reports and in the README.
- `mutate4dart` / `dart_mutant` (0.x Dart mutation tools) — never installed
  or run; trial-first only.
- The exact contents of the default `test/widget_test.dart` from
  `flutter create` (only a secondary source states it).
- Whether `flutter test --coverage` includes files never imported by any test.
- `flutter drive` on web as the only supported integration runner (primary
  source fetch was cut off / 429).
- Pest v5 / PHPUnit 13 / Laravel 13.x / Vitest 5 on Node 22.12 — the demos
  run Pest 4.7.8 / PHPUnit 12.5.33 / Laravel 12.74.0 / Vitest 5.1.2 on
  Node 24.22.1. The newer majors are the documented current versions, not
  the validated ones. (Vitest 5.1.2 *is* Vitest v5; Pest v5 / PHPUnit 13 /
  Laravel 13.x were not installed.)
- Stryker on a project that uses Vitest coverage (`coverageAnalysis: "on"`).
- Infection on a project with `--min-msi` set to a ratchet value above 0
  (only `--min-msi=0` was run; the ratchet mechanism itself is documented,
  not executed).
