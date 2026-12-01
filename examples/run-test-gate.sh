#!/usr/bin/env bash
# run-test-gate.sh — the three-gate harness for the framework-test-generator demos.
#
# Gate 1: assertion count (scripts/assertion-count.py) — every test >= 1 assertion.
# Gate 2: execution — the framework runner. Must exit 0.
# Gate 3: mutation — pest --mutate / Infection / Stryker. Score reported; the
#         ratchet (templates/ratchet-record.md) decides pass/fail. This script
#         reports the score and fails only on a BLOCK (a surviving mutant is
#         reported, not hidden); set BREAK_SCORE to enforce a ratchet value.
#
# Usage (from the skill root or from examples/):
#   examples/run-test-gate.sh examples/demo-app-laravel-fixed
#   examples/run-test-gate.sh demo-app-react-broken
#   BREAK_SCORE=50 examples/run-test-gate.sh demo-app-phpunit-fixed
#
# Exit code: 0 = GO (all gates pass), 1 = NO-GO (any gate BLOCKs).
# Flutter demos skip Gate 2 and Gate 3 execution (no Flutter SDK in most
# environments) and run only the assertion-count gate + manual-mutant with a
# placeholder command — they are reported as Not Verified, never as GO.
set -u
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"

DEMO="${1:-}"
if [ -z "$DEMO" ]; then
  echo "usage: $0 <demo-dir>" >&2
  exit 2
fi
# Resolve the demo dir against the caller's cwd first, then against examples/.
if [ ! -d "$DEMO" ]; then
  if [ -d "$SCRIPT_DIR/$DEMO" ]; then
    DEMO="$SCRIPT_DIR/$DEMO"
  elif [ -d "$SCRIPT_DIR/examples/$DEMO" ]; then
    DEMO="$SCRIPT_DIR/examples/$DEMO"
  else
    echo "no such demo dir: $DEMO" >&2
    exit 2
  fi
fi
DEMO="$(cd "$DEMO" && pwd)"

FAIL=0
BREAK_SCORE="${BREAK_SCORE:-0}"

note() { printf '%s\n' "$*"; }

# --- detect framework -------------------------------------------------------
if [ -f "$DEMO/artisan" ] && [ -f "$DEMO/tests/Pest.php" ]; then
  KIND=laravel-pest
elif [ -f "$DEMO/phpunit.xml" ]; then
  KIND=phpunit
elif [ -f "$DEMO/vitest.config.ts" ]; then
  KIND=react-vitest
elif [ -f "$DEMO/pubspec.yaml" ]; then
  KIND=flutter
else
  echo "unknown demo type: $DEMO" >&2
  exit 2
fi
note "== $DEMO ($KIND) =="

# --- Gate 1: assertion count -----------------------------------------------
case "$KIND" in
  laravel-pest) TEST_FILES=$(find "$DEMO/tests" -name '*Test.php' | sort) ;;
  phpunit)      TEST_FILES=$(find "$DEMO/tests" -name '*Test.php' | sort) ;;
  react-vitest) TEST_FILES=$(find "$DEMO/src" -name '*.test.ts' -o -name '*.test.tsx' | sort) ;;
  flutter)      TEST_FILES=$(find "$DEMO/test" -name '*_test.dart' | sort) ;;
esac
note "-- Gate 1: assertion count --"
# shellcheck disable=SC2086
if python3 "$SKILL_DIR/scripts/assertion-count.py" $TEST_FILES; then
  note "Gate 1: PASS"
else
  note "Gate 1: BLOCK (a test has 0 assertions or is a tautology)"
  FAIL=1
fi

# --- Gate 2: execution ------------------------------------------------------
note "-- Gate 2: execution --"
case "$KIND" in
  laravel-pest)
    # NEVER plain phpunit in a Pest project — it fails rc=255 by design.
    (cd "$DEMO" && ./vendor/bin/pest --colors=never --fail-on-risky)
    ;;
  phpunit)
    (cd "$DEMO" && ./vendor/bin/phpunit --colors=never --fail-on-risky)
    ;;
  react-vitest)
    (cd "$DEMO" && npx vitest run)
    ;;
  flutter)
    note "SKIPPED — flutter test needs the Flutter SDK (Not Verified)."
    ;;
esac
RC=$?
if [ "$KIND" != flutter ]; then
  if [ "$RC" -eq 0 ]; then note "Gate 2: PASS"; else note "Gate 2: BLOCK (runner exit $RC)"; FAIL=1; fi
fi

# --- Gate 3: mutation -------------------------------------------------------
note "-- Gate 3: mutation --"
case "$KIND" in
  laravel-pest)
    (cd "$DEMO" && XDEBUG_MODE=coverage ./vendor/bin/pest --colors=never --mutate --min="$BREAK_SCORE")
    RC=$?
    ;;
  phpunit)
    PHAR="${INFECTION_PHAR:-/tmp/ftg-work/infection.phar}"
    if [ ! -f "$PHAR" ]; then
      note "downloading Infection 0.35.12 PHAR…"
      curl -sL -o "$PHAR" https://github.com/infection/infection/releases/download/0.35.12/infection.phar
    fi
    (cd "$DEMO" && XDEBUG_MODE=coverage php "$PHAR" --threads=2 --min-msi="$BREAK_SCORE" --min-covered-msi="$BREAK_SCORE")
    RC=$?
    ;;
  react-vitest)
    (cd "$DEMO" && npx stryker run)
    RC=$?
    ;;
  flutter)
    note "SKIPPED — no mutation tool for Dart (manual-mutant.py is the control; Not Verified)."
    RC=0
    ;;
esac
if [ "$KIND" != flutter ]; then
  if [ "$RC" -eq 0 ]; then note "Gate 3: PASS (score >= break $BREAK_SCORE)"; else note "Gate 3: BLOCK (mutation exit $RC)"; FAIL=1; fi
fi

# --- verdict ----------------------------------------------------------------
if [ "$FAIL" -eq 0 ]; then
  if [ "$KIND" = flutter ]; then
    note "VERDICT: CONDITIONAL GO — assertion gate passed; execution + mutation Not Verified (no Flutter SDK)."
  else
    note "VERDICT: GO"
  fi
else
  note "VERDICT: NO-GO"
fi
exit "$FAIL"
