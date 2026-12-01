# Generation patterns

How to write the tests themselves. The rules are G-01–G-08 (see SKILL.md);
this file is the worked examples.

## G-01 — Behaviour, not implementation

Test what the code *does*, not how it does it.

```php
// BAD — asserts the implementation detail (the cache key format)
expect($service->cacheKey(42))->toBe('discount:42');

// GOOD — asserts the behaviour (the second call does not hit the database)
$service->calculate(150);
DB::shouldReceive('query')->never();
$service->calculate(150);
```

If renaming a private method or changing a cache key breaks your test, the
test was testing the implementation.

## G-02 — One behaviour per test, straight-line AAA

Arrange → Act → Assert, in that order, no branching, no loop over cases
inside one test body. A failing test must name exactly one behaviour.

```php
// BAD — three behaviours, one failure message tells you nothing
test('discount works', function () {
    expect((new Discount)->calculate(150))->toBe(15.0);
    expect((new Discount)->calculate(100))->toBe(10.0);
    expect((new Discount)->calculate(50))->toBe(0.0);
});

// GOOD — one behaviour each; the name is the specification
test('big orders get a 10 percent discount', function () {
    expect((new Discount)->calculate(150))->toBe(15.0);
});

test('orders of exactly 100 get the discount (boundary)', function () {
    expect((new Discount)->calculate(100))->toBe(10.0);
});
```

Parametrisation is the exception, not a loophole: loop *around* `test()`
calls, not inside one test body. One generated test per case, so the
failure names the case:

```php
// Pest — one test per case
foreach ([[150, 15.0], [100, 10.0], [99.99, 0.0], [50, 0.0]] as [$total, $expected]) {
    test("total $total gives discount $expected", function () use ($total, $expected) {
        expect((new Discount)->calculate($total))->toBe($expected);
    });
}
```

```ts
// Vitest — test.each, one test per row
it.each([
  [150, 15],
  [100, 10],
  [99.99, 0],
  [50, 0],
])("total %s gives discount %s", (total, expected) => {
  expect(calculateDiscount(total)).toBe(expected);
});
```

```dart
// package:test — no test.each; loop around test() calls
void main() {
  group('discount boundaries', () {
    for (final (total, expected) in [(150.0, 15.0), (100.0, 10.0), (99.99, 0.0)]) {
      test('total $total gives $expected', () {
        expect(Discount().calculate(total), expected);
      });
    }
  });
}
```

## G-03 — Exact-value assertions

A loose assertion is a stub with better PR. Prefer the strictest matcher
the framework offers:

| Framework | Loose (avoid) | Exact (use) |
|---|---|---|
| Pest | `->toBeGreaterThan(0)` | `->toBe(15.0)` |
| PHPUnit | `assertGreaterThan(0, …)` | `assertSame(15.0, …)` |
| Vitest | `toBeGreaterThan(0)` | `toBe(15)` |
| Dart | `greaterThan(0)` | `equals(15.0)` / `15.0` |

Watch the type strictness: Pest `toBe()` is type-strict — `expect(0.0)->toBe(0)`
**fails** (float ≠ int). Match the type of the value under test, or use
`toEqual()` when the type genuinely does not matter. PHPUnit `assertSame`
is strict the same way; `assertEquals` is loose.

For floats, exact equality is correct only when the code computes exact
values (0.1 * 150 = 15.0 exactly in these demos — verified). When the code
does real floating-point arithmetic, assert a tolerance instead of
pretending the value is exact: `expect(abs($actual - 15.0))->toBeLessThan(0.001)`.

## G-04 — The case list (happy → boundary → invalid → error → state → auth)

For every function, walk the list and write the cases that apply. Skip a
category only by naming why it does not apply.

1. **Happy path** — the normal input, exact expected output.
2. **Boundary** — both sides of every comparison and every threshold.
   `>= 100` needs exactly 100 *and* 99.99. An off-by-one mutant (`>=` → `>`)
   survives unless the exact-boundary test exists — verified live in all
   three mutation runs.
3. **Invalid input** — null, empty string, negative, wrong type. What does
   the code do: throw, return a default, coerce?
4. **Error path** — the dependency fails (HTTP 500, DB down). The code
   must surface the error, not swallow it.
5. **State** — call it twice, call it in a different order. The second call
   must behave the same as the first (or the state change must be asserted).
6. **Auth / authorisation** — the unauthenticated and unauthorised caller
   get the rejection, not the data. Never generate a test that asserts an
   admin-only path with a guest user and calls it a pass.

## G-05 — Data via factories / builders, never inline literals in every test

```php
// BAD — the same hand-built array in twelve tests; a schema change breaks all
test('…', function () {
    $order = ['total' => 150, 'currency' => 'USD', 'items' => [...]];
});

// GOOD — a factory, one place to change
test('…', function () {
    $order = OrderFactory::withTotal(150)->create();
});
```

Vitest: a small builder function or `factory` helper in the test file.
Dart: a `setUp` that builds the object under test, or a named constructor
on the fixture class. The point is the same: the *behaviour under test* is
the only thing that varies between tests.

## G-06 — Mocks only at true boundaries

Mock the HTTP client, the payment gateway, the clock, the filesystem — the
places where the code touches the outside world. Do not mock the class
under test, its collaborators in the same module, or a pure function.

```php
// GOOD — the boundary is the HTTP client
$client = Mockery::mock(Client::class);
$client->shouldReceive('get')->once()->andReturn(new Response(200, [], $json));
```

```dart
// GOOD — the boundary is the HTTP client (Mockito, as the docs teach)
when(client.get(any)).thenAnswer((_) async => http.Response('{"id": 1}', 200));
```

A test whose mocks outnumber its assertions is testing the mocks.

## G-07 — Every test has ≥ 1 assertion (enforced)

This is not advice; it is the gate. `scripts/assertion-count.py` counts
`expect` / `assert*` / `verify` per test and BLOCKs any test with zero.
The runners will not catch this for you:

- Pest: an assertion-less test is **risky**, not failed — it passes unless
  you run `--fail-on-risky`.
- PHPUnit: same — risky, passes unless `--fail-on-risky`.
- Vitest: an assertion-less test **passes silently**. No built-in detection
  at all (verified live: the render-only and call-only tests passed).
- flutter_test: an assertion-less test **passes silently** (verified by
  reading the runner behaviour; execution Not Verified locally).

Run the gate in CI before the runner, not after it.

## G-08 — No placeholders as passing tests

A planned test is honest; a stub is not. Mark it so the runner says so:

```php
// Pest — skipped, reported as skipped, never green
test('refunds a partial order', function () {
    // …
})->skip('not implemented yet');
```

```ts
// Vitest — todo, reported as todo
it.todo('refunds a partial order');
```

```dart
// Dart — skip with a reason, reported as skipped
test('refunds a partial order', () {
  // …
}, skip: 'not implemented yet');
```

A `->skip()` / `it.todo` / `skip:` test is a **SKIPPED** verdict, not a
PASS. A test body that is empty, asserts `true`, or only calls the code is
a **BLOCK**. The difference is the whole skill.
