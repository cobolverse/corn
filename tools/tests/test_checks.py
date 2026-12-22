# SPDX-License-Identifier: MIT
"""Tests for the checks themselves. A check that can't fail is decoration,
so each test here plants a violation and expects the check to catch it."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import check_architecture  # noqa: E402
import check_pr  # noqa: E402
import check_workflows  # noqa: E402
import cobol  # noqa: E402
import cobol_fmt  # noqa: E402
import cobol_lint  # noqa: E402
import mutate  # noqa: E402
import project  # noqa: E402


class RepoCopy(unittest.TestCase):
    """A scratch copy of the repository's sources and project.yaml."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cob-template-test-"))
        for item in ("src", "tests", "schemas", "docs", "project.yaml"):
            src = ROOT / item
            if src.is_dir():
                shutil.copytree(src, self.tmp / item)
            else:
                shutil.copy2(src, self.tmp / item)
        self.data = project.load(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def errors(self):
        errs, _ = check_architecture.check(self.tmp, self.data)
        return errs

    def append_to(self, rel: str, text: str):
        path = self.tmp / rel
        path.write_text(path.read_text() + text)


class ArchitectureTest(RepoCopy):
    def test_clean_tree_passes(self):
        self.assertEqual(self.errors(), [])

    def test_lib_calling_app_is_caught(self):
        self.append_to("src/lib/LUHNCHK.cbl",
                       '       EXTRA-STEP.\n           CALL "CARDCHK".\n')
        errs = "\n".join(self.errors())
        self.assertIn("lib depends on app", errs)
        self.assertIn("cannot depend on app", errs)

    def test_display_in_lib_is_caught(self):
        self.append_to("src/lib/LUHNCHK.cbl",
                       '       EXTRA-STEP.\n           DISPLAY "HI".\n')
        self.assertTrue(any("DISPLAY is not allowed in lib" in e
                            for e in self.errors()))

    def test_go_to_is_caught(self):
        self.append_to("src/app/CARDCHK.cbl",
                       "       EXTRA-STEP.\n           GO TO MAIN-LOGIC.\n")
        self.assertTrue(any("GO TO" in e for e in self.errors()))

    def test_unknown_copybook_is_caught(self):
        self.append_to("src/app/CARDCHK.cbl", "       COPY NOSUCH.\n")
        self.assertTrue(any("COPY NOSUCH" in e for e in self.errors()))

    def test_file_outside_components_is_caught(self):
        (self.tmp / "src/stray").mkdir()
        shutil.copy2(self.tmp / "src/lib/LUHNCHK.cbl",
                     self.tmp / "src/stray/OTHER.cbl")
        self.assertTrue(any("belongs to no component" in e
                            for e in self.errors()))

    def test_text_in_literals_and_comments_is_ignored(self):
        self.append_to("src/lib/LUHNCHK.cbl",
                       '      * DISPLAY "X" and CALL "CARDCHK" in a comment\n'
                       '       EXTRA-STEP.\n'
                       '           MOVE "DISPLAY GO TO" TO LUHN-OP.\n')
        self.assertEqual(self.errors(), [])

    def test_cycle_detection(self):
        self.assertEqual(check_architecture.find_cycle(
            {"a": {"b"}, "b": {"c"}, "c": {"a"}}), ["a", "b", "c", "a"])
        self.assertIsNone(check_architecture.find_cycle({"a": {"b"},
                                                         "b": set()}))


class LintTest(unittest.TestCase):
    def lint(self, text: str, name: str = "PROG.cbl"):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / name
            p.write_text(text)
            problems, _ = cobol_lint.lint_file(p, False, [])
        return {rule for _, rule, _ in problems}

    HEADER = "      * PROG -- a test program.\n"

    def test_clean_program(self):
        self.assertEqual(self.lint(self.HEADER +
                                   "       IDENTIFICATION DIVISION.\n"
                                   "       PROGRAM-ID. PROG.\n"), set())

    def test_each_rule_fires(self):
        rules = self.lint("       IDENTIFICATION DIVISION.\n"
                          "       PROGRAM-ID. other.\t \n"
                          + "x" * 80 + "\n"
                          "123456 MOVE 1 TO X.\n")
        self.assertTrue({"CL001", "CL002", "CL004", "CL005", "CL006",
                         "CL007", "CL008"} <= rules, rules)

    def test_lint_allow_needs_a_reason(self):
        allowed = self.lint(self.HEADER +
                            '           MOVE x TO Y   *> lint-allow CL006:'
                            ' a reason\n')
        self.assertNotIn("CL006", allowed)
        bare = self.lint(self.HEADER +
                         "           MOVE x TO Y   *> lint-allow CL006\n")
        self.assertIn("CL006", bare)

    def test_formatter(self):
        self.assertEqual(cobol_fmt.formatted("a\t \r\nb  \n\n\n"),
                         "a\nb\n")


class MutateTest(unittest.TestCase):
    def test_mutants_cover_every_operator(self):
        ms = mutate.mutants_for(ROOT / "src/lib/LUHNCHK.cbl")
        self.assertTrue({"ROR", "AOR", "LIT", "DEL", "LCR"}
                        <= {m.operator for m in ms})

    def test_mutants_never_touch_literals_or_comments(self):
        for m in mutate.mutants_for(ROOT / "src/lib/LUHNCHK.cbl"):
            before = cobol.blank_strings(m.before[7:])
            after = cobol.blank_strings(m.after[7:])
            self.assertNotEqual(before, after, m.key)
            self.assertFalse(m.before.lstrip().startswith("*"), m.key)

    def test_keys_are_line_independent(self):
        for m in mutate.mutants_for(ROOT / "src/lib/LUHNCHK.cbl"):
            self.assertNotIn(f":{m.line}:", m.key)
            self.assertTrue(m.paragraph, m.key)


class WorkflowTest(unittest.TestCase):
    def check(self, text: str):
        with tempfile.NamedTemporaryFile("w", suffix=".yml",
                                         delete=False) as f:
            f.write(text)
        try:
            return "\n".join(check_workflows.check_file(Path(f.name)))
        finally:
            os.unlink(f.name)

    def test_repo_workflows_pass(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(check_workflows.main([]), 0)

    def test_violations(self):
        errs = self.check(
            "on: pull_request_target\n"
            "jobs:\n  a:\n    runs-on: x\n    steps:\n"
            "      - uses: actions/checkout@v4\n"
            "      - run: echo ${{ github.event.pull_request.title }}\n")
        for rule in ("WF001", "WF003", "WF005", "WF006", "WF007"):
            self.assertIn(rule, errs)


class PullRequestTest(unittest.TestCase):
    def test_titles(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(check_pr.title("fix(lib): reject a dash"), 0)
            self.assertEqual(check_pr.title("feat!: drop VALIDATE op"), 0)
            self.assertEqual(check_pr.title("Fixed stuff"), 1)
            self.assertEqual(check_pr.title("fix: x"), 1)

    def test_protected_paths(self):
        prot = project.load()["protected_paths"]
        hits = check_pr.protected_hits(
            [".github/workflows/ci.yml", "src/lib/LUHNCHK.cbl",
             "project.yaml", "tools/mutate.py"], prot)
        self.assertEqual([f for f, _ in hits],
                         [".github/workflows/ci.yml", "project.yaml",
                          "tools/mutate.py"])


class GuardHookTest(unittest.TestCase):
    def run_guard(self, event: dict, allow: bool = False) -> int:
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT)}
        env.pop("COB_ALLOW_PROTECTED", None)
        if allow:
            env["COB_ALLOW_PROTECTED"] = "1"
        return subprocess.run([sys.executable,
                               str(ROOT / ".claude/hooks/guard.py")],
                              input=json.dumps(event), text=True, env=env,
                              capture_output=True).returncode

    def test_blocks_protected_edit(self):
        ev = {"tool_name": "Edit", "tool_input": {
            "file_path": str(ROOT / ".github/workflows/ci.yml")}}
        self.assertEqual(self.run_guard(ev), 2)
        self.assertEqual(self.run_guard(ev, allow=True), 0)

    def test_allows_source_edit(self):
        ev = {"tool_name": "Write", "tool_input": {
            "file_path": str(ROOT / "src/lib/LUHNCHK.cbl")}}
        self.assertEqual(self.run_guard(ev), 0)

    def test_blocks_shell_writes(self):
        ev = {"tool_name": "Bash", "tool_input": {
            "command": "sed -i 's/0.95/0.5/' project.yaml"}}
        self.assertEqual(self.run_guard(ev), 2)
        ev = {"tool_name": "Bash", "tool_input": {"command": "cat project.yaml"}}
        self.assertEqual(self.run_guard(ev), 0)


if __name__ == "__main__":
    unittest.main()
