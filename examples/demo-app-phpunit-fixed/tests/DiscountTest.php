<?php

namespace Tests;

use Acme\Discount;
use PHPUnit\Framework\TestCase;

// MEANINGFUL TESTS — exact values, both boundaries of the >= 100 rule.
// Each surviving mutant from the broken run is killed by one assertion here:
// - >= → >  and 100 → 99 / 101 die on the exact-100 test (10.0)
// - * → /    and 0.1 → 1.1 die on the exact-value test (150 → 15.0)
class DiscountTest extends TestCase
{
    public function test_big_orders_get_a_ten_percent_discount(): void
    {
        $this->assertSame(15.0, (new Discount)->calculate(150));
    }

    public function test_orders_of_exactly_100_get_the_discount(): void
    {
        $this->assertSame(10.0, (new Discount)->calculate(100));
    }

    public function test_orders_just_below_the_threshold_get_none(): void
    {
        $this->assertSame(0.0, (new Discount)->calculate(99.99));
    }

    public function test_small_orders_get_none(): void
    {
        $this->assertSame(0.0, (new Discount)->calculate(50));
    }

    public function test_zero_total_gets_none(): void
    {
        $this->assertSame(0.0, (new Discount)->calculate(0));
    }
}
