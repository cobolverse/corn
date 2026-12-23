# SPDX-License-Identifier: MIT
"""End-to-end tests: corn with the real tools, at the commits it pins.

They need cobc and Rust, and the network the first time (`make e2e` in CI).
Each test runs corn as a person would, in a copy of examples/.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class RealTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run([sys.executable, str(ROOT / "corn.py"), "setup"],
                           capture_output=True, text=True)
        if r.returncode:
            raise AssertionError(f"corn setup failed:\n{r.stderr}")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="corn-e2e-")
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()
        for name in ("popcorn", "burnt"):
            shutil.copytree(ROOT / "examples" / name, self.dir / name,
                            ignore=shutil.ignore_patterns("target", ".cob*"))

    def corn(self, *args: str, at: str = ".", rc: int = 0, stdin: str = ""):
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"
               and k != "GITHUB_STEP_SUMMARY"}
        r = subprocess.run([sys.executable, str(ROOT / "corn.py"), *args],
                           cwd=self.dir / at, capture_output=True, text=True,
                           input=stdin, env=env)
        self.assertEqual(r.returncode, rc,
                         f"corn {' '.join(args)}\n{r.stdout}\n{r.stderr}")
        return r.stdout

    def test_a_new_package_passes_ci_as_it_is(self):
        """TC-REAL-001"""
        self.corn("new", "shop")
        self.assertEqual(self.corn("run", at="shop").strip(), "Hello, world!")
        out = self.corn("ci", "--strict", at="shop")
        self.assertIn("1 file: 0 errors, 0 warnings, 0 notes", out)
        self.assertEqual(out.splitlines()[-3:],
                         ["  ok    lint", "  ok    test", "  ok    cover"])

    def test_popcorn_ci(self):
        """TC-REAL-002"""
        out = self.corn("ci", at="popcorn")
        self.assertIn("4 tests: 4 passed", out)
        self.assertRegex(out, r"bin/popcorn\.cbl +11/21 +52\.4%")
        target = self.dir / "popcorn/target"
        cases = ET.parse(target / "junit.xml").getroot().iter("testcase")
        self.assertEqual(len(list(cases)), 4)
        self.assertIn("SF:", (target / "coverage/lcov.info").read_text())
        self.assertIn("cobcov: lines coverage 52.4% is below 90",
                      self.corn_stderr("cover", "--min", "90"))

    def corn_stderr(self, *args):
        r = subprocess.run([sys.executable, str(ROOT / "corn.py"), *args],
                           cwd=self.dir / "popcorn", capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 1)
        return r.stderr

    def test_a_broken_program_fails_its_tests(self):
        """TC-REAL-003"""
        program = self.dir / "popcorn/bin/popcorn.cbl"
        program.write_text(program.read_text().replace(">= 10", "> 10"))
        out = self.corn("test", at="popcorn", rc=1)
        self.assertIn("FAIL  ten boxes get 10 percent off", out)

    def test_lint_finds_both_planted_problems(self):
        """TC-REAL-004"""
        report = json.loads(self.corn("lint", "--format", "json", at="burnt",
                                      rc=1))
        self.assertEqual([(f["line"], f["severity"], f["tool"], f["code"])
                          for f in report["findings"]],
                         [(13, "warning", "cobprune", "unused"),
                          (18, "error", "cobredef", "invalid-data")])
        self.assertEqual(report["skipped"], [])

    def test_compiler_warnings_are_read(self):
        """TC-REAL-005"""
        source = (self.dir / "burnt/bin/burnt.cbl").read_text()
        (self.dir / "butter.cbl").write_text(source.replace(
            '"BUTTER"', '"BUTTERED"'))
        (self.dir / "bad.cbl").write_text(source.replace(
            "ADD WS-CARD-COUNT", "ADD WS-NO-SUCH"))
        self.assertRegex(self.corn("lint", "butter.cbl", "--skip", "cobredef"),
                         r"butter\.cbl:17: warning: .*\[cobc/[\w-]+\]")
        self.assertRegex(self.corn("lint", "bad.cbl", rc=1),
                         r"bad\.cbl:18: error: .*WS-NO-SUCH.* \[cobc/")

    def test_who_took_the_money(self):
        """TC-REAL-006"""
        out = self.corn("who", "popcorn", "WS-TILL", at="popcorn")
        self.assertIn('WS-TILL: "63.00" -> "59.00"', out)
        self.assertIn("in REFUND-ONE-BOX: SUBTRACT ... FROM", out)
        self.assertIn("fields:", self.corn("bytes", "popcorn", "WS-SALE",
                                           at="popcorn"))

    def test_debug_goes_backwards(self):
        """TC-REAL-007"""
        out = self.corn("debug", at="popcorn",
                        stdin="b 50\nc\np WS-TILL\nc\np WS-TILL\nbs\nq\n")
        self.assertIn("popcorn.cbl:50  SUBTRACT WS-PRICE FROM WS-TILL", out)
        self.assertLess(out.index('"63.00"'), out.index('"59.00"'))

    def test_one_loose_file(self):
        """TC-REAL-008"""
        shutil.copy(self.dir / "popcorn/bin/popcorn.cbl", self.dir / "p.cbl")
        self.assertEqual(self.corn("run", "p.cbl").split(),
                         ["IN", "THE", "TILL:", "59.00"])
        self.corn("build", "p.cbl")
        self.assertTrue((self.dir / "p").is_file())
        out = self.corn("cover", "p.cbl")
        self.assertRegex(out, r"p\.cbl +20/21")

    def test_layout_and_prune(self):
        """TC-REAL-009"""
        out = self.corn("layout", "bin/popcorn.cbl", at="popcorn")
        self.assertRegex(out, r"13 +4 +05 WS-AMOUNT PIC S9\(5\)V99 COMP-3")
        out = self.corn("prune", "bin/burnt.cbl", "--apply", at="burnt")
        self.assertIn("cobprune: unused WS-OLD-TOTAL",
                      (self.dir / "burnt/bin/burnt.cbl").read_text())

    def test_a_dependency(self):
        """TC-REAL-010"""
        self.corn("add", "cobstd", "--git",
                  "https://github.com/cobolverse/cobstd", at="popcorn")
        program = self.dir / "popcorn/bin/popcorn.cbl"
        program.write_text(program.read_text().replace(
            "       PROCEDURE DIVISION.",
            "       COPY STR OF COBSTD.\n       PROCEDURE DIVISION.", 1))
        self.assertIn("cobstd v", self.corn("tree", at="popcorn"))
        self.assertIn("59.00", self.corn("run", at="popcorn"))
        out = self.corn("lint", at="popcorn")
        self.assertIn("not checked by cobprune: the program uses COPY", out)
        self.assertNotIn("not checked by cobredef", out)


if __name__ == "__main__":
    unittest.main()
