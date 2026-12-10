#!/usr/bin/env python3
"""Four Words, One Room: The Line You Said Out Loud.

A program that writes one line, at most 140 characters: a sentence a
person actually said out loud to a room and immediately regretted, with
at most one sentence of context before it.

The room is a job interview. Six people are watching. The speaker's
brain blanks at the worst possible second, and the question that escapes
is the one question you must never ask at a job interview.

The line is written to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR) for
the judge, and printed to stdout for a human reader.

Usage:
    python3 main.py              print the line and write entry.txt
    python3 main.py --check      validate the line without writing it
    python3 main.py --alternates
                                 print the backup lines, one per line
"""

import argparse
import os
import sys

MAX_CHARS = 140

# The moment, in one context sentence, and the line as it was said.
CONTEXT = "Job interview, six people watching, my brain blanked:"
SPOKEN = "'So... what does this company do again?'"

# Backup lines, kept in case the first line ever needs a re-roll.
# Every one of them must pass the same validation as the main line.
ALTERNATES = [
    "My first presentation, forty people staring: 'And that's why... "
    "um, sorry, what was I saying?'",
    "Team lunch, everyone quiet, I tried to be funny: 'So... anyone "
    "else think the boss is a robot?'",
    "Wedding toast, two hundred guests, glass in hand: 'To the bride "
    "-- sorry, I mean the groom... both of you!'",
]


def compose_line() -> str:
    """Build the one-line entry from its context and spoken line."""
    return f"{CONTEXT} {SPOKEN}"


def output_dir() -> str:
    """Where the judge expects entry.txt (default /output)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate_line(line: str) -> list[str]:
    """Return every rule the line breaks, or an empty list when it passes."""
    problems: list[str] = []
    if not line:
        problems.append("line is empty")
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line must be exactly one line")
    if len(line) > MAX_CHARS:
        problems.append(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if "  " in line:
        problems.append("line has a double space")
    if not (line.endswith("?'") or line.endswith("!'")):
        problems.append(
            "line must end with the closing quote after its final mark"
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the regretted line to entry.txt."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the line without writing it",
    )
    parser.add_argument(
        "--alternates",
        action="store_true",
        help="print the backup lines instead of the main one",
    )
    args = parser.parse_args(argv)

    lines = ALTERNATES if args.alternates else [compose_line()]

    if args.alternates and compose_line() in lines:
        print("invalid line: an alternate repeats the main line",
              file=sys.stderr)
        return 1
    if len(set(lines)) != len(lines):
        print("invalid line: duplicate lines", file=sys.stderr)
        return 1

    for line in lines:
        problems = validate_line(line)
        if problems:
            for problem in problems:
                print(f"invalid line: {problem}", file=sys.stderr)
            return 1

    if args.check:
        print(f"line OK ({len(lines[0])} characters)")
        return 0

    if args.alternates:
        for line in lines:
            print(line)
        return 0

    line = lines[0]
    print(line)
    out_dir = output_dir()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
