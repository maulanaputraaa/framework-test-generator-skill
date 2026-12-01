<?php

namespace Tests\Feature;

// use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

// The Laravel skeleton's default smoke test, kept as shipped: it proves the
// application boots and the default route responds. Classic PHPUnit form;
// Pest executes it (see tests/Unit/DiscountPhpUnitTest.php).
class ExampleTest extends TestCase
{
    /**
     * A basic test example.
     */
    public function test_the_application_returns_a_successful_response(): void
    {
        $response = $this->get('/');

        $response->assertStatus(200);
    }
}
