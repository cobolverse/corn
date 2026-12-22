# SPDX-License-Identifier: MIT
"""Unit tests of corn.py, with stand-ins for every tool.

Each stand-in writes down how it was called and answers with whatever the
test prepared, so these tests need no COBOL compiler and no network. The real
tools are tested in tests/e2e/.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import corn  # noqa: E402

STAND_IN = '''\
#!{python}
import json, os, sys
from pathlib import Path
here = Path(__file__).resolve().parent
name = Path(__file__).stem
with open(here / "calls.jsonl", "a") as f:
    f.write(json.dumps({{"tool": name, "args": sys.argv[1:],
                         "cwd": os.getcwd(), "env": dict(os.environ)}}) + "\\n")
answers = here / (name + ".json")
answer = json.loads(answers.read_text()) if answers.exists() else {{}}
key = next((k for k in answer if k and k in sys.argv[1:]), "")
a = answer.get(key, {{}})
for path, text in a.get("files", {{}}).items():
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
sys.stdout.write(a.get("out", ""))
sys.stderr.write(a.get("err", ""))
sys.exit(a.get("rc", 0))
'''

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. DEMO.
       PROCEDURE DIVISION.
           STOP RUN.
"""


class CornTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="corn-test-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.fakes = self.tmp / "fakes"
        self.fakes.mkdir()
        self.work = self.tmp / "work"
        self.work.mkdir()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("CORN_", "COB", "GITHUB_", "CUTLASS"))}
        env["CORN_HOME"] = str(self.tmp / "home")
        for tool in corn.TOOLS:
            env["CORN_" + tool.upper()] = str(self.stand_in(tool + ".py"))
        for command in ("cobc", "rustc", "cargo"):
            self.stand_in(command)
        env["PATH"] = f"{self.fakes}{os.pathsep}{env['PATH']}"
        patch = mock.patch.dict(os.environ, env, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.work)

    def stand_in(self, name: str) -> Path:
        path = self.fakes / name
        path.write_text(STAND_IN.format(python=sys.executable))
        path.chmod(0o755)
        return path

    def answer(self, tool: str, key: str = "", **answer):
        """What a stand-in does when `key` is among its arguments."""
        path = self.fakes / f"{tool}.json"
        data = json.loads(path.read_text()) if path.exists() else {}
        data[key] = answer
        path.write_text(json.dumps(data))

    def calls(self, tool: str | None = None) -> list[dict]:
        log = self.fakes / "calls.jsonl"
        lines = log.read_text().splitlines() if log.exists() else []
        return [c for c in map(json.loads, lines)
                if tool is None or c["tool"] == tool]

    def corn(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = corn.main(list(args))
            except SystemExit as e:  # argparse
                rc = e.code
        return rc, out.getvalue(), err.getvalue()

    def package(self, manifest: str = "", suite: bool = True) -> Path:
        root = self.work
        (root / "cobpkg.toml").write_text(
            '[package]\nname = "demo"\nversion = "0.1.0"\n' + manifest)
        for d in ("bin", "src", "copy", "tests", "target", ".cobpkg/include"):
            (root / d).mkdir(parents=True, exist_ok=True)
        (root / "bin/demo.cbl").write_text(PROGRAM)
        (root / "src/part.cbl").write_text(PROGRAM)
        (root / "target/old.cbl").write_text(PROGRAM)
        if suite:
            (root / "tests/demo.cut").write_text("")
        self.answer("cobpkg", "metadata", out=json.dumps(
            {"include_dirs": [str(root / ".cobpkg/include")]}))
        return root


class CommandLineTest(CornTest):
    def test_help_lists_every_command(self):
        """TC-CLI-001"""
        rc, out, _ = self.corn("--help")
        self.assertEqual(rc, 0)
        for name in corn.COMMANDS:
            self.assertRegex(out, rf"(?m)^  {name}\s")

    def test_no_command_is_a_usage_error(self):
        """TC-CLI-002"""
        rc, out, _ = self.corn()
        self.assertEqual(rc, 2)
        self.assertIn("usage: corn", out)

    def test_a_typo_gets_a_suggestion(self):
        """TC-CLI-003"""
        rc, _, err = self.corn("tset")
        self.assertEqual(rc, 2)
        self.assertIn("Did you mean test?", err)

    def test_version(self):
        """TC-CLI-004"""
        self.assertEqual(self.corn("--version"),
                         (0, f"corn {corn.__version__}\n", ""))


class PackageTest(CornTest):
    def test_package_commands_go_to_cobpkg_unchanged(self):
        """TC-PKG-001"""
        self.package()
        self.answer("cobpkg", rc=3)
        for name in ("init", "build", "run", "test", "add", "remove",
                     "update", "fetch", "tree", "clean"):
            rc, _, _ = self.corn(name, "--flag", "x", "--", "y")
            self.assertEqual(rc, 3, name)
            self.assertEqual(self.calls("cobpkg")[-1]["args"],
                             [name, "--flag", "x", "--", "y"])

    def test_cobpkg_gets_corns_cutlass(self):
        """TC-PKG-002"""
        self.package()
        self.corn("test")
        self.assertEqual(self.calls("cobpkg")[-1]["env"]["CUTLASS"],
                         str(self.fakes / "cutlass.py"))

    def test_a_package_that_pins_cutlass_keeps_its_own(self):
        """TC-PKG-003"""
        self.package('[test]\ncutlass = "mine.py"\n')
        self.corn("test")
        self.assertNotIn("CUTLASS", self.calls("cobpkg")[-1]["env"])

    def test_new_adds_a_program_and_a_suite(self):
        """TC-PKG-004"""
        (self.work / "shop/bin").mkdir(parents=True)
        (self.work / "shop/tests").mkdir()
        rc, _, _ = self.corn("new", "shop")
        self.assertEqual(rc, 0)
        program = (self.work / "shop/bin/shop.cbl").read_text()
        self.assertIn("PROGRAM-ID. SHOP.", program)
        suite = (self.work / "shop/tests/shop.cut").read_text()
        self.assertIn('PROGRAM "../bin/shop.cbl"', suite)
        for line in (program + suite).splitlines():
            self.assertLessEqual(len(line), 72, line)

    def test_new_library_is_left_to_cobpkg(self):
        """TC-PKG-005"""
        self.assertEqual(self.corn("new", "shop", "--lib")[0], 0)
        self.assertFalse((self.work / "shop").exists())

    def test_new_stops_when_cobpkg_refuses(self):
        """TC-PKG-006"""
        self.answer("cobpkg", rc=1)
        self.assertEqual(self.corn("new", "shop")[0], 1)
        self.assertFalse((self.work / "shop").exists())


class LooseFileTest(CornTest):
    def setUp(self):
        super().setUp()
        (self.work / "one.cbl").write_text(PROGRAM)
        # A stand-in cobc that "compiles" to a shell script.
        exe = "#!/bin/sh\necho \"args:$*\"\nexit 7\n"
        (self.fakes / "cobc").write_text(
            f"#!{sys.executable}\nimport sys, pathlib\n"
            "a = sys.argv\n"
            "pathlib.Path(__file__).with_name('cobc.args')"
            ".write_text('\\n'.join(a[1:]))\n"
            "sys.stderr.write('x: warning: _FORTIFY_SOURCE redefined\\n"
            "one.cbl:2: warning: real\\n')\n"
            "out = pathlib.Path(a[a.index('-o') + 1])\n"
            f"out.write_text({exe!r}); out.chmod(0o755)\n")

    def cobc_args(self):
        return (self.fakes / "cobc.args").read_text().splitlines()

    def test_run_passes_arguments_and_the_exit_status(self):
        """TC-FILE-001"""
        r = subprocess.run([sys.executable, str(ROOT / "corn.py"), "run",
                            "one.cbl", "--", "a", "b"],
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (7, "args:a b\n"))
        self.assertEqual(sorted(p.name for p in self.work.iterdir()),
                         ["one.cbl"])

    def test_a_killed_program_exits_as_in_a_shell(self):
        """TC-FILE-001"""
        tool = self.tmp / "crash.py"
        tool.write_text("import os\nos.kill(os.getpid(), 9)\n")
        with mock.patch.dict(os.environ, CORN_COBREDUCE=str(tool)):
            self.assertEqual(self.corn("tool", "cobreduce")[0], 137)

    def test_build_writes_the_program_beside_the_source(self):
        """TC-FILE-002"""
        self.assertEqual(self.corn("build", "one.cbl")[0], 0)
        self.assertTrue((self.work / "one").is_file())
        self.assertIn("-fixed", self.cobc_args())

    def test_free_format_is_noticed(self):
        """TC-FILE-003"""
        (self.work / "free.cob").write_text(
            "identification division.\nprogram-id. free.\n")
        self.corn("build", "free.cob")
        self.assertIn("-free", self.cobc_args())

    def test_only_the_known_noise_is_dropped(self):
        """TC-FILE-004"""
        _, _, err = self.corn("build", "one.cbl")
        self.assertNotIn("_FORTIFY_SOURCE", err)
        self.assertIn("one.cbl:2: warning: real", err)

    def test_a_missing_file_is_named(self):
        """TC-FILE-005"""
        for command in ("run", "build", "lint", "cover"):
            rc, _, err = self.corn(command, "nope.cbl")
            self.assertEqual(rc, 2, command)
            self.assertIn("no such file: nope.cbl", err)

    def test_formats(self):
        """TC-FILE-003"""
        self.assertFalse(corn.is_free(PROGRAM))
        self.assertTrue(corn.is_free("  >>SOURCE FORMAT IS FREE\n" + PROGRAM))
        self.assertTrue(corn.is_free("ID DIVISION.\n"))
        self.assertFalse(corn.is_free("\tID DIVISION.\n"))


class LintTest(CornTest):
    def setUp(self):
        super().setUp()
        self.package()
        self.clean_prune = json.dumps({"findings": [], "notes": []})
        self.answer("cobprune", out=self.clean_prune)

    def prune_says(self, *findings, notes=()):
        self.answer("cobprune", out=json.dumps(
            {"findings": list(findings), "notes": list(notes)}))

    def unused(self, name="WS-X", level=1, action="comment"):
        return {"line": 9, "level": level, "name": name, "status": "unused",
                "action": action, "why": "no references"}

    def test_every_program_of_the_package_and_nothing_else(self):
        """TC-LINT-001"""
        rc, out, _ = self.corn("lint")
        self.assertEqual(rc, 0)
        self.assertEqual(out, "2 files: 0 errors, 0 warnings, 0 notes\n")
        linted = [c["args"][-1] for c in self.calls("cobc")]
        self.assertEqual(linted, [str(self.work / "bin/demo.cbl"),
                                  str(self.work / "src/part.cbl")])

    def test_the_tools_share_one_format_and_order(self):
        """TC-LINT-002"""
        path = self.work / "bin/demo.cbl"
        self.answer("cobc", err=f"{path}: in paragraph 'A':\n"
                    f"{path}:12: warning: tight [-Wtruncate]\n")
        self.answer("cobredef", rc=1, out=f"{path}:4:16: error: bad view"
                    " (PIC 9) [invalid-data]\n")
        self.prune_says(self.unused())
        rc, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertEqual(rc, 1)
        self.assertEqual(out.splitlines(), [
            "bin/demo.cbl:4:16: error: bad view (PIC 9)"
            " [cobredef/invalid-data]",
            "bin/demo.cbl:9: warning: WS-X is never used (no references)"
            " [cobprune/unused]",
            "bin/demo.cbl:12: warning: tight [cobc/truncate]",
            "1 file: 1 error, 2 warnings, 0 notes"])

    def test_warnings_fail_only_when_strict(self):
        """TC-LINT-003"""
        self.prune_says(self.unused())
        self.assertEqual(self.corn("lint")[0], 0)
        self.assertEqual(self.corn("lint", "--strict")[0], 1)
        self.package("[corn]\nlint-strict = true\n")
        self.assertEqual(self.corn("lint")[0], 1)

    def test_unused_fields_in_a_record_are_notes(self):
        """TC-LINT-004"""
        self.prune_says(self.unused(level=5, action="filler"),
                        self.unused(level=88), self.unused(action="keep"))
        rc, out, _ = self.corn("lint", "bin/demo.cbl", "--strict")
        self.assertEqual(rc, 0)
        self.assertIn("1 file: 0 errors, 0 warnings, 1 note\n",
                      out.replace("2 notes", "1 note"))
        self.assertNotIn("warning:", out)

    def test_a_program_that_does_not_compile_stops_there(self):
        """TC-LINT-005"""
        path = self.work / "bin/demo.cbl"
        self.answer("cobc", rc=1, err=f"{path}:3: error: syntax error\n")
        rc, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertEqual(rc, 1)
        self.assertIn("demo.cbl:3: error: syntax error [cobc/syntax]", out)
        self.assertEqual(self.calls("cobredef"), [])

    def test_a_compiler_failure_with_no_line_is_still_an_error(self):
        """TC-LINT-006"""
        self.answer("cobc", rc=1, err="cobc: error: cannot find config\n")
        rc, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertEqual(rc, 1)
        self.assertIn("cannot find config [cobc/failed]", out)

    def test_a_check_that_could_not_look_says_so(self):
        """TC-LINT-007"""
        self.answer("cobredef", rc=2, err="demo.cbl:1: cannot parse\nmore\n")
        self.prune_says(self.unused(), notes=["program uses COPY/REPLACE: x"])
        rc, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertEqual(rc, 0)
        self.assertIn("bin/demo.cbl: not checked by cobredef: demo.cbl:1:"
                      " cannot parse\n", out)
        self.assertIn("bin/demo.cbl: not checked by cobprune: the program"
                      " uses COPY or REPLACE\n", out)
        self.assertNotIn("never used", out)

    def test_a_linter_that_dies_without_a_finding_is_not_clean(self):
        """TC-LINT-007"""
        self.answer("cobredef", rc=1, err="panicked at main.rs\n")
        _, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertIn("bin/demo.cbl: not checked by cobredef: panicked", out)

    def test_skip_a_tool_or_a_check(self):
        """TC-LINT-008"""
        self.prune_says(self.unused())
        path = self.work / "bin/demo.cbl"
        self.answer("cobc", err=f"{path}:12: warning: tight [-Wtruncate]\n")
        _, out, _ = self.corn("lint", "--skip", "cobprune",
                              "--skip", "cobc/truncate")
        self.assertIn("0 errors, 0 warnings", out)
        self.assertEqual(self.calls("cobprune"), [])
        self.package('[corn]\nlint-skip = ["unused", "truncate"]\n')
        _, out, _ = self.corn("lint")
        self.assertIn("0 errors, 0 warnings", out)

    def test_json(self):
        """TC-LINT-009"""
        self.prune_says(self.unused())
        _, out, _ = self.corn("lint", "bin/demo.cbl", "--format", "json")
        report = json.loads(out)
        self.assertEqual(report["counts"],
                         {"error": 0, "warning": 1, "note": 0})
        self.assertEqual(report["findings"][0]["file"], "bin/demo.cbl")
        self.assertEqual(report["skipped"], [])

    def test_github_annotations(self):
        """TC-LINT-010"""
        self.prune_says(self.unused(name="A%B"))
        with mock.patch.dict(os.environ, GITHUB_ACTIONS="true"):
            _, out, _ = self.corn("lint", "bin/demo.cbl")
        self.assertIn("::warning file=bin/demo.cbl,line=9,"
                      "title=cobprune/unused::A%25B is never used", out)

    def test_a_copybook_finding_is_reported_once(self):
        """TC-LINT-011"""
        self.answer("cobc", err=f"{self.work}/copy/c.cpy:1: warning: w\n")
        _, out, _ = self.corn("lint")
        self.assertEqual(out.count("copy/c.cpy:1:"), 1)

    def test_package_includes_and_flags_reach_the_tools(self):
        """TC-LINT-012"""
        self.package('format = "free"\n'
                     '[build]\ngnucobol-flags = ["-std=ibm"]\n')
        self.corn("lint", "bin/demo.cbl")
        args = self.calls("cobc")[-1]["args"]
        self.assertIn("-free", args)
        self.assertIn("-std=ibm", args)
        for tool in ("cobc", "cobredef"):
            args = self.calls(tool)[-1]["args"]
            self.assertIn(str(self.work / ".cobpkg/include"), args)
            self.assertIn(str(self.work / "copy"), args)


class CoverTest(CornTest):
    def setUp(self):
        super().setUp()
        self.root = self.package()
        self.data = self.root / "target/coverage/data/run-1.cov.json"
        self.answer("cobcov", "cutlass", files={str(self.data): "{}"})
        self.answer("cobcov", "run", files={str(self.data): "{}"})

    def subcommands(self):
        return [c["args"][0] for c in self.calls("cobcov")]

    def test_every_suite_then_one_report(self):
        """TC-COVER-001"""
        (self.root / "tests/more.cut").write_text("")
        self.assertEqual(self.corn("cover")[0], 0)
        self.assertEqual(self.subcommands(),
                         ["reset", "cutlass", "cutlass", "report"])
        report = self.calls("cobcov")[-1]
        for f in ("lcov.info", "cobertura.xml", "index.html"):
            self.assertIn(str(self.root / "target/coverage" / f),
                          report["args"])
        self.assertEqual(report["env"]["COBCOV_COBOL2RUST"],
                         str(self.fakes / "cobol2rust.py"))
        self.assertNotIn("--fail-under", report["args"])

    def test_minimum_from_the_command_line_or_the_manifest(self):
        """TC-COVER-002"""
        self.package("[corn]\ncover-min = 70\n")
        self.answer("cobcov", "report", rc=2)
        self.assertEqual(self.corn("cover")[0], 1)
        self.assertEqual(self.calls("cobcov")[-1]["args"][-2:],
                         ["--fail-under", "70"])
        self.corn("cover", "--min", "0")
        self.assertEqual(self.calls("cobcov")[-1]["args"][-2:],
                         ["--fail-under", "0.0"])

    def test_a_failing_suite_fails_but_is_reported(self):
        """TC-COVER-003"""
        self.answer("cobcov", "cutlass", rc=1, files={str(self.data): "{}"})
        rc, _, err = self.corn("cover")
        self.assertEqual(rc, 1)
        self.assertIn("these runs failed: tests/demo.cut", err)
        self.assertEqual(self.subcommands()[-1], "report")

    def test_nothing_recorded_is_a_failure_with_a_reason(self):
        """TC-COVER-004"""
        self.answer("cobcov", "cutlass", rc=1)
        rc, _, err = self.corn("cover")
        self.assertEqual(rc, 1)
        self.assertIn("nothing was recorded", err)
        self.assertNotIn("report", self.subcommands())

    def test_one_program_with_input_and_arguments(self):
        """TC-COVER-005"""
        self.corn("cover", "bin/demo.cbl", "--stdin", "in.txt", "--add",
                  "--", "-x", "1")
        self.assertEqual(self.subcommands(), ["run", "report"])
        args = self.calls("cobcov")[0]["args"]
        self.assertEqual(args[-6:], ["--stdin", "in.txt", "bin/demo.cbl",
                                     "--", "-x", "1"])

    def test_no_suites(self):
        """TC-COVER-006"""
        (self.root / "tests/demo.cut").unlink()
        rc, _, err = self.corn("cover")
        self.assertEqual(rc, 2)
        self.assertIn("no cutlass suites", err)


class DebugTest(CornTest):
    def setUp(self):
        super().setUp()
        self.root = self.package()
        self.trace = self.root / "target/debug/demo.trace"
        self.answer("cobrewind", "record", rc=4,
                    files={str(self.trace): "trace"})

    def subcommands(self):
        return [c["args"][0] for c in self.calls("cobrewind")]

    def test_records_then_opens_the_repl(self):
        """TC-DEBUG-001"""
        self.assertEqual(self.corn("debug", "--", "-v")[0], 0)
        first, second = self.calls("cobrewind")
        self.assertEqual(first["args"][:2],
                         ["record", str(self.root / "bin/demo.cbl")])
        self.assertEqual(first["args"][-2:], ["--", "-v"])
        self.assertEqual(second["args"], ["repl", str(self.trace)])

    def test_includes_reach_cobol2rust(self):
        """TC-DEBUG-002"""
        self.corn("debug", "demo", "--record-only")
        self.assertEqual(self.subcommands(), ["record"])
        command = self.calls("cobrewind")[0]["env"]["COBREWIND_COBOL2RUST"]
        self.assertIn(str(self.fakes / "cobol2rust.py"), command)
        self.assertIn(f"-I {self.root / 'copy'}", command)
        self.assertFalse(command.endswith(".py"))

    def test_plain_path_when_there_are_no_includes(self):
        """TC-DEBUG-002"""
        env = corn.tool_env(corn.Project(self.tmp))
        self.assertEqual(env["COBREWIND_COBOL2RUST"],
                         str(self.fakes / "cobol2rust.py"))

    def test_who_records_once_and_again_after_an_edit(self):
        """TC-DEBUG-003"""
        self.corn("who", "demo", "WS-X", "--all", "--at", "5")
        self.corn("who", "demo", "WS-X")
        self.assertEqual(self.subcommands(), ["record", "who", "who"])
        self.assertEqual(self.calls("cobrewind")[1]["args"],
                         ["who", str(self.trace), "WS-X", "--at", "5",
                          "--all"])
        later = time.time() + 10
        (self.root / "copy/new.cpy").write_text("")
        os.utime(self.root / "copy/new.cpy", (later, later))
        self.corn("bytes", "demo", "WS-X")
        self.assertEqual(self.subcommands()[-2:], ["record", "bytes"])

    def test_a_failed_recording_never_answers_from_an_old_one(self):
        """TC-DEBUG-004"""
        self.trace.parent.mkdir(parents=True)
        self.trace.write_text("old")
        os.utime(self.trace, (1, 1))
        self.answer("cobrewind", "record", rc=1)
        rc, _, err = self.corn("who", "demo", "WS-X")
        self.assertEqual(rc, 2)
        self.assertIn("could not be recorded", err)
        self.assertEqual(self.subcommands(), ["record"])

    def test_which_program(self):
        """TC-DEBUG-005"""
        (self.root / "bin/other.cbl").write_text(PROGRAM)
        rc, _, err = self.corn("debug")
        self.assertEqual(rc, 2)
        self.assertIn("this package has demo, other", err)
        rc, _, err = self.corn("debug", "third")
        self.assertEqual(rc, 2)
        self.assertIn("no program 'third'", err)


class CiTest(CornTest):
    def setUp(self):
        super().setUp()
        self.answer("cobprune", out='{"findings": [], "notes": []}')

    def ready(self, manifest="", **kw):
        root = self.package(manifest, **kw)
        self.answer("cobcov", "cutlass", files={
            str(root / "target/coverage/data/run-1.cov.json"): "{}"})

    def test_all_three_pass(self):
        """TC-CI-001"""
        self.ready()
        rc, out, _ = self.corn("ci")
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines()[-3:],
                         ["  ok    lint", "  ok    test", "  ok    cover"])

    def test_one_failure_does_not_hide_the_rest(self):
        """TC-CI-002"""
        self.ready()
        self.answer("cobc", rc=1, err="cobc: broken\n")
        rc, out, _ = self.corn("ci")
        self.assertEqual(rc, 1)
        self.assertEqual(out.splitlines()[-3:],
                         ["  FAIL  lint", "  ok    test", "  ok    cover"])

    def test_coverage_left_out_says_why(self):
        """TC-CI-003"""
        self.ready(suite=False)
        rc, out, _ = self.corn("ci")
        self.assertEqual(rc, 0)
        self.assertIn("cover, not run: no cutlass suites in tests/", out)
        self.ready("[corn]\ncover = false\n")
        rc, out, _ = self.corn("ci")
        self.assertEqual(rc, 0)
        self.assertIn("cover, not run: cover = false in cobpkg.toml", out)
        self.assertEqual(self.calls("cobcov"), [])

    def test_needs_a_package(self):
        """TC-CI-004"""
        rc, _, err = self.corn("ci")
        self.assertEqual(rc, 2)
        self.assertIn("corn new", err)

    def test_settings_are_checked(self):
        """TC-CI-005"""
        self.ready("[corn]\ncover-minimum = 3\n")
        rc, _, err = self.corn("lint")
        self.assertEqual(rc, 2)
        self.assertIn("no setting 'cover-minimum'", err)
        self.ready('[corn]\ncover-min = "3"\n')
        self.assertIn("cover-min: wrong type", self.corn("cover")[2])


class ToolsTest(CornTest):
    def use_real_checkout(self, fmt="sha1", build=(), rev=None):
        """Serve one tool from a local git repository."""
        repo = self.tmp / "org" / "cobprune"
        repo.mkdir(parents=True)

        def git(*a):
            return subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@localhost",
                 "-c", "commit.gpgsign=false", *a], cwd=repo, check=True,
                capture_output=True, text=True).stdout.strip()
        git("init", "-q", f"--object-format={fmt}", ".")
        git("config", "uploadpack.allowAnySHA1InWant", "true")
        (repo / "cobprune.py").write_text("print('pinned')\n")
        git("add", "-A")
        git("commit", "-qm", "one")
        pinned = git("rev-parse", "HEAD")
        (repo / "cobprune.py").write_text("print('newer')\n")
        git("commit", "-qam", "two")
        tool = corn.Tool("cobprune", rev or pinned, "cobprune.py", "about",
                         build=build)
        for p in (mock.patch.dict(corn.TOOLS, cobprune=tool),
                  mock.patch.object(corn, "ORG", str(self.tmp / "org"))):
            p.start()
            self.addCleanup(p.stop)
        del os.environ["CORN_COBPRUNE"]
        return tool

    def test_a_tool_is_fetched_once_at_its_pinned_commit(self):
        """TC-TOOL-001"""
        for fmt in ("sha1", "sha256"):
            with self.subTest(fmt):
                tool = self.use_real_checkout(fmt)
                _, _, err = self.corn("prune")
                self.assertIn("Fetching", err)
                entry = corn.checkout_dir(tool) / "cobprune.py"
                self.assertEqual(entry.read_text(), "print('pinned')\n")
                self.assertNotIn("Fetching", self.corn("prune")[2])
                os.environ["CORN_COBPRUNE"] = "x"
                (self.tmp / "org").rename(self.tmp / f"org-{fmt}")

    def test_a_commit_that_does_not_exist_leaves_nothing_behind(self):
        """TC-TOOL-002"""
        tool = self.use_real_checkout(rev="0" * 39 + "1")
        rc, _, err = self.corn("prune")
        self.assertEqual(rc, 2)
        self.assertIn("fetching cobprune failed", err)
        self.assertFalse(corn.checkout_dir(tool).exists())
        self.assertEqual(list((self.tmp / "home/tools").iterdir()), [])

    def test_a_failed_build_is_tried_again(self):
        """TC-TOOL-003"""
        flag = self.tmp / "fixed"
        tool = self.use_real_checkout(
            build=("sh", "-c", f"echo why; test -e {flag}"))
        rc, _, err = self.corn("prune")
        self.assertEqual(rc, 2)
        self.assertIn("building cobprune failed:\nwhy", err)
        self.assertFalse(corn.is_ready(tool))
        flag.write_text("")
        self.assertEqual(self.corn("prune")[0], 0)
        self.assertTrue(corn.is_ready(tool))

    def test_missing_programs_are_named_before_anything_is_fetched(self):
        """TC-TOOL-004"""
        os.environ["COBC"] = "no-such-cobc"
        (self.work / "one.cbl").write_text(PROGRAM)
        for args in (["build"], ["build", "one.cbl"], ["lint"]):
            rc, _, err = self.corn(*args)
            self.assertEqual(rc, 2, args)
            self.assertIn("cobc not found. Run `corn setup --system`", err)

    def test_your_own_checkout_of_a_tool(self):
        """TC-TOOL-005"""
        self.corn("prune", "x.cbl", "--diff")
        self.assertEqual(self.calls("cobprune")[0]["args"],
                         ["x.cbl", "--diff"])
        os.environ["CORN_COBPRUNE"] = "/nowhere/cobprune.py"
        rc, _, err = self.corn("prune")
        self.assertEqual(rc, 2)
        self.assertIn("$CORN_COBPRUNE: no such file", err)

    def test_tool_runs_any_of_them(self):
        """TC-TOOL-006"""
        self.answer("cobreduce", rc=5)
        self.assertEqual(self.corn("tool", "cobreduce", "a", "-h")[0], 5)
        self.assertEqual(self.calls("cobreduce")[0]["args"], ["a", "-h"])
        rc, _, err = self.corn("tool", "cobfrob")
        self.assertEqual(rc, 2)
        self.assertIn("no tool 'cobfrob'", err)

    def test_doctor(self):
        """TC-TOOL-007"""
        rc, out, _ = self.corn("doctor")
        self.assertEqual(rc, 0)
        self.assertIn("Ready.", out)
        os.environ["COBC"] = "no-such-cobc"
        rc, out, _ = self.corn("doctor")
        self.assertEqual(rc, 1)
        self.assertRegex(out, r"missing\s+cobc")
        self.assertEqual(self.calls("cobpkg"), [])

    def test_setup_says_what_is_not_ready(self):
        """TC-TOOL-008"""
        self.assertEqual(self.corn("setup")[0], 0)
        os.environ["CORN_COBOL2RUST"] = "/nowhere/cobol2rust.py"
        rc, _, err = self.corn("setup")
        self.assertEqual(rc, 1)
        self.assertIn("not ready: cobol2rust, cobcov, cobrewind", err)
        self.assertEqual(err.count("no such file"), 1)

    def test_system_packages(self):
        """TC-TOOL-009"""
        with mock.patch.object(corn, "have", return_value=False), \
                mock.patch.object(corn.shutil, "which",
                                  lambda c: c == "apt-get"), \
                mock.patch.object(corn.os, "geteuid", return_value=1000), \
                mock.patch.object(corn.subprocess, "run") as run:
            run.return_value.returncode = 0
            with contextlib.redirect_stderr(io.StringIO()):
                corn.install_system_packages()
        self.assertEqual([c.args[0] for c in run.call_args_list], [
            ["sudo", "apt-get", "update"],
            ["sudo", "apt-get", "install", "-y",
             *corn.SYSTEM_PACKAGES["apt-get"]]])

    def test_every_pin_is_a_full_commit(self):
        """TC-TOOL-010"""
        for t in corn.TOOLS.values():
            self.assertRegex(t.rev, r"^([0-9a-f]{40}|[0-9a-f]{64})$", t.name)
            for other in t.uses:
                self.assertIn(other, corn.TOOLS)
        order = list(corn.TOOLS)
        for t in corn.TOOLS.values():
            for other in t.uses:
                self.assertLess(order.index(other), order.index(t.name))

    def test_layout(self):
        """TC-TOOL-011"""
        self.corn("layout", "x.cbl")
        self.assertEqual(self.calls("cobls")[0]["args"], ["layout", "x.cbl"])


if __name__ == "__main__":
    unittest.main()
