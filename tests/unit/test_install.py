# SPDX-License-Identifier: MIT
"""Unit tests of site/install.sh, installing from files instead of the web."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="corn install ")
        self.addCleanup(tmp.cleanup)
        self.bin = Path(tmp.name) / "bin"
        self.dir = Path(tmp.name)

    def install(self, source: Path, **env):
        return subprocess.run(
            ["sh", str(ROOT / "site/install.sh")], capture_output=True,
            text=True, env={**os.environ, "CORN_BIN": str(self.bin),
                            "CORN_URL": source.as_uri(), **env})

    def test_installs_a_working_command(self):
        """TC-INST-001"""
        r = self.install(ROOT / "corn.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Put it on your PATH", r.stdout)
        out = subprocess.run([str(self.bin / "corn"), "--version"],
                             capture_output=True, text=True).stdout
        self.assertRegex(out, r"^corn \d+\.\d+\.\d+\n$")
        self.assertEqual([p.name for p in self.bin.iterdir()], ["corn"])
        path = f"{self.bin}:{os.environ['PATH']}"
        self.assertNotIn("PATH", self.install(ROOT / "corn.py",
                                              PATH=path).stdout)

    def test_a_bad_download_keeps_the_old_command(self):
        """TC-INST-002"""
        self.install(ROOT / "corn.py")
        before = (self.bin / "corn").read_bytes()
        page = self.dir / "page.html"
        page.write_text("<h1>404</h1>\n")
        for source in (page, self.dir / "nothing-here"):
            r = self.install(source)
            self.assertNotEqual(r.returncode, 0)
        self.assertEqual((self.bin / "corn").read_bytes(), before)
        self.assertEqual([p.name for p in self.bin.iterdir()], ["corn"])

    def test_an_old_python_is_refused(self):
        """TC-INST-003"""
        old = self.dir / "old"
        old.mkdir()
        fake = old / "python3"
        fake.write_text('#!/bin/sh\n[ "$1" = --version ] && echo Python 3.9.2'
                        ' && exit 0\nexit 1\n')
        fake.chmod(0o755)
        r = self.install(ROOT / "corn.py",
                         PATH=f"{old}:{os.environ['PATH']}")
        self.assertEqual(r.returncode, 1)
        self.assertIn("needs Python 3.11 or newer; python3 here is Python"
                      " 3.9.2", r.stderr)
        self.assertFalse((self.bin / "corn").exists())


if __name__ == "__main__":
    unittest.main()
