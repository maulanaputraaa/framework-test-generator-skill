<?php

namespace Tests\Unit;

use App\Discount;
use PHPUnit\Framework\TestCase;

// Classic PHPUnit form of the same Discount behaviour — the Infection path.
// Pest executes classic PHPUnit classes too. Plain ./vendor/bin/phpunit does
// NOT run in a Pest project — it fails with "Please run [./vendor/bin/pest]
// instead" as soon as a Pest test file is loaded. The standalone
// PHPUnit-only demo (examples/demo-app-phpunit-fixed) is the project
// Infection actually runs against. See references/mutation.md.
class DiscountPhpUnitTest extends TestCase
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
