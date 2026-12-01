# Mutation-score ratchet record

One record per project (or per directory, if the project is large). The
ratchet is the only threshold this skill uses: there is no universal
"MSI ≥ 80". Measure first, break just below the current score, raise
slowly.

## Project

- **Project / directory:**
- **Tool:** pest --mutate / Infection / Stryker / manual-mutant
- **Score measured:** MSI (or mutation score) / covered MSI

## History

Newest first. One row per measurement.

| Date | MSI % | Covered MSI % | Break threshold | Mutants (killed / survived / no coverage) | Notes |
|---|---|---|---|---|---|
| YYYY-MM-DD | | | | / / | baseline — first measurement |
| YYYY-MM-DD | | | | / / | raised after <change> |

## Rules

1. The break threshold is always **just below the current measured score**
   (e.g. current 54% → break at 50%). The gate fails only if the score
   goes *down*.
2. Raise the threshold only after a change that adds tests and re-measures.
   Never raise it on a measurement you have not run.
3. A drop below the threshold is a **BLOCK** for the change that caused it.
4. A score at the threshold with survivors still open is a **REVIEW** —
   list the survivors in the test report.
5. If the tool changes (e.g. Pest → Infection after a migration), re-baseline:
   mutant counts are not comparable across tools.
