# Pest + PHPUnit (Laravel)

Target versions: **Pest v4 / PHPUnit 12 / Laravel 12** (PHP 8.3) and **Pest v5 / PHPUnit 13 / Laravel 13.x** (PHP 8.4+).
Rule: Laravel 12 + PHP 8.3 → Pest 4 / PHPUnit 12. Laravel 13 + PHP 8.4 → Pest 5 / PHPUnit 13.
Do not mix Pest 5 commands (`--tia`, `--agent`, `--evals`) into a Pest 4 project. [verified — pestphp.com/docs, laravel.com/docs/12.x/testing, 30 Nov 2026]

> **Install trap, verified live 30 Nov 2026:** a fresh Laravel 12 skeleton ships `phpunit/phpunit ^11.5` in `require-dev`, and Pest 4.7 requires PHPUnit `^12.5` — a plain `composer require pestphp/pest --dev` **fails** with a version conflict. The documented fix (pestphp.com/docs) is to remove PHPUnit first, then require Pest:
>
> ```bash
> composer remove phpunit/phpunit --dev
> composer require pestphp/pest --dev --with-all-dependencies
> ./vendor/bin/pest --init   # creates tests/Pest.php
> ```
>
> **Plugin trap, verified live 30 Nov 2026:** Pest plugins (including `pest-plugin-mutate`) register through a Composer plugin (`pestphp/pest-plugin`) on the `post-autoload-dump` event, which writes `vendor/pest-plugins.json`. If you run Composer as root without `COMPOSER_ALLOW_SUPERUSER=1`, Composer **disables plugins for safety** and the file is never written — `./vendor/bin/pest --mutate` then fails with `Unknown option "--mutate"`. Fix: `COMPOSER_ALLOW_SUPERUSER=1 composer dump-autoload` (or run Composer as a non-root user).

## Commands

| Command | Notes |
|---|---|
| `php artisan test` | Laravel's runner; any Pest/PHPUnit argument may be passed, e.g. `php artisan test --testsuite=Feature --stop-on-failure`. [verified] |
| `./vendor/bin/pest` | Pest runner. [verified] |
| `./vendor/bin/phpunit` | PHPUnit runner. **In a Pest project, plain `./vendor/bin/phpunit` fails** with `Please run [./vendor/bin/pest] instead` as soon as any Pest test file (using `test()`, `covers()`, …) is loaded — verified live 30 Nov 2026. Run classic PHPUnit classes through `./vendor/bin/pest` (Pest executes them) or keep PHPUnit-only projects Pest-free. This is why Infection cannot run a Pest suite — see `references/mutation.md`. |
| `php artisan make:test UserTest` / `php artisan make:test UserTest --unit` | Scaffold a test. [verified] |
| `./vendor/bin/pest --init` | Creates `tests/Pest.php`. [verified] |
| `--filter <pattern>` | Partial, unanchored match; `ClassName::testMethodName`, `testMethodName#3`, `testMethodName@named set`. [verified] |
| `--testsuite`, `--group`, `--exclude-group`, `--list-tests`, `--list-suites`, `--list-groups` | [verified] |
| `--testdox` / `--testdox-html <file>` / `--testdox-text <file>` | [verified] |
| `--coverage`, `--coverage-html <dir>`, `--coverage-text`, `--coverage-clover <file>`, `--coverage-cobertura <file>`, `--coverage-php <file>`, `--coverage-xml <dir>`, `--coverage-cache`, `--path-coverage`, `--no-coverage` | Coverage needs a driver: PCOV or Xdebug (`xdebug.mode=coverage`). PCOV supports line coverage only; branch/path coverage needs Xdebug. [verified — docs.phpunit.de/en/12.5/code-coverage.html] |
| `php artisan test --coverage` / `php artisan test --coverage --min=80.3` | [verified] |
| `./vendor/bin/pest --coverage`, `--coverage --min=<value>`, `--coverage --exactly=<value>` | Search snippet only — re-verify from pestphp.com/docs/cli-api-reference before quoting. |
| `./vendor/bin/pest --mutate` | Pest's first-party mutation plugin. See `references/mutation.md`. Requires Xdebug 3.0+ or PCOV, and a scope: `covers()` / `mutates()` in the test file, or `--everything` / `--path=` / `--class=`. Without a scope it errors (verified live 30 Nov 2026). |

**`--parallel` is NOT a built-in PHPUnit flag.** [verified] Laravel 12.x docs: install `brianium/paratest` first, then `php artisan test --parallel` (optionally `--processes=4`). PHPUnit 12.5's own parallelism is `--process-isolation` (one process per test). Pest documents its own `--parallel` (`./vendor/bin/pest --parallel`, `--parallel --processes=10`, plus `--shard`) — whether Pest's `--parallel` itself requires `brianium/paratest` separately is **not verified**; check Pest's `composer.json` / optimizing-tests page in a real project before claiming either way. Never write "`--parallel` is built into PHPUnit".

## Test file structure

[verified — laravel.com/docs/12.x/testing] By default the `tests` directory contains `Feature` and `Unit`. Unit tests do not boot the Laravel application and cannot access the database or framework services. Feature tests may test a larger portion of the code, including a full HTTP request to a JSON endpoint. Generally, most tests should be feature tests. `Tests\TestCase` is `Illuminate\Foundation\Testing\TestCase`. `./vendor/bin/pest --init` creates `tests/Pest.php` at the root of the test suite. Pest configuration API (v3+, current in v5 docs): `pest()->extend(TestCase::class)->group('feature')->in('Feature')`. The older `uses()` API is still available in Pest 3 with no removal planned — whether it is still recommended in Pest 5 is **not verified**.

## Pest API

[verified — laravel.com/docs/12.x/testing; pestphp.com/docs/expectations; pestphp.com/docs/datasets]

```php
<?php
test('basic', function () {
    expect(true)->toBeTrue();
});

test('sum', function () {
    $value = sum(1, 2);
    expect($value)->toBe(3);
});

expect($value)->toBeInt()->toBe(3);
expect($value)->not->toBeString()->not->toBe(4);
```

`toBe()` = strict same type + value; for objects, same instance. `toEqual()` = loose value equality. Expectation list includes `toBe, toBeArray, toBeBetween, toBeEmpty, toBeTrue/Truthy, toBeFalse/Falsy, toBeGreaterThan(OrEqual), toBeLessThan(OrEqual), toContain, toHaveCount, toMatchArray, toEqual, toBeIn, toBeInstanceOf, toBeInt/String/Bool/…, toHaveKey/Keys, toThrow, toMatch, toBeEmail, toBeUrl, toBeUuid, toBeUlid` and more. Modifiers: `and(), each(), not, when(), unless()`.

**`toBe` is type-strict — verified live 30 Nov 2026:** `expect(0.0)->toBe(0)` fails (float `0.0` is not int `0`). Use `toBe(0.0)` for floats, or `toEqual(0)` for loose equality.

Datasets:

```php
it('has emails', function (string $email) {
    expect($email)->not->toBeEmpty();
})->with(['enunomaduro@gmail.com', 'other@example.com']);

// Named datasets, resolved after beforeEach (for factories needing a migrated DB)
dataset('users', [
    ['name' => 'Taylor', 'email' => 'taylor@laravel.com'],
    ['name' => 'Nuno', 'email' => 'enunomaduro@gmail.com'],
]);
it('has user data', function (string $email, string $name) {
    expect($email)->toContain('@');
})->with('users');

// Bound datasets (factories)
it('can generate the full name of a user', function (User $user) {
    expect($user->full_name)->toBe("{$user->first_name} {$user->last_name}");
})->with([
    fn () => User::factory()->create(['first_name' => 'Nuno', 'last_name' => 'Maduro']),
]);

// describe() with dataset; multiple ->with() = cartesian product; ->repeat(100)
```

Higher-order tests — search snippet only (pestphp.com/docs/higher-order-testing, page not opened):

```php
it('works')
    ->get('/')
    ->assertStatus(200);
```

Skipping — **verified live 30 Nov 2026** from the installed Pest 4.7 source (`PendingCalls/TestCall.php`):

```php
test('planned behaviour', function () {
    // ...
})->skip('not implemented yet');   // skip(Closure|bool|string $conditionOrMessage = true, string $message = '')
```

Also `->skipOnPhp()`, `->skipOnWindows()`, `->skipOnMac()`, `->skipOnLinux()`. Use `->skip('reason')` for planned tests (G-08) — never an empty passing body.

Feature test (HTTP) — [verified]:

```php
<?php
test('the application returns a successful response', function () {
    $response = $this->get('/');
    $response->assertStatus(200);
});

test('making an api request', function () {
    $response = $this->postJson('/api/user', ['name' => 'Sally']);
    $response->assertStatus(201)
        ->assertJson(['created' => true]);
});

test('an action that requires authentication', function () {
    $user = User::factory()->create();
    $response = $this->actingAs($user)
        ->withSession(['banned' => false])
        ->get('/');
});
```

`$this->get()` / `postJson()` do **not** issue a real HTTP request — the entire network request is simulated internally. One request per test is recommended. CSRF middleware is automatically disabled in tests.

PHPUnit form — [verified]:

```php
<?php
namespace Tests\Unit;
use PHPUnit\Framework\TestCase;
class ExampleTest extends TestCase
{
    public function test_basic_test(): void
    {
        $this->assertTrue(true);
    }
}
```

## Factories / seeds

[verified — laravel.com/docs/12.x/database-testing]

```php
test('models can be instantiated', function () {
    $user = User::factory()->create();
});

$this->seed();                                  // DatabaseSeeder
$this->seed(OrderStatusSeeder::class);           // specific seeder

// Auto-seed before each test via RefreshDatabase:
abstract class TestCase extends BaseTestCase
{
    protected $seed = true;            // runs DatabaseSeeder before each test
    // protected $seeder = OrderStatusSeeder::class;
}
```

Database assertions: `assertDatabaseCount('users', 5)`, `assertDatabaseEmpty('users')`, `assertDatabaseHas` / `assertDatabaseMissing`, `assertSoftDeleted($user)`, `assertModelExists($user)`, `$this->expectsDatabaseQueryCount(5)`.

| Trait | When to use |
|---|---|
| `RefreshDatabase` | Default. Does not re-migrate if the schema is up to date; runs each test in a transaction. [verified] |
| `DatabaseMigrations` / `DatabaseTruncation` | Totally reset the database; significantly slower than `RefreshDatabase`. [verified] |
| `LazilyRefreshDatabase` | Only migrates when the first query inside the test runs (lazy). Relevant when asserting query counts — migration queries can leak into `expectsDatabaseQueryCount`. **Not verified** from Laravel guide docs (API page exists; semantics from a secondary blog). Also `#[WithoutMigrationEvents]` **not verified**. |
| `DatabaseTransactions` | Wraps each test in a transaction without re-migrating. **Not verified** (secondary only). |

## Mocking in Laravel

Mockery via Pest — [verified — pestphp.com/docs/mocking] (`composer require mockery/mockery --dev`; "We recommend Mockery, but you are free to choose any other library"):

```php
use Mockery;

it('may buy a book', function () {
    $client = Mockery::mock(PaymentClient::class);
    $client->shouldReceive('post');
    $books = new BookRepository($client);
    $books->buy();
});

$client->shouldReceive('post')->with($firstArgument, Mockery::any());
$client->shouldReceive('post')->andReturn('post response');
$client->shouldReceive('post')->andReturn(1, 2); // sequence
$mock->shouldReceive('post')->once();
$mock->shouldReceive('delete')->atLeast()->times(3);
```

Laravel base test case — [verified — laravel.com/docs/12.x/mocking]:

```php
use Mockery\MockInterface;

$this->instance(
    Service::class,
    Mockery::mock(Service::class, function (MockInterface $mock) {
        $mock->expects('process');
    })
);

// Convenience wrapper (equivalent):
$mock = $this->mock(Service::class, function (MockInterface $mock) {
    $mock->expects('process');
});

// Partial mock — unmocked methods run normally:
$mock = $this->partialMock(Service::class, function (MockInterface $mock) {
    $mock->expects('process');
});

// Spy — assert after execution:
$spy = $this->spy(Service::class);
$spy->shouldHaveReceived('process');

// Facade mocking:
Cache::expects('get')->with('key')->andReturn('value');
Cache::spy();
Cache::shouldHaveReceived('put')->with('name', 'Taylor', 10);
```

Also verified on that page: do **not** mock the `Request` facade (pass input via `get`/`post` instead); do **not** mock `Config` (use `Config::set`). Time helpers: `$this->travel(5)->days()`, `$this->travelTo(…)`, `$this->travelBack()`, `$this->freezeTime(…)`.

`allows()` vs `expects()` (stub vs expectation) — search snippet only (docs.mockery.io): `allows()` = stub (returns a canned value, "we don't care how many times, or if at all, [it was] called"); `expects()` = verification (by default the method must be called once and once only). This is the primary-docs basis for the stub-vs-mock distinction.

**Facade fakes: NOT VERIFIED from an opened Laravel 12.x page.** The Laravel 12.x Mocking page's table of contents has **no** Bus/Event/Mail/Notification/Queue/Storage/HTTP Fake sections — only Introduction, Mocking Objects, Mocking Facades, Facade Spies, Interacting With Time. In older Laravel versions those fakes lived on the Mocking page; in 12.x they appear to have moved to per-facade docs pages, which were **not opened** (429). Secondary search results show the familiar signatures (`Http::fake()`, `Queue::fake()`, `Event::fake()`, `Mail::fake()`, `Storage::fake()`, `Notification::fake()`, `Bus::fake()` with their `assertSent`/`assertPushed`/`assertDispatched` companions) — **do not treat as primary-verified**; verify against laravel.com/docs/12.x (or 13.x) http-client / queues / mail / notifications / events pages before publishing. The one fake-adjacent claim **verified** from an opened 12.x page is `Exceptions::fake()` + `Exceptions::assertReported()` / `assertNotReported()` on the HTTP Tests page.

## What makes a test "stub" vs meaningful

[verified — docs.phpunit.de/en/12.5/textui.html] Progress characters: `.` pass, `F` failure, `E` error, `W` warning, **`R` = risky**, `D` deprecation, `I` incomplete, `S` skipped. Exit codes: 0 pass, 1 failure, 2 error; by default risky/warning/deprecation do **not** affect exit code.

[verified — search snippet only, primary domain, docs.phpunit.de/en/12.5/risky-tests.html] By default, PHPUnit is strict about tests that do not test anything: tests that do not perform assertions and do not configure expectations on mock objects. Such tests are marked **risky** and "do not contribute to code coverage". Disable with `--do-not-report-useless-tests` or `beStrictAboutTestsThatDoNotTestAnything="false"` in XML (default `true`). A test attributed `DoesNotPerformAssertions` that *does* perform assertions is also risky; that check "is always active and cannot be disabled". `--strict-coverage` / `beStrictAboutCoverageMetadata="true"`: risky if the test executes code not listed in `Covers*`/`Uses*` attributes. `--disallow-test-output`: risky if the test prints output.

[verified — textui page] `--fail-on-risky` (and `--fail-on-warning`, `--fail-on-deprecation`, `--fail-on-notice`, `--fail-on-skipped`, `--fail-on-incomplete`, `--fail-on-empty-test-suite`, `--fail-on-all-issues`) makes risky tests fail the run; `--stop-on-risky` stops after the first risky test; XML counterparts `failOnRisky="true"`, `stopOnRisky="true"`.

The concrete, source-backed anti-stub rule for this skill:

```bash
./vendor/bin/phpunit --fail-on-risky
# or in phpunit.xml: failOnRisky="true" beStrictAboutTestsThatDoNotTestAnything="true"
```

**Verified live 30 Nov 2026** (Laravel 12.74, Pest 4.7, PHPUnit 12.5): a test body with zero assertions is flagged `RISKY` and `--fail-on-risky` exits 1; a suite with no risky tests exits 0. See `examples/validation-log.md`.

**Not verified:** any Pest/PHPUnit feature that detects "test only asserts `true`" (`expect(true)->toBeTrue()` / `$this->assertTrue(true)`) as stub — the docs' own basic example *is* exactly that, so a blanket "assert-true = stub" rule contradicts the official example. What the docs *do* detect is **zero assertions** (risky) and **unintentionally covered code** (`--strict-coverage`). A test that "never fails" (asserts a tautology, mocks the system under test, or asserts only on a fake) is a design smell, not a PHPUnit-detected category — no primary source defines it as such. Label that as guidance, not a docs rule. Mutation testing (`pest --mutate`) is the docs-backed way to catch tests that pass despite broken code — search snippet only from pestphp.com/docs/mutation-testing (v3): "If a test is still passing against a mutation, it means that the test is not covering that specific part of the code" — requires Xdebug 3.0+ or PCOV.
