<?php

namespace Tests;

use Acme\Discount;
use PHPUnit\Framework\TestCase;

// STUB TESTS — deliberately weak (same behaviour as the Pest broken fixture):
// loose "> 0" assertion, no boundary case at exactly 100, one tautology,
// one test that calls the code but asserts nothing (risky under --fail-on-risky).
class DiscountTest extends TestCase
{
    public function test_big_orders_get_a_discount(): void
    {
        $this->assertGreaterThan(0, (new Discount)->calculate(150));
    }

    public function test_small_orders_get_none(): void
    {
        $this->assertSame(0.0, (new Discount)->calculate(50));
    }

    public function test_tautology_placeholder(): void
    {
        $this->assertTrue(true);
    }

    public function test_calls_the_code_but_asserts_nothing(): void
    {
        (new Discount)->calculate(150);
    }
}
