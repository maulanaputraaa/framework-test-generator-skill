#!/usr/bin/env python3
"""Assertion-count gate for test files (framework-test-generator skill).

Counts assertion calls per test and flags tests with zero assertions
(the "stub" that every runner passes silently) and tautologies
(`expect(true)`, `assertTrue(true)`, `expect(true, isTrue)`).

Supported languages (heuristic, regex-based — see the caveats at the end):
  PHP   Pest `test()`/`it()` blocks and classic PHPUnit `test_*` methods
  JS/TS Vitest/Jest `it()`/`test()` blocks (including `it.each`/`test.each`)
  Dart  `package:test` `test()` and `testWidgets()` blocks

Assertion calls counted:
  PHP:  expect(...), assert*(...), ->assert*(...)  (e.g. assertSame,
        assertTrue, ->assertStatus)
  JS:   expect(...), assert.*(...)                  (node:assert style)
  Dart: expect(...), expectLater(...), verify(...)

Usage:
    python3 assertion-count.py <file...> [--json]

Exit code: 0 when every test has >= 1 assertion and no tautology is found,
1 otherwise (a failing gate = NO-GO for the file).

Caveats (read before trusting the output):
  * Regex-based, not a real parser: a string literal that contains the
    word "expect(" is counted, and a multi-line assertion whose call is
    split across lines is counted once per `expect(` occurrence, which is
    what you want — but an assertion hidden behind a helper function
    (e.g. `assertDiscount(...)`) is NOT counted. If a test legitimately
    asserts only through a helper, whitelist it with a comment
    `# ftg: helper-asserts` on the line above the test and the gate
    reports REVIEW instead of BLOCK.
  * A tautology check is literal: `expect(true)` / `assertTrue(true)` /
    `expect(true, isTrue)` and their `false` variants. A subtler tautology
    (asserting a value you just constructed) needs a human, not this script.
  * `it.todo` / Pest `->skip()` / Dart `skip:` are reported as SKIPPED,
    not as passing tests — a skipped test is honest, a stub is not.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field

# ---------------------------------------------------------------- patterns

# A test declaration, in each language. Group 1 = the test name.
TEST_DECLS = [
    # PHP Pest: test('name', function () { ... }) / it('name', ...)
    re.compile(r"""(?:test|it)\s*\(\s*['"]([^'"]+)['"]"""),
    # PHP classic: public function test_something(): void {
    re.compile(r"""function\s+(test\w+)\s*\("""),
    # JS/TS: it('name', ...) / test('name', ...) / it.each(...)('name', ...)
    re.compile(r"""(?:it|test)(?:\.\w+)?\s*\(\s*['"`]([^'"`]+)['"`]"""),
    # Dart: test('name', () { ... }) / testWidgets('name', (tester) async { ... })
    re.compile(r"""testWidgets?\s*\(\s*['"]([^'"]+)['"]"""),
]

# Assertion call shapes, per language family.
ASSERT_PATTERNS = {
    "php": [
        re.compile(r"\bexpect\s*\("),
        # \b matches after "->" too, so this one pattern covers both
        # assertSame(...) and $response->assertStatus(...).
        re.compile(r"\bassert\w+\s*\("),
    ],
    "js": [
        re.compile(r"\bexpect\s*\("),
        re.compile(r"\bassert\.\w+\s*\("),
    ],
    "dart": [
        re.compile(r"\bexpect\s*\("),
        re.compile(r"\bexpectLater\s*\("),
        re.compile(r"\bverify\s*\("),
    ],
}

TAUTOLOGY = [
    re.compile(r"\bexpect\s*\(\s*true\s*\)"),
    re.compile(r"\bexpect\s*\(\s*false\s*\)"),
    re.compile(r"\bassertTrue\s*\(\s*true\s*\)"),
    re.compile(r"\bassertFalse\s*\(\s*false\s*\)"),
    re.compile(r"\bexpect\s*\(\s*true\s*,\s*isTrue\s*\)"),
    re.compile(r"\bexpect\s*\(\s*false\s*,\s*isFalse\s*\)"),
]

SKIP_MARKERS = [
    re.compile(r"->skip\s*\("),          # Pest
    re.compile(r"\bit\.todo\s*\("),      # Vitest/Jest
    re.compile(r"\bskip\s*:"),           # Dart named parameter
    re.compile(r"\btest\.skip\s*\("),    # Vitest/Jest
]

HELPER_MARKER = re.compile(r"ftg:\s*helper-asserts")


@dataclass
class TestResult:
    name: str
    assertions: int = 0
    tautology: bool = False
    skipped: bool = False
    helper_asserts: bool = False
    line: int = 0

    @property
    def verdict(self) -> str:
        if self.skipped:
            return "SKIPPED"
        if self.tautology:
            return "BLOCK"
        if self.assertions == 0:
            return "BLOCK" if not self.helper_asserts else "REVIEW"
        return "PASS"


@dataclass
class FileResult:
    path: str
    tests: list = field(default_factory=list)

    @property
    def verdict(self) -> str:
        if any(t.verdict == "BLOCK" for t in self.tests):
            return "BLOCK"
        if any(t.verdict == "REVIEW" for t in self.tests):
            return "REVIEW"
        return "PASS"


def lang_of(path: str) -> str:
    if path.endswith((".php",)):
        return "php"
    if path.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs")):
        return "js"
    if path.endswith(".dart"):
        return "dart"
    return "js"  # default: expect() is the common shape


def extract_blocks(source: str) -> list:
    """Split source into (name, body, line, header_lines) per test.

    A block starts at a test declaration and ends at the matching closing
    brace of the first `{` that follows it. Brace counting ignores braces
    inside // comments, /* */ comments and string literals (single, double
    and backtick), which is enough for test files — it is not a parser.
    """
    lines = source.splitlines()
    blocks = []
    for i, line in enumerate(lines):
        for decl in TEST_DECLS:
            m = decl.search(line)
            if not m:
                continue
            name = m.group(1)
            # Find the first opening brace at or after the declaration.
            start = None
            for j in range(i, len(lines)):
                if "{" in lines[j]:
                    start = j
                    break
            if start is None:
                break
            depth = 0
            end = None
            for j in range(start, len(lines)):
                depth += _brace_delta(lines[j])
                if depth == 0:
                    end = j
                    break
            if end is None:
                end = len(lines) - 1
            header = "\n".join(lines[max(0, i - 1) : i + 1])
            body = "\n".join(lines[start : end + 1])
            blocks.append((name, body, i + 1, header))
            break  # one declaration per line
    return blocks


def _brace_delta(line: str) -> int:
    """Net `{` minus `}` on one line, ignoring strings and comments."""
    out = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c == "/" and i + 1 < n and line[i + 1] == "/":
            break
        if c == "/" and i + 1 < n and line[i + 1] == "*":
            j = line.find("*/", i + 2)
            i = n if j == -1 else j + 2
            continue
        if c in ("'", '"', "`"):
            j = i + 1
            while j < n:
                if line[j] == "\\":
                    j += 2
                    continue
                if line[j] == c:
                    break
                j += 1
            i = j + 1
            continue
        out.append(c)
        i += 1
    return "".join(out).count("{") - "".join(out).count("}")


def analyse(path: str) -> FileResult:
    with open(path, encoding="utf-8") as fh:
        source = fh.read()
    lang = lang_of(path)
    result = FileResult(path=path)
    for name, body, line, header in extract_blocks(source):
        t = TestResult(name=name, line=line)
        t.assertions = sum(len(p.findall(body)) for p in ASSERT_PATTERNS[lang])
        t.tautology = any(p.search(body) for p in TAUTOLOGY)
        t.skipped = any(p.search(header + body) for p in SKIP_MARKERS)
        t.helper_asserts = bool(HELPER_MARKER.search(header))
        result.tests.append(t)
    return result


def main(argv: list) -> int:
    args = [a for a in argv if not a.startswith("--")]
    as_json = "--json" in argv
    if not args:
        print("usage: assertion-count.py <test-file...> [--json]", file=sys.stderr)
        return 2
    results = [analyse(p) for p in args]
    if as_json:
        print(
            json.dumps(
                [
                    {
                        "file": r.path,
                        "verdict": r.verdict,
                        "tests": [
                            {
                                "name": t.name,
                                "line": t.line,
                                "assertions": t.assertions,
                                "tautology": t.tautology,
                                "skipped": t.skipped,
                                "verdict": t.verdict,
                            }
                            for t in r.tests
                        ],
                    }
                    for r in results
                ],
                indent=2,
            )
        )
    else:
        for r in results:
            print(f"{r.path} — {r.verdict} ({len(r.tests)} tests)")
            for t in r.tests:
                flag = ""
                if t.tautology:
                    flag = " [TAUTOLOGY]"
                elif t.helper_asserts and t.assertions == 0:
                    flag = " [helper asserts — human review]"
                print(
                    f"  {t.verdict:7} line {t.line:3}  {t.assertions} assertion(s)"
                    f"  {t.name}{flag}"
                )
    return _exit_code(results)


def _exit_code(results: list) -> int:
    # REVIEW is not a failure of the gate itself (a human decides), but the
    # run-test-gate.sh harness treats any non-PASS file as NO-GO; here the
    # script exits 1 only on BLOCK, so it can be used standalone.
    return 1 if any(r.verdict == "BLOCK" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
