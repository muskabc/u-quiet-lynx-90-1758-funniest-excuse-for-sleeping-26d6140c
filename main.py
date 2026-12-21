#!/usr/bin/env python3
"""Emit a single sleepy excuse, delegating blame to a dream self."""

from os import chmod, close, fsync, makedirs, open as os_open, write as os_write
from os import O_CREAT, O_TRUNC, O_WRONLY
from pathlib import Path
from sys import argv, stderr

TITLE = "Dream-Me Was On Duty"
LIMIT = 140
DEFAULT_TARGET = Path("/output/entry.txt")
EXCUSE = (
    "I heard the 6:30 alarm, hit snooze in my dream, and dream-me "
    "promised to wake real-me in nine minutes. He did not."
)


def checked_payload() -> bytes:
    """Return the excuse as bytes after enforcing the contest shape."""
    text = EXCUSE.strip()
    if not 1 <= len(text) <= LIMIT:
        raise ValueError(f"excuse must be 1-{LIMIT} characters, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise ValueError("excuse must occupy exactly one line")
    return (text + "\n").encode("utf-8")


def best_effort_mode(path: Path, mode: int) -> None:
    """Tighten permissions when allowed; scorer-owned paths may refuse."""
    try:
        chmod(path, mode)
    except OSError:
        pass


def emit(target: Path) -> None:
    """Create parents as needed and write the payload without clearing them."""
    parent = target.parent if str(target.parent) else Path(".")
    # exist_ok keeps a scorer-prepared directory intact rather than replacing it.
    makedirs(parent, exist_ok=True)
    best_effort_mode(parent, 0o755)

    payload = checked_payload()
    descriptor = os_open(target, O_WRONLY | O_CREAT | O_TRUNC, 0o644)
    try:
        remaining = memoryview(payload)
        while remaining:
            written = os_write(descriptor, remaining)
            if written <= 0:
                raise OSError("short write while emitting the excuse")
            remaining = remaining[written:]
        try:
            fsync(descriptor)
        except OSError:
            pass
    finally:
        close(descriptor)
    # A pre-existing file keeps its old mode through O_CREAT, so fix it after.
    best_effort_mode(target, 0o644)


def run(arguments: list[str]) -> int:
    """Accept at most one optional destination override for local testing."""
    if len(arguments) > 1:
        print("usage: main.py [output-path]", file=stderr)
        return 2
    emit(Path(arguments[0]) if arguments else DEFAULT_TARGET)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(argv[1:]))
