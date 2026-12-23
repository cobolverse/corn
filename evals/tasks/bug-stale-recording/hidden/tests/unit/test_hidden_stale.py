# SPDX-License-Identifier: MIT
"""Hidden tests: a recording is as old as the oldest thing it depends on."""

import os
import time

from tests.unit import test_corn


class HiddenStale(test_corn.CornTest):
    def setUp(self):
        super().setUp()
        self.root = self.package()
        trace = self.root / "target/debug/demo.trace"
        self.answer("cobrewind", "record", files={str(trace): "trace"})

    def runs(self, touched):
        """TC-DEBUG-003"""
        self.corn("who", "demo", "WS-X")
        if touched:
            path = self.root / touched
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("")
            later = time.time() + 10
            os.utime(path, (later, later))
        self.corn("who", "demo", "WS-X")
        return [c["args"][0] for c in self.calls("cobrewind")]

    def test_own_copybook(self):
        self.assertEqual(self.runs("copy/a.cpy").count("record"), 2)

    def test_a_dependencys_copybook(self):
        self.assertEqual(
            self.runs(".cobpkg/include/dep/b.cpy").count("record"), 2)

    def test_nothing_changed(self):
        self.assertEqual(self.runs(None).count("record"), 1)

    def test_an_unrelated_file(self):
        self.assertEqual(self.runs("README.txt").count("record"), 1)
