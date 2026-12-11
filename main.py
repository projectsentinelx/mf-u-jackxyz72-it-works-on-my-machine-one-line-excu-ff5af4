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

# The line itself.  The two non-ASCII words are written as escapes on purpose:
# they must be U+00F1 ("Mu\u00f1oz", the name) and U+00C3 U+00B1 ("Mu\u00c3\u00b1oz",
# the same name after a UTF-8 file is read back as latin-1).  Escaping them keeps
# this source ASCII so no editor or copy step can double-encode the punchline.
ENTRY = (
    "It works on my machine: my Mac wrote Mu\u00f1oz in UTF-8, prod read it as "
    "latin-1, and at 9:04 the CFO's own name came up 'Mu\u00c3\u00b1oz' on the projector."
)

# The gate: UTF-8 text of 1 to 200 characters, not only white space, one line.
LIMIT = 200
OUTPUT_ROOTS = ("/output", "output")


def main() -> int:
    # The judge reads the file exactly as written, so the literal is validated
    # as-is: stripping here would quietly ship a different line than the source
    # holds and hide the stray space that caused it.
    text = ENTRY
    if text != text.strip():
        print("entry text has stray leading or trailing white space", file=sys.stderr)
        return 1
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
