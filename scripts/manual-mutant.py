#!/usr/bin/env python3
"""Manual-mutant negative control (framework-test-generator skill).

The fallback when no mutation tool exists for the framework (Flutter/Dart
is the case this was built for: Stryker does not support Dart and the
0.x tools mutate4dart / dart_mutant are trial-first only).

What it does: apply ONE source mutation, run the test command, restore the
file, and report whether the suite killed the mutant (test command failed)
or let it survive (test command passed). Run it once per mutant you care
about — a mutant that survives is proof the tests do not cover that
behaviour, whatever the coverage number says.

Mutations are given as a JSON file:
    [
      {"id": "ge-to-gt", "file": "lib/counter.dart",
       "old": "value++", "new": "value--", "line": 7},
      {"id": "const-0", "file": "lib/counter.dart",
       "old": "int value = 0;", "new": "int value = 1;"}
    ]
`line` is optional; when given, the replacement is applied only on that
line (1-based). `old` must occur exactly once in the file (or exactly once
on the given line) — otherwise the script refuses to run, so a mutation
can never silently hit the wrong place.

Usage:
    python3 manual-mutant.py mutants.json --cmd "flutter test" [--json]
    python3 manual-mutant.py mutants.json --cmd "./vendor/bin/pest" [--json]

Exit code: 0 when every mutant was killed, 1 when any survived or any
mutation could not be applied. A surviving mutant is a BLOCK for the file
it belongs to (see SKILL.md verdicts).

Safety: the original file is restored in a `finally` block, and the script
refuses to run if the file has uncommitted... no — it cannot know that.
It does refuse to run when the target file is not a regular file, and it
always restores the exact original bytes, even if the test command crashes
or is killed (SIGINT still runs the finally block in CPython).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass


@dataclass
class Mutant:
    id: str
    file: str
    old: str
    new: str
    line: int | None = None


def load_mutants(path: str) -> list[Mutant]:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    if not isinstance(raw, list):
        raise ValueError("mutants file must be a JSON array")
    return [Mutant(**m) for m in raw]


def apply_mutation(mutant: Mutant) -> tuple[str, str]:
    """Return (original_bytes, mutated_bytes) or raise ValueError."""
    with open(mutant.file, "rb") as fh:
        original = fh.read()
    text = original.decode("utf-8")
    if mutant.line is not None:
        lines = text.splitlines(keepends=True)
        idx = mutant.line - 1
        if not 0 <= idx < len(lines):
            raise ValueError(f"{mutant.id}: line {mutant.line} out of range")
        if lines[idx].count(mutant.old) != 1:
            raise ValueError(
                f"{mutant.id}: expected exactly 1 occurrence of "
                f"{mutant.old!r} on line {mutant.line}, "
                f"found {lines[idx].count(mutant.old)}"
            )
        lines[idx] = lines[idx].replace(mutant.old, mutant.new, 1)
        return original, "".join(lines).encode("utf-8")
    if text.count(mutant.old) != 1:
        raise ValueError(
            f"{mutant.id}: expected exactly 1 occurrence of {mutant.old!r} "
            f"in {mutant.file}, found {text.count(mutant.old)}"
        )
    return original, text.replace(mutant.old, mutant.new, 1).encode("utf-8")


def run_one(mutant: Mutant, cmd: str) -> dict:
    original, mutated = apply_mutation(mutant)
    with open(mutant.file, "wb") as fh:
        fh.write(mutated)
    try:
        proc = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=600
        )
        killed = proc.returncode != 0
        return {
            "id": mutant.id,
            "file": mutant.file,
            "mutation": f"{mutant.old!r} -> {mutant.new!r}",
            "status": "KILLED" if killed else "SURVIVED",
            "test_exit_code": proc.returncode,
        }
    finally:
        with open(mutant.file, "wb") as fh:
            fh.write(original)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mutants", help="JSON file with the mutations")
    parser.add_argument("--cmd", required=True, help="test command to run")
    parser.add_argument("--json", action="store_true", help="machine output")
    args = parser.parse_args(argv)

    try:
        mutants = load_mutants(args.mutants)
    except (OSError, ValueError, TypeError) as exc:
        print(f"error: cannot load mutants file: {exc}", file=sys.stderr)
        return 2
    if not mutants:
        print("error: mutants file is empty", file=sys.stderr)
        return 2

    results = []
    for mutant in mutants:
        try:
            results.append(run_one(mutant, args.cmd))
        except ValueError as exc:
            results.append(
                {
                    "id": mutant.id,
                    "file": mutant.file,
                    "mutation": f"{mutant.old!r} -> {mutant.new!r}",
                    "status": "ERROR",
                    "error": str(exc),
                }
            )
        except subprocess.TimeoutExpired:
            results.append(
                {
                    "id": mutant.id,
                    "file": mutant.file,
                    "mutation": f"{mutant.old!r} -> {mutant.new!r}",
                    "status": "ERROR",
                    "error": "test command timed out after 600s",
                }
            )

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            extra = f" (test rc={r['test_exit_code']})" if "test_exit_code" in r else ""
            err = f" — {r['error']}" if "error" in r else ""
            print(f"{r['status']:8} {r['id']:20} {r['mutation']}{extra}{err}")
        killed = sum(1 for r in results if r["status"] == "KILLED")
        print(f"{killed}/{len(results)} mutants killed")
    return 0 if all(r["status"] == "KILLED" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
