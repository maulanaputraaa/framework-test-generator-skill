<?php

use App\Discount;

covers(Discount::class);

// MEANINGFUL TESTS — exact values, both boundaries of the >= 100 rule.
// Each surviving mutant from the broken run is killed by one assertion here:
// - >= → >  and 100 → 99 / 101 die on the exact-100 test (10.0)
// - * → /    and 0.1 → 1.1 die on the exact-value test (150 → 15.0)
test('big orders get a 10 percent discount', function () {
    expect((new Discount)->calculate(150))->toBe(15.0);
});

test('orders of exactly 100 get the discount (boundary)', function () {
    expect((new Discount)->calculate(100))->toBe(10.0);
});

test('orders just below the threshold get none (boundary)', function () {
    expect((new Discount)->calculate(99.99))->toBe(0.0);
});

test('small orders get none', function () {
    expect((new Discount)->calculate(50))->toBe(0.0);
});

test('a zero total gets none', function () {
    expect((new Discount)->calculate(0))->toBe(0.0);
});
