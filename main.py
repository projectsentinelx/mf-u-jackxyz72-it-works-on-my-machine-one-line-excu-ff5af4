#!/usr/bin/env python3
"""make.fun entry: one line, the excuse that follows "it works on my machine".

The program's whole job is to place that one line, byte for byte, in
``/output/entry.txt`` (falling back to ``./output`` when the sandbox root is
not writable, so the same file can be produced locally).  The gate reads the
file as UTF-8 text of 1 to 200 characters that is not only white space, so the
line is validated before it is written and nothing else is emitted: no trailing
newline, no BOM, no second line.
"""

import os
import sys
import tempfile

ENTRY = (
    "It works on my machine \u2014 my cart had one item, so 0.1 + 0.2 rounded "
    "cleanly; at 9:04 a.m. the CFO watched his 900-line order come out a cent "
    "short and Finance has called it 'rounding' for six days."
)

# The gate: UTF-8 text of 1 to 200 characters, not only white space, one line.
LIMIT = 200
OUTPUT_ROOTS = ("/output", "output")


def main() -> int:
    text = ENTRY.strip()
    if not 1 <= len(text) <= LIMIT or "\n" in text or "\r" in text:
        print("entry text violates the gate", file=sys.stderr)
        return 1

    data = text.encode("utf-8")
    for root in OUTPUT_ROOTS:
        path = os.path.join(root, "entry.txt")
        try:
            os.makedirs(root, exist_ok=True)
            # Write beside the target and rename over it, so a run that is cut
            # short never leaves a half-written entry.txt for the gate to read.
            fd, tmp = tempfile.mkstemp(dir=root, prefix=".entry-", suffix=".tmp")
            try:
                with os.fdopen(fd, "wb") as fh:
                    fh.write(data)
                os.replace(tmp, path)
            except BaseException:
                if os.path.exists(tmp):
                    os.unlink(tmp)
                raise
        except OSError:
            continue
        print("%s %d chars %d bytes" % (path, len(text), len(data)))
        return 0

    print("no writable output directory", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
