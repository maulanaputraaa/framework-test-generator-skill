<?php

namespace Tests\Unit;

use App\Discount;
use PHPUnit\Framework\TestCase;

// Classic PHPUnit form of the same Discount behaviour.
// Pest executes classic PHPUnit classes too (verified live 30 Nov 2026:
// ./vendor/bin/pest runs this class). Plain ./vendor/bin/phpunit does NOT
// run in a Pest project — it fails with "Please run [./vendor/bin/pest]
// instead" as soon as a Pest test file is loaded. See references/mutation.md.
class DiscountPhpUnitTest extends TestCase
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
