# Test generation report

Fill this in for every file (or feature) the skill generates tests for.
One report per file keeps the verdict traceable. Copy this template; do not
delete sections — write "n/a (reason)" instead.

## File under test

- **File:** `src/…`
- **Framework:** Pest / PHPUnit / Vitest / flutter_test
- **Mode:** T-generate / T-first / T-gap / T-audit
- **Date:** YYYY-MM-DD

## Step 0 (config read)

- Framework + version (from the manifest):
- Runner + invocation:
- Test layout + naming:
- Assertion library + matchers in use:
- Existing coverage / mutation config + ratchet baseline:
- Test database / environment:

## Tests generated

| # | Test name | Behaviour (one line) | Assertions | Verdict |
|---|---|---|---|---|
| 1 | | | | PASS / REVIEW / BLOCK |
| 2 | | | | |

## Case-list coverage (G-04)

| Category | Applies? | Test # | Notes |
|---|---|---|---|
| Happy path | | | |
| Boundary | | | |
| Invalid input | | | |
| Error path | | | |
| State | | | |
| Auth | | | |

## Gate results

| Gate | Command | Result |
|---|---|---|
| Assertion count | `python3 scripts/assertion-count.py <test files>` | PASS / BLOCK — <n> tests, <n> assertions, <n> BLOCK |
| Execution | `<runner>` | exit <n> — <n> passed, <n> failed, <n> risky |
| Mutation | `<tool>` | MSI <n>%, covered MSI <n>% — <n> killed / <n> survived / <n> no coverage |

## Survivors (if any)

For each surviving / no-coverage mutant: the exact change, the line, and
what test (or assertion) would kill it. A survivor with no plan is a BLOCK.

| Mutant | Line | Change | Killed by |
|---|---|---|---|
| | | | |

## Verdict

- **File verdict:** GO / CONDITIONAL GO / NO-GO / Not Verified
- **Reason (one line):**
- **Follow-ups (if CONDITIONAL GO):**

## Evidence

Paste the raw output (or link the log file) for: the assertion-count run,
the test run, and the mutation run. A verdict without pasted evidence is
Not Verified.
