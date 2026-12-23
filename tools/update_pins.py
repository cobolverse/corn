#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Move every tool pinned in corn.py to the newest commit on its main branch.

Prints what moved. The pins are only as good as the tests run on them, so
run make e2e afterwards, and commit both together.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import corn  # noqa: E402


def newest(tool: corn.Tool) -> str:
    out = subprocess.run(["git", "ls-remote", f"{corn.ORG}/{tool.name}",
                          "refs/heads/main"], capture_output=True, text=True,
                         check=True).stdout
    return out.split()[0]


def main() -> int:
    path = ROOT / "corn.py"
    text = path.read_text(encoding="utf-8")
    moved = 0
    for tool in corn.TOOLS.values():
        rev = newest(tool)
        if rev != tool.rev:
            moved += 1
            text = text.replace(tool.rev, rev)
            print(f"{tool.name}: {tool.rev[:12]} -> {rev[:12]}")
    path.write_text(text, encoding="utf-8")
    print(f"pins: {moved} moved" + ("; now run make e2e" if moved else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
