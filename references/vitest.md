# Vitest + Testing Library (React)

Target versions: **Vitest v5** (Node ≥ 22.12, Vite ≥ 6.4), **@testing-library/react 16.x**, **user-event v14**, **React 19**.
[verified — vitest.dev/guide, testing-library.com docs, nextjs.org/docs/app/guides/testing/vitest, 30 Nov 2026]
Vitest 5.0.0 shipped 2026-09-03; 5.1.0 shipped 2026-11-02. Latest patch verified live via npm registry 30 Nov 2026: **5.1.2**. 4.x continues under dist-tag `V4`; 3.x ended at 3.2.7 (security backports only). Do not write Vitest 3.x as current.

## Commands

[verified — vitest.dev/guide/cli.html] Watch is the default in a dev/interactive terminal; `vitest` enters watch mode in development and run mode in CI (or a non-interactive terminal) automatically. `vitest watch` / `vitest dev` = same as bare `vitest`.

```bash
vitest run
npx vitest run
vitest --run        # --run is the flag form; equivalent to the `run` subcommand
vitest run --coverage
npx vitest --coverage.enabled --coverage.provider=istanbul
vitest foobar                    # file filter: substring of path, NOT regexp/glob
vitest basic/foo.test.ts:10      # since Vitest 3: filename + line number; full filename required
vitest utils.test.ts -t "handles empty input"
vitest -t "handles empty input"  # -t / --testNamePattern: regexp, matches full name
vitest --tags-filter=frontend    # tags (Vitest 4.1+)
vitest --reporter=dot
vitest --reporter=verbose
vitest --ui        # requires @vitest/ui; opens http://localhost:51204/__vitest__/
```

`package.json` convention: `{ "scripts": { "test": "vitest", "coverage": "vitest run --coverage" } }`. Default reporter is `default`; full list: `default, agent, minimal, blob, verbose, dot, json, tap, tap-flat, junit, tree, hanging-process, github-actions`. Dot-notation warning: "If you are using coverage options with dot notation, don't forget to specify `--coverage.enabled`. Do not provide a single `--coverage` option in that case." The `--ui` flag itself is verified from the CLI page; the UI guide page itself failed to open (429) — facts about it rest on primary-domain search snippets + the CLI page.

## Test-file structure & config

[verified — vitest.dev/guide, vitest.dev/config, nextjs.org/docs/app/guides/testing/vitest]

- File naming (default include): "By default, tests must contain `.test.` or `.spec.` in their file name." Default `test.include`: `['**/*.{test,spec}.?(c|m)[jt]s?(x)']`.
- Colocated vs `__tests__`: both allowed. Next.js Vitest guide: "The example above uses the common `__tests__` convention, but test files can also be colocated inside the `app` router." No primary source mandates one over the other — **do not encode a mandate in the skill**.
- Config resolution: "Vitest reads your `vite.config.*` by default… You can also create a dedicated `vitest.config.*` for test-specific settings." "Vitest looks for `vitest.config.{ts,mts,cts,js,mjs,cjs}` first and `vite.config.*` second… If you create `vitest.config.ts`, it will have the higher priority and will **override** the configuration from `vite.config.ts` — all options in your `vite.config` will be **ignored**." All Vitest options live under the `test:` property; import `defineConfig` from `vitest/config`.

| Option | Default | Verified fact |
|---|---|---|
| `test.environment` | `'node'` | "The default environment in Vitest is a Node.js environment… use `jsdom` or `happy-dom` for a web app." Per-file override: `/** @vitest-environment jsdom */` |
| `test.globals` | `false` | "By default, `vitest` does not provide global APIs for explicitness… pass `--globals` or add `globals: true`." TS: add `"vitest/globals"` to `tsconfig.json` `types`. |
| `test.setupFiles` | `[]` | "Paths to setup files… They will run before each *test file*." Distinct from `globalSetup` (once, main thread, before workers). |

**Globals consequence — verified:** "Note that some libraries, e.g., `@testing-library/react`, rely on globals being present to perform auto cleanup." With `globals: false` you must call `cleanup()` yourself in `afterEach` (RTL API page).

Canonical Vite + React config (assembled from verified pieces — Next.js guide + Vitest config docs):

```ts
// vitest.config.mts  (Next.js guide, verbatim structure)
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import tsconfigPaths from 'vite-tsconfig-paths'

export default defineConfig({
  plugins: [tsconfigPaths(), react()],
  test: {
    environment: 'jsdom',
  },
})
```

Setup file content — **verified (jest-dom's own docs, via search result)**: for Vitest the correct entry point is `import '@testing-library/jest-dom/vitest'` in the setup file (added to `setupFiles`). The plain `import '@testing-library/jest-dom'` is the Jest form. **Not verified by opening github.com/testing-library/jest-dom directly** — re-verify from the jest-dom README before publishing. The alternative `expect.extend(matchers)` form appears only in secondary sources — **not verified**.

Install (Next.js manual setup, **verified verbatim**):

```bash
# TypeScript
npm install -D vitest @vitejs/plugin-react jsdom @testing-library/react @testing-library/dom vite-tsconfig-paths
# JavaScript: same minus vite-tsconfig-paths
```

`@testing-library/dom` is a **peer dependency** of `@testing-library/react` v16 — install it explicitly.

**Vite docs on Vitest: not verified** — no dedicated `vite.dev` testing/Vitest guide was found in search. The correct primary claim is the inverse, verified from Vitest: Vitest *reuses* the Vite config/plugins/transformers. Do not cite a Vite testing page in the skill.

## Correct API

[verified — vitest.dev/guide, vitest.dev/guide/learn/matchers, testing-library.com docs]

```ts
import { describe, it, test, expect, vi, beforeEach, afterEach, beforeAll, afterAll } from 'vitest'
```

`describe` / `it` / `test` are aliases in the Jest-compatible API; `test('adds 1 + 2 to equal 3', () => { expect(sum(1, 2)).toBe(3) })` is the guide's own first example. `expect` provides Chai assertions by default plus Jest-compatible assertions on top of Chai; `toBe` = `Object.is` (primitives / same reference), `toEqual` = recursive structural equality, `toStrictEqual` stricter. Also verified: `expect.soft`, `.not`, `toBeDefined`/`toBeNull`/`toBeTruthy`/`toBeFalsy`, `toMatchSnapshot` (via `-u/--update`).

**DOM matchers — verified origin:** `toBeInTheDocument()`, `toHaveTextContent()`, `toBeDisabled()` are **NOT** Vitest built-ins and **NOT** RTL built-ins. They come from `@testing-library/jest-dom` — without the setup-file import, `toBeInTheDocument` does not exist. This is the single most common setup failure to encode in the skill.

RTL — [verified]:

```ts
import { render, screen, fireEvent, waitFor, cleanup, renderHook, act } from '@testing-library/react'
```

- `render(ui, options?)` — renders into a `div` appended to `document.body`; returns `{...queries, container, baseElement, debug, rerender, unmount, asFragment}`. Options include `wrapper` (providers).
- `screen` — queries bound to `document.body`. Preferred query order: `getByRole` / `getByLabelText` / `getByText` first; `getByTestId` is the "escape hatch".
- Query variants: `getBy*` (throws if absent), `queryBy*` (returns `null`), `findBy*` (= `getBy*` + `waitFor`, async, `await` required).
- `waitFor(callback, { timeout = 1000, interval = 50, … })` — retries until callback stops throwing; "Returning a falsy condition is not sufficient… the callback must throw."
- `fireEvent.click(el)` — "a lightweight wrapper around the browser's low-level `dispatchEvent` API". Use only when user-event cannot express the interaction.

user-event v14 — [verified] (testing-library.com/docs/user-event/intro): "We recommend invoking `userEvent.setup()` before the component is rendered… We discourage rendering or using any `userEvent` functions outside of the test itself." Direct `userEvent.click()` without `setup()` is v13-style, still supported in v14 but discouraged. **Every user-event call must be `await`ed; the test must be `async`.** user-event "simulates full *interactions*… factors in that the browser e.g. wouldn't let a user click a hidden element or type in a disabled text box" — vs `fireEvent` which dispatches *DOM events* only. Methods beyond `click` (`type`, `keyboard`, `tab`, `clear`, …) are **not verified** from the primary intro page — verify against the user-event API reference before the skill lists them.

Verified example — assembled only from verified snippets (RTL example-intro + user-event intro `setup()` pattern; component is illustrative, APIs are not invented):

```tsx
// Counter.tsx (illustrative component)
import { useState } from 'react'
export function Counter() {
  const [count, setCount] = useState(0)
  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => setCount(c => c + 1)}>Increment</button>
    </div>
  )
}

// Counter.test.tsx
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Counter } from './Counter'

describe('Counter', () => {
  it('increments count when button is clicked', async () => {
    const user = userEvent.setup()
    render(<Counter />)
    await user.click(screen.getByRole('button', { name: /increment/i }))
    expect(screen.getByText('Count: 1')).toBeInTheDocument()
  })
})
```

Also verified verbatim from RTL example-intro (async/fetch variant, MSW-based):

```jsx
test('loads and displays greeting', async () => {
  render(<Fetch url="/greeting" />)
  await userEvent.click(screen.getByText('Load Greeting'))
  await screen.findByRole('heading')
  expect(screen.getByRole('heading')).toHaveTextContent('hello there')
  expect(screen.getByRole('button')).toBeDisabled()
})
```

## Mocking

**`vi.mock` — [verified]** (vitest.dev/guide/mocking/modules.html):

```ts
import { vi } from 'vitest'

// factory form (recommended in current docs — note dynamic-import form)
vi.mock(import('./example.js'), () => ({
  answer: vi.fn(),
  variable: 'mock',
}))

// string-path form also works
vi.mock('./example.js', () => ({ answer: vi.fn() }))

// automock (no factory): loads __mocks__/example.js if present, else automocks every export
vi.mock(import('./example.js'))

// spy form (since 2.1): keep original implementation, track calls
vi.mock(import('./example.js'), { spy: true })

// partial mock, keep original for one export
vi.mock(import('./example.js'), async (importOriginal) => {
  const original = await importOriginal() // async — must be awaited
  return { answer: vi.fn(original.answer), variable: 'mock' }
})
```

Key verified rules: `vi.mock` is **hoisted** to the top of the file; it only works for `import`, not `require()`; variables referenced inside the factory must come from `vi.hoisted(() => ({…}))`; a factory that omits an export causes Vitest to throw when code accesses it; `vi.mock` can be called in a setup file to apply to every test file; `vi.mock` does **not** mock modules imported inside a setup file (cached by then).

**`vi.fn` / `vi.spyOn` — [verified]:**

```ts
const getApples = vi.fn(() => 0)
vi.mocked(getUser).mockReturnValue({ name: 'Alice' })
vi.mocked(getUser).mockResolvedValue(…) / mockRejectedValue(…)

import * as exampleObject from './example.js'
const spy = vi.spyOn(exampleObject, 'answer').mockReturnValue(0)
```

`vi.spyOn(object, method)` wraps an *existing* method (original still runs by default); `vi.fn()` creates a brand-new function. Both share `mockReturnValue` / `mockImplementation` / `mockClear` / `mockReset` / `mockRestore` semantics; **always clear/restore mocks between tests** (docs warning).

**Mocking `fetch` / APIs — MSW is still the recommended path — [verified]** (testing-library.com/docs/react-testing-library/example-intro): "We recommend using the Mock Service Worker (MSW) library to declaratively mock API communication in your tests instead of stubbing `window.fetch`, or relying on third-party adapters." Verified MSW v2 pattern from that page:

```ts
import { http, HttpResponse } from 'msw'
import { setupServer } from 'msw/node'

const server = setupServer(
  http.get('/greeting', () => HttpResponse.json({ greeting: 'hello there' })),
)
beforeAll(() => server.listen())
afterEach(() => server.resetHandlers())
afterAll(() => server.close())

test('handles server error', async () => {
  server.use(http.get('/greeting', () => new HttpResponse(null, { status: 500 })))
  // …
})
```

No alternative to MSW is recommended in the Vitest docs opened here; `vi.stubGlobal('fetch', vi.fn())` appears only in secondary sources — **not verified** from Vitest primary docs. Also verified from RTL example: "If your application uses `fetch()`… by default JSDOM does not include fetch. If you are using vitest as your test runner, it will be included for you."

**Mocking `next/router` / `next/navigation` — not verified from any primary source opened.** Neither Next.js Vitest guide nor Vitest mocking guide covers it. The `vi.mock('next/navigation', …)` pattern is secondary-only — do not put it in the skill as verified.

## Fake timers

[verified] — vitest.dev/guide/mocking/timers.html (verbatim example) + vitest.dev/api/vi.html (search snippet):

```ts
import { beforeEach, afterEach, describe, expect, it, vi } from 'vitest'

describe('delayed execution', () => {
  beforeEach(() => { vi.useFakeTimers() })
  afterEach(() => { vi.clearAllMocks() })

  it('should execute the function', () => {
    executeAfterTwoHours(mock)               // setTimeout(fn, 1000*60*60*2)
    vi.runAllTimers()
    expect(mock).toHaveBeenCalledTimes(1)
  })
  it('should not execute the function', () => {
    executeAfterTwoHours(mock)
    vi.advanceTimersByTime(2)                // 2ms < 2h → not called
    expect(mock).not.toHaveBeenCalled()
  })
  it('should execute every minute', () => {
    executeEveryMinute(mock)                 // setInterval(fn, 1000*60)
    vi.advanceTimersToNextTimer()
    expect(mock).toHaveBeenCalledTimes(1)
  })
})
```

| API | Meaning |
|---|---|
| `vi.useFakeTimers()` | Mock `setTimeout`/`setInterval` (and `Date`); based on `@sinonjs/fake-timers` |
| `vi.useRealTimers()` | Restore real timers |
| `vi.advanceTimersByTime(ms)` | Advance fake clock by ms; only timers due in that window fire |
| `vi.advanceTimersToNextTimer()` | Advance to the next pending timer only |
| `vi.advanceTimersToNextFrame()` | Advance by time needed for `requestAnimationFrame` callbacks |
| `vi.runAllTimers()` | Fire every initiated timer until queue empty; infinite interval throws after 10,000 tries (`fakeTimers.loopLimit`, default `10_000`) |
| `vi.runAllTimersAsync()` / `vi.runOnlyPendingTimers()` / `vi.runOnlyPendingTimersAsync()` | Async / pending-only variants |
| `vi.setSystemTime(date)` | Mock the clock without firing timers |
| `vi.setTimerTickMode(mode)` — 4.1.0+ | `'manual'` (default), `'nextTimerAsync'`, `'interval'` |
| `vi.clearAllTimers()` / `vi.getTimerCount()` | — |

When to use: "When we test code that involves timeouts or intervals, instead of having our tests wait it out or timeout, we can speed up our tests by using 'fake' timers." `vi.waitFor` / `vi.waitUntil` and `expect.poll` advance timers while they retry — so `waitFor` + fake timers interact; do not combine naively. Config: `test.fakeTimers` (`now`, `toFake`/`toNotFake`, `loopLimit`, `shouldAdvanceTime` default `false`, `advanceTimeDelta` default `20`, `fakeNodeBuiltins` 5.1.0+).

**Cleanup rule for the skill:** always pair `useFakeTimers()` in `beforeEach` with a restore (`useRealTimers()` or equivalent) in `afterEach` — otherwise fake timers leak into other tests. The exact restore call in the *current* timers guide is `vi.clearAllMocks()` (which does **not** restore timers); the v2 guide used `vi.useRealTimers()` in `afterEach`. **Not verified** that `clearAllMocks` alone is sufficient — the skill should teach explicit `vi.useRealTimers()`.

## Coverage

[verified] — vitest.dev/guide/coverage.html; vitest.dev/config/coverage: "Vitest supports Native code coverage via `v8` and instrumented code coverage via `istanbul`." "By default, `v8` will be used." / config default `coverage.provider: 'v8'`. Install manually: `npm i -D @vitest/coverage-v8` or `npm i -D @vitest/coverage-istanbul` (Vitest prompts to install automatically otherwise).

| | v8 (default, recommended) | istanbul |
|---|---|---|
| How | Native V8 inspector/CDP, no pre-instrumentation | Transforms source to add counters |
| Pros | Faster, lower memory, no transpile step; since **v3.2.0** AST remapping gives Istanbul-identical accuracy | Works on any JS runtime (incl. Firefox/Bun), battle-tested since 2012 |
| Cons | Needs V8 runtime (Node/Deno/Chromium); does not work on Firefox/Bun/Cloudflare Workers; cannot limit collection to specific modules | Slower, higher memory, source transformed |

Config — [verified]:

```ts
// vitest.config.ts
import { defineConfig } from 'vitest/config'
export default defineConfig({
  test: {
    coverage: {
      provider: 'v8',              // or 'istanbul' | 'custom'
      enabled: true,               // default false; --coverage overrides
      include: ['src/**/*.{ts,tsx}'],
      exclude: ['**/utils/users.ts'],
      reporter: ['text', 'html', 'clover', 'json'],  // DEFAULT reporter list
      reportsDirectory: './coverage',                 // default './coverage'
      thresholds: { lines: 80, functions: 80, branches: 80, statements: 80 },
    },
  },
})
```

- Default `include`: only files imported during the test run. To include uncovered files, set `coverage.include` explicitly.
- CLI: `--coverage.include=<pattern>` / `--coverage.exclude=<path>` (repeatable), `--coverage.reporter=<name>`, `--coverage.reportsDirectory=<path>`, `--coverage.enabled` / `--coverage.enabled=false`.
- Reporters: default `['text', 'html', 'clover', 'json']` — so `lcov` is **not** in the default list; add it explicitly (`['lcov', { projectRoot: './src' }]`) if the skill needs an lcov file.
- Ignore hints: `/* istanbul ignore … */` / `/* v8 ignore … */` with `-- @preserve` (esbuild strips comments otherwise).

**⚠️ Terminology correction — verified:** the key `coverageThresholds` does **not** exist in current Vitest. The correct key is **`coverage.thresholds`** with sub-keys `lines` / `functions` / `branches` / `statements` (+ `perFile`, `autoUpdate`, `100`, per-glob-pattern thresholds). CLI: `--coverage.thresholds.lines=<number>` etc. Positive number = minimum % required; **negative number = max uncovered items allowed** (e.g. `lines: -10` = no more than 10 lines uncovered). `perFile: true` checks each file against the thresholds instead of the aggregate. No default thresholds are set (all unset = no gate).

## "Stub" vs meaningful tests — mostly not verified from primary docs

**What is verified:** Vitest has an explicit placeholder mechanism: `.todo` — "`.todo` marks a test as planned but not yet written. It shows up in the report as a reminder". Also `.skip` (shows in report) and `.only` (runs only that test/suite). A test that only renders without asserting is **not** flagged by any Vitest feature found in the primary docs opened.

**Not verified from primary docs (do not state as Vitest behaviour without a live run):** whether `test('x', () => {})` (empty body) or `test('x', () => { render(<Foo/>); })` (no `expect`) **passes** in current Vitest. Secondary sources (eslint-plugin-vitest rule docs, test-smell pages) state: "A test with no assertions still passes, giving a false-positive signal" and point to the lint rule `vitest/expect-expect` ("Require every Vitest test body to contain at least one `expect(...)` call") as the detector — Vitest itself has **no built-in** assertion-presence detection found in docs. The skill must therefore teach this as a **lint rule** (`@vitest/eslint-plugin`, `vitest/expect-expect`), not a Vitest runtime feature. Same for snapshot tests: `toMatchSnapshot()` / `toMatchInlineSnapshot()` exist and `-u/--update` updates snapshots — but **no primary source** was found stating Vitest warns on an empty/first-run snapshot. Coverage does not detect assertion-less tests: coverage counts *execution*, not *checking* (secondary argument; consistent with the verified coverage docs, which define coverage purely as which files/lines ran — but the inference itself is **not verified** from primary docs).

**Skill implication (verified-adjacent, safe to encode):** require ≥1 `expect` per test (enforce via `vitest/expect-expect` lint rule, not Vitest core); use `it.todo('…')` for genuine placeholders instead of an empty passing body; a render-only test is a stub — it only proves the component does not throw on mount.

**Verified live 30 Nov 2026** (Vitest 5.1.2, demo fixture in this skill): a test body with no `expect` **passes** (exit 0) — confirmed empirically, see `examples/validation-log.md`. That is why the lint rule / assertion-count check is the enforcement, not Vitest itself.

## Next.js: Jest vs Vitest (verified contrast)

| | Jest (next/jest) | Vitest |
|---|---|---|
| Install | `jest jest-environment-jsdom @testing-library/react @testing-library/dom @testing-library/jest-dom ts-node @types/jest` | `vitest @vitejs/plugin-react jsdom @testing-library/react @testing-library/dom vite-tsconfig-paths` |
| Config | `jest.config.ts` via `next/jest` (`createJestConfig`, `testEnvironment: 'jsdom'`, `coverageProvider: 'v8'`); `jest.setup.ts` via `setupFilesAfterEach` with `import '@testing-library/jest-dom'` | `vitest.config.mts` (`defineConfig` from `vitest/config`, `plugins: [tsconfigPaths(), react()]`, `test: { environment: 'jsdom' }`); setup via `test.setupFiles` with `import '@testing-library/jest-dom/vitest'` |
| Script | `"test": "jest"`, `"test:watch": "jest --watch"` | `"test": "vitest"` (watch by default) |
| Quickstart | `npx create-next-app@latest --example with-jest` | `npx create-next-app@latest --example with-vitest` |
| First test (both guides) | `__tests__/page.test.tsx`, `render(<Page/>)`, `screen.getByRole('heading', { level: 1, name: 'Home' })` — Jest version asserts `toBeInTheDocument()`; Vitest version asserts `toBeDefined()` | same file/component, same query |

[verified]: Next.js has **no bundled/default unit-test runner** — the docs publish parallel guides (Jest with first-party `next/jest` since Next 12; Vitest as manual setup). Neither guide calls its runner the default. The Vitest guide also warns: "Vitest currently does not support `async` Server Components… use E2E tests for `async` components" (same warning on the Jest guide).
