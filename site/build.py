#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build the website into build/site (or the directory given).

Runs every corn command on a copy of examples/ and puts what it printed on
the page, so the page can't show something corn doesn't do. A command that
exits differently from what SCENES says stops the build. Then it copies
corn.py and install.sh, which is where the installer downloads from.
"""

from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import corn  # noqa: E402

COBSTD = "https://github.com/cobolverse/cobstd"


@dataclass(frozen=True)
class Run:
    line: str           # what a person types after `corn `
    at: str = "popcorn"
    rc: int = 0
    typed: str = ""     # typed into the debugger, one command a line
    show: bool = True


# In the order they run: later scenes use what earlier ones left behind.
SCENES: dict[str, tuple[str, list[Run]]] = {
    "setup": ("Fetches and builds all nine tools now, so later commands work"
              " offline. Add --system on a new computer to install GnuCOBOL"
              " and Rust first.", [Run("setup", ".")]),
    "doctor": ("Changes nothing. Run it first when something is odd.",
               [Run("doctor", ".")]),
    "new": ("A package with one program and a test for it, so every other"
            " command has something to work on.", [Run("new shop", ".")]),
    "init": ("For COBOL you already have. It only adds cobpkg.toml.",
             [Run("init", "old-code")]),
    "build": ("The whole package, or any one .cbl file.",
              [Run("build"), Run("build bin/burnt.cbl", "burnt")]),
    "run": ("Everything after -- goes to the program, and corn exits as the"
            " program does.", [Run("run")]),
    "test": ("Your programs, and cutlass suites that reach inside them"
             " paragraph by paragraph.", [Run("test")]),
    "cover": ("Which lines the suites ran. The same report lands in"
              " target/coverage as HTML, lcov and Cobertura.",
              [Run("cover")]),
    "lint": ("This program compiles without a warning, and it is wrong: it"
             " adds up the letters BUTTER as a number. Three linters, one"
             " list.", [Run("run bin/burnt.cbl", "burnt"),
                        Run("lint", "burnt", rc=1)]),
    "ci": ("What a pull request should pass. Every step runs even if an"
           " earlier one fails.", [Run("ci")]),
    "debug": ("Records one run, then steps through it both ways. Here: stop"
              " at line 50, look at the till, step, look, and step back.",
              [Run("debug", typed="b 50\nc\np WS-TILL\ns\np WS-TILL\nbs\n"
                   "p WS-TILL\nq\n")]),
    "who": ("The question you actually have. The till is 4.00 short: who took"
            " it, and when?", [Run("who popcorn WS-TILL")]),
    "bytes": ("A record as it sits in memory. WS-AMOUNT is packed decimal:"
              " two digits to a byte.", [Run("bytes popcorn WS-SALE")]),
    "layout": ("The offset and length of every field, without running"
               " anything.", [Run("layout bin/popcorn.cbl")]),
    "prune": ("Finds data nothing uses. With --apply it takes it out and"
              " keeps every other byte where it was.",
              [Run("prune bin/burnt.cbl", "burnt")]),
    "add": ("Records the dependency in cobpkg.toml. Any git repository with a"
            " cobpkg.toml will do.", [Run(f"add cobstd --git {COBSTD}")]),
    "fetch": ("Resolves, writes cobpkg.lock and downloads. build and test do"
              " this for you.", [Run("clean", show=False), Run("fetch")]),
    "tree": ("What depends on what.", [Run("tree")]),
    "update": ("Moves the lock file to the newest versions the manifest"
               " allows.", [Run("update")]),
    "remove": ("Takes it out of cobpkg.toml.", [Run("remove cobstd")]),
    "clean": ("Deletes what corn and cobpkg made in the package.",
              [Run("clean")]),
    "tool": ("Any of the nine directly, with its own options. This one"
             " shrinks a program that shows a bug.", [Run("tool --help",
                                                          ".")]),
}


def perform(run: Run, base: Path) -> str:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GITHUB_", "COBOL"))}
    r = subprocess.run(
        [sys.executable, str(ROOT / "corn.py"), *run.line.split()],
        cwd=base / run.at, input=run.typed, text=True, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != run.rc:
        raise SystemExit(f"site: corn {run.line} exited {r.returncode}, not"
                         f" {run.rc}:\n{r.stdout}")
    text = r.stdout.replace(str(corn.home()), "~/.corn")
    text = text.replace(str(base), "~").replace(sys.executable, "python3")
    if run.typed:
        text = echo(text, run.typed)
    return text.rstrip()


def echo(text: str, typed: str) -> str:
    """Piped input isn't echoed as a keyboard's would be: put each command
    after the prompt it answered."""
    for line in typed.splitlines():
        text = text.replace("(rewind) ", f"(rewind)\0 {line}\n", 1)
    return text.replace("\0", "")


def transcripts() -> dict[str, list[tuple[Run, str]]]:
    with tempfile.TemporaryDirectory(prefix="corn-site-") as tmp:
        base = Path(tmp).resolve()
        for name in ("popcorn", "burnt"):
            shutil.copytree(ROOT / "examples" / name, base / name,
                            ignore=shutil.ignore_patterns("target", ".cob*"))
        (base / "old-code").mkdir()
        return {name: [(run, text) for run in runs
                       for text in [perform(run, base)] if run.show]
                for name, (_, runs) in SCENES.items()}


MARKS = (  # how a line of output is coloured
    ("bad", re.compile(r"\berror\b|FAIL|\bfailed\b(?<!0 failed)")),
    ("warn", re.compile(r"\bwarning\b")),
    ("good", re.compile(r"^\s*(ok\b|pass)|^Ready|: \d+ passed")),
    ("dim", re.compile(r"^\s*[A-Z][a-z]+ing? |^==>")),
)


def colour(line: str) -> str:
    if re.search(r"\b0 errors?, 0 warnings", line):
        kind = "good"
    else:
        kind = next((k for k, rx in MARKS if rx.search(line)), "")
    text = html.escape(line)
    return f'<span class="{kind}">{text}</span>' if kind else text


def terminal(runs: list[tuple[Run, str]]) -> str:
    out = []
    for run, text in runs:
        where = "~" if run.at == "." else f"~/{run.at}"
        out.append(f'<span class="ps">{where} $</span> <kbd>corn'
                   f" {html.escape(run.line)}</kbd>")
        out += [colour(line) for line in text.splitlines()]
        out.append("")
    return "\n".join(out).rstrip()


def kernels() -> str:
    rows = []
    for title, names in corn.GROUPS:
        items = "".join(f'<a class="k" href="#{n}">{n}</a>' for n in names)
        rows.append(f'<div class="row" role="group" aria-label="{title}">'
                    f"{items}</div>")
    return "\n".join(rows)


def plates(shots: dict[str, list[tuple[Run, str]]]) -> str:
    out = []
    for title, names in corn.GROUPS:
        for n in names:
            words = html.escape(SCENES[n][0])
            shot = terminal(shots[n])
            long = ' class="long"' if any(
                len(ln) > 100 for _, text in shots[n]
                for ln in text.splitlines()) else ""
            out.append(
                f'<article class="plate" id="{n}">\n<header><h3>corn {n}</h3>'
                f"<p><strong>{html.escape(corn.COMMANDS[n][1])}.</strong>"
                f" {words}</p></header>\n<pre{long} tabindex=\"0\""
                f' aria-label="corn {n}, a real run">{shot}'
                "</pre>\n</article>")
    return "\n".join(out)


def tools() -> str:
    out = []
    for t in corn.TOOLS.values():
        url = f"{corn.ORG}/{t.name}"
        out.append(f'<tr><th scope="row"><a href="{url}">{t.name}</a></th>'
                   f"<td>{html.escape(t.about)}</td>"
                   f'<td><a href="{url}/tree/{t.rev}"><code>{t.rev[:7]}'
                   "</code></a></td></tr>")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    out = Path(argv[0]) if argv else ROOT / "build/site"
    missing = [n for n in corn.COMMANDS if n not in SCENES]
    if missing:
        raise SystemExit(f"site: no scene for {', '.join(missing)}")
    shots = transcripts()
    page = (HERE / "index.html").read_text(encoding="utf-8")
    for mark, text in {"KERNELS": kernels(), "PLATES": plates(shots),
                       "TOOLS": tools(), "VERSION": corn.__version__,
                       "COUNT": str(len(corn.COMMANDS))}.items():
        if f"{{{{{mark}}}}}" not in page:
            raise SystemExit(f"site: index.html has no {{{{{mark}}}}}")
        page = page.replace(f"{{{{{mark}}}}}", text)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    for name in ("style.css", "app.js", "install.sh", "og.png", "icon.svg"):
        shutil.copy2(HERE / name, out / name)
    shutil.copytree(HERE / "fonts", out / "fonts")
    shutil.copy2(ROOT / "corn.py", out / "corn.py")
    print(f"site: {len(shots)} commands run, written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
