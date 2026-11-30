#!/usr/bin/env python3
"""Keep the code blocks in the electronics guide identical to the example apps.

A chapter marks a block with an HTML comment on the line before the fence:

    <!-- code: apps/blink/sketch/sketch.ino -->
    ```cpp
    ...
    ```

The path is relative to docs/electronics/. The block then has to equal that
file, which is the one that was run on the board.

    python3 scripts/sync_guide_code.py --check    # fail if a block differs
    python3 scripts/sync_guide_code.py --write    # copy the files into the blocks
"""

import argparse
import re
import sys
from pathlib import Path

GUIDE = Path(__file__).resolve().parent.parent / "docs" / "electronics"
MARKER = re.compile(r"^<!-- code: (\S+) -->$")
FENCE = "```"


def sync(text: str, name: str, guide: Path = GUIDE) -> tuple[str, int, list[str]]:
    """Return the text with every marked block refreshed, the number of marked
    blocks, and what was wrong with the text as given."""
    lines = text.split("\n")
    out: list[str] = []
    problems: list[str] = []
    blocks = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        i += 1
        marker = MARKER.match(line)
        if not marker:
            continue
        blocks += 1
        path = marker[1]
        where = f"{name}:{i}"
        if i >= len(lines) or not lines[i].startswith(FENCE) or lines[i] == FENCE:
            problems.append(f"{where}: no opening fence with a language after the marker")
            continue
        out.append(lines[i])
        i += 1
        # The block ends at the first line that is exactly a closing fence.
        end = i
        while end < len(lines) and lines[end] != FENCE:
            if MARKER.match(lines[end]) or lines[end].startswith("## "):
                end = len(lines)          # ran into the next section: unclosed
                break
            end += 1
        if end >= len(lines):
            problems.append(f"{where}: the block for {path} is not closed")
            continue
        body = lines[i:end]
        source = guide / path
        if not source.is_file():
            problems.append(f"{where}: {path} does not exist")
            out.extend(body)
        else:
            wanted = source.read_text(encoding="utf-8").rstrip("\n").split("\n")
            if body != wanted:
                problems.append(f"{where}: block differs from {path}")
            out.extend(wanted)
        out.append(FENCE)
        i = end + 1
    return "\n".join(out), blocks, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()

    total = 0
    fatal: list[str] = []
    differing: list[str] = []
    for chapter in sorted(GUIDE.glob("electronics-*.md")):
        text = chapter.read_text(encoding="utf-8")
        updated, blocks, problems = sync(text, chapter.name)
        total += blocks
        fatal += [p for p in problems if "differs from" not in p]
        differing += [p for p in problems if "differs from" in p]
        # Never write a chapter that has a structural problem.
        if args.write and updated != text and not any("differs from" not in p for p in problems):
            chapter.write_bytes(updated.encode("utf-8"))

    for p in fatal:
        print(p, file=sys.stderr)
    if args.write:
        print(f"{total} marked blocks; {len(differing)} refreshed; {len(fatal)} errors")
        return 1 if fatal else 0
    for p in differing:
        print(p, file=sys.stderr)
    print(f"{total} marked blocks; {len(differing) + len(fatal)} problems")
    return 1 if differing or fatal else 0


if __name__ == "__main__":
    sys.exit(main())
