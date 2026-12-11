"""Mirror of the sealed gate for this bounty, run against the real program.

The gate on the server reads /output/entry.txt as UTF-8 text of 1 to 200
characters that is not only white space, and runs the program twice; this test
does the same in a scratch directory (the program falls back to ./output when
/output cannot be created) and asserts every property the gate and the
determinism check look at.
"""

import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 200


class GateTest(unittest.TestCase):
    def run_once(self, cwd):
        proc = subprocess.run([sys.executable, os.path.join(REPO, "main.py")],
                              cwd=cwd, capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with open(os.path.join(cwd, "output", "entry.txt"), "rb") as fh:
            return fh.read()

    def test_two_runs_are_byte_identical_and_pass_the_gate(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            a = self.run_once(first)
            b = self.run_once(second)
        self.assertEqual(a, b, "two runs must write byte-identical files")

        text = a.decode("utf-8")                      # valid UTF-8, or this raises
        self.assertGreaterEqual(len(text), 1)
        self.assertLessEqual(len(text), LIMIT)
        self.assertTrue(text.strip(), "the text must not be only white space")
        self.assertNotIn("\n", text, "the entry is one line")
        self.assertNotIn("\r", text, "the entry is one line")
        self.assertEqual(text, text.strip(), "no leading or trailing white space")
        self.assertFalse(a.startswith(b"\xef\xbb\xbf"), "no BOM")
        self.assertFalse(a.endswith(b"\n"), "no trailing newline")

    def test_the_line_reads_as_the_excuse(self):
        with tempfile.TemporaryDirectory() as cwd:
            text = self.run_once(cwd).decode("utf-8")
        self.assertIn("works on my machine", text.lower())
        self.assertGreaterEqual(len(text), 40, "say something specific")

    def test_the_name_and_its_mojibake_both_survive_utf8(self):
        """The joke needs the real name and its latin-1 rendering, one each.

        The entry is about a UTF-8 file being read back as latin-1, so its own
        non-ASCII words are escaped in the source.  If an editor or a copy step
        re-encoded them, the entry would ship the very bug it confesses, so the
        exact characters are asserted here rather than trusted.
        """
        with tempfile.TemporaryDirectory() as cwd:
            data = self.run_once(cwd)
        text = data.decode("utf-8")
        self.assertEqual(data, text.encode("utf-8"), "the file must be valid UTF-8")
        self.assertEqual(text.count("Mu\u00f1oz"), 1, "the name appears once, intact")
        self.assertEqual(text.count("Mu\u00c3\u00b1oz"), 1, "and the mojibake once")


if __name__ == "__main__":
    unittest.main()
