# Report — demo-app-flutter-broken (flutter_test, static only)

- **Verdict: NO-GO** (Gate 1 BLOCK; Gates 2–3 **Not Verified** — no Flutter SDK)
- **Run:** 30 Nov 2026 (static analysis only; no `flutter test` run exists)

## What was generated (the stub)

`lib/counter.dart` — the docs cookbook `Counter` (`value`, `increment()`,
`decrement()`). `lib/main.dart` — `MyApp` / `CounterPage` with an Increment
`FloatingActionButton` (key `ValueKey('increment')`).
`test/counter_test.dart` (loose `greaterThan(0)`, one tautology
`expect(true, isTrue)`, one assertion-less test) and `test/widget_test.dart`
(one pump-only assertion-less test, one initial-render-only test).

## Gate 1 — assertion count

```
test/counter_test.dart — BLOCK (3 tests)
  PASS    line  12  1 assertion(s)  value goes up after increment
  BLOCK   line  18  1 assertion(s)  tautology placeholder [TAUTOLOGY]
  BLOCK   line  22  0 assertion(s)  calls the code but asserts nothing
test/widget_test.dart — BLOCK (2 tests)
  BLOCK   line  11  0 assertion(s)  Counter renders without crashing
  PASS    line  15  1 assertion(s)  Counter shows the initial count
```

## Gate 2 — execution

**Not Verified.** No Flutter/Dart SDK exists in the validation environment
(`flutter: command not found`, no SDK under `/opt` or `~/flutter`). The
tests were never executed. `flutter test` is documented in
`references/flutter-test.md` from the official docs, but the docs are not
a run.

## Gate 3 — mutation

**Not Verified.** Stryker does not support Dart; `mutate4dart` /
`dart_mutant` (0.x) were not run. The intended control is
`scripts/manual-mutant.py` with `flutter test` as the command — the script
itself was validated live against the Laravel fixtures (fixed: 2/2 killed;
broken: 0/2 survived; files restored byte-for-byte), but the Flutter
execution of it was never run.

Suggested manual mutants for this fixture (to run once an SDK exists):
`value++` → `value--` in `lib/counter.dart`; `onPressed` → no-op in
`lib/main.dart`. Both should be killed by the fixed fixture's tests.
