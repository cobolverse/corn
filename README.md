# corn

**The one COBOL command: build, test, coverage, lint and debug through a
single install.**

[![CI](https://github.com/cobolverse/corn/actions/workflows/ci.yml/badge.svg)](https://github.com/cobolverse/corn/actions/workflows/ci.yml)
[![Security](https://github.com/cobolverse/corn/actions/workflows/security.yml/badge.svg)](https://github.com/cobolverse/corn/actions/workflows/security.yml)

```sh
curl -fsSL https://cobolverse.github.io/corn/install.sh | sh
corn setup --system     # GnuCOBOL and Rust from your package manager, then the tools
corn new shop && cd shop && corn ci
```

See every command run: <https://cobolverse.github.io/corn/>

[![corn: an ear of corn with a command on every kernel](site/og.png)](https://cobolverse.github.io/corn/)

## What it does

corn has no compiler, test runner or debugger of its own. It fetches the
[cobolverse](https://github.com/cobolverse) tools that do each job, at commits
that were tested together, and gives them one set of commands.

| Command | Does | With |
|---|---|---|
| `corn new`, `init` | start a package, with a program and a test | cobpkg |
| `corn build`, `run` | compile and run the package, or one `.cbl` file | cobpkg, cobc |
| `corn test` | run the programs and cutlass suites in `tests/` | cobpkg, cutlass |
| `corn cover` | run the suites with coverage; lcov, Cobertura and HTML reports | cobcov, cobol2rust |
| `corn lint` | compiler warnings, numbers read through the wrong REDEFINES, unused data, as one list | cobc, cobredef, cobprune |
| `corn ci` | lint, test and cover: what a pull request should pass | |
| `corn debug` | step through a run, forwards and backwards | cobrewind |
| `corn who`, `bytes` | who last changed a field; a record byte by byte | cobrewind |
| `corn layout` | the offset and length of every field | cobls |
| `corn prune` | take out unused data without moving a byte | cobprune |
| `corn add`, `remove`, `update`, `fetch`, `tree` | dependencies | cobpkg |
| `corn setup`, `doctor` | fetch everything now; say what's missing | |
| `corn tool NAME` | any of the tools directly, such as `cobreduce` | |

Every command works in a package (a directory with `cobpkg.toml`). `build`,
`run`, `lint`, `cover`, `debug`, `who`, `bytes`, `layout` and `prune` also take
a plain `.cbl` file.

## Install

You need Python 3.11 or newer. corn is one file, and the installer copies it to
`~/.local/bin/corn`. To skip the installer, download
[corn.py](https://cobolverse.github.io/corn/corn.py), make it executable and
put it on your `PATH`.

`corn setup --system` installs GnuCOBOL 3, git and Rust with apt, dnf or brew,
then fetches and builds the nine tools into `~/.corn`, which takes a minute or
two. Without it, corn fetches each tool the first time a command needs it.
After that corn works offline. `corn doctor` shows what's there. To remove it
all: `rm -r ~/.corn ~/.local/bin/corn`.

## In GitHub Actions

```yaml
steps:
  - uses: actions/checkout@v7
  - uses: cobolverse/corn@main    # or a commit SHA
```

That runs `corn ci`. Lint findings show on the lines of the pull request, and
coverage goes into the job summary. Inputs: `args` (default `ci`), `directory`
(default `.`), `cache` (default `true`). It needs an Ubuntu runner, 24.04 or
newer.

## Settings

An optional table in `cobpkg.toml`:

```toml
[corn]
cover-min = 80                      # corn cover and corn ci fail below this
cover = false                       # leave coverage out of corn ci
lint-strict = true                  # warnings fail too
lint-skip = ["cobprune", "cobc/unfinished"]   # a tool, or one check
```

Environment: `CORN_HOME` moves `~/.corn`, `COBC` names another compiler, and
`CORN_COBPKG=/path/to/cobpkg.py` (or `CORN_` and any other tool's name) runs a
tool from your own checkout.

Exit status: 0 fine, 1 problems found, 2 wrong usage or a tool that can't run.
`corn run` on a file exits as the program does.

## Limits

- Coverage and debugging run your program through cobol2rust, not cobc. A
  program it can't compile yet still builds, tests and lints; `cover = false`
  keeps `corn ci` useful.
- `corn lint` says "not checked by" when a linter can't read a program, for
  example cobprune with COPY. It never counts that as clean.
- Linux and macOS. On Windows, use WSL. CI tests Linux only.

## Working on corn

`make validate` runs every offline check, and `make e2e` runs corn with the
real tools. Start with [AGENTS.md](AGENTS.md) and
[CONTRIBUTING.md](CONTRIBUTING.md). A bug in a tool belongs in that tool's
repository; a bug in how corn drives it belongs here.

MIT licensed.
