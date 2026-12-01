# Step 0 — Read the real config first (HARD RULE)

Before generating a single test, read the project's real configuration files
and test layout. Do not assume the framework, the test runner, the assertion
library, or the directory layout. Guessing produces tests that do not run —
or worse, tests that run against the wrong thing.

## What to read, per stack

### Laravel / Pest / PHPUnit

| File | What it tells you |
|---|---|
| `composer.json` | `pestphp/pest` present? Which major? `phpunit/phpunit` version? `laravel/framework` version? `require-dev` vs `require`? |
| `phpunit.xml` / `phpunit.xml.dist` | Test suites, `bootstrap`, `failOnRisky` / `failOnWarning` defaults, coverage `<source>` dirs |
| `tests/Pest.php` | Global `uses()`, `beforeEach`, `covers()` defaults — the file Pest loads for every test |
| `tests/TestCase.php` | Base class: `CreatesApplication`, `RefreshDatabase`? |
| `tests/Unit/` vs `tests/Feature/` | Where unit tests live vs HTTP tests |
| `infection.json5` / `infection.json` | Existing mutation config: source dirs, mutators, `minMsi` / `minCoveredMsi` |
| `.env.testing` / `phpunit.xml` `<php>` env | Database for tests: sqlite `:memory:`? A real DB? |

**Verified traps (live, 30 Nov 2026):**
- A fresh Laravel 12 skeleton ships `phpunit/phpunit ^11.5`; Pest 4.7 needs
  PHPUnit `^12.5`. Plain `composer require pestphp/pest` **fails** with a
  version conflict. Fix: `composer remove phpunit/phpunit --dev` first,
  then require Pest. (Pest 4.7.8 / PHPUnit 12.5.33 / Laravel 12.74.0.)
- Composer run as root disables plugins unless `COMPOSER_ALLOW_SUPERUSER=1`
  is set. Without it, `vendor/pest-plugins.json` is never written and
  `pest --mutate` fails with `Unknown option "--mutate"`. Fix:
  `COMPOSER_ALLOW_SUPERUSER=1 composer dump-autoload`.
- `pest --mutate` without a scope errors. Give it a scope: `covers()` in the
  test file, or `--everything`, `--path=`, `--class=`.
- `expect(0.0)->toBe(0)` **fails**: `toBe()` is type-strict (float ≠ int).
  Use `toBe(0.0)` or `toEqual(0)`.
- Plain `./vendor/bin/phpunit` in a Pest project fails with rc=255
  ("Please run [./vendor/bin/pest] instead") as soon as a Pest test file is
  loaded. Pest itself runs classic PHPUnit classes fine.

### React / Vite / Vitest

| File | What it tells you |
|---|---|
| `package.json` | `vitest` version, `test` script, `jsdom` vs `happy-dom` vs `node` env, `typescript` version |
| `vitest.config.ts` / `vite.config.ts` | `environment`, `globals`, `setupFiles`, `include`, `coverage` thresholds |
| `src/setupTests.ts` | jest-dom import, Testing Library cleanup registration |
| `tsconfig.json` | `strict`? `jsx: react-jsx`? |
| `stryker.config.mjs` / `.json` | Existing mutation config, thresholds |

**Verified traps (live, 30 Nov 2026):**
- `@testing-library/jest-dom` v6 with Vitest and `globals: false`: the bare
  `import "@testing-library/jest-dom"` fails with `ReferenceError: expect is
  not defined`. Use `import "@testing-library/jest-dom/vitest"` instead.
- With `globals: false`, Testing Library's automatic cleanup does **not**
  register (it needs a global `afterEach`), so render output leaks between
  tests and `getByText` finds duplicates. Fix: register it explicitly in
  the setup file — `afterEach(() => { cleanup(); })`.
- `--reporter=basic` is not a valid reporter name in Vitest 5.1.2 (startup
  error "Failed to load custom Reporter from basic"). Use the default
  reporter or `--reporter=verbose`.
- **Stryker 10.1.1 + TypeScript 7 is broken**: the current Vite scaffold
  installs TypeScript 7.0.2, whose API has no `ts.parseConfigFileTextToJson`,
  and Stryker's TSConfigPreprocessor crashes with
  `TypeError: ts.parseConfigFileTextToJson is not a function`. Fix: pin
  `typescript@~5.9.3` (verified: Stryker runs after the downgrade).
  Record this in the skill until Stryker ships TypeScript 7 support.

### Flutter / Dart

| File | What it tells you |
|---|---|
| `pubspec.yaml` | `flutter` / `dart` SDK constraint, `flutter_test` in `dev_dependencies`, `mockito` vs `mocktail` vs hand-written fakes, `build_runner` present? |
| `test/` layout | Files must end `_test.dart`; `testWidgets` vs `test` |
| `flutter_test_config.dart` | Global font loading for golden tests, custom comparators |
| `integration_test/` | Integration tests live here, not in `test/` |
| `analysis_options.yaml` | Lint rules the generated tests must satisfy |

**Verified traps (live, 30 Nov 2026):**
- There is **no** `docs.flutter.dev/testing/mocks` page (404). The real page
  is `docs.flutter.dev/cookbook/testing/unit/mocking`, and it teaches
  **Mockito** (codegen), not Mocktail. Do not attribute a Mocktail
  recommendation to the docs.
- Current docs cookbook pages import a `material_ui` package instead of
  `package:flutter/material.dart` — verify imports against a real
  `flutter create` project before copying docs code.
- Stryker does not support Dart. There is no mature Dart mutation tool
  (mutate4dart / dart_mutant are 0.x, trial-first only). The Flutter path
  uses the assertion-count gate + manual-mutant negative control instead.

## Step 0 checklist (run it, paste the answers into the test report)

1. Framework + major version (from the manifest, not from memory).
2. Test runner + how it is invoked (`./vendor/bin/pest`, `npx vitest run`,
   `flutter test`).
3. Test directory layout + naming convention (`_test.dart`, `*.test.ts`).
4. Assertion library + matchers in use (`expect()->toBe()`, `assertSame`,
   `expect(..., findsOneWidget)`).
5. Existing coverage / mutation config and thresholds (ratchet record, if any).
6. What the test database / environment is (sqlite memory? jsdom? real device?).
7. Anything that makes the suite special: `RefreshDatabase`, `fake timers`,
   `pumpAndSettle`, golden files.

If any answer is "I don't know", stop and find out. Generating tests on an
unknown setup is how you ship tests that never run.
