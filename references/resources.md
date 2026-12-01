# Resources

Primary sources the skill's claims are verified against. "Verified live"
means the page / package / command was actually opened or run on
30 Nov 2026 during the skill build; "verified" (research) means it was
opened during the research pass the same day. Anything else is marked
**not verified** — do not cite it as fact.

## Pest / PHPUnit

- Pest docs — https://pestphp.com/docs (installation, `expect()` API,
  `covers()`, `->skip()`, `--fail-on-risky`). Verified live 30 Nov 2026:
  `pest --mutate` requires a scope; `toBe()` is type-strict.
- Pest source, installed 4.7.8 — `PendingCalls/TestCall.php:239`:
  `skip(Closure|bool|string $conditionOrMessage = true, string $message = '')`.
  Verified live.
- pest-plugin-mutate — https://github.com/pestphp/pest-plugin-mutate.
  Verified live: `--mutate` registered only when the plugin is installed
  and Composer plugins are enabled (`COMPOSER_ALLOW_SUPERUSER=1` as root).
- PHPUnit 12.5 docs — https://phpunit.de (risky tests, `--fail-on-risky`,
  `assertSame` strictness). Verified (research).
- Infection 0.35.12 — https://github.com/infection/infection/releases/tag/0.35.12
  (PHAR downloaded and run live 30 Nov 2026). Docs:
  https://infection-php.com — `--test-framework` officially only
  `phpunit`, `phpspec`, `codeception`, `testo`; `--only-covered` removed in
  0.31.0. Verified (research + live run).
- Laravel 12.x docs — https://laravel.com/docs/12.x (testing, Pest
  installation). Verified (research). Fresh skeleton ships
  `phpunit/phpunit ^11.5` — verified live; Pest 4.7 needs PHPUnit `^12.5`.

## Vitest / Stryker

- Vitest 5.1.2 — https://vitest.dev (verified live: `npx vitest --version`
  → `vitest/5.1.2`). Docs: `globals`, `environment: "jsdom"`,
  `setupFiles`, `it.each`, `it.todo`. `coverage.thresholds` (not
  `coverageThresholds`). Verified (research).
- Testing Library — https://testing-library.com/docs/react-testing-library/intro
  (render, `screen.getByText`, `getByRole`, `userEvent.setup()`).
  Verified (research + live runs).
- @testing-library/jest-dom v6 — https://github.com/testing-library/jest-dom
  (verified live: bare import fails with `globals: false`; use
  `@testing-library/jest-dom/vitest`).
- StrykerJS 10.1.1 — https://stryker-mutator.io (verified live:
  `@stryker-mutator/core 10.1.1`, `@stryker-mutator/vitest-runner 10.1.1`,
  `npx stryker run`, per-test kill report). Stryker does not support Dart
  (verified, research).
- TypeScript 5.9.3 vs 7.0.2 — verified live: Vite scaffold installs TS 7.0.2;
  Stryker 10.1.1 crashes on it (`ts.parseConfigFileTextToJson is not a
  function`); pinning `typescript@~5.9.3` fixes it.

## Flutter / Dart

- Flutter testing overview — https://docs.flutter.dev/testing/overview
  (verified, research). Target versions: **Flutter 3.50 / Dart 3.14**.
- Unit testing cookbook — https://docs.flutter.dev/cookbook/testing/unit/introduction
  (Counter example, `test()` / `group()` / `expect()`). Verified.
- Widget testing cookbook — https://docs.flutter.dev/cookbook/testing/widget/introduction
  (`testWidgets`, `pumpWidget`, `pump`, `pumpAndSettle`, finders, matchers).
  Verified.
- Mocking cookbook — https://docs.flutter.dev/cookbook/testing/unit/mocking
  (**Mockito**, not Mocktail; `build_runner` codegen). Verified.
  There is **no** `docs.flutter.dev/testing/mocks` page — it 404s (verified).
- Integration testing — https://docs.flutter.dev/testing/integration-tests
  (`integration_test` package, `flutter test integration_test`). Verified.
- `package:test` API — https://pub.dev/documentation/test/latest
  (verified live 30 Nov 2026: `test(..., skip: 'reason')`, loop-around-`test()`
  parametrisation pattern; no `test.each` equivalent).
- Mocktail 1.0.5 — https://pub.dev/packages/mocktail (verified: published
  2026-04-10; `when` / `verify` / `verifyNever` / `registerFallbackValue`).
- `matchesGoldenFile` — https://api.flutter.dev/flutter/flutter_test/matchesGoldenFile.html
  (verified: `await expectLater`, pixel-exact, `flutter test --update-goldens`).
- flutter_tools `test.dart` source — flags verified: `--coverage`,
  `--coverage-path`, `--branch-coverage`, `--merge-coverage`, `--machine`,
  `--plain-name`, `--name`, `--update-goldens`, `--fail-fast`.
- **Not verified** (do not cite as fact): `flutter test` execution itself
  (no Flutter SDK in the validation environment); the exact contents of the
  default `test/widget_test.dart` from `flutter create`; whether
  `flutter test --coverage` includes files never imported by any test;
  `flutter drive` on web as the only supported integration runner.

## Mutation testing, general

- Stryker 10.0.0 measured example (research): files at 100% line coverage
  scoring MSI 0% / 81.82% / 66.67% — the evidence that coverage % is not a
  quality gate.
- Infection docs on MSI / covered MSI — https://infection-php.com/guide/usage.html
  (verified, research).
