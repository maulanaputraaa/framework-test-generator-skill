---
name: framework-test-generator
description: Generate framework-native tests for Laravel (Pest/PHPUnit), React (Vitest + Testing Library) and Flutter (flutter_test) — then prove every test can fail: execution check + mutation check. No stub tests. Use when the user asks for tests for a feature, wants test-first development, wants to fill gaps in an existing suite, or asks whether their tests are any good.
---

# framework-test-generator

## Overview

This skill generates tests in the framework's own idiom — Pest or PHPUnit for Laravel, Vitest + React Testing Library for React, `flutter_test` for Flutter — and then **proves** every generated test can fail. A test that cannot fail is a stub, and a stub never ships: the skill runs the suite (execution check) and then mutates the code under test (mutation check). A surviving mutant is a bug report, not a statistic.

Four modes. Run only the mode the user asked for:

1. **T-generate** (default) — new feature or untested code; user names the target file or behaviour.
2. **T-first** — test-first: write the failing test first (RED must be shown), then implement, then GREEN, then mutation check.
3. **T-gap** — existing suite; find untested branches, error paths, and edge cases; generate only the missing tests; run + mutate.
4. **T-audit** — existing suite; run suite + coverage + mutation check on the existing tests only; report per test PASS / REVIEW / BLOCK; do not rewrite anything without approval.

## Hard rules

- **Step 0 first — read the real config, never assume it.** `composer.json` + `phpunit.xml` / `tests/Pest.php` (Pest or PHPUnit? which version?); `package.json` + `vitest.config.*` / `vite.config.*` (Vitest version, `environment`, `globals`, `setupFiles`, `coverage.thresholds`); `pubspec.yaml` + `test/` layout + `flutter_test_config.dart` (mockito or mocktail already in use? golden directory?). Copy the project's existing naming, imports, assertion style, and fixture pattern from its own test files. If no test config exists, scaffold the minimal one for that framework and say so in the report. See `references/step-0.md`.
- **Untested = "Not Verified", never "Passed".** If the runner cannot be executed in this environment (no PHP/Node/Flutter SDK, dependencies not installed), report "Not Verified" — never invent a green run. For a BLOCK rule, Not Verified caps the verdict at CONDITIONAL GO, and only with a written exception (scope / rationale / approver / expiry). Without one it is NO-GO.
- **No stub tests ship.** A generated test must (a) execute green, (b) contain ≥1 assertion, and (c) kill its mutant (or pass the manual-mutant negative control for Flutter). A test that fails any of these is BLOCK. See rules G-01–G-08 below.
- **Coverage % is not a quality gate.** Coverage answers "was this line executed?" — it says nothing about whether a test would notice if the line were wrong. Measured evidence: three small JS files at 100% line/branch/function coverage scored mutation scores of 0%, 81.82%, and 66.67% under Stryker 10.0.0; Infection's own docs example shows MSI 47% against ~67% code coverage. Never report a coverage number as proof that tests are good. The gate is the mutation score — and for Flutter, the manual-mutant result.
- **No universal MSI number.** Neither Infection nor Stryker publishes a recommended MSI target. Stryker's defaults (`high: 80`, `low: 60`) only colour the report; `break: null` means the build never fails. Use the **ratchet**: measure first, set the break threshold just below the current score, raise it over time. Covered MSI is the assertion-quality gate (it isolates weak assertions from untested code). Treat 80 as the green colour default, not a pass/fail law. See `references/mutation.md`.
- **Never modify production code to make a test pass** — except in T-first mode, where the implementation is the deliverable the user asked for. In T-generate / T-gap / T-audit, production code is read-only; if a test exposes a real bug, report it, do not silently fix the code under test.
- **Never weaken an assertion to make a test green.** If the assertion is right and the code is wrong, the code is the bug. If the assertion is wrong, rewrite the assertion and say why.
- **One fix at a time, smallest first.** Each surviving mutant gets its own fix (usually one exact-value assertion) and its own re-run. Do not rewrite the whole file because one mutant survived.

## When to Use

- The user asks for tests for a feature, a class, a component, or an endpoint.
- The user asks for test-first development (write the test before the code).
- The user asks to fill gaps in an existing suite, or to raise coverage on a specific file.
- The user asks whether their tests are any good, or why a passing suite still lets bugs through.
- The user asks for a mutation-testing run, a kill-rate gate, or CI enforcement for test quality.

## Generation rules — G-01 → G-08

| ID | Rule | What it means in practice |
|---|---|---|
| G-01 | Behaviour, not implementation | Drive the public surface (HTTP call, rendered output + role tree, public method / widget interaction); assert observable outcomes. No test on private methods, private state, or internal call counts — unless the call *is* the observable behaviour (outbound HTTP request, queued job, dispatched event). |
| G-02 | One behaviour per test, straight-line AAA | No `if` / `for` / `try` in a test body; variations via datasets / parametrisation (Pest `->with()`, Vitest `test.each`, Dart loop-around-`test()` — see `references/flutter-test.md` for the verified Dart form); each test sets up its own state; name = scenario + expectation. |
| G-03 | Exact-value assertions | Assert exact values (`toBe(10)`, `assertEquals(10, …)`, `expect(find.text('1'), findsOneWidget)`), never `> 0`, `assertIsFloat`, or "contains something". The discount example in `references/mutation.md` is the canonical failure: `toBeGreaterThan(0)` lets both mutants survive. |
| G-04 | Case list | Happy path → boundary values → invalid input → error paths → state transitions → authorisation/ownership where applicable. A file with only the happy path is reported as incomplete (REVIEW), not PASS. |
| G-05 | Data via factories / builders | Laravel factories + `RefreshDatabase`; React inline props / small factory functions in the test file; Flutter explicit widget parameters + `Fake` repositories. No hardcoded IDs, no hidden shared fixtures, no real network / DB / sleep in unit/widget tests (fakes + fake timers instead). |
| G-06 | Mocks only at true boundaries | HTTP APIs (MSW / `Http::fake`), time (fake timers), randomness, payment providers. Never mock the system under test; never mock an in-process collaborator just to make the test pass. `verify()` the mock interaction only when the call is the behaviour (G-01). |
| G-07 | ≥1 assertion per test (enforced, not advised) | PHPUnit `--fail-on-risky`; Vitest `vitest/expect-expect` lint rule; Flutter assertion-count gate (`scripts/assertion-count.py`, or `package:analyzer`). A test with zero `expect` / `assert` / `verify` is BLOCK. |
| G-08 | No placeholders as passing tests | Use `it.todo('…')` (Vitest), `->skip('reason')` (Pest), `test(..., skip: 'reason')` (Dart `package:test`) for planned tests. An empty passing body is BLOCK, not "todo". |

## Mode 1 — T-generate (default)

1. **Step 0.** Read the real config (see Hard rules). Record: framework + version, runner + version, test layout, existing style. If the runner cannot execute here, stop and report Not Verified.
2. **Map the behaviour.** Read the code under test; list its behaviours as observable outcomes (inputs → outputs / side effects). Write the case list (G-04) before writing any test.
3. **Generate.** One test per behaviour (G-02), exact-value assertions (G-03), factories/builders for data (G-05), mocks only at boundaries (G-06).
4. **Execute.** Run the generated tests until green. A red test is a finding, not a failure to hide: fix the test if the assertion is wrong, report the bug if the code is wrong.
5. **Mutate.** Run the mutation check for the framework (see "The 'no stub' enforcement" below). Fix every surviving mutant — usually by adding one exact-value or boundary assertion — and re-run until the gate passes.
6. **Report.** One row per test (see Output contract), then the decision block.

## Mode 2 — T-first

1. Write the failing test first, from the behaviour list — before any production code exists.
2. **Show RED.** Run the test and confirm it fails for the *right* reason (missing implementation / wrong behaviour), not a syntax error or a missing import. Record the failure output.
3. Implement the smallest production code that makes the test pass.
4. **Show GREEN.** Run the test again; record the passing output.
5. Mutate (same as T-generate step 5). A test written test-first still needs its mutant killed — RED→GREEN alone does not prove the test can fail on a *wrong* implementation.
6. Report. Superpowers-style discipline applies: code written before its failing test is deleted, not kept.

## Mode 3 — T-gap

1. Find the gaps: run the suite with coverage, then walk the uncovered branches and the covered-but-unasserted lines. The coverage report shows *where* tests do not run; the mutation report shows *where* tests do not check.
2. Generate only the missing tests (same rules as T-generate). Do not regenerate the existing suite.
3. Execute + mutate the new tests only (scope the mutation run to the changed files — see cost control below).
4. Report the gap list (before → after) with per-test rows for the new tests.

## Mode 4 — T-audit

1. Run the suite, the coverage report, and the mutation check on the **existing** tests only.
2. Score every test PASS / REVIEW / BLOCK (see Verdicts). Do not rewrite anything.
3. Report the ranked list: BLOCKs first (each is a stub that must not ship as "tested"), then REVIEWs, then the ratchet recommendation (current MSI / covered MSI, suggested `break` value).
4. If the user then asks for fixes, switch to T-gap for the BLOCK/REVIEW items.

## The "no stub" enforcement — execution + mutation, per framework

| Framework | Execution check (must pass) | Mutation check (must pass) | Threshold rule |
|---|---|---|---|
| Laravel **Pest** | `./vendor/bin/pest` (or `php artisan test`) green; `--fail-on-risky` on | `./vendor/bin/pest --mutate` (`pestphp/pest-plugin-mutate`; `--min=<n>`, `--covered-only`) | Ratchet: measure first, `break` just below current score; covered MSI is the assertion-quality gate |
| Laravel **PHPUnit** | `./vendor/bin/phpunit` green; `--fail-on-risky` on | Infection (`vendor/bin/infection` or PHAR; `--threads=auto`, `--min-msi`, `--min-covered-msi`; scope with `--git-diff-lines` for PRs) | Same ratchet; **do not** use `--test-framework=pest` in Infection — see the trap below |
| React **Vitest** | `vitest run` green; `vitest/expect-expect` lint on | StrykerJS (`npx stryker run`, `testRunner: 'vitest'`, runner ≥ 10.1.1 on Vitest 5; `thresholds.break` set) | Same ratchet; `break` is the only enforcing value (default `null` = never fails) |
| Flutter **flutter_test** | `flutter test` green; assertion-count gate on (≥1 `expect` / `expectLater` / `verify` per test) | **Manual-mutant negative control (primary):** flip one operator/literal per behaviour (`<`→`<=`, `+`→`-`, `true`→`false`, delete a `notifyListeners()` / repository call) and confirm the relevant test fails; restore. Optional, pinned, trial-first: `mutate4dart` (Flutter-aware, `--threshold`, `--diff-base`) or `dart_mutant` (Dart ≥ 3.11 required, no threshold by design) — run on changed files only, expect equivalent-mutant triage | No vendor number exists; for Flutter, report the manual-mutant result per behaviour (killed / survived) and do not claim an MSI from the 0.x tools without a trial run |

**Cost control (hard rule):** mutation runs are scoped, never full-suite by default — changed files/lines only (`--git-diff-lines`, `--mutate <glob>`, `--diff-base`), parallel (`--threads=auto`, Stryker `concurrency`), incremental where it exists (Stryker `incremental: true`; Infection has none). Full runs belong in nightly jobs. A mutation run that takes >30 minutes on a small project is a sign the scope is wrong, not that the tool is slow.

### The Pest + Infection trap — do not fall into it

Infection's `--test-framework` accepts only `phpunit`, `phpspec`, `codeception`, `testo`. **Pest is not listed** in the official docs, and an ADR that read the Infection 0.35 source states the Pest adapter was removed in 0.29.13 (PR #2047). Secondary sources contradict this. The skill's rule is therefore:

- Pest projects → `pest --mutate` (the first-party plugin). Never claim `--test-framework=pest` works in Infection until it is verified on a real Pest project.
- PHPUnit projects → Infection.
- Do not run Infection against a Pest suite and report its output as a Pest mutation score.

The demo fixtures prove both paths end to end: the Pest path in
`examples/demo-app-laravel-fixed/` (`pest --mutate` 100.00%) and the
PHPUnit path in the standalone `examples/demo-app-phpunit-fixed/` project
(Infection 0.35.12: MSI 100%, covered MSI 100%). The classic-PHPUnit class
`tests/Unit/DiscountPhpUnitTest.php` inside the Laravel app is run by Pest,
not by Infection — it exists to show Pest executes classic classes, not as
an Infection fixture. See `references/mutation.md` and
`examples/validation-log.md`.

### The Flutter fallback — manual-mutant negative control

There is no mature, Stryker-grade Dart mutation tool (verified 30 Nov 2026): `mutate4dart` and `dart_mutant` are both 0.x (2026), `mutation_test` is stale since 2023, and Stryker does not support Dart. So the primary Flutter enforcement is manual:

1. Pick one behaviour and its test.
2. Flip one operator/literal in the code under test (`<`→`<=`, `+`→`-`, `true`→`false`, delete a `notifyListeners()` or repository call).
3. Run the relevant test file. It **must fail**. If it passes, the test is a stub — fix the test, not the mutant.
4. Restore the code. Record killed / survived per behaviour.

`scripts/manual-mutant.py` automates steps 2–4 (apply flip → run command → restore → report). The 0.x tools are an optional, pinned, trial-first gate: run `mutate4dart --dry-run` on one file first; adopt only if it runs clean on the project's SDK, and expect equivalent-mutant triage. Never present a 0.x tool's score as established.

## Verdicts — per test and per file

| Verdict | Meaning | When |
|---|---|---|
| **PASS** | Test is meaningful | Green execution + ≥1 assertion + mutant killed (or manual-mutant killed for Flutter) + covers its case list |
| **REVIEW** | Test exists but is weak | Green but: only happy path (G-04 incomplete); assertion is loose (`> 0`, `assertIsFloat`, `toBeDefined` alone); golden-only without behavioural assertions; mock asserted but output not asserted |
| **BLOCK** | Test must not ship | Fails execution; zero assertions (`--fail-on-risky` / `expect-expect` / assertion-count); mutant survived and no fix was applied; test passes only because it mocks the system under test; empty body / placeholder passing as green; test cannot be made to fail by any hand-flip |
| **Not Verified** | Not a pass | Runner could not be executed; mutation tool could not run (e.g. Dart tool incompatible with the project's SDK); coverage data unavailable. Never report as PASS. |

**Overall verdict:** any BLOCK = **NO-GO** (the suite is not shippable as "tested"); all PASS with zero REVIEW = **GO**; PASS + REVIEWs = **CONDITIONAL GO** with the REVIEW list attached and an owner per item. Untested code is reported as "Not Verified", never as "covered".

## Output contract

One row per test, then a decision block. Use `templates/test-report.md`.

```
Test file:line | Behaviour | Cases (happy/boundary/error) | Execution (exit code, time) | Mutation (tool, mutant, killed/survived) | Verdict
```

Decision block:

```
Overall: GO / CONDITIONAL GO / NO-GO
Unresolved blockers: <list>
Required checks not verified: <list>
Approved exceptions (scope / rationale / approver / expiry): <list>
Ratchet: current MSI ___ / covered MSI ___ → suggested break ___
```

GO means every test passed with evidence and no exception is open. CONDITIONAL GO means no test failed, and every REVIEW and Not Verified item has a named owner, a scope limit, and a deadline, and (for Not Verified BLOCK items) an approved exception. NO-GO means any BLOCK failed, or a Not Verified BLOCK item has no approved exception.

## Default rules (decision rules)

- **A test that cannot fail is not a test.** The mutation check (or the manual-mutant control for Flutter) is the proof, not the green run. A green suite with surviving mutants is a REVIEW at best, a BLOCK if the mutant is in critical logic.
- **A surviving mutant is a bug report, not a statistic.** Report *which* mutant survived, *where*, and *what assertion would kill it* — usually one exact-value or boundary assertion. (Real-world precedent: a Vue library at 99% line coverage ran Stryker for ~1.5 h and found 2 real bugs.)
- **The test is code, not a comment.** An assertion that exists only as a comment, a skipped test, or a `todo` does not count as coverage of a behaviour.
- **Fix the test first, then the code — never the other way round.** If a generated test fails on correct code, the test's assertion is wrong; rewrite it and say why. If it fails on wrong code, the code is the bug; report it.
- **Mocking the system under test is not testing.** A test whose only assertions are on a mock's calls, with the real code never exercised, is BLOCK.
- **Golden tests prove pixels, not behaviour.** A golden test alone (Flutter `matchesGoldenFile`) is REVIEW; pair it with behavioural assertions for PASS.
- **Scope the mutation run.** Changed files/lines only by default; full runs are nightly jobs. A slow mutation run means the scope is wrong.

## What this skill must NOT claim

- Do not claim Infection supports Pest (`--test-framework=pest`) — unresolved conflict; Pest uses `pest --mutate`, Infection is for PHPUnit suites.
- Do not claim coverage % proves test quality — cite the measured evidence instead (100% coverage files scoring MSI 0% / 81.82% / 66.67%).
- Do not claim a universal MSI ≥ 80 rule — it is community convention, not a vendor recommendation.
- Do not claim Mocktail is the Flutter docs' recommendation — the docs teach Mockito (codegen); Mocktail is the community default, not a docs recommendation.
- Do not claim `--parallel` is built into PHPUnit (it needs `brianium/paratest`; Pest has its own `--parallel`), or that `coverageThresholds` exists in Vitest (the key is `coverage.thresholds`), or that `--only-covered` exists in Infection (removed in 0.31.0; the replacement is `--with-uncovered`), or that Stryker supports Dart, or that `docs.flutter.dev/testing/mocks` exists (it 404s; the real page is `/cookbook/testing/unit/mocking`).
- Do not claim any example "passes" until it has been run in a real project. The demo fixtures in `examples/` are the proof — see `examples/validation-log.md`.

## Out of scope for v1

E2E / browser tests (Playwright, Cypress), contract tests, performance/load tests, snapshot-only suites, and CI pipeline setup beyond the ratchet gate values. Those are recorded as Not Verified, and the checklist is handed to a human.

## File map

Read the detail file for the topic — do not repeat its contents here.

| Topic | File |
|---|---|
| Step 0: reading the real config per framework | `references/step-0.md` |
| Pest + PHPUnit (Laravel): commands, API, factories, mocking, `--fail-on-risky` | `references/pest-phpunit.md` |
| Vitest + Testing Library (React): commands, config, RTL, mocking, timers, coverage | `references/vitest.md` |
| flutter_test (Flutter): commands, structure, widget API, mocking, goldens, coverage | `references/flutter-test.md` |
| Mutation testing: Infection, StrykerJS, Dart tools, MSI vs coverage, ratchet, cost | `references/mutation.md` |
| Test-generation patterns: behaviour, AAA, case list, data, when not to generate | `references/patterns.md` |
| Competitor comparison (what this skill adds) | `references/comparison.md` |
| Official documentation, checklists, tools | `references/resources.md` |
| Broken demo apps (stub tests; mutation survives) + their reports | `examples/demo-app-*-broken/` + `examples/report-broken-*.md` |
| Fixed demo apps (meaningful tests; mutants killed) + their reports | `examples/demo-app-*-fixed/` + `examples/report-fixed-*.md` |
| Validation log — every harness run, with real numbers | `examples/validation-log.md` |
| Assertion-count checker (≥1 expect/assert/verify per test) | `scripts/assertion-count.py` |
| Manual-mutant helper (flip → run → restore → report) | `scripts/manual-mutant.py` |
| Test-gate harness (assertion count + execution + mutation) | `examples/run-test-gate.sh` |
| Test report template | `templates/test-report.md` |
| Ratchet record template (current MSI → suggested break) | `templates/ratchet-record.md` |

## Validation status

The harness in `examples/run-test-gate.sh` **has been run against all eight demo fixtures (30 Nov 2026)**: the four broken fixtures fail with the expected BLOCKs (stub tests, surviving mutants — Flutter broken fails the assertion-count gate), the three fixed PHP/JS fixtures pass the gate with 100% mutation scores, and the fixed Flutter fixture is CONDITIONAL GO (assertion gate passes; execution + mutation Not Verified — no SDK). `pest --mutate` (Pest 4.7 / PHPUnit 12.5, Laravel 12.74, PHP 8.3, Xdebug 3.2), Infection 0.35.12 (PHAR, Xdebug coverage driver), and StrykerJS 10.1.1 with the Vitest runner on Vitest 5.1.2 were run for real; see `README.md` and `examples/validation-log.md` for the exact numbers. **Not validated locally:** the Flutter execution path — no Flutter/Dart SDK was available on this machine, so `flutter test` was never run and the Flutter fixtures are validated statically only (assertion-count gate + manual-mutant helper applied to source text, no execution). The Pest 5 / PHPUnit 13 / Laravel 13.x path (PHP 8.4+) was not run — the machine has PHP 8.3, so the Laravel fixtures target Pest 4 / PHPUnit 12 / Laravel 12. Details: `README.md`.
