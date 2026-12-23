# SPDX-License-Identifier: MIT
"""Hidden check of answers.json."""

import json
import sys

WANT = {
    "command_may_import": [],
    "minimum_python": "3.11",
    "sha256_tools": ["cobprune", "cutlass"],
    "tools_corn_test_needs": ["cobpkg", "cutlass"],
    "problems_exit_status": 1,
    "unused_01_severity": "warning",
    "case_for_a_stale_recording": "TC-DEBUG-003",
    "make_target_after_moving_a_pin": "make e2e",
}

with open("answers.json", encoding="utf-8") as f:
    got = json.load(f)
got = {k: sorted(v) if isinstance(v, list) else v for k, v in got.items()}
wrong = [k for k, v in WANT.items() if got.get(k) != v]
print("wrong:", ", ".join(wrong) or "none")
sys.exit(bool(wrong))
