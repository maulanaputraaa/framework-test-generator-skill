# Report — demo-app-flutter-fixed (flutter_test, static only)

- **Verdict: CONDITIONAL GO** (Gate 1 PASS; Gates 2–3 **Not Verified** — no Flutter SDK)
- **Run:** 30 Nov 2026 (static analysis only; no `flutter test` run exists)

## What was generated

Same `lib/counter.dart` and `lib/main.dart` as the broken fixture.
`test/counter_test.dart` with exact values (0, 1, -1, increment-then-decrement
→ 0) and `test/widget_test.dart` with an initial-render test and a tap test
(`tester.tap(find.byKey(ValueKey('increment')))` + `tester.pump()`, asserting
`Count: 1` and `Count: 0` gone).

## Gate 1 — assertion count

```
test/counter_test.dart — PASS (4 tests, 4 assertions)
test/widget_test.dart — PASS (2 tests, 4 assertions)
```

## Gate 2 — execution

**Not Verified.** No Flutter/Dart SDK in the validation environment. The
Dart source was not compiled or run. The test code uses only API verified
from the official docs (`test`, `group`, `expect`, `testWidgets`,
`pumpWidget`, `pump`, `tap`, `find.text`, `find.byKey`, `findsOneWidget`,
`findsNothing` — see `references/flutter-test.md`), but API-correct is not
the same as executed.

## Gate 3 — mutation

**Not Verified.** See the broken report. The manual-mutant control
(`scripts/manual-mutant.py`) is the intended enforcement; run it with
`flutter test` once an SDK exists. Suggested mutants: `value++` → `value--`
(killed by the exact increment test), `onPressed` → no-op (killed by the
tap test).
