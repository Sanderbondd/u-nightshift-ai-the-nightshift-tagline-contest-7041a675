#!/usr/bin/env python3
"""Write the Nightshift tagline entry to $MAKEFUN_OUTPUT_DIR/entry.txt.

Usage:
    python3 main.py [--help]

The output directory defaults to $MAKEFUN_OUTPUT_DIR, falling back to
/output/entry.txt when the variable is unset. The program is deterministic:
it always writes the same single tagline, with no network access and no
randomness, using only the Python standard library.
"""

import argparse
import os
import sys

TAGLINE = (
    "Nightshift measures every x402 agent payment on-chain, "
    "then corrects the numbers in public."
)


def validate(tagline: str) -> list:
    """Check the tagline against the competition gate.

    The gate requires /output/entry.txt to hold UTF-8 text of 1 to 100
    characters, not only whitespace, and the brief requires a tagline of
    under fifteen words. Returns a list of problems; empty means valid.
    """
    problems = []
    if not tagline.strip():
        problems.append("tagline is empty or only whitespace")
    if len(tagline) != len(tagline.encode("utf-8").decode("utf-8")):
        problems.append("tagline is not valid UTF-8 text")
    if not 1 <= len(tagline) <= 100:
        problems.append(
            f"tagline is {len(tagline)} characters; gate allows 1 to 100"
        )
    words = tagline.split()
    if len(words) >= 15:
        problems.append(
            f"tagline is {len(words)} words; brief requires under fifteen"
        )
    if "\n" in tagline or "\r" in tagline:
        problems.append("tagline must be a single line")
    return problems


def output_path() -> str:
    """Return the path of the entry file to write."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.txt")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the Nightshift tagline to entry.txt."
    )
    parser.parse_args(argv)

    problems = validate(TAGLINE)
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1

    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TAGLINE)

    # Read the file back and verify it holds exactly the intended tagline.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != TAGLINE:
        print(
            "error: entry.txt does not match the tagline exactly",
            file=sys.stderr,
        )
        return 1
    if validate(written):
        print("error: entry.txt fails the gate on read-back", file=sys.stderr)
        return 1

    print(f"wrote {len(TAGLINE.split())}-word tagline to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
