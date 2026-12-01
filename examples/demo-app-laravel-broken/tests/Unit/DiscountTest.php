<?php

use App\Discount;

covers(Discount::class);

// STUB TESTS — deliberately weak. They pass, but they prove almost nothing:
// - the first test asserts only "> 0", so changing * to / still passes
// - no test uses exactly 100, so changing >= to > still passes
// - the third test is a tautology (asserts true)
// - the fourth test calls the code but asserts nothing (risky under --fail-on-risky)
test('big orders get a discount', function () {
    expect((new Discount)->calculate(150))->toBeGreaterThan(0);
});

test('small orders get none', function () {
    expect((new Discount)->calculate(50))->toBe(0.0);
});

test('tautology placeholder', function () {
    expect(true)->toBeTrue();
});

test('calls the code but asserts nothing', function () {
    (new Discount)->calculate(150);
});
