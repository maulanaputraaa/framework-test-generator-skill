# Mutation testing — the "no stub" enforcer

Mutation testing answers the one question coverage cannot: **do the tests
actually check anything?** It makes small, behaviour-changing edits
(mutants) to the source and runs the suite against each one. A test suite
that kills every mutant is a suite that would notice if the code broke.
A suite that lets mutants survive is a suite that passes out of habit.

## The three tools (and which project each belongs to)

| Tool | Project | Command | Verified live |
|---|---|---|---|
| `pest --mutate` (pest-plugin-mutate) | Laravel / Pest | `XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0` | 30 Nov 2026, Pest 4.7.8 |
| Infection 0.35.12 | PHPUnit-only (no Pest) | `php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0` | 30 Nov 2026 |
| StrykerJS 10.1.1 | Vitest (React/TS) | `npx stryker run` | 30 Nov 2026, Vitest 5.1.2 |

**The Pest / Infection split is absolute — do not mix them:**
- Pest projects use `pest --mutate`. Infection's `--test-framework` officially
  supports only `phpunit`, `phpspec`, `codeception`, `testo`. The Pest adapter
  was removed in Infection 0.29.13. Claiming Infection supports Pest is the
  single most common false statement about this stack.
- Infection projects use Infection. Plain `./vendor/bin/phpunit` in a Pest
  project fails (rc=255, "Please run [./vendor/bin/pest] instead"), so the
  Infection path needs a PHPUnit-only project — see
  `examples/demo-app-phpunit-broken/` and `examples/demo-app-phpunit-fixed/`.
- Stryker does not support Dart. The Flutter path has no mutation tool;
  see "Flutter: the manual-mutant negative control" below.

## What the demos prove (real runs, 30 Nov 2026)

Same canonical subject in every framework — `Discount::calculate`:
10% when total ≥ 100, else 0. Broken fixture: loose `> 0` assertion, no
boundary test at exactly 100, one tautology, one assertion-less test.
Fixed fixture: exact values, both boundaries.

| Fixture | Tool | Result |
|---|---|---|
| Laravel broken | `pest --mutate` | **54.55%** — 11 mutants, 5 untested, 6 tested |
| Laravel fixed | `pest --mutate` | **100.00%** — 11 tested, 0 untested |
| PHPUnit broken | Infection 0.35.12 | **BLOCKED at the initial run** — "Project tests must be in a passing state before running Infection" (the risky assertion-less test fails Infection's generated `failOnRisky` + `stopOnDefect` config). The stub must be fixed before mutation can even start |
| PHPUnit fixed | Infection 0.35.12 | **MSI 100%, covered MSI 100%** — 6 mutants generated, 6 killed |
| React broken | Stryker 10.1.1 | **54.55%** — 11 mutants: 6 killed, 3 survived, 2 NoCoverage |
| React fixed | Stryker 10.1.1 | **100.00%** — 11 mutants, all killed |

Two details worth keeping:
- Pest and Stryker both generated **11 mutants** for the same function and
  both scored the broken fixture at **54.55%**; Infection generated **6**
  (different mutator set, same conclusion). The number is not comparable
  across tools — the verdict is.
- Stryker's per-test report names the culprits precisely: the tautology test
  "covered 0" mutants; the assertion-less test "covered 7" but killed 0;
  the render-only test "covered 2" but killed 0. Coverage of a mutant is
  not the same as killing it.

## Reading a mutation report

- **Killed** — a test failed on the mutant. Good. This is the only outcome
  that proves an assertion checks the behaviour.
- **Survived** — no test failed. The behaviour the mutant changed is
  untested (or tested by a stub). Each survivor names the exact line and
  the exact change (e.g. `>=` → `>`, `*` → `/`, `100` → `101`). Fix the
  test, not the mutant.
- **NoCoverage** — no test even executed the mutated line. A coverage hole,
  not just an assertion hole.
- **TimedOut / Error** — the mutant made the code loop or crash the runner.
  Usually harmless; check it is not masking a real failure.
- **MSI (mutation score)** = killed / (total − ignored). **Covered MSI** =
  killed / covered mutants. Covered MSI is the assertion-quality gate:
  it ignores lines no test reaches and asks only "of the behaviour the
  tests execute, how much do they actually check?"

## The ratchet (no absolute threshold)

There is no universal "MSI ≥ 80" rule — no vendor recommends one, and a
fixed number punishes small codebases and rewards gaming. Instead:

1. Measure the current MSI and covered MSI on the existing suite. That is
   the baseline.
2. Set the break threshold **just below the current score** (e.g. current
   54% → break at 50%). The gate fails only if the score goes *down*.
3. Raise the threshold a little on every change that adds tests, until the
   team decides the score is good enough and freezes it.

Record the baseline and every change in `templates/ratchet-record.md`.
A drop below the ratchet is a BLOCK; a score at the ratchet with survivors
still open is a REVIEW with the survivors listed.

## Coverage is not a quality gate

Verified in the research (Stryker 10.0.0, measured): files at **100% line
coverage scored MSI 0%, 81.82% and 66.67%**. Coverage measures which lines
executed; mutation measures whether the assertions would notice a change.
Use coverage to find untested code. Use mutation (or the assertion-count
gate) to judge the tests. Never gate a merge on a coverage percentage.

## Running each tool

### Pest — `pest --mutate`

```bash
XDEBUG_MODE=coverage ./vendor/bin/pest --mutate --min=0
```

- Needs a coverage driver (Xdebug shown; PCOV also works) — mutation
  without coverage cannot tell which tests cover which mutant.
- Needs a scope: `covers(Discount::class)` in the test file, or
  `--everything`, `--path=app/`, `--class=Discount`.
- `--min=0` reports the real score instead of failing the run on a
  threshold you have not set yet. Set `--min` to the ratchet value once
  you have one.
- Run from the project root. `pest --mutate --help` alone errors with
  `InvalidOption` when no scope is configured — that is the scope error,
  not a broken install (verified live).

### Infection — PHPUnit-only

```bash
curl -sL -o infection.phar \
  https://github.com/infection/infection/releases/download/0.35.12/infection.phar
XDEBUG_MODE=coverage php infection.phar --threads=2 --min-msi=0 --min-covered-msi=0
```

- `infection.json5` in the project root: `"source": {"directories": ["src"]}`,
  `"mutators": {"@default": true}`.
- Infection generates its own PHPUnit config for the initial run with
  `failOnRisky="true"` + `stopOnDefect="true"` + `executionOrder="defects,random"`.
  A risky (assertion-less) test therefore **blocks the whole run before any
  mutant is created** — verified live on the broken fixture. This is the
  no-stub rule working as designed: fix the stub first.
- `--min-msi=0 --min-covered-msi=0` reports the real score. Set them to the
  ratchet values once you have them.
- Do **not** pass `--only-covered`: it was removed in Infection 0.31.0.
- Infection 0.35.12 needs a coverage driver for the initial run (Xdebug
  3.2.0 verified). Without one it cannot map tests to mutants.

### Stryker — Vitest

```bash
npx stryker run
```

- `stryker.config.mjs`: `testRunner: "vitest"`, `mutate: ["src/**/*.ts",
  "src/**/*.tsx"]`, `coverageAnalysis: "off"` unless you want Stryker to
  use Vitest coverage (it slows the run; the per-test kill report is the
  valuable part).
- `thresholds.break` is the ratchet: start at 0, raise it to just below the
  measured score.
- **TypeScript 7 breaks Stryker 10.1.1** (`ts.parseConfigFileTextToJson is
  not a function`). Pin `typescript@~5.9.3` until Stryker ships TS7 support
  (verified live, 30 Nov 2026 — the current Vite scaffold installs TS 7).

## Flutter: the manual-mutant negative control

No mutation tool runs for Dart in this skill's scope:

- Stryker does not support Dart.
- `mutate4dart` and `dart_mutant` are 0.x, unmaintained-adjacent, and were
  **not** run during validation. They are trial-first only: try one on a
  throwaway copy, report whether it runs at all, never promise it works.

The Flutter enforcement is two gates instead of one:

1. **Assertion-count gate** — `scripts/assertion-count.py`. Every test must
   contain ≥ 1 `expect` / `expectLater` / `verify`. A test with 0 is a BLOCK.
   Verified on the Flutter demos: the broken fixture BLOCKs (tautology +
   assertion-less + pump-only), the fixed fixture PASSes.
2. **Manual-mutant negative control** — `scripts/manual-mutant.py`. Pick the
   2–5 mutations that matter most for the function under test (flip a
   comparison, swap an operator, change a boundary constant), apply each one
   by hand, run `flutter test`, restore. A mutant the suite does not kill is
   a BLOCK for that file. Record the mutants and the outcome in the test
   report — the list is the evidence, not a score.

The script itself was validated live against the Laravel fixtures (fixed:
2/2 killed; broken: 0/2 survived; files restored byte-for-byte). The
Flutter *execution* of it is Not Verified — no Flutter SDK exists in the
validation environment (see `examples/validation-log.md`).
