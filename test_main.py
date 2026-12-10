#!/usr/bin/env python3
"""Tests for main.py: the regretted line and its backups."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")

sys.path.insert(0, HERE)
import main as entry


class TestLine(unittest.TestCase):
    def test_main_line_is_one_line_within_limit(self):
        line = entry.compose_line()
        self.assertEqual(entry.validate_line(line), [])
        self.assertLessEqual(len(line), 140)
        self.assertNotIn("\n", line)

    def test_main_line_exact_text(self):
        self.assertEqual(
            entry.compose_line(),
            "Job interview, six people watching, my brain blanked: "
            "'So... what does this company do again?'",
        )

    def test_alternates_all_valid_and_unique(self):
        seen = {entry.compose_line()}
        for alt in entry.ALTERNATES:
            self.assertEqual(entry.validate_line(alt), [])
            self.assertLessEqual(len(alt), 140)
            self.assertNotIn(alt, seen)
            seen.add(alt)

    def test_validate_rejects_too_long(self):
        problems = entry.validate_line("x" * 141)
        self.assertTrue(any("over the 140 limit" in p for p in problems))

    def test_validate_rejects_multiline(self):
        problems = entry.validate_line("one\ntwo")
        self.assertTrue(any("one line" in p for p in problems))

    def test_check_mode(self):
        out = subprocess.run(
            [sys.executable, MAIN, "--check"],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("line OK (94 characters)", out.stdout)

    def test_alternates_mode(self):
        out = subprocess.run(
            [sys.executable, MAIN, "--alternates"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(len(out.stdout.strip().splitlines()), 3)

    def test_run_writes_entry_txt(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            out = subprocess.run(
                [sys.executable, MAIN],
                capture_output=True, text=True, check=True, env=env,
            )
            self.assertEqual(out.stdout.strip(), entry.compose_line())
            with open(os.path.join(tmp, "entry.txt"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), entry.compose_line())


if __name__ == "__main__":
    unittest.main(verbosity=2)
