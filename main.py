#!/usr/bin/env python3
"""Write a one-line excuse for sleeping through an alarm."""

import os
import sys

ENTRY = (
    "I heard the alarm, assumed it was my neighbour's, "
    "and spent forty minutes silently resenting him for waking me."
)


def main() -> None:
    target = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.txt"
    directory = os.path.dirname(target) or "."

    # Create the output directory if needed, but never remove or replace
    # an existing one: the scorer may pre-create it under another user.
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, 0o755)
    except OSError:
        pass

    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")

    try:
        os.chmod(target, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
