# SPDX-License-Identifier: MIT
"""Hidden tests: a killed program's exit status."""

import os
from unittest import mock

from tests.unit import test_corn


class HiddenSignal(test_corn.CornTest):
    def test_signals(self):
        """TC-FILE-001"""
        for number in (9, 15):
            tool = self.tmp / "crash.py"
            tool.write_text(f"import os\nos.kill(os.getpid(), {number})\n")
            with mock.patch.dict(os.environ, CORN_COBREDUCE=str(tool)):
                self.assertEqual(self.corn("tool", "cobreduce")[0],
                                 128 + number)
